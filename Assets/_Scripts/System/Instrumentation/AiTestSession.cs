using System;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Says whether this play session is an automated or AI-only test, so its analytics never mix with player data
    /// (Yash, 2026-12-02). When it is, <see cref="FrogletAnalyticsSink"/> stamps <c>session_class = "ai-test"</c> on
    /// every event through <see cref="AnalyticsServiceFacade.BuildSinkEnvelope"/>. A person's play is never tagged:
    /// the field is left out entirely, so human events are byte-for-byte what they were.
    ///
    /// <para><b>Only a runner sets it, never a guess.</b> Two sources, both written by the runner that starts the run:</para>
    /// <list type="number">
    /// <item>A launch argument. <see cref="Arg"/> (<c>-csAiTest</c>) is the one any new runner passes. The arguments in
    /// <see cref="RunnerArgs"/> are those existing runners already pass and a person never does: Froglet Compute's
    /// trainer (<c>-frogletTrain</c>, Tools/Compute/unity_run.py, which also passes <c>-csAiTest</c>), the multiplayer
    /// auto-pilot (<c>-csMpAutoHost</c> / <c>-csMpAutoJoin</c>), the Thresher Time soak (<c>-ttSoak</c>), the voyage
    /// smoke, the escort sim and the benchmark build. In the editor they count only in batch mode
    /// (<see cref="ArgumentsApply"/>): a windowed editor's arguments outlive its run.</item>
    /// <item>In the editor, every launcher calls <see cref="MarkNextPlayAsAiTest"/> right before it enters Play (the
    /// Mode Smoke launcher, the two soak launchers, the escort sim and voyage smoke launcher, the AI Training window's
    /// Learn, which Compute's trainer also drives). The mark lasts ONE Play session: it is cleared whenever the editor
    /// returns to Edit mode, so a run that is stopped by hand cannot tag the person's next Play.</item>
    /// </list>
    ///
    /// <para><c>GameDataSO.IsTraining</c> is deliberately NOT a source: the arcade's Training card sets it for a person
    /// practising (Arcade.cs), so it does not mean "no human".</para>
    ///
    /// <para>UGS Analytics is not tagged: every parameter it receives must first be declared in its dashboard Event
    /// Manager (Docs/Analytics/DATA_ARCHITECTURE.md 7.1), which is Shombith's call. Docs/Compute/README.md
    /// "Analytics from automated runs" lists the runs and what is still untagged.</para>
    /// </summary>
    public static class AiTestSession
    {
        /// <summary>The Froglet Analytics envelope field (Docs/Analytics/EVENT_SCHEMA.json common_envelope).</summary>
        public const string Field = "session_class";

        /// <summary>The value an automated or AI-only session carries. A person's session carries no field at all.</summary>
        public const string AiTest = "ai-test";

        /// <summary>The launch argument any automated runner passes to have its session tagged.</summary>
        public const string Arg = "-csAiTest";

        /// <summary>The editor SessionState key <see cref="MarkNextPlayAsAiTest"/> writes. Survives a domain reload on entering Play.</summary>
        public const string EditorRunnerKey = "CosmicShore.Analytics.AiTestRunner";

        /// <summary>Launch arguments that only an automated runner passes, each with the runner it names.</summary>
        public static readonly (string arg, string runner)[] RunnerArgs =
        {
            (Arg, "ai-test"),
            ("-frogletTrain", "froglet-compute"),     // Tools/Compute/unity_run.py
            ("-csMpAutoHost", "mp-auto"),             // MultiplayerAutoArgs.HostArg, Tools/Build/mp_auto.py
            ("-csMpAutoJoin", "mp-auto"),             // MultiplayerAutoArgs.JoinArg
            ("-ttSoak", "thresher-time-soak"),        // ThresherTimeSoakBoot, ThresherTimeSoakLauncher
            ("-voyageSmoke", "voyage-smoke"),         // VoyageSmoke
            ("-arkEscortSim", "ark-escort-sim"),      // ArkEscortSim
            ("-csmbench", "benchmark-build"),         // BenchmarkBuildAutoRunner
        };

        static string _argRunner;
        static bool _argsRead;

        /// <summary>True when this session is an automated or AI-only test.</summary>
        public static bool IsAiTest => Runner != null;

        /// <summary>Which runner tagged the session (for logs and tests), or null for a person's play.</summary>
        public static string Runner
        {
            get
            {
                if (!_argsRead)
                {
                    _argRunner = RunnerFromArgs(SafeArgs());
                    _argsRead = true;
                }
                return Classify(_argRunner, EditorRunner(), ArgumentsApply(Application.isEditor, Application.isBatchMode));
            }
        }

        /// <summary>
        /// Whether the launch line may tag a session. A player's arguments name one run for its whole life. An editor's
        /// last as long as the editor does, and a windowed editor outlives its run: a soak opened with -ttSoak and no
        /// quit flag stays open, and the person's next Play would still read as the soak. So in the editor only a
        /// batch-mode one (no person can press Play) reads them; a windowed run is tagged by its launcher's mark.
        /// </summary>
        public static bool ArgumentsApply(bool isEditor, bool isBatchMode) => !isEditor || isBatchMode;

        /// <summary>The runner a launch line names, or null. Pure, so the tests hold it.</summary>
        public static string RunnerFromArgs(string[] args)
        {
            if (args == null) return null;
            foreach (var (arg, runner) in RunnerArgs)
                if (Array.IndexOf(args, arg) >= 0)
                    return runner;
            return null;
        }

        /// <summary>
        /// The launch argument wins (when <paramref name="argumentsApply"/>), then the editor mark; null when neither says
        /// this is a test.
        /// </summary>
        public static string Classify(string argRunner, string editorRunner, bool argumentsApply) =>
            argumentsApply && !string.IsNullOrEmpty(argRunner) ? argRunner
            : !string.IsNullOrEmpty(editorRunner) ? editorRunner
            : null;

        /// <summary>
        /// Editor only: tags the NEXT Play session as an AI test (call right before <c>EditorApplication.isPlaying = true</c>).
        /// Cleared when the editor returns to Edit mode. Does nothing in a player.
        /// </summary>
        public static void MarkNextPlayAsAiTest(string runner)
        {
#if UNITY_EDITOR
            UnityEditor.SessionState.SetString(EditorRunnerKey, string.IsNullOrEmpty(runner) ? AiTest : runner);
#endif
        }

        static string EditorRunner()
        {
#if UNITY_EDITOR
            return UnityEditor.SessionState.GetString(EditorRunnerKey, "");
#else
            return null;
#endif
        }

#if UNITY_EDITOR
        [UnityEditor.InitializeOnLoadMethod]
        static void ClearOnEditMode()
        {
            UnityEditor.EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            UnityEditor.EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        static void OnPlayModeChanged(UnityEditor.PlayModeStateChange change)
        {
            if (change == UnityEditor.PlayModeStateChange.EnteredEditMode)
                UnityEditor.SessionState.EraseString(EditorRunnerKey);
        }
#endif

        static string[] SafeArgs()
        {
            try { return Environment.GetCommandLineArgs(); }
            catch (NotSupportedException) { return Array.Empty<string>(); }   // WebGL has no command line
        }
    }
}
