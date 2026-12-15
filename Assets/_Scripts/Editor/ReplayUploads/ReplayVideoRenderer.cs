using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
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
    /// the recorded pilot, and has Unity Recorder record the camera the player looks through from the replay's Go to its end at a constant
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
        const string KeyTotal = "ReplayUploader.Render.Total";
        const string KeyRestart = "ReplayUploader.Render.Restart";
        const string KeyReadyNudged = "ReplayUploader.Render.ReadyNudged";
        /// <summary>No Go this long after the replay loads: the renderer presses the controller's Ready itself.</summary>
        const float ReadyNudgeSeconds = 45f;
        const string MainCameraTag = "MainCamera";
        const float BootTimeout = 180f;
        const float GoTimeout = 180f;
        const float SettleSeconds = 5f;

        static RecorderController _recorder;
        static double _thumbnailAt;
        static bool _thumbnailTaken;
        static readonly Dictionary<Camera, string> _retagged = new();
        static ReplayMatchDirector _director;
        static double _menuSince = -1;
        static ApplicationStateDataVariable _appState;

        /// <summary>The app's phase (the one ApplicationStateData asset the state machine writes).</summary>
        static ApplicationState AppState()
        {
            if (!_appState)
            {
                var found = Resources.FindObjectsOfTypeAll<ApplicationStateDataVariable>();
                _appState = found.Length > 0 ? found[0] : null;
            }
            return _appState && _appState.Value != null ? _appState.Value.State : ApplicationState.None;
        }

        /// <summary>True while a render session holds the editor (uploads wait for it).</summary>
        public static bool IsBusy => SessionState.GetBool(KeyBusy, false);

        /// <summary>The replay being rendered, by its recording's file name.</summary>
        public static string Current => SessionState.GetString(KeyFile, string.Empty);

        /// <summary>Replays this session set out to render (the window's "N of M").</summary>
        public static int SessionTotal => SessionState.GetInt(KeyTotal, 0);

        /// <summary>Replays this session has finished, with or without a video.</summary>
        public static int SessionDone =>
            Math.Max(0, SessionTotal - ReplayUploadQueue.Instance.WaitingForVideo().Count);

        /// <summary>What the render is doing now, for the window.</summary>
        public static string PhaseText => State switch
        {
            Phase.Booting => "Starting the game",
            Phase.WaitingForGo => "Loading the replay",
            Phase.Recording => "Recording",
            Phase.Leaving => "Back to the menu",
            _ => string.Empty,
        };

        /// <summary>How far the replay being recorded is, 0 to 1 (0 before its Go).</summary>
        public static float CurrentProgress
        {
            get
            {
                if (State != Phase.Recording || !ReplayMatch.IsPlaying) return 0f;
                float duration = ReplayMatch.Recording?.Duration ?? 0f;
                if (duration <= 0f) return 0f;
                if (!_director) _director = UnityEngine.Object.FindAnyObjectByType<ReplayMatchDirector>();
                return _director ? Mathf.Clamp01(_director.Position / duration) : 0f;
            }
        }

        /// <summary>Seconds recorded and the replay's length, for the window.</summary>
        public static (float position, float duration) CurrentTimes
        {
            get
            {
                float duration = ReplayMatch.Recording?.Duration ?? 0f;
                return (CurrentProgress * duration, duration);
            }
        }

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
            SessionState.SetInt(KeyTotal, ReplayUploadQueue.Instance.WaitingForVideo().Count);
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
            // Between two replays: each replay gets a fresh Play session, so one that hangs cannot hold the next.
            if (SessionState.GetBool(KeyRestart, false))
            {
                if (change == PlayModeStateChange.EnteredEditMode)
                {
                    SessionState.SetBool(KeyRestart, false);
                    EditorApplication.delayCall += () =>
                    {
                        if (IsBusy && !EditorApplication.isPlayingOrWillChangePlaymode) EditorApplication.EnterPlaymode();
                    };
                }
                return;
            }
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
                ReplayUploadPump.Report($"rendering stopped: the game never reached the main menu (app state {AppState()}; start Play from the boot scene)", error: true);
                FailAllWaiting($"Render failed: the game did not reach the menu (app state {AppState()})");
                EndSession();
                return;
            }
            // Wait for the main menu itself, not only the replay command: the command is registered while the app is
            // still bootstrapping, and a replay launched then is torn down when boot loads Authentication over it.
            if (AppState() != ApplicationState.MainMenu || ReplayMatch.IsActive)
            {
                _menuSince = -1;
                return;
            }
            if (_menuSince < 0) _menuSince = EditorApplication.timeSinceStartup;
            if (EditorApplication.timeSinceStartup - _menuSince < SettleSeconds) return;
            bool ready = false;
            foreach (string name in DiagnosticsHUD.CommandNames)
                if (name == "replay") { ready = true; break; }
            if (!ready) return;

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
                NextReplay();
                return;
            }
            item.Activity = "Rendering";
            SessionState.SetBool(KeyReadyNudged, false);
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
            var director = UnityEngine.Object.FindAnyObjectByType<ReplayMatchDirector>();
            if (Elapsed > ReadyNudgeSeconds && !SessionState.GetBool(KeyReadyNudged, false))
            {
                // The replay's own Ready press did not start it: press the controller's Ready once, as a player would.
                SessionState.SetBool(KeyReadyNudged, true);
                var controller = UnityEngine.Object.FindAnyObjectByType<MiniGameControllerBase>();
                string why = director ? director.StartState : "no replay director";
                ReplayUploadPump.Report($"{Current}: no Go after {ReadyNudgeSeconds:0} s ({why}); pressing Ready", error: true);
                if (controller) controller.OnReadyClicked();
            }
            if (Elapsed > GoTimeout || !ReplayMatch.IsActive)
            {
                string why = director ? director.StartState : "the replay match was gone";
                FinishCurrent(success: false, note: $"Render failed: the replay never started ({why})");
                NextReplay();
            }
        }

        static void TickRecording()
        {
            TagViewCamera();
            if (_recorder != null && !_recorder.IsRecording())
            {
                // The recorder stopped by itself (it logs why): no video from this replay. The match plays out
                // and returns to the menu by itself; the next replay starts from there.
                StopRecorder();
                FinishCurrent(success: false, note: "Render failed: the recorder stopped (see the Console)");
                NextReplay();
                return;
            }
            if (!_thumbnailTaken && EditorApplication.timeSinceStartup >= _thumbnailAt) TakeThumbnail();
            float limit = (ReplayMatch.Recording?.Duration ?? 600f) * 3f + 120f;
            if (ReplayMatch.IsPlaying && Elapsed < limit) return;
            StopRecorder();
            FinishCurrent(success: File.Exists(VideoPathForCurrent()), note: null);
            NextReplay();
        }

        /// <summary>Leaves Play mode after each replay, and comes back in for the next one if any is waiting.</summary>
        static void NextReplay()
        {
            if (ReplayUploadQueue.Instance.WaitingForVideo().Count == 0)
            {
                EndSession();
                return;
            }
            SessionState.SetBool(KeyRestart, true);
            State = Phase.Booting;
            ReplayUploadQueue.Instance.SaveIfDirty();
            EditorApplication.ExitPlaymode();
        }

        static void TickLeaving()
        {
            // Back on the menu (the replay returns there by itself), then the next one.
            if (ReplayMatch.IsActive && Elapsed < 60f) return;
            State = Phase.Booting;
        }

        static string RecordingPathForCurrent()
        {
            foreach (var item in ReplayUploadQueue.Instance.WaitingForVideo(tickedOnly: false))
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
                // MainCamera, resolved every frame, with the camera the player looks through tagged as it
                // (TagViewCamera): in a match the gameplay rig carries no tag and Camera.main is null.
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

            TagViewCamera();
            _director = null;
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
            RestoreCameraTags();
        }

        /// <summary>
        /// Makes the camera the player looks through (<see cref="CameraManager.ViewCamera"/>: the chase rig the replay
        /// drives) the one <c>Camera.main</c> answers, for the recorder. Every other enabled MainCamera-tagged camera is
        /// untagged meanwhile. Only while a render records; <see cref="RestoreCameraTags"/> puts every tag back.
        /// </summary>
        static void TagViewCamera()
        {
            var view = CameraManager.ViewCamera;
            if (!view) return;
            if (!view.CompareTag(MainCameraTag)) Retag(view, MainCameraTag);
            foreach (var camera in Camera.allCameras)
                if (camera != view && camera.CompareTag(MainCameraTag)) Retag(camera, "Untagged");
        }

        static void Retag(Camera camera, string tag)
        {
            if (!_retagged.ContainsKey(camera)) _retagged[camera] = camera.tag;
            camera.tag = tag;
        }

        static void RestoreCameraTags()
        {
            foreach (var pair in _retagged)
                if (pair.Key) pair.Key.tag = pair.Value;
            _retagged.Clear();
        }

        static void TakeThumbnail()
        {
            _thumbnailTaken = true;
            var camera = CameraManager.ViewCamera;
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
                // A video sends the item again (only the new files and the metadata go; the rest is marked done).
                // A failed render leaves an item that was already in the bucket as it was.
                item.State = success || item.UploadedUtcTicks == 0 ? ReplayUploadState.Queued : ReplayUploadState.Uploaded;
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
            SessionState.SetInt(KeyTotal, 0);
            SessionState.SetBool(KeyRestart, false);
            SessionState.SetString(KeyFile, string.Empty);
            ReplayUploadQueue.Instance.SaveIfDirty();
            if (exitPlayMode && EditorApplication.isPlaying) EditorApplication.ExitPlaymode();
            ReplayUploadPump.Report("rendering finished; uploads continue");
        }
    }
}
