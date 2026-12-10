#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// A development build records itself the way the Editor does (<c>PerfAutoCapture</c>; Yash, 2026-12-03: "when I
    /// test in playing in editor / build, you get recorded data"). Each scene is recorded once per run at the
    /// <see cref="PerfCaptureSchedule"/> times with the HUD's <c>capture</c> command (diag 15 s, renderers, cells; a
    /// build has no Profiler hierarchy), labelled <c>&lt;label&gt;-build</c> so the sweep never keys a build's record
    /// with an Editor's. The lava lamp (Menu_Main) is recorded as S2 at one, four and eight minutes, every other scene
    /// under its own name after <see cref="PerfCaptureSchedule.DefaultAfterSeconds"/>.
    ///
    /// <para>The files land in <see cref="DiagnosticsHUD.OutputDirectory"/> (Documents/CosmicShore Diagnostics on a
    /// PC), the folder the Editor's after-play send carries to <c>bugledger/&lt;user&gt;</c> and
    /// <c>Tools/Build/perf_hunt.py trend</c> reads. Runs only while the development diagnostics are on
    /// (<see cref="DevDiagnostics"/>, the default in a development build), never in the Editor and never in a release
    /// build. Off for one run with the launch argument <c>-noperfcapture</c> (a timed bench that must not be
    /// disturbed by the record's renderer census).</para>
    /// </summary>
    public sealed class PlayerPerfAutoCapture : MonoBehaviour
    {
        const string BuildSuffix = "-build";
        const string OffArg = "-noperfcapture";
        const string MenuScene = "Menu_Main";
        const string MenuLabel = "S2";
        const float MenuRecordSeconds = 480f;
        static readonly HashSet<string> SkippedScenes = new(StringComparer.OrdinalIgnoreCase) { "Bootstrap", "Authentication" };

        readonly HashSet<string> _taken = new(StringComparer.OrdinalIgnoreCase);
        string _scene;
        float _sceneSince;
        float _nextCheck;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Spawn()
        {
            if (Application.isEditor || HasArg(OffArg)) return;
            var go = new GameObject("[PlayerPerfAutoCapture]");
            DontDestroyOnLoad(go);
            go.AddComponent<PlayerPerfAutoCapture>();
        }

        void Update()
        {
            float now = Time.realtimeSinceStartup;
            if (now < _nextCheck) return;
            _nextCheck = now + 1f;
            try
            {
                Tick(now);
            }
            catch (Exception)
            {
                // A measurement must never break a play test.
            }
        }

        void Tick(float now)
        {
            string scene = SceneManager.GetActiveScene().name;
            if (scene != _scene)
            {
                _scene = scene;
                _sceneSince = now;
            }
            if (string.IsNullOrEmpty(scene) || SkippedScenes.Contains(scene) || !DevDiagnostics.Enabled) return;
            if (PhoneBenchRunner.Active) return;   // the unattended bench takes its own captures
            if (DiagnosticsHUD.CaptureRunning || DiagnosticsHUD.DiagRunning) return;

            var (recordLabel, recordAfter) = Target(scene);
            if (!PerfCaptureSchedule.Next(_taken, scene, recordLabel, recordAfter, BuildSuffix, out string label, out float after)) return;
            if (now - _sceneSince < after) return;

            DiagnosticsHUD.RunConsole($"{DiagnosticsHUD.CaptureCommand} {label} {PerfCaptureSchedule.CaptureSeconds}");
            // The HUD spawns a moment into a scene; a capture it did not take is tried again next second.
            if (DiagnosticsHUD.CaptureRunning) _taken.Add(PerfCaptureSchedule.Key(scene, label));
        }

        /// <summary>The record's label and time for <paramref name="scene"/>: the lava lamp is S2 at eight minutes, as in
        /// <c>Docs/perf/status.json</c>, which a build does not carry; any other scene its own name.</summary>
        public static (string label, float after) Target(string scene) =>
            string.Equals(scene, MenuScene, StringComparison.OrdinalIgnoreCase)
                ? (MenuLabel, MenuRecordSeconds)
                : (scene, PerfCaptureSchedule.DefaultAfterSeconds);

        static bool HasArg(string arg)
        {
            foreach (string a in Environment.GetCommandLineArgs())
                if (string.Equals(a, arg, StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }
    }
}
#endif
