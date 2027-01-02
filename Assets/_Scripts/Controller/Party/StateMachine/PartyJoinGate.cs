// ─────────────────────────────────────────────────────────────────────────────
// PartyJoinGate.cs
// The decisions that keep a join (Accept, Join, Spectate, Rejoin) and this machine's own party
// session create from running over each other (Docs/PartySystem/BUGS.md B55).
//
// WHY this exists:
//   On 2026-12-03 a Rejoin was pressed 0.5 s after the boot's Relay host came up, while
//   HostConnectionService.EnsurePartySessionAsync was still inside its create. The join's JoiningParty
//   transition was refused and the join carried on anyway; the create finished after it and wrote the host
//   flag and the roster over the join's; the join's "connected" and "ready" waits accepted this machine's own
//   host and its own menu vessel. The player ended as a host listed in another player's session, with no
//   bounce, no toast and no error.
//
// Pure decisions, no Unity objects: every caller passes what it read (PartyJoinTurns holds the flags and asks).
// EditMode-tested in PartyJoinGateTests.
// ─────────────────────────────────────────────────────────────────────────────

using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// When a join may begin, when a party session create must stand down for one, and what counts as a join that
    /// really landed (B55).
    /// </summary>
    public static class PartyJoinGate
    {
        /// <summary>
        /// A join may begin only from a state the transition table lets move to
        /// <see cref="PartyState.JoiningParty"/>, never while another join is in flight, and never while this
        /// machine's own party session is being created. The last one is the refusal that matters: a join started
        /// then races that create for the NetworkManager and the party state. HostingParty with NO create running (a
        /// create that failed, the manual retry on screen) is a settled state, and a join from it goes through as it
        /// always did.
        /// </summary>
        public static bool CanBeginJoin(PartyState state, bool joinInFlight, bool createInFlight) =>
            !joinInFlight && !createInFlight && PartyStateMachine.CanTransition(state, PartyState.JoiningParty);

        /// <summary>
        /// A party session create must not start while a join owns the party layer: its shutdown would stop the
        /// joining client and its host would replace the party the player asked for.
        /// </summary>
        public static bool CreateMustNotStart(bool joinInFlight) => joinInFlight;

        /// <summary>
        /// After its create returned, a party session create writes the host flag, the roster and InParty only when
        /// no join began while it ran. Otherwise those belong to the join, and the create writes nothing.
        /// <see cref="CanBeginJoin"/> already refuses a join during a create; this is the second lock on the same
        /// door, for the day another path begins one.
        /// </summary>
        /// <param name="joinsAtStart">The join count read when the create took its turn.</param>
        /// <param name="joinsNow">The join count now.</param>
        public static bool CreateMayClaimHost(bool joinInFlight, int joinsAtStart, int joinsNow) =>
            !joinInFlight && joinsAtStart == joinsNow;

        /// <summary>
        /// A join landed only when this machine is a Netcode CLIENT, and not a server, of the session it asked for.
        /// <c>IsConnectedClient</c> alone is also true for a host, which is how a join that had lost its
        /// NetworkManager to a create counted as connected.
        /// </summary>
        /// <param name="activeSessionId">The session this machine holds now; empty when unknown.</param>
        /// <param name="targetSessionId">The session the join asked for; empty when the caller has none to compare.</param>
        public static bool JoinedAsClientOf(bool isConnectedClient, bool isServer, string activeSessionId, string targetSessionId)
        {
            if (!isConnectedClient || isServer) return false;
            // Compared only when both are known: an id this machine cannot read yet is not evidence of a wrong session.
            if (string.IsNullOrEmpty(activeSessionId) || string.IsNullOrEmpty(targetSessionId)) return true;
            return string.Equals(activeSessionId, targetSessionId, StringComparison.Ordinal);
        }

        /// <summary>
        /// A join has lost its host when a host loss was reported since the join began AND Netcode has stopped (B69).
        /// The report alone is not enough: the loss may belong to a first attempt the join has already replaced with a
        /// running client, or come from a watchdog that saw no broken link.
        /// </summary>
        public static bool JoinLostItsHost(bool lossReportedSinceJoinBegan, bool netcodeRunning) =>
            lossReportedSinceJoinBegan && !netcodeRunning;
    }

    /// <summary>
    /// The host went away while a join was still waiting to connect, become ready or start watching (B69).
    /// <see cref="PartyInviteController"/> answers it with one bounce and the authored failed-join toast.
    /// </summary>
    public sealed class JoinHostLostException : Exception
    {
        /// <summary>What reported the loss ("Host disconnected", or the connection-lost reason).</summary>
        public string Reason { get; }

        public JoinHostLostException(string reason) : base($"the host was lost during the join ({reason}).")
        {
            Reason = reason;
        }
    }

    /// <summary>
    /// A join that was refused before it touched any session, because the party layer could not begin one
    /// (<see cref="PartyJoinTurns.BeginJoinOrThrow"/>). <see cref="PartyInviteController"/> answers it with the authored
    /// failed-join toast.
    /// </summary>
    public sealed class PartyJoinRefusedException : InvalidOperationException
    {
        public PartyState State { get; }

        public PartyJoinRefusedException(string flow, PartyState state)
            : base($"{flow} refused: the party layer cannot begin a join from {state}.")
        {
            State = state;
        }
    }
}
