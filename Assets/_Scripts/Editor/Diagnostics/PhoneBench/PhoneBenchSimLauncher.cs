using System.IO;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// The simulation pass of the phone bench (Docs/perf/PHONE_BENCH.md §2): the SAME job step the phone runs, played in
    /// this editor from Bootstrap, so a step that cannot finish, faults or blows its budget here never reaches the phone.
    /// Run by <c>Tools/Perf/phone_bench.py sim</c>, one editor per step, WITHOUT -batchmode (the Game view must render):
    /// <code>Unity -projectPath &lt;worktree&gt; -executeMethod CosmicShore.Editor.PhoneBenchSimLauncher.Run
    ///   -phoneBenchJob &lt;job.json&gt; -logFile &lt;log&gt;</code>
    /// <see cref="PhoneBenchRunner"/> reads the job from the same argument, runs the step and leaves Play; this class
    /// then exits the editor when Play ends (3 if it could not start); the PC side reads the step result.
    /// A READER tool: it writes nothing but the runner's result files, so it carries no FrogletToolChangeLedger.
    /// </summary>
    [InitializeOnLoad]
    public static class PhoneBenchSimLauncher
    {
        const string ActiveKey = "CosmicShore.PhoneBenchSim.Active";
        const string BootstrapScene = "Assets/_Scenes/Bootstrap.unity";

        static PhoneBenchSimLauncher()
        {
            if (!SessionState.GetBool(ActiveKey, false)) return;
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        public static void Run()
        {
            if (!File.Exists(BootstrapScene)) { Debug.LogError("[PhoneBenchSim] no " + BootstrapScene); EditorApplication.Exit(3); return; }
            SessionState.SetBool(ActiveKey, true);
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
            EditorSceneManager.OpenScene(BootstrapScene);
            EditorApplication.isPlaying = true;
        }

        static void OnPlayModeChanged(PlayModeStateChange change)
        {
            if (change != PlayModeStateChange.EnteredEditMode) return;
            SessionState.SetBool(ActiveKey, false);
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            // The runner wrote phone_bench_step<N>.json before it left Play; the PC side reads it, this only reports.
            Debug.Log("[PhoneBenchSim] Play ended; exiting");
            EditorApplication.Exit(0);
        }
    }
}
