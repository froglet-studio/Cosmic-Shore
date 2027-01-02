// ─────────────────────────────────────────────────────────────────────────────
// PartyMemberService.cs
// Owns the party member list: diff, seed, repopulate, and clear.
//
// WHY this class exists:
//   The member-list mutation logic was scattered across four methods in
//   HostConnectionService: RefreshPartyMembersAsync (diff), RepopulatePartyMembers
//   FromSession (scene-reload rebuild), ApplyPostLobbyJoinState (seed), and
//   DeclineInviteAsync / KickPartyMemberAsync (clear-with-events).  Extracting
//   it here gives a single, auditable home for every write to
//   HostConnectionDataSO.PartyMembers and every raise of OnPartyMemberJoined /
//   OnPartyMemberLeft.
//
// KEY CONSTRAINT: this service does NOT touch NetworkManager, the UGS lobby SDK,
//   or the UGS session SDK.  It only reads from ISession.Players (already
//   fetched by the caller) and writes to the SOAP data container.
//
// LIFETIME:
//   Pure C# - no MonoBehaviour.  Instantiated as a field on
//   HostConnectionService for Phases 10-11.  Phase 12 registers it in Reflex DI.
//
// THREAD SAFETY:
//   Main-thread only.
// ─────────────────────────────────────────────────────────────────────────────

