// ─────────────────────────────────────────────────────────────────────────────
// FrameStallWatch.cs
// Notices a frame that took seconds while the game is online, records it in the session record
// (NetSessionRecorder "stall"), and warns when it was long enough to lose the Relay connection.
//
// WHY (B36, Docs/PartySystem/BUGS.md):
//   Unity Relay drops a player it has heard nothing from for about 10 s ("player timed out due to
//   inactivity", then "allocation is invalid", then the host shuts down on a transport failure).
//   The transport pings the Relay every 0.5 s, but only from the main thread: a frame that lasts
//   10 s sends nothing. The owner's 20 Oct test lost its host three times in 20 minutes, each time
//   ~3 s after a Bloomrush scene was torn down, in a mode that ran at 190-680 ms a frame on that
//   machine. Nothing in the log said a frame had frozen, so the drops read as a network fault. This
//   records the freeze; the drop then names it (MultiplayerSetup.OnTransportFailure, "relayDrop").
//
// TWO LIMITS, NOT ONE (2026-12-30): Relay's 10 s is reset by any message to OR from the player, so it cuts a
//   player who is ALONE (a solo host). A frozen player in a party stays bound to Relay while the others send to
//   them; there the limit is the transport's own disconnect timeout on the other players' machines
//   (UnityTransport on NetworkManager.prefab, 20 s since this date; it was 10 s when Garrett's host froze
//   11.8 s on 28 Dec, kept its Relay link and lost both guests).
//
// WHAT IT SAYS ABOUT A STALL (2026-10-31): the four-player test of 30 Oct lost its host to frames of 82.6 s,
// 39.6 s and 14.6 s on one machine, and nothing recorded what that machine was doing: the other three did the
// same cell swap in 1.2-2.4 s. Each stall is now followed by a "stallContext" mark: whether the game (or the
// Editor) had focus, the memory Unity and the managed heap held against the machine's RAM (paging freezes
// everything), and how many async prism-clone batches were waiting on the engine (B45).
//
// WHAT THE FRAME WAS DOING (2026-11-21): a "stallFrame" mark follows one frame later, naming the engine work the
// frozen frame was made of (StallFrameMarkers: the scene load steps, destroys, GC, the player-loop phase).
//
// THREAD SAFETY: main-thread only. The clock is a settable delegate so tests drive it.
// ─────────────────────────────────────────────────────────────────────────────
using System;
using System.Collections.Generic;
using System.Globalization;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility
{
    public static class FrameStallWatch
    {
        /// <summary>A frame at least this long (seconds) is recorded as a stall while online.</summary>
        public const double STALL_SECONDS = 3.0;

        /// <summary>
        /// Unity Relay drops a player who is alone after about 10 s without traffic. A stall this long (seconds)
        /// gets a warning, since the session may end because of it. In a party the limit is the transport's
        /// disconnect timeout (NetworkManager.prefab), which is longer.
        /// </summary>
        public const double RELAY_RISK_SECONDS = 9.0;

        /// <summary>How long (seconds) after a stall a transport failure is still blamed on it.</summary>
        public const double BLAME_WINDOW_SECONDS = 30.0;

        /// <summary>Reports this soon (seconds) after a drop's first report are that same drop: the handler can fire twice.</summary>
        public const double SAME_DROP_SECONDS = 5.0;

        /// <summary>Seconds source. Defaults to <see cref="Time.realtimeSinceStartupAsDouble"/>; tests substitute a manual clock.</summary>
        public static Func<double> Now { get; set; } = () => Time.realtimeSinceStartupAsDouble;

        /// <summary>Whether a stall matters now: <see cref="NetworkIsListening"/>. Tests substitute it, and put this back.</summary>
        public static Func<bool> OnlineProvider { get; set; } = NetworkIsListening;

        /// <summary>The real answer: the NetworkManager is listening.</summary>
        public static bool NetworkIsListening() => NetworkManager.Singleton != null && NetworkManager.Singleton.IsListening;

        static double s_lastFrameAt = double.NaN;

        /// <summary>
        /// Log every frame of <see cref="STALL_SECONDS"/> or more with the work that held it, online or not. Off
        /// by default: the record carries those. A built player writes no record, so the automatic multiplayer
        /// run switches this on (<c>MultiplayerAutoPilot</c>, development builds and the editor only).
        /// </summary>
        public static bool LogEveryStall;
        static double s_pendingOfflineLogSeconds;
        static string s_lastScene;

        /// <summary>The stalls a drop can still be blamed on, oldest first. A stall lasts 3 s or more, so this stays short.</summary>
        static readonly List<(double Seconds, double EndedAt)> s_recentStalls = new();

        /// <summary>When the current drop was first reported. Its repeats never move this.</summary>
        static double s_dropFirstReportedAt = double.NegativeInfinity;

        /// <summary>When the drop before the current one was first reported.</summary>
        static double s_previousDropAt = double.NegativeInfinity;

        /// <summary>A stall whose "stallFrame" mark waits for the next frame's marker values (0 when none).</summary>
        static double s_pendingFrameMarkSeconds;

        /// <summary>What a stall's "stallContext" mark says. Tests substitute it; <see cref="DescribeContext"/> otherwise.</summary>
        public static Func<string> ContextProvider { get; set; } = DescribeContext;

        static int s_asyncClonesInFlight;

        /// <summary>An async prism-clone batch is waiting on the engine (EnvironmentPrismPool). Pair with <see cref="EndAsyncClone"/>.</summary>
        public static void BeginAsyncClone() => s_asyncClonesInFlight++;

        /// <summary>The batch begun with <see cref="BeginAsyncClone"/> has integrated, failed or been abandoned.</summary>
        public static void EndAsyncClone() { if (s_asyncClonesInFlight > 0) s_asyncClonesInFlight--; }

        /// <summary>
        /// True while the editor films the match with Unity Recorder (set by <c>ReplayLiveRecorder</c>). Recorder reads a
        /// picture back from the GPU every frame, and the 82.5 s and 142.2 s frames of 2026-12-22 (B45, Tollway) were
        /// spent in <c>EarlyUpdate.UpdateAsyncReadbackManager</c>; each stall's context now says whether a film was running.
        /// </summary>
        public static bool VideoCaptureRunning;

        /// <summary>The longest stall recorded this Play, in seconds (0 when none).</summary>
        public static double LongestStallSeconds { get; private set; }

        /// <summary>
        /// Feeds one frame boundary. Returns the stall's length in seconds when the frame that just
        /// ended was a stall worth recording, else 0.
        /// </summary>
        public static double ObserveFrame(string sceneName)
        {
            double now = Now();
            double frame = double.IsNaN(s_lastFrameAt) ? 0 : now - s_lastFrameAt;
            s_lastFrameAt = now;
            // The frame began in the scene the previous boundary saw: a teardown freeze belongs to the scene
            // being torn down, not to the one active when the frame finally ends.
            string startedIn = s_lastScene ?? sceneName;
            s_lastScene = sceneName;

            // The previous stall's work may run into the frame that just completed: fold it in, then name it.
            if (s_pendingFrameMarkSeconds > 0)
            {
                StallFrameMarkers.Fold();
                string held = StallFrameMarkers.Describe(s_pendingFrameMarkSeconds);
                NetSessionRecorder.Mark("stallFrame", held);
                // A built player writes no net record, so a freeze long enough to cost the Relay connection also
                // names its work in the log (one line a freeze; B45 on the return to the menu, 2026-11-22).
                if (s_pendingFrameMarkSeconds >= RELAY_RISK_SECONDS || LogEveryStall)
                    CSDebug.LogWarning($"[Net] What held that frozen frame: {held}");
                s_pendingFrameMarkSeconds = 0;
            }
            if (s_pendingOfflineLogSeconds > 0)
            {
                StallFrameMarkers.Fold();
                CSDebug.LogWarning($"[Net] What held that frame: {StallFrameMarkers.Describe(s_pendingOfflineLogSeconds)}");
                s_pendingOfflineLogSeconds = 0;
            }

            if (frame < STALL_SECONDS) return 0;
            string where = startedIn == sceneName ? sceneName : $"{startedIn}, ending in {sceneName}";
            if (!SafeOnline())
            {
                // Not a stall for the record (nothing online to lose). A test harness still wants it in the log:
                // a player bounced to its own menu is offline for the frames that follow.
                if (LogEveryStall)
                {
                    CSDebug.LogWarning($"[Net] A frame of {frame.ToString("0.0", CultureInfo.InvariantCulture)} s in {where} (not online).");
                    StallFrameMarkers.Fold();
                    s_pendingOfflineLogSeconds = frame;
                }
                return 0;
            }

            // A loop, not RemoveAll: a lambda over 'now' would allocate on every frame, stall or not.
            // Kept SAME_DROP_SECONDS past the window: a repeated report still looks back from its first report.
            while (s_recentStalls.Count > 0 && now - s_recentStalls[0].EndedAt > BLAME_WINDOW_SECONDS + SAME_DROP_SECONDS)
                s_recentStalls.RemoveAt(0);
            s_recentStalls.Add((frame, now));
            if (frame > LongestStallSeconds) LongestStallSeconds = frame;

            string seconds = frame.ToString("0.0", CultureInfo.InvariantCulture);
            NetSessionRecorder.Mark("stall", $"{seconds}s in {where}");
            NetSessionRecorder.Mark("stallContext", SafeContext());
            StallFrameMarkers.Fold();
            s_pendingFrameMarkSeconds = frame;
            if (LogEveryStall && frame < RELAY_RISK_SECONDS)
                CSDebug.LogWarning($"[Net] A frame of {seconds} s in {where} while online.");
            if (frame >= RELAY_RISK_SECONDS)
                CSDebug.LogWarning($"[Net] The game froze for {seconds} s in {where} while online. Unity Relay drops a " +
                                   "player who is alone after about 10 s without traffic ('player timed out due to " +
                                   "inactivity'); in a party the other players give up at their transport's disconnect " +
                                   "timeout (NetworkManager.prefab). This session may end (Docs/PartySystem/BUGS.md B36).");
            return frame;
        }

        /// <summary>
        /// Records a transport failure now and returns its <c>relayDrop</c> detail
        /// (<see cref="DescribeRecentStall"/>). Only the failure handler calls this: it moves the line before
        /// which a stall belongs to an earlier drop. A repeated report of the same drop moves nothing.
        /// </summary>
        public static string RecordRelayDrop()
        {
            double now = Now();
            string detail = Describe(now);
            if (!IsSameDrop(now))
            {
                s_previousDropAt = s_dropFirstReportedAt;
                s_dropFirstReportedAt = now;
            }
            return detail;
        }

        /// <summary>
        /// What a drop reported now would say: the longest stall that ended in the last
        /// <see cref="BLAME_WINDOW_SECONDS"/> and after the previous drop, or that there was none. Equal stalls
        /// name the later one. Reading it changes nothing. Why the longest and not the latest: a 3.2 s stall
        /// once hid the 21.1 s one that ended 15 s before the drop (B36).
        /// <para>A stall that ended exactly when a drop was first reported belongs to that drop, not the next.
        /// A repeat of the same drop answers as of its first report, so it ignores any stall recorded since.</para>
        /// <para>Limits. This follows recorded drops, not connections: after a reconnect with no drop recorded,
        /// an older stall can still be named. Netcode reports a drop in EarlyUpdate and a stall is recorded in
        /// Update, so a stall just before a drop can be recorded as ending just after it. Its real order cannot
        /// be told, and it counts toward the next drop.</para>
        /// </summary>
        public static string DescribeRecentStall() => Describe(Now());

        static bool IsSameDrop(double now) => now - s_dropFirstReportedAt <= SAME_DROP_SECONDS;

        static string Describe(double now)
        {
            bool repeat = IsSameDrop(now);
            double reportedAt = repeat ? s_dropFirstReportedAt : now;
            double previousDropAt = repeat ? s_previousDropAt : s_dropFirstReportedAt;
            double longest = 0, since = 0;
            foreach (var (seconds, endedAt) in s_recentStalls)
            {
                if (endedAt <= previousDropAt || endedAt > reportedAt) continue;
                if (reportedAt - endedAt > BLAME_WINDOW_SECONDS || seconds < longest) continue;
                longest = seconds;
                since = reportedAt - endedAt;
            }
            if (longest <= 0) return "no freeze in the last 30 s";
            return $"after a {longest.ToString("0.0", CultureInfo.InvariantCulture)} s freeze " +
                   $"{since.ToString("0.0", CultureInfo.InvariantCulture)} s earlier";
        }

        /// <summary>
        /// One line on the machine's state as a stall ends: focus, memory against RAM, async clones in flight. Read once
        /// per stall (seconds apart at the least), so its cost does not matter.
        /// </summary>
        public static string DescribeContext()
        {
            const double MB = 1024.0 * 1024.0;
            double reservedMB = UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong() / MB;
            double managedMB  = GC.GetTotalMemory(false) / MB;
            int    ramMB      = SystemInfo.systemMemorySize;
            return string.Format(CultureInfo.InvariantCulture,
                "focused {0}; Unity reserved {1:0} MB, managed {2:0} MB, of {3} MB RAM; async prism clones waiting {4}; match video filming {5}",
                Application.isFocused ? "yes" : "no", reservedMB, managedMB, ramMB, s_asyncClonesInFlight,
                VideoCaptureRunning ? "yes" : "no");
        }

        static string SafeContext()
        {
            try { return ContextProvider(); }
            catch (Exception e) { return $"context unavailable ({e.GetType().Name})"; }
        }

        static bool SafeOnline()
        {
            try { return OnlineProvider(); }
            catch { return false; }
        }

        /// <summary>A new Play starts with no frame and no stall on the clock (no domain reload on Play).</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void Reset()
        {
            VideoCaptureRunning = false;
            s_lastFrameAt = double.NaN;
            s_lastScene = null;
            s_recentStalls.Clear();
            s_dropFirstReportedAt = double.NegativeInfinity;
            s_previousDropAt = double.NegativeInfinity;
            LongestStallSeconds = 0;
            s_asyncClonesInFlight = 0;
            s_pendingFrameMarkSeconds = 0;
            s_pendingOfflineLogSeconds = 0;
            LogEveryStall = false;
            s_rescanScene = 0;
            s_sceneOpenedAt = double.NaN;
            s_rescansDone = 0;
            s_lastCensus = null;
            StallFrameMarkers.Stop();
        }

        static int s_generation;

        /// <summary>Seconds after a scene opens at which the marker set is topped up: once its scripts have run, then
        /// again for what arrives later (vessels spawn when every guest has loaded; pooled effects at the first hit).
        /// A marker exists only once its class has run (StallFrameMarkers.Rescan).</summary>
        static readonly double[] RescanDelaysSeconds = { 3.0, 20.0, 60.0 };
        static int s_rescanScene;
        static double s_sceneOpenedAt = double.NaN;
        static int s_rescansDone;
        static string s_lastCensus;

        static void RescanAfterSceneOpens(int sceneHandle)
        {
            if (sceneHandle != s_rescanScene)
            {
                s_rescanScene = sceneHandle;
                s_sceneOpenedAt = Now();
                s_rescansDone = 0;
            }
            if (s_rescansDone >= RescanDelaysSeconds.Length ||
                Now() - s_sceneOpenedAt < RescanDelaysSeconds[s_rescansDone]) return;
            s_rescansDone++;
            StallFrameMarkers.Rescan();
            MarkCensus();
        }

        /// <summary>How many markers of each kind are recording, in the record and the log, when that changed: the
        /// check that the next freeze can be named, without waiting for one.</summary>
        static void MarkCensus()
        {
            string census = StallFrameMarkers.Census();
            if (census == s_lastCensus) return;
            s_lastCensus = census;
            NetSessionRecorder.Mark("stallMarkers", census);
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[Net] Freeze markers recording: {census}");
        }

        /// <summary>One frame boundary per frame, for the whole Play, whatever scene is loaded.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install() => WatchAsync(++s_generation).Forget();

        // Ends when Play stops, or when a later Play's Install starts its own loop (no domain reload).
        static async UniTaskVoid WatchAsync(int generation)
        {
            while (generation == s_generation && Application.isPlaying)
            {
                var scene = SceneManager.GetActiveScene();
                // The marker recorders start the first time the game is online: offline play never pays for them.
                if (SafeOnline())
                {
                    StallFrameMarkers.EnsureStarted();
                    RescanAfterSceneOpens(scene.handle);
                }
                ObserveFrame(scene.name);
                await UniTask.Yield(PlayerLoopTiming.Update);
            }
            if (generation == s_generation) StallFrameMarkers.Stop();
        }
    }
}
