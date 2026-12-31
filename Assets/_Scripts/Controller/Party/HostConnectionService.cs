using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using CosmicShore.Soap;
using Reflex.Attributes;
using Unity.Netcode;
using Unity.Services.Multiplayer;
using UnityEngine;
using UnityEngine.SceneManagement;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Thin facade that coordinates the party lifecycle: presence lobby, party
    /// session, invite payloads, and member list.  Single source of truth for
    /// outgoing/incoming invites and party-member state; everything flows out via
    /// SOAP events through <see cref="HostConnectionDataSO"/>.
    ///
    /// Internal helpers extracted progressively (Phases 3-11):
    /// • <see cref="LobbyPropertyWriter"/>    – mutex + refresh + save-with-retry pattern (Phase 3)
    /// • <see cref="SoapPartyEventBus"/>      – all SOAP event Raise calls (Phase 4)
    /// • <see cref="InviteService"/>          – payload build/track/serialize/parse (Phase 5)
    /// • <see cref="LobbyRefreshScheduler"/>     – the safety-poll timer (Phase 6; Block 5 step 8)
    /// • <see cref="PresenceLobbyService"/>      – presence lobby join/leave/refresh (Phase 7)
    /// • <see cref="PartySessionService"/>       – Relay party session create/join/leave (Phase 9)
    /// • <see cref="PartyMemberService"/>        – PartyMembers SOAP list diff + events (Phase 10)
    /// • <see cref="NetworkTransitionService"/>  – NM shutdown for party session creation (Phase 11)
    /// • <see cref="PartyStateMachine"/>         – explicit lifecycle state (Phase 1)
    ///
    /// Lifetime: DontDestroyOnLoad MonoBehaviour (same GO as PartyInviteController).
    /// Thread-safety: main-thread only.
    /// </summary>
    public class HostConnectionService : MonoBehaviour, IPartyStateQuery
    {
        // ─────────────────────────────────────────────────────────────────────
        // Inspector
        // ─────────────────────────────────────────────────────────────────────

        [Header("Auth (Source of Truth)")]
        [SerializeField] private AuthenticationDataVariable authenticationDataVariable;
        private AuthenticationData AuthData => authenticationDataVariable.Value;

        [Header("SOAP Data Container")]
        [SerializeField] private HostConnectionDataSO connectionData;

        [Header("Boot Status SOAP")]
        [Tooltip("Raised by BootStatusPanel when the user taps the retry button after the auto-retry loop exhausts. Triggers EnsurePartySessionAsync.")]
        [SerializeField] private ScriptableEventNoParam bootStatusRetryRequestedEvent;

        [Header("Presence Lobby")]
        [Tooltip("Max simultaneous players in the global presence lobby.")]
        [SerializeField] private int presenceLobbyMaxPlayers = 100;

        [Tooltip("Seconds of settle after a party join (before the next safety poll) and half the back-off after a 429. " +
                 "No longer the poll cadence: the pushes carry every change and LobbyRefreshScheduler.SAFETY_POLL_SECONDS " +
                 "(20 s) is the net under them (Block 5 step 8).")]
        [SerializeField] private float refreshIntervalSeconds = 1.5f;

        [Header("Lobby Socket Recovery (B65)")]
        [Tooltip("Seconds after the lobby websocket fails at which the game tells Unity's lobby service it is still here (party and presence lobby). The service removes a disconnected player after 120 s: keep every value under that. Empty switches it off.")]
        [SerializeField] private float[] lobbySocketReconnectDelays = { 5f, 40f, 80f };
        private LobbySocketRecovery _lobbySocketRecovery; // B65: made in Start

        [Inject] private PlayerDataService playerDataService;
        [Inject] private GameDataSO _gameData;

        // ─────────────────────────────────────────────────────────────────────
        // Static singleton access
        // ─────────────────────────────────────────────────────────────────────

        public static HostConnectionService Instance { get; private set; }

        // ─────────────────────────────────────────────────────────────────────
        // Constants - keys, sentinels, separators, tuning
        // (Names preserved verbatim; PartyInviteSystemTests reflects on them.)
        // ─────────────────────────────────────────────────────────────────────

        private const string DISPLAY_NAME_KEY        = "displayName";
        private const string AVATAR_ID_KEY           = "avatarId";
        private const string PARTY_COUNT_KEY         = "partyCount";
        private const string PARTY_MAX_KEY           = "partyMax";
        private const string MATCH_NAME_KEY          = "matchName";
        private const string INVITE_PAYLOADS_KEY     = "invite_payloads";
        private const string JOINED_PARTY_KEY        = "joined_party";
        /// <summary>
        /// The local player's CURRENT Relay party session id, published by EVERY member - host
        /// and guest alike - so any online row can be JOINED directly or SPECTATED without an
        /// invite. <c>joined_party</c> cannot serve this (guests only, and its meaning is the
        /// host's admit-scan claim, B8); <c>invite_payloads</c> carries the id only in lines
        /// aimed at one target. The party session IS the game session (MultiplayerSetup reuses
        /// it at launch), so one key covers both verbs. Empty while spectating (a spectator
        /// advertises no session, so nobody can chain-spectate through one) and offline.
        /// See Docs/PartySystem/SPECTATOR.md.
        /// </summary>
        private const string PARTY_SESSION_KEY       = "partySession";
        /// <summary>
        /// "1" once this player's lava-lamp menu has been on screen in this Play (<see cref="LavaLampPresence"/>),
        /// empty before. A player is LISTED online only with it: one who is still booting signed into the
        /// presence lobby seconds before their menu was up, every other player saw their name, and an invite or
        /// a join sent to them in that window went nowhere (the four-player test of 2026-10-30). Seeded empty by
        /// <see cref="PresenceLobbyService.BuildLocalPlayerProperties"/> and carried across every lobby rejoin by
        /// <see cref="BuildLivePresenceProperties"/>, so a converge migration never hides a player who is up.
        /// </summary>
        internal const string READY_KEY             = "ready";

        // The HOST's clock starts at SEND, while the recipient's starts when their lobby poll
        // OBSERVES the invite - a refresh interval plus RTT plus any 429 backoff later. At 10s
        // the host could expire an invite (and stop accepting the acceptance signal, see
        // ScanForAcceptances' OutgoingCount gate) before a distant player had finished reading
        // it. Kept in step with FriendsListPanel.partyInviteExpirationSeconds.
        private const float OUTGOING_INVITE_TIMEOUT_SECONDS  = 60f;
        private const int   MAX_REFRESH_ERRORS_BEFORE_RECONNECT = 3;
        private const float FORCE_REFRESH_COOLDOWN_SECONDS   = 0.5f;
        private const int   PROFILE_INIT_TIMEOUT_MS          = 5000;
        // B8 fix 2: cap how long a client leave waits for the joined_party
        // clear-property write before proceeding anyway. WriteAsync is normally
        // ~1-3s; under B1 stale-index churn its retries can stretch longer, and a
        // clean leave must not hang on a flaky write (fix 1 already protects the
        // host from the stale property).
        private const float CLEAR_JOINED_PARTY_TIMEOUT_SECONDS = 3f;


        /// <summary>
        /// After session creation, suppress <see cref="RefreshPartyMembersAsync"/>
        /// for this many seconds.  A freshly-provisioned session can transiently
        /// fail RefreshAsync; treating that as "gone" would clear the session and
        /// start a recreate under any client that is already joining it.
        /// </summary>
        private const float SESSION_CREATION_GRACE_PERIOD_SECONDS = 4f;

        /// <summary>
        /// <see cref="ReconcilePartyMembersNow"/> retries the refresh+sync this many
        /// times to absorb UGS leave-propagation lag, stopping early once the roster
        /// shrinks.
        /// </summary>
        private const int RECONCILE_MAX_ATTEMPTS = 3;

        /// <summary>Delay between <see cref="ReconcilePartyMembersNow"/> retry attempts.</summary>
        private const int RECONCILE_RETRY_DELAY_MS = 500;

        // ─────────────────────────────────────────────────────────────────────
        // Synchronization
        //
        // Both mutexes live in LobbyPropertyWriter (extracted in Phase 3).
        // Shortcuts for readability - these reference the same SemaphoreSlim
        // objects owned by the service:
        //   _propertyWriter.LobbyMutex           serialises lobby reads/writes
        //   _propertyWriter.SessionCreationMutex  deduplicates session creation
        //
        // Re-entrancy is explicit, per call: a helper that can run both inside and outside a
        // mutex-holding cycle takes a `callerHoldsLobbyMutex` argument. There used to be a single
        // shared "inside a refresh cycle" flag instead, but it said "some refresh is running",
        // not "THIS caller holds the lock", so an unrelated caller (user cancel, a session
        // callback, a fire-and-forget continuation that outlived the refresh) skipped the lock
        // whenever any refresh happened to be running (BH-2.3).
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>Owns both mutexes and the mutex+refresh+save-with-retry write pattern.</summary>
        [Inject] private LobbyPropertyWriter _propertyWriter;

        /// <summary>Centralises all SOAP event raises for the party system.</summary>
        [Inject] private SoapPartyEventBus _eventBus;

        /// <summary>
        /// Owns the timer of the presence-lobby safety poll.
        /// </summary>
        [Inject] private LobbyRefreshScheduler _scheduler;

        /// <summary>Manages the UGS lobby-only presence session: join/create/leave/refresh.</summary>
        [Inject] private IPresenceLobbyService _lobbyService;

        /// <summary>Manages the UGS Relay-backed party session lifecycle.</summary>
        [Inject] private IPartySessionService _partySessionService;

        /// <summary>
        /// Owns the PartyMembers SOAP list: diffs against live session, seeds,
        /// repopulates on scene reload, and fires member-change SOAP events.
        /// </summary>
        [Inject] private IPartyMemberService _memberService;

        /// <summary>Manages NetworkManager lifecycle during party session creation.</summary>
        [Inject] private INetworkTransitionService _networkTransition;

        // Shortcut properties to keep call sites readable.
        private SemaphoreSlim _lobbyMutex           => _propertyWriter.LobbyMutex;
        private SemaphoreSlim _sessionCreationMutex => _propertyWriter.SessionCreationMutex;

        // ─────────────────────────────────────────────────────────────────────
        // Lifecycle / state
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Tracks which phase of the party lifecycle we are in.
        /// Single source of truth - replaces the scatter of boolean flags
        /// (_isHost, _joining, _inviteSent…) that previously drifted out of sync.
        /// Read via CurrentState; change via TryTransition; react via OnStateChanged.
        /// </summary>
        private readonly PartyStateMachine _stateMachine = new();

        private bool   _joining;
        private bool   _profileSubscribed;

        // B36 (Docs/PartySystem/BUGS.md): the boot loads Menu_Main BEFORE this machine's Relay host starts.
        // Relay drops a host it has not heard from for about 10 s, and the boot's menu load froze one frame
        // for 10-62 s (cold and warm boots), so a host started in the Authentication scene was dropped on its
        // way to the menu. The leave-party and bounce paths already run in this order (load the menu, then
        // EnsurePartySessionAsync). _menuLoadedSinceBoot: Menu_Main has loaded since the last Bootstrap /
        // Authentication scene. _partySessionAwaitsMenu: the presence join finished first and left the
        // party session for the menu load to start.
        private bool   _menuLoadedSinceBoot;
        private bool   _partySessionAwaitsMenu;
        private bool   _gameLaunchSubscribed;

        // Block 5 step 6: the party roster moved since our last publish. Set by PartyMembers' own change
        // events (main thread: every mutation of that list runs there) and drained in Update, which only
        // gets that far with the lobby mutex free. A flag, not an inline publish: the roster moves inside
        // RefreshAsync and the member scans, which already hold the mutex the publish waits on.
        private bool   _rosterMovedSincePublish;
        private ScriptableListPartyPlayerData _rosterList;

        // Block 5 step 7: two absent reads before a player leaves a list (AbsenceStrikes). The online
        // list's strikes live here; the party list's live in PartyMemberService. The departure sets are
        // per-diff scratch, filled from each service's push.
        private readonly AbsenceStrikes   _onlineAbsences   = new();

        /// <summary>A presence-lobby join is waiting for its second converge (see ApplyPostLobbyJoinState).</summary>
        private bool _followUpPollPending;

        /// <summary><c>Time.realtimeSinceStartup</c> of the last safety poll fired (0 before the first). Diagnostics.</summary>
        public float LastSafetyPollAtRealtime { get; private set; }
        private readonly HashSet<string>  _onlineDepartures = new();
        private readonly HashSet<string>  _partyDepartures  = new();
        private bool   _partyLeaveSubscribed;
        private bool   _handlingDefiniteSessionGone;
        private float  _rateLimitBackoffUntil;
        private float  _nextForcedRefreshAllowed;
        private int    _consecutiveRefreshErrors;

        // Presence-lobby REJOIN after a failed reconnect. The refresh watchdog clears the lobby
        // reference and tries to rejoin once; if that single attempt fails (still offline, rate
        // limited, UGS hiccup) the lobby stays null and Update's IsInPresenceLobby gate stays
        // closed for good - the online list empties and invites stop until the app restarts.
        // These drive a retry with exponential backoff from Update instead.
        private const float PRESENCE_REJOIN_BASE_DELAY_SECONDS = 3f;
        private const float PRESENCE_REJOIN_MAX_DELAY_SECONDS  = 60f;
        private bool   _presenceRejoinPending;
        private bool   _presenceRejoinInFlight;
        private int    _presenceRejoinAttempts;
        private float  _nextPresenceRejoinAllowed;
        private int    _publishedPartyCount = -1;
        private string _publishedMatchName  = "<UNSET>";
        private string _publishedPartySessionId = "<UNSET>";
        private bool?  _publishedReady;
        // Identity (displayName/avatarId) rides the same change-gated per-tick
        // publish so a rename is GUARANTEED to reach the lobby even when the
        // event-driven RepublishLocalIdentityAsync no-ops (lobby ref null during
        // a reconnect/converge window) or its save fails - the tick reconciles.
        private string _publishedDisplayName = "<UNSET>";
        private int    _publishedAvatarId    = int.MinValue;

        // ─────────────────────────────────────────────────────────────────────
        // Invite state
        // ─────────────────────────────────────────────────────────────────────

        private PartyInviteData? _lastFiredInvite;

        /// <summary>
        /// Consecutive refresh ticks on which the sender of <see cref="_lastFiredInvite"/> had no
        /// invite line for us. Two in a row are required before the record is dropped, so a single
        /// stale lobby snapshot (a presence-lobby converge mid-tick) cannot flicker a live invite.
        /// </summary>
        private int _inviteMissTicks;
        /// <summary>
        /// True after the local user has accept/decline/left for <see cref="_lastFiredInvite"/>.
        /// Kept alongside the cached invite so the SDK-side dedup guard still
        /// suppresses repeated SOAP raises while UI queries via <see cref="LastPendingInvite"/>
        /// correctly report "no pending invite".
        /// </summary>
        private bool _lastInviteResolved;

        /// <summary>
        /// Owns the in-memory map of pending outgoing invites and the serialised
        /// payload string.
        /// </summary>
        [Inject] private InviteService _inviteService;

        /// <summary>Raised when an outgoing invite is cleared (any reason).</summary>
        public event Action<string> OutgoingInviteCleared;
        public IReadOnlyCollection<string> OutgoingInviteTargets => _inviteService.OutgoingTargets;

        // ─────────────────────────────────────────────────────────────────────
        // Public read-only state
        // ─────────────────────────────────────────────────────────────────────

        public ISession PartySession => _partySessionService?.ActiveSession;

        /// <summary>
        /// Read-only view of the party state machine.
        /// Use <c>StateMachine.CurrentState</c> to check what phase we are in.
        /// Do NOT call TryTransition from outside HostConnectionService - only this
        /// class is the single writer of party state.
        /// </summary>
        public PartyStateMachine StateMachine => _stateMachine;

        /// <summary>The party data this service writes (roster, online list, flags). Read-only use:
        /// SOAP single-writer - this service is the writer (PartyConsoleCommand reads it).</summary>
        public HostConnectionDataSO ConnectionData => connectionData;

        /// <summary>True while this machine runs the offline loopback session (party layer stood down).</summary>
        public bool IsOfflineSession => _gameData != null && _gameData.IsOfflineSession;

        // ─────────────────────────────────────────────────────────────────────
        // Guard predicates - derive from authoritative state (state machine,
        // lobby service ref, NetworkManager) rather than a separate boolean.
        // See Docs/PartySystem/ARCHITECTURE.md (Investigation answers Q2).
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// True after <see cref="EnsureInitializedAsync"/> has completed at least
        /// once and before <see cref="HandleSignedOutEvent"/> transitions us back
        /// to Disconnected. Equivalent to the old <c>_initialized</c> boolean.
        /// </summary>
        private bool IsInitialized => _stateMachine.CurrentState != PartyState.Disconnected;

        /// <summary>
        /// True when we're initialized AND the presence lobby reference is live.
        /// Read by <see cref="Update"/>, <see cref="ForceRefreshNow"/>, and the
        /// <see cref="EnsureInitializedAsync"/> re-entry guard.
        /// </summary>
        private bool IsInPresenceLobby => IsInitialized && _lobbyService.ActiveLobby != null;

        /// <summary>
        /// True while this player sits in the shared presence lobby, which an invite needs. False while it
        /// is being (re)joined (B37), when <see cref="SendInviteAsync"/> refuses.
        /// </summary>
        public bool HasPresenceLobby => IsInPresenceLobby;

        /// <summary>
        /// True while this machine holds a party session (its own or the one it joined). False for the seconds a
        /// session is being made or replaced (boot, a bounce back to a solo party, B63): an invite pressed then
        /// has no session to name, and the friends panel tells the pilot to try again.
        /// </summary>
        public bool HasPartySession => _partySessionService?.ActiveSession != null;

        /// <summary>
        /// True when NetworkManager is actively hosting a Relay-backed party
        /// session. The canonical "am I a live party host?" predicate - checks
        /// both Netcode reality (<c>IsListening</c>, <c>IsServer</c>) and the
        /// presence of an <see cref="ISession"/> reference. Used as the
        /// idempotent guard for party-session creation (Commit 4 onwards).
        /// </summary>
        private bool IsHostingParty
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return nm != null && nm.IsListening && nm.IsServer && PartySession != null;
            }
        }

        // ─────────────────────────────────────────────────────────────────────
        // IPartyStateQuery (read-only view used by FriendsInitializer and UI)
        // ─────────────────────────────────────────────────────────────────────

        PartyState IPartyStateQuery.CurrentState         => _stateMachine.CurrentState;
        string     IPartyStateQuery.ActivePartySessionId => _partySessionService?.ActiveSession?.Id ?? "";
        int        IPartyStateQuery.PartyMemberCount     => connectionData?.PartyMembers?.Count ?? 0;

        /// <summary>
        /// Most recently detected incoming invite, or null once the user has
        /// resolved it (accept/decline/leave) or Menu_Main has reloaded.
        /// </summary>
        public PartyInviteData? LastPendingInvite =>
            _lastInviteResolved ? null : _lastFiredInvite;

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Unity Lifecycle                                                  ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            // [Inject] fields are populated by Reflex between Awake and Start.
            // Do not access service fields here - use Start() instead.
            SceneManager.sceneLoaded += OnSceneLoaded;
            LavaLampPresence.Shown   += HandleLavaLampShown;

            // Block 5 step 9: leave explicitly on quit and background (the handlers read the services only
            // when they run, by which time Reflex has filled them).
            ApplicationLifecycleManager.OnAppQuitRequested += HandleAppQuitRequested;
            ApplicationLifecycleManager.OnAppPaused        += HandleAppPaused;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.playModeStateChanged += HandlePlayModeStateChanged;
