#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Text;
using UnityEngine;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// The <c>diag</c> report's answer to "is it the system or the game?" (Yash, 2026-12-01; Docs/DIAGNOSTICS.md
    /// § "The machine block"): what the computer was doing during the run (<see cref="MachineState"/>), and each
    /// stuck frame split into the game's loop, the editor's loop and time neither accounts for
    /// (<see cref="FrameSplit"/>). The whole file is inside the guard, as the HUD's body is.
    /// </summary>
    public partial class DiagnosticsHUD
    {
        const string PlayerLoopMarker = "PlayerLoop";
        const string EditorLoopMarker = "EditorLoop";
        const string GcCollectMarker = "GC.Collect";
        static readonly string[] SplitMarkers = { EditorLoopMarker, GcCollectMarker };

        /// <summary>True while a <c>diag</c> run is recording (a capture's own diag included).</summary>
        public static bool DiagRunning => _instance != null && _instance._recording;

        MachineStateSampler _machineSampler;
        // PlayerLoop is read from the run's own recorder; these two are not among the report's markers.
        readonly MarkerBudgetRecorder _splitRecorder = new();
        float _prevPlayerLoopMs = -1f, _prevEditorLoopMs = -1f, _prevGcMs = -1f;
        DiagSpike _openSpike;   // the last stuck frame, waiting for the frame after it

        /// <summary>At the start of a run, before its warm-up frames, so the cost is in no measured frame.</summary>
        void BeginMachineRun()
        {
            _openSpike = null;
            _prevPlayerLoopMs = _prevEditorLoopMs = _prevGcMs = -1f;
            try
            {
                _machineSampler = MachineStateSampler.Begin();
                _splitRecorder.Start(SplitMarkers, 16);
            }
            catch (Exception e)
            {
                // A measurement of the machine never breaks the run it rides on.
                _machineSampler = null;
                _splitRecorder.Dispose();
                Debug.LogWarning($"[DiagnosticsHUD] the machine block is unavailable this run: {e.Message}");
            }
        }

        /// <summary>
        /// Once per sampled frame. <paramref name="spike"/> is this frame's entry when it is a stuck frame, else null.
        /// A stuck frame takes each loop's largest time over the frame before, itself and the frame after.
        /// </summary>
        void TrackFrameSplit(DiagSpike spike)
        {
            float player = _markerRecorder.LastFrameMs(PlayerLoopMarker);
            float editor = _splitRecorder.LastFrameMs(EditorLoopMarker);
            float gc = _splitRecorder.LastFrameMs(GcCollectMarker);

            if (_openSpike != null)
            {
                CreditSpike(_openSpike, player, editor, gc);
                _openSpike = null;
            }
            if (spike != null)
            {
                spike.playerLoopMs = _prevPlayerLoopMs;
                spike.editorLoopMs = _prevEditorLoopMs;
                spike.gcMs = _prevGcMs;
                CreditSpike(spike, player, editor, gc);   // complete even when the run ends on this frame
                _openSpike = spike;
            }
            _prevPlayerLoopMs = player;
            _prevEditorLoopMs = editor;
            _prevGcMs = gc;
        }

        static void CreditSpike(DiagSpike spike, float playerLoopMs, float editorLoopMs, float gcMs)
        {
            spike.playerLoopMs = FrameSplit.Largest(spike.playerLoopMs, playerLoopMs);
            spike.editorLoopMs = FrameSplit.Largest(spike.editorLoopMs, editorLoopMs);
            spike.gcMs = FrameSplit.Largest(spike.gcMs, gcMs);
            spike.unaccountedMs = FrameSplit.UnaccountedMs(spike.ms, spike.playerLoopMs, spike.editorLoopMs);
            spike.held = FrameSplit.Held(spike.ms, spike.playerLoopMs, spike.editorLoopMs);
        }

        /// <summary>After the run's last frame: the machine block and its suspects into the report.</summary>
        void EndMachineRun(DiagReport report)
        {
            _openSpike = null;
            _splitRecorder.Dispose();
            if (_machineSampler == null) return;
            try
            {
                var machine = _machineSampler.End();
                machine.displayHz = Mathf.RoundToInt((float)Screen.currentResolution.refreshRateRatio.value);
                machine.displayCount = Display.displays.Length;
                report.machine = machine;
                report.machineSuspects = machine.Suspects();
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[DiagnosticsHUD] the machine block could not be read: {e.Message}");
            }
            _machineSampler = null;
        }

        /// <summary>The machine's two lines and the stuck frames' split, for the report's .txt twin.</summary>
        static void AppendMachineTxt(StringBuilder sb, DiagReport report)
        {
            if (report.machine != null) sb.AppendLine(report.machine.Describe());
            if (report.spikes == null || report.spikes.Count == 0) return;

            int game = 0, editor = 0, outside = 0, mixed = 0;
            DiagSpike worst = null;
            foreach (var spike in report.spikes)
            {
                switch (spike.held)
                {
                    case FrameSplit.Game: game++; break;
                    case FrameSplit.Editor: editor++; break;
                    case FrameSplit.Outside: outside++; break;
                    default: mixed++; break;
                }
                if (worst == null || spike.ms > worst.ms) worst = spike;
            }
            sb.AppendLine($"stuck frames: {report.spikes.Count} · held by the game {game} · by the editor {editor} · " +
                          $"by neither {outside} · mixed {mixed} · worst {worst.ms:F0} ms = game {worst.playerLoopMs:F0} + " +
                          $"editor {worst.editorLoopMs:F0} + unaccounted {worst.unaccountedMs:F0} (GC {worst.gcMs:F0}; -1 = not recorded)");
        }
    }
}
#endif
