// ─────────────────────────────────────────────────────────────────────────────
// PartySessionService.cs
// Owns the UGS Relay-backed party session lifecycle.
//
// WHY this class exists:
//   Before extraction, all party session state (_partySession, _partySessionCreatedAt)
//   and the session create/join logic lived in HostConnectionService alongside
//   lobby code, member-sync code, invite code, and refresh scheduling.  Extracting
//   the session lifecycle here gives it a single, documentable home and makes
//   every session state change observable through ActiveSession and
//   CreatedAtUnscaledTime.
//
// KEY CONSTRAINT: this service does NOT touch NetworkManager.
//   Netcode startup/shutdown (NM.StartHost(), NM.Shutdown()) is
//   HostConnectionService's responsibility for Phases 9-10 and will move to
//   INetworkTransitionService in Phase 11.  This service only manages the UGS
//   session object returned by MultiplayerService.Instance.
//
// RETRY POLICY:
//   Every UGS call runs through UgsRequestPolicy.ExecuteAsync (Assets/_Scripts/Utility/UgsRequestPolicy.cs):
//   one classifier, exponential back-off with jitter per failure class, single-flight by operation
//   key ("party:create", "party:join:{id}") and a per-client retry budget. This file used to carry
//   three retry loops of its own with three private classifiers; since 2026-10-07 it carries none
//   (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md §5.4). Non-retryable errors
//   (Gone / Full / Fatal) propagate to the caller (AcceptInviteAsync), which logs and rethrows them
//   for fail-fast recovery.
//
// LIFETIME:
//   Pure C# - no MonoBehaviour.  Instantiated as a field on
//   HostConnectionService for Phases 9-11.  Phase 12 registers it in Reflex DI.
//
// THREAD SAFETY:
//   Main-thread only.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Manages the UGS Relay-backed party session: create, join, leave, refresh.
    ///
    /// <para>
    /// Owns the <see cref="ActiveSession"/> reference and the
    /// <see cref="CreatedAtUnscaledTime"/> timestamp used to enforce the
    /// post-creation grace period.  All NetworkManager lifecycle operations
    /// (Shutdown, StartHost) remain in the caller for Phase 9 and will move to
    /// <see cref="NetworkTransitionService"/> in Phase 11.
    /// </para>
    ///
    /// Lifetime: pure C# - no MonoBehaviour.  Created as a field on
    /// <see cref="HostConnectionService"/>; will be DI-registered in Phase 12.
    /// Thread-safety: main-thread only.
    /// </summary>
    public sealed class PartySessionService : IPartySessionService
    {
        // ─────────────────────────────────────────────────────────────────────
        // Constants
        // ─────────────────────────────────────────────────────────────────────


        // Lobby player-property keys - written during session create/join so
        // other lobby members can see our display name, party info, etc.
        private const string DISPLAY_NAME_KEY    = "displayName";
        private const string AVATAR_ID_KEY       = "avatarId";
        private const string PARTY_COUNT_KEY     = "partyCount";
        private const string PARTY_MAX_KEY       = "partyMax";
        private const string MATCH_NAME_KEY      = "matchName";
        private const string JOINED_PARTY_KEY    = "joined_party";
        private const string INVITE_PAYLOADS_KEY = "invite_payloads";

        /// <summary>
        /// Session player-property key a SPECTATOR sets to "1" on join. Read by
        /// <see cref="IsSpectator"/> on every peer so the party roster, the host's admit
        /// scan and the party-size publish all leave spectators out. Absent or empty on
        /// every ordinary member.
        /// </summary>
        public const string SPECTATOR_KEY = "spectator";

        /// <summary>True when the session player joined as a spectator (see <see cref="SPECTATOR_KEY"/>).</summary>
        public static bool IsSpectator(IReadOnlyPlayer p) =>
            p != null &&
            p.Properties != null &&
            p.Properties.TryGetValue(SPECTATOR_KEY, out var prop) &&
            prop.Value == "1";

        // ─────────────────────────────────────────────────────────────────────
        // Dependencies + state
        // ─────────────────────────────────────────────────────────────────────

        private readonly HostConnectionDataSO _connectionData;
        private readonly GameDataSO _gameData;
        private readonly UgsRequestPolicy _policy;
        private readonly IdentitySaveCoalescer _identitySave = new();

        /// <summary>
        /// UGS multiplayer service, resolved fresh at use time. Never cache
        /// <see cref="MultiplayerService.Instance"/> in the constructor - this
        /// service is a lazy DI singleton constructed during Bootstrap DI
        /// resolution, before <c>UnityServices.InitializeAsync()</c> completes,
        /// so a constructor-time read would pin null. See
        /// Docs/PartySystem/ARCHITECTURE.md (Investigation answers Q10).
        /// </summary>
        private IMultiplayerService _multiplayerService => MultiplayerService.Instance;

        // ─────────────────────────────────────────────────────────────────────
        // IPartySessionService - state properties
        // ─────────────────────────────────────────────────────────────────────

        /// <inheritdoc/>
        /// <remarks>
        /// Backed by <c>GameDataSO.ActiveSession</c> - single source of truth
        /// for the active Relay session reference, shared with every other
        /// reader (HCS, MultiplayerSetup, MultiplayerMiniGameControllerBase,
        /// Player, etc.). See Docs/PartySystem/ARCHITECTURE.md locked design.
        /// </remarks>
        public ISession ActiveSession
        {
            get => _gameData.ActiveSession;
            private set => _gameData.ActiveSession = value;
        }

        /// <inheritdoc/>
        public float CreatedAtUnscaledTime { get; private set; }

        /// <inheritdoc/>
        public event Action<string> PlayerLeaving;

        /// <summary>
        /// Relay for the underlying <c>ISession.PlayerLeaving</c>.  Wired immediately
        /// after every <see cref="ActiveSession"/> assignment (create/join) and unwired
        /// in <see cref="ClearSession"/> - the single point that nulls the reference -
        /// so no handler outlives the session object it was attached to.
        /// </summary>
        private void OnSessionPlayerLeaving(string playerId)
        {
            _departures.Report(playerId);   // Block 5 step 7: a stated departure skips the second read
            PlayerLeaving?.Invoke(playerId);
        }

        // Block 5 (push instead of poll): the session's roster events. The SDK applies a change to the
        // local session BEFORE it raises these, so ISession.Players is already current and the drain
        // needs no GET. Each handler only sets a flag, since the SDK may raise from a continuation that
        // is not Unity's frame: HostConnectionService.Update drains it on the main thread (rule from
        // the August presence work, B16 there).
        private int _rosterChanged;
        private readonly DepartureReports _departures = new();

        /// <inheritdoc/>
        public void TakeDepartures(System.Collections.Generic.ISet<string> into) => _departures.TakeInto(into);

        /// <inheritdoc/>
        public bool ConsumeRosterChanged()
        {
            MarkLoss();   // polled on the main thread while a session is held, so the mark lands within a frame or so
            return System.Threading.Interlocked.Exchange(ref _rosterChanged, 0) == 1;
        }

        private void MarkRosterChanged() => System.Threading.Interlocked.Exchange(ref _rosterChanged, 1);
        private void OnSessionPlayerJoined(string playerId) => MarkRosterChanged();
        private void OnSessionPlayerHasLeft(string playerId)
        {
            _departures.Report(playerId);
            MarkRosterChanged();
        }
        private void OnSessionPlayerPropertiesChanged() => MarkRosterChanged();

        // B68: the service's own word that this machine is out of the session. The Sessions SDK then closes the Netcode
        // link itself, and without this the log said only "Host disconnected". ClearSession marks it too, in case the
        // recovery gets there first; Take makes it one mark.
        private readonly SessionLossReport _loss = new();
        private void OnSessionRemovedUs() => _loss.Note(PartyDropReasons.RemovedByOthers);
        private void OnSessionDeleted()   => _loss.Note(PartyDropReasons.SessionDeleted);

        private void MarkLoss()
        {
            string why = _loss.Take();
            if (why != null) NetSessionRecorder.Mark("sessionLost", why);
        }

        /// <summary>Wires every session event this service listens to; called right after each assignment.</summary>
        internal void Attach(ISession session)
        {
            session.PlayerLeaving           += OnSessionPlayerLeaving;
            session.PlayerJoined            += OnSessionPlayerJoined;
            session.PlayerHasLeft           += OnSessionPlayerHasLeft;
            session.PlayerPropertiesChanged += OnSessionPlayerPropertiesChanged;
            session.RemovedFromSession      += OnSessionRemovedUs;
            session.Deleted                 += OnSessionDeleted;
            session.Changed                 += LobbyReadPacer.NoteSdkSessionChanged;   // B54: the SDK may have just read it
        }

        internal void Detach(ISession session)
        {
            session.PlayerLeaving           -= OnSessionPlayerLeaving;
            session.PlayerJoined            -= OnSessionPlayerJoined;
            session.PlayerHasLeft           -= OnSessionPlayerHasLeft;
            session.PlayerPropertiesChanged -= OnSessionPlayerPropertiesChanged;
            session.RemovedFromSession      -= OnSessionRemovedUs;
            session.Deleted                 -= OnSessionDeleted;
            session.Changed                 -= LobbyReadPacer.NoteSdkSessionChanged;
        }

        // ─────────────────────────────────────────────────────────────────────
        // Construction
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Creates the party session service.
        /// </summary>
        /// <param name="connectionData">
        /// Shared party state container.  Read for player identity (display name,
        /// avatar id) when building player properties for session create/join.
        /// </param>
        /// <param name="gameData">
        /// Shared game-data SO. Backs <see cref="ActiveSession"/> - every reader
        /// of the active session reference (this service, HCS, game controllers,
        /// MultiplayerSetup) goes through the same field.
        /// </param>
        public PartySessionService(HostConnectionDataSO connectionData, GameDataSO gameData, UgsRequestPolicy policy)
        {
            _connectionData = connectionData;
            _gameData = gameData;
            _policy   = policy ?? UgsRequestPolicy.CreateDefault();
            // What the Online list and the party tree show, marked on the test log as it changes (Play only).
            RosterMarks.Attach(connectionData, () => ActiveSession?.Id);
        }

        // ─────────────────────────────────────────────────────────────────────
        // IPartySessionService - session lifecycle
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Creates a new private Relay-backed party session and sets
        /// <see cref="ActiveSession"/>.  No-op if a session is already active.
        ///
        /// <para>
        /// Runs under <see cref="UgsRequestPolicy.ExecuteAsync{T}"/> (key <c>party:create</c>):
        /// jittered back-off on rate-limit / transient failures, one retry on a host conflict (NM
        /// still shutting down). Caller is responsible for shutting down the local NetworkManager
        /// BEFORE calling this method.
        /// </para>
        /// </summary>
        /// <param name="maxPlayers">Maximum simultaneous players.</param>
        public async UniTask CreateAsync(int maxPlayers)
        {
            if (ActiveSession != null) return;

            // The Relay region is the player's choice in Settings > REGION (RelayRegionPreference; null = Auto, the
            // region closest to this host). Every guest connects to it, so it is the one number that decides a
            // cross-continent party's ping. A region Relay refuses falls back to Auto once.
            // Single-flight under "party:create": two callers racing to create collapse into one
            // request and both observe the same session. The policy retries RateLimited / Transient
            // / Benign failures with jittered back-off and a Conflict (NetworkManager still shutting
            // down) exactly once; everything else propagates.
            float createStart = Time.unscaledTime;
            var (session, region) = await RelayRegionPreference.CreateWithFallbackAsync(r =>
            {
                var opts = new SessionOptions
                {
                    MaxPlayers       = maxPlayers,
                    IsLocked         = false,
                    IsPrivate        = true,
                    PlayerProperties = BuildLocalPlayerProperties(),
                    // The session carries this build's Netcode protocol too (NetProtocol): the party session is the match
                    // session, so every session this game makes says which builds can play in it.
                    SessionProperties = new Dictionary<string, SessionProperty>
                    {
                        { NetProtocol.PropertyKey, NetProtocol.SessionProperty(NetProtocol.LocalTag) },
                    },
                }.WithRelayNetwork(r);
                return _policy.ExecuteAsync("party:create",
                    () => LobbyReadPacer.DuringSdkSessionCallAsync(
                        async () => await _multiplayerService.CreateSessionAsync(opts).AsMainThread()));
            }, "party:create");
            if (ReferenceEquals(ActiveSession, session)) return; // the coalesced second caller
            RelayRegionPreference.MarkHostedSession(region);
            ActiveSession          = session;
            CreatedAtUnscaledTime  = Time.unscaledTime;
            Attach(ActiveSession);
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Created party session {ActiveSession.Id} (maxPlayers={maxPlayers}, region={region ?? "auto"}) in {Time.unscaledTime - createStart:0.0}s.");
        }

        /// <summary>
        /// Joins an existing party session by its UGS session ID and sets
        /// <see cref="ActiveSession"/>.
        ///
        /// </summary>
        /// <param name="sessionId">
        /// The UGS Relay session id published by the host after they call
        /// <see cref="CreateAsync"/>.
        /// </param>
        public UniTask JoinByIdAsync(string sessionId) => JoinByIdAsync(sessionId, asSpectator: false);

        /// <inheritdoc/>
        public async UniTask JoinByIdAsync(string sessionId, bool asSpectator)
        {
            var opts = new JoinSessionOptions { PlayerProperties = BuildLocalPlayerProperties(asSpectator) };

            // Two clients accepting the same host's invite near-simultaneously can collide on the
            // host's session state, so one join throws a transient error before the NM client even
            // starts; the policy retries it. Non-retryable errors propagate to the caller
            // (HostConnectionService.AcceptInviteAsync), which logs and rethrows so
            // PartyInviteController fails fast. See Docs/PartySystem/ARCHITECTURE.md (Q5).
            // Through StaleLobbyMembership: a failed join (most often a Relay allocation that died with a frozen
            // host, "join code not found") left us listed in the lobby, and every later join into it was refused
            // "already a member" (the four-player test of 2026-10-30). Now a failure removes us, and a stale
            // membership is cleared and the join made again (up to twice, B40 again 2026-12-03).
            // Under a time limit (B51): the SDK's join can stay pending for good - three simultaneous joins did, for
            // 5.5 minutes, with the host already listing all three. At the limit the join fails like any other
            // (UgsCallTimedOutException, not retried), StaleLobbyMembership removes us from the lobby the SDK did
            // join, and the caller's recovery returns the pilot to a solo party.
            string joinKey     = $"party:join:{sessionId}";
            int    joinLimitMs = Math.Max(0, _policy.Settings.joinTimeoutSeconds) * 1000;
            var session = await StaleLobbyMembership.JoinAsync(_policy, sessionId,
                () => _policy.ExecuteAsync(joinKey,
                    () => _policy.WithDeadlineAsync(joinKey,
                        () => LobbyReadPacer.DuringSdkSessionCallAsync(
                            async () => await _multiplayerService.JoinSessionByIdAsync(sessionId, opts).AsMainThread()),
                        joinLimitMs, LeaveLateJoin)),
                leaveOnFailure: true, tag: "PartySessionService");
            if (ReferenceEquals(ActiveSession, session)) return; // the coalesced second caller
            // Launch blocker 6: a party session made by a build that speaks another Netcode protocol (or by an old build
            // that publishes none) is left at once, before the Netcode connection is awaited - the host would refuse us
            // with "NetworkConfig mismatch" and the player would see only a generic bounce (B35). The caller turns the
            // exception into the authored "update your game" toast (PartyInviteController).
            await LeaveIfProtocolMismatchAsync(session);
            ActiveSession = session;
            Attach(ActiveSession);
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Joined party session {ActiveSession.Id}.");
        }

        /// <summary>
        /// A join given up at its time limit answered after all: nobody holds this session, so leave it.
        /// </summary>
        private void LeaveLateJoin(ISession late)
        {
            if (late == null || ReferenceEquals(late, ActiveSession)) return;
            CSDebug.LogWarning($"[PartySessionService] A join given up at its time limit finished late (session {late.Id}) - leaving it.");
            LeaveQuietlyAsync(late).Forget();
        }

        private static async UniTaskVoid LeaveQuietlyAsync(ISession session)
        {
            try { await session.LeaveAsync().AsMainThread(); }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Leaving the late session did not go through ({e.GetType().Name}): {e.Message}");
            }
        }

        /// <summary>
        /// Reads the protocol every other member of a just-joined session publishes (<see cref="NetProtocol.PropertyKey"/>)
        /// and, when any differs or is missing, leaves the session and throws <see cref="ProtocolMismatchException"/>.
        /// A session with nobody else in it passes: there is nothing to compare, and the join's own outcome decides.
        /// </summary>
        private static async UniTask LeaveIfProtocolMismatchAsync(ISession session)
        {
            if (session?.Players == null) return;
            string localId = session.CurrentPlayer?.Id;
            var protocols = new List<string>();
            var names     = new List<string>();
            foreach (var p in session.Players)
            {
                if (p == null || p.Id == localId) continue;
                protocols.Add(p.Properties != null && p.Properties.TryGetValue(NetProtocol.PropertyKey, out var pv) ? pv?.Value : null);
                names.Add(p.Properties != null && p.Properties.TryGetValue(DISPLAY_NAME_KEY, out var dn) ? dn?.Value : null);
            }

            string local   = NetProtocol.LocalTag;
            var    verdict = NetProtocol.DecideAgainstMembers(local, protocols, out int at);
            if (verdict is ProtocolCompatibility.Same or ProtocolCompatibility.NoPeers) return;

            string remote = at >= 0 ? protocols[at] : null;
            string name   = at >= 0 ? names[at] : null;
            CSDebug.LogWarning($"[PartySessionService] Leaving party session {session.Id}: {verdict} - this build's protocol is " +
                               $"{local}, member '{name}' publishes {(string.IsNullOrEmpty(remote) ? "none" : remote)}.");
            NetSessionRecorder.Mark("protocolMismatch", $"{verdict} local={local} remote={(string.IsNullOrEmpty(remote) ? "none" : remote)}");
            try
            {
                await session.LeaveAsync().AsMainThread();
            }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Leave after protocol mismatch failed ({e.GetType().Name}): {e.Message}");
            }
            throw new ProtocolMismatchException(verdict, local, remote, name);
        }

        /// <summary>
        /// Leaves the active session (deletes if host, leaves if client) and clears
        /// <see cref="ActiveSession"/>.  Safe to call when no session is active.
        /// </summary>
        public async UniTask LeaveAsync()
        {
            if (ActiveSession == null) return;
            var session = ActiveSession;
            bool wasHost = session.IsHost;
            ClearSession();
            NetSessionRecorder.Mark("sessionLeft", wasHost ? "host" : "guest");
            try
            {
                if (wasHost)
                    await session.AsHost().DeleteAsync().AsMainThread();
                else
                    await session.LeaveAsync().AsMainThread();
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Left party session {session.Id}.");
            }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Leave error (session already gone?): {e.Message}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                // A client whose leave failed may still be listed in that party's lobby, and its next join there would
                // be refused "already a member" (B40: Will's join 44 s after leaving Caleb's party, 2026-12-02). Remove
                // ourselves now; a 404 (not listed, or the lobby is gone) is swallowed. One request, only on a failed leave.
                if (!wasHost)
                {
                    bool removed = await StaleLobbyMembership.TryRemoveSelfAsync(_policy, session.Id, "PartySessionService");
                    NetSessionRecorder.Mark("staleMembership", $"PartySessionService: client leave failed, removed={removed}");
                }
            }
        }

        /// <summary>
        /// Refreshes the active session's player list from the UGS backend.
        /// Throws on SDK errors - caller is responsible for error handling and
        /// grace-period enforcement.
        /// </summary>
        public async UniTask RefreshAsync()
        {
            if (ActiveSession == null) return;
            await LobbyReadPacer.RefreshAsync(ActiveSession);
        }

        /// <inheritdoc/>
        /// <remarks>
        /// Called on every profile change (each crystal, each spend), so a repeat of what this session already holds is
        /// skipped and saves made while one runs are merged (<see cref="IdentitySaveCoalescer"/>, BUGS.md B56).
        /// </remarks>
        public UniTask UpdateLocalPlayerPropertiesAsync(string displayName, int avatarId)
        {
            var session = ActiveSession;
            if (session == null) return UniTask.CompletedTask;
            return _identitySave.RequestAsync(session.Id,
                string.IsNullOrEmpty(displayName) ? "Pilot" : displayName, avatarId, SaveLocalPlayerPropertiesAsync);
        }

        async UniTask<bool> SaveLocalPlayerPropertiesAsync(string sessionId, string displayName, int avatarId)
        {
            var session = ActiveSession;
            if (session == null || session.Id != sessionId) return true; // left or moved on: nothing to save there

            try
            {
                // Through the policy like every other UGS write (LobbyPropertyWriter.SaveAsync is the
                // model): no single-flight key - two saves may carry different names - and on a retry
                // the session is re-read first (a stale player index is the usual reason a save
                // fails, Docs/PresenceSystem/BUGS.md B1). The properties are set INSIDE the attempt so
                // a re-read can never leave the retry saving without them.
                bool firstAttempt = true;
                await _policy.ExecuteAsync(null, async () =>
                {
                    if (!firstAttempt)
                    {
                        try { await LobbyReadPacer.RefreshAsync(session); } catch { /* best-effort resync before the retry */ }
                    }
                    firstAttempt = false;
                    session.CurrentPlayer.SetProperty(DISPLAY_NAME_KEY,
                        new PlayerProperty(displayName, VisibilityPropertyOptions.Public));
                    session.CurrentPlayer.SetProperty(AVATAR_ID_KEY,
                        new PlayerProperty(avatarId.ToString(), VisibilityPropertyOptions.Public));
                    await session.SaveCurrentPlayerDataAsync().AsMainThread();
                });
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Local player properties updated (displayName='{displayName}').");
                return true;
            }
            catch (Exception e)
            {
                // Non-fatal: peers keep the stale name until the next change or (re)join. Never throw into the
                // profile-change event chain.
                CSDebug.LogWarning(
                    $"[PartySessionService] UpdateLocalPlayerProperties failed ({e.GetType().Name}): {e.Message}");
                return false;
            }
        }

        /// <summary>
        /// Synchronously clears <see cref="ActiveSession"/> and
        /// <see cref="CreatedAtUnscaledTime"/> without calling the UGS SDK.
        ///
        /// <para>
        /// Use when the session reference should be discarded without a graceful
        /// leave (e.g., game→menu transition stale-session clear, or after a
        /// non-rate-limit refresh failure when retaining the session would trigger
        /// duplicate creation that kicks the joining client).
        /// </para>
        /// </summary>
        public void ClearSession()
        {
            if (ActiveSession == null) return;
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PartySessionService] Clearing session reference {ActiveSession.Id}.");
            Detach(ActiveSession);
            MarkLoss();
            ActiveSession         = null;
            System.Threading.Interlocked.Exchange(ref _rosterChanged, 0);
            _departures.Clear();
            CreatedAtUnscaledTime = 0f;
        }

        // ─────────────────────────────────────────────────────────────────────
        // Private helpers
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Builds the player-property dictionary written to the UGS session on
        /// create/join.  Reflects the current player identity snapshot from
        /// <c>_connectionData</c>.
        /// </summary>
        private Dictionary<string, PlayerProperty> BuildLocalPlayerProperties(bool asSpectator = false)
        {
            int partyCount = _connectionData.PartyMembers != null ? _connectionData.PartyMembers.Count : 0;
            // The party size, which is also the session's seat count (B25) - see PresenceLobbyService.
            int partyMax   = _connectionData.MaxPartySlots;

            var props = new Dictionary<string, PlayerProperty>
            {
                // Written on EVERY join (empty for a member) so a stale "1" can never survive a
                // re-join of the same identity as a member.
                { SPECTATOR_KEY,       new PlayerProperty(asSpectator ? "1" : string.Empty, VisibilityPropertyOptions.Public) },
                { DISPLAY_NAME_KEY,    new PlayerProperty(string.IsNullOrEmpty(_connectionData.LocalDisplayName) ? "Pilot" : _connectionData.LocalDisplayName, VisibilityPropertyOptions.Public) },
                { AVATAR_ID_KEY,       new PlayerProperty(_connectionData.LocalAvatarId.ToString(),    VisibilityPropertyOptions.Public) },
                { PARTY_COUNT_KEY,     new PlayerProperty(partyCount.ToString(), VisibilityPropertyOptions.Public) },
                { PARTY_MAX_KEY,       new PlayerProperty(partyMax.ToString(),   VisibilityPropertyOptions.Public) },
                { MATCH_NAME_KEY,      new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                { JOINED_PARTY_KEY,    new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                { INVITE_PAYLOADS_KEY, new PlayerProperty(string.Empty,          VisibilityPropertyOptions.Public) },
                // This build's Netcode protocol, read by a joiner before it waits on the connection
                // (LeaveIfProtocolMismatchAsync). UGS allows 10 player properties: with the fair-play pass below this
                // makes 10, so a new party-session player key needs one retired first.
                { NetProtocol.PropertyKey, NetProtocol.PlayerProperty(NetProtocol.LocalTag) },
            };

            // Fair play (phase B): this account's pool pass, shown only to this party, so its host can check the
            // account belongs in its pool (HostConnectionService.CheckJoinedMemberPoolAsync). Absent while the gate is off.
            if (CosmicShore.Core.FairPlayTrustGate.IsActive && !string.IsNullOrEmpty(CosmicShore.Core.FairPlayTrust.Pass))
                props[CosmicShore.Core.FairPlayTrust.PassPropertyKey] =
                    new PlayerProperty(CosmicShore.Core.FairPlayTrust.Pass, VisibilityPropertyOptions.Member);
            return props;
        }
    }
}
