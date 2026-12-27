using System;
using Cysharp.Threading.Tasks;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using Unity.Services.Friends.Models;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// MonoBehaviour bridge that initializes the <see cref="FriendsServiceFacade"/>
    /// after authentication and sets presence when entering/leaving the menu.
    ///
    /// <para>
    /// Initialization is event-driven: the inspector-wired SOAP EventListenerNoParam
    /// on <c>AuthenticationData.OnSignedIn</c> calls <see cref="HandleSignedInEvent"/>.
    /// <c>Start()</c> additionally bootstraps immediately if auth already completed
    /// before this MonoBehaviour loaded (e.g. after a scene reload).
    /// </para>
    ///
    /// Place on the same persistent GameObject as <see cref="HostConnectionService"/>.
    /// Lifetime: DontDestroyOnLoad MonoBehaviour.
    /// Thread-safety: main-thread only.
    /// </summary>
    public class FriendsInitializer : MonoBehaviour
    {
        [Header("Auth (Source of Truth)")]
        [SerializeField] private AuthenticationDataVariable authenticationDataVariable;
        private AuthenticationData AuthData => authenticationDataVariable.Value;

        [Header("SOAP Data")]
        [SerializeField] private FriendsDataSO friendsData;

        /// <summary>The friends list this initializer fills (read by the multiplayer debug overlay).</summary>
        public FriendsDataSO FriendsData => friendsData;

        [Tooltip("Party/lobby data container. If assigned, presence is updated to 'In Party' " +
                 "when members join and back to 'In Menu' when the party empties.")]
        [SerializeField] private HostConnectionDataSO hostConnectionData;

        [Inject] private FriendsServiceFacade friendsService;

        // Assigned in Start() - HostConnectionService is on the same persistent GO
        // and sets its Instance in Awake(), which runs before Start().
        private IPartyStateQuery _partyQuery;

        private bool _initialized;
        private bool _partySubscriptionsWired;

        // ─────────────────────────────────────────────────────────────────────
        // Unity Lifecycle
        // ─────────────────────────────────────────────────────────────────────

        void Awake()
        {
            // Offline must go out while the app is still alive to send it: OnDestroy alone runs during
            // teardown, where the await rarely completes, so a friend who quit kept reading "online".
            ApplicationLifecycleManager.OnAppQuitRequested += HandleAppQuitRequested;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.playModeStateChanged += HandlePlayModeStateChanged;
#endif
        }

#if UNITY_EDITOR
        // Stopping Play never raises Application.wantsToQuit, so the quit hook above never runs there.
        void HandlePlayModeStateChanged(UnityEditor.PlayModeStateChange state)
        {
            if (state == UnityEditor.PlayModeStateChange.ExitingPlayMode) SetPresenceOffline();
        }
#endif

        UniTask HandleAppQuitRequested()
        {
            if (friendsService == null || !friendsService.IsInitialized || _offlineSent) return UniTask.CompletedTask;
            _offlineSent = true;
            CSDebug.LogVerbose(CSLogChannel.Party, "[FriendsInitializer] Quit: setting UGS Friends availability Offline.");
            return friendsService.SetAvailabilityAsync(Availability.Offline);
        }

        private bool _offlineSent;

        void Start()
        {
            // HostConnectionService.Awake() sets Instance before any Start() runs.
            _partyQuery = HostConnectionService.Instance;

            UnityEngine.SceneManagement.SceneManager.sceneLoaded += HandleSceneLoaded;

            // Wire party SOAP subscriptions immediately - hostConnectionData is
            // available from the inspector-serialized field.
            WirePartySubscriptions();

            // UGS auth completes asynchronously AFTER Start in the normal flow, so
            // OnSignedIn is the primary trigger - subscribe in code (same pattern as
            // MultiplayerSetup). There is no inspector EventListenerNoParam for this
            // handler. The immediate call covers the already-signed-in case;
            // HandleSignedInEvent is idempotent (guarded by _initialized).
            if (authenticationDataVariable != null)
            {
                authenticationDataVariable.Value.OnSignedIn.OnRaised += HandleSignedInEvent;
                // Sign-out had no listener anywhere (no inspector wiring, no code). When the session
                // expired (a 31-minute editor freeze on 2026-12-24, E-cbee731a01 / E-d8dcb12dd5) the
                // Friends SDK cleaned itself up on the emptied access token while this component and
                // the facade still read "initialized": every presence push and refresh then threw
                // "Friends Service is not initialized", and the next sign-in was refused by the
                // _initialized guard, so friends stayed dead until the game restarted.
                authenticationDataVariable.Value.OnSignedOut.OnRaised += HandleSignedOutEvent;
            }
            if (IsAuthSignedIn())
                HandleSignedInEvent();
        }

        void OnDestroy()
        {
            if (authenticationDataVariable != null)
            {
                authenticationDataVariable.Value.OnSignedIn.OnRaised -= HandleSignedInEvent;
                authenticationDataVariable.Value.OnSignedOut.OnRaised -= HandleSignedOutEvent;
            }
            UnityEngine.SceneManagement.SceneManager.sceneLoaded -= HandleSceneLoaded;
            UnwirePartySubscriptions();
            ApplicationLifecycleManager.OnAppQuitRequested -= HandleAppQuitRequested;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.playModeStateChanged -= HandlePlayModeStateChanged;
#endif
            SetPresenceOffline();
        }

        /// <summary>
        /// The scene IS the activity. SetPresenceInGame / SetPresenceInMenu existed with no
        /// caller outside the tests, so a friend's UGS presence read "In Menu" for the whole of
        /// every match. Driven off the scene load rather than the launch event so the match's
        /// scene name is real by the time it is published.
        /// </summary>
        void HandleSceneLoaded(UnityEngine.SceneManagement.Scene scene, UnityEngine.SceneManagement.LoadSceneMode mode)
        {
            if (scene.name == "Bootstrap" || scene.name == "Authentication") return;

            if (scene.name == "Menu_Main")
            {
                if (hostConnectionData != null && hostConnectionData.RemotePartyMemberCount > 0)
                    SetPresenceInParty();
                else
                    SetPresenceInMenu();
                return;
            }

            SetPresenceInGame(scene.name, string.Empty);
        }

        void WirePartySubscriptions()
        {
            if (_partySubscriptionsWired || hostConnectionData == null) return;
            _partySubscriptionsWired = true;

            if (hostConnectionData.OnPartyMemberJoined != null)
                hostConnectionData.OnPartyMemberJoined.OnRaised += HandlePartyMemberJoined;
            if (hostConnectionData.OnPartyMemberLeft != null)
                hostConnectionData.OnPartyMemberLeft.OnRaised += HandlePartyMemberLeft;
        }

        void UnwirePartySubscriptions()
        {
            if (!_partySubscriptionsWired || hostConnectionData == null) return;
            _partySubscriptionsWired = false;

            if (hostConnectionData.OnPartyMemberJoined != null)
                hostConnectionData.OnPartyMemberJoined.OnRaised -= HandlePartyMemberJoined;
            if (hostConnectionData.OnPartyMemberLeft != null)
                hostConnectionData.OnPartyMemberLeft.OnRaised -= HandlePartyMemberLeft;
        }

        void HandlePartyMemberJoined(PartyPlayerData _) => SetPresenceInParty();

        void HandlePartyMemberLeft(PartyPlayerData _)
        {
            // Once the last remote member leaves, return to solo "In Menu" presence.
            if (hostConnectionData != null && hostConnectionData.RemotePartyMemberCount == 0)
                SetPresenceInMenu();
        }

        // ─────────────────────────────────────────────────────────────────────
        // Public: Auth hooks (wire via SOAP EventListenerNoParam in inspector)
        // ─────────────────────────────────────────────────────────────────────

        public async void HandleSignedInEvent()
        {
            if (_initialized) return;
            if (!IsAuthSignedIn()) return;

            await InitializeFriendsAsync();
        }

        public void HandleSignedOutEvent()
        {
            _initialized = false;
            friendsService?.HandleSignedOut();
        }

        // ─────────────────────────────────────────────────────────────────────
        // Public: Presence helpers for scene transitions
        // ─────────────────────────────────────────────────────────────────────

        public async void SetPresenceInMenu()
        {
            if (friendsService == null || !friendsService.IsInitialized) return;

            await friendsService.SetPresenceAsync(
                Availability.Online,
                new FriendPresenceActivity("In Menu", "Menu_Main"));
        }

        /// <summary>
        /// Sets presence to "In Party" so friends see when this player joins or creates
        /// a party lobby. Called by <see cref="PartyInviteController"/> after the local
        /// player successfully joins/creates a party session.
        /// </summary>
        public async void SetPresenceInParty()
        {
            if (friendsService == null || !friendsService.IsInitialized) return;

            var partySessionId = _partyQuery?.ActivePartySessionId ?? "";
            int memberCount = hostConnectionData != null && hostConnectionData.PartyMembers != null
                ? hostConnectionData.PartyMembers.Count : 0;
            // The party size (4) - the one size since B25, so what players see is what the session holds.
            int maxSlots = hostConnectionData != null ? hostConnectionData.MaxPartySlots : 0;

            await friendsService.SetPresenceAsync(
                Availability.Online,
                new FriendPresenceActivity(
                    "In Party",
                    "Menu_Main",
                    "",
                    partySessionId,
                    memberCount,
                    maxSlots));
        }

        public async void SetPresenceInGame(string sceneName, string vesselClass, string matchName = "")
        {
            if (friendsService == null || !friendsService.IsInitialized) return;

            var partySessionId = _partyQuery?.ActivePartySessionId ?? "";
            int memberCount = hostConnectionData != null && hostConnectionData.PartyMembers != null
                ? hostConnectionData.PartyMembers.Count : 0;
            // The party size (4) - the one size since B25, so what players see is what the session holds.
            int maxSlots = hostConnectionData != null ? hostConnectionData.MaxPartySlots : 0;

            await friendsService.SetPresenceAsync(
                Availability.Busy,
                new FriendPresenceActivity(
                    "In Game",
                    sceneName,
                    vesselClass,
                    partySessionId,
                    memberCount,
                    maxSlots,
                    matchName));
        }

        public async void SetPresenceOffline()
        {
            if (friendsService == null || !friendsService.IsInitialized || _offlineSent) return;
            _offlineSent = true;

            try
            {
                await friendsService.SetAvailabilityAsync(Availability.Offline);
            }
            catch (Exception)
            {
                // Suppress errors during shutdown
            }
        }

        // ─────────────────────────────────────────────────────────────────────
        // Internal
        // ─────────────────────────────────────────────────────────────────────

        private async UniTask InitializeFriendsAsync()
        {
            if (_initialized || friendsService == null) return;

            try
            {
                await friendsService.InitializeAsync();

                // FriendsServiceFacade.InitializeAsync swallows its own failures (it logs and
                // returns), so reaching here is not proof the service is up. Latching
                // _initialized anyway made the guard at the top of this method and in
                // HandleSignedInEvent refuse every retry for the rest of the session (BH-1.5).
                _initialized = friendsService.IsInitialized;
                if (!_initialized)
                {
                    CSDebug.LogWarning("[FriendsInitializer] Friends service did not come up; will retry on the next sign-in event.");
                    return;
                }

                // Set initial presence to "In Menu"
                await friendsService.SetPresenceAsync(
                    Availability.Online,
                    new FriendPresenceActivity("In Menu", "Menu_Main"));

                CSDebug.LogVerbose(CSLogChannel.Party, "[FriendsInitializer] Friends service initialized and presence set.");
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[FriendsInitializer] Init failed: {e.Message}");
            }
        }

        private bool IsAuthSignedIn()
        {
            if (AuthData == null) return false;
            return AuthData.IsSignedIn ||
                   AuthData.State == AuthenticationData.AuthState.SignedIn;
        }
    }
}
