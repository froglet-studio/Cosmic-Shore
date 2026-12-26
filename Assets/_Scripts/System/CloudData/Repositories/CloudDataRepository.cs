using System;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Base repository with debounced save logic.
    /// Open/Closed: derive a new repository per data domain - no modifications needed here.
    /// Single Responsibility: handles only load/save lifecycle and debouncing.
    /// Liskov Substitution: any derived repository can substitute for this base.
    /// </summary>
    public abstract class CloudDataRepository<T> : ICloudDataRepository<T> where T : class, new()
    {
        readonly ICloudSaveProvider _provider;
        readonly float _debounceSecs;

        bool _dirty;
        bool _saveInFlight;

        /// <summary>
        /// True when the last cloud load FAILED (as opposed to the key being missing). While set,
        /// <see cref="_data"/> is a local snapshot or fresh defaults, never the player's real cloud
        /// record, so uploading it could overwrite that record. Cloud writes are blocked until a
        /// load gets a definite answer.
        /// </summary>
        bool _cloudLoadFailed;

        /// <summary>
        /// True when the record this repository holds says it was written by a NEWER build (its
        /// <see cref="ISchemaVersionedRecord.StoredSchemaVersion"/> is above what this build writes).
        /// This build deserialized it and dropped the fields it does not know; uploading the rest
        /// would delete them from the cloud. Cloud writes stop for the rest of the session; local
        /// snapshots still save, so nothing made this session is lost on this device.
        /// </summary>
        bool _recordIsNewer;

        /// <summary>Counts <see cref="ForgetPlayer"/>. A cloud answer that was asked for before it moved belongs to the
        /// last player and is dropped.</summary>
        int _playerEpoch;

        protected T _data;

        /// <summary>True while <see cref="Data"/> is a stand-in because the cloud has not given a definite answer.</summary>
        public bool CloudAnswerPending => _cloudLoadFailed;

        public T Data => _data;
        public bool IsLoaded { get; private set; }

        /// <summary>
        /// True when <see cref="Data"/> came from the cloud or the local last-known-good snapshot -
        /// i.e. somebody once SAVED it. False while it is the fresh <c>new T()</c> default a missing
        /// key falls back to. Consumers that merge cloud state over local state (GameSetting) need
        /// the distinction: a default nobody wrote must never overwrite a value the player chose.
        /// </summary>
        public bool HasPersistedData { get; private set; }
        public bool IsDirty => _dirty;
        public abstract string CloudKey { get; }
        public event Action OnDataChanged;

        protected CloudDataRepository(ICloudSaveProvider provider, float debounceSecs = 1.5f)
        {
            _provider = provider;
            _debounceSecs = debounceSecs;
            _data = new T();
        }

        public async Task LoadAsync(CancellationToken ct = default)
        {
            int epoch = _playerEpoch;
            var loadResult = await _provider.TryLoadAsync<T>(CloudKey, ct);
            if (epoch != _playerEpoch) return;   // another player signed in meanwhile; their own load fills this
            _cloudLoadFailed = loadResult.Status == CloudLoadStatus.Failed;
            var cloudData = loadResult.Data;
            if (cloudData != null)
            {
                _recordIsNewer = IsNewerThanThisBuild(cloudData);   // before OnAfterLoad, which may migrate
                _data = cloudData;
                HasPersistedData = true;
                OnAfterLoad(_data);

                // Refresh the last-known-good local snapshot so the NEXT launch can
                // restore this key even with no network (Steam offline mode).
                LocalCloudDataCache.Save(CloudKey, _data);
            }
            else
            {
                // Cloud failed (offline / not signed in / error) or key missing - fall back
                // to the last-known-good local snapshot so the player still gets their
                // profile, unlocks, episodes and settings. Cloud always wins when it
                // answers; this branch only runs when it did not.
                var cached = LocalCloudDataCache.TryLoad<T>(CloudKey);
                if (cached != null)
                {
                    _recordIsNewer = IsNewerThanThisBuild(cached);
                    _data = cached;
                    HasPersistedData = true;
                    OnAfterLoad(_data);
                }
            }

            IsLoaded = true;
            RaiseDataChanged();
        }

        /// <inheritdoc/>
        public Task ReconcileAsync(CancellationToken ct = default)
        {
            if (!_dirty) return LoadAsync(ct);
            return _cloudLoadFailed ? TryResolveFailedLoadAsync(ct) : Task.CompletedTask;
        }

        public void MarkDirty()
        {
            _dirty = true;
            if (!_saveInFlight)
                _ = DebouncedSaveLoop();
        }

        public async Task<bool> SaveAsync(CancellationToken ct = default)
        {
            // Mirror to the local snapshot FIRST, unconditionally - a save that fails
            // upstream (offline) still lands on disk, so progress made this session
            // survives a quit and is readable on the next offline launch.
            LocalCloudDataCache.Save(CloudKey, _data);
            HasPersistedData = true;

            // A newer build wrote this record: uploading would strip the fields this build cannot
            // read. Nothing to retry until the game is updated, so report success and stay quiet.
            if (_recordIsNewer)
            {
                NoticeNewerRecord();
                return true;
            }

            // The load failed, so _data is a local stand-in, not the cloud record. Uploading it
            // could overwrite the real record with defaults or stale progress. Settle the question
            // first; stay dirty (return false) until the cloud gives a definite answer.
            if (_cloudLoadFailed)
            {
                switch (await TryResolveFailedLoadAsync(ct))
                {
                    case FailedLoadOutcome.StillBlocked: return false;
                    case FailedLoadOutcome.AdoptedCloud: return true;   // nothing left to upload
                }

                // Another caller may have settled it, with a newer build's record.
                if (_recordIsNewer)
                {
                    NoticeNewerRecord();
                    return true;
                }
            }

            return await SaveMergingConflictAsync(ct);
        }

        /// <summary>
        /// Saves under the write lock of the version last read. When another device wrote the key
        /// in between (<see cref="CloudSaveOutcome.Conflict"/>), reloads it, merges it into the local
        /// record with <see cref="MergeOnConflict"/> and saves once more. A second conflict returns
        /// false, so the debounce loop tries again later instead of looping here.
        /// </summary>
        async Task<bool> SaveMergingConflictAsync(CancellationToken ct)
        {
            int epoch = _playerEpoch;
            var outcome = await _provider.TrySaveAsync(CloudKey, _data, ct);
            if (epoch != _playerEpoch) return false;
            if (outcome != CloudSaveOutcome.Conflict) return outcome == CloudSaveOutcome.Saved;

            var fresh = await _provider.TryLoadAsync<T>(CloudKey, ct);
            if (epoch != _playerEpoch) return false;
            if (fresh.Status != CloudLoadStatus.Loaded)
                return false;   // Missing clears the lock, Failed blocks nothing new: the next save decides

            if (IsNewerThanThisBuild(fresh.Data))
            {
                // The other device runs a newer build. Its record wins outright; stop writing.
                AdoptCloudRecord(fresh.Data);
                _recordIsNewer = true;
                NoticeNewerRecord();
                return true;
            }

            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[{GetType().Name}] '{CloudKey}' was written elsewhere since it was read - merging before saving.");
            MergeOnConflict(_data, fresh.Data);
            OnAfterLoad(_data);
            LocalCloudDataCache.Save(CloudKey, _data);
            RaiseDataChanged();

            return await _provider.TrySaveAsync(CloudKey, _data, ct) == CloudSaveOutcome.Saved;
        }

        /// <summary>
        /// Called when the cloud copy changed under this one (another device saved it). Fold what
        /// <paramref name="cloud"/> has into <paramref name="local"/> IN PLACE: callers keep
        /// references to <see cref="Data"/>, so replacing the object would orphan their edits.
        /// The default keeps <paramref name="local"/> as it is (this device's write wins, as before
        /// write locks); a repository whose record only grows (unlocks, best scores, counters)
        /// overrides it to union or take the larger value.
        /// </summary>
        protected virtual void MergeOnConflict(T local, T cloud) { }

        static bool IsNewerThanThisBuild(T data) =>
            data is ISchemaVersionedRecord versioned && versioned.StoredSchemaVersion > versioned.BuildSchemaVersion;

        void AdoptCloudRecord(T cloud)
        {
            _dirty = false;
            _data = cloud;
            HasPersistedData = true;
            OnAfterLoad(_data);
            LocalCloudDataCache.Save(CloudKey, _data);
            RaiseDataChanged();
        }

        enum FailedLoadOutcome { StillBlocked = 0, SafeToWrite = 1, AdoptedCloud = 2 }

        bool _newerNoticed;

        void NoticeNewerRecord()
        {
            if (_newerNoticed) return;   // once per key: SaveAsync runs on every change
            _newerNoticed = true;
            CloudSaveNotices.NewerRecord(GetType().Name, CloudKey);
        }

        /// <summary>
        /// Retries a load that failed earlier: <see cref="FailedLoadOutcome.SafeToWrite"/> when the
        /// cloud confirmed there is no record, <see cref="FailedLoadOutcome.AdoptedCloud"/> when the
        /// real record turned up and replaced the local stand-in, otherwise
        /// <see cref="FailedLoadOutcome.StillBlocked"/>.
        /// </summary>
        async Task<FailedLoadOutcome> TryResolveFailedLoadAsync(CancellationToken ct)
        {
            // Offline: nothing to ask. Stay quiet - the debounce loop calls this every few seconds.
            if (!_provider.IsAvailable) return FailedLoadOutcome.StillBlocked;

            int epoch = _playerEpoch;
            var retry = await _provider.TryLoadAsync<T>(CloudKey, ct);
            if (epoch != _playerEpoch) return FailedLoadOutcome.StillBlocked;   // the last player's answer
            // The save loop and ReconcileAsync can both be asking: the first answer settled it, and adopting a second
            // copy would drop what changed in between.
            if (!_cloudLoadFailed) return FailedLoadOutcome.SafeToWrite;
            switch (retry.Status)
            {
                case CloudLoadStatus.Missing:
                    // The cloud answered: there is no record to protect. Writing is safe.
                    _cloudLoadFailed = false;
                    return FailedLoadOutcome.SafeToWrite;

                case CloudLoadStatus.Loaded:
                    // The real record exists. Cloud wins, exactly as on a normal load; the pending
                    // local changes were made on top of a stand-in and are dropped rather than
                    // written over it.
                    Debug.LogWarning($"[{GetType().Name}] Cloud record for '{CloudKey}' loaded after an earlier failure - adopting it instead of uploading local data.");
                    _cloudLoadFailed = false;
                    _recordIsNewer = IsNewerThanThisBuild(retry.Data);
                    AdoptCloudRecord(retry.Data);
                    return FailedLoadOutcome.AdoptedCloud;

                default:
                    return FailedLoadOutcome.StillBlocked;   // still failing
            }
        }

        /// <summary>
        /// Resets data to a fresh default instance and saves.
        /// </summary>
        public async Task ResetAsync(CancellationToken ct = default)
        {
            _data = new T();
            OnAfterLoad(_data);
            // A fresh default is this build's own schema; a wipe the player asked for is allowed.
            _recordIsNewer = false;
            // A deliberate wipe: the caller WANTS the cloud record replaced, so a failed earlier
            // load must not turn it into "adopt the old record".
            _cloudLoadFailed = false;
            await SaveAsync(ct);
            RaiseDataChanged();
        }

        /// <inheritdoc/>
        public void ForgetPlayer()
        {
            _playerEpoch++;
            _dirty = false;
            _cloudLoadFailed = false;
            _recordIsNewer = false;
            _data = new T();
            OnAfterLoad(_data);
            HasPersistedData = false;
            IsLoaded = false;
        }

        /// <summary>
        /// Hook for derived classes to fix up null collections after deserialization.
        /// </summary>
        protected virtual void OnAfterLoad(T data) { }

        protected void RaiseDataChanged()
        {
            OnDataChanged?.Invoke();
        }

        async Task DebouncedSaveLoop()
        {
            if (_saveInFlight) return;
            _saveInFlight = true;

            try
            {
                await Task.Delay((int)(_debounceSecs * 1000));

                while (_dirty)
                {
                    _dirty = false;
                    int epoch = _playerEpoch;
                    bool saved = await SaveAsync();
                    if (epoch != _playerEpoch) continue;   // the last player's change; it must not mark this one's dirty
                    if (!saved)
                    {
                        // Provider already retried with backoff. Keep the data dirty so
                        // the finally-reloop, the next mutation, network recovery, or an
                        // app-pause flush retries it - never drop a pending change.
                        _dirty = true;
                        break;
                    }
                }
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[{GetType().Name}] Debounced save failed: {e.Message}");
            }
            finally
            {
                _saveInFlight = false;
                if (_dirty)
                    _ = DebouncedSaveLoop();
            }
        }
    }
}
