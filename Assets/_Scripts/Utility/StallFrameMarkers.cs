// ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
// StallFrameMarkers.cs
// What a frozen frame spent its time on, for FrameStallWatch's "stallFrame" mark.
//
// WHY (B45, Docs/PartySystem/BUGS.md): the two-machine test of 2026-11-20 lost the party to a 21.9 s frame on the
// host's menu, a minute after a return, and the guest froze 8.2 s on its menu 11 s after one. Neither could be
// reproduced on one PC (solo, two players in MPPM, with and without the return drain, 2026-11-21), and the session
// record said only the scene, the focus and the memory. This names the engine work inside the frame: the scene load
// steps, destroys, garbage collection, and which player-loop phase (script updates, physics, rendering) held it.
//
// HOW: one ProfilerRecorder per marker of interest, capacity 1, started the first time the game is online. A
// recorder holds the LAST COMPLETED frame's total. A stall is noticed in the Update after it, and its work can sit
// in either the frame that ended or the start of the next, so the stall reads the recorders twice (the frame it is
// noticed in, and the one after) and adds the two frames' values. Nothing is read on an ordinary frame.
// Never the editor Profiler window (ProfilerDriver): switching it on during a destroy-heavy frame crashed the editor
// on 2026-11-20.
//
// SCRIPTS (2026-12-02, Cleave): Caleb's editor host froze 9.4 s in Cleave and the mark said only
// "Update.ScriptRunBehaviourUpdate 9340 ms"; a one-PC AI-only rerun did not freeze, so the record was all there was.
// In the editor every online session now also records each script's Update, FixedUpdate, LateUpdate, Start and trigger
// callbacks (IncludeScriptMarkers), and the set is topped up a few seconds after each scene opens (Rescan), so a
// marker a new scene's scripts register later is recorded too. A built player keeps only the engine markers unless the
// automatic multiplayer run switches scripts on.
//
// THE NAMES, NOT ONLY THE CONTAINERS (2026-12-31, the return to the menu): in 20 recorded returns the eight longest
// markers were always the engine's nested containers (PlayerLoop > EarlyUpdate.UpdatePreloading > ... > AwakeFromLoad),
// so about 1 s of Start() calls and 1 s of Awake() calls never named a script. Scripts now have their own short list
// after the engine's, Awake and OnEnable are recorded too, and the load report reads the same markers for each of its
// stalls (ReadLastFrame).
//
// A build without the profiler compiled in (a release player) gets no valid recorder, and the mark says so.
// THREAD SAFETY: main-thread only.
// ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Unity.Profiling;
using Unity.Profiling.LowLevel.Unsafe;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The profiler markers a frozen frame spent its time in (see the file header). Fed by
    /// <see cref="FrameStallWatch"/>: <see cref="Fold"/> on the two frames a stall spans, then <see cref="Describe"/>.
    /// </summary>
    public static class StallFrameMarkers
    {
        /// <summary>The player loop's own phases ("Update.ScriptRunBehaviourUpdate", "EarlyUpdate.UpdatePreloading" ...).</summary>
        static readonly string[] PhasePrefixes =
        {
            "Initialization.", "EarlyUpdate.", "FixedUpdate.", "PreUpdate.", "Update.", "PreLateUpdate.", "PostLateUpdate.",
            // TextMeshPro's own steps: the menu generates about 1,900 texts in its first frame (PERF_CHECKUP_2026-12-02).
            "TMP",
        };

        /// <summary>The engine work the B36 / B45 frames were made of (measured with the same recorders, 2026-11-20).</summary>
        static readonly string[] ExactNames =
        {
            "PlayerLoop", "Loading.UpdatePreloading", "Application.Integrate Assets in Background",
            "Application.LoadLevelAsync Integrate", "Loading.AwakeFromLoad", "UnloadScene", "Destroy",
            "GameObject.Deactivate", "GameObject.ActivateAwakeRecursively", "GC.Collect", "Instantiate",
            "Physics.Simulate", "Physics.SyncColliderTransform", "Gfx.WaitForPresentOnGfxThread",
            // The menu's first frame after a return (2026-11-22): one root canvas with about 6,900 graphics.
            "Canvas.SendWillRenderCanvases", "Canvas.BuildBatch", "UGUI.Rendering.UpdateBatches", "Layout",
            "Shader.CreateGPUProgram", "GarbageCollectAssetsProfile",
        };

        /// <summary>A hard ceiling on recorders, so a build with an unexpected marker set cannot start thousands.</summary>
        const int MaxRecorders = 200;

        /// <summary>How many engine markers a mark names. The first six or seven of a scene load are containers of each
        /// other, so a shorter list leaves no room for the layout and text work after them.</summary>
        const int TopCount = 12;

        /// <summary>An engine marker shorter than this share of the stall is left out of the mark.</summary>
        const double MinShareOfStall = 0.05;

        /// <summary>How many scripts a mark names, after the engine's markers.</summary>
        const int TopScriptCount = 6;

        /// <summary>A script shorter than this is left out. Absolute, not a share: a frame of many small Start calls has
        /// no script near 5% of it, and the largest of them is still the one to look at.</summary>
        const long MinScriptNs = 10_000_000;

        /// <summary>
        /// The markers' last-completed-frame values, in nanoseconds. Tests substitute it; null (the default) reads the
        /// recorders, which is empty when none could start.
        /// </summary>
        public static Func<IEnumerable<KeyValuePair<string, long>>> Sample { get; set; }

        static readonly List<KeyValuePair<string, ProfilerRecorder>> s_recorders = new();
        static readonly Dictionary<string, long> s_peak = new();
        static bool s_started;

        /// <summary>
        /// Also record each script's own markers ("PrismRenderService.LateUpdate()", "AIPilot.Update()", see
        /// <see cref="ScriptSuffixes"/>), so a frozen frame names the script and not only the player-loop phase. On in
        /// the editor, where the team's multiplayer tests run (hundreds more recorders, read only on a stall); off in a
        /// built player unless the automatic multiplayer run switches it on before the recorders start.
        /// </summary>
#if UNITY_EDITOR
        public static bool IncludeScriptMarkers = true;
#else
        public static bool IncludeScriptMarkers;
#endif
        const int MaxRecordersWithScripts = 2000;

        /// <summary>The script callbacks whose markers <see cref="IncludeScriptMarkers"/> records: every per-frame
        /// phase a script runs in, and the physics trigger callbacks (a 3.8 s FixedUpdate.PhysicsFixedUpdate frame in
        /// the same Cleave session named no script either).</summary>
        static readonly string[] ScriptSuffixes =
        {
            ".Update()", ".FixedUpdate()", ".LateUpdate()", ".Start()",
            ".OnTriggerEnter()", ".OnTriggerStay()", ".OnTriggerExit()",
        };

        /// <summary>The callbacks a scene load runs once for each object it wakes. Added after
        /// <see cref="ScriptSuffixes"/>, so the recorder ceiling never costs a per-frame callback its place.</summary>
        static readonly string[] LoadScriptSuffixes = { ".Awake()", ".OnEnable()" };

        static readonly HashSet<string> s_seen = new();

        /// <summary>Start the recorders, once. Cheap to call every frame after the first.</summary>
        public static void EnsureStarted()
        {
            if (s_started) return;
            s_started = true;
            AddAvailable();
        }

        /// <summary>
        /// Start recorders for any wanted marker registered since the last scan (a scene's scripts can register theirs
        /// after the recorders started). Only with <see cref="IncludeScriptMarkers"/>: the engine markers exist from
        /// the first frame. FrameStallWatch calls it a few seconds after each scene opens, never per frame.
        /// </summary>
        public static void Rescan()
        {
            if (!s_started || !IncludeScriptMarkers) return;
            AddAvailable();
        }

        static void AddAvailable()
        {
            try
            {
                var handles = new List<ProfilerRecorderHandle>();
                ProfilerRecorderHandle.GetAvailable(handles);
                var loadCallbacks = new List<ProfilerRecorderDescription>();
                foreach (var handle in handles)
                {
                    var description = ProfilerRecorderHandle.GetDescription(handle);
                    if (description.UnitType != ProfilerMarkerDataUnit.TimeNanoseconds) continue;
                    if (!Wanted(description.Name, IncludeScriptMarkers)) continue;
                    if (EndsWithAny(description.Name, LoadScriptSuffixes)) loadCallbacks.Add(description);
                    else Record(description);
                }
                foreach (var description in loadCallbacks) Record(description);
            }
            catch (Exception e)
            {
                // Instrumentation only: a build that cannot record markers says so in the mark.
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                    $"[StallFrameMarkers] No marker recorders on this build ({e.GetType().Name}).");
            }
        }

        static void Record(ProfilerRecorderDescription description)
        {
            if (s_recorders.Count >= (IncludeScriptMarkers ? MaxRecordersWithScripts : MaxRecorders)) return;
            string name = description.Name;
            if (!s_seen.Add(name)) return;
            var recorder = ProfilerRecorder.StartNew(description.Category, name, 1);
            if (recorder.Valid) s_recorders.Add(new KeyValuePair<string, ProfilerRecorder>(name, recorder));
            else recorder.Dispose();
        }

        static bool EndsWithAny(string name, string[] suffixes)
        {
            foreach (var suffix in suffixes)
                if (name.EndsWith(suffix, StringComparison.Ordinal)) return true;
            return false;
        }

        static bool IsScript(string name) => EndsWithAny(name, ScriptSuffixes) || EndsWithAny(name, LoadScriptSuffixes);

        /// <summary>Whether a marker of this name is recorded. Pure, so the tests read it.</summary>
        internal static bool Wanted(string name, bool includeScripts)
        {
            if (string.IsNullOrEmpty(name)) return false;
            foreach (var exact in ExactNames)
                if (name == exact) return true;
            foreach (var prefix in PhasePrefixes)
                if (name.StartsWith(prefix, StringComparison.Ordinal)) return true;
            return includeScripts && IsScript(name);
        }

        static IEnumerable<KeyValuePair<string, long>> ReadRecorders()
        {
            foreach (var entry in s_recorders)
                if (entry.Value.Valid)
                    yield return new KeyValuePair<string, long>(entry.Key, entry.Value.LastValue);
        }

        /// <summary>Add the last completed frame's values to the stall's. A stall spans the end of one frame and the start
        /// of the next, so its work is the two frames' sum (an ordinary frame's few milliseconds ride along).</summary>
        public static void Fold() => FoldInto(s_peak);

        static void FoldInto(Dictionary<string, long> totals)
        {
            try
            {
                foreach (var sample in (Sample ?? ReadRecorders)())
                {
                    totals.TryGetValue(sample.Key, out long held);
                    totals[sample.Key] = held + sample.Value;
                }
            }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[StallFrameMarkers] Read failed ({e.GetType().Name}).");
            }
        }

        /// <summary>
        /// The "stallFrame" detail: the largest markers of the stall folded so far, longest first, as
        /// "Loading.UpdatePreloading 7691 ms; UnloadScene 3447 ms; ... | scripts: ArcadeExploreView.Start() 120 ms; ...".
        /// Clears the fold.
        /// </summary>
        public static string Describe(double stallSeconds)
        {
            string text = Format(s_peak, stallSeconds);
            s_peak.Clear();
            return text;
        }

        /// <summary>
        /// The same line for the LAST COMPLETED frame alone, without touching the stall being folded. For a caller whose
        /// frame time runs from one player loop's start to the next (<c>Time.unscaledDeltaTime</c>): that whole frame is
        /// the one the recorders hold, so its "PlayerLoop" should be close to the frame time.
        /// </summary>
        public static string ReadLastFrame(double frameSeconds)
        {
            var totals = new Dictionary<string, long>();
            FoldInto(totals);
            return Format(totals, frameSeconds);
        }

        static string Format(Dictionary<string, long> totals, double stallSeconds)
        {
            long floorNs = (long)(stallSeconds * MinShareOfStall * 1e9);
            var engine = new List<KeyValuePair<string, long>>();
            var scripts = new List<KeyValuePair<string, long>>();
            foreach (var entry in totals)
            {
                if (IsScript(entry.Key))
                {
                    if (entry.Value >= MinScriptNs) scripts.Add(entry);
                }
                else if (entry.Value > 0 && entry.Value >= floorNs) engine.Add(entry);
            }

            if (engine.Count == 0 && scripts.Count == 0)
                return s_recorders.Count == 0 && Sample == null
                    ? "no profiler markers on this build"
                    : "no recorded marker held the frame (the time was outside the player loop)";

            var text = new StringBuilder();
            AppendLongest(text, engine, TopCount);
            if (scripts.Count > 0)
            {
                text.Append(engine.Count > 0 ? " | scripts: " : "scripts: ");
                AppendLongest(text, scripts, TopScriptCount);
            }
            return text.ToString();
        }

        static void AppendLongest(StringBuilder text, List<KeyValuePair<string, long>> entries, int count)
        {
            entries.Sort((a, b) => b.Value.CompareTo(a.Value));
            for (int i = 0; i < entries.Count && i < count; i++)
            {
                if (i > 0) text.Append("; ");
                text.Append(entries[i].Key).Append(' ')
                    .Append((entries[i].Value / 1e6).ToString("0", CultureInfo.InvariantCulture)).Append(" ms");
            }
        }

        /// <summary>Stop and forget every recorder and anything folded (a new Play; tests).</summary>
        public static void Stop()
        {
            foreach (var entry in s_recorders) entry.Value.Dispose();
            s_recorders.Clear();
            s_seen.Clear();
            s_peak.Clear();
            s_started = false;
        }
    }
}
