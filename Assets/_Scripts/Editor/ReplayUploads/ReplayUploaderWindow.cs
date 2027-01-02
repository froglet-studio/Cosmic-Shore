using System;
using System.IO;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// FrogletTools > Services > Replay Uploader: the queue of replays and videos on their way to the private R2 bucket
    /// (Tools/ReplayUploads/README.md), its buttons and this machine's settings. The work itself runs in
    /// <see cref="ReplayUploadPump"/> and <see cref="ReplayVideoRenderer"/> whether or not this window is open.
    /// A reader in Docs/TOOLING.md's terms: it writes only Library/ and UserSettings/, never an asset.
    /// </summary>
    public sealed class ReplayUploaderWindow : EditorWindow
    {
        Vector2 _scroll;
        bool _showSettings = true;
        string _keyDraft;

        [MenuItem("FrogletTools/Services/Replay Uploader", false, 205)]
        [FrogletTool(FrogletToolCategory.Services, Importance = 3,
            Description = "Uploads replays and their rendered videos to the private replay bucket, in the background.",
            DocPath = "Tools/ReplayUploads/README.md")]
        public static void Open() => GetWindow<ReplayUploaderWindow>("Replay Uploader").Show();

        void OnEnable() => EditorApplication.update += RepaintWhileBusy;
        void OnDisable() => EditorApplication.update -= RepaintWhileBusy;

        double _nextRepaint;
        void RepaintWhileBusy()
        {
            if (EditorApplication.timeSinceStartup < _nextRepaint) return;
            _nextRepaint = EditorApplication.timeSinceStartup + 0.5;
            Repaint();
        }

        void OnGUI()
        {
            var settings = ReplayUploaderSettings.instance;
            var queue = ReplayUploadQueue.Instance;
            var items = queue.Items;

            FrogletEditorPalette.Banner("Replay Uploader",
                "Sends every replay you play in the editor, and its video, to the private replay bucket.",
                FrogletEditorPalette.ColorFor(FrogletToolCategory.Services));

            DrawToolbar(settings);
            DrawRenderProgress();
            DrawCounts(items);
            FrogletEditorPalette.HorizontalRule();

            _scroll = EditorGUILayout.BeginScrollView(_scroll);
            DrawQueue(items);
            FrogletEditorPalette.HorizontalRule();
            DrawSettings(settings);
            EditorGUILayout.EndScrollView();

            DrawFooter();
        }

        void DrawToolbar(ReplayUploaderSettings settings)
        {
            using (new EditorGUILayout.HorizontalScope())
            {
                var pill = GUILayoutUtility.GetRect(210, 22, GUILayout.Width(210), GUILayout.Height(22));
                if (!settings.IsConfigured) FrogletEditorPalette.StatusPill(pill, "NOT SET UP: add server and key", FrogletEditorPalette.Warn);
                else if (ReplayVideoRenderer.IsBusy) FrogletEditorPalette.StatusPill(pill, "RENDERING VIDEOS", FrogletEditorPalette.Info);
                else if (ReplayLiveRecorder.IsRecording) FrogletEditorPalette.StatusPill(pill, "RECORDING THIS MATCH", FrogletEditorPalette.Info);
                else FrogletEditorPalette.StatusPill(pill, $"READY · {ReplayUploadPump.ActiveUploads} UPLOADING", FrogletEditorPalette.Ok);

                GUILayout.FlexibleSpace();
                if (FrogletEditorPalette.ColorButton("Sync local footage", FrogletEditorPalette.Slate, 130,
                        tooltip: "Add every replay in the Recordings folder that is not in the queue yet."))
                    EditorApplication.delayCall += () =>
                    {
                        int added = ReplayUploadQueue.Instance.AddNewReplays(ReplayUploaderSettings.instance.RenderVideoAfterPlay);
                        ReplayUploadPump.Report($"{added} replay{(added == 1 ? "" : "s")} added");
                    };
                if (FrogletEditorPalette.ColorButton("Add video file…", FrogletEditorPalette.Slate, 110,
                        tooltip: "Upload an MP4 of Cosmic Shore footage that has no replay data."))
                    EditorApplication.delayCall += AddVideoByHand;
                if (ReplayVideoRenderer.IsBusy)
                {
                    if (FrogletEditorPalette.ColorButton("Stop rendering", FrogletEditorPalette.Warn, 110))
                        EditorApplication.delayCall += ReplayVideoRenderer.Cancel;
                }
                else if (FrogletEditorPalette.ColorButton("Render videos", FrogletEditorPalette.Slate, 110,
                             tooltip: "Render every ticked replay that has no video yet, uploaded ones included (enters and leaves Play mode by itself, once per replay).",
                             enabled: !EditorApplication.isPlaying))
                    EditorApplication.delayCall += () =>
                    {
                        ReplayUploadQueue.Instance.QueueMissingVideos();
                        ReplayVideoRenderer.StartIfWaiting();
                    };
                if (FrogletEditorPalette.ColorButton("Upload all", FrogletEditorPalette.Ok, 100,
                        tooltip: "Queue every local replay, retry failed ones, and upload now.", enabled: settings.IsConfigured))
                    EditorApplication.delayCall += ReplayUploadPump.UploadAll;
            }

            using (new EditorGUILayout.HorizontalScope())
            {
                EditorGUI.BeginChangeCheck();
                bool after = EditorGUILayout.ToggleLeft(new GUIContent("Upload all after each play",
                    "When a Play session ends, queue its new replays (and render their videos) and upload them."), settings.UploadAllAfterEachPlay, GUILayout.Width(190));
                bool background = EditorGUILayout.ToggleLeft(new GUIContent("Upload in background",
                    "Upload on background threads while you work. Off: only when you press Upload all."), settings.UploadInBackground, GUILayout.Width(170));
                bool live = EditorGUILayout.ToggleLeft(new GUIContent("Record video while I play",
                    "Record a real MP4 of each match as you play it, so it needs no render afterwards. Only once the server and key are set; on a PC with built-in graphics the video is rendered after Play instead."), settings.RecordVideoWhilePlaying, GUILayout.Width(190));
                if (EditorGUI.EndChangeCheck())
                {
                    settings.RecordVideoWhilePlaying = live;
                    settings.UploadAllAfterEachPlay = after;
                    settings.UploadInBackground = background;
                    settings.SaveNow();
                }
            }
            using (new EditorGUI.DisabledScope(!settings.RecordVideoWhilePlaying))
            {
                EditorGUI.BeginChangeCheck();
                int floor = EditorGUILayout.IntSlider(new GUIContent("Stop live video under (fps)",
                    "While a match is filmed, stop the film when the game runs under this many frames a second for 3 seconds; the replay is rendered after Play instead. A slow match that is filmed can freeze in the GPU read-back and lose its online session. 0: never stop."),
                    settings.LiveVideoMinFps, 0, 60);
                if (EditorGUI.EndChangeCheck())
                {
                    settings.LiveVideoMinFps = floor;
                    settings.SaveNow();
                }
            }
        }

        static void DrawCounts(System.Collections.Generic.List<ReplayUploadItem> items)
        {
            int queued = 0, uploading = 0, uploaded = 0, failed = 0, waiting = 0;
            foreach (var item in items)
                switch (item.State)
                {
                    case ReplayUploadState.Queued: queued++; break;
                    case ReplayUploadState.Uploading: uploading++; break;
                    case ReplayUploadState.Uploaded:
                    case ReplayUploadState.AlreadyUploaded: uploaded++; break;
                    case ReplayUploadState.Failed: failed++; break;
                    case ReplayUploadState.WaitingForVideo: waiting++; break;
                }
            using (new EditorGUILayout.HorizontalScope())
            {
                Count("Waiting for video", waiting, FrogletEditorPalette.Muted);
                Count("Queued", queued, FrogletEditorPalette.Muted);
                Count("Uploading", uploading, FrogletEditorPalette.Info);
                Count("Uploaded", uploaded, FrogletEditorPalette.Ok);
                Count("Failed", failed, failed > 0 ? FrogletEditorPalette.Error : FrogletEditorPalette.Muted);
            }
        }

        static void Count(string label, int n, Color accent)
        {
            var r = GUILayoutUtility.GetRect(110, 22, GUILayout.ExpandWidth(true), GUILayout.Height(22));
            FrogletEditorPalette.StatusPill(r, $"{n} {label.ToUpperInvariant()}", accent);
        }

        /// <summary>While videos render: which one of how many, what it is doing, and how far through it is.</summary>
        static void DrawRenderProgress()
        {
            if (!ReplayVideoRenderer.IsBusy) return;
            int total = Mathf.Max(1, ReplayVideoRenderer.SessionTotal);
            int done = Mathf.Min(ReplayVideoRenderer.SessionDone, total);
            float current = ReplayVideoRenderer.CurrentProgress;
            var (position, duration) = ReplayVideoRenderer.CurrentTimes;
            string name = System.IO.Path.GetFileNameWithoutExtension(ReplayVideoRenderer.Current);
            string line = $"Video {Mathf.Min(done + 1, total)} of {total}";
            if (!string.IsNullOrEmpty(name)) line += $" · {name}";
            line += $" · {ReplayVideoRenderer.PhaseText}";
            if (duration > 0f && current > 0f) line += $" {Clock(position)} / {Clock(duration)}";

            GUILayout.Space(4);
            EditorGUILayout.LabelField(line, FrogletEditorPalette.CardBody);
            DrawBar(current, FrogletEditorPalette.Info);
            DrawBar((done + current) / total, FrogletEditorPalette.Ok);
            EditorGUILayout.LabelField("Play mode replays each match to record it. Leave the Game view alone until it finishes.",
                FrogletEditorPalette.CardBodyWrapped);
        }

        static void DrawBar(float fraction, Color fill)
        {
            var bar = GUILayoutUtility.GetRect(100, 6, GUILayout.ExpandWidth(true), GUILayout.Height(6));
            FrogletEditorPalette.DrawRect(bar, FrogletEditorPalette.Surface);
            FrogletEditorPalette.DrawRect(new Rect(bar.x, bar.y, bar.width * Mathf.Clamp01(fraction), bar.height), fill);
            GUILayout.Space(3);
        }

        static string Clock(float seconds) => $"{(int)(seconds / 60f)}:{(int)(seconds % 60f):00}";

        void DrawQueue(System.Collections.Generic.List<ReplayUploadItem> items)
        {
            using (new EditorGUILayout.HorizontalScope())
            {
                EditorGUILayout.LabelField("Queue", FrogletEditorPalette.SectionHeader);
                GUILayout.FlexibleSpace();
                int ticked = 0;
                foreach (var item in items) if (item.Selected) ticked++;
                EditorGUILayout.LabelField($"{ticked} of {items.Count} ticked", FrogletEditorPalette.CardBody, GUILayout.Width(110));
                if (FrogletEditorPalette.ColorButton("Tick all", FrogletEditorPalette.Slate, 70,
                        tooltip: "Render and upload every replay in the queue."))
                    EditorApplication.delayCall += () => ReplayUploadQueue.Instance.SetSelected(null, true);
                if (FrogletEditorPalette.ColorButton("Untick all", FrogletEditorPalette.Slate, 80,
                        tooltip: "Skip every replay until you tick it again. Nothing is deleted."))
                    EditorApplication.delayCall += () => ReplayUploadQueue.Instance.SetSelected(null, false);
            }
            var settings = ReplayUploaderSettings.instance;
            int complete = 0;
            foreach (var item in items) if (item.IsComplete) complete++;
            if (complete > 0)
            {
                bool show = EditorGUILayout.ToggleLeft($"Show uploaded ({complete})", settings.ShowUploaded);
                if (show != settings.ShowUploaded)
                {
                    settings.ShowUploaded = show;
                    settings.SaveNow();
                }
            }
            if (items.Count == 0)
            {
                EditorGUILayout.LabelField("Nothing yet. Play a match, or press Sync local footage.", FrogletEditorPalette.CardBodyWrapped);
                return;
            }
            foreach (var item in items)
            {
                if (item.IsComplete && !settings.ShowUploaded) continue;
                var row = EditorGUILayout.BeginVertical(GUILayout.MinHeight(44));
                FrogletEditorPalette.DrawCard(row, FrogletEditorPalette.SurfaceRaised, FrogletEditorPalette.Surface);
                FrogletEditorPalette.DrawAccentStripe(row, StateColor(item.State));
                GUILayout.Space(4);
                using (new EditorGUILayout.HorizontalScope())
                {
                    GUILayout.Space(8);
                    bool ticked = EditorGUILayout.Toggle(item.Selected, GUILayout.Width(18));
                    if (ticked != item.Selected)
                    {
                        var target = item;
                        EditorApplication.delayCall += () => ReplayUploadQueue.Instance.SetSelected(target, ticked);
                    }
                    using (new EditorGUILayout.VerticalScope(GUILayout.Width(260)))
                    {
                        EditorGUILayout.LabelField(item.Name, FrogletEditorPalette.CardTitle);
                        EditorGUILayout.LabelField(item.Subtitle, FrogletEditorPalette.CardBody);
                    }
                    EditorGUILayout.LabelField(new GUIContent(item.VideoNote, item.VideoNote), FrogletEditorPalette.CardBodyWrapped, GUILayout.Width(200));
                    using (new EditorGUILayout.VerticalScope())
                    {
                        EditorGUILayout.LabelField(StateText(item), FrogletEditorPalette.CardBody);
                        if (item.State == ReplayUploadState.Uploading) DrawBar(item.Progress, FrogletEditorPalette.Info);
                        else if (item.State == ReplayUploadState.WaitingForVideo && item.Activity == "Rendering")
                            DrawBar(ReplayVideoRenderer.CurrentProgress, FrogletEditorPalette.Info);
                    }
                    if (item.State == ReplayUploadState.Failed &&
                        FrogletEditorPalette.ColorButton("Retry", FrogletEditorPalette.Warn, 60))
                    {
                        var target = item;
                        EditorApplication.delayCall += () => ReplayUploadQueue.Instance.Retry(target);
                    }
                    GUILayout.Space(6);
                }
                GUILayout.Space(4);
                EditorGUILayout.EndVertical();
                GUILayout.Space(2);
            }
        }

        static string StateText(ReplayUploadItem item) => item.State switch
        {
            ReplayUploadState.WaitingForVideo or ReplayUploadState.Queued when !item.Selected && item.Activity != "Rendering" =>
                "Unticked · skipped",
            ReplayUploadState.WaitingForVideo => item.Activity == "Rendering" ? "Rendering its video" : "Waits for its video",
            ReplayUploadState.Queued when item.NextAttemptUtcTicks > DateTime.UtcNow.Ticks =>
                $"{item.LastError} · retry in {Math.Max(1, (int)((item.NextAttemptUtcTicks - DateTime.UtcNow.Ticks) / TimeSpan.TicksPerSecond))} s",
            ReplayUploadState.Queued => "Queued",
            ReplayUploadState.Uploading => $"{(string.IsNullOrEmpty(item.Activity) ? "Uploading" : item.Activity)} · {item.Progress * 100f:0}%",
            ReplayUploadState.Uploaded => $"Uploaded · {new DateTime(item.UploadedUtcTicks, DateTimeKind.Utc).ToLocalTime():MMM d HH:mm}",
            ReplayUploadState.AlreadyUploaded => "Already in the bucket",
            ReplayUploadState.Failed => $"Failed: {item.LastError}",
            _ => item.State.ToString(),
        };

        static Color StateColor(ReplayUploadState state) => state switch
        {
            ReplayUploadState.Uploading => FrogletEditorPalette.Info,
            ReplayUploadState.Uploaded => FrogletEditorPalette.Ok,
            ReplayUploadState.AlreadyUploaded => FrogletEditorPalette.Ok,
            ReplayUploadState.Failed => FrogletEditorPalette.Error,
            _ => FrogletEditorPalette.Muted,
        };

        void DrawSettings(ReplayUploaderSettings settings)
        {
            _showSettings = EditorGUILayout.Foldout(_showSettings, "Settings (this machine only, kept in UserSettings/)", true);
            if (!_showSettings) return;

            EditorGUI.BeginChangeCheck();
            string server = EditorGUILayout.TextField(new GUIContent("Upload server", "The replay Worker's address."), settings.ServerUrl);
            _keyDraft ??= settings.UploadKey;
            _keyDraft = EditorGUILayout.PasswordField(new GUIContent("Upload key", "Your personal key from Shombith. Never commit it."), _keyDraft);
            bool record = EditorGUILayout.Toggle(new GUIContent("Record matches in the editor",
                "Record every match in this editor even while the game's Record Matches is off. Player builds are not affected."), settings.RecordInEditor);
            bool render = EditorGUILayout.Toggle(new GUIContent("Render video after Play",
                "Render an MP4 of each replay of the play test that just ended (Play mode starts and stops by itself, once per replay). Only once the server and key are set. Stopping Play, or Stop rendering, stops it for good; Render videos makes the videos left out."), settings.RenderVideoAfterPlay);
            var resolution = (ReplayVideoResolution)EditorGUILayout.EnumPopup(new GUIContent("Recording resolution",
                "Video resolution. 1080p unless you choose otherwise."), settings.Resolution);
            int fps = EditorGUILayout.IntSlider(new GUIContent("Frame rate"), settings.FrameRate, 24, 120);
            bool hideHud = EditorGUILayout.Toggle(new GUIContent("Hide HUD in video"), settings.HideHud);
            bool tickNew = EditorGUILayout.Toggle(new GUIContent("Tick new replays",
                "On: new replays render and upload by themselves. Off: they wait in the queue until you tick them."), settings.TickNewReplays);
            bool whilePlaying = EditorGUILayout.Toggle(new GUIContent("Upload while playing",
                "Off: background uploads pause in Play mode so the game keeps every frame."), settings.UploadWhilePlaying);
            int parallel = EditorGUILayout.IntSlider(new GUIContent("Uploads at once"), settings.MaxParallelUploads, 1, 4);
            int part = EditorGUILayout.IntSlider(new GUIContent("Part size (MB)"), settings.PartSizeMb, 8, 90);
            int attempts = EditorGUILayout.IntSlider(new GUIContent("Tries before failing"), settings.MaxAttempts, 1, 20);
            if (EditorGUI.EndChangeCheck())
            {
                settings.ServerUrl = server;
                settings.UploadKey = _keyDraft;
                settings.RecordInEditor = record;
                settings.RenderVideoAfterPlay = render;
                settings.Resolution = resolution;
                settings.FrameRate = fps;
                settings.HideHud = hideHud;
                settings.UploadWhilePlaying = whilePlaying;
                settings.TickNewReplays = tickNew;
                settings.MaxParallelUploads = parallel;
                settings.PartSizeMb = part;
                settings.MaxAttempts = attempts;
                settings.SaveNow();
                ReplayUploadPump.ApplyRecordOverride();
            }
            EditorGUILayout.LabelField("Videos land beside the replays in Recordings/Videos. Nothing local is ever deleted by the uploader.",
                FrogletEditorPalette.CardBodyWrapped);
        }

        static void DrawFooter()
        {
            if (string.IsNullOrEmpty(ReplayUploadPump.LastMessage)) return;
            var style = new GUIStyle(FrogletEditorPalette.CardBody)
            {
                normal = { textColor = ReplayUploadPump.LastWasError ? FrogletEditorPalette.Warn : FrogletEditorPalette.Muted },
            };
            EditorGUILayout.LabelField(ReplayUploadPump.LastMessage, style);
        }

        static void AddVideoByHand()
        {
            string path = EditorUtility.OpenFilePanel("Add a Cosmic Shore video", "", "mp4");
            if (string.IsNullOrEmpty(path) || !File.Exists(path)) return;
            bool added = ReplayUploadQueue.Instance.AddVideo(path);
            ReplayUploadPump.Report(added ? $"{Path.GetFileName(path)} queued" : $"{Path.GetFileName(path)} is already in the queue");
        }
    }
}
