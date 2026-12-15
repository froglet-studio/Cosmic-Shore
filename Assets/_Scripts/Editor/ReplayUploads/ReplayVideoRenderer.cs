using System;
using System.IO;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEditor;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Encoder;
using UnityEditor.Recorder.Input;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Renders an MP4 of each replay waiting for a video, outside the match it came from: enters Play mode, waits for
    /// the menu, watches the replay as the match ("replay watch &lt;file&gt;", Docs/REPLAYS.md) on the chase camera behind
    /// the recorded pilot, and has Unity Recorder record the main camera from the replay's Go to its end at a constant
    /// frame rate (game time follows the capture, so a slow frame never drops from the video). One thumbnail is grabbed
    /// a third of the way in. Then the next replay, then back to Edit mode, and the uploads go.
    ///
    /// <para>Its state survives the domain reload entering Play mode does, through SessionState. Writes only into the
    /// Theater's Recordings folder (git-ignored): a reader in Docs/TOOLING.md's terms.</para>
    /// </summary>
    [InitializeOnLoad]
    public static class ReplayVideoRenderer
    {
        enum Phase { Idle = 0, Booting = 1, WaitingForGo = 2, Recording = 3, Leaving = 4 }

        const string KeyBusy = "ReplayUploader.Render.Busy";
        const string KeyPhase = "ReplayUploader.Render.Phase";
        const string KeyFile = "ReplayUploader.Render.File";
        const string KeySince = "ReplayUploader.Render.Since";
        const float BootTimeout = 120f;
        const float GoTimeout = 180f;
        const float SettleSeconds = 3f;

        static RecorderController _recorder;
        static double _thumbnailAt;
        static bool _thumbnailTaken;

        /// <summary>True while a render session holds the editor (uploads wait for it).</summary>
        public static bool IsBusy => SessionState.GetBool(KeyBusy, false);

        /// <summary>The replay being rendered, by its recording's file name.</summary>
        public static string Current => SessionState.GetString(KeyFile, string.Empty);

        static Phase State
        {
            get => (Phase)SessionState.GetInt(KeyPhase, 0);
            set
            {
                SessionState.SetInt(KeyPhase, (int)value);
                SessionState.SetFloat(KeySince, (float)EditorApplication.timeSinceStartup);
            }
        }

        static float Elapsed => (float)EditorApplication.timeSinceStartup - SessionState.GetFloat(KeySince, 0f);

        public static string VideoPathFor(string recordingPath) =>
            Path.Combine(Path.GetDirectoryName(recordingPath) ?? string.Empty, "Videos", Path.GetFileNameWithoutExtension(recordingPath) + ".mp4");

        public static string ThumbnailPathFor(string recordingPath) =>
            Path.ChangeExtension(VideoPathFor(recordingPath), ".jpg");

        static ReplayVideoRenderer()
        {
            EditorApplication.update += Tick;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        /// <summary>Starts a render session when replays are waiting for a video and the editor is free.</summary>
        public static void StartIfWaiting()
        {
            if (IsBusy || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (ReplayUploadQueue.Instance.WaitingForVideo().Count == 0) return;
            SessionState.SetBool(KeyBusy, true);
            State = Phase.Booting;
            ReplayUploadPump.Report("rendering replay videos (Play mode will start and stop by itself)");
            EditorApplication.EnterPlaymode();
        }

        /// <summary>Stops the session; the replay being rendered gets no video and uploads without one.</summary>
        public static void Cancel()
        {
            if (!IsBusy) return;
            StopRecorder();
            FinishCurrent(success: false, note: "Render cancelled");
            EndSession();
        }

        static void OnPlayModeChanged(PlayModeStateChange change)
        {
            // Play mode stopped by hand in the middle of a render: the session ends with it.
            if (change == PlayModeStateChange.ExitingPlayMode && IsBusy && State != Phase.Idle)
            {
                StopRecorder();
                if (!string.IsNullOrEmpty(Current)) FinishCurrent(success: false, note: "Render stopped");
                EndSession(exitPlayMode: false);
            }
        }

        static void Tick()
        {
            if (!IsBusy || !EditorApplication.isPlaying) return;
            switch (State)
            {
                case Phase.Booting: TickBooting(); break;
                case Phase.WaitingForGo: TickWaitingForGo(); break;
                case Phase.Recording: TickRecording(); break;
                case Phase.Leaving: TickLeaving(); break;
            }
        }

        static void TickBooting()
        {
            if (Elapsed > BootTimeout)
            {
                ReplayUploadPump.Report("rendering stopped: the game never reached the menu (start Play from the boot scene)", error: true);
                FailAllWaiting("Render failed: the game did not boot");
                EndSession();
                return;
            }
            // The replay command exists once the app has booted (ReplayService registers it).
            bool ready = false;
            foreach (string name in DiagnosticsHUD.CommandNames)
                if (name == "replay") { ready = true; break; }
            if (!ready || Elapsed < SettleSeconds || ReplayMatch.IsActive) return;

            var next = ReplayUploadQueue.Instance.WaitingForVideo();
            if (next.Count == 0)
            {
                EndSession();
                return;
            }
            var item = next[0];
            string file = Path.GetFileName(item.RecordingPath);
            SessionState.SetString(KeyFile, file);
            string answer = DiagnosticsHUD.RunCommand($"replay watch {file}");
            if (answer == null || !answer.StartsWith("watching"))
            {
                FinishCurrent(success: false, note: $"Render failed: {answer}");
                State = Phase.Booting;
                return;
            }
            item.Activity = "Rendering";
            State = Phase.WaitingForGo;
        }

        static void TickWaitingForGo()
        {
            if (ReplayMatch.IsPlaying)
            {
                StartRecorder();
                State = Phase.Recording;
                return;
            }
            if (Elapsed > GoTimeout || !ReplayMatch.IsActive)
            {
                FinishCurrent(success: false, note: "Render failed: the replay never started");
                State = Phase.Leaving;
            }
        }

        static void TickRecording()
        {
            if (!_thumbnailTaken && EditorApplication.timeSinceStartup >= _thumbnailAt) TakeThumbnail();
            float limit = (ReplayMatch.Recording?.Duration ?? 600f) * 3f + 120f;
            if (ReplayMatch.IsPlaying && Elapsed < limit) return;
            StopRecorder();
            FinishCurrent(success: File.Exists(VideoPathForCurrent()), note: null);
            State = Phase.Leaving;
        }

        static void TickLeaving()
        {
            // Back on the menu (the replay returns there by itself), then the next one.
            if (ReplayMatch.IsActive && Elapsed < 60f) return;
            State = Phase.Booting;
        }

        static string RecordingPathForCurrent()
        {
            foreach (var item in ReplayUploadQueue.Instance.WaitingForVideo())
                if (Path.GetFileName(item.RecordingPath) == Current) return item.RecordingPath;
            return string.Empty;
        }

        static string VideoPathForCurrent()
        {
            string recording = RecordingPathForCurrent();
            return string.IsNullOrEmpty(recording) ? string.Empty : VideoPathFor(recording);
        }

        static void StartRecorder()
        {
            var settings = ReplayUploaderSettings.instance;
            string video = VideoPathForCurrent();
            Directory.CreateDirectory(Path.GetDirectoryName(video) ?? ".");

            var controllerSettings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
            var movie = ScriptableObject.CreateInstance<MovieRecorderSettings>();
            movie.name = "Replay Uploader";
            movie.Enabled = true;
            movie.EncoderSettings = new CoreEncoderSettings
            {
                Codec = CoreEncoderSettings.OutputCodec.MP4,
                EncodingQuality = CoreEncoderSettings.VideoEncodingQuality.High,
            };
            movie.CaptureAudio = false;
            movie.ImageInputSettings = new CameraInputSettings
            {
                Source = ImageSource.MainCamera,
                OutputWidth = settings.VideoWidth,
                OutputHeight = settings.VideoHeight,
                CaptureUI = !settings.HideHud,
            };
            movie.OutputFile = Path.ChangeExtension(video, null);
            controllerSettings.AddRecorderSettings(movie);
            controllerSettings.SetRecordModeToManual();
            controllerSettings.FrameRatePlayback = FrameRatePlayback.Constant;
            controllerSettings.FrameRate = settings.FrameRate;
            controllerSettings.CapFrameRate = true;

            _recorder = new RecorderController(controllerSettings);
            _recorder.PrepareRecording();
            _recorder.StartRecording();
            float duration = ReplayMatch.Recording?.Duration ?? 30f;
            _thumbnailAt = EditorApplication.timeSinceStartup + Mathf.Min(duration / 3f, 20f);
            _thumbnailTaken = false;
        }

        static void StopRecorder()
        {
            if (_recorder == null) return;
            if (_recorder.IsRecording()) _recorder.StopRecording();
            _recorder = null;
        }

        static void TakeThumbnail()
        {
            _thumbnailTaken = true;
            var camera = Camera.main;
            string path = ThumbnailPathFor(RecordingPathForCurrent());
            if (!camera || string.IsNullOrEmpty(path)) return;
            const int width = 1280, height = 720;
            var rt = RenderTexture.GetTemporary(width, height, 24);
            var previous = camera.targetTexture;
            var active = RenderTexture.active;
            var image = new Texture2D(width, height, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = rt;
                camera.Render();
                RenderTexture.active = rt;
                image.ReadPixels(new Rect(0, 0, width, height), 0, 0);
                image.Apply();
                File.WriteAllBytes(path, image.EncodeToJPG(90));
            }
            finally
            {
                camera.targetTexture = previous;
                RenderTexture.active = active;
                RenderTexture.ReleaseTemporary(rt);
                UnityEngine.Object.DestroyImmediate(image);
            }
        }

        /// <summary>Hands the replay being rendered back to the upload queue, with its video or without one.</summary>
        static void FinishCurrent(bool success, string note)
        {
            string recording = RecordingPathForCurrent();
            SessionState.SetString(KeyFile, string.Empty);
            if (string.IsNullOrEmpty(recording)) return;
            var queue = ReplayUploadQueue.Instance;
            var item = queue.FindByRecording(recording);
            if (item == null) return;
            lock (queue.Gate)
            {
                if (success)
                {
                    item.VideoPath = VideoPathFor(recording);
                    string thumb = ThumbnailPathFor(recording);
                    item.ThumbnailPath = File.Exists(thumb) ? thumb : string.Empty;
                    var settings = ReplayUploaderSettings.instance;
                    item.VideoWidth = settings.VideoWidth;
                    item.VideoHeight = settings.VideoHeight;
                    item.VideoFrameRate = settings.FrameRate;
                    item.VideoHud = !settings.HideHud;
                    item.VideoNote = $"Rendered {settings.VideoHeight}p{settings.FrameRate}";
                }
                else
                {
                    item.VideoNote = note ?? "Render failed";
                }
                item.Activity = string.Empty;
                item.State = ReplayUploadState.Queued;
            }
            queue.MarkDirty();
            queue.SaveIfDirty();
        }

        static void FailAllWaiting(string note)
        {
            var queue = ReplayUploadQueue.Instance;
            lock (queue.Gate)
                foreach (var item in queue.WaitingForVideo())
                {
                    item.VideoNote = note;
                    item.State = ReplayUploadState.Queued;
                }
            queue.MarkDirty();
        }

        static void EndSession(bool exitPlayMode = true)
        {
            SessionState.SetBool(KeyBusy, false);
            SessionState.SetInt(KeyPhase, (int)Phase.Idle);
            SessionState.SetString(KeyFile, string.Empty);
            ReplayUploadQueue.Instance.SaveIfDirty();
            if (exitPlayMode && EditorApplication.isPlaying) EditorApplication.ExitPlaymode();
            ReplayUploadPump.Report("rendering finished; uploads continue");
        }
    }
}