#endif

            if (bootStatusRetryRequestedEvent != null)
                bootStatusRetryRequestedEvent.OnRaised += HandleBootStatusRetryRequested;
        }

#if UNITY_EDITOR
        /// <summary>
        /// Stopping Play never raises <c>Application.wantsToQuit</c>, so <see cref="HandleAppQuitRequested"/>
        /// never ran in the Editor and the only leave was OnDestroy's teardown await, which rarely lands: the
        /// player stayed a ghost row on every peer until UGS reaped them (~30 s) plus two absent reads.
        /// ExitingPlayMode fires while the player loop is still alive, so the leave request goes out a frame
        /// earlier than OnDestroy. It is started, not awaited: blocking the main thread here would deadlock the
        /// SDK's main-thread continuations. PresenceLobbyService.LeaveAsync's own guard makes OnDestroy's
        /// backstop a no-op once this leave is in flight.
        /// </summary>
        private void HandlePlayModeStateChanged(UnityEditor.PlayModeStateChange state)
        {
            if (state != UnityEditor.PlayModeStateChange.ExitingPlayMode || Instance != this) return;
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[HostConnectionService] ExitingPlayMode: leaving presence lobby {_lobbyService?.ActiveLobby?.Id ?? "(none)"} " +
                $"and party {_partySessionService?.ActiveSession?.Id ?? "(none)"}.");
            HandleAppQuitRequested().Forget();
        }
