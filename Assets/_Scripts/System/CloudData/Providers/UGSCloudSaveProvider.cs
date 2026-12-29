using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.CloudSave;
using Unity.Services.Core;

// The options types live in Unity.Services.CloudSave.Models.Data.Player and are aliased per type
// rather than imported wholesale, because that namespace's members collide with the deprecated
// top-level ones (CS0104) - the same convention, for the same reason, as DisplayNameRegistry.cs.
using PlayerDeleteOptions = Unity.Services.CloudSave.Models.Data.Player.DeleteOptions;
using PlayerSaveOptions = Unity.Services.CloudSave.Models.Data.Player.SaveOptions;
using CloudSaveItem = Unity.Services.CloudSave.Models.SaveItem;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Newtonsoft.Json;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Concrete UGS implementation of ICloudSaveProvider.
    /// Dependency Inversion: consumers depend on ICloudSaveProvider, not this class.
    /// Single Responsibility: only handles serialization and UGS Cloud Save API calls.
    /// </summary>
    public class UGSCloudSaveProvider : ICloudSaveProvider
    {
        /// <summary>Backoff (ms) between save attempts after the first. 0 attempts = immediate try.</summary>
        static readonly int[] RetryBackoffMs = { 2000, 4000, 8000 };

        /// <summary>
        /// Keys currently in a failed state (online save exhausted all retries).
        /// Guards user-facing noise + observability to one episode: we toast/log/emit
        /// once on entering the failed state and once more on recovery, staying silent
        /// across background retry cycles in between.
        /// </summary>
        static readonly HashSet<string> _failedKeys = new();

        /// <summary>
        /// The write lock the cloud returned for each key the last time this player read or wrote
        /// it, keyed by "playerId/key" so a sign-in as another player never reuses a lock. Sent with
        /// the next save: if another device wrote the key in between, the locks differ and the
        /// cloud refuses the write (<see cref="CloudSaveOutcome.Conflict"/>) instead of silently
        /// replacing the newer record. A key with no entry saves without a lock, as before.
        /// </summary>
        static readonly Dictionary<string, string> _writeLocks = new();

        // A key failing at play exit must not suppress the next session's first failure toast;
        // AnalyticsServiceFacade's constructor subscription to OnSaveFailed has no matching -=.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _failedKeys.Clear();
            _writeLocks.Clear();
            OnSaveFailed = null;
        }

        /// <summary>
        /// Raised once when a key's save exhausts all retries while the provider is
        /// available (a genuine online failure, not offline). AnalyticsServiceFacade
        /// subscribes to emit <c>cloud_save_failed</c>.
        /// </summary>
        public static event Action<string> OnSaveFailed;

        public bool IsAvailable
        {
            get
            {
                try
                {
                    return UnityServices.State == ServicesInitializationState.Initialized &&
                           AuthenticationService.Instance != null &&
                           AuthenticationService.Instance.IsSignedIn;
                }
                catch
                {
                    return false;
                }
            }
        }

        static string CurrentPlayerId()
        {
            try { return AuthenticationService.Instance?.PlayerId ?? ""; }
            catch { return ""; }
        }

        static string LockKey(string playerId, string key) => playerId + "/" + key;

        // The player is the one who was signed in when the request STARTED: by the time it answers another may be.
        static void RememberLock(string playerId, string key, string writeLock)
        {
            if (string.IsNullOrEmpty(writeLock)) _writeLocks.Remove(LockKey(playerId, key));
            else _writeLocks[LockKey(playerId, key)] = writeLock;
        }

        static string KnownLock(string playerId, string key) =>
            _writeLocks.TryGetValue(LockKey(playerId, key), out var writeLock) ? writeLock : null;

        public async Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new()
        {
            var result = await TryLoadAsync<T>(key, ct);
            return result.Data;
        }

        public async Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new()
        {
            if (!IsAvailable)
            {
                Debug.LogWarning($"[UGSCloudSaveProvider] Cannot load '{key}' - not available.");
                return new CloudLoadResult<T>(CloudLoadStatus.Failed);
            }

            string playerId = CurrentPlayerId();
            try
            {
                var keys = new HashSet<string> { key };
                // .AsMainThread() - Docs/THREADING.md. Without it this continuation, and
                // therefore EVERYTHING awaiting the load above it, resumes on the ThreadPool.
                // `UGSDataService.InitializeAsync` then runs `SyncHangarToVessels()` there, which
                // touches SO_Vessel assets and throws EnsureRunningOnMainThread - so the boot
                // never sets IsInitialized and the auth scene waits forever.
                //
                // It hid because a load that answers from a warm cache can complete synchronously
                // and stay on the calling thread: the bug only shows on a FRESH sign-in with no
                // cached data, which is exactly "I cleared PlayerPrefs and now it hangs".
                var result = await CloudSaveService.Instance.Data.Player.LoadAsync(keys).AsMainThread();

                if (!result.TryGetValue(key, out var item))
                {
                    RememberLock(playerId, key, null);   // nothing stored: the next save creates it, lock-free
                    return new CloudLoadResult<T>(CloudLoadStatus.Missing);   // the cloud answered: no such key
                }

                // The lock of the version this build now holds. Remembered even when the value
                // cannot be read below, because the repository blocks writes in that case anyway.
                RememberLock(playerId, key, item.WriteLock);

                // Primary path: the UGS SDK deserializes via Newtonsoft, so
                // Dictionary<,> fields round-trip correctly.
                try
                {
                    var data = item.Value.GetAs<T>();
                    if (data != null)
                        return new CloudLoadResult<T>(CloudLoadStatus.Loaded, data);
                }
                catch
                {
                    // Fallback below.
                }

                // Fallback: a value stored as a JSON string (legacy JsonUtility writes).
                // Use Newtonsoft, NOT JsonUtility - JsonUtility silently drops
                // Dictionary<,> fields, which would wipe stats/progression on re-save.
                var json = item.Value.GetAs<string>();
                if (!string.IsNullOrEmpty(json))
                {
                    var data = JsonConvert.DeserializeObject<T>(json);
                    if (data != null)
                        return new CloudLoadResult<T>(CloudLoadStatus.Loaded, data);
                }

                // The key EXISTS but nothing in it could be read. That is not "no data": reporting
                // Missing would let the caller seed defaults and save them over the real record.
                Debug.LogWarning($"[UGSCloudSaveProvider] '{key}' exists but could not be read.");
                return new CloudLoadResult<T>(CloudLoadStatus.Failed);
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[UGSCloudSaveProvider] Load '{key}' failed: {e.Message}");
                return new CloudLoadResult<T>(CloudLoadStatus.Failed);
            }
        }

        /// <summary>
        /// Deletes one key from this player's cloud save.
        ///
        /// <para>A key that is not there is a SUCCESS, not a failure - "make this gone" and "this
        /// was already gone" are the same outcome to the caller, and reporting the second as an
        /// error would make a full wipe complain about every key the player happened never to have
        /// written. The SDK throws for a missing key rather than returning a flag, which is why
        /// this catches rather than checks.</para>
        ///
        /// <para>No retry loop, unlike <see cref="SaveAsync"/>: a save is debounced gameplay
        /// progress that must survive a blip, while a delete is a deliberate one-off a human is
        /// watching. Failing loudly and letting them press it again is better than a silent
        /// backoff that hides which keys actually went.</para>
        /// </summary>
        public async Task<bool> DeleteAsync(string key, CancellationToken ct = default)
        {
            if (!IsAvailable) return false;

            string playerId = CurrentPlayerId();
            try
            {
                // The options argument is passed EXPLICITLY. Omitting it does not select an
                // option-less overload - it binds to the deprecated
                // DeleteAsync(string, Unity.Services.CloudSave.DeleteOptions) through that
                // overload's default argument, which is where the CS0618 came from.
                await CloudSaveService.Instance.Data.Player
                    .DeleteAsync(key, new PlayerDeleteOptions()).AsMainThread();
                ct.ThrowIfCancellationRequested();
                _failedKeys.Remove(key);
                RememberLock(playerId, key, null);
                return true;
            }
            catch (OperationCanceledException) { return false; }
            catch (CloudSaveException e) when (e.Reason == CloudSaveExceptionReason.NotFound)
            {
                // Never existed - the caller wanted it gone, and it is. The PUBLIC exception with
                // its typed Reason, not the internal HTTP one: an internal type is not part of the
                // package's contract and can be renamed by a patch release.
                RememberLock(playerId, key, null);
                return true;
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[UGSCloudSaveProvider] Delete '{key}' failed: {e.Message}");
                return false;
            }
        }

        public async Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class =>
            await TrySaveAsync(key, data, ct) == CloudSaveOutcome.Saved;

        public async Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
        {
            if (!IsAvailable)
            {
                // Offline / not signed in - expected. Stay silent; the repository keeps
                // the data dirty and the debounce loop retries once we reconnect.
                return CloudSaveOutcome.Unavailable;
            }

            // The record belongs to this player. The retries below last up to 14 s, long enough to delete an account
            // and sign in to another, and the next attempt would have written it into that account.
            string playerId = CurrentPlayerId();
            bool alreadyFailing = _failedKeys.Contains(key);
            Exception last = null;

            for (int attempt = 0; attempt <= RetryBackoffMs.Length; attempt++)
            {
                if (attempt > 0)
                {
                    try { await Task.Delay(RetryBackoffMs[attempt - 1], ct); }
                    catch (OperationCanceledException) { return CloudSaveOutcome.Failed; }
                    if (!IsAvailable || CurrentPlayerId() != playerId) return CloudSaveOutcome.Unavailable;
                }

                try
                {
                    // Read the lock per attempt: a retry after a blip must send the same lock, and
                    // a load that ran meanwhile may have moved it on.
                    var payload = new Dictionary<string, CloudSaveItem> { { key, new CloudSaveItem(data, KnownLock(playerId, key)) } };
                    // The options argument is explicit for the same reason as DeleteAsync: the
                    // option-less overload is the deprecated one.
                    var newLocks = await CloudSaveService.Instance.Data.Player
                        .SaveAsync(payload, new PlayerSaveOptions()).AsMainThread();
                    if (newLocks != null && newLocks.TryGetValue(key, out var newLock))
                        RememberLock(playerId, key, newLock);

                    if (alreadyFailing)
                    {
                        _failedKeys.Remove(key);
                        CSDebug.LogVerbose(CSLogChannel.CloudData, $"[UGSCloudSaveProvider] Save '{key}' recovered.");
                    }
                    return CloudSaveOutcome.Saved;
                }
                catch (CloudSaveConflictException)
                {
                    // Another device wrote this key since we read it. Retrying with the same lock
                    // fails the same way, and dropping the lock would overwrite the newer record:
                    // hand it back to the repository to reload and merge. Not a failure episode,
                    // so no toast and no cloud_save_failed event.
                    CSDebug.LogVerbose(CSLogChannel.CloudData, $"[UGSCloudSaveProvider] Save '{key}' conflicts with a newer cloud write.");
                    return CloudSaveOutcome.Conflict;
                }
                catch (Exception e)
                {
                    last = e;
                    if (!alreadyFailing)
                        Debug.LogWarning($"[UGSCloudSaveProvider] Save '{key}' attempt {attempt + 1}/{RetryBackoffMs.Length + 1} failed: {e.Message}");
                }
            }

            // All attempts failed while online. Surface once per failure episode
            // (toast/log/event); stay silent across background retry cycles.
            if (!alreadyFailing)
            {
                _failedKeys.Add(key);
                // Toast + analytics touch Unity/SOAP state - marshal to main thread.
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                Debug.LogError($"[UGSCloudSaveProvider] Save '{key}' failed after {RetryBackoffMs.Length + 1} attempts: {last?.Message}");
                var toast = TemplateText.Fill(CloudSaveNoticeConfigSO.LoadOrDefault().SaveFailed, "error", last?.Message);
                if (!string.IsNullOrEmpty(toast))
                    ToastNotificationAPI.Show(toast, ToastKind.Error);
                OnSaveFailed?.Invoke(key);
            }

            return CloudSaveOutcome.Failed;
        }
    }
}
