using System;
using CosmicShore.Editor.Froglet;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEditor;
using UnityEditor.Compilation;
using UnityEditorInternal;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// The Play-time question "what are you testing?" (Yash, 2026-12-04: "a quick pre-test settings for specific test
    /// cases with respective test tools"). Design confirmed on the "Test purpose picker" artifact.
    ///
    /// <para>On the Play press a small modal window asks: Multiplayer, Performance, Game modes, Vessels, AIs or Just
    /// playing (keys 1-6, Enter plays, Enter alone repeats the last choice, Esc cancels Play). The choice
    /// (<see cref="TestPurposeProfilesSO"/>) switches on its verbose log channels (the same switches as FrogletTools &gt;
    /// Toolbox &gt; Logging), opens its overlay (the multiplayer overlay, the AI Diagnose panel), and is marked first on
    /// the run's records (<see cref="TestPurposeRun"/>). When Play stops the channels go back to what the Logging window
    /// had. The recorders that run on every Play (Bug Hunt send, perf auto-capture, net test log, flight records, fun
    /// card) are untouched.</para>
    ///
    /// <para>Release: ticking it in a Debug editor cancels this Play, switches Code Optimization to Release (the scripts
    /// recompile, never during Play) and enters Play by itself when the recompile ends. The editor stays in Release.</para>
    ///
    /// <para>Never asked: batch mode, a launcher that marked the Play as an AI test (<c>AiTestSession</c>), the
    /// Replay Uploader's own render Play (<c>ReplayVideoRenderer.IsBusy</c>), an MPPM
    /// virtual player (it follows the main editor's last choice), an unfocused editor (a script pressed Play) or with
    /// "Ask every Play" off; those reuse the last choice, or change nothing for an automated run
    /// (<see cref="TestPurposeRules.Decide"/>).</para>
    ///
    /// <para>Writes no asset: its state is SessionState and two EditorPrefs (the last choice, and Ask every Play).</para>
    /// </summary>
    [InitializeOnLoad]
    public sealed class TestPurposePicker : EditorWindow
    {
        // EditorPrefs are per machine and shared by every project, which is how an MPPM virtual player reads the main
        // editor's last choice. SessionState is this editor's own and survives the Release recompile.
        const string LastKey = "CosmicShore.TestPurpose.Last";
        const string AskKey = "CosmicShore.TestPurpose.AskEveryPlay";
        const string CurrentKey = "CosmicShore.TestPurpose.Current";
        const string AnsweredKey = "CosmicShore.TestPurpose.Answered";
        const string SavedChannelsKey = "CosmicShore.TestPurpose.SavedChannels";
        const string HasSavedKey = "CosmicShore.TestPurpose.HasSavedChannels";
        const string PlayAfterReloadKey = "CosmicShore.TestPurpose.PlayAfterReload";

        static TestPurposeProfilesSO s_profiles;
        static ThirdEye s_panelOpenedOn;

        // The modal's answer.
        TestPurpose _choice;
        bool _release, _askEvery, _play;

        static TestPurposePicker()
        {
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
            if (SessionState.GetBool(PlayAfterReloadKey, false))
            {
                // The Release recompile this picker asked for has finished: play the run the tester chose.
                SessionState.EraseBool(PlayAfterReloadKey);
                EditorApplication.delayCall += () => EditorApplication.isPlaying = true;
            }
        }

        /// <summary>The last choice, also what a virtual player and an unasked Play use.</summary>
        public static TestPurpose Last
        {
            get => (TestPurpose)Mathf.Clamp(EditorPrefs.GetInt(LastKey, (int)TestPurpose.JustPlaying), 0, (int)TestPurpose.JustPlaying);
            set => EditorPrefs.SetInt(LastKey, (int)value);
        }

        public static bool AskEveryPlay
        {
            get => EditorPrefs.GetBool(AskKey, true);
            set => EditorPrefs.SetBool(AskKey, value);
        }

        /// <summary>The badge's "Test" line.</summary>
        public static string BadgeLine =>
            Profile(Last).Label + (AskEveryPlay ? " (asked at Play)" : " (used at every Play)");

        static TestPurposeProfile Profile(TestPurpose p)
        {
            if (!s_profiles)
            {
                var guids = AssetDatabase.FindAssets("t:" + nameof(TestPurposeProfilesSO));
                if (guids.Length > 0) s_profiles = AssetDatabase.LoadAssetAtPath<TestPurposeProfilesSO>(AssetDatabase.GUIDToAssetPath(guids[0]));
            }
            return s_profiles ? s_profiles.Find(p) : TestPurposeProfilesSO.FindIn(null, p);
        }

        [MenuItem("FrogletTools/Diagnostics/Test Purpose Picker", false, 40)]
        [FrogletTool(FrogletToolCategory.Diagnostics, Importance = 4,
            Description = "Choose what the next play test is for (multiplayer, performance, game modes, vessels, AIs): its log channels and overlays switch on at Play.")]
        static void OpenFromMenu()
        {
            // Outside Play the same window sets the choice without playing.
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            var answer = Ask(playing: false);
            if (answer.HasValue) Last = answer.Value;
        }

        /// <summary>Opens the picker from the badge's Change button.</summary>
        public static void Change() => OpenFromMenu();

        // ── The Play hook ──────────────────────────────────────────────────────────────────────

        static void OnPlayModeChanged(PlayModeStateChange change)
        {
            try
            {
                switch (change)
                {
                    case PlayModeStateChange.ExitingEditMode: OnPlayPressed(); break;
                    case PlayModeStateChange.EnteredPlayMode: OnPlayStarted(); break;
                    case PlayModeStateChange.EnteredEditMode: OnBackInEditMode(); break;
                }
            }
            catch (Exception e)
            {
                // A diagnostics helper must never break Play.
                Debug.LogWarning($"[TestPurposePicker] {change} failed: {e.GetType().Name}: {e.Message}");
            }
        }

        static void OnPlayPressed()
        {
            var decision = TestPurposeRules.Decide(
                batchMode: Application.isBatchMode,
                // The Replay Uploader's render presses Play by itself: its Play is not a play test, and asking here
                // left its session busy for good when the question was closed.
                automatedRun: SessionState.GetString(CosmicShore.Core.AiTestSession.EditorRunnerKey, "").Length > 0
                              || ReplayVideoRenderer.IsBusy,
                answeredThisPress: SessionState.GetBool(AnsweredKey, false),
                virtualPlayer: NetTestLogs.IsClone,
                editorFocused: InternalEditorUtility.isApplicationActive,
                askEveryPlay: AskEveryPlay);
            if (decision == TestPurposeRules.Decision.LeaveAlone) return;

            TestPurpose purpose = SessionState.GetBool(AnsweredKey, false)
                ? (TestPurpose)SessionState.GetInt(CurrentKey, (int)Last)
                : Last;
            if (decision == TestPurposeRules.Decision.Ask)
            {
                var answer = Ask(playing: true, out bool release);
                if (!answer.HasValue)
                {
                    EditorApplication.isPlaying = false;   // Esc or closed: no Play
                    return;
                }
                purpose = answer.Value;
                Last = purpose;
                if (TestPurposeRules.NeedsRecompile(release, CompilationPipeline.codeOptimization == CodeOptimization.Debug))
                {
                    // Recompile first, then play: never a recompile during Play.
                    SessionState.SetInt(CurrentKey, (int)purpose);
                    SessionState.SetBool(AnsweredKey, true);
                    SessionState.SetBool(PlayAfterReloadKey, true);
                    EditorApplication.isPlaying = false;
                    // After every Play handler of this press has run: SceneBootstrapper may have restarted Play from
                    // Bootstrap in the same event, so stop it again before the switch asks for the recompile.
                    EditorApplication.delayCall += () =>
                    {
                        if (EditorApplication.isPlayingOrWillChangePlaymode) EditorApplication.isPlaying = false;
                        CompilationPipeline.codeOptimization = CodeOptimization.Release;
                        Debug.Log("[TestPurposePicker] Release mode: recompiling, then Play starts by itself.");
                    };
                    return;
                }
            }

            SessionState.SetInt(CurrentKey, (int)purpose);
            SessionState.SetBool(AnsweredKey, true);   // SceneBootstrapper may restart this Play: ask once
            ApplyChannels(Profile(purpose));
        }

        static void OnPlayStarted()
        {
            SessionState.EraseBool(AnsweredKey);
            int current = SessionState.GetInt(CurrentKey, -1);
            if (current < 0) return;
            var profile = Profile((TestPurpose)current);
            ApplyChannels(profile);   // again: an editor that reloads the domain at Play reloaded the Logging prefs
            TestPurposeRun.Begin(profile.Tag);
            if (profile.OpenMultiplayerOverlay) MultiplayerDebugOverlay.RequestShow();
            if (profile.OpenAIDiagnose)
            {
                s_panelOpenedOn = null;
                EditorApplication.update -= OpenAIDiagnoseWhenReady;
                EditorApplication.update += OpenAIDiagnoseWhenReady;
            }
        }

        static void OnBackInEditMode()
        {
            EditorApplication.update -= OpenAIDiagnoseWhenReady;
            s_panelOpenedOn = null;
            // The press cancelled for the Release recompile: keep the answer for the Play that follows it.
            if (SessionState.GetBool(PlayAfterReloadKey, false)) return;
            SessionState.EraseInt(CurrentKey);
            SessionState.EraseBool(AnsweredKey);
            if (!SessionState.GetBool(HasSavedKey, false)) return;
            CSDebug.VerboseChannels = (CSLogChannel)SessionState.GetInt(SavedChannelsKey, (int)CSDebug.VerboseChannels);
            SessionState.EraseBool(HasSavedKey);
            SessionState.EraseInt(SavedChannelsKey);
        }

        /// <summary>Sets the run's channels, keeping the Logging window's own once per run so Play stop restores it.</summary>
        static void ApplyChannels(TestPurposeProfile profile)
        {
            if (!SessionState.GetBool(HasSavedKey, false))
            {
                SessionState.SetInt(SavedChannelsKey, (int)CSDebug.VerboseChannels);
                SessionState.SetBool(HasSavedKey, true);
            }
            var logWindow = (CSLogChannel)SessionState.GetInt(SavedChannelsKey, (int)CSDebug.VerboseChannels);
            CSDebug.VerboseChannels = TestPurposeRules.ChannelsFor(profile, logWindow);
        }

        /// <summary>Opens the AI Diagnose panel on each ThirdEye a scene brings, once (the same as pressing F2).</summary>
        static void OpenAIDiagnoseWhenReady()
        {
            if (!EditorApplication.isPlaying) return;
            var eye = ThirdEye.Instance;
            if (!eye || eye == s_panelOpenedOn) return;
            s_panelOpenedOn = eye;
            eye.SetPanel(true);
        }

        // ── The window ─────────────────────────────────────────────────────────────────────────

        static TestPurpose? Ask(bool playing) => Ask(playing, out _);

        static TestPurpose? Ask(bool playing, out bool release)
        {
            var w = CreateInstance<TestPurposePicker>();
            w.titleContent = new GUIContent(playing ? "Play test" : "Test purpose");
            w._choice = Last;
            w._askEvery = AskEveryPlay;
            w._release = Profile(Last).WantsRelease || CompilationPipeline.codeOptimization == CodeOptimization.Release;
            w._playLabel = playing ? "Play" : "Save";
            var size = new Vector2(520f, 250f);
            var main = EditorGUIUtility.GetMainWindowPosition();
            w.position = new Rect(main.center - size * 0.5f, size);
            w.minSize = w.maxSize = size;
            w.ShowModal();   // blocks this Play press until the window closes

            release = w._release;
            AskEveryPlay = w._askEvery;
            return w._play ? w._choice : null;
        }

        string _playLabel = "Play";

        void OnGUI()
        {
            HandleKeys(Event.current);
            var r = new Rect(0, 0, position.width, position.height);
            FrogletEditorPalette.DrawRect(r, FrogletEditorPalette.Surface);
            const float pad = 14f, gap = 8f;
            float x = pad, y = pad, w = position.width - 2f * pad;
            GUI.Label(new Rect(x, y, w, 22f), "What are you testing?", FrogletEditorPalette.Title);
            y += 30f;

            float cell = (w - 2f * gap) / 3f;
            var values = (TestPurpose[])Enum.GetValues(typeof(TestPurpose));
            for (int i = 0; i < values.Length; i++)
            {
                var p = Profile(values[i]);
                var b = new Rect(x + (i % 3) * (cell + gap), y + (i / 3) * (52f + gap), cell, 52f);
                bool selected = values[i] == _choice;
                FrogletEditorPalette.DrawCard(b, selected ? FrogletEditorPalette.SurfaceRaised : FrogletEditorPalette.Surface,
                    selected ? FrogletEditorPalette.Cyan : FrogletEditorPalette.Muted, selected ? 2f : 1f);
                GUI.Label(new Rect(b.x + 8f, b.y + 6f, b.width - 30f, 18f), p.Label, FrogletEditorPalette.CardTitle);
                GUI.Label(new Rect(b.xMax - 20f, b.y + 6f, 16f, 18f), (i + 1).ToString(), FrogletEditorPalette.CardBody);
                GUI.Label(new Rect(b.x + 8f, b.y + 26f, b.width - 12f, 18f), p.Hint, FrogletEditorPalette.CardBody);
                if (GUI.Button(b, GUIContent.none, GUIStyle.none)) Pick(values[i]);
            }
            y += 2f * (52f + gap) + 4f;

            bool debug = CompilationPipeline.codeOptimization == CodeOptimization.Debug;
            _release = GUI.Toggle(new Rect(x, y, 230f, 20f), _release,
                new GUIContent(_release && debug ? " Release mode (recompiles first)" : " Release mode",
                    "C# runs about 5x slower in Debug. Switching recompiles the scripts before Play starts; the editor stays in Release."));
            _askEvery = GUI.Toggle(new Rect(x + 240f, y, 140f, 20f), _askEvery,
                new GUIContent(" Ask every Play", "Off: every Play uses this choice; change it from the Bug Hunt badge or FrogletTools > Diagnostics."));
            if (FrogletEditorPalette.ColorButton(new Rect(position.width - pad - 100f, y - 4f, 100f, 28f), _playLabel,
                    FrogletEditorPalette.Lime, "Enter"))
                Finish(play: true);
        }

        void HandleKeys(Event e)
        {
            if (e.type != EventType.KeyDown) return;
            if (e.keyCode >= KeyCode.Alpha1 && e.keyCode <= KeyCode.Alpha6) Pick((TestPurpose)(e.keyCode - KeyCode.Alpha1));
            else if (e.keyCode >= KeyCode.Keypad1 && e.keyCode <= KeyCode.Keypad6) Pick((TestPurpose)(e.keyCode - KeyCode.Keypad1));
            else if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) Finish(play: true);
            else if (e.keyCode == KeyCode.Escape) Finish(play: false);
            else return;
            e.Use();
        }

        void Pick(TestPurpose p)
        {
            _choice = p;
            if (Profile(p).WantsRelease) _release = true;
            Repaint();
        }

        void Finish(bool play)
        {
            _play = play;
            Close();
        }
    }
}