#endif

        void Start()
        {
            // All [Inject] fields (services + gameData) are populated before Start.
            // UGS auth completes asynchronously AFTER Start in the normal flow, so
            // OnSignedIn is the PRIMARY init trigger - subscribe in code, the same
            // pattern used by MultiplayerSetup / UGSDataService / AnalyticsServiceFacade.
            // There is no inspector EventListenerNoParam for this handler.
            // HandleSignedInEvent is idempotent - the immediate call (for the
            // already-signed-in case) and the event collapse through
            // EnsureInitializedAsync's IsInPresenceLobby || _joining guard.
            if (authenticationDataVariable == null)
            {
                CSDebug.LogError(
                    "[HostConnectionService] authenticationDataVariable not wired - " +
                    "party init cannot start (presence lobby will never be created).");
                return;
            }

            authenticationDataVariable.Value.OnSignedIn.OnRaised += HandleSignedInEvent;

            // State-preserving lobby rejoin (B4): every lobby (re)join - initial,
            // reconnect, and the periodic converge migration - publishes the LIVE
            // stateful property values instead of wiping them to empty. HCS stays
            // the single writer of these values; the lobby service only carries
            // them across the rejoin.
            _lobbyService.LivePropertySource = BuildLivePresenceProperties;
            // B65: the party session and the presence lobby share one websocket to the lobby service.
            _lobbySocketRecovery = LobbySocketRecovery.StartListening(() => _partySessionService?.ActiveSession?.Id, () => _lobbyService?.ActiveLobby?.Id, lobbySocketReconnectDelays);

            HandleSignedInEvent();
        }

        /// <summary>
        /// Live values for the stateful presence-lobby player properties, used by
        /// the lobby service when (re)joining a lobby so migration/reconnect
        /// preserves state instead of resetting it (Docs/PresenceSystem/BUGS.md B4):
        /// outgoing invite lines (a member's pending invite survives a converge
        /// migration), a guest's joined_party advertisement (the host's admit scan
        /// doesn't lose them mid-migration), and the current match name. The
        /// (The retired accepted_invite signal was never preserved here either - a
        /// stale signal carried across rejoins would have been permanent.)
        /// </summary>
        private IReadOnlyDictionary<string, string> BuildLivePresenceProperties()
        {
            var live = new Dictionary<string, string>();

            string inviteLines = _inviteService?.SerializeAll();
            if (!string.IsNullOrEmpty(inviteLines))
                live[INVITE_PAYLOADS_KEY] = inviteLines;

            if (!connectionData.IsPartyHost &&
                _partySessionService?.ActiveSession?.Id is { Length: > 0 } joinedSessionId)
                live[JOINED_PARTY_KEY] = joinedSessionId;

            string matchName = ResolveCurrentMatchName();
            if (!string.IsNullOrEmpty(matchName))
                live[MATCH_NAME_KEY] = matchName;

            string partySessionId = ResolvePublishedPartySessionId();
            if (!string.IsNullOrEmpty(partySessionId))
                live[PARTY_SESSION_KEY] = partySessionId;

            if (LavaLampPresence.IsShown)
                live[READY_KEY] = "1";

            return live;
        }


        void Update()
        {
            _lobbySocketRecovery?.Tick(Time.unscaledTime); // B65: before every early return below
            if (_presenceRejoinPending)
            {
                TryPresenceRejoin();
                return;
            }

            if (!IsInPresenceLobby) return;
            if (_lobbyMutex.CurrentCount == 0) return;                   // someone is already inside the mutex
            if (Time.unscaledTime < _rateLimitBackoffUntil) return;

            ExpireOutgoingInvites();

            // Block 5: the party session pushed a roster change (a join, a leave, a property). Sync
            // from its Players now instead of on the next poll tick; consumed only once the mutex
            // is free, so a busy frame leaves the flag set for the next one.
            if (_partySessionService.ActiveSession != null && _partySessionService.ConsumeRosterChanged())
            {
                SyncPartyRosterFromPushAsync().Forget();
                return;
            }

            // Block 5 step 5: the presence lobby's own pushes. Leaving it to the accept/leave flow
            // while a party transition owns the session refs (the flags stay set until it ends).
            bool transitioning = PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning;
            if (!transitioning && _lobbyService.ConsumeMembershipLost())
            {
                // UGS removed us from the lobby or deleted it: the fact itself, not the three failed
                // reads the watchdog infers it from, so rejoin now.
                HandlePresenceMembershipLost();
                return;
            }
            if (_rosterMovedSincePublish)
            {
                // Block 5 step 6 (the August work's 111676ba22): our party size reaches peers now, not on
                // the next good poll. PublishPartyStateIfChangedAsync skips the write if nothing moved.
                _rosterMovedSincePublish = false;
                PublishPresenceImmediateAsync().Forget();
                return;
            }
            if (!transitioning && _lobbyService.ConsumeRosterDirty())
            {
                // Someone arrived, left or changed status. The SDK already patched the lobby we hold,
                // so this refresh reads nothing - menu or match alike, it is an in-memory diff.
                RefreshAsync(fetchFromServer: false).Forget();
                return;
            }

            // Block 5 step 8: the safety poll, the same in the menu and in a match. A match once ran its own
            // 10 s tick because the menu's 1.5 s one was too busy for it; at 20 s one cadence serves both
            // (in a match it keeps "in game", who is online and the outgoing invites current).
            if (_scheduler.ShouldFireNow(Time.unscaledDeltaTime))
            {
                LastSafetyPollAtRealtime = Time.realtimeSinceStartup;
                RefreshAsync().Forget();
                if (_followUpPollPending)
                {
                    // The join's second converge (FOLLOW_UP_POLL_AFTER_JOIN_SECONDS), then the normal cadence.
                    _followUpPollPending = false;
                    _scheduler.FireAfter(LobbyRefreshScheduler.FOLLOW_UP_POLL_AFTER_JOIN_SECONDS);
                }
            }
        }

        async void OnDestroy()
        {
            // Duplicate instance (Awake's singleton guard already Destroy()'d this
            // gameObject) or we've been replaced - do NO cleanup. The DI-injected
            // _lobbyService / _propertyWriter are SHARED singletons; tearing them
            // down from a duplicate would corrupt the live instance. A duplicate
            // may also have un-injected (null) fields, so this also avoids
            // spurious null-guard logs.
            if (Instance != this) return;
            _lobbySocketRecovery?.Dispose();

            // Unsubscribes are no-ops if we never subscribed.
            SceneManager.sceneLoaded -= OnSceneLoaded;
            LavaLampPresence.Shown   -= HandleLavaLampShown;
            ApplicationLifecycleManager.OnAppQuitRequested -= HandleAppQuitRequested;
            ApplicationLifecycleManager.OnAppPaused        -= HandleAppPaused;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.playModeStateChanged -= HandlePlayModeStateChanged;
#endif
            if (authenticationDataVariable != null)
                authenticationDataVariable.Value.OnSignedIn.OnRaised -= HandleSignedInEvent;
            UnsubscribeFromProfileChanges();
            UnsubscribeFromGameLaunch();
            UnsubscribeFromRosterChanges();
            UnsubscribeFromPartySessionEvents();
            UnsubscribeFromFairPlayGuard();

            if (bootStatusRetryRequestedEvent != null)
                bootStatusRetryRequestedEvent.OnRaised -= HandleBootStatusRetryRequested;
            else
                CSDebug.LogError(
                    "[HostConnectionService] OnDestroy: bootStatusRetryRequestedEvent is null - " +
                    "SOAP event asset not wired on the prefab. Boot-status retry would not have functioned.");

            // Backstop only (Block 5 step 9). The real leave runs on OnAppQuitRequested / OnAppPaused, while the
            // app is alive and can await a UGS round-trip; this await is not reliable during teardown, which
            // is why it was never enough on its own. Kept for the paths that skip those hooks (stopping Play
            // in the Editor, a scene-level Destroy), and skipped when the departure already left.
            if (_lobbyService == null)
                CSDebug.LogError(
                    "[HostConnectionService] OnDestroy: _lobbyService is null - Reflex DI never populated it. " +
                    "Skipping presence-lobby leave; other users may see this player online for ~30s until UGS reaps the entry.");
            else if (_lobbyService.ActiveLobby != null)
                await _lobbyService.LeaveAsync();

            // Deliberately NOT disposing the two SemaphoreSlims: this OnDestroy is async, so
            // the service's other in-flight flows (every `await *Mutex.WaitAsync()`) can still
            // resume AFTER the awaits above — a disposed semaphore turned every play-exit into
            // "ObjectDisposedException: The semaphore has been disposed" spam (crash-detector
            // journal, 2026-08-20). A SemaphoreSlim that never touches AvailableWaitHandle
            // holds no OS handle, so there is nothing to leak by letting the GC collect it.

            Instance = null;
        }

        private void HandleBootStatusRetryRequested() => EnsurePartySessionAsync().Forget();

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Departure - explicit leave on quit / background (Block 5 step 9) ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        /// <summary>
        /// The most a departure leave may take: under <see cref="ApplicationLifecycleManager.QUIT_DRAIN_SECONDS"/>,
        /// or the app quits mid-leave and the ghost row this exists to prevent comes back.
        /// </summary>
        private const int DEPARTURE_LEAVE_TIMEOUT_MS = 1200;

        /// <summary>
        /// True from an app-pause presence leave to the resume rejoin. Not a state-machine state: the pause
        /// leave keeps the party, and marking us Disconnected would make <c>IsInitialized</c> false, so the
        /// resume would think we were never initialized and never rejoin (the August work's finding).
        /// </summary>
        private bool _leftPresenceForBackground;

        /// <summary>The background leave in flight, awaited by the resume so a fast app switch rejoins after it.</summary>
        private UniTask _backgroundLeave = UniTask.CompletedTask;

        /// <summary>
        /// The player asked to quit (<see cref="ApplicationLifecycleManager.OnAppQuitRequested"/>). Leave the
        /// presence lobby AND the party session now: we are not coming back, and UGS fans an explicit leave
        /// out to every peer at once (their PlayerHasLeft push, step 7's stated departure), where a quit
        /// without one waited on UGS's reap (about 30 s of a ghost row in everyone's online list).
        /// Returns the work so the quit waits for it; nothing held means nothing to wait for.
        /// </summary>
        private UniTask HandleAppQuitRequested()
        {
            bool lobby = _lobbyService?.ActiveLobby != null;
            bool party = _partySessionService?.ActiveSession != null;
            if (!lobby && !party) return UniTask.CompletedTask;
            _stateMachine.TryTransition(PartyState.Disconnected);
            return LeaveForDepartureAsync(lobby, party);
        }

        /// <summary>
        /// Mobile background and foreground (desktop builds run in the background, so alt-tab raises
        /// nothing). Paused: leave the PRESENCE LOBBY only. A backgrounded app may never resume (the OS can
        /// kill it silently: the ghost-row case), but a short app switch must not cost the player their
        /// party; Netcode/Relay has its own disconnect handling, the presence lobby only the reap timer.
        /// Resumed: rejoin, after the leave if it is still in flight.
        /// </summary>
        private void HandleAppPaused(bool paused)
        {
            if (paused)
            {
                if (_leftPresenceForBackground || !IsInPresenceLobby) return;
                _leftPresenceForBackground = true;
                _backgroundLeave = LeaveForDepartureAsync(leaveLobby: true, leaveParty: false).Preserve();
                return;
            }

            if (!_leftPresenceForBackground) return;
            _leftPresenceForBackground = false;
            RejoinPresenceAfterResumeAsync().Forget();
        }

        private async UniTask LeaveForDepartureAsync(bool leaveLobby, bool leaveParty)
        {
            var leaves = new List<UniTask>(2);
            if (leaveLobby) leaves.Add(_lobbyService.LeaveAsync());
            if (leaveParty) leaves.Add(_partySessionService.LeaveAsync());
            try
            {
                // Bounded and best effort: a hung UGS request must never hold a quit open, and on mobile the
                // OS promises no time at all. Realtime, so a paused game still counts down.
                await UniTask.WhenAny(UniTask.WhenAll(leaves), UniTask.Delay(DEPARTURE_LEAVE_TIMEOUT_MS, DelayType.Realtime));
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Departure leave failed ({e.GetType().Name}): {e.Message}");
            }
            CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] Departure leave done (lobby={leaveLobby}, party={leaveParty}).");
        }

        private async UniTaskVoid RejoinPresenceAfterResumeAsync()
        {
            await _backgroundLeave;
            try { await _lobbyService.JoinOrCreateAsync(presenceLobbyMaxPlayers); }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Presence rejoin after resume threw ({e.GetType().Name}): {e.Message}");
            }

            // A failed rejoin goes to the backoff retry, as a lost lobby does; no "connection lost" banner,
            // since nothing was lost that the player did not leave on purpose.
            if (_lobbyService.ActiveLobby == null) SchedulePresenceRejoin();
            else ApplyPostLobbyJoinState();
        }

        /// <summary>
        /// Resets per-session invite state on Menu_Main reload.
        /// <see cref="HostConnectionDataSO.PartyMembers"/> / <c>OnlinePlayers</c> use
        /// <c>ResetType.ApplicationStarts</c>, so they persist across scene loads:
        /// the local player is seeded once at init (<see cref="ApplyPostLobbyJoinState"/>)
        /// and remote members are reconciled by the refresh loop
        /// (<see cref="RefreshPartyMembersAsync"/>). No per-scene rebuild is needed.
        /// </summary>
        private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (mode == LoadSceneMode.Single)
            {
                if (IsBootSceneName(scene.name))
                    _menuLoadedSinceBoot = false;
                else if (scene.name == "Menu_Main")
                {
                    _menuLoadedSinceBoot = true;
                    StartPartySessionHeldForMenu();
                }
            }

            if (scene.name != "Menu_Main")
            {
                // A game scene just became active. The launch-time publish (HandleGameLaunch)
                // fires on OnLaunchGame, BEFORE the scene changes, so ResolveCurrentMatchName
                // still saw Menu_Main and published an EMPTY match name - nobody was ever shown
                // "in game". Publish again now that the active scene is the match.
                if (scene.name != "Authentication" && scene.name != "Bootstrap")
                    PublishPresenceImmediateAsync().Forget();
                return;
            }

            _lastFiredInvite     = null;
            _lastInviteResolved  = false;
            PublishPresenceImmediateAsync().Forget();
        }

        static bool IsBootSceneName(string sceneName) => sceneName == "Authentication" || sceneName == "Bootstrap";

        /// <summary>
        /// The boot hold (B36): true while the boot has not loaded Menu_Main yet, so the party session (and
        /// with it the Relay host) waits for the menu load and no long load runs with a live Relay host.
        /// Both facts are needed: a Play started straight in Menu_Main never saw a boot scene and must not wait.
        /// </summary>
        internal static bool HoldsPartySessionForBootMenu(bool menuLoadedSinceBoot, string activeSceneName)
            => !menuLoadedSinceBoot && IsBootSceneName(activeSceneName);

        /// <summary><see cref="HoldsPartySessionForBootMenu"/> for this service. Main thread only.</summary>
        private bool PartySessionWaitsForBootMenu()
            => HoldsPartySessionForBootMenu(_menuLoadedSinceBoot, SceneManager.GetActiveScene().name);

        /// <summary>Starts the party session the presence join held back for the boot's menu load (B36).</summary>
        private void StartPartySessionHeldForMenu()
        {
            if (!_partySessionAwaitsMenu) return;
            _partySessionAwaitsMenu = false;
            CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Menu_Main loaded - starting the party session the boot held back.");
            EnsurePartySessionAsync().Forget();
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Initialization (shared by Start + sign-in SOAP event)            ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        public async void HandleSignedInEvent()
        {
            if (!IsAuthSignedInAndHasId()) return;
            await EnsureInitializedAsync();
        }

        public async void HandleSignedOutEvent()
        {
            // Sign-out is the "emergency exit" - always allowed regardless of current state.
            // Transition flips IsInitialized to false (replaces the old _initialized boolean).
            _stateMachine.TryTransition(PartyState.Disconnected);
            _partySessionAwaitsMenu = false;
            connectionData.ResetRuntimeData();
            await _lobbyService.LeaveAsync();
            _eventBus.RaiseHostConnectionLost();
        }

        /// <summary>
        /// Idempotent initialization. Safe to call from both <see cref="Start"/>
        /// (auth-already-signed-in path) and <see cref="HandleSignedInEvent"/>
        /// (auth-signed-in-after-Start path) - concurrent calls collapse to one.
        ///
        /// NOTE: the party session is not created here either. It is created EAGERLY
        /// on menu entry by <see cref="EnsurePartySessionAsync"/> (the locked
        /// "Always InParty" design, Docs/PartySystem/ARCHITECTURE.md) - this method
        /// only joins the presence lobby.
        /// </summary>
        private async UniTask EnsureInitializedAsync()
        {
            // OFFLINE session: the party layer stays stood down for the whole session
            // (OfflineModeService reset it on the way in). A sign-in that lands late - auth can
            // succeed while Relay keeps failing - must not re-join the presence lobby and restart
            // its UGS traffic under a player who was told they are offline. Coming back online is
            // ReconnectService's re-boot, which clears the flag first.
            if (_gameData != null && _gameData.IsOfflineSession)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Offline session active - not joining the presence lobby.");
                return;
            }
            if (IsInPresenceLobby || _joining || _presenceRejoinInFlight) return;
            _joining = true;
            // The front-door init supersedes any pending background rejoin.
            _presenceRejoinPending = false;
            _presenceRejoinAttempts = 0;
            try
            {
                SubscribeToProfileChanges();
                SubscribeToGameLaunch();
                SubscribeToRosterChanges();
                SubscribeToPartySessionEvents();
                SubscribeToFairPlayGuard();

                float initStart = UnityEngine.Time.realtimeSinceStartup;
                await WaitForProfileInitAsync(PROFILE_INIT_TIMEOUT_MS);
                SyncLocalIdentity();
                float profileAt = UnityEngine.Time.realtimeSinceStartup;

                // Fair play (phase B): which presence lobby this account joins. A no-op while the trust gate is
                // off; on failure it keeps the last answer, so it never blocks the join.
                await CosmicShore.Core.FairPlayTrust.RefreshAsync();
                float trustAt = UnityEngine.Time.realtimeSinceStartup;

                await _lobbyService.JoinOrCreateAsync(presenceLobbyMaxPlayers);
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[HostConnectionService] Boot party start: profile {profileAt - initStart:0.0}s, fair-play trust " +
                    $"{trustAt - profileAt:0.0}s, presence lobby {UnityEngine.Time.realtimeSinceStartup - trustAt:0.0}s.");

                // Apply post-join state now that the lobby reference is live.
                ApplyPostLobbyJoinState();

                // Catch the case where the cloud profile resolved during
                // JoinOrCreateAsync - HandleProfileChanged's republish
                // would have been a no-op (lobby was still null at that moment).
                // Only then: the join itself carried the name and avatar, and an unneeded republish is a lobby
                // read and a write landing on the party session's create, which UGS then refused as rate-limited
                // on most measured boots (2026-11-21).
                SyncLocalIdentity();
                if (IdentityDiffersFromLobby(_lobbyService.ActiveLobby))
                    RepublishLocalIdentityAsync().Forget();

                // Presence lobby joined - transient state, immediately creates solo Relay session.
                // Transition flips IsInitialized to true (replaces the old _initialized boolean).
                _stateMachine.TryTransition(PartyState.InPresenceLobby);

                // JoinOrCreateAsync swallows its own failures and leaves the lobby null. The
                // backoff rejoin (BH-2.2) was only reachable from the refresh watchdog, which
                // never runs without a lobby, so a boot-time join failure left the online list
                // empty and invites dead for the whole session. Arm it here - AFTER the transition,
                // because TryPresenceRejoin stands down while !IsInitialized.
                if (_lobbyService.ActiveLobby == null && !(_gameData != null && _gameData.IsOfflineSession))
                    SchedulePresenceRejoin();
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[HostConnectionService] Presence lobby joined - lobby: {_lobbyService.ActiveLobby?.Id ?? "NULL"}, " +
                    $"localId: {connectionData.LocalPlayerId}");

                // Every player always hosts their own solo Relay party session from menu entry.
                // Creates Relay session and starts NM - vessel spawns when NM is up.
                // At boot, "menu entry" is literal: the session waits until Menu_Main has loaded (B36),
                // and OnSceneLoaded starts it. Read and set on the main thread, as OnSceneLoaded runs.
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                if (PartySessionWaitsForBootMenu())
                {
                    _partySessionAwaitsMenu = true;
                    CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Party session held until the boot has loaded Menu_Main (B36).");
                    return;
                }
                await EnsurePartySessionAsync();
            }
            finally { _joining = false; }
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Public Invite API                                                ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        public async UniTask SendInviteAsync(string targetPlayerId)
        {
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[INVITE-SEND] SendInviteAsync called - target: {targetPlayerId}");

            // OFFLINE session: there is no presence lobby and no Relay session to invite
            // anyone into. The party UI should be gated (OfflineUIGate), but a screen that
            // was never wired must still not be able to fire a doomed request - and without
            // this the call would fall through to EnsurePartySessionAsync, which no-ops
            // offline, leaving a null session ref to dereference below.
            if (_gameData != null && _gameData.IsOfflineSession)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Offline session - invites are unavailable.");
                return;
            }

            if (_lobbyService.ActiveLobby == null)
            {
                // Expected while the presence lobby is being (re)joined - the rejoin back-off is running
                // (B37). The friends panel tells the player to try again; a console error here only filed
                // a ledger issue for a state the session recovers from by itself.
                CSDebug.LogWarning(
                    $"[INVITE-SEND] ABORT - no presence lobby yet (rejoin pending: {_presenceRejoinPending})");
                throw new InvalidOperationException("Presence lobby unavailable.");
            }

            // A spectator has no party of its own to invite anyone into - its ActiveSession is
            // the match it is watching, and stamping THAT id on an invite would pull the
            // acceptor into a stranger's game as a player.
            if (connectionData.IsSpectating)
            {
                CSDebug.LogError(
                    "[INVITE-SEND] ABORT - local player is spectating; invites are unavailable");
                throw new InvalidOperationException("Cannot invite while spectating.");
            }

            // Capacity guard: a full party can't take another member - refuse
            // before any network write instead of letting the acceptor discover
            // it as a JoinByIdAsync failure + bounce. Throwing (not returning)
            // lets the UI catch reset the optimistic "PENDING REQUEST" row.
            if (!connectionData.HasOpenSlots)
            {
                CSDebug.LogError(
                    $"[INVITE-SEND] ABORT - party is full " +
                    $"({connectionData.PartyMembers?.Count ?? 0}/{connectionData.MaxPartySlots})");
                throw new InvalidOperationException("Party is full.");
            }

            // Idempotent re-click: just refresh the timeout, no network roundtrip.
            if (_inviteService.Contains(targetPlayerId))
            {
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[INVITE-SEND] {targetPlayerId} already pending - refreshing timeout");
                _inviteService.RefreshTimeout(targetPlayerId,
                    Time.unscaledTime + OUTGOING_INVITE_TIMEOUT_SECONDS);
                return;
            }

            // Ensure our own Relay session is live before writing the invite.
            // EnsurePartySessionAsync is idempotent - fast-paths if IsHostingParty,
            // serialises concurrent callers via the mutex, and post-checks again.
            if (_partySessionService.ActiveSession == null)
            {
                // Role-aware guard (invite chain): a GUEST with a null session
                // ref is broken party state. EnsurePartySessionAsync on a guest
                // is guest-destructive - its IsHostingParty fast-path requires
                // nm.IsServer, so it would shut down the NM client connection,
                // mint a solo Relay session, flip IsPartyHost, and stamp this
                // invite with the WRONG session id - silently ejecting the
                // sender from the party they're in. Recovery of broken guest
                // state belongs to the refresh watchdog / bounce paths, not a
                // send. See Docs/PartySystem/INVITE_ENHANCEMENTS.md Task 4 (2a).
                if (!connectionData.IsPartyHost && connectionData.RemotePartyMemberCount > 0)
                {
                    CSDebug.LogError(
                        "[INVITE-SEND] ABORT - guest has no ActiveSession (broken party state); " +
                        "refusing to self-eject via EnsurePartySessionAsync");
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[INVITE-SEND] NetDiag: {NetworkDiagnostics.GetSnapshot()}");
                    throw new InvalidOperationException("Party session unavailable.");
                }

                CSDebug.LogVerbose(CSLogChannel.Party,
                    "[INVITE-SEND] Relay session not yet ready - awaiting EnsurePartySessionAsync");
                await EnsurePartySessionAsync();
            }

            await _lobbyMutex.WaitAsync();
            bool inviteAdded = false;
            try
            {
                SyncLocalIdentity();
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[INVITE-SEND] LocalPlayerId: {connectionData.LocalPlayerId}, " +
                    $"DisplayName: {connectionData.LocalDisplayName}");

                // The Relay session was created at startup (or just above).
                // Use the real session ID directly - no PENDING placeholder.
                // NOTE (invite chain): for a party MEMBER this is the session
                // they are IN - i.e. the actual host's session - so a member's
                // invite lands the acceptor in the member's current party.
                // Throw (not return) so the UI catch resets the optimistic
                // pending row instead of leaving it stuck until the timeout.
                if (_partySessionService.ActiveSession?.Id is not { Length: > 0 } sessionId)
                {
                    // Expected for the seconds a party session is being made or replaced (B63): the party this
                    // pilot was in ended and the solo session is not up yet, or a join owns the party layer, so
                    // EnsurePartySessionAsync above stood down. The friends panel tells the pilot to try again
                    // (HasPartySession); the session arrives by itself. A create that FAILED threw above.
                    CSDebug.LogWarning(
                        $"[INVITE-SEND] ABORT - no party session yet (state {_stateMachine.CurrentState}); it is being made or replaced.");
                    throw new PartySessionNotReadyException();
                }

                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[INVITE-SEND] PartySession ID: {sessionId}");

                _inviteService.AddOrRefresh(
                    targetPlayerId,
                    sessionId,
                    connectionData.LocalPlayerId,
                    connectionData.LocalDisplayName,
                    connectionData.LocalAvatarId,
                    Time.unscaledTime + OUTGOING_INVITE_TIMEOUT_SECONDS);
                inviteAdded = true;

                // First invite transitions us from InParty to Inviting.
                // Subsequent invites to additional players are no-ops (already Inviting).
                if (_stateMachine.CurrentState == PartyState.InParty)
                    _stateMachine.TryTransition(PartyState.Inviting);

                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[INVITE-SEND] target='{targetPlayerId}', outgoing total={_inviteService.OutgoingCount}");

                // Best-effort refresh to sync the SDK's player-index cache before
                // SaveCurrentPlayerDataAsync. Without it the save can fail silently.
                try { await _lobbyService.RefreshAsync(); }
                catch { /* SaveAsync re-reads before any retry */ }

                string advertisedSession = PublishInvitePayloadsToCurrentPlayer();
                await _propertyWriter.SaveAsync(_lobbyService.ActiveLobby);
                // The advertisement went out with the invite: the next presence tick need not resend it.
                _publishedPartySessionId = advertisedSession;

                CSDebug.LogVerbose(CSLogChannel.Party,
                    "[INVITE-SEND] SaveCurrentPlayerDataAsync completed - properties persisted");

                // This party is now invite-formed for analytics purposes (host side).
                // Cleared by HostConnectionDataSO.ResetRuntimeData on party teardown.
                connectionData.PartyFormedByInvite = true;

                foreach (var player in connectionData.OnlinePlayers.ToList())
                {
                    if (player.PlayerId != targetPlayerId) continue;
                    _eventBus.RaiseInviteSent(player);
                    CSDebug.LogVerbose(CSLogChannel.Party,
                        $"[INVITE-SEND] OnInviteSent raised for {player.DisplayName}");
                    break;
                }
            }
            catch (Exception e)
            {
                // B63: "no party session yet" is already warned above and is not a fault.
                if (e is not PartySessionNotReadyException)
                    CSDebug.LogError(
                        $"[INVITE-SEND] ERROR: {e.Message}\n{e.StackTrace}");

                if (inviteAdded)
                {
                    _inviteService.Remove(targetPlayerId);
                    OutgoingInviteCleared?.Invoke(targetPlayerId);
                }
                throw;
            }
            finally
            {
                _lobbyMutex.Release();
            }
        }

        /// <summary>
        /// Host-initiated cancel of an outgoing invite (the ✕ on a "Pending Invite" row). Reuses
        /// the same clear path as the auto-timeout / join-detected clears: removes the invite from
        /// the tracker, re-publishes <c>invite_payloads</c> WITHOUT that line (so the recipient's
        /// invite / popup / Requests row disappear), and fires <see cref="OutgoingInviteCleared"/>
        /// so the host's row reverts to the invitee's online status (re-invitable). No-op if no
        /// outgoing invite is pending for the target.
        /// </summary>
        public UniTask CancelInviteAsync(string targetPlayerId)
            => ClearOutgoingInviteIfPresentAsync(targetPlayerId, "user-cancel");

        public async UniTask AcceptInviteAsync(PartyInviteData invite)
        {
            using var joinTurn = _stateMachine.Turns.BeginJoinOrThrow("AcceptInvite"); // B55: binding, before anything is touched
            // Mark resolved up-front so a re-opened FriendsListPanel doesn't
            // re-spawn a row for the invite the user just accepted.
            _lastInviteResolved = true;
            _eventBus.RaiseInviteResolved();

            // This party is invite-formed for analytics purposes (joiner side).
            connectionData.PartyFormedByInvite = true;

            try
            {
                SyncLocalIdentity();

                // The invite carries the host's REAL session id (eager per-user Relay), so the
                // accept is one hop: leave our own session, join theirs. The old three-phase
                // handshake (publish accepted_invite -> host republishes a real id -> poll for
                // it) was retired on 2026-10-07 - it cost one lobby write and two reads per
                // accept for a reader whose only action had been a no-op since eager creation.
                string realSessionId = invite.PartySessionId;
                if (string.IsNullOrEmpty(realSessionId))
                {
                    CSDebug.LogError("[HostConnectionService] AcceptInvite ABORT - invite has no session ID. The host may not have a Relay session.");
                    joinTurn.Dispose(); // B55: the join ends here; the recreate below is its own way out, not a create racing it
                    await EnsurePartySessionAsync(); // JoiningParty → HostingParty → InParty
                    return;
                }

                // Eager "Always InParty" model: this client hosts its OWN Relay party
                // session (created on menu entry). Leave it through the SDK BEFORE
                // joining the inviter's so the SDK releases its host network handler /
                // session binding from the shared NetworkManager. Skipping this leaves a
                // stale host binding that races the client-start inside JoinByIdAsync -
                // the intermittent "Netcode client never connected" bounce. The NM was
                // already shut down by PartyInviteController.ShutdownAsync, so this is a
                // server-side delete + binding release. See Docs/PartySystem/ARCHITECTURE.md.
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService][diag] before leave-own - ActiveSession={_partySessionService.ActiveSession?.Id ?? "null"}");
                await _partySessionService.LeaveAsync();
                CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService][diag] left own session - joining inviter's session");

                // Same adoption sweep runs on a starting CLIENT during synchronization, against
                // this machine's own scene - so a guest's local fauna can break its own join.
                NetworkSceneObjectGuard.Sweep("before party session join (client start)");

                await _partySessionService.JoinByIdAsync(realSessionId);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService][diag] JoinByIdAsync returned - ActiveSession={_partySessionService.ActiveSession?.Id ?? "null"}");

                connectionData.IsPartyHost = false;

                // B57: every member the join's own snapshot holds, now (PartyMemberService.SeedFromJoinedSession).
                var hostData = new PartyPlayerData(invite.HostPlayerId, invite.HostDisplayName, invite.HostAvatarId);
                bool wholeRoster = _memberService.SeedFromJoinedSession(_partySessionService.ActiveSession, hostData);

                // A settling period before the first member-sync read (stale-session 404s); a snapshot
                // that missed the host is short, so that read comes soon instead.
                if (wholeRoster) _scheduler.ResetDeferred(refreshIntervalSeconds);
                else _scheduler.FireAfter(LobbyRefreshScheduler.FOLLOW_UP_POLL_AFTER_JOIN_SECONDS);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] Joined party {_partySessionService.ActiveSession?.Id}");
                // Relay session join succeeded - we are now fully inside the party.
                _stateMachine.TryTransition(PartyState.InParty);

                // Advertise this join so the host's RefreshAsync picks us up
                // before their party-session Players list catches up.
                PublishJoinedPartyAsync(realSessionId).Forget();
            }
            catch (Exception e)
            {
                // Do NOT swallow. A throw here (most often a transient JoinByIdAsync
                // failure - see PartySessionService's retry) used to return normally, so
                // PartyInviteController logged a false "joined" and then waited the full
                // 8s connect timeout on a NetworkManager that was never started as a
                // client. Log the full exception and rethrow so PIC's catch recovers
                // immediately (fail fast) and the real cause is visible.
                // See Docs/PartySystem/ARCHITECTURE.md (Error-handling matrix).
                PartyJoinFailureLog.Log("AcceptInvite", e);
                throw;
            }
        }

        /// <summary>
        /// Zero-request pre-flight for Accept / Join / Spectate, run by
        /// <see cref="PartyInviteController"/> BEFORE it shuts the local NetworkManager down and
        /// before we leave our own session: decides from the presence lobby's freshest view
        /// (<see cref="HostConnectionDataSO.OnlinePlayers"/>) whether the target can still be
        /// joined - still online, still advertising <paramref name="expectedSessionId"/>, a seat
        /// free (or, for a spectate, in a match). A refusal costs the player a toast; the old
        /// behaviour cost them their own session and the scene-reload bounce
        /// (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md §3.7). At most one poll
        /// interval stale, so a host whose transport died silently still fails the real join.
        /// </summary>
        /// <returns>True to proceed; false with <paramref name="message"/> as the player-facing reason.</returns>
        public bool TryValidateJoinTarget(string targetPlayerId, string expectedSessionId, bool asSpectator, out string message)
        {
            var verdict = JoinTargetValidator.Validate(
                connectionData.OnlinePlayers,
                targetPlayerId,
                expectedSessionId,
                asSpectator,
                offlineSession: _gameData != null && _gameData.IsOfflineSession,
                out message);
            if (verdict != JoinTargetVerdict.Ok)
                CSDebug.LogWarning($"[HostConnectionService] Join pre-flight refused ({verdict}) for '{targetPlayerId}' / session '{expectedSessionId}': {message}");
            return verdict == JoinTargetVerdict.Ok;
        }

        /// <summary>
        /// DIRECT party join - no invite. The row's Join button: leave our own eager solo
        /// session, join <paramref name="target"/>'s advertised party session (the id every
        /// member publishes under <see cref="PARTY_SESSION_KEY"/>), seed the roster and
        /// advertise <c>joined_party</c> so the host's admit-scan sees us. It is
        /// <see cref="AcceptInviteAsync"/> without the one thing an invite adds: the
        /// <c>PartyFormedByInvite</c> analytics flag (this party formed ORGANICALLY, which is
        /// precisely the cohort that flag separates).
        /// Throws on failure so <see cref="PartyInviteController"/> fails fast and bounces.
        /// </summary>
        public async UniTask JoinPartyDirectAsync(PartyPlayerData target)
        {
            string sessionId = target.PartySessionId;
            if (string.IsNullOrEmpty(sessionId))
                throw new InvalidOperationException($"'{target.DisplayName}' advertises no joinable party session.");
            if (_gameData != null && _gameData.IsOfflineSession)
                throw new InvalidOperationException("Offline session - joining a party is unavailable.");

            using var joinTurn = _stateMachine.Turns.BeginJoinOrThrow("JoinPartyDirect"); // B55: binding, before any session is left
            // Any invite popup we were looking at is moot: we are leaving for a different party.
            _lastInviteResolved = true;
            _eventBus.RaiseInviteResolved();
            connectionData.PartyFormedByInvite = false;

            try
            {
                SyncLocalIdentity();

                // Same ordering as AcceptInviteAsync, for the same reason: release our own host
                // binding through the SDK BEFORE the client-start inside JoinByIdAsync.
                await _partySessionService.LeaveAsync();
                NetworkSceneObjectGuard.Sweep("before direct party join (client start)");
                await _partySessionService.JoinByIdAsync(sessionId);

                connectionData.IsPartyHost  = false;
                connectionData.IsSpectating = false;

                // B57: the whole party from the join's own snapshot, now; the pilot we clicked is seeded by
                // hand only if that snapshot is short, and the next read then comes soon.
                var targetData = new PartyPlayerData(target.PlayerId, target.DisplayName, target.AvatarId);
                if (_memberService.SeedFromJoinedSession(_partySessionService.ActiveSession, targetData))
                    _scheduler.ResetDeferred(refreshIntervalSeconds);
                else
                    _scheduler.FireAfter(LobbyRefreshScheduler.FOLLOW_UP_POLL_AFTER_JOIN_SECONDS);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] Joined party {_partySessionService.ActiveSession?.Id} directly (via {target.DisplayName}).");
                _stateMachine.TryTransition(PartyState.InParty);

                PublishJoinedPartyAsync(sessionId).Forget();
            }
            catch (Exception e)
            {
                PartyJoinFailureLog.Log("JoinPartyDirect", e);
                throw;
            }
        }

        /// <summary>
        /// Join <paramref name="sessionId"/> as a SPECTATOR: a Netcode client that carries the
        /// <c>spectator</c> session property (so no peer's roster sync counts it as a member)
        /// and the spectator approval payload (so the host mints it no Player object and no
        /// vessel - see <see cref="SpectatorSession"/>). Publishes NO <c>joined_party</c> claim
        /// and, through <see cref="ResolvePublishedPartySessionId"/>, advertises NO session of
        /// its own. The party layer treats the watched match as a plain live session
        /// (<see cref="PartyState.InParty"/>) with <see cref="HostConnectionDataSO.IsSpectating"/>
        /// set; leaving it goes through the ordinary client-leave path.
        /// </summary>
        public async UniTask JoinAsSpectatorAsync(string sessionId)
        {
            if (string.IsNullOrEmpty(sessionId))
                throw new InvalidOperationException("No session id to spectate.");
            if (_gameData != null && _gameData.IsOfflineSession)
                throw new InvalidOperationException("Offline session - spectating is unavailable.");

            using var joinTurn = _stateMachine.Turns.BeginJoinOrThrow("JoinAsSpectator"); // B55: binding, as in JoinPartyDirectAsync
            _lastInviteResolved = true;
            _eventBus.RaiseInviteResolved();
            connectionData.PartyFormedByInvite = false;

            try
            {
                SyncLocalIdentity();

                await _partySessionService.LeaveAsync();
                NetworkSceneObjectGuard.Sweep("before spectator session join (client start)");
                await _partySessionService.JoinByIdAsync(sessionId, asSpectator: true);

                connectionData.IsPartyHost  = false;
                connectionData.IsSpectating = true;
                // Our party is just us; the match's pilots are what we WATCH, not who we are with.
                _memberService.SeedLocalPlayer(clearFirst: true);

                _scheduler.ResetDeferred(refreshIntervalSeconds);
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] Spectating session {_partySessionService.ActiveSession?.Id}.");
                _stateMachine.TryTransition(PartyState.InParty);
                // Deliberately no PublishJoinedPartyAsync: a viewer is not a member.
            }
            catch (Exception e)
            {
                connectionData.IsSpectating = false;
                PartyJoinFailureLog.Log("JoinAsSpectator", e);
                throw;
            }
        }

        public UniTask DeclineInviteAsync()
        {
            // Sender's slot is freed by their own timeout - UGS doesn't expose
            // a decline signal back to the sender.
            _lastFiredInvite     = null;
            _lastInviteResolved  = true;
            _eventBus.RaiseInviteResolved();
            return UniTask.CompletedTask;
        }

        /// <summary>
        /// Client-side leave. Routes through <see cref="PartyInviteController"/>
        /// for the Netcode shutdown + fresh local-host restart.
        /// </summary>
        public async UniTask LeavePartyAsync()
        {
            var controller = PartyInviteController.Instance;
            if (controller == null)
            {
                CSDebug.LogWarning("[HostConnectionService] PartyInviteController not available.");
                return;
            }

            _lastFiredInvite    = null;
            _lastInviteResolved = true;
            _eventBus.RaiseInviteResolved();

            // Locally fire OnPartyMemberLeft so panels clear slots immediately
            // instead of waiting for the next refresh tick.
            _memberService.ClearWithEvents(connectionData.LocalPlayerId);

            // B8 fix 2: wait for the clear so the stale `joined_party` presence
            // property is actually removed on the wire BEFORE leave teardown
            // disrupts the lobby reference - otherwise the host keeps seeing the
            // stale "I'm in your party" claim (B8 fix 1 makes the host ignore it,
            // this removes it). Bounded by a timeout: WriteAsync is normally
            // ~1-3s (mutex + refresh + save-with-retry) but its retries can
            // stretch longer under B1 stale-index churn, and a clean leave must
            // not stall on a flaky property write. WriteAsync swallows its own
            // exceptions, so the clear can only be slow, never throw; if the
            // timeout wins we proceed (fix 1 already protects the host). Uses
            // WhenAny + Delay rather than UniTask.Timeout() to stick to core
            // UniTask primitives this version is known to support.
            var clearTask = ClearJoinedPartyAsync();
            int winner = await UniTask.WhenAny(
                clearTask,
                UniTask.Delay(TimeSpan.FromSeconds(CLEAR_JOINED_PARTY_TIMEOUT_SECONDS), DelayType.UnscaledDeltaTime));
            if (winner != 0)
                CSDebug.LogWarning(
                    "[HostConnectionService] ClearJoinedParty did not complete within " +
                    $"{CLEAR_JOINED_PARTY_TIMEOUT_SECONDS}s - proceeding with leave " +
                    "(host ignores stale joined_party via the session cross-check).");

            // LeavePartyAndReturnToMenuAsync owns the full leave sequence:
            // session-leave → NM shutdown → Menu_Main reload → EnsurePartySessionAsync.
            // No trailing call needed.
            await controller.LeavePartyAndReturnToMenuAsync();
        }

        public async UniTask KickPartyMemberAsync(string playerId, [System.Runtime.CompilerServices.CallerMemberName] string by = "")
        {
            if (!connectionData.IsPartyHost)
            {
                CSDebug.LogWarning("[HostConnectionService] Only the party host can kick party members.");
                return;
            }
            if (playerId == connectionData.LocalPlayerId)
            {
                CSDebug.LogWarning("[HostConnectionService] Cannot kick yourself from the party.");
                return;
            }

            PartyDropReasons.MarkKick(connectionData, playerId, by);
            connectionData.RemovePartyMember(playerId);

            if (_partySessionService.ActiveSession != null)
            {
                try
                {
                    await _partySessionService.ActiveSession.AsHost().RemovePlayerAsync(playerId).AsMainThread();
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] Kicked {playerId} from party session.");
                }
                catch (Exception e)
                {
                    // Per Docs/PartySystem/ARCHITECTURE.md error-handling matrix:
                    // log, state unchanged. The local SOAP removal above already
                    // updated the UI; if the UGS-side kick fails the target will
                    // reappear on the next refresh tick and the host can retry.
                    CSDebug.LogWarning(
                        $"[HostConnectionService] Kick of '{playerId}' failed " +
                        $"({e.GetType().Name}): {e.Message} - local view updated, host can retry.");
                }
            }
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Public misc API                                                  ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        /// <summary>
        /// On-demand refresh trigger. Safe to call from any UI code; cooldown +
        /// mutex make repeated calls collapse to at most one lobby hit.
        /// </summary>
        public void ForceRefreshNow()
        {
            if (!IsInPresenceLobby) return;

            if (Time.unscaledTime < _nextForcedRefreshAllowed) return;
            _nextForcedRefreshAllowed = Time.unscaledTime + FORCE_REFRESH_COOLDOWN_SECONDS;

            _scheduler.Reset();
            if (_lobbyMutex.CurrentCount == 0) return; // already running
            RefreshAsync().Forget();
        }

        /// <summary>
        /// Immediately reconcile the party roster against the authoritative UGS
        /// session player list, bypassing the post-creation grace gate that the
        /// periodic poll applies.  Fired on member-departure signals
        /// (<c>ISession.PlayerLeaving</c>, host-side Netcode <c>OnClientDisconnect</c>)
        /// so a departed/bounced member is removed without waiting for the poll
        /// cadence.  Host-only, idempotent, and serialised with the poll via the
        /// shared lobby mutex.
        /// </summary>
        public void ReconcilePartyMembersNow()
        {
            if (!connectionData.IsPartyHost) return;
            if (_partySessionService.ActiveSession == null) return;
            ReconcilePartyMembersNowAsync().Forget();
        }

        private async UniTaskVoid ReconcilePartyMembersNowAsync()
        {
            // Non-blocking acquire: if the poll already holds the mutex it is
            // mid-refresh and will observe the departure itself - one authoritative
            // pass is enough, so we skip rather than queue.
            if (!await _lobbyMutex.WaitAsync(0)) return;
            try
            {
                int before = connectionData.PartyMembers?.Count ?? 0;
                for (int i = 0; i < RECONCILE_MAX_ATTEMPTS; i++)
                {
                    // RefreshPartyMembersAsync owns the error matrix + SyncFromSession
                    // (which removes departed members and raises OnPartyMemberLeft).
                    // RefreshAsync() is internally .AsMainThread() - do not double-wrap.
                    await RefreshPartyMembersAsync(readFromServer: true, bypassGraceGate: true);

                    if ((connectionData.PartyMembers?.Count ?? 0) < before) break;
                    if (i < RECONCILE_MAX_ATTEMPTS - 1)
                        await UniTask.Delay(RECONCILE_RETRY_DELAY_MS, DelayType.UnscaledDeltaTime);
                }
            }
            finally
            {
                _lobbyMutex.Release();
            }
        }

        /// <summary>
        /// Idempotent: ensures the local player owns a live solo Relay-backed
        /// party session and that NetworkManager is up as a Relay host.
        ///
        /// • No-op fast-path when <see cref="IsHostingParty"/> is already true.
        /// • Otherwise creates the session and starts NM, transitioning
        ///   current → HostingParty (transient) → InParty.
        ///
        /// Thread-safety: serialised by <see cref="_sessionCreationMutex"/>; the
        /// post-mutex <see cref="IsHostingParty"/> double-check makes concurrent
        /// callers safely collapse to one creation.
        ///
        /// This is the canonical create-or-no-op surface - see
        /// <c>Docs/PartySystem/ARCHITECTURE.md</c> locked design. Callers that
        /// need to drop a stale session reference first must call
        /// <see cref="ClearPartySessionRef"/> explicitly (only the recovery
        /// path in <c>PartyInviteController.RecoverFromFailedTransitionAsync</c>
        /// does this).
        /// </summary>
        public async UniTask EnsurePartySessionAsync()
        {
            // OFFLINE session (OfflineModeService, Docs/OFFLINE_MODE.md): the loopback host
            // IS the session. A late Relay success here would ShutdownAsync that host out
            // from under a live offline game (auth can succeed while Relay keeps failing,
            // and this method retries with backoff long after the boot flow has already
            // fallen back). Re-entering online is a deliberate re-boot, never an in-place
            // promotion - so party session creation stands down for the whole session.
            if (_gameData != null && _gameData.IsOfflineSession)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Offline session active - skipping party session creation.");
                return;
            }

            // Disconnected = the front-door init has not joined the presence lobby yet (or the layer was
            // reset or signed out). That init owns the first transition and ends in this method itself,
            // so a caller that arrives early (the boot's Relay retry, the retry button) must not start a
            // host here: both transitions below are refused from Disconnected, the host used to come up
            // anyway, and the init's own call then returned at the fast path, leaving the machine in
            // InPresenceLobby with a live host for the whole session (seen 2026-11-17).
            if (!IsInitialized)
            {
                if (!_joining && !ApplicationLifecycleManager.IsQuitting &&
                    authenticationDataVariable != null && IsAuthSignedInAndHasId())
                    await EnsureInitializedAsync();
                return;
            }

            // Fast path - already hosting, no work to do. Or a join owns the party layer (B55, PartyJoinTurns).
            if (IsHostingParty || _stateMachine.Turns.CreateStandsDown("at entry")) return;

            await _sessionCreationMutex.WaitAsync();
            try
            {
                // Post-mutex double-check: catches the race where a concurrent
                // caller reached IsHostingParty == true while we were waiting.
                if (IsHostingParty || !_stateMachine.Turns.TryBeginCreate("while session creation waited for its turn")) return;

                // The entry check above is a snapshot. OfflineModeService sets the flag only after
                // a party-layer reset and a profile load that can take seconds, so a call that
                // passed the entry check can still be queued here - or inside the shutdown below -
                // when the offline host comes up. Re-decided here (no await between this and the
                // shutdown, so the shutdown can never land on a live loopback host) and again after
                // the shutdown (so no Relay session is built on top of one). A late online success
                // must never tear down a live offline host (HARDENING_PLAN_STEAM_LAUNCH.md §4.2).
                if (OfflineSessionBegan("while session creation waited for its turn")) return;

                // Refused only from Disconnected: the layer was reset or signed out while this call
                // waited for its turn. No host is built on a machine that does not know about it.
                if (_stateMachine.CurrentState != PartyState.HostingParty &&
                    !_stateMachine.TryTransition(PartyState.HostingParty))
                    return;

                using var shutdownCts = new System.Threading.CancellationTokenSource();
                // .AsMainThread() guarantees the continuation (and the SOAP raise
                // further down) runs on Unity's main thread.
                await _networkTransition.ShutdownAsync(timeoutSeconds: 5f, shutdownCts.Token).AsMainThread();

                if (OfflineSessionBegan("while the NetworkManager shut down"))
                {
                    // Undo this call's own HostingParty: the offline reset already took the machine
                    // to Disconnected, and that is where an offline session's party layer stays.
                    _stateMachine.TryTransition(PartyState.Disconnected);
                    return;
                }

                // CreateAsync starts the host inside the UGS SDK, and Netcode's first act as a
                // server is to adopt every un-spawned NetworkObject in the loaded scenes as an
                // in-scene object. A host that restarts IN PLACE does that while Menu_Main is
                // already full of live prefab instances (the lava lamp's fauna), whose identical
                // hashes then collide in the scene-object index and break synchronization for
                // every future guest. Sweep them out while we still can.
                NetworkSceneObjectGuard.Sweep("before party session create (host start)");

                // A session reference that survives to here is one this machine was NOT serving (the
                // fast path above would have returned) and cannot serve now that the NetworkManager is
                // down. CreateAsync no-ops on any non-null reference, so it used to "create" nothing and
                // the state machine went InParty with no Relay host, while the boot's Relay wait retried
                // against it for ~30 s (B33: the previous Play's session; a guest's dropped one too).
                if (_partySessionService.ActiveSession != null)
                {
                    CSDebug.LogVerbose(CSLogChannel.Party,
                        $"[HostConnectionService] Leaving party session {_partySessionService.ActiveSession.Id} before creating our own: nothing here serves it.");
                    await _partySessionService.LeaveAsync().AsMainThread();
                }

                // B61: Play can stop at any await above or inside the create. After that there is no
                // NetworkManager to start ("Cannot start when Singleton is not set", "There is no allocation",
                // a lost events subscription) and nobody to host for; the failure is the stop itself.
                if (!await PartySessionCreateGuard.RunAsync(
                        () => _partySessionService.CreateAsync(connectionData.MaxPartySlots).AsMainThread(),
                        () => PartyInviteController.IsPlaying()))
                    return;

                if (!_stateMachine.Turns.CreateMayClaimHost()) return; // B55: a join began meanwhile; the flag and the roster are its
                connectionData.IsPartyHost = true;
                // Hosting a session of one's own is, by definition, not spectating anybody's.
                connectionData.IsSpectating = false;
                _memberService.SeedLocalPlayer(clearFirst: true);

                // Give the new session breathing room before RefreshAsync touches it.
                _scheduler.ResetDeferred(refreshIntervalSeconds);

                // HostingParty → InParty: session is live, NM is listening.
                // Meaning shifts: InParty now means "I have a live Relay session"
                // (solo or multi), not "at least one remote member has connected".
                _stateMachine.TryTransition(PartyState.InParty);
                _eventBus.RaiseHostConnectionEstablished();
                RefreshAsync().Forget();

                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[HostConnectionService] Solo party session ready: {_partySessionService.ActiveSession?.Id} - InParty, vessel will spawn.");
            }
            finally
            {
                _stateMachine.Turns.EndCreate();
                _sessionCreationMutex.Release();
            }
        }

        /// <summary>
        /// True when this session went OFFLINE after a party-session creation passed its entry
        /// check - the creation must stand down. See <see cref="EnsurePartySessionAsync"/>.
        /// </summary>
        bool OfflineSessionBegan(string when)
        {
            if (_gameData == null || !_gameData.IsOfflineSession) return false;
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[HostConnectionService] Offline session began {when} - standing party session creation down.");
            return true;
        }

        /// <summary>
        /// Drops the cached party session reference. The single explicit escape
        /// hatch from a stale <see cref="ISession"/> ref.
        ///
        /// <para>
        /// <b>Currently unused.</b> The leave/recovery flows now decompose into
        /// <see cref="LeavePartySessionAsync"/> + <see cref="EnsurePartySessionAsync"/>
        /// with explicit NM-shutdown and Menu_Main reload between them, which
        /// performs a proper UGS leave (<c>DeleteAsync</c>/<c>LeaveAsync</c>) and
        /// recreates the session in the right scene. Retained for now as a
        /// defensive escape hatch; may be deleted in a follow-up if no caller
        /// emerges.
        /// </para>
        /// </summary>
        public void ClearPartySessionRef() => _partySessionService.ClearSession();

        /// <summary>
        /// Tears the party layer down to a clean slate. Two callers, one need:
        /// <c>ReconnectService</c> before the boot chain re-runs, and
        /// <c>OfflineModeService</c> when an offline session starts.
        ///
        /// <para>
        /// Leaves the Relay party session AND the presence lobby, and returns the state machine
        /// to <see cref="PartyState.Disconnected"/>. Leaving the presence lobby is the part that
        /// is easy to miss and fatal to skip: UGS membership is SERVER-side, so a re-join while
        /// still a member is refused with "player is already a member of the lobby", HCS never
        /// finishes initialising, and no Relay session is ever created - the auth scene then
        /// waits out three attempts against a session nobody was going to make.
        /// </para>
        ///
        /// <para>
        /// Deliberately does NOT raise <c>HostConnectionLost</c>. That event drives the boot
        /// status panel's "tap retry" surface, and this teardown is a step INSIDE a transition
        /// that is already covered by the loading veil - announcing a loss here would render a
        /// retry button over a flow that is progressing normally (the same suppression
        /// <c>BootStatusBroadcaster</c> already applies to launch and party transitions).
        /// </para>
        ///
        /// <para>
        /// Entering OFFLINE needs exactly the same teardown: an offline session has no lobby and
        /// no Relay, and a presence lobby left running keeps its refresh/converge loop hammering
        /// UGS for the whole offline session - errors on a screen the player was told is offline.
        /// </para>
        ///
        /// <para>Fail-soft throughout: a teardown that throws must not strand the caller, and
        /// every step is already idempotent / safe when nothing is active (a cold offline boot
        /// never joined a lobby at all).</para>
        /// </summary>
        public async UniTask ResetPartyLayerAsync()
        {
            CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Resetting party layer");

            // Emergency exit - legal from any state, and it stops the refresh loop from
            // fighting the teardown.
            _stateMachine.TryTransition(PartyState.Disconnected);

            try { await LeavePartySessionAsync(); }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Party layer reset: session leave failed ({e.Message}) - continuing.");
            }

            try { await _lobbyService.LeaveAsync(); }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Party layer reset: lobby leave failed ({e.Message}) - continuing.");
            }

            // Drop any local reference the leave calls could not clear (a leave that threw still
            // has to leave us re-joinable), then wipe the roster/invite state the next init
            // rebuilds from scratch.
            _lobbyService.ForceReset();
            connectionData.ResetRuntimeData();

            CSDebug.LogVerbose(CSLogChannel.Party, "[HostConnectionService] Party layer reset - ready to re-init.");
        }

        /// <summary>
        /// Leaves the current party session via <see cref="PartySessionService.LeaveAsync"/>
        /// - calls <c>DeleteAsync</c> (host) or <c>session.LeaveAsync</c> (client)
        /// on the UGS session and clears the shared session ref. Safe to call
        /// when no session is active.
        ///
        /// <para>
        /// Bare leave primitive: does NOT touch NetworkManager, does NOT recreate
        /// a solo session. The caller (currently <c>PartyInviteController</c>'s
        /// leave + failed-transition recovery flows) is responsible for sequencing
        /// the subsequent NM shutdown, Menu_Main reload, and
        /// <see cref="EnsurePartySessionAsync"/> calls in the right order - see
        /// <c>Docs/PartySystem/ARCHITECTURE.md</c> (Investigation answers Q6) for
        /// the rationale. The decomposed primitives ensure
        /// <see cref="EnsurePartySessionAsync"/> only ever runs against a
        /// freshly-loaded Menu_Main scene, so vessel spawn fires exactly once
        /// via the scene-placed initializer's catch.
        /// </para>
        ///
        /// <para>
        /// <see cref="PartySessionService.LeaveAsync"/> currently swallows its
        /// own exceptions, so the outer try/catch here is defensive - kept for
        /// future-proofing.
        /// </para>
        /// </summary>
        public async UniTask LeavePartySessionAsync()
        {
            // Whatever the session was to us - our own party, somebody else's, or a match we were
            // only watching - leaving it ends the spectating relationship with it.
            connectionData.IsSpectating = false;
            try
            {
                if (_partySessionService.ActiveSession != null)
                    await _partySessionService.LeaveAsync();
            }
            catch (Exception ex)
            {
                CSDebug.LogError(
                    $"[HostConnectionService] LeavePartySessionAsync: " +
                    $"LeaveAsync threw ({ex.GetType().Name}): {ex.Message}.");
            }
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Refresh Loop                                                     ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        /// <param name="fetchFromServer">
        /// False on a push tick (Block 5 step 5): the presence lobby pushed a change the SDK has already
        /// applied, so the tick re-reads what we hold with no GET, no converge query and no party poll,
        /// and neither clears nor feeds the error watchdog - that measures the connection, which only a
        /// read exercises (the August work's 4022675284).
        /// </param>
        private async UniTaskVoid RefreshAsync(bool fetchFromServer = true)
        {
            if (_lobbyService.ActiveLobby == null) return;

            // Mid party-transition (accept/leave) the host→client transport swap
            // briefly disrupts presence refreshes. Counting those toward
            // MAX_REFRESH_ERRORS_BEFORE_RECONNECT would falsely escalate to
            // ForceReset → Reconnecting → throwaway presence lobby - even on a
            // successful join. Skip the tick and clear the counter. Host is
            // never IsTransitioning, so its scan loop keeps running.
            if (PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning)
            {
                _consecutiveRefreshErrors = 0;
                return;
            }

            // Quick non-blocking check - if someone else holds the mutex, skip
            // this tick rather than queuing up. The next tick will pick up.
            if (!await _lobbyMutex.WaitAsync(0))
                return;

            if (!fetchFromServer)
                UgsRequestTelemetry.Count(UgsRequestCounter.PresencePush);

            bool shouldReconnect = false;
            try
            {
                // ── READ + DIFF ── (Block 5 step 2, from the August presence work's 791c6d0456)
                // In its own try, so the SDK's stale-index fault (Benign; it voids 12-43% of reads in
                // MPPM, mostly at startup) is absorbed HERE and no longer unwinds past the party sync
                // and our own publish below: "my party size reaches my peers" stopped depending on a
                // read we do not control. Every other class propagates to the outer catch unchanged.
                bool readVoided = false;
                try
                {
                    // A safety-poll tick reads the presence lobby and, below, the party session: two GETs that
                    // LobbyReadPacer holds a second apart (B31), once per tick (Block 5 step 8). A push tick reads
                    // neither, nor does a tick during a session create / join of ours: the SDK is reading (B31).
                    bool presenceRead = fetchFromServer && !LobbyReadPacer.IsSdkSessionCallInFlight;
                    if (presenceRead)
                        await _lobbyService.RefreshAsync();

                    // Periodic self-heal: if a simultaneous-create split left us in our
                    // own presence lobby while a peer sits in theirs, converge everyone
                    // onto the canonical (smallest-id) lobby so discovery and invites
                    // work regardless of who started when.  Throttled well under the UGS
                    // query rate limit.  Presence lobby is lobby-only - this never
                    // touches NetworkManager / Relay / vessels.  Runs inside the lobby
                    // mutex (held for this refresh cycle) so the rejoin can't race a
                    // concurrent lobby write.
                    //
                    // Runs even while an invite is outstanding or a party has formed:
                    // the rejoin is state-preserving (BuildLivePresenceProperties via
                    // LivePropertySource re-publishes invite_payloads / joined_party /
                    // matchName), so migrating mid-handshake no longer drops in-flight
                    // invites. The old pause froze lobby splits exactly when a 3rd
                    // player was being invited into an existing party - the B4 failure
                    // (invite never delivered, partied rows vanish). See
                    // Docs/PresenceSystem/BUGS.md B4 and INVITE_ENHANCEMENTS.md Task 4.
                    // Fetch ticks only: the converge is a QuerySessions call, and a burst of pushes
                    // must not become a burst of queries.
                    // Block 5 step 8: every safety-poll tick (it had its own 4 s timer when the tick was 1.5 s).
                    if (fetchFromServer)
                        await _lobbyService.ConvergeToCanonicalAsync(presenceLobbyMaxPlayers);

                    // Diff-based update - never Clear() + re-Add() (would flicker UI). Only a tick that
                    // read the lobby from the server counts toward a removal (Block 5 step 7).
                    if (connectionData.OnlinePlayers != null)
                        RefreshOnlinePlayersDiff(serverRead: presenceRead);

                    // Scan composite invite_payloads for lines targeting us - and notice when the
                    // line behind the invite we last surfaced is GONE (see ForgetWithdrawnInvite).
                    bool lastHostStillInviting = false;
                    foreach (var p in _lobbyService.ActiveLobby.Players)
                    {
                        if (p.Id == connectionData.LocalPlayerId) continue;
                        if (!TryFindIncomingInvite(p, out var invite)) continue;
                        if (_lastFiredInvite.HasValue && _lastFiredInvite.Value.HostPlayerId == invite.HostPlayerId)
                            lastHostStillInviting = true;
                        TryRaiseIncomingInvite(invite);
                    }
                    ForgetWithdrawnInvite(lastHostStillInviting);

                    // ── Presence-lobby party-join scan (host only) ──────────────
                    // Clients advertise their party join via JOINED_PARTY_KEY so we
                    // can detect them even when the party-session Players list is
                    // still stale. This is the authoritative fast path for the
                    // sender's arcade lobby list.
                    if (_partySessionService.ActiveSession != null && connectionData.IsPartyHost)
                        ScanPresenceForJoinedPartyMembers();
                }
                catch (Exception e) when (UgsRequestPolicy.Classify(e) == UgsFailureClass.Benign)
                {
                    // Block 5 step 1: counted, so a test log says how many reads were voided (it was an
                    // empty branch, and a voided tick looked exactly like a healthy one).
                    UgsRequestTelemetry.Count(UgsRequestCounter.Benign);
                    readVoided = true;
                }

                // ── PARTY SYNC + PUBLISH ── run whether or not the read above was voided.

                // A SPECTATOR sits in somebody else's session to watch it - the pilots in that
                // session are not its party, so the member sync stands down (it would otherwise
                // fill PartyMembers with the whole match and publish "IN PARTY 4/4" for a viewer).
                // Fetch ticks only: the party session is another lobby, with its own push (step 4).
                if (fetchFromServer && _partySessionService.ActiveSession != null && !connectionData.IsSpectating)
                    await RefreshPartyMembersAsync(readFromServer: !LobbyReadPacer.IsSdkSessionCallInFlight);

                await PublishPartyStateIfChangedAsync();

                // A voided read is no evidence the connection is healthy, and a push tick read nothing.
                if (fetchFromServer && !readVoided) _consecutiveRefreshErrors = 0;
            }
            catch (Exception e)
            {
                // One classifier for every UGS failure - UgsRequestPolicy.Classify (Phase 0 of
                // Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md). This catch is the
                // refresh LOOP, which is itself the retry: it decides only what the class means for
                // the error counter.
                var failure = UgsRequestPolicy.Classify(e);
                if (failure == UgsFailureClass.Benign)
                {
                    // SDK stale-index noise (the LobbyPatcher ArgumentOutOfRangeException and the
                    // SessionError.Unknown family it also surfaces through, Docs/PresenceSystem/BUGS.md
                    // B1 / B6) self-corrects on the next refresh tick. The read's own catch above takes
                    // the read's; this one is the party sync or the publish. No log and no state change,
                    // but counted (Block 5 step 1).
                    UgsRequestTelemetry.Count(UgsRequestCounter.Benign);
                }
                else if (failure == UgsFailureClass.RateLimited)
                {
                    // The tick is counted as a lobby read but its 429 was not, so a session record said
                    // "429s 2" over a console of 69 refresh rate limits (Caleb's MPPM log, 2026-10-16).
                    UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited);
                    _rateLimitBackoffUntil = Time.unscaledTime + refreshIntervalSeconds * 2;
                    CSDebug.LogWarning($"[HostConnectionService] Rate limited during refresh - backing off ({LobbyReadPacer.DescribeLastSdkActivity()})");
                }
                else
                {
                    CSDebug.LogWarning($"[HostConnectionService] Refresh error ({e.GetType().Name}): {e}");
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");

                    // Companion to the entry guard at the top of RefreshAsync - this branch
                    // catches an in-flight tick that was already past the entry guard (holding
                    // the lobby mutex, awaiting _lobbyService.RefreshAsync) when _transitioning
                    // flipped to true. Counting that transport-teardown failure would combine
                    // with any pre-transition jitter (the counter can already be at 1-2) and
                    // falsely escalate to ForceReset + Reconnecting + a throwaway lobby on a
                    // *successful* join. Reset wipes any stale accumulation too.  The finally
                    // block below still releases _lobbyMutex.
                    if (PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning)
                    {
                        _consecutiveRefreshErrors = 0;
                        return;
                    }

                    // A push tick read nothing, so its fault (a publish) says nothing about the
                    // connection: the next fetch tick is the one that counts.
                    if (!fetchFromServer) return;

                    _consecutiveRefreshErrors++;
                    if (PresenceErrorForcesRejoin(failure, _consecutiveRefreshErrors))
                    {
                        CSDebug.LogWarning(failure == UgsFailureClass.Gone
                            ? "[HostConnectionService] Presence lobby is gone - rejoining at once"
                            : $"[HostConnectionService] {_consecutiveRefreshErrors} consecutive refresh errors - reconnecting to presence lobby");
                        UgsRequestTelemetry.Count(UgsRequestCounter.PresenceForceReset);
                        _consecutiveRefreshErrors = 0;
                        // Clear the internal session reference so JoinOrCreateAsync will proceed.
                        _lobbyService.ForceReset();
                        shouldReconnect = true;
                        // Connection was lost - enter Reconnecting so callers and UI
                        // can show a "reconnecting…" indicator.
                        _stateMachine.TryTransition(PartyState.Reconnecting);
                    }
                }
            }
            finally
            {
                _lobbyMutex.Release();
            }

            if (shouldReconnect)
                await RejoinPresenceAfterLossAsync();
        }

        /// <summary>
        /// Block 5 step 5: the presence lobby removed us or was deleted (RemovedFromSession / Deleted
        /// pushed). The same recovery the refresh watchdog runs after its consecutive errors, started
        /// at once because the service stated the fact.
        /// </summary>
        private void HandlePresenceMembershipLost()
        {
            CSDebug.LogWarning("[HostConnectionService] The presence lobby removed us or was deleted - rejoining at once");
            UgsRequestTelemetry.Count(UgsRequestCounter.PresenceForceReset);
            _consecutiveRefreshErrors = 0;
            _lobbyService.ForceReset();
            _stateMachine.TryTransition(PartyState.Reconnecting);
            RejoinPresenceAfterLossAsync().Forget();
        }

        /// <summary>Rejoins the presence lobby after it was lost (the watchdog's or a pushed loss).</summary>
        private async UniTask RejoinPresenceAfterLossAsync()
        {
            // Surface the failure so any subscribed UI (boot status panel,
            // in-menu reconnect banner) can show "Connection lost".  We do
            // NOT call EnsurePartySessionAsync from this background
            // loop - that path would shut down NetworkManager and respawn
            // every menu vessel.  Relay re-creation is driven by an
            // explicit user action (retry button) via the boot-status
            // SOAP event → HandleBootStatusRetryRequested → EnsurePartySessionAsync,
            // which keeps the user-visible recovery in one place.
            _eventBus.RaiseHostConnectionLost();

            try { await _lobbyService.JoinOrCreateAsync(presenceLobbyMaxPlayers); }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Presence lobby rejoin threw ({e.GetType().Name}): {e.Message}");
            }

            if (_lobbyService.ActiveLobby == null)
                SchedulePresenceRejoin();
            else
            {
                ApplyPostLobbyJoinState();
                LeaveReconnecting();
            }
        }

        /// <summary>
        /// After a background presence rejoin (the refresh watchdog's, or the backoff retry's), put the
        /// state machine back where the party really is (<see cref="StateAfterPresenceRejoin"/>). Not
        /// part of <see cref="ApplyPostLobbyJoinState"/>: the front-door init takes its own
        /// Reconnecting -> InPresenceLobby step right after it.
        /// </summary>
        private void LeaveReconnecting()
        {
            if (_stateMachine.CurrentState == PartyState.Reconnecting)
                _stateMachine.TryTransition(StateAfterPresenceRejoin(PartySessionLive));
        }

        /// <summary>
        /// Whether a presence refresh failure rebuilds the presence layer now. A lobby that is GONE for
        /// us (deleted, <c>NotInLobby</c>, <c>SessionNotFound</c>) will not come back, so it rejoins at
        /// once; anything else waits for <see cref="MAX_REFRESH_ERRORS_BEFORE_RECONNECT"/> in a row. In a
        /// match the refresh runs every 10 s, so the three strikes cost Caleb 30 s of a dead lobby (B32).
        /// </summary>
        internal static bool PresenceErrorForcesRejoin(UgsFailureClass failure, int consecutiveErrors) =>
            failure == UgsFailureClass.Gone || consecutiveErrors >= MAX_REFRESH_ERRORS_BEFORE_RECONNECT;

        /// <summary>
        /// Where the party state machine goes once the presence lobby is back after a
        /// <see cref="PartyState.Reconnecting"/>: the party itself never left if its session is still
        /// served (InParty), otherwise the menu's presence-only state. Nothing used to take it out of
        /// Reconnecting, so a host whose presence lobby was rebuilt stayed there for the rest of the
        /// session while its party kept running (B32).
        /// </summary>
        internal static PartyState StateAfterPresenceRejoin(bool partySessionLive) =>
            partySessionLive ? PartyState.InParty : PartyState.InPresenceLobby;

        /// <summary>True while this machine is in a party session it can still serve: hosting it, or connected to its host.</summary>
        private bool PartySessionLive
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return PartySession != null && nm != null && nm.IsListening && (nm.IsServer || nm.IsConnectedClient);
            }
        }

        /// <summary>
        /// Queues the next presence-lobby rejoin attempt, backing off 3s, 6s, 12s ... up to 60s.
        /// </summary>
        private void SchedulePresenceRejoin()
        {
            float delay = Mathf.Min(PRESENCE_REJOIN_MAX_DELAY_SECONDS,
                PRESENCE_REJOIN_BASE_DELAY_SECONDS * Mathf.Pow(2f, Mathf.Min(_presenceRejoinAttempts, 10)));
            _presenceRejoinAttempts++;
            _presenceRejoinPending = true;
            _nextPresenceRejoinAllowed = Time.unscaledTime + delay;
            CSDebug.LogWarning($"[HostConnectionService] Presence lobby not rejoined - retrying in {delay:0}s (attempt {_presenceRejoinAttempts}).");
        }

        private void TryPresenceRejoin()
        {
            // Stand down if the service was shut down, went offline, or something else (the
            // front-door init) already restored the lobby.
            if (!IsInitialized || _lobbyService.ActiveLobby != null ||
                (_gameData != null && _gameData.IsOfflineSession))
            {
                _presenceRejoinPending = false;
                _presenceRejoinAttempts = 0;
                return;
            }

            if (_joining || _presenceRejoinInFlight) return;
            if (Time.unscaledTime < _nextPresenceRejoinAllowed) return;

            RejoinPresenceLobbyAsync().Forget();
        }

        private async UniTaskVoid RejoinPresenceLobbyAsync()
        {
            _presenceRejoinInFlight = true;
            try
            {
                await _lobbyService.JoinOrCreateAsync(presenceLobbyMaxPlayers);

                if (_lobbyService.ActiveLobby == null)
                {
                    SchedulePresenceRejoin();
                    return;
                }

                _presenceRejoinPending = false;
                _presenceRejoinAttempts = 0;
                ApplyPostLobbyJoinState();
                LeaveReconnecting();
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[HostConnectionService] Presence lobby rejoined - lobby: {_lobbyService.ActiveLobby.Id}");
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] Presence lobby rejoin threw ({e.GetType().Name}): {e.Message}");
                SchedulePresenceRejoin();
            }
            finally { _presenceRejoinInFlight = false; }
        }

        private bool TryFindIncomingInvite(IReadOnlyPlayer sender, out PartyInviteData invite)
        {
            invite = default;
            if (!sender.Properties.TryGetValue(INVITE_PAYLOADS_KEY, out var payloadsProp))
                return false;
            if (payloadsProp == null || string.IsNullOrEmpty(payloadsProp.Value))
                return false;

            foreach (var line in payloadsProp.Value.Split(InviteService.LINE_SEPARATOR))
            {
                if (string.IsNullOrEmpty(line)) continue;

                var parsed = ParseInviteLine(line);
                if (!parsed.HasValue)
                {
                    CSDebug.LogError(
                        $"[INVITE-RECV] ParseInviteLine FAILED for line: '{line}'");
                    continue;
                }
                if (parsed.Value.targetId != connectionData.LocalPlayerId) continue;

                invite = parsed.Value.invite;
                return true;
            }
            return false;
        }

        /// <summary>
        /// Parses one invite line in the format
        /// <c>targetPlayerId|hostPlayerId|sessionId|hostDisplayName|avatarId</c>.
        /// Kept on this class (not extracted) because PartyInviteSystemTests
        /// reflects on it directly.
        /// </summary>
        // ParseInviteLine must remain private static on this class - tests reflect on it.
        // Delegates to InviteService.ParseLine so the format is defined in one place.
        private static (string targetId, PartyInviteData invite)? ParseInviteLine(string line)
            => InviteService.ParseLine(line);

        /// <summary>
        /// Drops the incoming-invite record once the sender no longer has a line for us.
        ///
        /// <para>
        /// The record is keyed on the SENDER and it used to be permanent: after this player
        /// accepted (the flag is set at the top of <see cref="AcceptInviteAsync"/>, before the
        /// join has been attempted) or declined one invite from a host, <see cref="TryRaiseIncomingInvite"/>
        /// swallowed EVERY later invite from that host as a "PENDING → real id transition" of the
        /// old one - same host, same session id, so it also read as a duplicate. So a guest whose
        /// join bounced could never be re-invited by that host, a declined invite could never be
        /// re-sent, and the only thing that ever cleared it was the host restarting the game
        /// (which mints a new session id). That is the "3rd player can never get in" and "restart
        /// the game to invite again" report.
        /// </para>
        ///
        /// <para>
        /// The host's line for us disappears exactly when the invite is over - cleared on our
        /// corroborated join, cancelled by the host, or timed out after 60s - so its absence is
        /// the signal that the NEXT line from that host is a NEW invite. Left alone while a join
        /// is in flight (the line is cleared as the corroboration lands) and while we are inside
        /// that host's party (the in-session guard in <see cref="TryRaiseIncomingInvite"/> answers
        /// any stale re-appearance there). An UNRESOLVED invite whose line vanished was withdrawn
        /// by the host, so the popup is told to go too.
        /// </para>
        /// </summary>
        private void ForgetWithdrawnInvite(bool lastHostStillInviting)
        {
            if (!_lastFiredInvite.HasValue) { _inviteMissTicks = 0; return; }
            if (lastHostStillInviting)      { _inviteMissTicks = 0; return; }

            if (PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning)
                return;

            var last = _lastFiredInvite.Value;
            if (_partySessionService.ActiveSession != null &&
                !connectionData.IsPartyHost &&
                _partySessionService.ActiveSession.Id == last.PartySessionId)
                return;

            if (++_inviteMissTicks < 2) return;
            _inviteMissTicks = 0;

            bool wasUnresolved = !_lastInviteResolved;
            _lastFiredInvite    = null;
            _lastInviteResolved = false;

            if (wasUnresolved)
            {
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[INVITE-RECV] Invite from '{last.HostDisplayName}' was withdrawn (line gone) - dismissing.");
                _eventBus.RaiseInviteResolved();
            }
            else
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[INVITE-RECV] Invite from '{last.HostDisplayName}' is over - a later invite from them will surface as new.");
            }
        }

        private void TryRaiseIncomingInvite(PartyInviteData invite)
        {
            // Already a client in this session - suppress re-fire.
            if (_partySessionService.ActiveSession != null &&
                !connectionData.IsPartyHost &&
                _partySessionService.ActiveSession.Id == invite.PartySessionId)
            {
                _lastFiredInvite    = invite;
                _lastInviteResolved = true;
                return;
            }

            // PENDING → real id transition for an already-resolved invite:
            // silently update the cached record so WaitForRealSessionId can
            // observe the change without re-popping the popup.
            if (_lastInviteResolved &&
                _lastFiredInvite.HasValue &&
                _lastFiredInvite.Value.HostPlayerId == invite.HostPlayerId)
            {
                _lastFiredInvite = invite;
                return;
            }

            bool isDuplicate = _lastFiredInvite.HasValue &&
                _lastFiredInvite.Value.PartySessionId == invite.PartySessionId &&
                _lastFiredInvite.Value.HostPlayerId == invite.HostPlayerId;
            if (isDuplicate) return;

            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[INVITE-RECV] New invite from '{invite.HostDisplayName}' " +
                $"(sessionId: {invite.PartySessionId})");
            _lastFiredInvite    = invite;
            _lastInviteResolved = false;
            _eventBus.RaiseInviteReceived(invite);
        }

        private void RefreshOnlinePlayersDiff(bool serverRead)
        {
            var freshPlayerIds = new HashSet<string>();
            _lobbyService.TakeDepartures(_onlineDepartures);

            foreach (var p in _lobbyService.ActiveLobby.Players)
            {
                if (p.Id == connectionData.LocalPlayerId) continue;
                // Still booting (no lava lamp yet): not listed. Read as absent, so a player whose rejoin
                // briefly dropped the flag is kept by the same two-read rule as a short read.
                if (!IsListedOnline(p)) continue;
                freshPlayerIds.Add(p.Id);

                var playerData = ReadOnlinePlayerData(p);

                int existingIdx = -1;
                for (int i = 0; i < connectionData.OnlinePlayers.Count; i++)
                {
                    if (connectionData.OnlinePlayers[i].PlayerId == p.Id) { existingIdx = i; break; }
                }

                if (existingIdx < 0)
                {
                    connectionData.OnlinePlayers.Add(playerData);
                }
                else
                {
                    var existing = connectionData.OnlinePlayers[existingIdx];
                    bool changed =
                        existing.DisplayName       != playerData.DisplayName       ||
                        existing.AvatarId          != playerData.AvatarId          ||
                        existing.PartyMemberCount  != playerData.PartyMemberCount  ||
                        existing.PartyMaxSlots     != playerData.PartyMaxSlots     ||
                        existing.MatchName         != playerData.MatchName         ||
                        existing.PartySessionId    != playerData.PartySessionId;

                    if (changed)
                    {
                        // CosmicShore.Soap's ScriptableList<T> indexer-set silently mutates
                        // without raising any event; RemoveAt + Insert at the same
                        // index fires OnItemRemoved/OnItemAdded so subscribers update.
                        connectionData.OnlinePlayers.RemoveAt(existingIdx);
                        connectionData.OnlinePlayers.Insert(existingIdx, playerData);
                    }
                }
            }

            // Block 5 step 7 (the August presence work's c9c6db1772): a player missing from one read is
            // not gone. A short read is the SDK's stale-index fault, a read landing mid-change, or the
            // converge having just swapped us into a lobby whose roster has not filled; removing on it
            // emptied the online panel and refilled it a tick later. Removal takes
            // AbsenceStrikes.ReadsBeforeRemoval consecutive absent server reads, or one when the lobby's
            // push said the player left.
            for (int i = connectionData.OnlinePlayers.Count - 1; i >= 0; i--)
            {
                string id = connectionData.OnlinePlayers[i].PlayerId;
                if (freshPlayerIds.Contains(id))
                {
                    _onlineAbsences.Seen(id);
                    continue;
                }
                if (_onlineAbsences.Absent(id, _onlineDepartures.Contains(id), serverRead))
                    connectionData.OnlinePlayers.RemoveAt(i);
            }

            // Departed players with outstanding invites - free the slot now.
            if (_inviteService.OutgoingCount == 0) return;

            List<string> departed = null;
            foreach (var targetId in _inviteService.OutgoingTargets)
            {
                if (freshPlayerIds.Contains(targetId)) continue;
                // The same rule, read from the list rather than the strikes (the loop above forgets a
                // player's strikes as it removes them): absent now AND no longer listed means the
                // removal was served. A target never listed at all clears at once, as before.
                if (ContainsOnlinePlayer(targetId)) continue;
                departed ??= new List<string>();
                departed.Add(targetId);
            }
            if (departed != null)
            {
                foreach (var id in departed)
                    _ = ClearOutgoingInviteIfPresentAsync(id, "presence-leave");
            }
        }

        /// <summary>
        /// Whether a presence-lobby player belongs on the ONLINE list: their game is up (READY_KEY). Pure on the
        /// player's properties, so it is tested without a lobby.
        /// </summary>
        internal static bool IsListedOnline(IReadOnlyPlayer p) =>
            p?.Properties != null &&
            p.Properties.TryGetValue(READY_KEY, out var ready) &&
            ready?.Value == "1";

        /// <summary>Makes the next frame run a full server poll + converge (the overlay's "Poll now").</summary>
        public void RequestDiagnosticRefresh() => _scheduler?.FireAfter(0f);

        /// <summary>
        /// A plain-text dump of the presence state for the multiplayer debug overlay
        /// (<c>MultiplayerDebugOverlay</c>): lobby id and converge outcome, each lobby player's ready flag,
        /// listing and absence strikes, pending departures, and the safety-poll timer. Read-only.
        /// </summary>
        public string BuildPresenceDiagnostics()
        {
            var sb  = new System.Text.StringBuilder(512);
            var now = Time.realtimeSinceStartup;
            var lobby = _lobbyService?.ActiveLobby;

            sb.Append("Presence lobby: ").Append(lobby?.Id ?? "(none)");
            if (lobby != null) sb.Append(lobby.IsHost ? "  [host]" : "  [member]").Append("  players=").Append(lobby.Players?.Count ?? 0);
            sb.AppendLine();

            if (_lobbyService is PresenceLobbyService pls && pls.LastConvergeStatus != null)
                sb.Append("Converge: ").Append(pls.LastConvergeStatus)
                  .Append("  lobbies visible=").Append(pls.LastConvergeVisibleLobbies)
                  .Append("  ").Append((now - pls.LastConvergeAtRealtime).ToString("F0")).AppendLine("s ago");
            else
                sb.AppendLine("Converge: (not run yet)");

            if (_scheduler != null)
                sb.Append("Safety poll: ").Append(_scheduler.ElapsedSeconds.ToString("F1")).Append('/')
                  .Append(_scheduler.CurrentIntervalSeconds.ToString("F1")).Append("s  last fired ")
                  .Append(LastSafetyPollAtRealtime > 0 ? (now - LastSafetyPollAtRealtime).ToString("F0") + "s ago" : "never")
                  .Append("  watchers=").Append(PresenceWatchDemand.Holders)
                  .Append(_followUpPollPending ? "  (join follow-up pending)" : "").AppendLine();

            if (lobby?.Players != null)
            {
                sb.AppendLine("Lobby players (ready / listed / strikes):");
                foreach (var p in lobby.Players)
                {
                    string name = p.Properties != null && p.Properties.TryGetValue(DISPLAY_NAME_KEY, out var dn) ? dn?.Value : null;
                    string ready = p.Properties != null && p.Properties.TryGetValue(READY_KEY, out var r) ? r?.Value ?? "-" : "-";
                    sb.Append("  ").Append(name ?? "?").Append(" (").Append(Short(p.Id)).Append(")  ready=").Append(ready)
                      .Append("  listed=").Append(ContainsOnlinePlayer(p.Id) ? "Y" : "N")
                      .Append("  strikes=").Append(_onlineAbsences.StrikesFor(p.Id));
                    if (p.Id == connectionData?.LocalPlayerId) sb.Append("  (me)");
                    sb.AppendLine();
                }
            }

            sb.Append("Online list: ").Append(connectionData?.OnlinePlayers?.Count ?? 0).Append(" rows");
            if (connectionData?.OnlinePlayers != null)
                foreach (var op in connectionData.OnlinePlayers)
                    sb.Append("  ").Append(op.DisplayName).Append(" s=").Append(_onlineAbsences.StrikesFor(op.PlayerId));
            sb.AppendLine();

            sb.Append("Pending departures: ").Append(_onlineDepartures.Count == 0 ? "none" : string.Join(", ", _onlineDepartures)).AppendLine();
            return sb.ToString();

            static string Short(string id) => string.IsNullOrEmpty(id) || id.Length <= 6 ? id : id.Substring(0, 6);
        }

        private bool ContainsOnlinePlayer(string playerId)
        {
            foreach (var p in connectionData.OnlinePlayers)
                if (p.PlayerId == playerId) return true;
            return false;
        }

        private PartyPlayerData ReadOnlinePlayerData(IReadOnlyPlayer p)
        {
            string displayName = "Unknown Pilot";
            int    avatarId    = 0;
            int    partyCount  = 0;
            int    partyMax    = 0;
            string matchName   = string.Empty;

            if (p.Properties.TryGetValue(DISPLAY_NAME_KEY, out var dn) &&
                !string.IsNullOrEmpty(dn.Value))
                displayName = dn.Value;
            if (p.Properties.TryGetValue(AVATAR_ID_KEY, out var av) &&
                int.TryParse(av.Value, out int parsedAv))
                avatarId = parsedAv;
            if (p.Properties.TryGetValue(PARTY_COUNT_KEY, out var pc) &&
                int.TryParse(pc.Value, out int parsedPc))
                partyCount = parsedPc;
            if (p.Properties.TryGetValue(PARTY_MAX_KEY, out var pm) &&
                int.TryParse(pm.Value, out int parsedPm))
                partyMax = parsedPm;
            if (p.Properties.TryGetValue(MATCH_NAME_KEY, out var mn))
                matchName = mn.Value ?? string.Empty;
            string partySessionId = string.Empty;
            if (p.Properties.TryGetValue(PARTY_SESSION_KEY, out var ps))
                partySessionId = ps.Value ?? string.Empty;
            // A session a join on this machine already found dead (its host froze past Relay's limit or quit, and the
            // row outlived it) is offered to nobody here: no Join, Spectate or Rejoin into it (DeadPartySessions).
            partySessionId = DeadPartySessions.Live(partySessionId);

            return new PartyPlayerData(p.Id, displayName, avatarId, partyCount, partyMax, matchName, partySessionId);
        }

        private void ScanPresenceForJoinedPartyMembers()
        {
            if (_lobbyService.ActiveLobby == null || _partySessionService.ActiveSession == null) return;
            if (connectionData.PartyMembers == null) return;

            var joinedPlayerIds = new List<string>();
            var sessionId       = _partySessionService.ActiveSession.Id;

            // Authoritative party membership is the party SESSION's player list,
            // not the presence-lobby property. Build the session-id set once so
            // the presence scan can only ADD a player who is genuinely in the
            // session. Without this cross-check a client that has left the party
            // but whose stale `joined_party` presence property still points at
            // this session would be re-added every refresh tick - fighting
            // PartyMemberService.SyncFromSession (which correctly removes them),
            // producing an endless MemberLeft/MemberJoined flicker on the host.
            // See Docs/PartySystem/BUGS.md B8.
            var sessionPlayerIds = new HashSet<string>();
            foreach (var sp in _partySessionService.ActiveSession.Players)
                if (!string.IsNullOrEmpty(sp.Id))
                    sessionPlayerIds.Add(sp.Id);

            foreach (var p in _lobbyService.ActiveLobby.Players)
            {
                if (p.Id == connectionData.LocalPlayerId) continue;
                if (!p.Properties.TryGetValue(JOINED_PARTY_KEY, out var joinedProp)) continue;
                if (string.IsNullOrEmpty(joinedProp.Value)) continue;
                if (joinedProp.Value != sessionId) continue;

                // Cross-check against the authoritative session. A presence-lobby
                // "I joined your party" claim that the session does not corroborate
                // is stale data (departed client whose clear-property write didn't
                // land) - never trust it over the session. This is the B8 fix.
                if (!sessionPlayerIds.Contains(p.Id)) continue;

                var memberData = _memberService.ReadMemberData(p);
                if (!connectionData.PartyMembers.Contains(memberData))
                {
                    connectionData.PartyMembers.Add(memberData);
                    _eventBus.RaisePartyMemberJoined(memberData);
                    CSDebug.LogVerbose(CSLogChannel.Party,
                        $"[INVITE-SEND] Presence scan detected joined member '{memberData.DisplayName}' ({p.Id})");
                    joinedPlayerIds.Add(p.Id);
                }
            }

            // Fire-and-forget from inside RefreshAsync. NOT marked as holding the mutex: this
            // continuation outlives the refresh, so it waits for the refresh to release the mutex
            // and then writes under it (the refresh does not await it, so there is no deadlock).
            foreach (var joinedId in joinedPlayerIds)
                _ = ClearOutgoingInviteIfPresentAsync(joinedId, "presence-join");
        }

        /// <summary>
        /// Block 5 step 4: the party session pushed a roster change. Sync the members from its Players
        /// (the SDK applied the change before raising it, so no read is needed) and republish our own
        /// party state at once, under the lobby mutex as every member sync runs. Update calls this only
        /// with the mutex free, so the try-acquire succeeds; a mid-transition push is left to the
        /// accept/leave flow that owns the session refs.
        /// </summary>
        private async UniTaskVoid SyncPartyRosterFromPushAsync()
        {
            if (connectionData.IsSpectating) return;
            if (PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning) return;
            if (!await _lobbyMutex.WaitAsync(0)) return;
            try
            {
                UgsRequestTelemetry.Count(UgsRequestCounter.PartyRosterPush);
                await RefreshPartyMembersAsync(readFromServer: false);
                if (_lobbyService.ActiveLobby != null)
                    await PublishPartyStateIfChangedAsync();
            }
            catch (Exception e)
            {
                // The next poll tick syncs again; a push is only ever a faster path.
                CSDebug.LogWarning($"[HostConnectionService] Party roster push sync failed ({e.GetType().Name}): {e.Message}");
            }
            finally
            {
                _lobbyMutex.Release();
            }
        }

        /// <param name="readFromServer">
        /// GET the session first: the safety poll and a leave-driven reconcile do; a push sync does not, the
        /// SDK having applied the change it pushed (Block 5 step 8).
        /// </param>
        private async UniTask RefreshPartyMembersAsync(bool readFromServer, bool bypassGraceGate = false)
        {
            var tickSession = _partySessionService.ActiveSession;
            if (tickSession == null) return;
            if (connectionData.PartyMembers == null) return;

            // Grace period: a freshly-provisioned session can transiently fail
            // RefreshAsync.  Clearing the session here would cause
            // the host to recreate it on the next tick,
            // kicking any joining client.  Bypassed for leave-driven reconcile
            // (ReconcilePartyMembersNow): the goal there is to remove a departed
            // member immediately, not to protect a joining one.
            if (!bypassGraceGate &&
                Time.unscaledTime - _partySessionService.CreatedAtUnscaledTime < SESSION_CREATION_GRACE_PERIOD_SECONDS)
                return;

            // The GET runs on the safety poll and on a reconcile after a leave (Block 5 step 8; B31 had it
            // every 6 s under a 1.5 s tick). Between GETs the roster below syncs from ISession.Players,
            // which the SDK keeps current from its lobby events, and LobbyReadPacer spaces this read from
            // any other.
            bool poll = readFromServer;
            bool serverRead = false;   // Block 5 step 7: only a GET that landed counts toward removing a member
            try
            {
                if (poll)
                {
                    await _partySessionService.RefreshAsync();
                    serverRead = true;
                }
            }
            catch (Exception e)
            {
                // [stale-tick] The session this tick was polling is no longer the
                // active session - AcceptInviteAsync left it and joined the
                // inviter's (or a recovery swapped it) while we were awaiting.
                // Its errors - typically SessionDeleted / NotInLobby from our own
                // deliberate leave - describe the OLD session, not the current
                // one. Falling through to the [definite] branch would
                // ClearSession() the just-joined ref, raise a spurious
                // OnHostConnectionLost (the boot-status panel then shows
                // "Connection lost. Tap retry." over the join splash), and start
                // a solo-session recreation that races the join.
                if (!ReferenceEquals(tickSession, _partySessionService.ActiveSession))
                    return;

                // [transition] Companion to the RefreshAsync outer-catch guard:
                // while PartyInviteController is mid-transition the session refs
                // are owned by the accept/leave flow, so any error landing here
                // is teardown noise. Covers the interleaving the stale-tick check
                // misses - the error lands a beat before ActiveSession is
                // reassigned, so the refs still compare equal.
                if (PartyInviteController.Instance != null && PartyInviteController.Instance.IsTransitioning)
                    return;

                // Error-handling matrix - see Docs/PartySystem/ARCHITECTURE.md. One classifier
                // for every branch: UgsRequestPolicy.Classify.
                var failure = UgsRequestPolicy.Classify(e);
                // [benign] The SDK's stale-index family - the LobbyPatcher
                // ArgumentOutOfRangeException on the WebSocket-delta path and the
                // SessionError.Unknown-wrapped NRE / index errors on the read path. Known
                // harmless SDK noise, self-corrects on the next tick; silence to match.
                // See Docs/PresenceSystem/BUGS.md B1 / B6 + Docs/PartySystem/MPPM_SESSION_LOG.md
                // Session 1 finding #2.
                // Block 5: counted, and NOT a return - the roster below syncs from ISession.Players as
                // the SDK last applied it, which a voided read leaves intact. It used to skip the sync.
                if (failure == UgsFailureClass.Benign)
                    UgsRequestTelemetry.Count(UgsRequestCounter.Benign);

                // [rate-limit] UGS throttled us - back off, keep ActiveSession.
                else if (failure == UgsFailureClass.RateLimited)
                {
                    UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited); // see the presence refresh's catch
                    CSDebug.LogWarning($"[HostConnectionService] Party session refresh rate-limited - backing off ({LobbyReadPacer.DescribeLastSdkActivity()})");
                    _rateLimitBackoffUntil = Time.unscaledTime + refreshIntervalSeconds * 2;
                    return;
                }

                // [definite] Session is gone server-side (404 / SessionNotFound /
                // SessionDeleted / NotInLobby). Retrying forever would leave the UI
                // showing a stale "in party" state. Auto-recover into a fresh solo
                // session so the user is back in a functional menu with no manual
                // action. See HandleDefiniteSessionGoneAsync.
                else if (failure == UgsFailureClass.Gone)
                {
                    CSDebug.LogWarning(
                        $"[HostConnectionService] Party session gone server-side " +
                        $"({e.GetType().Name}): {e.Message} - auto-recovering to solo session.");
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                    HandleDefiniteSessionGoneAsync().Forget();
                    return;
                }

                // [transient] Everything else: log and retry next tick WITHOUT
                // clearing the session. Clearing here cascades into host-vessel
                // despawn via SendInviteAsync → EnsurePartySessionAsync →
                // NetworkTransitionService.ShutdownAsync → NetworkManager.Shutdown.
                // Session lifetime is owned by explicit user paths (LeavePartyAsync,
                // kick, NM shutdown, user-tapped boot-status retry) and the
                // [definite] auto-recovery above - not by background refresh ticks.
                else
                {
                    CSDebug.LogWarning(
                        $"[HostConnectionService] Party session refresh error ({e.GetType().Name}): {e.Message} - keeping session, will retry next tick");
                    CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                    return;
                }
            }

            // Resolve an authoritative local id; if we can't (signed out), skip this
            // reconcile tick rather than risk adding our own session player as a phantom.
            string localId = ResolveLocalPlayerId();
            if (string.IsNullOrEmpty(localId))
                return;

            // The session is read AFTER the refresh's await: a join or leave that started meanwhile has already let it go
            // (belac, 2026-10-30: a NullReferenceException in SyncFromSession 0.1 s after each InParty->JoiningParty).
            // Nothing to reconcile then - the transition owns the roster.
            var session = _partySessionService.ActiveSession;
            if (session == null) return;

            _partySessionService.TakeDepartures(_partyDepartures);
            var joinedPlayerIds = _memberService.SyncFromSession(
                session, localId, _partyDepartures, serverRead);

            foreach (var joinedId in joinedPlayerIds)
                await ClearOutgoingInviteIfPresentAsync(joinedId, "party-join", callerHoldsLobbyMutex: true);   // RefreshPartyMembersAsync always runs under the lobby mutex

            // A new party member appeared in the Relay session.
            // If we're Inviting (sent an invite and they connected), transition to InParty.
            if (joinedPlayerIds.Count > 0 && _stateMachine.CurrentState == PartyState.Inviting)
                _stateMachine.TryTransition(PartyState.InParty);
        }

        /// <summary>
        /// Recovery action for a definite server-side session loss (see
        /// <see cref="UgsFailureClass.Gone"/>). Leaves the dead session
        /// and recreates a fresh solo Relay so the user returns to a functional
        /// menu with no manual action.
        ///
        /// <para>
        /// Re-entrancy guarded: a refresh tick (a push or the safety poll) can fire while recovery
        /// (leave + recreate) takes a couple of seconds, so without the guard a
        /// second definite-gone tick could start an overlapping recovery.
        /// </para>
        ///
        /// <para>
        /// Recovery sequence:
        /// <list type="number">
        ///   <item>Snapshot whether we had remote members (before clearing).</item>
        ///   <item><see cref="PartySessionService.ClearSession"/> - drop the dead
        ///         ref directly. We KNOW the session is gone, so we skip the doomed
        ///         UGS <c>DeleteAsync</c> that <see cref="LeavePartySessionAsync"/>
        ///         would attempt.</item>
        ///   <item><see cref="PartyMemberService.ClearWithEvents"/> - clears member
        ///         slots and raises <c>OnPartyMemberLeft</c> per non-local member so
        ///         party panels update immediately, not on the next sync.</item>
        ///   <item>Raise <c>OnHostConnectionLost</c> - but only if a real party
        ///         dropped; a solo player whose solo session was reaped recovers
        ///         invisibly (no spurious toast).</item>
        ///   <item><see cref="EnsurePartySessionAsync"/> - fresh solo Relay so the
        ///         user is back in a functional menu with no manual action.</item>
        /// </list>
        /// </para>
        /// </summary>
        private async UniTask HandleDefiniteSessionGoneAsync()
        {
            if (_handlingDefiniteSessionGone) return;
            _handlingDefiniteSessionGone = true;
            try
            {
                bool hadRemoteMembers = connectionData.PartyMembers != null &&
                    connectionData.PartyMembers.Any(m => m.PlayerId != connectionData.LocalPlayerId);

                // Known-gone: drop the ref directly (no doomed UGS DeleteAsync).
                _partySessionService.ClearSession();

                // Clear party-member UI slots + raise OnPartyMemberLeft per member.
                _memberService.ClearWithEvents(connectionData.LocalPlayerId);

                // Recreate a fresh solo Relay session the way every other route back to a solo menu does: tear down,
                // reload Menu_Main, then create (PartyInviteController.RecoverFromSessionGoneAsync). Restarting the host
                // IN PLACE left the menu's spawner unable to find the new host Player, so the pilot was never paired
                // and the next match seated them on the wrong domain (Docs/PartySystem/BUGS.md B48). In place is kept
                // only for a scene with no controller to do it.
                var controller = PartyInviteController.Instance;
                if (controller != null)
                {
                    // False: a join or leave is running and makes its own session - nothing to do here.
                    if (!await controller.RecoverFromSessionGoneAsync()) return;
                }
                else
                {
                    await EnsurePartySessionAsync();
                }

                // Only toast when a real party dropped - solo recovery is silent. Raised AFTER the recovery: the
                // Menu_Main reload recreates the scene-bound listeners, and a notice raised before it is dropped
                // (the same reason BounceToSoloMenuAsync shows its toast last).
                if (hadRemoteMembers)
                    _eventBus.RaiseHostConnectionLost();
            }
            finally
            {
                _handlingDefiniteSessionGone = false;
            }
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Outgoing invite serialization & expiry                           ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        /// <summary>
        /// Stages the invite lines AND the party session they name on the local player, for the
        /// caller's one save. Returns the session id advertised.
        /// </summary>
        private string PublishInvitePayloadsToCurrentPlayer()
        {
            string advertised = ResolvePublishedPartySessionId();
            foreach (var kv in InvitePublicationProperties(_inviteService.SerializeAll(), advertised))
                _lobbyService.ActiveLobby.CurrentPlayer.SetProperty(kv.Key,
                    new PlayerProperty(kv.Value, VisibilityPropertyOptions.Public));
            return advertised;
        }

        /// <summary>
        /// What one invite publish writes, in ONE save: the invite lines and the party session they
        /// name (Docs/PartySystem/BUGS.md B29, the Accept case). Publishing the lines alone let a poll
        /// read a fresh invite next to the sender's PREVIOUS <see cref="PARTY_SESSION_KEY"/>, which is
        /// otherwise republished only on the next presence tick. Right after a host drop the sender
        /// has just re-created its session, so the invitee's Accept pre-flight
        /// (<see cref="JoinTargetValidator"/>) compared the new session to the old advertisement and
        /// refused a valid invite as "no longer available" (defect 5 of the five-process runs). Pure,
        /// so it is tested without a lobby.
        /// </summary>
        public static Dictionary<string, string> InvitePublicationProperties(string inviteLines, string advertisedSessionId) => new()
        {
            [INVITE_PAYLOADS_KEY] = inviteLines ?? string.Empty,
            [PARTY_SESSION_KEY]   = advertisedSessionId ?? string.Empty,
        };

        private void ExpireOutgoingInvites()
        {
            // InviteService.RemoveExpired removes entries from the tracker and returns
            // their IDs.  HandleInviteClearedAsync fires the UI event and saves the
            // updated (shorter) composite property to the lobby.
            var expired = _inviteService.RemoveExpired();
            foreach (var id in expired)
                _ = HandleInviteClearedAsync(id, "timeout");
        }

        /// <summary>
        /// Clears an outgoing invite from the tracker, fires the UI-cleared event,
        /// and republishes the composite property to the lobby.
        /// Pass <paramref name="callerHoldsLobbyMutex"/> = true only when the caller awaits this
        /// while itself holding the lobby mutex; everyone else (including fire-and-forget calls
        /// made from inside a refresh) takes the mutex.
        /// </summary>
        private async UniTask ClearOutgoingInviteIfPresentAsync(string playerId, string reason, bool callerHoldsLobbyMutex = false)
        {
            if (_lobbyService.ActiveLobby == null || string.IsNullOrEmpty(playerId)) return;
            if (!_inviteService.Contains(playerId)) return;

            _inviteService.Remove(playerId);
            await HandleInviteClearedAsync(playerId, reason, callerHoldsLobbyMutex);
        }

        /// <summary>
        /// Fires the <see cref="OutgoingInviteCleared"/> event and saves the updated
        /// (post-removal) composite invite property to the lobby.
        ///
        /// Called by both the timeout path (<see cref="ExpireOutgoingInvites"/>, after
        /// <see cref="InviteService.RemoveExpired"/> already removed entries) and the
        /// presence-leave path (<see cref="ClearOutgoingInviteIfPresentAsync"/>, after
        /// <see cref="InviteService.Remove"/>).
        /// </summary>
        /// <param name="callerHoldsLobbyMutex">
        /// True ONLY when the caller itself is awaiting this inside a section that holds the lobby
        /// mutex (it must not re-acquire, the mutex is not re-entrant). Every other caller,
        /// including fire-and-forget calls made from inside a refresh, passes false and waits for
        /// the mutex: the write then cannot interleave with a send or a refresh.
        /// </param>
        private async UniTask HandleInviteClearedAsync(string playerId, string reason, bool callerHoldsLobbyMutex = false)
        {
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[INVITE-SEND] Clearing invite for '{playerId}' (reason: {reason})");
            OutgoingInviteCleared?.Invoke(playerId);

            if (_lobbyService.ActiveLobby == null) return;
            bool needsLock = !callerHoldsLobbyMutex;
            if (needsLock) await _lobbyMutex.WaitAsync();
            try
            {
                PublishInvitePayloadsToCurrentPlayer();
                await _propertyWriter.SaveAsync(_lobbyService.ActiveLobby);
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] HandleInviteCleared error: {e.Message}");
            }
            finally
            {
                if (needsLock) _lobbyMutex.Release();
            }
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Post-join state application                                      ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        /// <summary>
        /// Applies lobby join side-effects to <see cref="connectionData"/> and raises SOAP events.
        /// Called after <see cref="IPresenceLobbyService.JoinOrCreateAsync"/> succeeds - both from
        /// the initial <see cref="EnsureInitializedAsync"/> path and from the reconnect path in
        /// <see cref="RefreshAsync"/>.
        /// </summary>
        /// <remarks>
        /// Safe to call when <see cref="IPresenceLobbyService.ActiveLobby"/> is null (returns
        /// immediately); callers need not null-check before calling.
        /// </remarks>
        private void ApplyPostLobbyJoinState()
        {
            var lobby = _lobbyService.ActiveLobby;
            if (lobby == null) return;

            connectionData.IsConnected         = true;
            connectionData.IsPresenceLobbyHost = lobby.IsHost;

            // Block 5 step 3 (RC-8, the August presence work's 8a14679585): a background presence rejoin
            // (the refresh watchdog's, the backoff retry's, a converge migration) used to clear the
            // whole party roster here while the party session, NetworkManager and the members were all
            // still alive - ScriptableList.Clear raises no per-item OnItemRemoved, so the arcade lobby
            // blanked its slots. Clear only with no live session; on the first join there is none yet,
            // so boot is unchanged. SeedLocalPlayer is idempotent, so not clearing adds no second row.
            _memberService.SeedLocalPlayer(clearFirst: _partySessionService.ActiveSession == null);

            // Block 5 step 8: the first safety poll comes soon after a join, not a whole interval later.
            // The join raises no push for the players already in the lobby, and a simultaneous-create
            // split heals in that tick's converge.
            _scheduler.FireAfter(LobbyRefreshScheduler.FIRST_POLL_AFTER_JOIN_SECONDS);
            _followUpPollPending = true;
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[HostConnectionService] In presence lobby {lobby.Id} (host={lobby.IsHost}, players={lobby.Players?.Count ?? 0}); " +
                $"converge at +{LobbyRefreshScheduler.FIRST_POLL_AFTER_JOIN_SECONDS}s and " +
                $"+{LobbyRefreshScheduler.FIRST_POLL_AFTER_JOIN_SECONDS + LobbyRefreshScheduler.FOLLOW_UP_POLL_AFTER_JOIN_SECONDS}s.");

            _eventBus.RaiseHostConnectionEstablished();
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Property publishing                                              ║
        // ║  Delegates to _propertyWriter (LobbyPropertyWriter, Phase 3).    ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        private async UniTaskVoid PublishJoinedPartyAsync(string partySessionId)
        {
            if (string.IsNullOrEmpty(partySessionId)) return;
            var lobby = _lobbyService.ActiveLobby;
            if (lobby == null) return;
            await _propertyWriter.WriteAsync(
                lobby,
                () => lobby.CurrentPlayer.SetProperty(JOINED_PARTY_KEY,
                    new PlayerProperty(partySessionId, VisibilityPropertyOptions.Public)),
                "PublishJoinedParty");
        }

        /// <summary>
        /// Clears our own <c>joined_party</c> presence property (sets it empty) - called when
        /// departing a party: by the deliberate <see cref="LeavePartyAsync"/> (awaited, bounded)
        /// and by host-loss recovery (<c>PartyInviteController.HandleHostLossAsync</c>,
        /// fire-and-forget). Hygiene so no future host sees a dangling "I'm in your party"
        /// claim; B8 fix 1 already makes a stale value inert, so it is best-effort. The presence
        /// lobby is independent of the party session / NM, so this write still lands during a
        /// host-loss teardown. <see cref="LobbyPropertyWriter.WriteAsync"/> swallows its own
        /// exceptions (can only be slow, never throw).
        /// </summary>
        public async UniTask ClearJoinedPartyAsync()
        {
            var lobby = _lobbyService.ActiveLobby;
            if (lobby == null) return;
            await _propertyWriter.WriteAsync(
                lobby,
                () => lobby.CurrentPlayer.SetProperty(JOINED_PARTY_KEY,
                    new PlayerProperty(string.Empty, VisibilityPropertyOptions.Public)),
                "ClearJoinedParty");
        }

        /// <summary>
        /// Whether this player's name or avatar in <paramref name="lobby"/> differs from what it should show now (a
        /// lobby we cannot read counts as different, so it is republished as before).
        /// </summary>
        private bool IdentityDiffersFromLobby(ISession lobby)
        {
            var props = lobby?.CurrentPlayer?.Properties;
            if (props == null) return true;
            props.TryGetValue(DISPLAY_NAME_KEY, out var shownName);
            props.TryGetValue(AVATAR_ID_KEY, out var shownAvatar);
            return IdentityDiffers(shownName?.Value, shownAvatar?.Value,
                connectionData.LocalDisplayName, connectionData.LocalAvatarId);
        }

        /// <summary>
        /// The rule behind <see cref="IdentityDiffersFromLobby"/>: the shown name against the local one (an empty local
        /// name shows as "Pilot", as the join writes it) and the shown avatar id against the local one.
        /// </summary>
        internal static bool IdentityDiffers(string shownName, string shownAvatar, string localName, int localAvatar)
        {
            string expectedName = string.IsNullOrEmpty(localName) ? "Pilot" : localName;
            return shownName != expectedName || shownAvatar != localAvatar.ToString();
        }

        private async UniTaskVoid RepublishLocalIdentityAsync()
        {
            var lobby = _lobbyService.ActiveLobby;
            if (lobby == null) return;

            string name   = connectionData.LocalDisplayName ?? "Pilot";
            int    avatar = connectionData.LocalAvatarId;

            await _propertyWriter.WriteAsync(
                lobby,
                () =>
                {
                    lobby.CurrentPlayer.SetProperty(DISPLAY_NAME_KEY,
                        new PlayerProperty(name, VisibilityPropertyOptions.Public));
                    lobby.CurrentPlayer.SetProperty(AVATAR_ID_KEY,
                        new PlayerProperty(avatar.ToString(),
                            VisibilityPropertyOptions.Public));
                },
                "RepublishLocalIdentity");

            // Deliberately do NOT mark _publishedDisplayName/_publishedAvatarId
            // here: WriteAsync swallows terminal save failures (logs + returns),
            // so success can't be observed from this side. Only the per-tick
            // reconciler (PublishPartyStateIfChangedAsync) updates the trackers,
            // inside its own success-gated try - worst case the tick re-saves
            // the same values once after a successful push, which is cheap and
            // keeps the "rename always reaches the lobby" guarantee honest.
        }

        internal async UniTaskVoid PublishPresenceImmediateAsync()
        {
            if (_lobbyService.ActiveLobby == null) return;

            await _lobbyMutex.WaitAsync();
            try
            {
                await PublishPartyStateIfChangedAsync();
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] PublishPresenceImmediate error: {e.Message}");
            }
            finally
            {
                _lobbyMutex.Release();
            }
        }

        private async UniTask PublishPartyStateIfChangedAsync()
        {
            var lobby = _lobbyService.ActiveLobby;
            if (lobby == null) return;

            int    currentCount  = DroppedPartySession.AdvertisedCount(_partySessionService?.ActiveSession?.Id, connectionData.PartyMembers != null ? connectionData.PartyMembers.Count : 0); // B58
            string currentMatch  = ResolveCurrentMatchName();
            string currentName   = connectionData.LocalDisplayName ?? "Pilot";
            int    currentAvatar = connectionData.LocalAvatarId;
            string currentSession = ResolvePublishedPartySessionId();
            bool   currentReady   = LavaLampPresence.IsShown;

            if (currentCount   == _publishedPartyCount &&
                currentMatch   == _publishedMatchName &&
                currentName    == _publishedDisplayName &&
                currentAvatar  == _publishedAvatarId &&
                currentSession == _publishedPartySessionId &&
                currentReady   == _publishedReady) return;

            try
            {
                lobby.CurrentPlayer.SetProperty(PARTY_COUNT_KEY,
                    new PlayerProperty(currentCount.ToString(), VisibilityPropertyOptions.Public));
                // The party size - 4, the only size since B25 (the session is created with
                // exactly that many seats, so the published max and the real one cannot disagree).
                lobby.CurrentPlayer.SetProperty(PARTY_MAX_KEY,
                    new PlayerProperty(connectionData.MaxPartySlots.ToString(), VisibilityPropertyOptions.Public));
                lobby.CurrentPlayer.SetProperty(MATCH_NAME_KEY,
                    new PlayerProperty(currentMatch ?? string.Empty, VisibilityPropertyOptions.Public));
                // Identity reconciliation: rides the same single save so a rename
                // missed by the event push is guaranteed out within one tick.
                lobby.CurrentPlayer.SetProperty(DISPLAY_NAME_KEY,
                    new PlayerProperty(currentName, VisibilityPropertyOptions.Public));
                lobby.CurrentPlayer.SetProperty(AVATAR_ID_KEY,
                    new PlayerProperty(currentAvatar.ToString(), VisibilityPropertyOptions.Public));
                // The joinable/spectatable session id - see PARTY_SESSION_KEY.
                lobby.CurrentPlayer.SetProperty(PARTY_SESSION_KEY,
                    new PlayerProperty(currentSession ?? string.Empty, VisibilityPropertyOptions.Public));
                // Listed online from here on - see READY_KEY.
                lobby.CurrentPlayer.SetProperty(READY_KEY,
                    new PlayerProperty(currentReady ? "1" : string.Empty, VisibilityPropertyOptions.Public));

                await _propertyWriter.SaveAsync(lobby);
                _publishedPartyCount     = currentCount;
                _publishedMatchName      = currentMatch;
                _publishedDisplayName    = currentName;
                _publishedAvatarId       = currentAvatar;
                _publishedPartySessionId = currentSession;
                _publishedReady          = currentReady;
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[HostConnectionService] PublishPartyState error: {e.Message}");
            }
        }

        private string ResolveCurrentMatchName()
        {
            if (_gameData == null) return string.Empty;
            if (IsOnMenuScene()) return string.Empty;
            if (!_gameData.IsMultiplayerMode) return string.Empty;
            return _gameData.GameMode.ToString();
        }

        /// <summary>
        /// The session id this player ADVERTISES for a direct join / spectate (see
        /// <see cref="PARTY_SESSION_KEY"/>). Empty while spectating, offline, or with no live
        /// session - an empty value is what disables the row's Join/Spectate button on every
        /// other machine, so this is the one place that decision is made.
        /// </summary>
        private string ResolvePublishedPartySessionId()
        {
            if (connectionData == null || connectionData.IsSpectating) return string.Empty;
            if (_gameData != null && _gameData.IsOfflineSession) return string.Empty;
            return DroppedPartySession.Advertised(_partySessionService?.ActiveSession?.Id); // B58: none while bounced
        }

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Identity sync (cloud profile + auth fallback chain)              ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        private async UniTask WaitForProfileInitAsync(int timeoutMs)
        {
            if (playerDataService == null || playerDataService.IsInitialized) return;

            // Event-driven: subscribe to OnProfileChanged and complete the TCS the
            // first time the event fires with IsInitialized == true. PlayerDataService
            // flips IsInitialized = true IMMEDIATELY before raising OnProfileChanged
            // (see PlayerDataService.HandleDataServiceReady), so this is race-free.
            // Timeout via linked CTS - no polling.
            using var cts = new CancellationTokenSource(timeoutMs);
            var tcs = new UniTaskCompletionSource();

            void OnProfileChanged(PlayerProfileData _)
            {
                if (playerDataService.IsInitialized)
                    tcs.TrySetResult();
            }

            playerDataService.OnProfileChanged += OnProfileChanged;
            try
            {
                // Re-check inside the subscribe window: the profile may have
                // resolved between the early-return check and the subscription.
                if (playerDataService.IsInitialized) return;

                await tcs.Task.AttachExternalCancellation(cts.Token);
            }
            catch (OperationCanceledException)
            {
                // The timeout comes from `cts`'s timer thread and AttachExternalCancellation does
                // not marshal, so this catch - and the caller's SyncLocalIdentity / lobby join
                // after it - would otherwise run off the main thread (BH-1.3).
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                CSDebug.LogWarning(
                    $"[HostConnectionService] PlayerDataService.IsInitialized still false after {timeoutMs}ms - " +
                    "proceeding with local default identity; profile-change republish will correct it.");
            }
            finally
            {
                playerDataService.OnProfileChanged -= OnProfileChanged;
            }
        }

        private void SyncLocalIdentity()
        {
            connectionData.LocalPlayerId = AuthData.PlayerId;

            if (playerDataService?.CurrentProfile != null)
            {
                connectionData.LocalDisplayName = playerDataService.CurrentProfile.Identity.DisplayName;
                connectionData.LocalAvatarId    = playerDataService.CurrentProfile.Identity.AvatarId;
            }

            // Fallback chain so LocalDisplayName is NEVER empty when used to
            // construct invite payloads or presence properties.
            if (string.IsNullOrEmpty(connectionData.LocalDisplayName))
            {
                try
                {
                    var ugsName = Unity.Services.Authentication.AuthenticationService.Instance?.PlayerName;
                    if (!string.IsNullOrEmpty(ugsName))
                    {
                        int hashIndex = ugsName.LastIndexOf('#');
                        connectionData.LocalDisplayName = hashIndex > 0
                            ? ugsName.Substring(0, hashIndex)
                            : ugsName;
                    }
                }
                catch { /* Authentication may not be initialized */ }
            }

            if (string.IsNullOrEmpty(connectionData.LocalDisplayName))
                connectionData.LocalDisplayName = "Pilot";
        }

        /// <summary>
        /// Authoritative local player id for party-member self-identification.
        /// <see cref="HostConnectionDataSO.LocalPlayerId"/> can be transiently empty
        /// (ResetRuntimeData on a sign-out, followed by a re-init that early-returned
        /// at the IsInPresenceLobby/_joining guard before SyncLocalIdentity re-ran).
        /// <c>AuthenticationService.Instance.PlayerId</c> is the same id UGS stamps on
        /// session players, so recovering from it keeps the self-skip correct and stops
        /// the local player being re-added to the member list as an "Unknown Pilot".
        /// Returns empty only when genuinely signed out - callers must skip syncing then.
        /// </summary>
        private string ResolveLocalPlayerId()
        {
            if (!string.IsNullOrEmpty(connectionData.LocalPlayerId))
                return connectionData.LocalPlayerId;

            var auth = Unity.Services.Authentication.AuthenticationService.Instance;
            if (auth != null && auth.IsSignedIn && !string.IsNullOrEmpty(auth.PlayerId))
            {
                SyncLocalIdentity();
                return connectionData.LocalPlayerId;
            }

            return string.Empty;
        }

        private void SubscribeToProfileChanges()
        {
            if (_profileSubscribed || playerDataService == null) return;
            playerDataService.OnProfileChanged += HandleProfileChanged;
            _profileSubscribed = true;
        }

        private void UnsubscribeFromProfileChanges()
        {
            if (!_profileSubscribed || playerDataService == null) return;
            playerDataService.OnProfileChanged -= HandleProfileChanged;
            _profileSubscribed = false;
        }

        private void HandleProfileChanged(PlayerProfileData profile)
        {
            if (profile == null) return;
            SyncLocalIdentity();
            // Presence lobby - push only a real rename or avatar change: this fires on every crystal and spend, and one
            // save each flooded UGS into 429s (B56). The per-tick reconciler is the fallback if a save fails.
            if (IdentityDiffersFromLobby(_lobbyService.ActiveLobby)) RepublishLocalIdentityAsync().Forget();
            // Party session player record (party slot names on every peer); PartySessionService skips a repeat.
            _partySessionService.UpdateLocalPlayerPropertiesAsync(
                connectionData.LocalDisplayName, connectionData.LocalAvatarId).Forget();
            // Own row in the local PartyMembers list (slot UI repaints via the
            // list's item events; remote peers pick the rename up from the
            // session player record via SyncFromSession's identity refresh).
            RefreshLocalPartyMemberEntry();
        }

        /// <summary>
        /// Replaces the local player's own entry in <see cref="HostConnectionDataSO.PartyMembers"/>
        /// after a profile change. The entry was seeded as a snapshot
        /// (<see cref="PartyMemberService.SeedLocalPlayer"/>), so a rename would
        /// otherwise leave the local party slot showing the stale name.
        /// RemoveAt + Insert (not indexer-set) so the list's item events fire and
        /// the slot UI repaints; the SOAP member-joined/left events are NOT raised
        /// - this is an identity refresh, not a membership change.
        /// </summary>
        private void RefreshLocalPartyMemberEntry()
        {
            var members = connectionData.PartyMembers;
            if (members == null) return;

            for (int i = 0; i < members.Count; i++)
            {
                if (members[i].PlayerId != connectionData.LocalPlayerId) continue;

                var updated = connectionData.LocalPlayerData;
                if (members[i].DisplayName != updated.DisplayName ||
                    members[i].AvatarId    != updated.AvatarId)
                {
                    members.RemoveAt(i);
                    members.Insert(i, updated);
                }
                return;
            }
        }

        private void SubscribeToPartySessionEvents()
        {
            if (_partyLeaveSubscribed || _partySessionService == null) return;
            _partySessionService.PlayerLeaving += OnPartySessionPlayerLeaving;
            _partyLeaveSubscribed = true;
        }

        private void UnsubscribeFromPartySessionEvents()
        {
            if (!_partyLeaveSubscribed || _partySessionService == null) return;
            _partySessionService.PlayerLeaving -= OnPartySessionPlayerLeaving;
            _partyLeaveSubscribed = false;
        }

        /// <summary>
        /// A player left the host's party session.  Clear any outgoing invite still
        /// aimed at them and reconcile the roster immediately so the departed/bounced
        /// member's slot clears without waiting for the poll.  Host-only: only the
        /// host owns the authoritative roster and outgoing invites; non-host clients
        /// keep getting reconciled by the periodic poll.  Runs on the main thread
        /// (UGS session callbacks are already marshaled).
        /// </summary>
        private void OnPartySessionPlayerLeaving(string playerId)
        {
            if (string.IsNullOrEmpty(playerId)) return;
            if (!connectionData.IsPartyHost) return;
            _ = ClearOutgoingInviteIfPresentAsync(playerId, "party-leave");
            ReconcilePartyMembersNow();
        }

        // ── Fair play (phase B): a host checks each guest belongs in its pool ─────────────────────────────────
        // A guest shows its pool pass to the party (PartySessionService, a member-only property). The host asks the
        // server about that pass (FairPlayTrust.VerifyGuestAsync) and removes a guest the server places in another
        // pool, so a modified client that joined the shore lobby from the Undertow cannot sit in a shore party. Nothing
        // here while the trust gate is off.

        private bool _fairPlayGuardSubscribed;

        private void SubscribeToFairPlayGuard()
        {
            if (_fairPlayGuardSubscribed || !CosmicShore.Core.FairPlayTrustGate.IsActive) return;
            connectionData.OnPartyMemberJoined.OnRaised += HandleMemberJoinedFairPlay;
            _fairPlayGuardSubscribed = true;
        }

        private void UnsubscribeFromFairPlayGuard()
        {
            if (!_fairPlayGuardSubscribed) return;
            connectionData.OnPartyMemberJoined.OnRaised -= HandleMemberJoinedFairPlay;
            _fairPlayGuardSubscribed = false;
        }

        private void HandleMemberJoinedFairPlay(PartyPlayerData member) =>
            CheckJoinedMemberPoolAsync(member.PlayerId).Forget();

        private async UniTaskVoid CheckJoinedMemberPoolAsync(string playerId)
        {
            if (!connectionData.IsPartyHost || string.IsNullOrEmpty(playerId) || playerId == connectionData.LocalPlayerId) return;
            var session = _partySessionService.ActiveSession;
            if (session == null) return;

            string pass = null;
            foreach (var p in session.Players)
                if (p.Id == playerId && p.Properties != null &&
                    p.Properties.TryGetValue(CosmicShore.Core.FairPlayTrust.PassPropertyKey, out var prop))
                    pass = prop.Value;

            var check = await CosmicShore.Core.FairPlayTrust.VerifyGuestAsync(playerId, pass);
            bool remove = check == CosmicShore.Core.FairPlayTrust.GuestCheck.OtherPool ||
                          (check == CosmicShore.Core.FairPlayTrust.GuestCheck.Unverified &&
                           CosmicShore.Core.FairPlayTrustGate.RemoveUnverifiedGuests);
            CSDebug.LogVerbose(CSLogChannel.Party, $"[FairPlay] Guest {playerId} pool check: {check}{(remove ? " - removing" : "")}.");
            if (remove && connectionData.IsPartyHost)
                await KickPartyMemberAsync(playerId);
        }

        private void SubscribeToGameLaunch()
        {
            if (_gameLaunchSubscribed || _gameData == null || _gameData.OnLaunchGame == null) return;
            _gameData.OnLaunchGame.OnRaised += HandleGameLaunch;
            _gameLaunchSubscribed = true;
        }

        private void UnsubscribeFromGameLaunch()
        {
            if (!_gameLaunchSubscribed || _gameData == null || _gameData.OnLaunchGame == null) return;
            _gameData.OnLaunchGame.OnRaised -= HandleGameLaunch;
            _gameLaunchSubscribed = false;
        }

        private void HandleGameLaunch() => PublishPresenceImmediateAsync().Forget();

        /// <summary>The lava lamp is up: publish READY_KEY now so the other players list us at once.</summary>
        private void HandleLavaLampShown() => PublishPresenceImmediateAsync().Forget();

        /// <summary>
        /// Block 5 step 6: republish when the party roster moves. Subscribed once; the list is a project
        /// asset that outlives this service, so OnDestroy unsubscribes (a leaked handler would fire on a
        /// destroyed component for the rest of the session).
        /// </summary>
        private void SubscribeToRosterChanges()
        {
            if (_rosterList != null || connectionData == null || connectionData.PartyMembers == null) return;
            _rosterList = connectionData.PartyMembers;
            _rosterList.OnItemCountChanged += MarkRosterMoved;
            _rosterList.OnCleared          += MarkRosterMoved;
        }

        private void UnsubscribeFromRosterChanges()
        {
            if (_rosterList == null) return;
            _rosterList.OnItemCountChanged -= MarkRosterMoved;
            _rosterList.OnCleared          -= MarkRosterMoved;
            _rosterList = null;
        }

        private void MarkRosterMoved() => _rosterMovedSincePublish = true;

        // ╔═══════════════════════════════════════════════════════════════════╗
        // ║  Helpers                                                          ║
        // ╚═══════════════════════════════════════════════════════════════════╝

        private bool IsAuthSignedInAndHasId()
        {
            if (AuthData == null) return false;

            bool signedIn =
                AuthData.IsSignedIn ||
                AuthData.State == AuthenticationData.AuthState.SignedIn;
            return signedIn && !string.IsNullOrEmpty(AuthData.PlayerId);
        }

        private static bool IsOnMenuScene()
        {
            var sceneName = SceneManager.GetActiveScene().name;
            return sceneName == "Menu_Main" || sceneName == "Authentication";
        }
    }
}
