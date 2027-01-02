// ─────────────────────────────────────────────────────────────────────────────
// PresenceLobbyService.cs
// Manages the UGS lobby-only session used for player discovery and invite
// property exchange.
//
// WHY this class exists:
//   Before extraction, HostConnectionService owned the full lifecycle of the
//   presence lobby: the _presenceLobby field, JoinPresenceLobbyAsync,
//   TryQueryAndJoinLobbyAsync, CreatePresenceLobbyAsync, DeleteOwnLobbyQuietly,
//   LeavePresenceLobbyAsync, and BuildLocalPlayerProperties.  All of these are
//   pure UGS session mechanics - none of them touch NetworkManager, invite
//   payloads, or member lists.  Extracting them here means:
//     1. HostConnectionService can hold the session reference through the
//        interface (IPresenceLobbyService.ActiveLobby) without owning it.
//     2. The join/create/race-condition logic is testable in isolation.
//     3. The player-property dict format is defined in one place.
//
// KEY CONSTRAINT:
//   This service must NOT touch NetworkManager, Relay allocations, or party
//   session logic.  Those are IPartySessionService's domain.  The presence
//   lobby is a lobby-only UGS session (no Relay) that coexists with any NM.
//
// LIFETIME:
//   Pure C# - no MonoBehaviour.  Instantiated as a field on
//   HostConnectionService for Phases 7-11.  Phase 12 registers it in Reflex DI.
//
// THREAD SAFETY:
//   Main-thread only. The one exception is PresencePushChannel's event handlers, which the SDK may raise
//   on any thread: they only set a flag (see that file).
// ─────────────────────────────────────────────────────────────────────────────

