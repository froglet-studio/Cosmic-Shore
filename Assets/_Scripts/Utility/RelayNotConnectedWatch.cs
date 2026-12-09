// ─────────────────────────────────────────────────────────────────────────────
// RelayNotConnectedWatch.cs
// Notices the moment Unity Relay tells a CLIENT it is no longer connected to its host, so the
// client leaves at once instead of sending into a dead link for the transport's 10 s timeout.
//
// WHY (B60, Docs/PartySystem/BUGS.md):
//   A client whose game froze for ~15 s has already been dropped by the host by the time the frame
//   ends (B36: nothing is sent during a frozen frame). The client's transport does not know. It
//   keeps sending, and Relay answers every packet with error 5, "not connected": about 80 errors a
//   second for 10 s (811 and 803 in the two recorded cases), until the transport's own disconnect
//   timeout fires and the party bounces. Those 10 s are a party that looks alive and is not.
//
// WHY A LOG LINE: Unity Transport 2.7.4 reports error 5 only by logging it (RelayMessageError.LogError);
//   the Relay connection status stays Established and Netcode raises no event. The text is pinned by
//   RelayNotConnectedWatchTests against the package source, so a package change fails a test.
//
// WHAT IT DOES NOT DO: it does not hide or filter the error, and it does not stop the freeze.
//   It only reports "this client was dropped" once; MultiplayerSetup decides what to do with it,
//   and ignores it on a host (a host gets the same error for a guest that just left).
//
// THREAD SAFETY: the transport logs from a job thread. Observe is safe on any thread; TryConsumeDrop
//   is called from the main thread.
// ─────────────────────────────────────────────────────────────────────────────
using System;
using System.Diagnostics;
using UnityEngine;

namespace CosmicShore.Utility
{
    public static class RelayNotConnectedWatch
    {
        /// <summary>The line Unity Transport logs for Relay error 5 (RelayMessageError.LogError). Pinned by a test.</summary>
        public const string RELAY_NOT_CONNECTED_ERROR = "Received error message from Relay: not connected.";

        /// <summary>This many errors inside <see cref="WINDOW_SECONDS"/> report a drop. A dropped client gets about 80 a second.</summary>
        public const int TRIGGER_COUNT = 3;

        /// <summary>The window (seconds) the <see cref="TRIGGER_COUNT"/> errors must fall in.</summary>
        public const double WINDOW_SECONDS = 2.0;

        /// <summary>After a drop is reported, errors keep counting as that same drop until this long (seconds) passes without one.</summary>
        public const double QUIET_SECONDS = 5.0;

        /// <summary>Seconds source, safe on any thread. Tests substitute a manual clock.</summary>
        public static Func<double> Now { get; set; } = StopwatchSeconds;

        internal static double StopwatchSeconds() => Stopwatch.GetTimestamp() / (double)Stopwatch.Frequency;

        static readonly object s_lock = new();
        static int s_count;
        static double s_windowStartedAt;
        static double s_lastErrorAt = double.NegativeInfinity;
        static bool s_reported;   // this drop has been handed out (or is waiting to be)
        static bool s_pending;    // a drop is waiting for TryConsumeDrop

        /// <summary>True for the exact error line Relay's "not connected" answer is logged as.</summary>
        public static bool IsRelayNotConnected(string condition, LogType type) =>
            type == LogType.Error && string.Equals(condition, RELAY_NOT_CONNECTED_ERROR, StringComparison.Ordinal);

        /// <summary>One "not connected" error was logged. Any thread.</summary>
        public static void Observe()
        {
            double now = Now();
            lock (s_lock)
            {
                bool quietBefore = now - s_lastErrorAt > QUIET_SECONDS;
                s_lastErrorAt = now;

                if (s_reported)
                {
                    // Still the drop already reported, unless the errors had stopped: then this is a new one.
                    if (!quietBefore) return;
                    s_reported = false;
                    s_count = 0;
                }

                if (s_count == 0 || now - s_windowStartedAt > WINDOW_SECONDS)
                {
                    s_count = 0;
                    s_windowStartedAt = now;
                }

                if (++s_count < TRIGGER_COUNT) return;
                s_reported = true;
                s_pending = true;
                s_count = 0;
            }
        }

        /// <summary>True once per drop. Main thread; one bool read on a frame with nothing to report.</summary>
        public static bool TryConsumeDrop()
        {
            if (!s_pending) return false;
            lock (s_lock)
            {
                if (!s_pending) return false;
                s_pending = false;
                return true;
            }
        }

        /// <summary>
        /// Whether a reported drop means THIS machine lost its host: only a connected client that is not also the
        /// server. A host gets the same error for a guest that left, and must not leave its own party over it.
        /// </summary>
        public static bool MeansThisClientWasDropped(bool listening, bool isClient, bool isServer) =>
            listening && isClient && !isServer;

        static void OnLog(string condition, string stackTrace, LogType type)
        {
            if (IsRelayNotConnected(condition, type)) Observe();
        }

        /// <summary>A new Play starts with nothing counted (no domain reload on Play), and listens once.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void Install()
        {
            Reset();
            Application.logMessageReceivedThreaded -= OnLog;
            Application.logMessageReceivedThreaded += OnLog;
        }

        internal static void Reset()
        {
            lock (s_lock)
            {
                s_count = 0;
                s_windowStartedAt = 0;
                s_lastErrorAt = double.NegativeInfinity;
                s_reported = false;
                s_pending = false;
            }
        }
    }
}
