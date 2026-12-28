using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>The height of the videos the Replay Uploader renders (16:9 at that height).</summary>
    public enum ReplayVideoResolution
    {
        P720 = 720,
        P1080 = 1080,
        P1440 = 1440,
        P2160 = 2160,
    }

    /// <summary>
    /// Machine-local settings for the Editor-only Replay Uploader (Tools/ReplayUploads/README.md).
    ///
    /// Lives under <c>UserSettings/</c> (gitignored) per the Docs/TOOLING.md authoring contract: each developer has
    /// their own upload key and their own choices. The key is a personal Worker key, never an R2 credential, and it is
    /// never committed. Edited from FrogletTools > Services > Replay Uploader.
    /// </summary>
    [FilePath("UserSettings/ReplayUploaderSettings.asset", FilePathAttribute.Location.ProjectFolder)]
    public sealed class ReplayUploaderSettings : ScriptableSingleton<ReplayUploaderSettings>
    {
        [SerializeField, Tooltip("The replay Worker's address, e.g. https://replays-api.example.com (Tools/ReplayUploads/README.md).")]
        string serverUrl = "";

        [SerializeField, Tooltip("This developer's personal upload key, made by the Worker's scripts/make_key.mjs. Kept in UserSettings/, never committed.")]
        string uploadKey = "";

        [SerializeField, Tooltip("Record every match played in this editor, even while the game's Record Matches switch is off. Player builds are never affected.")]
        bool recordInEditor = true;

        [SerializeField, Tooltip("After each Play session, queue every new replay (and its video) and start uploading it.")]
        bool uploadAllAfterEachPlay = true;

        [SerializeField, Tooltip("Upload on background threads while you keep working. Off: uploads run only when you press Upload all.")]
        bool uploadInBackground = true;

        [SerializeField, Tooltip("New replays start ticked, so they render and upload by themselves. Off: new replays wait until you tick them.")]
        bool tickNewReplays = true;

        [SerializeField, Tooltip("Keep uploading while in Play mode. Off: uploads pause during Play so the game keeps every frame.")]
        bool uploadWhilePlaying = false;

        [SerializeField, Tooltip("Record a real MP4 of each match while you play it (Unity Recorder, the camera you see). The editor's frame rate drops while it records. Only once the server and key are set; on a PC with built-in graphics the video is rendered after Play instead.")]
        bool recordVideoWhilePlaying = true;

        [SerializeField, Range(0, 60), Tooltip("While a match is filmed live, stop the film when the game runs under this many frames a second for 3 seconds; the replay is rendered after Play instead. Filming reads a picture back from the GPU every frame, and on 2026-12-22 a slow match froze for over a minute in that step and lost its online session (Docs/PartySystem/BUGS.md B45). 0: never stop.")]
        int liveVideoMinFps = 20;

        [SerializeField, Tooltip("Render an MP4 of each new replay after Play mode ends (the replay plays back on the chase camera while Unity Recorder records it).")]
        bool renderVideoAfterPlay = true;

        [SerializeField, Tooltip("The rendered video's resolution. 1080p unless you choose otherwise.")]
        ReplayVideoResolution resolution = ReplayVideoResolution.P1080;

        [SerializeField, Range(24, 120), Tooltip("The rendered video's frame rate.")]
        int frameRate = 60;

        [SerializeField, Tooltip("Leave the game's on-screen UI out of the video.")]
        bool hideHud = true;

        [SerializeField, Tooltip("List replays that are fully uploaded (data and video). Off: the queue shows only what still has work left.")]
        bool showUploaded = false;

        [SerializeField, Range(1, 4), Tooltip("Files uploaded at the same time.")]
        int maxParallelUploads = 2;

        [SerializeField, Range(8, 90), Tooltip("Size of each upload part in MB. A file larger than one part is sent in parts and resumes from the last finished part.")]
        int partSizeMb = 16;

        [SerializeField, Range(1, 20), Tooltip("Tries for one file before it is marked failed (it can still be retried by hand).")]
        int maxAttempts = 8;

        public string ServerUrl { get => serverUrl; set => serverUrl = (value ?? "").Trim().TrimEnd('/'); }
        public string UploadKey { get => uploadKey; set => uploadKey = (value ?? "").Trim(); }
        public bool RecordInEditor { get => recordInEditor; set => recordInEditor = value; }
        public bool UploadAllAfterEachPlay { get => uploadAllAfterEachPlay; set => uploadAllAfterEachPlay = value; }
        public bool UploadInBackground { get => uploadInBackground; set => uploadInBackground = value; }
        public bool RecordVideoWhilePlaying { get => recordVideoWhilePlaying; set => recordVideoWhilePlaying = value; }
        public int LiveVideoMinFps { get => liveVideoMinFps; set => liveVideoMinFps = Mathf.Clamp(value, 0, 60); }
        public bool ShowUploaded { get => showUploaded; set => showUploaded = value; }
        public bool TickNewReplays { get => tickNewReplays; set => tickNewReplays = value; }
        public bool UploadWhilePlaying { get => uploadWhilePlaying; set => uploadWhilePlaying = value; }
        public bool RenderVideoAfterPlay { get => renderVideoAfterPlay; set => renderVideoAfterPlay = value; }
        public ReplayVideoResolution Resolution { get => resolution; set => resolution = value; }
        public int FrameRate { get => frameRate; set => frameRate = Mathf.Clamp(value, 24, 120); }
        public bool HideHud { get => hideHud; set => hideHud = value; }
        public int MaxParallelUploads { get => maxParallelUploads; set => maxParallelUploads = Mathf.Clamp(value, 1, 4); }
        public int PartSizeMb { get => partSizeMb; set => partSizeMb = Mathf.Clamp(value, 8, 90); }
        public int MaxAttempts { get => maxAttempts; set => maxAttempts = Mathf.Clamp(value, 1, 20); }

        public int VideoHeight => (int)resolution;
        public int VideoWidth => (int)resolution * 16 / 9;
        public bool IsConfigured => !string.IsNullOrEmpty(serverUrl) && !string.IsNullOrEmpty(uploadKey);

        public void SaveNow() => Save(true);
    }
}
