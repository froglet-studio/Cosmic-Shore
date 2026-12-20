// ─────────────────────────────────────────────────────────────────────────────
// DroppedPartySession.cs
// The party session this machine was just bounced out of ("Host disconnected").
//
// WHY (the four-player test of 2026-12-05, Docs/PartySystem/BUGS.md B58): when the host's Play ended, the three
// bounced members kept advertising the dead party as "4/4" for 6-20 s, until each one's new solo party was up. The
// bounce published nothing, and the publish reads the party roster and the session reference, which the recovery
// clears only seconds later. A Join pressed on one of them in that window was refused "party is full".
//
// Two readers, two lifetimes:
//   - OUR OWN presence row (Advertised / AdvertisedCount): from the bounce until the recovery ends, the row carries
//     no session and a party of one. Cleared when the recovery ends, so a later rejoin of the same session is
//     advertised as usual.
//   - THE JOIN PRE-FLIGHT (SawDrop): for RecentWindow after the bounce, a row that still shows that session as full
//     is answered "no longer available", never "full": the count it shows includes a host who is gone.
//
// A pilot who LEAVES on purpose (the Leave button, the pause menu, the scoreboard, Maelstrom's leave) vacates the
// same way through MarkVacated: their row goes to a party of one with no session at once, as a bounce does. Without it
// the leaver's row kept the party it left until the re-host was up (Dragun, the host, 8 Dec: 17.5 s from the leave to
// his new solo party), and a Join on that row read the party as it was. A leave does NOT feed the pre-flight's memory:
// the party a guest leaves usually goes on, and it may be joined again.
//
// Not DeadPartySessions: that list hides a session's Join, Spectate and Rejoin for five minutes, which is wrong for a
// member whose own link dropped while the party lives on. This record never hides anything.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>The party session a bounce on this machine just left. See the file header.</summary>
    public static class DroppedPartySession
    {
        /// <summary>How long the pre-flight remembers the drop. Longer than the slowest re-host seen (17 s) plus two presence polls.</summary>
        public static readonly TimeSpan RecentWindow = TimeSpan.FromSeconds(60);

        static string   s_vacatedId = string.Empty;
        static string   s_droppedId = string.Empty;
        static DateTime s_droppedUntilUtc;

        /// <summary>Record that this machine was bounced out of <paramref name="sessionId"/> (empty or null: nothing).</summary>
        public static void Mark(string sessionId) => Mark(sessionId, DateTime.UtcNow);

        public static void Mark(string sessionId, DateTime nowUtc)
        {
            if (string.IsNullOrEmpty(sessionId)) return;
            s_vacatedId       = sessionId;
            s_droppedId       = sessionId;
            s_droppedUntilUtc = nowUtc + RecentWindow;
        }

        /// <summary>
        /// Record that this machine is leaving <paramref name="sessionId"/> on purpose: our own row advertises a party of
        /// one with no session until a new session is live. The pre-flight memory (<see cref="SawDrop"/>) is not touched.
        /// </summary>
        public static void MarkVacated(string sessionId)
        {
            if (string.IsNullOrEmpty(sessionId)) return;
            s_vacatedId = sessionId;
        }

        /// <summary>The recovery ended: our own row follows the live session again. The pre-flight memory stays.</summary>
        public static void RecoveryEnded() => s_vacatedId = string.Empty;

        /// <summary>The session id our own row advertises: empty until a session other than the one we were bounced from is live.</summary>
        public static string Advertised(string activeSessionId) =>
            IsVacated(activeSessionId) ? string.Empty : activeSessionId ?? string.Empty;

        /// <summary>The party size our own row advertises: 1 (ourselves) until a session other than the one we were bounced from is live.</summary>
        public static int AdvertisedCount(string activeSessionId, int memberCount) =>
            IsVacated(activeSessionId) ? 1 : memberCount;

        /// <summary>True when a bounce on this machine left <paramref name="sessionId"/> within <see cref="RecentWindow"/>.</summary>
        public static bool SawDrop(string sessionId) => SawDrop(sessionId, DateTime.UtcNow);

        public static bool SawDrop(string sessionId, DateTime nowUtc) =>
            !string.IsNullOrEmpty(sessionId) && sessionId == s_droppedId && nowUtc < s_droppedUntilUtc;

        // Also true with NO active session: the recovery drops the session reference before the roster is reset, and
        // the row must not go back to the old count in between. A new session (another id) is advertised as usual.
        static bool IsVacated(string activeSessionId) =>
            s_vacatedId.Length > 0 && (string.IsNullOrEmpty(activeSessionId) || activeSessionId == s_vacatedId);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void ResetForPlay()
        {
            s_vacatedId = string.Empty;
            s_droppedId = string.Empty;
            s_droppedUntilUtc = default;
        }
    }
}