using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Manages the <see cref="HostConnectionDataSO.PartyMembers"/> SOAP list:
    /// diffs it against the live Relay session, seeds it on party create/join,
    /// and fires <c>OnPartyMemberJoined</c> / <c>OnPartyMemberLeft</c> SOAP events
    /// to keep party-slot UI in sync.
    ///
    /// <para>
    /// Does NOT call any UGS SDK or touch NetworkManager - it only reads from
    /// <c>ISession.Players</c> (already refreshed by <see cref="IPartySessionService"/>)
    /// and mutates the <see cref="HostConnectionDataSO.PartyMembers"/> list.
    /// </para>
    ///
    /// Lifetime: pure C# - no MonoBehaviour.  Created as a field on
    /// <see cref="HostConnectionService"/>; will be DI-registered in Phase 12.
    /// Thread-safety: main-thread only.
    /// </summary>
    public sealed class PartyMemberService : IPartyMemberService
    {
        // ─────────────────────────────────────────────────────────────────────
        // Constants
        // ─────────────────────────────────────────────────────────────────────

        // Property key names mirror the values written by PresenceLobbyService
        // and PartySessionService so that player-property reads are consistent.
        private const string DISPLAY_NAME_KEY = "displayName";
        private const string AVATAR_ID_KEY    = "avatarId";

        // ─────────────────────────────────────────────────────────────────────
        // Dependencies
        // ─────────────────────────────────────────────────────────────────────

        private readonly HostConnectionDataSO _connectionData;
        private readonly SoapPartyEventBus    _eventBus;

        /// <summary>
        /// Block 5 step 7: a member missing from one session read is not gone yet (see
        /// <see cref="AbsenceStrikes"/> for why one short read is not evidence).
        /// </summary>
        private readonly AbsenceStrikes _absences = new();

        // ─────────────────────────────────────────────────────────────────────
        // Construction
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Creates the party member service.
        /// </summary>
        /// <param name="connectionData">
        /// Shared SOAP data container.  The service reads <c>LocalPlayerData</c>,
        /// <c>LocalPlayerId</c>, and writes to <c>PartyMembers</c>.
        /// </param>
        /// <param name="eventBus">
        /// SOAP event bus used to raise <c>OnPartyMemberJoined</c> and
        /// <c>OnPartyMemberLeft</c>.
        /// </param>
        public PartyMemberService(HostConnectionDataSO connectionData, SoapPartyEventBus eventBus)
        {
            _connectionData = connectionData;
            _eventBus       = eventBus;
        }

        // ─────────────────────────────────────────────────────────────────────
        // IPartyMemberService
        // ─────────────────────────────────────────────────────────────────────

        /// <inheritdoc/>
        public void SeedLocalPlayer(bool clearFirst = true)
        {
            if (clearFirst)
            {
                _connectionData.PartyMembers?.Clear();
                _absences.Clear();
            }

            // Idempotent (Block 5 step 3): without the clear the list may already hold our row, and
            // PartyPlayerData is equal by PlayerId, so a blind Add would seat the local player twice.
            var local = _connectionData.LocalPlayerData;
            if (!string.IsNullOrEmpty(local.PlayerId) && _connectionData.PartyMembers != null
                && !_connectionData.PartyMembers.Contains(local))
                _connectionData.PartyMembers.Add(local);

            CSDebug.LogVerbose(CSLogChannel.Party, "[PartyMemberService] Seeded PartyMembers with local player.");
        }

        /// <inheritdoc/>
        public bool SeedFromJoinedSession(ISession session, PartyPlayerData clicked)
        {
            SeedLocalPlayer(clearFirst: true);
            if (_connectionData.PartyMembers == null) return true;

            // serverRead: false - this is the join's snapshot, not a GET, so it counts toward nobody's removal.
            // With no local id (signed out) the sync is skipped: it would seat our own session player as a member.
            string localId = _connectionData.LocalPlayerId;
            if (!string.IsNullOrEmpty(localId))
                SyncFromSession(session, localId, departed: null, serverRead: false);

            if (string.IsNullOrEmpty(clicked.PlayerId) || _connectionData.PartyMembers.Contains(clicked)) return true;

            // A short snapshot: keep what the join always showed, the pilot we joined through.
            _connectionData.PartyMembers.Add(clicked);
            _eventBus.RaisePartyMemberJoined(clicked);
            return false;
        }

        /// <inheritdoc/>
        public IReadOnlyList<string> SyncFromSession(ISession session, string localPlayerId,
            ISet<string> departed = null, bool serverRead = true)
        {
            if (_connectionData.PartyMembers == null) return System.Array.Empty<string>();
            // A session let go between a caller's await and this call (a join or leave started) has no roster to read.
            if (session?.Players == null) return System.Array.Empty<string>();

            // Build a fast-lookup set of current session player IDs. A SPECTATOR is in the
            // session (it needs the Relay seat to watch) but is never a party member: it is
            // left out of this set too, so a member who turns spectator is REMOVED below
            // exactly as if they had left - at once, since the session states it.
            var sessionPlayerIds = new HashSet<string>();
            var spectatorIds     = new HashSet<string>();
            foreach (var p in session.Players)
            {
                if (PartySessionService.IsSpectator(p)) spectatorIds.Add(p.Id);
                else sessionPlayerIds.Add(p.Id);
            }

            // Add players that are in the session but not yet in the SOAP list;
            // refresh identity (displayName/avatarId) on members already present.
            var joinedPlayerIds = new List<string>();
            foreach (var p in session.Players)
            {
                if (string.IsNullOrEmpty(p.Id) || p.Id == localPlayerId) continue;
                if (PartySessionService.IsSpectator(p)) continue;

                var memberData = ReadMemberData(p);

                int existingIdx = -1;
                for (int i = 0; i < _connectionData.PartyMembers.Count; i++)
                {
                    if (_connectionData.PartyMembers[i].PlayerId == p.Id) { existingIdx = i; break; }
                }

                if (existingIdx < 0)
                {
                    _connectionData.PartyMembers.Add(memberData);
                    _eventBus.RaisePartyMemberJoined(memberData);
                    joinedPlayerIds.Add(p.Id);
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyMemberService] Member joined: {memberData.DisplayName} ({p.Id})");
                }
                else
                {
                    var existing = _connectionData.PartyMembers[existingIdx];
                    if (existing.DisplayName != memberData.DisplayName ||
                        existing.AvatarId    != memberData.AvatarId)
                    {
                        // Identity refresh (mid-party rename), NOT a membership
                        // change: RemoveAt + Insert fires the list's item events
                        // (party slot UI repaints) WITHOUT raising the SOAP
                        // member-joined/left events, so no invite-clear or
                        // state-machine side effects trigger. Same pattern as
                        // HostConnectionService.RefreshOnlinePlayersDiff.
                        _connectionData.PartyMembers.RemoveAt(existingIdx);
                        _connectionData.PartyMembers.Insert(existingIdx, memberData);
                        CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyMemberService] Member identity refreshed: '{existing.DisplayName}' -> '{memberData.DisplayName}' ({p.Id})");
                    }
                }
            }

            // Remove players that are in the SOAP list but no longer in the session - after
            // AbsenceStrikes.ReadsBeforeRemoval consecutive absent server reads, or at once when the
            // session stated it (a PlayerLeaving / PlayerHasLeft push, or the member turned spectator).
            for (int i = _connectionData.PartyMembers.Count - 1; i >= 0; i--)
            {
                var member = _connectionData.PartyMembers[i];
                if (member.PlayerId == localPlayerId) continue;

                if (sessionPlayerIds.Contains(member.PlayerId))
                {
                    _absences.Seen(member.PlayerId);
                    continue;
                }

                bool stated = spectatorIds.Contains(member.PlayerId)
                              || (departed != null && departed.Contains(member.PlayerId));
                if (!_absences.Absent(member.PlayerId, stated, serverRead))
                {
                    if (serverRead)
                        CSDebug.LogVerbose(CSLogChannel.Party,
                            $"[PartyMemberService] Member {member.DisplayName} ({member.PlayerId}) absent from session read " +
                            $"{_absences.StrikesFor(member.PlayerId)}/{AbsenceStrikes.ReadsBeforeRemoval} - holding the slot.");
                    continue;
                }

                string why = PartyDropReasons.ForRosterRemoval(spectatorIds.Contains(member.PlayerId), stated);
                NetSessionRecorder.Mark("partyGone", $"{member.DisplayName}: {why}");
                _connectionData.PartyMembers.RemoveAt(i);
                _eventBus.RaisePartyMemberLeft(member);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyMemberService] Member left: {member.DisplayName} ({member.PlayerId}) - {why}");
            }

            return joinedPlayerIds;
        }

        /// <inheritdoc/>
        public void ClearSilent()
        {
            _connectionData.PartyMembers?.Clear();
            _absences.Clear();
            CSDebug.LogVerbose(CSLogChannel.Party, "[PartyMemberService] Party members cleared (silent).");
        }

        /// <inheritdoc/>
        public void ClearWithEvents(string localPlayerId)
        {
            if (_connectionData.PartyMembers == null) return;
            _absences.Clear();

            for (int i = _connectionData.PartyMembers.Count - 1; i >= 0; i--)
            {
                var member = _connectionData.PartyMembers[i];
                if (member.PlayerId == localPlayerId) continue;
                _connectionData.PartyMembers.RemoveAt(i);
                _eventBus.RaisePartyMemberLeft(member);
            }

            CSDebug.LogVerbose(CSLogChannel.Party, "[PartyMemberService] Party members cleared with Left events.");
        }

        /// <inheritdoc/>
        public PartyPlayerData ReadMemberData(IReadOnlyPlayer p)
        {
            string displayName = "Unknown Pilot";
            int    avatarId    = 0;

            if (p.Properties.TryGetValue(DISPLAY_NAME_KEY, out var dn) &&
                !string.IsNullOrEmpty(dn.Value))
                displayName = dn.Value;

            if (p.Properties.TryGetValue(AVATAR_ID_KEY, out var av) &&
                int.TryParse(av.Value, out int parsed))
                avatarId = parsed;

            return new PartyPlayerData(p.Id, displayName, avatarId);
        }
    }
}