using System;
using System.Collections.Generic;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Multiplayer;
using Unity.Services.Authentication;
using Unity.Services.Core;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Manages the UGS lobby-only session used for player discovery and invite
    /// property exchange.  Handles the join-or-create flow (including the
    /// simultaneous-create race condition), graceful leave/delete, refresh, and
    /// property writes.  Does NOT touch NetworkManager or Relay.
    ///
    /// <para>
    /// The active session is exposed via <see cref="ActiveLobby"/>.  Call
    /// <see cref="JoinOrCreateAsync"/> once on auth sign-in.  Call
    /// <see cref="ForceReset"/> before attempting a reconnect (sets
    /// <see cref="ActiveLobby"/> to <c>null</c> so <see cref="JoinOrCreateAsync"/>
    /// will proceed rather than returning early).
    /// </para>
    ///
    /// Lifetime: pure C# - no MonoBehaviour.  Created as a field on
    /// <see cref="HostConnectionService"/>; will be DI-registered in Phase 12.
    /// Thread-safety: main-thread only.
    /// </summary>
    public sealed class PresenceLobbyService : IPresenceLobbyService
    {
        // ─────────────────────────────────────────────────────────────────────
        // Constants - keys and tuning
        // ─────────────────────────────────────────────────────────────────────

        private const string PRESENCE_LOBBY_GAME_MODE = "PRESENCE_LOBBY";

        /// <summary>
        /// The game mode this account's presence lobby is found and created under: <c>PRESENCE_LOBBY</c> on the shore,
        /// with the fair-play pool's suffix appended when the server put the account in the Undertow or the quitters'
        /// pool (<see cref="CosmicShore.Core.FairPlayTrust"/>, phase B). With the trust gate off it is always the shore.
        /// </summary>
        private static string PresenceGameMode => CosmicShore.Core.FairPlayTrust.PresenceGameMode(PRESENCE_LOBBY_GAME_MODE);

        /// <summary>
        /// The one query every presence-lobby read makes - the join AND the converge - so both always see the same set:
        /// the presence game mode scoped to this build's Netcode protocol, plus the protocol itself (NetProtocol, launch
        /// blocker 6). Each protocol has its own presence lobby, named by protocol ("PRESENCE_LOBBY@p24"), and the
        /// smallest-id converge runs inside it: a build never sees another version's lobbies, so it can neither invite nor
        /// be invited across versions, and the converge cannot flip between two versions' lobbies. An old build (bare
        /// "PRESENCE_LOBBY", no protocol) keeps its own lobby and never sees ours.
        /// </summary>
        private static QuerySessionsOptions PresenceQuery()
        {
            var queryOptions = new QuerySessionsOptions();
            queryOptions.FilterOptions.AddRange(NetProtocol.PresenceFilters(PresenceGameMode, NetProtocol.LocalTag));
            return queryOptions;
        }
        private const string DISPLAY_NAME_KEY         = "displayName";
        private const string AVATAR_ID_KEY            = "avatarId";
        private const string PARTY_COUNT_KEY          = "partyCount";
        private const string PARTY_MAX_KEY            = "partyMax";
        private const string MATCH_NAME_KEY           = "matchName";
        private const string INVITE_PAYLOADS_KEY      = "invite_payloads";
        private const string JOINED_PARTY_KEY         = "joined_party";
        private const string PARTY_SESSION_KEY        = "partySession";


        // ─────────────────────────────────────────────────────────────────────
        // Private state
        // ─────────────────────────────────────────────────────────────────────

        private readonly HostConnectionDataSO _connectionData;
        private readonly LobbyPropertyWriter  _propertyWriter;
        private readonly UgsRequestPolicy     _policy;

        /// <summary>
        /// UGS multiplayer service, resolved fresh at use time. Never cache
        /// <see cref="MultiplayerService.Instance"/> in the constructor - this
        /// service is a lazy DI singleton constructed during Bootstrap DI
        /// resolution, before <c>UnityServices.InitializeAsync()</c> completes,
        /// so a constructor-time read would pin null. See
        /// Docs/PartySystem/ARCHITECTURE.md (Investigation answers Q10).
        /// </summary>
        private IMultiplayerService _multiplayerService => MultiplayerService.Instance;
        private ISession _activeLobby;
        private bool     _leaving;

        /// <summary>
        /// The active lobby's push events (Block 5 step 5). Every change of <see cref="_activeLobby"/>
        /// goes through <see cref="SetActiveLobby"/>, so the channel always listens to exactly the lobby
        /// we hold: missing one of the six assignment sites would either leave a fresh lobby poll-only or
        /// keep a lobby we left raising pushes.
        /// </summary>
        private readonly PresencePushChannel _push = new();

        internal void SetActiveLobby(ISession next)
        {
            _activeLobby = next;
            _push.Attach(next);
        }

        // ─────────────────────────────────────────────────────────────────────
        // Construction
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Creates the service.
        /// </summary>
        /// <param name="connectionData">
        /// Source of local player identity fields used when building player
        /// properties (LocalDisplayName, LocalAvatarId, PartyMembers, etc.).
        /// </param>
        /// <param name="propertyWriter">
        /// Owns the lobby mutex and SaveWithRetry pattern; used by
        /// <see cref="SavePropertiesAsync"/> to write player properties safely.
        /// </param>
        public PresenceLobbyService(HostConnectionDataSO connectionData, LobbyPropertyWriter propertyWriter, UgsRequestPolicy policy)
        {
            _connectionData = connectionData;
            _propertyWriter = propertyWriter;
            _policy         = policy ?? UgsRequestPolicy.CreateDefault();
        }

        // ─────────────────────────────────────────────────────────────────────
        // IPresenceLobbyService - public API
        // ─────────────────────────────────────────────────────────────────────

        /// <inheritdoc/>
        public ISession ActiveLobby => _activeLobby;

        /// <inheritdoc/>
        public Func<IReadOnlyDictionary<string, string>> LivePropertySource { get; set; }

        /// <inheritdoc/>
        public bool ConsumeRosterDirty() => _push.ConsumeRosterDirty();

        /// <inheritdoc/>
        public bool ConsumeMembershipLost() => _push.ConsumeMembershipLost();

        /// <inheritdoc/>
        public void TakeDepartures(ISet<string> into) => _push.TakeDepartures(into);

        /// <inheritdoc/>
        /// <remarks>
        /// Three-step algorithm:
        /// <list type="number">
        ///   <item>Query UGS for an existing presence lobby.</item>
        ///   <item>If none, create one. A simultaneous creation by another client (MPPM /
        ///         near-simultaneous launch) is healed by the caller's refresh loop, which
        ///         converges on the canonical lobby a few seconds after the join.</item>
        ///   <item>On any exception, fall back to creating a new lobby.</item>
        /// </list>
        /// </remarks>
        public async UniTask JoinOrCreateAsync(int maxPlayers)
        {
            if (_activeLobby != null) return;

            // B37: with Unity Services not initialized (or nobody signed in) the SDK has no session
            // service to call, and the query and the create each threw a bare NullReferenceException
            // ("Could not create presence lobby: Object reference not set..."). Leave the lobby null
            // instead: the caller's presence rejoin tries again with back-off (3 s up to 60 s).
            string notReady = UgsNotReadyReason(ServicesState(), SignedIn());
            if (notReady != null)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] Not joining the presence lobby yet: {notReady}.");
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.Party, "[PresenceLobbyService] JoinOrCreateAsync - joining presence lobby");
            try
            {
                SetActiveLobby(await TryQueryAndJoinAsync(maxPlayers));

                if (_activeLobby == null)
                {
                    await CreateAsync(maxPlayers);

                    // A rival may have created a lobby at the same instant (MPPM or
                    // near-simultaneous launch). That split is healed by the caller's refresh
                    // loop, which converges on the canonical (smallest-id) lobby about 2 s and
                    // 7 s after the join and on every safety poll after that
                    // (HostConnectionService: ConvergeToCanonicalAsync on each fetch tick).
                    // A 1.5 s settle and a converge used to run HERE as well: measured
                    // 2026-11-17 they cost 1.9-2.6 s and one query on the boot's critical path,
                    // in front of the party session create, for a check the loop repeats.
                }
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[PresenceLobbyService] Join failed ({e.Message}) - creating new lobby as fallback.");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                if (_activeLobby == null)
                    await CreateAsync(maxPlayers);
            }

            CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] JoinOrCreateAsync complete - lobby: {_activeLobby?.Id ?? "NULL"}");
        }

        /// <summary>Outcome of the last converge, for the multiplayer debug overlay: "on canonical",
        /// "migrated", "deferred (hosting N)", "query failed", "join failed". Null before the first.</summary>
        public string LastConvergeStatus { get; private set; }

        /// <summary><c>Time.realtimeSinceStartup</c> of the last converge outcome (0 before the first).</summary>
        public float LastConvergeAtRealtime { get; private set; }

        /// <summary>How many presence lobbies the last converge query saw (more than 1 = a split).</summary>
        public int LastConvergeVisibleLobbies { get; private set; }

        void NoteConverge(string status)
        {
            LastConvergeStatus     = status;
            LastConvergeAtRealtime = UnityEngine.Time.realtimeSinceStartup;
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[PresenceLobbyService] Converge: {status} - lobby {_activeLobby?.Id ?? "(none)"}, " +
                $"{LastConvergeVisibleLobbies} presence lobbies visible.");
        }

        /// <inheritdoc/>
        public async UniTask ConvergeToCanonicalAsync(int maxPlayers)
        {
            // Query the full presence-lobby set of this protocol (rate-limit aware, like the join path).
            var queryOptions = PresenceQuery();

            IList<ISessionInfo> sessions;
            try
            {
                var results = await _policy.ExecuteAsync("presence:query",
                    async () => await _multiplayerService.QuerySessionsAsync(queryOptions).AsMainThread());
                sessions = results.Sessions;
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[PresenceLobbyService] Converge query failed ({e.GetType().Name}): {e.Message}");
                NoteConverge("query failed");
                return;
            }

            // Canonical id = smallest (ordinal) over the visible set ∪ our own lobby.
            // The smallest-id holder is the single point everyone migrates toward.
            string canonicalId = _activeLobby?.Id;
            LastConvergeVisibleLobbies = sessions?.Count ?? 0;
            if (sessions != null)
            {
                foreach (var s in sessions)
                {
                    if (string.IsNullOrEmpty(s.Id)) continue;
                    if (canonicalId == null || string.CompareOrdinal(s.Id, canonicalId) < 0)
                        canonicalId = s.Id;
                }
            }

            // Nothing to converge to, or we already hold the canonical lobby.
            if (canonicalId == null) { NoteConverge("no lobby"); return; }
            if (_activeLobby != null && _activeLobby.Id == canonicalId) { NoteConverge("on canonical"); return; }

            // A lobby we HOST and other people are sitting in is not ours to tear down.
            // The release below is DeleteOwnLobbyQuietlyAsync, which DELETES when we are the
            // host - correct for the case it was written for (the simultaneous-create race,
            // where the lobby is one we made milliseconds ago and are alone in) and destructive
            // here: converging out of an OCCUPIED lobby deletes it under its other occupants.
            // Their ISession handle dies, every refresh throws, and after
            // MAX_REFRESH_ERRORS_BEFORE_RECONNECT consecutive errors they take the
            // ForceReset -> throwaway-lobby path this system calls its main historical failure
            // surface - with their online list frozen and any in-flight invite lost the whole
            // way through. That is the shape of Docs/PresenceSystem/BUGS.md B4's second half
            // ("partied rows vanish from a third player's online panel").
            //
            // Nobody needs us to move first. Every occupant runs this same converge, on the
            // same throttle, against the same query, so they migrate to the canonical lobby
            // themselves; once they have we are alone and the next tick converges normally,
            // deleting an empty lobby - which is what the release is for. The split still
            // heals, one converge interval later, instead of evicting a room full of people.
            // Terminating by construction: members of a non-canonical lobby always migrate,
            // and only its host ever waits.
            if (_activeLobby is { IsHost: true } && _activeLobby.Players.Count > 1)
            {
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[PresenceLobbyService] Deferring converge to {canonicalId}: we host " +
                    $"{_activeLobby.Id} with {_activeLobby.Players.Count} players in it - " +
                    "migrating now would delete it under them. Retrying once they have moved.");
                NoteConverge($"deferred (hosting {_activeLobby.Players.Count})");
                return;
            }

            // Migrate down to the canonical lobby: join it FIRST so a failed join
            // never leaves us lobby-less, then release the one we were holding.
            try
            {
                // Through the policy like the converge query above and the join path below: counted
                // in the ugs[...] telemetry, held to the retry budget, and single-flight on the same
                // "presence:join:{id}" key, so a converge and a JoinOrCreate racing to the canonical
                // lobby send one join between them.
                // A membership left by an earlier Play makes this join "already a member" forever (Caleb's converge
                // failed every ~22 s for nine minutes on 2026-10-30): StaleLobbyMembership clears it and joins again.
                var joined = await StaleLobbyMembership.JoinAsync(_policy, canonicalId,
                    () => _policy.ExecuteAsync($"presence:join:{canonicalId}",
                        () => LobbyReadPacer.DuringSdkSessionCallAsync(
                            async () => await _multiplayerService.JoinSessionByIdAsync(
                                canonicalId,
                                new JoinSessionOptions { PlayerProperties = BuildLocalPlayerProperties() }).AsMainThread())),
                    leaveOnFailure: false, tag: "PresenceLobbyService");

                await DeleteOwnLobbyQuietlyAsync();   // releases the previous _activeLobby
                SetActiveLobby(joined);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] Converged to canonical presence lobby {joined.Id}.");
                NoteConverge("migrated");
            }
            catch (Exception e)
            {
                // Canonical lobby may have died between query and join - keep our
                // current lobby; the next periodic converge retries.
                CSDebug.LogWarning($"[PresenceLobbyService] Converge join to {canonicalId} failed ({e.GetType().Name}): {e.Message}");
                NoteConverge("join failed");
            }
        }

        /// <inheritdoc/>
        /// <remarks>
        /// Gracefully leaves the active lobby, deleting it only when we host it AND are alone in it
        /// (<see cref="DeletesOnLeave"/>). Exceptions from the UGS SDK are caught and swallowed so
        /// callers always reach the <c>finally</c> cleanup even on broken connections.
        /// </remarks>
        public async UniTask LeaveAsync()
        {
            if (_activeLobby == null || _leaving) return;
            _leaving = true;
            // Stop listening first: deleting a lobby we host raises its Deleted, and our own leave must
            // not read as being thrown out (it would start a rejoin of the lobby we are leaving).
            _push.Detach();
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] LeaveAsync - lobby: {_activeLobby.Id}, IsHost: {_activeLobby.IsHost}");
            try
            {
                if (DeletesOnLeave(_activeLobby.IsHost, _activeLobby.Players?.Count ?? 0))
                    await _activeLobby.AsHost().DeleteAsync().AsMainThread();
                else
                    await _activeLobby.LeaveAsync().AsMainThread();
            }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] Leave error (session may already be gone) ({e.GetType().Name}): {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
            }
            finally
            {
                SetActiveLobby(null);
                _leaving     = false;
            }
        }

        /// <summary>
        /// Whether leaving the presence lobby deletes it: only when we host it and nobody else is in it.
        /// The presence lobby is the ONE lobby every online player sits in, and whoever created it hosts
        /// it. Deleting it on leave evicted everybody: when ys1 stopped Play, Caleb's next refresh got
        /// <c>NotInLobby</c> and his party sat in <c>Reconnecting</c> for the rest of the session (B32,
        /// Docs/PartySystem/BUGS.md). A host that leaves an occupied lobby just leaves; UGS Lobby makes
        /// another member the host. The same rule <see cref="ConvergeToCanonicalAsync"/> keeps.
        /// </summary>
        internal static bool DeletesOnLeave(bool isHost, int playerCount) => isHost && playerCount <= 1;

        /// <inheritdoc/>
        public async UniTask RefreshAsync()
        {
            var lobby = _activeLobby;
            if (lobby == null) return;
            await LobbyReadPacer.RefreshAsync(lobby);

            // B66: the service removed us while we could not hear it (a long freeze kills the websocket, so
            // no RemovedFromSession push), and the lobby is public, so the read still succeeds as a
            // non-member. Say what the service would have said: the caller's Gone recovery rejoins at once.
            if (LocalPlayerMissing(lobby.Players?.Count ?? 0, lobby.CurrentPlayer != null))
                throw new SessionException("The presence lobby read no longer lists this player.",
                    SessionError.NotInLobby, null);
        }

        /// <summary>
        /// Whether a presence lobby just read from the server no longer holds this player (B66): the roster
        /// has players and no entry of ours. An empty roster is a read that told us nothing. Pure, so it is
        /// tested without a lobby.
        /// </summary>
        internal static bool LocalPlayerMissing(int rosterCount, bool localPlayerInRoster) =>
            rosterCount > 0 && !localPlayerInRoster;

        /// <inheritdoc/>
        /// <remarks>
        /// Acquires the lobby mutex via <see cref="LobbyPropertyWriter.WriteAsync"/>;
        /// do NOT call while already holding the mutex (e.g. from inside
        /// <see cref="HostConnectionService"/>'s RefreshAsync cycle).  For in-mutex
        /// writes, set properties directly then call
        /// <see cref="LobbyPropertyWriter.SaveAsync"/> explicitly.
        /// </remarks>
        public async UniTask SavePropertiesAsync(
            Dictionary<string, PlayerProperty> properties,
            string operationName)
        {
            if (_activeLobby == null || properties == null || properties.Count == 0) return;

            // Capture the lobby reference so the lambda doesn't re-evaluate the
            // property on each call - the session reference is stable during a write.
            var lobby = _activeLobby;
            await _propertyWriter.WriteAsync(
                lobby,
                () =>
                {
                    foreach (var kv in properties)
                        lobby.CurrentPlayer.SetProperty(kv.Key, kv.Value);
                },
                operationName);
        }

        /// <inheritdoc/>
        /// <remarks>
        /// Does NOT call the UGS SDK - just clears the internal reference so
        /// <see cref="JoinOrCreateAsync"/> will proceed rather than returning early.
        /// Call this when a broken connection is detected before triggering a
        /// reconnect via <see cref="JoinOrCreateAsync"/>.
        /// </remarks>
        public void ForceReset()
        {
            CSDebug.LogVerbose(CSLogChannel.Party, "[PresenceLobbyService] ForceReset - clearing active lobby reference for reconnect.");
            SetActiveLobby(null);
        }

        // ─────────────────────────────────────────────────────────────────────
        // Internal - player property builder
        //
        // Kept internal (not on the interface) because it is also called from
        // HostConnectionService for party session joins.  Phase 9 (PartySessionService)
        // will absorb those call sites, at which point this method becomes private.
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Builds the standard player-property dictionary used when joining or
        /// creating UGS sessions (both presence lobby and party session).
        ///
        /// All 9 properties are always present so no key is missing on the first
        /// refresh; absent keys in UGS look the same as empty-value keys, which
        /// causes "invite_payloads not found" false negatives.
        /// </summary>
        internal Dictionary<string, PlayerProperty> BuildLocalPlayerProperties()
        {
            int partyCount = _connectionData.PartyMembers != null ? _connectionData.PartyMembers.Count : 0;
            // The party size (4 - one size since B25, the same number the session's seats enforce):
            // what every other peer renders as "N/M" and what their LOBBY FULL badge compares against.
            int partyMax   = _connectionData.MaxPartySlots;

            var props = new Dictionary<string, PlayerProperty>
            {
                { DISPLAY_NAME_KEY,    new PlayerProperty(string.IsNullOrEmpty(_connectionData.LocalDisplayName) ? "Pilot" : _connectionData.LocalDisplayName, VisibilityPropertyOptions.Public) },
                { AVATAR_ID_KEY,       new PlayerProperty(_connectionData.LocalAvatarId.ToString(),    VisibilityPropertyOptions.Public) },
                { PARTY_COUNT_KEY,     new PlayerProperty(partyCount.ToString(), VisibilityPropertyOptions.Public) },
                { PARTY_MAX_KEY,       new PlayerProperty(partyMax.ToString(),   VisibilityPropertyOptions.Public) },
                { MATCH_NAME_KEY,      new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                { JOINED_PARTY_KEY,    new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                { INVITE_PAYLOADS_KEY, new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                // The joinable/spectatable session id (HostConnectionService.PARTY_SESSION_KEY).
                // Seeded empty like every stateful key; the live overlay below fills it in.
                { PARTY_SESSION_KEY,   new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                // "1" once the lava lamp is up (HostConnectionService.READY_KEY): a booting player is not listed
                // online. Seeded empty; the live overlay below fills it in on a rejoin.
                { HostConnectionService.READY_KEY, new PlayerProperty(string.Empty, VisibilityPropertyOptions.Public) },
            };

            // State-preserving rejoin (Docs/PresenceSystem/BUGS.md B4): a lobby
            // rejoin used to reset the stateful keys to empty, wiping in-flight
            // invites and a guest's joined_party advertisement - which is why
            // convergence had to be PAUSED while an invite was outstanding or a
            // party had formed, freezing lobby splits exactly when a 3rd player
            // was being invited. Overlaying live values here makes every rejoin
            // path (initial, reconnect, converge-migration) state-safe, so the
            // pause is gone. The source is HostConnectionService - still the
            // single writer of these values; this service only carries them.
            var live = LivePropertySource?.Invoke();
            if (live != null)
            {
                foreach (var kv in live)
                {
                    if (string.IsNullOrEmpty(kv.Key) || string.IsNullOrEmpty(kv.Value)) continue;
                    props[kv.Key] = new PlayerProperty(kv.Value, VisibilityPropertyOptions.Public);
                }
            }

            return props;
        }

        // ─────────────────────────────────────────────────────────────────────
        // Private helpers
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Queries the UGS session list for an existing presence lobby and joins the
        /// first available one.  Returns <c>null</c> if no lobby exists or all join
        /// attempts fail.
        /// </summary>
        private async UniTask<ISession> TryQueryAndJoinAsync(int maxPlayers)
        {
            var queryOptions = PresenceQuery();

            float queryStart = UnityEngine.Time.realtimeSinceStartup;
            var results = await _policy.ExecuteAsync("presence:query",
                async () => await _multiplayerService.QuerySessionsAsync(queryOptions).AsMainThread());
            IList<ISessionInfo> sessions = results.Sessions;
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[PresenceLobbyService] Presence query: {sessions?.Count ?? 0} lobbies in " +
                $"{UnityEngine.Time.realtimeSinceStartup - queryStart:0.0}s.");

            if (sessions == null || sessions.Count == 0) return null;

            // Deterministic order across all clients: always attempt the
            // lexicographically smallest id first so simultaneous joiners converge
            // on the same lobby instead of fanning out across different rivals.
            var ordered = new List<ISessionInfo>(sessions);
            ordered.Sort((a, b) => string.CompareOrdinal(a.Id, b.Id));

            foreach (var session in ordered)
            {
                // Skip if we somehow already hold a session with this id.
                if (_activeLobby != null && session.Id == _activeLobby.Id) continue;

                try
                {
                    float joinStart = UnityEngine.Time.realtimeSinceStartup;
                    // The previous Play's membership (Stop without a leave) is cleared and the join made again.
                    var joined = await StaleLobbyMembership.JoinAsync(_policy, session.Id,
                        () => _policy.ExecuteAsync($"presence:join:{session.Id}",
                            () => LobbyReadPacer.DuringSdkSessionCallAsync(
                                async () => await _multiplayerService.JoinSessionByIdAsync(
                                    session.Id,
                                    new JoinSessionOptions { PlayerProperties = BuildLocalPlayerProperties() }).AsMainThread())),
                        leaveOnFailure: false, tag: "PresenceLobbyService");
                    CSDebug.LogVerbose(CSLogChannel.Party,
                        $"[PresenceLobbyService] Joined existing presence lobby {joined.Id} (capacity {maxPlayers}) in " +
                        $"{UnityEngine.Time.realtimeSinceStartup - joinStart:0.0}s.");
                    return joined;
                }
                catch (Exception e)
                {
                    CSDebug.LogWarning($"[PresenceLobbyService] Failed to join session {session.Id}: {e.Message}");
                }
            }

            return null;
        }

        /// <summary>
        /// Creates a new presence lobby and stores it in <see cref="_activeLobby"/>.
        /// Runs under <see cref="UgsRequestPolicy.ExecuteAsync{T}"/> (key <c>presence:create</c>).
        /// </summary>
        private async UniTask CreateAsync(int maxPlayers)
        {
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] Creating new presence lobby (maxPlayers={maxPlayers})");
            try
            {
                var opts = new SessionOptions
                {
                    MaxPlayers        = maxPlayers,
                    IsLocked          = false,
                    IsPrivate         = false,
                    PlayerProperties  = BuildLocalPlayerProperties(),
                    // Scoped to this build's protocol, with the protocol beside it: what PresenceQuery asks for.
                    SessionProperties = NetProtocol.PresenceSessionProperties("gameMode", PresenceGameMode, NetProtocol.LocalTag)
                };

                SetActiveLobby(await _policy.ExecuteAsync("presence:create",
                    () => LobbyReadPacer.DuringSdkSessionCallAsync(
                        async () => await _multiplayerService.CreateSessionAsync(opts).AsMainThread())));
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] Created presence lobby {_activeLobby.Id}.");
            }
            catch (Exception e)
            {
                // B37: a failure the presence rejoin recovers from (a timeout, a 429, the SDK's own
                // wrapped errors) is a warning; anything else is a fault in our code or in how we call the
                // SDK, logged whole so the ledger keeps the frame that threw (it used to keep only the
                // message, so the September NullReferenceException could never be traced).
                if (CreateFailureIsRetryable(UgsRequestPolicy.Classify(e)))
                    CSDebug.LogWarning($"[PresenceLobbyService] Could not create presence lobby ({e.GetType().Name}): {e.Message} - the presence rejoin tries again.");
                else
                    CSDebug.LogError($"[PresenceLobbyService] Could not create presence lobby: {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
            }
        }

        /// <summary>
        /// Why the presence lobby cannot be reached yet, or null when it can: Unity Services must be
        /// initialized and a player signed in before the SDK has a session service to call (B37).
        /// </summary>
        internal static string UgsNotReadyReason(ServicesInitializationState state, bool signedIn)
        {
            if (state != ServicesInitializationState.Initialized) return $"Unity Services are {state}";
            if (!signedIn) return "nobody is signed in";
            return null;
        }

        /// <summary>A create failure the presence rejoin's back-off recovers from (B37).</summary>
        internal static bool CreateFailureIsRetryable(UgsFailureClass failure) =>
            failure is UgsFailureClass.Transient or UgsFailureClass.RateLimited
                    or UgsFailureClass.Benign or UgsFailureClass.Cancelled;

        static ServicesInitializationState ServicesState()
        {
            try { return UnityServices.State; }
            catch { return ServicesInitializationState.Uninitialized; }
        }

        static bool SignedIn()
        {
            try { return AuthenticationService.Instance is { IsSignedIn: true }; }
            catch { return false; }
        }

        /// <summary>
        /// Leaves or deletes the active lobby without throwing.  Used to release
        /// a lobby that lost a race condition (a rival lobby was created at the
        /// same moment and we are merging into theirs).
        ///
        /// <para>
        /// CONTRACT - only call this on a lobby we are ALONE in. When we are its host this
        /// DELETES it, which is right for the race-loser it was written for (created
        /// milliseconds ago, nobody else in it) and evicts everybody if it is not. The
        /// caller decides; <see cref="ConvergeToCanonicalAsync"/> defers its migration while
        /// the lobby it hosts still has other players in it, and that guard carries the full
        /// reasoning. A future caller that needs to release an OCCUPIED lobby it hosts needs
        /// a non-destructive release, not this one.
        /// </para>
        /// </summary>
        private async UniTask DeleteOwnLobbyQuietlyAsync()
        {
            if (_activeLobby == null) return;
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PresenceLobbyService] DeleteOwnLobbyQuietly - releasing race-lost lobby {_activeLobby.Id}.");
            _push.Detach();   // our own delete must not read as being thrown out (see LeaveAsync)
            try
            {
                if (_activeLobby.IsHost)
                    await _activeLobby.AsHost().DeleteAsync().AsMainThread();
                else
                    await _activeLobby.LeaveAsync().AsMainThread();
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[PresenceLobbyService] DeleteOwnLobby error: {e.Message}");
            }
            finally
            {
                SetActiveLobby(null);
            }
        }

    }
}
