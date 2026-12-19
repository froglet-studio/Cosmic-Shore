using System;
using System.Collections.Generic;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.ScriptableObjects;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Runs the Replay Uploader without a window open: turns match recording on for this editor, queues each Play
    /// session's new replays when it ends, hands them to <see cref="ReplayVideoRenderer"/>, and uploads the queue on
    /// background threads (hashing and sending never run on the main thread, so play and editing keep their frames).
    /// Editor-only by construction: this file is in an Editor folder, so no player build contains it.
    /// </summary>
    [InitializeOnLoad]
    public static class ReplayUploadPump
    {
        static readonly List<Task> Running = new();
        static CancellationTokenSource _cts = new();
        static bool _manualRun;
        static string _developerId;
        static double _nextSave;

        /// <summary>The last thing that happened, for the window's footer.</summary>
        public static string LastMessage { get; private set; } = string.Empty;
        public static bool LastWasError { get; private set; }
        public static int ActiveUploads { get { lock (Running) return Running.Count; } }

        static ReplayUploadPump()
        {
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
            EditorApplication.update += Tick;
            AssemblyReloadEvents.beforeAssemblyReload += StopAll;
            EditorApplication.quitting += StopAll;
            ApplyRecordOverride();
        }

        /// <summary>Records matches in this editor when the setting is on (the game's own switch stays as it is).</summary>
        public static void ApplyRecordOverride() =>
            ReplayConfigSO.ForceRecordForUploader = ReplayUploaderSettings.instance.RecordInEditor;

        const string PlayStartedKey = "ReplayUploader.Pump.PlayStartedUtcTicks";

        static void OnPlayModeChanged(PlayModeStateChange change)
        {
            if (change == PlayModeStateChange.ExitingEditMode)
            {
                ApplyRecordOverride();
                SessionState.SetString(PlayStartedKey, DateTime.UtcNow.Ticks.ToString());
            }
            if (change != PlayModeStateChange.EnteredEditMode || ReplayVideoRenderer.IsBusy) return;
            // The Play that just ended was a render's own (finished or stopped by a person): never start another
            // render from it. A stopped session used to come straight back here, one Play session per replay.
            if (ReplayVideoRenderer.ConsumeRenderPlayEnded()) return;

            var settings = ReplayUploaderSettings.instance;
            if (!settings.UploadAllAfterEachPlay) return;
            // Play mode is taken for a render only on a machine that can upload the video, and only for the replays
            // of the play test that just ended. Older replays are queued without a video (Render videos makes them).
            bool render = AutoRenderAfterPlay(settings.RenderVideoAfterPlay, settings.IsConfigured);
            long.TryParse(SessionState.GetString(PlayStartedKey, string.Empty), out long startedTicks);
            int added = ReplayUploadQueue.Instance.AddNewReplays(waitForVideo: render,
                waitOnlySinceUtc: startedTicks > 0 ? new DateTime(startedTicks, DateTimeKind.Utc) : DateTime.UtcNow);
            if (added > 0) Report($"{added} new replay{(added == 1 ? "" : "s")} queued");
            // Rendering enters Play mode again; give the editor a moment to settle first.
            if (render && ReplayUploadQueue.Instance.WaitingForVideo().Count > 0)
                EditorApplication.delayCall += ReplayVideoRenderer.StartIfWaiting;
        }

        /// <summary>Whether the end of a play test may take Play mode to render videos by itself: the setting is on and
        /// this machine has a server and a key. An editor that was never set up cannot upload a video, so it never
        /// loses Play mode to one. Pure, so the tests drive it.</summary>
        public static bool AutoRenderAfterPlay(bool renderVideoAfterPlay, bool configured) =>
            renderVideoAfterPlay && configured;

        /// <summary>The Upload all button: picks up every local replay, renders what needs a video, and sends the rest now.</summary>
        public static void UploadAll()
        {
            var settings = ReplayUploaderSettings.instance;
            var queue = ReplayUploadQueue.Instance;
            int added = queue.AddNewReplays(waitForVideo: settings.RenderVideoAfterPlay);
            queue.Retry();
            queue.ClearWaits();
            _manualRun = true;
            Report(added > 0 ? $"{added} replay{(added == 1 ? "" : "s")} added; uploading" : "uploading");
            if (settings.RenderVideoAfterPlay && queue.WaitingForVideo().Count > 0 && !EditorApplication.isPlaying)
                ReplayVideoRenderer.StartIfWaiting();
        }

        public static void Report(string message, bool error = false)
        {
            LastMessage = $"{DateTime.Now:HH:mm} {message}";
            LastWasError = error;
            if (error) Debug.LogWarning($"[Replay Uploader] {message}");
        }

        static void Tick()
        {
            var queue = ReplayUploadQueue.Instance;
            if (EditorApplication.timeSinceStartup >= _nextSave)
            {
                _nextSave = EditorApplication.timeSinceStartup + 1.0;
                queue.SaveIfDirty();
            }

            lock (Running) Running.RemoveAll(t => t.IsCompleted);

            var settings = ReplayUploaderSettings.instance;
            if (!settings.IsConfigured || ReplayVideoRenderer.IsBusy) return;
            if (EditorApplication.isPlayingOrWillChangePlaymode && !settings.UploadWhilePlaying) return;
            if (!settings.UploadInBackground && !_manualRun) return;

            long now = DateTime.UtcNow.Ticks;
            bool anyLeft = false;
            foreach (var item in queue.Items)
            {
                if (item.State != ReplayUploadState.Queued || !item.Selected) continue;
                anyLeft = true;
                if (item.NextAttemptUtcTicks > now) continue;
                lock (Running)
                {
                    if (Running.Count >= settings.MaxParallelUploads) return;
                    item.State = ReplayUploadState.Uploading;
                    item.Activity = "Starting";
                    var token = _cts.Token;
                    var client = new ReplayUploadClient(settings.ServerUrl, settings.UploadKey);
                    long partBytes = settings.PartSizeMb * 1024L * 1024L;
                    int maxAttempts = settings.MaxAttempts;
                    Running.Add(Task.Run(() => ProcessAsync(item, client, partBytes, maxAttempts, token)));
                }
                queue.MarkDirty();
            }
            if (!anyLeft && ActiveUploads == 0) _manualRun = false;
        }

        static async Task ProcessAsync(ReplayUploadItem item, ReplayUploadClient client, long partBytes, int maxAttempts, CancellationToken ct)
        {
            var queue = ReplayUploadQueue.Instance;
            try
            {
                _developerId ??= await client.WhoAmIAsync(ct);
                await PrepareAsync(item, ct);
                queue.MarkDirty();

                long total = 0;
                foreach (var f in item.Files) total += f.Size;
                long before = 0;
                foreach (var file in item.Files)
                {
                    long start = before;
                    item.Activity = file.Key.EndsWith(".mp4") ? "Uploading video" : "Uploading replay";
                    await client.UploadFileAsync(file, partBytes,
                        sent => item.Progress = total > 0 ? (float)(start + sent) / total : 1f,
                        queue.MarkDirty, ct);
                    before += file.Size;
                }

                item.Activity = "Writing metadata";
                await client.PutJsonAsync($"metadata/{item.ReplayId}.json", ReplayMetadataBuilder.Build(item, _developerId), ct);

                lock (queue.Gate)
                {
                    item.State = ReplayUploadState.Uploaded;
                    item.UploadedUtcTicks = DateTime.UtcNow.Ticks;
                    item.LastError = string.Empty;
                    item.Progress = 1f;
                }
                Report($"uploaded {item.Name} ({total / (1024f * 1024f):0} MB)");
            }
            catch (OperationCanceledException)
            {
                lock (queue.Gate) item.State = ReplayUploadState.Queued;
            }
            catch (ReplayUploadClient.PermanentException e)
            {
                lock (queue.Gate)
                {
                    item.State = ReplayUploadState.Failed;
                    item.LastError = e.Message;
                }
                Report($"{item.Name} failed: {e.Message}", error: true);
            }
            catch (Exception e)
            {
                lock (queue.Gate)
                {
                    item.Attempts++;
                    item.LastError = e.Message;
                    if (item.Attempts >= maxAttempts)
                    {
                        item.State = ReplayUploadState.Failed;
                    }
                    else
                    {
                        double wait = Math.Min(5.0 * Math.Pow(2, item.Attempts - 1), 600.0);
                        item.NextAttemptUtcTicks = DateTime.UtcNow.AddSeconds(wait).Ticks;
                        item.State = ReplayUploadState.Queued;
                    }
                }
                Report($"{item.Name}: {e.Message} (attempt {item.Attempts} of {maxAttempts})", error: true);
            }
            finally
            {
                item.Activity = string.Empty;
                queue.MarkDirty();
            }
        }

        /// <summary>Hashes the files once and decides each one's key in the bucket (originals and derived files apart).</summary>
        static async Task PrepareAsync(ReplayUploadItem item, CancellationToken ct)
        {
            if (string.IsNullOrEmpty(item.ReplayId))
            {
                item.Activity = "Hashing";
                string basis = item.IsVideoOnly ? item.VideoPath : item.RecordingPath;
                if (!File.Exists(basis)) throw new ReplayUploadClient.PermanentException($"{basis} is gone");
                string hash = await ReplayUploadClient.Sha256FileAsync(basis, ct);
                item.ReplayId = (item.IsVideoOnly ? "v_" : "r_") + hash.Substring(0, 20);
            }

            string id = item.ReplayId;
            if (!item.IsVideoOnly)
            {
                string stem = Path.GetFileNameWithoutExtension(item.RecordingPath);
                await AddFileAsync(item, item.RecordingPath, $"raw-replays/{id}/{stem}.cstheater", "application/octet-stream", ct);
                await AddFileAsync(item, item.SummaryPath, $"raw-replays/{id}/{stem}.replay.json", "application/json", ct);
                if (!string.IsNullOrEmpty(item.ThumbnailPath))
                    await AddFileAsync(item, item.ThumbnailPath, $"thumbnails/{id}.jpg", "image/jpeg", ct);
            }
            if (item.HasVideo)
                await AddFileAsync(item, item.VideoPath, $"original-videos/{id}.mp4", "video/mp4", ct);
        }

        static async Task AddFileAsync(ReplayUploadItem item, string path, string key, string contentType, CancellationToken ct)
        {
            if (string.IsNullOrEmpty(path) || !File.Exists(path)) return;
            if (item.Files.Exists(f => f.Key == key)) return;
            item.Activity = "Hashing";
            var file = new ReplayUploadFile
            {
                LocalPath = path,
                Key = key,
                ContentType = contentType,
                Size = new FileInfo(path).Length,
                Sha256 = await ReplayUploadClient.Sha256FileAsync(path, ct),
            };
            lock (ReplayUploadQueue.Instance.Gate) item.Files.Add(file);
        }

        static void StopAll()
        {
            _cts.Cancel();
            _cts = new CancellationTokenSource();
            var queue = ReplayUploadQueue.Instance;
            lock (queue.Gate)
                foreach (var item in queue.Items)
                    if (item.State == ReplayUploadState.Uploading) item.State = ReplayUploadState.Queued;
            queue.MarkDirty();
            queue.SaveIfDirty();
        }
    }
}
