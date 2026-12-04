using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEditor;
using UnityEditor.Compilation;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Performance captures with no button (Yash, 2026-10-15: "captures should happen automatic, no Capture button").
    /// Docs/DIAGNOSTICS.md § "The Bug Hunt &amp; Performance badge"; Docs/PERFORMANCE_OPTIMIZATION.md §4.6.
    ///
    /// <para>In Editor Play mode, once per scene per play session (plus the early capture below), after the scene has run long enough to be the state
    /// the record measures, this runs the HUD's <c>capture &lt;label&gt; 15</c> by itself: burst, diag 15 s, the
    /// Profiler hierarchy (prof switches Profiler recording on for its 180 frames and back off; no window needed),
    /// renderers, cells, one JSON. The scenario table comes from <c>Docs/perf/status.json</c> (written by
    /// <c>Tools/Build/perf_hunt.py</c>: scene, label, afterSeconds), so a scenario scene gets its record label (S2,
    /// SkimRace, S5) at its record time; any other gameplay scene is captured under its own name after
    /// <see cref="DefaultAfterSeconds"/>. When Play stops, <see cref="BugHuntAutoSend"/> sends the new file to
    /// <c>bugledger/&lt;user&gt;</c> with no question; the daily sweep judges it.</para>
    ///
    /// <para>Skipped, and said so on the badge: a paused editor, the boot scenes. Costs the play session one 15 s
    /// sampling window, a 180-frame Profiler recording and one renderer census per scene, so the person may see a
    /// short hitch at the end of it. Off on this machine with the EditorPrefs key <see cref="OffKey"/> (no UI by
    /// design).</para>
    ///
    /// <para><b>In Debug code optimization it writes a light record instead of standing down</b> (Yash, 2026-12-01):
    /// <c>diag &lt;label&gt;-debug 15</c>, the frame statistics, per-system timings, stuck frames and the machine
    /// block, with no Profiler recording and no census. C# runs ~5x slower in Debug, so the sweep never compares the
    /// record with a baseline; it exists because an editor left in Debug is the one most likely to stutter and used
    /// to send nothing (one collaborator's branch held 498 load reports and no capture), so nobody could say what
    /// its stuck frames were made of. Docs/DIAGNOSTICS.md § "The machine block".</para>
    ///
    /// <para>A scene whose record time is longer than four minutes (Menu_Main's S2 waits 8 minutes) is also captured at
    /// one and four minutes under their own labels (<c>S2-1min</c>, <c>S2-4min</c>), so a shorter play test still sends
    /// something (Yash, 2026-10-18; the 1-minute one 2026-12-03). <see cref="PerfCaptureSchedule"/> holds the times, shared
    /// with a development build's own auto-capture (<see cref="PlayerPerfAutoCapture"/>). The sweep keys baselines by
    /// scene and label, so an early capture never stands in for the record's.</para>
    ///
    /// <para><b>Slow captures</b> (Shombith, 2026-11-17: the voyage fell to 10 FPS by its fourth cell and 2 FPS on the
    /// way home, and "I am not typing anything"): whenever a gameplay scene's frame rate stays under
    /// <see cref="SlowFps"/> for <see cref="SlowHoldSeconds"/>, the same capture runs by itself under
    /// <c>&lt;scene&gt;-slow</c>; if it then falls under half of that capture's rate it runs once more as
    /// <c>&lt;scene&gt;-slower</c>. At most <see cref="MaxSlowCaptures"/> a scene per play session; sent the same way.</para>
    /// </summary>
    [InitializeOnLoad]
    public static class PerfAutoCapture
    {
        public const string OffKey = "CosmicShore.PerfAutoCapture.Off";
        const float DefaultAfterSeconds = PerfCaptureSchedule.DefaultAfterSeconds;
        const int CaptureSeconds = PerfCaptureSchedule.CaptureSeconds;
        const string DebugSuffix = "-debug";
        static readonly HashSet<string> SkippedScenes = new(StringComparer.OrdinalIgnoreCase) { "Bootstrap", "Authentication" };

        [Serializable] class Scenario { public string label; public string scene; public float afterSeconds; }
        [Serializable] class Status { public Scenario[] scenarios; }

        static readonly HashSet<string> s_captured = new(StringComparer.OrdinalIgnoreCase);
        static string s_scene;
        static double s_sceneSince;
        static double s_nextCheck;
        static Scenario[] s_scenarios;

        const float SlowFps = 20f;
        const float SlowHoldSeconds = 6f;
        const int MaxSlowCaptures = 2;
        static int s_slowCaptures;
        static float s_slowCeiling = SlowFps;
        static double s_slowSince = -1;
        static int s_lastFrame = -1;
        static double s_lastFrameAt;

        /// <summary>One line for the badge: what the editor will capture next, or why it will not.</summary>
        public static string StatusLine { get; private set; } = "";

        static bool Enabled => !EditorPrefs.GetBool(OffKey, false);

        static PerfAutoCapture()
        {
            if (Application.isBatchMode) return;
            EditorApplication.playModeStateChanged += change =>
            {
                if (change != PlayModeStateChange.EnteredPlayMode) return;
                s_captured.Clear();
                s_scene = null;
                s_scenarios = ReadScenarios();
                ResetSlow();
                StatusLine = "";
            };
            EditorApplication.update += Tick;
        }

        static void Tick()
        {
            if (!EditorApplication.isPlaying || !Enabled) { if (!EditorApplication.isPlaying) StatusLine = ""; return; }
            double now = EditorApplication.timeSinceStartup;
            if (now < s_nextCheck) return;
            s_nextCheck = now + 1.0;

            try
            {
                string scene = SceneManager.GetActiveScene().name;
                if (scene != s_scene) { s_scene = scene; s_sceneSince = now; ResetSlow(); }
                if (string.IsNullOrEmpty(scene) || SkippedScenes.Contains(scene)) { StatusLine = ""; return; }
                if (TickSlow(scene, now)) return;

                var (recordLabel, recordAfter) = Target(scene);
                // In Debug every label carries the suffix, so a switch to Release mid-session still gets its capture.
                bool debug = DebugCode;
                string suffix = debug ? DebugSuffix : "";
                // The early captures first (when the record waits longer than them), then the record's own.
                if (!PerfCaptureSchedule.Next(s_captured, scene, recordLabel, recordAfter, suffix, out string label, out float after))
                {
                    StatusLine = $"Auto-capture: {label} done this session.";
                    return;
                }
                bool early = PerfCaptureSchedule.IsEarly(label, recordLabel, suffix);
                if (EditorApplication.isPaused || DiagnosticsHUD.CaptureRunning || DiagnosticsHUD.DiagRunning) return;

                double left = after - (now - s_sceneSince);
                if (left > 0)
                {
                    StatusLine = debug
                        ? $"Auto-capture: {label} in {(int)left / 60}:{(int)left % 60:00} (a light record: Code Optimization is Debug, press Release for the full capture)."
                        : $"Auto-capture: {label} in {(int)left / 60}:{(int)left % 60:00}.";
                    return;
                }

                if (!StartCapture(label, debug)) return;
                s_captured.Add(PerfCaptureSchedule.Key(scene, label));
                StatusLine = debug
                    ? $"Auto-capture: {label} running (15 s, a light record in Debug). Stop Play and it goes to Claude by itself."
                    : early
                    ? $"Auto-capture: {label} running; {recordLabel} follows at {(int)recordAfter / 60} min. Stop Play once it finishes and it goes to Claude by itself."
                    : $"Auto-capture: {label} running (15 s, then the Profiler). Stop Play and it goes to Claude by itself.";
            }
            catch (Exception e)
            {
                // A measurement must never break a play test.
                StatusLine = $"Auto-capture failed: {e.GetType().Name}";
            }
        }

        static bool DebugCode => CompilationPipeline.codeOptimization == CodeOptimization.Debug;

        /// <summary>
        /// Starts the capture for <paramref name="label"/>; in Debug the light record (<c>diag</c> alone: no
        /// Profiler recording, no census). False when the HUD did not take it: it spawns a moment into Play, so the
        /// caller tries again next second.
        /// </summary>
        static bool StartCapture(string label, bool debug)
        {
            if (debug)
            {
                DiagnosticsHUD.RunConsole($"{DiagnosticsHUD.DiagCommand} {label} {CaptureSeconds}");
                return DiagnosticsHUD.DiagRunning;
            }
            string answer = DiagnosticsHUD.RunConsole($"{DiagnosticsHUD.CaptureCommand} {label} {CaptureSeconds}");
            return DiagnosticsHUD.CaptureRunning || answer == null ||
                   !answer.StartsWith("no DiagnosticsHUD", StringComparison.Ordinal);
        }

        static void ResetSlow()
        {
            s_slowCaptures = 0;
            s_slowCeiling = SlowFps;
            s_slowSince = -1;
            s_lastFrame = -1;
        }

        /// <summary>The slow capture: frames counted over the last check (about a second of wall time), a capture once
        /// the rate has held under the ceiling for <see cref="SlowHoldSeconds"/>. True when it started one.</summary>
        static bool TickSlow(string scene, double now)
        {
            int frame = Time.frameCount;
            if (s_lastFrame < 0 || EditorApplication.isPaused || DiagnosticsHUD.CaptureRunning || DiagnosticsHUD.DiagRunning)
            {
                s_lastFrame = frame;
                s_lastFrameAt = now;
                s_slowSince = -1;
                return false;
            }
            double span = now - s_lastFrameAt;
            if (span < 0.5) return false;
            float fps = (float)((frame - s_lastFrame) / span);
            s_lastFrame = frame;
            s_lastFrameAt = now;
            if (s_slowCaptures >= MaxSlowCaptures || now - s_sceneSince < 20.0 || fps >= s_slowCeiling)
            {
                s_slowSince = -1;
                return false;
            }
            if (s_slowSince < 0) s_slowSince = now;
            if (now - s_slowSince < SlowHoldSeconds) return false;

            bool debug = DebugCode;
            string label = scene + (s_slowCaptures == 0 ? "-slow" : "-slower") + (debug ? DebugSuffix : "");
            if (!StartCapture(label, debug)) return false;
            s_slowCaptures++;
            s_slowCeiling = Mathf.Max(1f, fps * 0.5f);
            s_slowSince = -1;
            StatusLine = $"Auto-capture: {label} running ({fps:0} FPS held under the line). Stop Play and it goes to Claude by itself.";
            return true;
        }

        static (string label, float after) Target(string scene)
        {
            if (s_scenarios != null)
                foreach (var s in s_scenarios)
                    if (s != null && string.Equals(s.scene, scene, StringComparison.OrdinalIgnoreCase) && !string.IsNullOrEmpty(s.label))
                        return (s.label, s.afterSeconds > 0f ? s.afterSeconds : DefaultAfterSeconds);
            return (scene, DefaultAfterSeconds);
        }

        static Scenario[] ReadScenarios()
        {
            try
            {
                string path = Path.Combine(Path.GetDirectoryName(Application.dataPath) ?? ".", "Docs", "perf", "status.json");
                return File.Exists(path) ? JsonUtility.FromJson<Status>(File.ReadAllText(path))?.scenarios : null;
            }
            catch (Exception)
            {
                return null;   // unknown scenarios: every scene is captured under its own name
            }
        }
    }
}
