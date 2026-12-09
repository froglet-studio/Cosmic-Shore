// ─────────────────────────────────────────────────────────────────────────────
// IPartyMemberService.cs
// Contract for syncing the party member list and firing the SOAP events that
// keep the UI (PartySlotView, PartyAreaPanel) up to date.
//
// WHY a separate service?
//   The member-list diff logic (add new members, remove departed ones, fire
//   OnPartyMemberJoined / OnPartyMemberLeft) was scattered across
//   RefreshPartyMembersAsync, ScanPresenceForJoinedPartyMembers, and
//   AcceptInviteAsync in HostConnectionService.  Centralising it here means
//   one place to audit and test member-list correctness.
// ─────────────────────────────────────────────────────────────────────────────

using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using Unity.Services.Multiplayer;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Synchronises the <see cref="HostConnectionDataSO.PartyMembers"/> SOAP list
    /// against the live party session and fires the appropriate SOAP events.
    ///
    /// <para>
    /// Implementors must NOT start a NetworkManager or touch the UGS session SDK
    /// directly - those are <see cref="INetworkTransitionService"/>'s and
    /// <see cref="IPartySessionService"/>'s jobs respectively.
    /// </para>
    ///
    /// Lifetime: extracted from <see cref="HostConnectionService"/> in Phase 10.
    /// Implemented by <c>PartyMemberService</c> in the Services folder.
    /// Thread-safety: main-thread only.
    /// </summary>
    public interface IPartyMemberService
    {
        /// <summary>
        /// Seeds the <see cref="HostConnectionDataSO.PartyMembers"/> list with only
        /// the local player's <see cref="HostConnectionDataSO.LocalPlayerData"/>.
        /// Call when the local player first enters a party (host-create path).
        /// </summary>
        /// <param name="clearFirst">
        /// When <c>true</c> (default) the list is cleared before adding the local
        /// player.  Set <c>false</c> only if the list is already empty.
        /// </param>
        void SeedLocalPlayer(bool clearFirst = true);

        /// <summary>
        /// B57: seed the roster right after joining someone else's party session. The local player, then
        /// every member the join's own snapshot of <paramref name="session"/> holds (no read), so the
        /// joiner's party tree is whole at once and not on the next safety poll: the session raises no
        /// PlayerJoined for the players who were there before us.
        /// </summary>
        /// <param name="clicked">The pilot we joined through (the inviter, or the row pressed).</param>
        /// <returns>
        /// False when the snapshot did not hold <paramref name="clicked"/> (it is short): that pilot is
        /// then seeded by hand and the caller brings the next server read forward.
        /// </returns>
        bool SeedFromJoinedSession(ISession session, PartyPlayerData clicked);

        /// <summary>
        /// Diffs <paramref name="session"/>.Players against the current
        /// <see cref="HostConnectionDataSO.PartyMembers"/> list:
        /// <list type="bullet">
        ///   <item>Adds players that appeared and fires <c>OnPartyMemberJoined</c>.</item>
        ///   <item>Removes players that left and fires <c>OnPartyMemberLeft</c>.</item>
        /// </list>
        /// Returns the player IDs that were newly added so the caller can do
        /// post-join processing (invite cleanup, state-machine transition, etc.).
        /// </summary>
        /// <param name="session">
        /// The live Relay party session.  Must not be null.
        /// </param>
        /// <param name="localPlayerId">
        /// The local player's UGS ID.  Excluded from the diff - always retained.
        /// </param>
        /// <param name="departed">
        /// Players the session's push said left (<see cref="IPartySessionService.TakeDepartures"/>):
        /// removed at once when absent. Null for none.
        /// </param>
        /// <param name="serverRead">
        /// True when <paramref name="session"/>'s Players came from a GET this tick. Any other absence
        /// needs <see cref="AbsenceStrikes.ReadsBeforeRemoval"/> consecutive server reads before the
        /// member is removed (Block 5 step 7); a re-read of the SDK's copy adds no strike.
        /// </param>
        IReadOnlyList<string> SyncFromSession(ISession session, string localPlayerId,
            ISet<string> departed = null, bool serverRead = true);

        /// <summary>
        /// Silently clears <see cref="HostConnectionDataSO.PartyMembers"/> with no
        /// SOAP events raised.  Use in error paths and stale-session cleanup where
        /// the UI will be reset independently.
        /// </summary>
        void ClearSilent();

        /// <summary>
        /// Clears <see cref="HostConnectionDataSO.PartyMembers"/> and fires
        /// <c>OnPartyMemberLeft</c> for every non-local member before removing them.
        /// Use when the party disbands gracefully (leave, kick all, decline).
        /// </summary>
        /// <param name="localPlayerId">
        /// The local player's ID - retained in the list, not fired as Left.
        /// </param>
        void ClearWithEvents(string localPlayerId);

        /// <summary>
        /// Reads the <c>displayName</c> and <c>avatarId</c> player properties from
        /// <paramref name="p"/> and constructs a <see cref="PartyPlayerData"/> value.
        /// Works for both presence-lobby players and Relay session players.
        /// </summary>
        /// <param name="p">A player whose Properties contain the standard keys.</param>
        PartyPlayerData ReadMemberData(IReadOnlyPlayer p);
    }
}
