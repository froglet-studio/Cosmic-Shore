using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>Where one queued replay stands.</summary>
    public enum ReplayUploadState
    {
        WaitingForVideo = 0,
        Queued = 1,
        Uploading = 2,
        Uploaded = 3,
        Failed = 4,
        AlreadyUploaded = 5,
    }

    /// <summary>A finished part of a file sent in parts (its R2 etag), kept so an upload resumes after a restart.</summary>
    [Serializable]
    public sealed class ReplayUploadPart
    {
        public int PartNumber;
        public string Etag;
    }

    /// <summary>One file of a queued replay: where it is on disk, where it goes in the bucket, and how far it got.</summary>
    [Serializable]
    public sealed class ReplayUploadFile
    {
        public string LocalPath = string.Empty;
        public string Key = string.Empty;
        public string ContentType = "application/octet-stream";
        public long Size;
        public string Sha256 = string.Empty;
        public string UploadId = string.Empty;
        public List<ReplayUploadPart> Parts = new();
        public bool Done;
    }

    /// <summary>
    /// One replay (or one video added by hand) on its way to the bucket. A replay's id comes from the hash of its
    /// .cstheater, a lone video's from the hash of the video, so the same footage always has the same key and the
    /// Worker skips it the second time.
    /// </summary>
    [Serializable]
    public sealed class ReplayUploadItem
    {
        public string Name = string.Empty;
        public string ReplayId = string.Empty;
        public string SummaryPath = string.Empty;
        public string RecordingPath = string.Empty;
        public string VideoPath = string.Empty;
        public string ThumbnailPath = string.Empty;
        public string VideoNote = string.Empty;
        public string Subtitle = string.Empty;
        public string GameVersion = string.Empty;
        public string UnityVersion = string.Empty;
        public string GitCommit = string.Empty;
        public string GitBranch = string.Empty;
        public int VideoWidth;
        public int VideoHeight;
        public int VideoFrameRate;
        public bool VideoHud;
        public ReplayUploadState State;
        /// <summary>Ticked in the window: only ticked items are rendered and uploaded. Unticked ones wait, untouched.</summary>
        public bool Selected = true;
        public int Attempts;
        public long NextAttemptUtcTicks;
        public long AddedUtcTicks;
        public long UploadedUtcTicks;
        public string LastError = string.Empty;
        public List<ReplayUploadFile> Files = new();

        [NonSerialized] public float Progress;
        [NonSerialized] public string Activity = string.Empty;

        public bool IsVideoOnly => string.IsNullOrEmpty(RecordingPath);
        public bool HasVideo => !string.IsNullOrEmpty(VideoPath) && File.Exists(VideoPath);
        /// <summary>In the bucket with its video (or a video added by hand): nothing left to do, so the window hides it.</summary>
        public bool IsComplete =>
            (State is ReplayUploadState.Uploaded or ReplayUploadState.AlreadyUploaded) && (IsVideoOnly || !string.IsNullOrEmpty(VideoPath));
    }

    /// <summary>
    /// The Replay Uploader's persistent queue: <c>Library/ReplayUploads/queue.json</c> on this machine (never
    /// committed). Saved after every finished part, so an upload carries on where it stopped after Unity restarts.
    /// Writes nothing under Assets/: a reader in Docs/TOOLING.md's terms.
    /// </summary>
    public sealed class ReplayUploadQueue
    {
        [Serializable]
        sealed class Saved
        {
            public List<ReplayUploadItem> Items = new();
        }

        public const string FolderPath = "Library/ReplayUploads";
        const string FilePath = FolderPath + "/queue.json";
        const int KeepFinished = 500;

        static ReplayUploadQueue _instance;
        public static ReplayUploadQueue Instance => _instance ??= Load();

        readonly object _gate = new();
        readonly List<ReplayUploadItem> _items;
        bool _dirty;

        ReplayUploadQueue(List<ReplayUploadItem> items) => _items = items;

        /// <summary>A snapshot of every item, newest first.</summary>
        public List<ReplayUploadItem> Items
        {
            get { lock (_gate) return new List<ReplayUploadItem>(_items); }
        }

        public object Gate => _gate;

        public void MarkDirty()
        {
            lock (_gate) _dirty = true;
        }

        /// <summary>Writes the queue if anything changed. Main thread only (called from the editor's update).</summary>
        public void SaveIfDirty()
        {
            string json;
            lock (_gate)
            {
                if (!_dirty) return;
                _dirty = false;
                TrimFinished();
                json = JsonUtility.ToJson(new Saved { Items = _items }, prettyPrint: true);
            }
            Directory.CreateDirectory(FolderPath);
            string tmp = FilePath + ".tmp";
            File.WriteAllText(tmp, json);
            if (File.Exists(FilePath)) File.Replace(tmp, FilePath, null);
            else File.Move(tmp, FilePath);
        }

        static ReplayUploadQueue Load()
        {
            var items = new List<ReplayUploadItem>();
            try
            {
                if (File.Exists(FilePath))
                {
                    var saved = JsonUtility.FromJson<Saved>(File.ReadAllText(FilePath));
                    if (saved?.Items != null) items = saved.Items;
                }
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Replay Uploader] the queue at {FilePath} could not be read and starts empty: {e.Message}");
            }
            // An upload cut off by a restart goes back in line; its finished parts are kept.
            foreach (var item in items)
                if (item.State == ReplayUploadState.Uploading) item.State = ReplayUploadState.Queued;
            return new ReplayUploadQueue(items);
        }

        void TrimFinished()
        {
            int finished = 0;
            for (int i = 0; i < _items.Count; i++)
            {
                var s = _items[i].State;
                if (s != ReplayUploadState.Uploaded && s != ReplayUploadState.AlreadyUploaded) continue;
                if (++finished > KeepFinished) _items.RemoveAt(i--);
            }
        }

        /// <summary>
        /// Adds every replay in the Theater's folder that the queue has not seen (the "Sync local footage" button,
        /// and the after-Play step). Returns how many were added. Main thread only.
        /// With <paramref name="waitOnlySinceUtc"/>, only a replay written since then waits for a render; an older
        /// one is queued without a video (the after-Play step passes the time its Play began, so a backlog never
        /// takes Play mode by itself).
        /// </summary>
        public int AddNewReplays(bool waitForVideo, DateTime? waitOnlySinceUtc = null)
        {
            var store = new ReplayStore(TheaterConfigSO.Resolve().ResolveOutputFolder());
            var settings = ReplayUploaderSettings.instance;
            int added = 0;
            foreach (var summary in store.List())
            {
                string recording = Path.GetFullPath(store.RecordingPath(summary));
                if (!File.Exists(recording) || Has(recording)) continue;
                string stem = Path.GetFileNameWithoutExtension(recording);
                var item = NewItem(stem);
                item.RecordingPath = recording;
                item.SummaryPath = Path.Combine(Path.GetDirectoryName(recording) ?? string.Empty, stem + ReplaySummary.SidecarExtension);
                item.Subtitle = $"{summary.GameModeName} · I{summary.Intensity} · {ReplaySummary.Clock(summary.DurationSeconds)} · {summary.Pilots.Count} pilots";
                string video = ReplayVideoRenderer.VideoPathFor(recording);
                if (File.Exists(video))
                {
                    item.VideoPath = video;
                    string thumb = ReplayVideoRenderer.ThumbnailPathFor(recording);
                    if (File.Exists(thumb)) item.ThumbnailPath = thumb;
                    item.VideoNote = "Rendered earlier";
                }
                bool waits = WaitsForRender(waitForVideo, item.HasVideo, File.GetLastWriteTimeUtc(recording), waitOnlySinceUtc);
                item.State = waits ? ReplayUploadState.WaitingForVideo : ReplayUploadState.Queued;
                if (item.State == ReplayUploadState.WaitingForVideo) item.VideoNote = "Queued to render";
                else if (!item.HasVideo) item.VideoNote = settings.RenderVideoAfterPlay ? "No video (render it from the list)" : "No video (rendering is off)";
                lock (_gate) _items.Insert(0, item);
                added++;
            }
            if (added > 0) MarkDirty();
            return added;
        }

        /// <summary>Whether a newly found replay goes to the renderer. Pure, so the tests drive it.</summary>
        public static bool WaitsForRender(bool waitForVideo, bool hasVideo, DateTime writtenUtc, DateTime? waitOnlySinceUtc) =>
            waitForVideo && !hasVideo && (waitOnlySinceUtc == null || writtenUtc >= waitOnlySinceUtc.Value);

        /// <summary>Adds a video file chosen by hand (any MP4 of Cosmic Shore footage, with no replay data).</summary>
        public bool AddVideo(string path)
        {
            path = Path.GetFullPath(path);
            if (!File.Exists(path) || Has(path)) return false;
            var item = NewItem(Path.GetFileName(path));
            item.VideoPath = path;
            item.VideoNote = "Video only";
            item.Subtitle = "Added by hand · no replay data";
            item.State = ReplayUploadState.Queued;
            lock (_gate) _items.Insert(0, item);
            MarkDirty();
            return true;
        }

        /// <summary>Every ticked item waiting for its video, oldest first (what the renderer works through);
        /// with <paramref name="tickedOnly"/> false, the unticked ones too.</summary>
        public List<ReplayUploadItem> WaitingForVideo(bool tickedOnly = true)
        {
            var list = new List<ReplayUploadItem>();
            lock (_gate)
                for (int i = _items.Count - 1; i >= 0; i--)
                    if (_items[i].State == ReplayUploadState.WaitingForVideo && (_items[i].Selected || !tickedOnly))
                        list.Add(_items[i]);
            return list;
        }

        /// <summary>
        /// Puts every ticked replay that has no video back in line for the renderer, uploaded ones included: when its
        /// video is made, only the video, the thumbnail and the rewritten metadata are sent. Returns how many.
        /// </summary>
        public int QueueMissingVideos()
        {
            int count = 0;
            lock (_gate)
                foreach (var item in _items)
                {
                    if (!item.Selected || item.IsVideoOnly || item.HasVideo) continue;
                    if (item.State is ReplayUploadState.WaitingForVideo or ReplayUploadState.Uploading) continue;
                    if (!File.Exists(item.RecordingPath)) continue;
                    item.State = ReplayUploadState.WaitingForVideo;
                    item.VideoNote = string.Empty;
                    count++;
                }
            if (count > 0) MarkDirty();
            return count;
        }

        /// <summary>Ticks or unticks one item, or every item with null.</summary>
        public void SetSelected(ReplayUploadItem only, bool selected)
        {
            lock (_gate)
                foreach (var item in _items)
                    if (only == null || item == only) item.Selected = selected;
            MarkDirty();
        }

        public ReplayUploadItem FindByRecording(string recordingPath)
        {
            lock (_gate)
                foreach (var item in _items)
                    if (string.Equals(item.RecordingPath, recordingPath, StringComparison.OrdinalIgnoreCase)) return item;
            return null;
        }

        /// <summary>Puts a failed item (or every failed one, with null) back in line now.</summary>
        public void Retry(ReplayUploadItem only = null)
        {
            lock (_gate)
                foreach (var item in _items)
                {
                    if (only != null && item != only) continue;
                    if (item.State != ReplayUploadState.Failed) continue;
                    item.State = ReplayUploadState.Queued;
                    item.Attempts = 0;
                    item.NextAttemptUtcTicks = 0;
                    item.LastError = string.Empty;
                }
            MarkDirty();
        }

        /// <summary>Queued items whose wait is over, so "Upload all" can start them at once.</summary>
        public void ClearWaits()
        {
            lock (_gate)
                foreach (var item in _items)
                    if (item.State == ReplayUploadState.Queued) item.NextAttemptUtcTicks = 0;
        }

        bool Has(string path)
        {
            lock (_gate)
                foreach (var item in _items)
                    if (string.Equals(item.RecordingPath, path, StringComparison.OrdinalIgnoreCase) ||
                        (item.IsVideoOnly && string.Equals(item.VideoPath, path, StringComparison.OrdinalIgnoreCase)))
                        return true;
            return false;
        }

        static ReplayUploadItem NewItem(string name)
        {
            var settings = ReplayUploaderSettings.instance;
            return new ReplayUploadItem
            {
                Name = name,
                Selected = settings.TickNewReplays,
                AddedUtcTicks = DateTime.UtcNow.Ticks,
                GameVersion = Application.version,
                UnityVersion = Application.unityVersion,
                GitCommit = ReplayGitInfo.Commit,
                GitBranch = ReplayGitInfo.Branch,
                VideoWidth = settings.VideoWidth,
                VideoHeight = settings.VideoHeight,
                VideoFrameRate = settings.FrameRate,
                VideoHud = !settings.HideHud,
            };
        }
    }

    /// <summary>The checkout's commit and branch, read from .git without running git (empty when unknown).</summary>
    static class ReplayGitInfo
    {
        public static string Commit => Read().commit;
        public static string Branch => Read().branch;

        static (string commit, string branch) Read()
        {
            try
            {
                string head = File.ReadAllText(".git/HEAD").Trim();
                if (!head.StartsWith("ref: ")) return (head, string.Empty);
                string reference = head.Substring(5);
                string branch = reference.StartsWith("refs/heads/") ? reference.Substring(11) : reference;
                string loose = Path.Combine(".git", reference);
                if (File.Exists(loose)) return (File.ReadAllText(loose).Trim(), branch);
                string packed = Path.Combine(".git", "packed-refs");
                if (File.Exists(packed))
                    foreach (string line in File.ReadAllLines(packed))
                        if (line.EndsWith(" " + reference)) return (line.Substring(0, line.IndexOf(' ')), branch);
                return (string.Empty, branch);
            }
            catch (IOException)
            {
                return (string.Empty, string.Empty);
            }
            catch (UnauthorizedAccessException)
            {
                return (string.Empty, string.Empty);
            }
        }
    }
}
