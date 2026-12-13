using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using CosmicShore.Soap;
using Reflex.Attributes;
using TMPro;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.Serialization;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    public partial class ArcadeGameConfigureModal : ModalWindowManager
    {
        // TEMP for legacy systems (e.g. WeeklyChallengeSystem)
        public static ArcadeGameConfigureModal Instance { get; private set; }

        [Header("Config State")]
        [SerializeField] private ArcadeGameConfigSO  config;
        [SerializeField] private ScriptableEventNoParam startGameRequestedEvent;

        [Header("Shared Game Data")]
        [Inject] private GameDataSO gameData;

        [Header("Host / Party Data")]
        [Inject] private HostConnectionDataSO hostConnectionData;
        [Inject] private UGSDataService ugsData;

        [Header("External Views")]
        [SerializeField] private ArcadeExploreView arcadeExploreView;

        [Header("Game Meta UI (left side – always visible)")]
        [SerializeField] private TMP_Text    selectedGameName;
        [SerializeField] private TMP_Text    selectedGameDescription;
        [SerializeField] private FavoriteIcon selectedGameFavoriteIcon;

        [Header("Player Count Stepper")]
        [FormerlySerializedAs("playerCountStepper")]
        [SerializeField] private IntStepper pcStepper;

        [Header("Domain Count Stepper")]
        [SerializeField] private IntStepper dcStepper;

        [Tooltip("Avatar chip prefab. One instance is created per human player when the " +
                 "modal opens, parented to the player's currently-picked tile (Jade by default). " +
                 "Reparented to the new tile's strip on each player's NetDomain.OnValueChanged.")]
        [SerializeField] private DomainAvatarChip chipPrefab;

        [Tooltip("Optional authored vessel info card, opened by the (i) on an AI chip that shows a " +
                 "hull. Leave empty and a generated card is laid out over this modal on first use.")]
        [SerializeField] private VesselInfoPopup vesselInfoPopup;

        [Tooltip("The authored card to instantiate over this modal when no in-scene card is wired (style B: " +
                 "VesselInfoCard.prefab). Leave both empty and a generated card stands in.")]
        [SerializeField] private VesselInfoPopup vesselInfoPopupPrefab;

        /// <summary>Fired when a locked intensity button is clicked. Args: (lockedIntensity)</summary>
        public event Action<int> OnLockedIntensityClicked;

        [Header("Mode Preview")]
        [Tooltip("Which modes have a playable preview. Leave empty to load " +
                 "Resources/ModePreviewLibrary. A mode with no entry shows 'LEVEL PREVIEW NOT " +
                 "AVAILABLE' in the window - there is no video fallback any more.")]
        [SerializeField] private ModePreviewLibrarySO previewLibrary;

        [Tooltip("Owns the windowed preview. Leave empty to find the one in the scene.")]
        [SerializeField] private ModePreviewSession previewSession;

        [SerializeField, Tooltip("Rebuild the preview's arena when the intensity row changes, so each " +
                                 "intensity shows the world (and, for a gate race, the course) it plays in. " +
                                 "On (Shombith, 2026-11-10: \"it should show how the environment looks when " +
                                 "each intensity is clicked\"). This reverses his 2026-10-17 'one cell' call, " +
                                 "which was about a multi-second cell build per press: the card now stands a " +
                                 "scale model (a mesh, no prisms) and builds the real cell only on the tap, so " +
                                 "following the row costs a model. Off holds the card's lowest intensity.")]
        private bool previewFollowsIntensity = true;

        [Header("Maelstrom")]
        [Tooltip("Names the Maelstrom's own arcade card, so OpenMaelstrom can find it. Optional - " +
                 "without it the card is looked up in SO_GameList by mode.")]
        [SerializeField] private MaelstromDataSO tournamentData;

        [Tooltip("Fallback roster for that lookup. Optional.")]
        [SerializeField] private SO_GameList gameList;

        [Header("Launch Panels")]
        [Tooltip("One panel per KIND of card - MinigameLaunchPanel for a mode with an arena of " +
                 "its own, MaelstromLaunchPanel for the meta-mode that draws other modes. The " +
                 "first whose Handles() accepts the card is used and the rest are hidden.\n\n" +
                 "A panel is REQUIRED: it carries the intensity row, the domain tiles and the " +
                 "Start button, so a card opened with none logs which card had no panel and draws " +
                 "nothing. (The one instance that legitimately wires none is the Maelstrom's own " +
                 "WINDOW, which carries this component only as its ModalWindowManager and never " +
                 "selects a card - see the UsesLaunchPanels gates on the client handlers.)")]
        [SerializeField] private List<ArcadeLaunchPanel> launchPanels = new();

        [Header("Network Sync")]
        [SerializeField] private ArcadeConfigSyncManager arcadeConfigSyncManager;

        // Hard cap on the number of players/domains the game supports
        const int MaxSupportedPlayers = 12;
        const int MaxSupportedDomains = 3;
        const int MinDomains = 1;
        // Every domain tile is always pickable now, so the default MATCH spreads across all
        // three - a default of 1 made GetBalancedDomain's active set [Jade] alone, which seated
        // every backfilled AI on one team (and the preview chips honestly showed it). A card
        // whose rules need fewer still clamps through ComputeMaxDomainCount.
        const int DefaultDomainCount = 3;

        // Per-game minimum domain (team) count, from SO_ArcadeGame.MinDomainsAllowed.
        // Modes that need opposing teams (e.g. Joust) set it to 2 so the domain stepper
        // and the computed default can never collapse to a single domain - which would
        // put every player on one team, leaving the AI/humans with no opponents.
        int MinDomainsForGame =>
            _selectedGame != null
                ? Mathf.Clamp(_selectedGame.MinDomainsAllowed, MinDomains, MaxSupportedDomains)
                : MinDomains;

        // Runtime state
        SO_ArcadeGame _selectedGame;
        bool _isClientMode;

        // The launch panel currently drawing the selected card, or null on the legacy layout.
        ArcadeLaunchPanel _activePanel;
        bool _activePanelWired;

        // A panel in its own window closes that window from inside CloseAndNotifyClients, and the
        // window then reports the close back here. Without this the two would call each other.
        bool _closing;

        // The local player's own ready state - known exactly here, unlike the replicated ready
        // COUNT, which says how many confirmed but not which (see LobbySlotRow).
        bool _localPlayerReady;
        int _readyCount;

        /// <summary>
        /// True when this instance actually draws cards. It is not a layout choice any more - the
        /// legacy configure-then-pick-a-vessel pair of screens is gone and a panel is the only
        /// place the intensity row, the domain tiles and the Start button live.
        ///
        /// <para>It survives as the <b>two-instance gate</b>: the scene holds a SECOND copy of this
        /// component on the Maelstrom's own window, which carries it only as its
        /// <c>ModalWindowManager</c> and wires no panels. Both copies subscribe to the sync
        /// manager's broadcasts, so without this the panel-less one would also "open" on every
        /// client and draw an empty frame over the real one.</para>
        /// </summary>
        bool UsesLaunchPanels => launchPanels != null && launchPanels.Count > 0;

        // Every control the modal drives resolves through ONE of these, and each answers from the
        // ACTIVE PANEL - never from a per-control fallback, which would look harmless and be the
        // bug: the Maelstrom panel deliberately has no preview window, so falling back would arm a
        // live arena into a frame the player cannot see.
        static readonly IntensitySelectButton[] NoIntensityButtons = new IntensitySelectButton[0];
        static readonly DomainInfoData[] NoDomainTiles = new DomainInfoData[0];

        IReadOnlyList<IntensitySelectButton> ActiveIntensityButtons =>
            _activePanel ? _activePanel.IntensityButtons : NoIntensityButtons;

        IReadOnlyList<DomainInfoData> ActiveDomainTiles =>
            _activePanel ? _activePanel.DomainTiles : NoDomainTiles;

        ModePreviewWindow ActivePreviewWindow => _activePanel ? _activePanel.PreviewWindow : null;

        ModePreviewSession _resolvedPreviewSession;
        bool _previewSessionSubscribed;

        // Single-shot guard on the host's commit. Set true on the first commit; gates re-entry
        // into CommitConfiguration so a re-open cannot re-trigger the chip respawn or the server
        // commit. Reset on modal-open (SetSelectedGame) and modal-close (CloseAndNotifyClients)
        // so the next session starts clean.
        bool _isConfigurationCommitted;

        readonly List<SO_Vessel> _availableShips = new();

        // The Arena's vessel picker. An arena card can be flown in several hulls, so its panel
        // asks the pilot to PICK one and Start stays dead until they have (an arcade card locks to
        // one hull and never asks). Both are per session: re-armed on every card open, host and
        // client alike, and cleared on close - which is exactly "go back and come in again to
        // pick again".
        int _availableShipIndex = -1;
        bool _vesselConfirmed;

        // The seat the Arena's shared vessel panel is editing: the local pilot's own hull
        // (OwnVesselSeat), or an AI seat by its ordinal. A tap on an AI's seat row selects it,
        // and the hull strip and the < > arrows then pick for that AI; a tap on your own row, or
        // on the selected AI again, gives the panel back to your own hull. Per session, like the
        // confirmation: back to your own hull on every open and close.
        const int OwnVesselSeat = -1;
        int _vesselSeat = OwnVesselSeat;

        bool RequiresVesselConfirmation => _activePanel is ArenaLaunchPanel;

        /// <summary>
        /// True when this modal is being shown on a non-host client via RPC.
        /// Host-only controls (intensity, player count, start button) are read-only.
        /// </summary>
        bool IsClientMode => _isClientMode;

        /// <summary>
        /// A GUEST does not get to dismiss the host's lobby. The card is the host's, the host is
        /// waiting on this player's Ready, and every route back into it is host-driven - so a B
        /// press here removes the player from a lobby they cannot re-enter, which is the shape of
        /// the whole class of bug this file's reconcile exists to end. (Their own X is the same
        /// question; it is hidden in client mode by ApplyHostOnlyInteractability.)
        /// </summary>
        protected override bool AllowGamepadBClose => base.AllowGamepadBClose && !IsClientMode;

        #region Unity lifecycle

        void Awake()
        {
            if (Instance != null && Instance != this)
                return;

            Instance = this;
        }

        protected override void Start()
        {
            base.Start();

            // Ensure no stale game selection from a previous session or scene load.
            // ArcadeGameConfigSO is a ScriptableObject that persists in memory across
            // scene transitions - if SelectedGame was set before a game launched, it
            // would still be set when Menu_Main reloads.
            _selectedGame = null;
            if (config) config.ResetState();
        }

        void OnEnable()
        {
            // Whatever closes this modal, its CONTENT has to come down with it. The window and the
            // content are separate things here - the preview's satellite arena and RenderTexture,
            // the panel, the controls block - and each close route used to be responsible for
            // remembering them: CloseAndNotifyClients did, OnDisable did, and the launch route,
            // gamepad B and ScreenSwitcher.CloseAllModals did not. Hooking the modal's OWN close
            // event makes that one subscription instead of one rule per caller, which is the
            // difference between "every route we thought of" and "every route".
            OnModalClosed += HandleSelfClosed;

            // The intensity row and the domain tiles live INSIDE whichever panel the card
            // selects, so they are wired when that panel becomes active (see WireActivePanel),
            // never here - two subscriptions on one control is how a stale widget drives live
            // config.
            if (pcStepper)
                pcStepper.OnValueChanged += HandlePlayerCountSelected;

            if (dcStepper)
                dcStepper.OnValueChanged += HandleDomainCountChanged;

            if (arcadeConfigSyncManager)
            {
                arcadeConfigSyncManager.OnConfigOpenedOnClient += HandleConfigOpenedOnClient;
                arcadeConfigSyncManager.OnConfigClosedOnClient += HandleConfigClosedOnClient;
                arcadeConfigSyncManager.OnIntensityChangedOnClient += HandleIntensityChangedOnClient;
                arcadeConfigSyncManager.OnAIDifficultyChangedOnClient += HandleAIDifficultyChangedOnClient;
                arcadeConfigSyncManager.OnVesselSelectionChangedOnClient += HandleVesselSelectionChangedOnClient;
                arcadeConfigSyncManager.OnRosterChangedOnClient += HandleRosterChangedOnClient;
                arcadeConfigSyncManager.OnAllyVesselCycleRequested += HandleAllyVesselCycleRequested;
                arcadeConfigSyncManager.OnAIVesselSetRequested += HandleAIVesselSetRequested;
                arcadeConfigSyncManager.OnAllPlayersReady += HandleAllPlayersReady;
                arcadeConfigSyncManager.OnPlayerReadyCountChanged += HandleReadyCountChanged;

                // The lobby is replicated state, so a modal that subscribes AFTER the host's open
                // landed (re-enabled mid-lobby) asks for it back rather than waiting for the next
                // change. No-op on the host, when nothing is open, and on the panel-less
                // Maelstrom copy of this component (HandleConfigOpenedOnClient's own gate).
                if (UsesLaunchPanels && ArcadeConfigSyncManager.IsPartyClient)
                    arcadeConfigSyncManager.ReplayLobbyToSubscribers();
            }
            else
            {
                CSDebug.LogWarning($"[ArcadeConfigModal] OnEnable - arcadeConfigSyncManager is NULL, cannot subscribe (instance={GetInstanceID()})");
            }
        }

        protected override void OnDisable()
        {
            base.OnDisable();

            OnModalClosed -= HandleSelfClosed;

            UnwireActivePanel();
            if (vesselInfoPopup) vesselInfoPopup.Hide();

            if (pcStepper)
                pcStepper.OnValueChanged -= HandlePlayerCountSelected;

            if (dcStepper)
                dcStepper.OnValueChanged -= HandleDomainCountChanged;

            ShutDownPreview();

            if (arcadeConfigSyncManager)
            {
                arcadeConfigSyncManager.OnConfigOpenedOnClient -= HandleConfigOpenedOnClient;
                arcadeConfigSyncManager.OnConfigClosedOnClient -= HandleConfigClosedOnClient;
                arcadeConfigSyncManager.OnIntensityChangedOnClient -= HandleIntensityChangedOnClient;
                arcadeConfigSyncManager.OnAIDifficultyChangedOnClient -= HandleAIDifficultyChangedOnClient;
                arcadeConfigSyncManager.OnVesselSelectionChangedOnClient -= HandleVesselSelectionChangedOnClient;
                arcadeConfigSyncManager.OnRosterChangedOnClient -= HandleRosterChangedOnClient;
                arcadeConfigSyncManager.OnAllyVesselCycleRequested -= HandleAllyVesselCycleRequested;
                arcadeConfigSyncManager.OnAIVesselSetRequested -= HandleAIVesselSetRequested;
                arcadeConfigSyncManager.OnAllPlayersReady -= HandleAllPlayersReady;
                arcadeConfigSyncManager.OnPlayerReadyCountChanged -= HandleReadyCountChanged;
            }

            // Drop NetDomain / NetAvatarId subscriptions if the modal is being
            // disabled while still open (scene transition, OnDestroy, etc).
            DespawnAllChips();
        }

        protected override void Update()
        {
            base.Update();

            ReconcileClientLobby();
            TickArenaHullClaim();
            TickVesselSelection();
            TickPendingDomainPick();
            TickCrewPicks();

            // The pad moves focus through the EventSystem like any other screen: the configure tree
            // is plain Selectables (intensity nodes, domain tiles, each domain's + AI, Start).
        }

        #endregion

        #region Public API

        /// <summary>
        /// True once a card can really open here. The lobby a card commits to is a networked object,
        /// and before it has spawned the host's commit returns on its first line: a panel no guest
        /// sees, with a Start that never launches. A press cannot land that early (the splash still
        /// covers the menu); the return-to-card path (<see cref="MenuReturnCard"/>, opened by
        /// <see cref="ScreenSwitcher"/>) can, so it waits on this.
        /// </summary>
        public static bool IsReadyToOpenCards
        {
            get
            {
                var sync = ArcadeConfigSyncManager.Instance;
                return !sync || sync.IsSpawned;
            }
        }

        /// <summary>
        /// Open the launch surface for a card - the single entry point a card tile should call.
        ///
        /// <para>It exists because a panel may live in its OWN window (the Maelstrom's), and which
        /// window opens has to be decided BEFORE anything is shown. Opening this modal first and
        /// letting the panel selection close it again would flash the wrong window for a frame,
        /// every time a player picks the Maelstrom.</para>
        /// </summary>
        public void OpenFor(SO_ArcadeGame selectedGame)
        {
            // A party CLIENT does not configure a match - only the host does. Their press is a
            // REQUEST to play this card, which lands as their avatar on it for the whole party
            // (and toggles off if they press the same card again).
            //
            // The gate lives here rather than at the callers because this is the one chokepoint
            // BOTH routes pass through: the arcade grid's cards and the Maelstrom's own button,
            // which is parameterless and would otherwise have kept opening the panel for a
            // client. Solo and offline players are the server under the EAGER-Relay design, so
            // they fall straight through.
            if (ArcadeConfigSyncManager.IsPartyClient)
            {
                // Local acknowledgement: the chip is the real confirmation but it is a server
                // round trip away, and on the long links this party system has to survive that
                // silence reads as a dead button.
                AudioSystem.Instance?.PlayMenuAudio(MenuAudioCategory.OptionClick);

                // While the host HAS a card open, a tap is a way back INTO it rather than a
                // request for a different one: the host has already answered the party's request
                // (CommitConfiguration clears every standing pick), so a pick recorded now sits on
                // a board nobody is reading. A guest who dismissed the lobby - or whose own
                // dismissal is why they cannot see it - otherwise has no control anywhere that
                // gets them back to the card the rest of the party is waiting in.
                if (arcadeConfigSyncManager && arcadeConfigSyncManager.IsSpawned)
                {
                    var lobby = arcadeConfigSyncManager.CurrentLobby;
                    if (lobby.IsOpen)
                    {
                        HandleConfigOpenedOnClient(lobby.GameMode, lobby.Intensity, lobby.PlayerCount,
                                                   lobby.MaxPlayers, lobby.DomainCount);
                        return;
                    }
                }

                if (arcadeConfigSyncManager && hostConnectionData != null)
                    arcadeConfigSyncManager.RequestGamePick(
                        (int)selectedGame.Mode, hostConnectionData.LocalAvatarId);
                return;
            }

            // A panel with a window of its own opens it in SelectLaunchPanel; anything else lives
            // in this one.
            var panel = ResolvePanelFor(selectedGame);
            if (!panel || !panel.HostModal) ModalWindowIn();

            SetSelectedGame(selectedGame);
        }

        /// <summary>
        /// Open the launch surface for TODAY'S WEEKLY CHALLENGE.
        ///
        /// <para>Identical to <see cref="OpenFor"/> except that the challenge's terms are PINNED:
        /// intensity is the challenge's, and the player count is the card's own
        /// <see cref="SO_ArcadeGame.MinPlayersAllowed"/> (never below the humans actually in the
        /// party - the existing clamp still wins, because the party is a fact on the ground while
        /// the challenge's seat count is a preference). Everything else - vessel choice, domain
        /// tiles, the live preview, ready-up, the launch - is the ordinary arcade flow, which is
        /// the point: the weekly challenge is a mode you already know with one objective attached,
        /// not a second launch pipeline.</para>
        ///
        /// <para>The lock is cleared by the next ordinary <see cref="SetSelectedGame"/>, so a
        /// player who backs out and picks a normal card gets full control back.</para>
        /// </summary>
        public void OpenForWeeklyChallenge(SO_ArcadeGame selectedGame, WeeklyChallenge challenge)
        {
            if (!selectedGame) return;

            _pendingWeeklyChallenge = challenge.IsValid;
            _weeklyChallengeIntensity = Mathf.Clamp(
                challenge.Intensity, selectedGame.MinIntensity, selectedGame.MaxIntensity);
            _weeklyChallengeDomain = challenge.Domain == Domains.Blue ? Domains.Jade : challenge.Domain;
            _weeklyChallengeObjective = challenge.ObjectiveText;

            OpenFor(selectedGame);
        }

        /// <summary>
        /// Open the Maelstrom's launch panel. Parameterless so a Button's onClick can call it: the
        /// meta-mode is deliberately NOT one of the arcade grid's cards (it draws the others, so
        /// listing it beside them invites "play this one" when it means "play several of these"),
        /// which leaves it needing an entry point of its own.
        ///
        /// <para>The card is resolved from the tournament asset that names it, so there is nothing
        /// to keep in step with the roster.</para>
        /// </summary>
        public void OpenMaelstrom()
        {
            var card = tournamentData ? tournamentData.ModeCard : null;
            if (!card && gameList != null && gameList.Games != null)
            {
                foreach (var game in gameList.Games)
                    if (game && game.Mode == GameModes.Maelstrom) { card = game; break; }
            }

            if (!card)
            {
                CSDebug.LogError("[ArcadeConfigModal] OpenMaelstrom found no Maelstrom card - wire " +
                               "MaelstromData on the modal, or keep the card in SO_GameList.");
                return;
            }

            OpenFor(card);
        }

        /// <summary>
        /// Entry point from ArcadeExploreView when a game tile is selected (host path).
        /// </summary>
        public void SetSelectedGame(SO_ArcadeGame selectedGame)
        {
            _isClientMode = false;
            _selectedGame = selectedGame;

            // Consume the arm-flag from OpenForWeeklyChallenge. Consumed rather than read so a
            // later ordinary card selection cannot inherit the lock.
            _weeklyChallengeLocked = _pendingWeeklyChallenge;
            _pendingWeeklyChallenge = false;

            // Fresh modal session - re-arm the commit guard so this card's own commit can fire.
            ResetCommitGuard();
            _launching = false;

            config.ResetState();
            config.SelectedGame = selectedGame;

            _localPlayerReady = false;
            _readyCount = 0;
            _vesselConfirmed = false;
            _vesselSeat = OwnVesselSeat;
            ReleaseArenaHullClaim();

            // Before anything reads a control: the panel decides WHICH intensity row, domain tiles
            // and Start button the rest of this method is talking about.
            SelectLaunchPanel(selectedGame);

            BuildAvailableShips(selectedGame);
            InitializeConfigFromGameDefaults(selectedGame);
            // Compute the default domain count AFTER player count is set: the DC bound
            // depends on PC (DC <= PC) and ResetState() leaves PlayerCount at 0. For modes
            // with MinDomainsAllowed >= 2 (Joust) this defaults the stepper to 2, not 1.
            config.DomainCount = ComputeDefaultDomainCount();
            if (QuestArcadeConstraints.AppliesTo(selectedGame.Mode) && QuestArcadeConstraints.ForcedDomainCount > 0)
                config.DomainCount = Mathf.Clamp(QuestArcadeConstraints.ForcedDomainCount,
                    MinDomainsForGame, ComputeMaxDomainCount());
            InitializeGameMetaView(selectedGame);
            ApplyWeeklyChallengePresentation();
            ApplyAIDifficultyPresentation();
            InitializeConfigControls(selectedGame);
            RefreshSwitchbackSeedPicker();
            InitializeDefaultShipFromAvailable();
            RefreshVesselPicker();
            RefreshStartAvailability();
            InitializeDomainSelection();
            ApplyHostOnlyInteractability();
            ResetReadyUpUI();

            // One panel means there is no separate Confirm step for the host to press, so the
            // config is committed here: that is the call that publishes the domain count, resets
            // every human to Jade, spawns the chips and opens the same panel on the clients.
            // Deferring it would leave the domain tiles inert on a panel already showing them.
            CommitConfiguration();

            // AFTER the commit, deliberately: the commit publishes the lobby (so the placements
            // can be broadcast at all - NotifyRosterChanged refuses a closed lobby) and resets
            // every human to Jade (so a restored domain pick has to land after it, not before).
            RestoreRememberedRoster();
            RestoreRememberedDomain();
            RefreshRoster();

            // The Vessels row opens on Pick, after the commit (the lobby it publishes into is open now).
            ResetVesselSelection();
        }

        /// <summary>
        /// Re-place the bots the host launched this card with last time, and re-widen the domain
        /// count to what they launched with - the host half of <see cref="LaunchPreference"/>.
        /// Host only, never for the weekly challenge (its terms are pinned), never while the
        /// FTUE quest funnel is shaping this card (same reason - see below), and every value is
        /// re-clamped against the card and the party on the ground: a party that grew since
        /// gets fewer of its bots back, a prefix the seat count cannot stretch to is clamped the
        /// way a live placement is.
        ///
        /// <para>The funnel guard is not optional. This runs AFTER the card-open pin that
        /// <see cref="QuestArcadeConstraints"/> applies to the seat and domain counts, so without
        /// it a remembered roster silently re-places bots and re-widens the domain count over an
        /// authored tutorial's terms - one authority accepting an input and a later one
        /// overriding it. <see cref="QuestArcadeConstraints.AppliesTo"/> resolves through
        /// <c>Active</c>, so the master developer unlock lifts this with the rest of the
        /// funnel.</para>
        /// </summary>
        void RestoreRememberedRoster()
        {
            if (IsClientMode || _weeklyChallengeLocked || config == null || _selectedGame == null) return;
            if (QuestArcadeConstraints.AppliesTo(_selectedGame.Mode)) return;
            if (!LaunchPreferenceStore.TryGet(_selectedGame.Mode, out var remembered)) return;
            if (!remembered.HasHostTerms) return;

            int ceiling = MatchSeatCeiling;
            var placements = LaunchPreferenceRules.ResolveAiPlacements(
                remembered.AIDomains, remembered.AIPlacedByHand, ceiling - BaseSeats, out var placedByHand);

            // Only the bots the host placed BY HAND come back where they stood. A default seat comes back as a
            // default seat and ReconcileAiPlacements (RefreshRoster, after the pilot's own domain is restored)
            // re-derives it from where the humans stand now - replaying it where it stood last launch is how a pilot
            // who came back on another domain shared it with a bot (Yash, 2026-12-12, Slingshot).
            config.AIDomains.Clear();
            config.AIVessels.Clear();       // ally hulls are picked per session, not remembered
            config.AIDifficulties.Clear();  // nor is each AI's own difficulty
            config.AIPlacedByHand.Clear();
            for (int i = 0; i < placements.Count; i++)
                config.AddAISeat(placements[i], placedByHand[i]);

            // The restored bots declare their domains before the seats are counted, as a live placement does
            // (AddAiToDomain): the seat count is capped at three a team of the domain count it FINDS (TeamSeatCap),
            // and a solo card opens on one domain, so a remembered four-seat roster on three teams was capped at
            // three seats and the reconcile dropped its last bot (the fidelity run, 2026-12-13: Skim Race launched
            // with AI on Ruby, Jade and Gold re-opened with Ruby and Jade).
            config.DomainCount = Mathf.Max(config.DomainCount, DomainPrefixCount(config.AIDomains));

            // Seat count first (it bounds the domain count), then the domain count against the
            // new bound - the same order a live placement takes through AddAiToDomain.
            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            config.DomainCount = LaunchPreferenceRules.ResolveDomainCount(
                remembered.DomainCount, config.DomainCount, MinDomainsForGame,
                ComputeMaxDomainCount(), placements);
            if (dcStepper)
                dcStepper.Initialize(MinDomainsForGame, ComputeMaxDomainCount(), config.DomainCount);

            RefreshTileVisibility();
            BroadcastRosterToClients();

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Restored {_selectedGame.Mode}: {placements.Count} placed AI, " +
                $"domains={config.DomainCount}, seats={config.PlayerCount}.");
        }

        /// <summary>
        /// Re-pick the domain this pilot pressed ready with on this card last time - the pilot
        /// half of <see cref="LaunchPreference"/>, and the one restore both the host and a guest
        /// perform, since each pilot's colour is their own. Routed through
        /// <see cref="HandleDomainSelected"/> so it is a real server request: a tile lit without
        /// the round trip is the "UI claims a domain the server never got" case that method
        /// exists to refuse. Jade is skipped because the commit already put everyone there.
        ///
        /// <para>A squad going in wins over that memory (Docs/MENU_REDESIGN_B.md section 96): the squad the player took in
        /// from the Ark (<see cref="SquadLaunchIntent"/>), or, for a guest, their active squad when the party holds one of
        /// its mates. A squad domain the card's domain count does not reach falls back to Jade, as a remembered one does.
        /// The player can still press another tile.</para>
        /// </summary>
        void RestoreRememberedDomain()
        {
            if (_weeklyChallengeLocked || config == null || _selectedGame == null) return;
            if (TryGetSquadDomain(out var squadDomain))
            {
                var squad = LaunchPreferenceRules.ResolvePilotDomain(squadDomain, config.DomainCount);
                if (squad != Domains.Jade) HandleDomainSelected(squad);
                return;
            }
            if (!LaunchPreferenceStore.TryGet(_selectedGame.Mode, out var remembered)) return;
            if (!remembered.HasPilotChoice) return;

            var domain = LaunchPreferenceRules.ResolvePilotDomain(remembered.Domain, config.DomainCount);
            if (domain == Domains.Jade) return;

            HandleDomainSelected(domain);
        }

        bool TryGetSquadDomain(out Domains domain)
        {
            var active = ugsData != null ? ugsData.SquadRepo?.Data?.Book?.GetActive() : null;
            var party = new List<string>();
            if (hostConnectionData && hostConnectionData.PartyMembers != null)
                foreach (var member in hostConnectionData.PartyMembers) party.Add(member.PlayerId);
            string me = hostConnectionData ? hostConnectionData.LocalPlayerId : null;
            return SquadMembership.TryLaunchDomain(SquadLaunchIntent.Squad, IsClientMode, active, me, party, out domain);
        }

        /// <summary>
        /// Write this card's launch setup to <see cref="LaunchPreferenceStore"/>. Called once per
        /// launch on every instance: the launch authority writes the host terms (intensity, domain
        /// count, placed AI) and its own pilot choice; a guest writes only its own domain and
        /// hull, so the host terms this machine last launched with are not clobbered by a match
        /// it merely joined. Never for the weekly challenge, and never for a card the FTUE quest
        /// funnel is pinning - in both cases the terms on screen were authored rather than
        /// chosen, and writing them would hand the next free launch of that mode the tutorial's
        /// setup as if the host had picked it.
        /// </summary>
        void RememberLaunchPreference(bool launchAuthority)
        {
            if (_weeklyChallengeLocked || config == null || _selectedGame == null) return;
            if (QuestArcadeConstraints.AppliesTo(_selectedGame.Mode)) return;

            var vessel = config.SelectedShip ? config.SelectedShip.Class : VesselClassType.Random;
            var domain = config.SelectedDomain;

            if (launchAuthority)
            {
                config.SyncAIVesselSlots();   // one by-hand flag per seat
                LaunchPreferenceStore.SaveHostTerms(_selectedGame.Mode, config.Intensity,
                                                    config.DomainCount, config.AIDomains,
                                                    config.AIDifficulty, domain, vessel,
                                                    config.AIPlacedByHand);
            }
            else
                LaunchPreferenceStore.SavePilotChoice(_selectedGame.Mode, domain, vessel);
        }

        #endregion

        #region Launch panels

        /// <summary>
        /// Which panel draws this card, with NO side effects - so the routing question can be asked
        /// before anything is shown or hidden.
        /// </summary>
        ArcadeLaunchPanel ResolvePanelFor(SO_ArcadeGame game)
        {
            if (!UsesLaunchPanels) return null;

            foreach (var panel in launchPanels)
                if (panel && panel.Handles(game)) return panel;

            return null;
        }

        /// <summary>
        /// Whether this copy can launch <paramref name="game"/>: it drives a launch panel that takes the card. Menu_Main
        /// carries three copies of this component and only one authors panels - the Arena window's and the Maelstrom
        /// window's are their panels' host modals (<see cref="ArcadeLaunchPanel.HostModal"/>) - so a caller that finds
        /// "a" modal in the scene must ask this, or it can open the card on a shell that binds nothing.
        /// </summary>
        public bool CanOpen(SO_ArcadeGame game) => game && ResolvePanelFor(game) != null;

        /// <summary>
        /// Bring up the panel that draws this card and take the others down.
        ///
        /// <para>Selection is by <see cref="ArcadeLaunchPanel.Handles"/>, first match wins - a card
        /// asks the panels which of them draws it rather than the modal switching on a mode enum,
        /// so a third kind of card is a new subclass and one list entry, with nothing here to
        /// edit.</para>
        /// </summary>
        void SelectLaunchPanel(SO_ArcadeGame game)
        {
            if (!UsesLaunchPanels) return;

            var chosen = ResolvePanelFor(game);
            foreach (var panel in launchPanels)
                if (panel && panel != chosen) panel.Hide();

            if (chosen == null)
            {
                // Not a fault we can paper over: with no panel there is no intensity row, no
                // domain tiles and no Start button, so the modal would open blank. Say which card
                // and stop, rather than showing an empty frame the player cannot act on.
                CSDebug.LogWarning($"[ArcadeLaunch] No launch panel accepts " +
                                   $"'{(game ? game.DisplayName : "null")}' " +
                                   $"({(game ? game.Mode.ToString() : "-")}). The modal has nothing to draw.", this);
                UnwireActivePanel();
                _activePanel = null;
                return;
            }

            bool panelChanged = _activePanel != chosen;
            if (panelChanged)
            {
                UnwireActivePanel();
                _activePanel = chosen;
                WireActivePanel();
            }

            _activePanel.Show();

            // Each panel carries its OWN domain tiles, and every chip is parented under a tile
            // strip - so chips spawned while the other panel was active are stranded under
            // strips nobody can see. Re-home them the moment the panel changes; harmless when
            // no chips exist yet (SpawnChipsForAllPlayers despawns first and spawns from the
            // live player list).
            if (panelChanged && _playerChips.Count > 0)
            {
                SpawnChipsForAllPlayers();
                RefreshTileVisibility();
            }
        }

        void WireActivePanel()
        {
            if (!_activePanel || _activePanelWired) return;

            _activePanel.OnHostModalClosed += HandleHostModalClosed;

            foreach (var button in _activePanel.IntensityButtons)
            {
                if (!button) continue;
                button.OnSelect += HandleIntensitySelected;
                button.OnLockedSelect += HandleLockedIntensitySelected;
            }

            foreach (var tile in _activePanel.DomainTiles)
            {
                if (!tile) continue;
                var captured = tile.Domain;
                if (tile.Button) tile.Button.onClick.AddListener(() => HandleDomainSelected(captured));
                if (tile.AddAIButton) tile.AddAIButton.onClick.AddListener(() => AddAiToDomain(captured));
            }

            if (_activePanel.StartButton)
                _activePanel.StartButton.onClick.AddListener(OnStartGameClicked);

            if (_activePanel.LeaderboardButton)
                _activePanel.LeaderboardButton.onClick.AddListener(_activePanel.RequestLeaderboard);

            // The star is wired HERE, by the one modal that knows the open card. A persistent call
            // on the panel prefab could only name the window it sits in - and the Arena and
            // Maelstrom windows each carry a modal COPY that has no card, so their stars did nothing.
            if (_activePanel.Favorite && _activePanel.Favorite.TryGetComponent(out Button star))
                star.onClick.AddListener(ToggleFavorite);

            _activePanel.OnKickAIRequested += HandleKickAIRequested;
            _activePanel.OnAddAIModeChanged += HandleAddAIModeChanged;
            _activePanel.OnAIDifficultyPicked += HandleAIDifficultySelected;
            _activePanel.OnLeaderboardRequested += OpenWeeklyLeaderboard;

            if (_activePanel is ArenaLaunchPanel arena)
            {
                arena.OnVesselCycleRequested   += HandleVesselCycleRequested;
                arena.OnVesselConfirmRequested += HandleVesselConfirmRequested;
                arena.OnVesselChangeRequested  += HandleVesselChangeRequested;
                arena.OnVesselPickRequested    += HandleVesselPickRequested;
                arena.OnVesselSelectionStepRequested += HandleVesselSelectionStepRequested;
            }

            WireSeatLineup(_activePanel.SeatLineup);
            WireSeatCard(_activePanel);
            _activePanelWired = true;
        }

        void UnwireActivePanel()
        {
            if (!_activePanel || !_activePanelWired) return;

            _activePanel.OnHostModalClosed -= HandleHostModalClosed;

            foreach (var button in _activePanel.IntensityButtons)
            {
                if (!button) continue;
                button.OnSelect -= HandleIntensitySelected;
                button.OnLockedSelect -= HandleLockedIntensitySelected;
            }

            foreach (var tile in _activePanel.DomainTiles)
            {
                if (!tile) continue;
                if (tile.Button) tile.Button.onClick.RemoveAllListeners();
                if (tile.AddAIButton) tile.AddAIButton.onClick.RemoveAllListeners();
            }

            if (_activePanel.StartButton)
                _activePanel.StartButton.onClick.RemoveListener(OnStartGameClicked);

            if (_activePanel.LeaderboardButton)
                _activePanel.LeaderboardButton.onClick.RemoveListener(_activePanel.RequestLeaderboard);

            if (_activePanel.Favorite && _activePanel.Favorite.TryGetComponent(out Button star))
                star.onClick.RemoveListener(ToggleFavorite);

            _activePanel.OnKickAIRequested -= HandleKickAIRequested;
            _activePanel.OnAddAIModeChanged -= HandleAddAIModeChanged;
            _activePanel.OnAIDifficultyPicked -= HandleAIDifficultySelected;
            _activePanel.OnLeaderboardRequested -= OpenWeeklyLeaderboard;

            if (_activePanel is ArenaLaunchPanel arena)
            {
                arena.OnVesselCycleRequested   -= HandleVesselCycleRequested;
                arena.OnVesselConfirmRequested -= HandleVesselConfirmRequested;
                arena.OnVesselChangeRequested  -= HandleVesselChangeRequested;
                arena.OnVesselPickRequested    -= HandleVesselPickRequested;
                arena.OnVesselSelectionStepRequested -= HandleVesselSelectionStepRequested;
            }

            UnwireSeatLineup(_activePanel.SeatLineup);
            UnwireSeatCard(_activePanel);
            _activePanelWired = false;
        }

        /// <summary>
        /// The ✕ on an AI seat. There is no AI object to remove yet - the bots are spawned in the
        /// game scene from <c>GameDataSO.RequestedAIDomains</c> - so kicking one is removing its
        /// entry from the placement list, which is both what the player means and the only
        /// representation that cannot go out of step with what actually spawns. The seat count
        /// then re-derives. Every AI is kickable (<see cref="CanKickAi"/>) except under a weekly challenge, whose
        /// seats are pinned; a mode that needs a second team then holds Start (<see cref="IsOneTeamLobby"/>).
        /// </summary>
        void HandleKickAIRequested(int aiOrdinal)
        {
            if (IsClientMode || config == null || _selectedGame == null) return;
            if (aiOrdinal < 0 || aiOrdinal >= config.AIDomains.Count) return;

            // A seat the match still needs cannot be kicked (only a weekly challenge's pinned seats, now):
            // removing it would only have it re-placed balanced, somewhere the host did not choose.
            if (!CanKickAi)
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    $"[ArcadeLaunch] Kick refused - the match needs at least {MinSeats} seats.");
                return;
            }

            // The picks go with their seat (hull and difficulty), so the bots after it keep theirs.
            config.RemoveAISeat(aiOrdinal);
            _vesselSeat = SeatAfterKick(_vesselSeat, aiOrdinal);
            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            BroadcastRosterToClients();
        }

        /// <summary>
        /// Seats the match holds BEFORE any AI: the humans present, and nothing else. EVERY AI
        /// seat is a placement in <c>config.AIDomains</c> - including the seats a card's MINIMUM
        /// owes, which <see cref="ReconcileAiPlacements"/> places ONCE, domain-balanced, and then
        /// leaves exactly where it put them.
        ///
        /// <para>This used to floor at the card's minimum, so a min-2 card played solo carried
        /// an UNPLACED auto-AI that was re-balanced on every redraw - it drew no ✕, it could not
        /// be moved, and each time the host placed a bot the auto seat JUMPED to whichever team
        /// was now smaller. That made a 3v3 impossible to build by hand: fill one team and the
        /// auto seat hopped across to the other. A seat the host can see must be a seat the
        /// host can move.</para>
        /// </summary>
        int BaseSeats => CurrentPartyHumanCount;

        /// <summary>The fewest seats the match may hold: the party's humans (<see cref="SO_ArcadeGame.FewestSeats"/>
        /// is one), so the host can remove every AI. A kick that would drop below it is refused rather than silently
        /// re-filled with a balanced bot somewhere the host did not choose.
        /// <para>NOT the count the card opens with (<see cref="SO_ArcadeGame.MinPlayersAllowed"/>): a Swordfish
        /// card opens with 4 seats, and with that as the floor its AIs had no ✕ at all, so three people could not
        /// play a 3-pilot match (Garrett, 2026-12-01); and a solo host could not remove the last AI on a card that
        /// opens with two (Yash, 2026-12-03). A weekly challenge keeps the opening count: its seats are pinned. A
        /// mode that cannot end with one team holds Start instead (<see cref="NeedsTwoTeams"/>).</para></summary>
        int MinSeats => MinSeatsFor(_selectedGame);

        int MinSeatsFor(SO_ArcadeGame game) => game
            ? Mathf.Max(_weeklyChallengeLocked ? game.MinPlayersAllowed : game.FewestSeats, CurrentPartyHumanCount)
            : CurrentPartyHumanCount;

        /// <summary>True when one more AI can be kicked without dropping under <see cref="MinSeats"/>.
        /// Never under a weekly challenge, whose seat count is pinned.</summary>
        bool CanKickAi => config != null && !_weeklyChallengeLocked &&
                          BaseSeats + config.AIDomains.Count - 1 >= MinSeats;

        /// <summary>
        /// Host only. Makes the placement list hold EXACTLY one entry per AI seat the config asks
        /// for (<c>PlayerCount - humans</c>): surplus seats are dropped from the end (the party
        /// grew, or the stepper went down) and missing ones are added as DEFAULT seats. Then every
        /// default seat is re-derived from where the humans stand now
        /// (<see cref="ArcadeSeatTerms.ResolveDefaultSeats"/>), so a pilot who changes domain - by a
        /// tap, a remembered pick or their squad's - never shares it with a bot nobody chose. A seat
        /// placed by hand (Add AI, a moved seat) is never moved. Returns whether the list changed
        /// (so the caller knows to tell the clients).
        /// </summary>
        bool ReconcileAiPlacements()
        {
            if (IsClientMode || config == null || _selectedGame == null || gameData == null) return false;

            int want = Mathf.Max(0, config.PlayerCount - BaseSeats);
            bool changed = false;
            config.SyncAIVesselSlots();

            while (config.AIDomains.Count > want)
            {
                config.RemoveAISeat(config.AIDomains.Count - 1);
                changed = true;
            }
            while (config.AIDomains.Count < want)
            {
                config.AddAISeat(Domains.Blue, byHand: false);   // a default seat; resolved just below
                changed = true;
            }

            var humanDomains = new List<Domains>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) humanDomains.Add(p.NetDomain.Value);

            if (ArcadeSeatTerms.ResolveDefaultSeats(config.AIDomains, config.AIPlacedByHand, humanDomains,
                                                    config.DomainCount))
                changed = true;
            return changed;
        }

        /// <summary>
        /// The Add AI toggle. While armed, tapping a domain tile PLACES an AI on that domain
        /// (see <see cref="HandleDomainSelected"/>) instead of picking the local player's own;
        /// toggling off ends placement. Host only - a client's toggle is hidden by the roster row
        /// and this guard makes the rule structural.
        /// </summary>
        void HandleAddAIModeChanged(bool armed)
        {
            if (IsClientMode || config == null || _selectedGame == null) return;

            // A weekly challenge seats the card's minimum, so there is no seat for a bot to take.
            // The control is hidden, but the event is public API on the panel - refuse rather than
            // trust that nothing can raise it.
            if (_weeklyChallengeLocked) { _addAiArmed = false; return; }

            _addAiArmed = armed;
            RefreshRoster();
        }

        /// <summary>Add AI placement mode (the repurposed fill toggle). Host-only, reset per card.</summary>
        bool _addAiArmed;

        /// <summary>
        /// Place one AI on <paramref name="domain"/> - the armed Add AI mode's answer to a domain
        /// tile tap. Capacity is the HOUSE match size (<see cref="MatchSeatCeiling"/>: 4 seats, 6 on an
        /// arena card, humans included) further
        /// clamped by the card; a full house refuses quietly (the roster already shows every seat
        /// taken).
        /// </summary>
        void AddAiToDomain(Domains domain)
        {
            if (IsClientMode || config == null || _selectedGame == null) return;

            // A weekly challenge seats exactly what the challenge names. Each domain's + AI is hidden
            // there, but the button's click is public wiring - refuse here rather than trust that.
            if (_weeklyChallengeLocked) return;

            // Placements stack ON TOP of the humans. Every AI already in the lobby is itself a
            // placement (the card's minimum is placed, not auto-filled), so a min-2 card played
            // solo already holds one placed bot and a tap adds the THIRD seat.
            int ceiling = MatchSeatCeiling;
            if (BaseSeats + config.AIDomains.Count >= ceiling)
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    $"[ArcadeLaunch] Add AI refused - {BaseSeats} base seats + " +
                    $"{config.AIDomains.Count} placed AI already fill the {ceiling} seats.");
                return;
            }

            config.AddAISeat(domain, byHand: true);

            // A placement is the host declaring that domain IS in the match, so the domain count
            // rises to cover it where the DC<=PC clamp allows (HandlePlayerCountSelected re-clamps
            // against the grown seat count). The spawner and the tile chips honour an explicit
            // placement even when the prefix cannot stretch that far.
            config.DomainCount = Mathf.Max(config.DomainCount, DomainPrefixCount(config.AIDomains));

            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            BroadcastRosterToClients();
        }

        /// <summary>
        /// Push the host's live roster shape to every client, so their chips redraw in real time
        /// instead of freezing at what the open RPC carried. Host-only; a no-op with no sync
        /// manager (offline / single player - there is nobody to tell).
        /// </summary>
        void BroadcastRosterToClients()
        {
            if (IsClientMode || config == null || arcadeConfigSyncManager == null) return;

            config.SyncAIVesselSlots();
            var placed = new int[config.AIDomains.Count];
            var vessels = new int[config.AIDomains.Count];
            var difficulties = new int[config.AIDomains.Count];
            for (int i = 0; i < placed.Length; i++)
            {
                placed[i] = (int)config.AIDomains[i];
                vessels[i] = (int)config.AIVessels[i];
                difficulties[i] = (int)config.AIDifficulties[i];
            }
            arcadeConfigSyncManager.NotifyRosterChanged(config.PlayerCount, config.DomainCount, placed, vessels, difficulties);
        }

        /// <summary>
        /// The host reshaped the roster (placed or kicked an AI). Mirror it: counts, domain
        /// count, and the placement list land in this client's config, and the chips redraw -
        /// placed bots on their exact tiles (no ✕ here: kicking is the host's), the balanced
        /// remainder recomputed over the same replicated player data the host used.
        /// </summary>
        void HandleRosterChangedOnClient(int playerCount, int domainCount, int[] placedAiDomains,
                                         int[] placedAiVessels, int[] placedAiDifficulties)
        {
            // Same two-instance gate as HandleConfigOpenedOnClient.
            if (!UsesLaunchPanels) return;
            if (!IsClientMode || config == null) return;

            config.PlayerCount = Mathf.Max(1, playerCount);
            config.DomainCount = Mathf.Clamp(domainCount, MinDomainsForGame, MaxSupportedDomains);

            config.AIDomains.Clear();
            if (placedAiDomains != null)
                foreach (var d in placedAiDomains)
                    config.AIDomains.Add((Domains)d);

            config.AIVessels.Clear();
            if (placedAiVessels != null)
                foreach (var v in placedAiVessels)
                    config.AIVessels.Add((VesselClassType)v);
            config.AIDifficulties.Clear();
            if (placedAiDifficulties != null)
                foreach (var d in placedAiDifficulties)
                    config.AIDifficulties.Add((AIDifficulty)d);
            config.SyncAIVesselSlots();

            RefreshTileVisibility();
            RefreshRoster();
            ShowAIDifficultyForEditedSeat();
        }

        /// <summary>Total seats a match holds, humans included. Nine since 2026-11-17 (Garrett: every game opens to
        /// nine vessels, at most three a team, Docs/ArcadeRestructure/PLAN.md); it was four.</summary>
        const int MaxMatchSeats = 9;

        /// <summary>The house size for an ARENA card (<see cref="SO_ArcadeGame.ArenaRules"/>): nine, as every card.
        /// <c>ArcadeConfigSyncManager.LobbySnapshot.MaxAiSlots</c> is sized against it (one seat is always the
        /// host, so eight AI slots).</summary>
        const int MaxArenaSeats = 9;

        /// <summary>
        /// How many seats Add AI (and a remembered roster) may fill on the open card: the card's own
        /// <see cref="SO_ArcadeGame.MaxSeats"/> under the house size - FOUR for an ordinary card and
        /// SIX for an arena card. The arena went to six seats in the card assets while this stayed
        /// a flat four, so the stepper offered six and Add AI refused the fourth bot.
        /// </summary>
        int MatchSeatCeiling
        {
            get
            {
                if (!_selectedGame) return MaxMatchSeats;
                int house = _selectedGame.ArenaRules ? MaxArenaSeats : MaxMatchSeats;
                if (config != null && config.DomainCount > 0)
                    house = Mathf.Min(house, SO_ArcadeGame.TeamSeatCap(config.DomainCount));
                return Mathf.Min(Mathf.Min(_selectedGame.MaxSeats, MaxSupportedPlayers), house);
            }
        }

        /// <summary>How many of the Jade→Ruby→Gold prefix the placed list needs (a Gold placement
        /// needs all three). Blue never occurs here - the tiles only offer real domains.</summary>
        static int DomainPrefixCount(List<Domains> placed)
        {
            int needed = 1;
            foreach (var d in placed)
                needed = Mathf.Max(needed, d == Domains.Gold ? 3 : d == Domains.Ruby ? 2 : 1);
            return needed;
        }

        /// <summary>Redraw the roster from the live config. Cheap; call it whenever either moves.</summary>
        void RefreshRoster()
        {
            // Host: every AI seat is a placement. Reconciled on every roster redraw because the
            // seat count moves from several directions (stepper, a guest joining or leaving, a
            // remembered roster) and each one lands here; a no-op when nothing moved.
            if (!IsClientMode && ReconcileAiPlacements())
                BroadcastRosterToClients();

            if (!_activePanel || config == null) return;

            int humans = CurrentPartyHumanCount;
            int total = Mathf.Max(humans, config.PlayerCount);

            // A guest draws only the AI the host PLACED. On the host every AI seat is a placement
            // (ReconcileAiPlacements), so "seats minus humans" beyond the placement list can only
            // be a guest-side miscount (a stale HumanCount or PlayerCount) - and drawing it made
            // balanced phantom bots, e.g. one the host had just kicked.
            if (IsClientMode)
                total = Mathf.Min(total, humans + config.AIDomains.Count);

            // Clients pass their (empty) placement list: placed AI are host-side state, so a
            // client's roster shows the synced seat count with the AI seats drawn EMPTY - honest,
            // since the client cannot see who the host placed where.
            _activePanel.RefreshRoster(gameData, total, humans, config.AIDomains,
                                       _readyCount, _localPlayerReady, !IsClientMode,
                                       _addAiArmed && !IsClientMode && !_weeklyChallengeLocked);

            // The seat line ("2 of 4") and each domain's open seat. A weekly challenge pins the seat
            // count, so it never shows an open seat; elsewhere every domain offers one while the
            // house has room, and only the host may fill it with an AI.
            int ceiling = MatchSeatCeiling;
            int spare = _weeklyChallengeLocked ? 0 : Mathf.Max(0, ceiling - total);
            _activePanel.SetSeatSummary(total, ceiling, spare, !IsClientMode && !_localPlayerReady);

            RefreshAIPreviewChips(total - humans);
            RefreshSeatLineup();

            // Every roster change (a domain pick, an AI placed or kicked) lands here, and the
            // one-team rule (Maelstrom, Riposte) reads the roster.
            RefreshStartAvailability();
        }

        /// <summary>
        /// A panel's own window was closed by its own controls - its X, or gamepad B. That window
        /// animating out is not the same event as the SESSION ending: the clients still have the
        /// modal open, and a satellite arena is still standing. Route it through the real close.
        /// </summary>
        void HandleHostModalClosed()
        {
            if (_closing) return;      // this close IS the one we started
            CloseAndNotifyClients();
        }

        void HandleReadyCountChanged(int readyCount, int totalExpected)
        {
            _readyCount = readyCount;
            RefreshRoster();
        }

        #endregion

        #region Mode preview (diorama + Test Flight)

        /// <summary>
        /// The preview definition for <paramref name="mode"/>, or null when the mode has none.
        /// Null is the ordinary answer: the arcade lists 42 games while only ~15 have a scene,
        /// and Maelstrom is excluded on principle (it draws OTHER modes, so it has no arena of
        /// its own to shrink).
        /// </summary>
        ModePreviewDefinitionSO ResolvePreviewDefinition(GameModes mode)
        {
            if (!previewLibrary)
                previewLibrary = Resources.Load<ModePreviewLibrarySO>(ModePreviewLibrarySO.ResourcePath);

            return previewLibrary ? previewLibrary.Resolve(mode) : null;
        }

        /// <summary>
        /// Arm the session for this card: bind it to the window, hand it the definition, and give
        /// it the hull the mode locks to. The window is the affordance - there is no separate
        /// button, because the thing you click to play is the thing the game plays in.
        /// </summary>
        int PreviewIntensity(SO_ArcadeGame game) =>
            previewFollowsIntensity && config != null ? config.Intensity : Mathf.Max(1, game ? game.MinIntensity : 1);

        void ArmPreviewForGame(SO_ArcadeGame game, ModePreviewDefinitionSO definition)
        {
            var window = ActivePreviewWindow;

            // A panel with no preview window is a designed state, not a fault: Maelstrom draws
            // OTHER modes, so it has no arena of its own to stand up and shows a clip instead.
            if (!window)
            {
                var idle = previewSession ? previewSession : _resolvedPreviewSession;
                if (idle) { idle.Stop(); idle.Detach(); }
                return;
            }

            var session = PreviewSession;
            if (!session)
            {
                // No session in the scene: the window still owes the player an answer, and the
                // honest one is the label - never a stale image or an empty frame.
                window.ShowUnavailable();
                return;
            }

            session.Attach(window);
            session.SetDrillNames(game ? game.DisplayName : null, ResolveModeVesselName(game));
            session.SetDefinition(definition && definition.CanTestFlight ? definition : null,
                                  ResolveModeVessel(game),
                                  PreviewIntensity(game),
                                  sparringPartner: game && game.MinPlayersAllowed >= 2);

            if (_activePanel is MinigameLaunchPanel minigamePanel)
            {
                // A weekly challenge shows no objective box at all - its ask is the briefing. Said
                // again here because the definition's line would put the box back every time the
                // preview re-arms, which an intensity change alone does.
                if (_weeklyChallengeLocked)
                    minigamePanel.HideObjective();
                else if (definition)
                    minigamePanel.BindObjective(definition.ObjectiveMetric, definition.ObjectiveText);
            }
        }

        /// <summary>
        /// This modal closed - by any route at all. Take the CONTENT down with the window.
        ///
        /// <para>Re-entrancy is safe: <c>_activePanel.Hide()</c> on a panel with a host modal
        /// calls <c>ModalWindowOut()</c> back, and by the time this runs <c>isOn</c> is already
        /// false, so that call returns immediately. The useful half of Hide - the preview window,
        /// the controls block, the objective box, the micro toast - has already run by then.</para>
        /// </summary>
        void HandleSelfClosed()
        {
            ShutDownPreview();
            if (_activePanel) _activePanel.Hide();
            if (vesselInfoPopup) vesselInfoPopup.Hide();

            // ...and the PARTY has to hear about it too, for exactly the reason the comment on
            // OnEnable gives about the content: one subscription on the modal's own close event
            // is the difference between "every route we thought of" and "every route". Only the
            // host's X went through CloseAndNotifyClients; gamepad B, ScreenSwitcher's
            // CloseAllModals (raised on freestyle ENTRY, so a host who flew left a phantom lobby
            // behind) and ForceCloseImmediate all ended at ModalWindowOut. The sync manager then
            // still believed its lobby was open and its commit guard was still latched, so the
            // host's NEXT card returned on the first line of CommitConfiguration and every guest
            // stayed pinned to the previous card with no way off it.
            //
            // Re-entrancy is safe: CloseAndNotifyClients is _closing-guarded, and the
            // ModalWindowOut inside it is a no-op once isOn is already false - which it is by the
            // time this event is raised, on every route that raises it.
            if (_launching || _closing) return;

            // The same two-instance gate every other lobby handler carries: the Maelstrom
            // window's copy of this component authors no panels and never opens a card, so it
            // must not speak for a lobby the ARCADE copy owns. Its own close reaching
            // NotifyConfigClosed would end the host's session from a window that was never in it.
            if (!UsesLaunchPanels) return;

            if (IsClientMode)
            {
                // A guest never broadcasts a close - the lobby is not theirs to end. And this
                // close was not the host's (that route is HandleConfigClosedOnClient, which runs
                // under _closing), so it is something local taking the window down - freestyle
                // entry, a screen sweep - and the guest is now out of a lobby the host still has
                // open. Forgetting which generation was drawn is what lets ReconcileClientLobby
                // put them back in.
                _appliedLobbyGeneration = 0;
                return;
            }

            CloseAndNotifyClients();
        }

        // True for exactly the span of the launch close. A launch is the one close that must NOT
        // broadcast "the config was dismissed" - the opposite of what just happened - and it goes
        // out through the same ModalWindowOut as every other route, so the routes can only be told
        // apart by the caller saying which one it is.
        bool _launching;

        /// <summary>
        /// Stop anything running in the window and let go of it. Reached from exactly TWO routes -
        /// the ✕ (<see cref="CloseAndNotifyClients"/>) and the modal being disabled.
        ///
        /// <para>This comment used to claim a third, "a launch", and that route does not exist:
        /// <see cref="HandleAllPlayersReady"/> closes through <c>ModalWindowOut</c>, which fades a
        /// CanvasGroup and never deactivates the GameObject, so <c>OnDisable</c> never fires. The
        /// window is taken down on that route by <see cref="HandlePreviewEnded"/> instead, off the
        /// session's own end event - which is the better place for it anyway, since it holds on
        /// every stop rather than on the ones the modal happens to hear about.</para>
        /// </summary>
        void ShutDownPreview()
        {
            UnsubscribeFromPreviewSession();

            var session = previewSession ? previewSession : _resolvedPreviewSession;
            if (session)
            {
                session.Stop();
                session.Detach();
            }

            var window = ActivePreviewWindow;
            if (window) window.Hide();
        }

        /// <summary>The scene's preview session, resolved once and cached.</summary>
        ModePreviewSession PreviewSession
        {
            get
            {
                if (previewSession)
                {
                    SubscribeToPreviewSession(previewSession);
                    return previewSession;
                }
                if (_resolvedPreviewSession) return _resolvedPreviewSession;

                // One lookup per modal lifetime, not per frame - this is the sanctioned shape
                // for a scene-singleton the inspector forgot, not a hot path.
                _resolvedPreviewSession = FindFirstObjectByType<ModePreviewSession>(FindObjectsInactive.Exclude);
                if (_resolvedPreviewSession) SubscribeToPreviewSession(_resolvedPreviewSession);
                return _resolvedPreviewSession;
            }
        }

        void SubscribeToPreviewSession(ModePreviewSession session)
        {
            if (!session || _previewSessionSubscribed) return;

            session.OnPreviewEnded += HandlePreviewEnded;
            session.OnObjectiveProgress += HandleObjectiveProgress;
            session.OnDrillGateChanged += RefreshStartAvailability;
            _previewSessionSubscribed = true;
        }

        void UnsubscribeFromPreviewSession()
        {
            if (!_previewSessionSubscribed) return;

            var session = previewSession ? previewSession : _resolvedPreviewSession;
            if (session)
            {
                session.OnPreviewEnded -= HandlePreviewEnded;
                session.OnObjectiveProgress -= HandleObjectiveProgress;
                session.OnDrillGateChanged -= RefreshStartAvailability;
            }
            _previewSessionSubscribed = false;
        }

        /// <summary>The single hull's display name, for the coach's {vessel} token; null when the
        /// card allows several (a line that names the vessel is then dropped, never guessed).</summary>
        static string ResolveModeVesselName(SO_ArcadeGame game) =>
            game != null && game.Vessels != null && game.Vessels.Count == 1 && game.Vessels[0]
                ? game.Vessels[0].Name
                : null;

        /// <summary>
        /// The hull a mode locks to, or <see cref="VesselClassType.Any"/> when it allows several
        /// (in which case the preview keeps whatever the player is already flying). Four of the
        /// live modes are single-vessel, and this is the list they already declare.
        /// </summary>
        static VesselClassType ResolveModeVessel(SO_ArcadeGame game)
        {
            if (game == null || game.Vessels == null || game.Vessels.Count != 1 || !game.Vessels[0])
                return VesselClassType.Any;

            return game.Vessels[0].Class;
        }

        /// <summary>
        /// A preview stopped - by the player clicking away, by the card changing, by entering
        /// freestyle, or by a LAUNCH. Whatever ended it, the arena is struck and the camera loan
        /// is returned, so <b>the window has nothing left to draw</b> and must come down here.
        ///
        /// <para>This method used to be empty, on the reasoning that "the modal never went
        /// anywhere, so there is nothing to restore". That answers the wrong question: the modal
        /// is not what was showing the arena - the RawImage is, and it stays enabled over a
        /// RenderTexture nothing renders into any more. The visible result is the launch panel
        /// sitting over live gameplay with a frozen picture of an arena that no longer exists.</para>
        ///
        /// <para>Taking it down HERE rather than at each stop site is the point: the window's
        /// visibility now follows the SESSION's lifetime, so it cannot depend on modal-close
        /// choreography. That mattered because <see cref="ShutDownPreview"/> - the only other
        /// caller of <c>Hide</c> - is reached from just two routes (the modal being disabled, and
        /// the ✕), and <b>neither fires on a launch</b>: <see cref="HandleAllPlayersReady"/> closes
        /// through <c>ModalWindowOut</c>, which fades a CanvasGroup and never deactivates the
        /// GameObject, so <c>OnDisable</c> never runs.</para>
        ///
        /// <para>Ordering is safe on every route, because a stop that is followed by a new state
        /// already re-asserts it AFTER the stop: a card change calls <c>ShowLoading</c> next, and
        /// a failed stand calls <c>ShowUnavailable</c> next (deliberately last, for exactly this
        /// reason). Hiding an already-hidden window is a no-op.</para>
        /// </summary>
        void HandlePreviewEnded(GameModes mode, ModePreviewOutcome outcome)
        {
            var window = ActivePreviewWindow;
            if (window) window.Hide();
        }

        // One beat, two views: the objective box pulses its counter and the micro toast pops a
        // "+N", off the same session event - which is what makes the pair teach. The flash wears
        // the LOCAL PLAYER'S DOMAIN colour, resolved live at each event (never snapshotted, per
        // the domain-sync rule) - change domain on the roster and the very next tick flashes the
        // new colour.
        void HandleObjectiveProgress(int delta, int total)
        {
            // A weekly challenge's box states the CHALLENGE, and the preview is the AI playing the
            // mode - letting its score tick that counter would show the player progress they have
            // not made, against an objective they have not started.
            if (_weeklyChallengeLocked) return;

            (_activePanel as MinigameLaunchPanel)?.NotifyObjectiveProgress(delta, total,
                                                                           ResolveDomainFlash());
        }

        /// <summary>
        /// The local player's live domain signal colour (<see cref="SO_ColorSet
        /// .GetDomainSignalColor"/> - the accessor every domain-tinted UI reads), or null to keep
        /// the authored colours when the theme is not resolvable.
        /// </summary>
        Color? ResolveDomainFlash()
        {
            var colorSet = gameData && gameData.ThemeManagerData ? gameData.ThemeManagerData.ColorSet : null;
            if (colorSet == null) return null;
            var domain = gameData.LocalPlayer != null ? gameData.LocalPlayer.Domain
                                                      : CosmicShore.Data.Domains.Blue;
            return colorSet.GetDomainSignalColor(domain);
        }

        #endregion

        #region Initialization helpers

        /// <summary>
        /// How many HUMANS are in this match, answered the SAME way on every peer.
        ///
        /// <para>It used to be answered two different ways, and the roster is
        /// <c>seats - humans = AI</c>, so the two peers drew different rosters: the host read
        /// Netcode's connected clients (ground truth) while a guest read
        /// <c>HostConnectionDataSO.PartyMembers</c> - the presence-lobby list, polled every 3s and
        /// very often 1 on a guest. A guest that thinks it is alone in a four-seat match draws
        /// three AI avatars, none of which the host ever asked for and none of which spawn: the
        /// backfill is <c>GameDataSO.RequestedAIBackfillCount</c>, computed host-side. Hence the
        /// host's count RIDES THE LOBBY (<c>LobbySnapshot.HumanCount</c>) and a client reads it
        /// back rather than deriving its own.</para>
        ///
        /// <para>The host's own read is <c>SpectatorSession.CountHumanClients</c>, not the raw
        /// connected-client count: a spectator is a Netcode client with no Player object, and
        /// counting one as a pilot removes an AI seat that the spawner then fills anyway.</para>
        /// </summary>
        int CurrentPartyHumanCount
        {
            get
            {
                var nm = NetworkManager.Singleton;
                if (nm != null && nm.IsServer)
                    return Mathf.Max(1, SpectatorSession.CountHumanClients(nm));

                // Guest: the host's own count, replicated with the open lobby.
                if (arcadeConfigSyncManager && arcadeConfigSyncManager.IsSpawned)
                {
                    var lobby = arcadeConfigSyncManager.CurrentLobby;
                    if (lobby.IsOpen && lobby.HumanCount > 0)
                        return lobby.HumanCount;
                }

                // Outside an open lobby there is nothing authoritative to read; the presence
                // list is the best available and only drives the arcade grid's own defaults.
                return hostConnectionData != null && hostConnectionData.PartyMembers != null
                    ? Mathf.Max(1, hostConnectionData.PartyMembers.Count)
                    : 1;
            }
        }

        // ── Weekly challenge lock ───────────────────────────────────────────────
        //
        // Set by OpenForWeeklyChallenge and consumed by the very next SetSelectedGame, which then
        // latches _weeklyChallengeLocked for the life of that modal session. Two flags rather than
        // one because OpenFor -> SetSelectedGame is the only ordering that can distinguish "this
        // card was opened AS the weekly challenge" from "this card happens to be the weekly
        // challenge's mode and the player picked it off the grid" - the second must stay fully
        // configurable.
        bool _pendingWeeklyChallenge;
        int _weeklyChallengeIntensity = 1;
        Domains _weeklyChallengeDomain = Domains.Jade;
        string _weeklyChallengeObjective = "";
        bool _weeklyChallengeLocked;

        [SerializeField, Tooltip("The weekly challenge's leaderboard window, opened by the " +
                                 "leaderboard button on a challenge card. Left empty it is found " +
                                 "in the scene on first use.")]
        WeeklyChallengeLeaderboardModal leaderboardModal;

        /// <summary>True while this modal session is configuring the weekly challenge.</summary>
        public bool IsWeeklyChallengeSession => _weeklyChallengeLocked;

        void InitializeConfigFromGameDefaults(SO_ArcadeGame game)
        {
            // Clamp default intensity to what the player has actually unlocked
            var progressionService = GameModeProgressionService.Instance;
            int maxUnlocked = progressionService != null
                ? progressionService.GetMaxUnlockedIntensity(game.Mode)
                : game.MaxIntensity;

            // The card re-opens on the intensity it was last LAUNCHED at from this machine
            // (LaunchPreferenceStore), clamped to the card's range and to what this player has
            // unlocked - a never-launched card opens on its minimum exactly as before.
            LaunchPreferenceStore.TryGet(game.Mode, out var remembered);
            int rememberedIntensity = remembered.HasHostTerms ? remembered.Intensity : 0;

            config.Intensity   = _weeklyChallengeLocked
                // The challenge's intensity is the same ask for every player, so it is NOT
                // clamped to what this player has unlocked - the weekly challenge is a curated
                // invitation into a mode, and an unlock gate would make two players in the same
                // week face different objectives.
                ? Mathf.Clamp(_weeklyChallengeIntensity, game.MinIntensity, game.MaxIntensity)
                : LaunchPreferenceRules.ResolveIntensity(
                    rememberedIntensity, game.MinIntensity, game.MaxIntensity, maxUnlocked);

            ApplyOpeningIntensity(game, maxUnlocked);   // a one-shot rung asked for by the opener (ToyCrossingOffer)

            // An arena card has no intensity row: it always plays the one arena intensity, whatever was remembered or
            // unlocked (ResolveIntensity would clamp it to a player's unlocked ceiling, which can sit below it).
            if (game.ArenaRules) config.Intensity = SO_ArcadeGame.ArenaIntensity;

            // The AI difficulty it was last launched with, or the default (Medium) the first time
            // and for a record saved before difficulty existed. The weekly challenge pins it to
            // the default like the rest of its terms: every player in a week faces the same ask.
            config.AIDifficulty = _weeklyChallengeLocked
                ? AIDifficultyRules.Default
                : AIDifficultyRules.Resolve(remembered.HasHostTerms ? remembered.AIDifficulty : default);

            // Humans only: the card opens with no AI of the host's choosing (by design call,
            // 2026-08-27) - the host seats every further bot by hand through Add AI. Seats the
            // card's MINIMUM still owes beyond the humans are PLACED domain-balanced by
            // ReconcileAiPlacements (below, and on every roster redraw) and then stay put: a
            // visible, kickable seat rather than an auto seat that re-balanced on every redraw.
            config.AIDomains.Clear();
            config.AIVessels.Clear();
            config.AIDifficulties.Clear();
            config.AIPlacedByHand.Clear();
            _addAiArmed = false;
            if (vesselInfoPopup) vesselInfoPopup.Hide();   // it described the previous card's seat
            // The weekly challenge seats the card's MINIMUM - it is a personal objective, and every
            // extra seat is one more pilot competing for the same crystals. The party's humans
            // still win the clamp below (a fact on the ground beats a preference).
            config.PlayerCount = Mathf.Max(game.MinPlayersAllowed, CurrentPartyHumanCount);

            // Quest-graph funnel (FTUE first orientation): pin the intensity and default the
            // player count — for the TUTORIAL mode only, never a newly unlocked one.
            if (QuestArcadeConstraints.AppliesTo(game.Mode))
            {
                if (QuestArcadeConstraints.ForcedIntensity > 0)
                    config.Intensity = Mathf.Clamp(QuestArcadeConstraints.ForcedIntensity, game.MinIntensity, game.MaxIntensity);
                if (QuestArcadeConstraints.ForcedPlayerCount > 0)
                    config.PlayerCount = Mathf.Clamp(QuestArcadeConstraints.ForcedPlayerCount,
                        Mathf.Max(game.MinPlayersAllowed, CurrentPartyHumanCount),
                        Mathf.Min(game.MaxSeats, MaxSupportedPlayers));
            }

            SyncGameDataConfig();
        }

        void InitializeGameMetaView(SO_ArcadeGame game)
        {
            if (selectedGameName)
                selectedGameName.text = game.DisplayName;

            if (selectedGameDescription)
                selectedGameDescription.text = game.Description;

            if (selectedGameFavoriteIcon)
                selectedGameFavoriteIcon.Favorited = FavoriteSystem.IsFavorited(game.Mode);

            if (_activePanel)
            {
                _activePanel.Bind(game, config != null ? config.Intensity : game.MinIntensity);
                _activePanel.RefreshFavorite(FavoriteSystem.IsFavorited(game.Mode));
            }

            // The session drives the window through its three states - 'LEVEL PREVIEW NOT
            // AVAILABLE' (no definition, or the build failed), 'LOADING' (the arena standing
            // up), and live (the mode already playing under AI until the player taps in).
            // Every card lands in exactly one of those; the video path is gone, so nothing
            // stale, white, or leaked-through can ever draw in the frame.
            ArmPreviewForGame(game, ResolvePreviewDefinition(game.Mode));
        }

        void InitializeConfigControls(SO_ArcadeGame game)
        {
            var progressionService = GameModeProgressionService.Instance;

            var intensityRow = ActiveIntensityButtons;
            for (int i = 0; i < intensityRow.Count; i++)
            {
                var button = intensityRow[i];
                if (!button) continue;

                int level = i + 1;
                button.SetIntensityLevel(level);

                bool active = level >= game.MinIntensity && level <= game.MaxIntensity;

                // Weekly challenge: only the challenge's own intensity is offered. Deactivating the
                // rest rather than disabling the row keeps the pinned number readable as a choice
                // that has already been made.
                if (_weeklyChallengeLocked)
                    active = level == config.Intensity;

                button.SetActive(active);

                // Lock intensities the player hasn't unlocked — and, during the quest-graph
                // funnel, every intensity except the forced one (FTUE first orientation).
                // A weekly challenge's pinned level is never drawn locked: the challenge names it,
                // so it is the one level this card is certainly playing.
                if (active && !_weeklyChallengeLocked)
                {
                    bool unlocked = progressionService == null
                                    || progressionService.IsIntensityUnlocked(game.Mode, level);
                    if (QuestArcadeConstraints.IsIntensityBlocked(game.Mode, level))
                        unlocked = false;
                    button.SetLocked(!unlocked);
                    if (!unlocked) button.SetLockedGoal(LockedIntensityGoal(game, level));
                }

                button.SetSelected(active && level == config.Intensity);
            }

            // Player count - enforce minimum = party size so host can't select
            // fewer total players than there are humans in the lobby. The floor is what the card
            // needs (MinSeatsFor), not the count it opens with.
            int effectiveMin = MinSeatsFor(game);
            int pcMax = Mathf.Min(game.MaxSeats, MaxSupportedPlayers);

            // Pinned for the weekly challenge: min == max, so the stepper renders with both arrows
            // disabled by its own bounds logic and there is no second code path to keep in step.
            if (_weeklyChallengeLocked)
                pcMax = effectiveMin;

            if (pcStepper)
                pcStepper.Initialize(effectiveMin, pcMax, config.PlayerCount);

            // Domain count stepper - max bound depends on current PC (DC <= PC);
            // min bound is the per-game minimum (2 for opposing-team modes like Joust).
            if (dcStepper)
                dcStepper.Initialize(MinDomainsForGame, ComputeMaxDomainCount(), config.DomainCount);
        }

        int ComputeMaxDomainCount()
        {
            // DC <= PC, capped at the hard max and at the per-game MaxDomainsAllowed
            // (modes with a fixed team shape - e.g. Astro League - pin this to 2). Fall
            // back to the hard max when PC isn't set yet (ResetState leaves it 0), and
            // never drop below the per-game minimum.
            int pc = config != null && config.PlayerCount > 0 ? config.PlayerCount : MaxSupportedDomains;
            int gameMax = _selectedGame
                ? Mathf.Clamp(_selectedGame.MaxDomainsAllowed, MinDomains, MaxSupportedDomains)
                : MaxSupportedDomains;
            int max = Mathf.Min(Mathf.Min(pc, MaxSupportedDomains), gameMax);
            return Mathf.Max(max, MinDomainsForGame);
        }

        int ComputeDefaultDomainCount() =>
            Mathf.Clamp(DefaultDomainCount, MinDomainsForGame, ComputeMaxDomainCount());

        /// <summary>
        /// The hulls the carousel offers: EVERY hull the card lists. A card's <c>Vessels</c> list
        /// is the authority on what a mode admits - an arcade card pins its one hull whether or
        /// not the pilot has bought it in the Hangar (<see cref="ResolveModeVessel"/> never asks),
        /// so an arena card that consulted <see cref="SO_Vessel.IsLocked"/> made the same hull
        /// flyable on a Rampage card and hidden on the Regatta card. With six of the eight class
        /// assets authored locked and the commerce surfaces de-scoped, that filter left exactly
        /// Squirrel and Scarab in every arena carousel. The hangar lock gates the HANGAR.
        /// </summary>
        void BuildAvailableShips(SO_ArcadeGame game)
        {
            _availableShips.Clear();

            if (!game || game.Vessels == null) return;

            // In fleet order (the Hangar's list), so the same vessels lead the carousel as lead the Hangar.
            _availableShips.AddRange(FleetOrderSO.Sort(game.Vessels.Where(s => s != null), s => s.Class));
        }

        void InitializeDefaultShipFromAvailable()
        {
            if (_availableShips.Count == 0)
            {
                // With a null ship, SyncGameDataShip silently launches the DOLPHIN class —
                // a vessel the player may not even own. Scream so this mis-state (every
                // vessel of the game's roster locked) is never diagnosed from gameplay.
                Debug.LogError($"[ArcadeConfigModal] '{(_selectedGame ? _selectedGame.DisplayName : "?")}' has NO unlocked vessels — " +
                               "the launch will fall back to the Dolphin class. Check vessel lock state (starter Squirrel should be unlocked).");
                SetSelectedShipInternal(null);
                return;
            }

            SO_Vessel chosen = null;

            // 0) the hull this pilot last pressed ready with ON THIS CARD - the arena's carousel
            //    re-opens on it (still to be confirmed; the per-session gate is the design).
            //    A single-hull card resolves to its one hull either way.
            if (_selectedGame && LaunchPreferenceStore.TryGet(_selectedGame.Mode, out var remembered)
                && remembered.HasPilotChoice && remembered.Vessel != VesselClassType.Random)
                chosen = _availableShips.FirstOrDefault(s => s.Class == remembered.Vessel);

            // 1) the hull last selected anywhere this session
            if (!chosen && gameData && gameData.selectedVesselClass)
            {
                var prevType = gameData.selectedVesselClass.Value;
                if (prevType != VesselClassType.Any && prevType != VesselClassType.Random)
                    chosen = _availableShips.FirstOrDefault(s => s.Class == prevType);
            }

            // 2) saved loadout vessel type
            if (!chosen && _selectedGame)
            {
                var loadout   = LoadoutSystem.LoadGameLoadout(_selectedGame.Mode, _selectedGame.IsMultiplayer).Loadout;
                var loadoutVT = loadout.VesselType;

                if (loadoutVT != VesselClassType.Random)
                    chosen = _availableShips.FirstOrDefault(s => s.Class == loadoutVT);
            }

            // 3) Dolphin is the default ship
            if (!chosen)
                chosen = _availableShips.FirstOrDefault(s => s.Class == VesselClassType.Dolphin);

            // 4) fallback
            if (!chosen)
                chosen = _availableShips[0];

            // 5) ARENA: never open on a hull another pilot already holds.
            if (IsHullHeldByOtherPilot(chosen.Class))
            {
                var free = _availableShips.FirstOrDefault(s => !IsHullHeldByOtherPilot(s.Class));
                if (free) chosen = free;
            }

            _availableShipIndex = _availableShips.IndexOf(chosen);
            SetSelectedShipInternal(chosen);
        }

        #endregion

        #region Vessel picker (Arena)

        /// <summary>
        /// Redraw the active panel's vessel picker, if it has one: the local pilot's own hull, or the selected
        /// AI seat's (<see cref="_vesselSeat"/>). An AI seat that can no longer be edited here (kicked, moved off
        /// this pilot's team, a card without the picker) hands the panel back to the pilot's own hull.
        /// </summary>
        void RefreshVesselPicker()
        {
            if (_activePanel is not ArenaLaunchPanel arena) return;

            if (_vesselSeat != OwnVesselSeat && !MaySelectAiSeat(_vesselSeat))
            {
                _vesselSeat = OwnVesselSeat;
                MarkEditedSeat();
            }

            // An AI selected for its difficulty alone (no hull to pick for it here) leaves the strip on the pilot's own hull.
            if (_vesselSeat != OwnVesselSeat && MayEditAiSeat(_vesselSeat))
            {
                int ordinal = _vesselSeat;
                var seatDomain = config.AIDomains[ordinal];
                var hull = AIHullSeating.SeatHull(OpponentHull, seatDomain, HumanDomains(), config.AIVesselAt(ordinal));
                var shown = CardVessel(hull);
                arena.ShowSeatVessel(shown, seatDomain.ToString(), _availableShips.Count > 1);
                var taken = TakenHullsForAiSeat(ordinal);
                arena.ShowHullStrip(_availableShips, shown ? _availableShips.FindIndex(v => v && v.Class == shown.Class) : -1,
                                    v => taken.Contains(v.Class), confirmed: false);
                RefreshSeatLineup();     // the seat the strip picks for is lit, and stands on its new hull
                return;
            }

            var ship = _availableShipIndex >= 0 && _availableShipIndex < _availableShips.Count
                ? _availableShips[_availableShipIndex]
                : null;
            arena.ShowVessel(ship, _availableShips.Count > 1, _vesselConfirmed, canChange: !_localPlayerReady);
            arena.ShowHullStrip(_availableShips, _availableShipIndex,
                                v => IsHullHeldByOtherPilot(v.Class), _vesselConfirmed);
            RefreshSeatLineup();
            DrawVesselSelection();   // the Vessels row and, in Squad mode, the chosen squad over the seat caption
        }

        /// <summary>A tap on the hull strip: show that hull, unless the pick is already made, a claim
        /// is in flight, or another pilot holds it (the tile refuses that tap itself). With an AI seat
        /// selected it asks the host to put that AI in the hull instead.</summary>
        void HandleVesselPickRequested(int index)
        {
            if (_vesselSeat != OwnVesselSeat)
            {
                if (index >= 0 && index < _availableShips.Count && _availableShips[index])
                    RequestAiSeatVessel(_vesselSeat, _availableShips[index].Class);
                return;
            }

            if (_vesselConfirmed || ArenaHullClaimPending || !MayChooseOwnHullNow()) return;
            if (index < 0 || index >= _availableShips.Count || index == _availableShipIndex) return;
            if (IsHullHeldByOtherPilot(_availableShips[index].Class)) return;

            _availableShipIndex = index;
            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
            SetSelectedShipInternal(_availableShips[_availableShipIndex]);
            RefreshVesselPicker();
        }

        void HandleVesselCycleRequested(int direction)
        {
            if (_vesselSeat != OwnVesselSeat)
            {
                RequestAiSeatCycle(_vesselSeat, direction);
                return;
            }

            if (TryStepSquad(direction)) return;   // Squad mode: the arrows step the saved squads
            if (_vesselConfirmed || _availableShips.Count == 0) return;
            if (ArenaHullClaimPending || !MayChooseOwnHullNow()) return;

            int count = _availableShips.Count;
            // Step past hulls another pilot already holds (arena cards only - a no-op otherwise).
            // At most one lap: if every other hull is held, the carousel stays where it is.
            for (int step = 0; step < count; step++)
            {
                _availableShipIndex = ((_availableShipIndex + direction) % count + count) % count;
                if (!IsHullHeldByOtherPilot(_availableShips[_availableShipIndex].Class)) break;
            }

            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
            SetSelectedShipInternal(_availableShips[_availableShipIndex]);
            RefreshVesselPicker();
        }

        void HandleVesselConfirmRequested()
        {
            // An AI's pick lands as it is made; only the pilot's own hull is claimed.
            if (_vesselSeat != OwnVesselSeat) return;
            if (TryDealFromChosenSquad()) return;   // Squad mode: SELECT deals one of the squad's vessels
            if (_vesselConfirmed || ArenaHullClaimPending || !MayChooseOwnHullNow()) return;
            if (_availableShipIndex < 0 || _availableShipIndex >= _availableShips.Count) return;

            // ARENA: a hull is flown by one pilot, so SELECT VESSEL is a CLAIM the server
            // arbitrates (Player.NetArenaHullClaim) - two pilots can press it on one hull in the
            // same frame. The confirmation lands when this pilot's own claim does
            // (TickArenaHullClaim); a refusal steps the carousel to the next free hull.
            if (TryBeginArenaHullClaim(_availableShips[_availableShipIndex])) return;

            ConfirmVesselNow();
        }

        /// <summary>CHANGE: take the pilot's claim back so they can pick another hull. Only their own hull, and only
        /// while they are not ready - a ready pilot's hull is part of what the others are waiting on.</summary>
        void HandleVesselChangeRequested()
        {
            if (_vesselSeat != OwnVesselSeat || !_vesselConfirmed || _localPlayerReady) return;
            // A dealt or drafted hull is not taken back: only Pick lets a pilot change their mind.
            if (SelectionMode != VesselSelectionMode.Pick) return;

            _vesselConfirmed = false;
            ReleaseArenaHullClaim();
            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
            RefreshVesselPicker();
            RefreshStartAvailability();
        }

        void ConfirmVesselNow()
        {
            if (_availableShipIndex < 0 || _availableShipIndex >= _availableShips.Count) return;

            _vesselConfirmed = true;
            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.Confirmed);

            // Re-assert the pick: the local player's NetDefaultVesselType is owner-written and
            // this is the moment the pilot actually committed to it.
            SetSelectedShipInternal(_availableShips[_availableShipIndex], commit: true);
            RefreshVesselPicker();
            RefreshStartAvailability();
        }

        // ── Arena hull claims (SO_ArcadeGame.ArenaRules) ─────────────────────────────────────
        //
        // On an arena card every hull is flown by exactly ONE pilot, human or AI. The humans settle
        // it here, in the lobby, before anybody spawns: SELECT VESSEL asks the server to hold the
        // hull for this pilot (Player.NetArenaHullClaim, server-write, so a contested press has
        // exactly one winner), and every pilot's carousel steps over a hull somebody else holds.
        // The AI is dealt from what is left at spawn (ServerPlayerVesselInitializerWithAI), and
        // the spawner re-checks as a backstop for any path that never came through this lobby.

        const float ArenaHullClaimTimeoutSeconds = 3f;

        VesselClassType _pendingHullClaim = VesselClassType.Random;
        float _pendingHullClaimDeadline;

        bool ArenaHullsExclusive => _selectedGame && _selectedGame.ArenaRules;

        bool ArenaHullClaimPending => _pendingHullClaim != VesselClassType.Random;

        /// <summary>The local human's own Player, without the stale-cache warning
        /// <see cref="ResolveLocalOwnedPlayer"/> logs - this one is read every frame.</summary>
        Player LocalOwnedPlayerQuiet()
        {
            if (gameData != null && gameData.LocalPlayer is Player cached && cached
                && cached.IsOwner && !cached.IsInitializedAsAI)
                return cached;

            var nm = NetworkManager.Singleton;
            var playerObj = nm != null ? nm.LocalClient?.PlayerObject : null;
            return playerObj != null && playerObj.TryGetComponent<Player>(out var resolved) && resolved.IsOwner
                ? resolved
                : null;
        }

        /// <summary>True when an arena card is open and ANOTHER pilot holds <paramref name="hull"/>.</summary>
        bool IsHullHeldByOtherPilot(VesselClassType hull)
        {
            if (!ArenaHullsExclusive || gameData == null) return false;

            var self = LocalOwnedPlayerQuiet();
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                if (players[i] is not Player p || !p || p == self || !p.IsSpawned) continue;
                if (p.ArenaHullClaim == hull) return true;
            }

            // In a draft an AI's hull is as final as a pilot's: it was its turn, and it picked.
            return SelectionMode == VesselSelectionMode.Draft && config != null && config.AIVessels.Contains(hull);
        }

        /// <summary>
        /// Starts a claim when this is an arena card with a networked local pilot. False means no
        /// contest is possible and the caller confirms at once.
        /// </summary>
        bool TryBeginArenaHullClaim(SO_Vessel ship)
        {
            if (!ArenaHullsExclusive || !ship) return false;

            var self = LocalOwnedPlayerQuiet();
            if (!self || !self.IsSpawned) return false;

            if (IsHullHeldByOtherPilot(ship.Class))
            {
                if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
                StepToFreeHull();
                return true;
            }

            if (self.ArenaHullClaim == ship.Class) return false;   // already ours: confirm now

            _pendingHullClaim = ship.Class;
            _pendingHullClaimDeadline = Time.unscaledTime + ArenaHullClaimTimeoutSeconds;
            self.RequestArenaHullClaim(ship.Class);
            return true;
        }

        /// <summary>
        /// Per frame, while an arena card is open: land a pending claim, step off a hull somebody
        /// else just took, and keep this pilot's claim released while they have not confirmed.
        /// </summary>
        void TickArenaHullClaim()
        {
            if (!ArenaHullsExclusive || !_activePanel || _availableShips.Count == 0) return;

            var self = LocalOwnedPlayerQuiet();

            if (ArenaHullClaimPending)
            {
                if (self && self.ArenaHullClaim == _pendingHullClaim)
                {
                    _pendingHullClaim = VesselClassType.Random;
                    ConfirmVesselNow();
                    return;
                }

                bool refused = IsHullHeldByOtherPilot(_pendingHullClaim);
                if (refused || Time.unscaledTime > _pendingHullClaimDeadline)
                {
                    _pendingHullClaim = VesselClassType.Random;
                    if (refused) StepToFreeHull();
                }
                return;
            }

            // Not yet confirmed and another pilot has just taken the hull on show: move off it so
            // the carousel never offers something SELECT cannot grant.
            if (!_vesselConfirmed && _availableShipIndex >= 0 && _availableShipIndex < _availableShips.Count &&
                IsHullHeldByOtherPilot(_availableShips[_availableShipIndex].Class))
                StepToFreeHull();
        }

        /// <summary>Move the carousel to the next hull nobody else holds (one lap at most).</summary>
        void StepToFreeHull()
        {
            int count = _availableShips.Count;
            if (count == 0) return;

            int start = Mathf.Clamp(_availableShipIndex, 0, count - 1);
            for (int step = 1; step <= count; step++)
            {
                int i = (start + step) % count;
                if (IsHullHeldByOtherPilot(_availableShips[i].Class)) continue;
                if (i == _availableShipIndex) return;
                _availableShipIndex = i;
                SetSelectedShipInternal(_availableShips[i]);
                RefreshVesselPicker();
                return;
            }
        }

        /// <summary>Give back this pilot's arena claim (card opened, closed, or launched).</summary>
        void ReleaseArenaHullClaim()
        {
            _pendingHullClaim = VesselClassType.Random;
            var self = LocalOwnedPlayerQuiet();
            if (self && self.IsSpawned && self.ArenaHullClaim != VesselClassType.Random)
                self.RequestArenaHullClaim(VesselClassType.Random);
        }

        /// <summary>
        /// The ONE place Start's availability is decided, so the weekly-challenge lock and the
        /// Arena's vessel gate cannot disagree about it: both conditions are read here, and every
        /// path that could change either calls this rather than the panel directly.
        /// </summary>
        void RefreshStartAvailability()
        {
            if (!_activePanel) return;

            if (RequiresVesselConfirmation && !_vesselConfirmed)
            {
                _activePanel.SetStartAvailable(false, "Claim a hull to start.");
                return;
            }

            if (IsOneTeamLobby())
            {
                _activePanel.SetStartAvailable(false, oneTeamStartReason);
                return;
            }

            if (SelectionHoldsStart(out var selectionReason))
            {
                _activePanel.SetStartAvailable(false, TemplateText.Fill(selectionReason));
                return;
            }

            // The microgame's first Lesson is forced (TRAINING_PLAN D2): Play opens the moment the
            // Mentor starts. The caption is authored in the drill library.
            var session = previewSession ? previewSession : _resolvedPreviewSession;
            if (session && session.DrillHoldsPlay)
            {
                _activePanel.SetStartAvailable(false, session.DrillHoldCaption);
                return;
            }

            // A SPENT challenge still opens - that is the point. Today's run is gone, so Start is
            // dead, but everything else the window shows (the objective, this week's mode, and the
            // leaderboard the button beside it opens) is still worth reading. Closing the card
            // outright, which is what it used to do, made the board unreachable between runs.
            var service = WeeklyChallengeService.Instance;
            bool canStart = !_weeklyChallengeLocked || service == null || service.CanAttempt;

            // Deliberately NO countdown in the reason. It is written once, when the card opens,
            // and a modal can sit open for minutes - a ticking value that does not tick is worse
            // than no value. The card in the grid behind this one already counts down.
            _activePanel.SetStartAvailable(canStart,
                canStart ? null
                : service != null && service.CompletedThisWeek
                    ? "Completed - beat your time tomorrow."
                    : "Played today - come back tomorrow.");
        }

        #endregion

        #region Domain selection via DomainInfoData

        void InitializeDomainSelection()
        {
            // Jade is the ordinary default AND what MenuServerPlayerVesselInitializer resets every
            // player to on spawn, so it is the one value that is already true without asking.
            var domain = _weeklyChallengeLocked ? _weeklyChallengeDomain : Domains.Jade;

            if (config != null)
                config.SelectedDomain = domain;

            // A pinned domain other than Jade has to be REQUESTED, not just shown selected: the
            // tiles reflect Player.NetDomain, and highlighting one without the server round trip
            // is exactly the "UI claims a domain the server never got" case HandleDomainSelected
            // refuses to create.
            if (_weeklyChallengeLocked && domain != Domains.Jade)
            {
                var player = ResolveLocalOwnedPlayer();
                if (player != null) player.RequestSetDomain_ServerRpc(domain);
                else
                    CSDebug.LogError($"[ArcadeConfigModal] Weekly challenge domain '{domain}' DROPPED " +
                                   "- no owned local Player resolved. The run would be flown on " +
                                   "whatever domain the player already had.");
            }

            RefreshTileVisibility();
        }

        /// <summary>
        /// Resolves the local human's own Player for owner-writes (domain pick RPC,
        /// vessel type). Primary source is gameData.LocalPlayer; falls back to
        /// NetworkManager.LocalClient.PlayerObject because LocalPlayer can be null or
        /// stale on a client whose menu pair-init hasn't completed (game→menu return),
        /// or after RemovePlayerData's Players[0] repair pointed it at another player
        /// (on the host that can even be an AI, which shares the host's client id -
        /// hence the IsInitializedAsAI guard).
        /// Returns null only when no owned Player exists - callers must treat that as
        /// an error, not skip silently: a swallowed pick leaves the player on a stale
        /// domain for the whole next game while the tile UI claims otherwise.
        /// </summary>
        Player ResolveLocalOwnedPlayer()
        {
            if (gameData != null
                && gameData.LocalPlayer is Player cached
                && cached.IsOwner && !cached.IsInitializedAsAI)
                return cached;

            var nm = NetworkManager.Singleton;
            var playerObj = nm != null ? nm.LocalClient?.PlayerObject : null;
            if (playerObj != null && playerObj.TryGetComponent<Player>(out var resolved) && resolved.IsOwner)
            {
                CSDebug.LogWarning("[ArcadeConfigModal] gameData.LocalPlayer was null/stale - " +
                                 "resolved local Player via NetworkManager.LocalClient instead.");
                return resolved;
            }

            return null;
        }

        void HandleDomainSelected(Domains domain)
        {
            // The challenge's terms are not negotiable. The tiles are already non-interactable, so
            // this only catches a tap that arrives some other way (a gamepad Submit landing on a
            // dimmed tile, a stray inspector onClick).
            if (_weeklyChallengeLocked) return;

            // Armed Add AI mode captures the tap: the tile names WHERE the bot goes, not where
            // the local player goes. Host-only by construction (_addAiArmed can only arm on the
            // host), and the mode stays armed so several taps place several bots - the toggle
            // is the off switch.
            if (_addAiArmed && !IsClientMode)
            {
                AddAiToDomain(domain);
                return;
            }

            // Resolve BEFORE touching any UI state: if the pick cannot reach the server,
            // the tile must not highlight - the UI shown to the player always matches the
            // server's truth (chip movement is already NetDomain-event-driven).
            var player = ResolveLocalOwnedPlayer();
            if (player == null) { ParkDomainPick(domain); return; }   // sent once the Player resolves (E-9befe1d612)
            _hasPendingDomainPick = false;   // this pick supersedes a parked one

            if (config != null)
                config.SelectedDomain = domain;

            // Request a server-authoritative domain update for the local player.
            // The chip movement is purely event-driven - Player.NetDomain.OnValueChanged
            // fires on every client (including the host) and triggers the surgical
            // reparent in HandlePlayerDomainChanged. No refresh-everything-each-event.
            player.RequestSetDomain_ServerRpc(domain);

            SyncGameDataDomain();
            RefreshTileVisibility();
        }

        // ── Per-player chip lifecycle ─────────────────────────────────────────
        // One DomainAvatarChip is instantiated per human player when the modal
        // opens, parented to the Blue tile's strip. Each player's own chip is
        // reparented to whichever tile they pick on NetDomain.OnValueChanged.
        // Chips are destroyed on modal close.

        readonly Dictionary<Player, DomainAvatarChip> _playerChips = new();
        readonly Dictionary<Player, NetworkVariable<Domains>.OnValueChangedDelegate> _domainHandlers = new();
        bool _watchingPlayerSpawnEvent;

        void SpawnChipsForAllPlayers()
        {
            DespawnAllChips();
            if (gameData == null) return;

            if (chipPrefab == null)
            {
                CSDebug.LogWarning("[DomainPicker] Chip Prefab is not wired on ArcadeGameConfigureModal - cannot spawn chips.");
                return;
            }

            ClearStaleChipsFromAllStrips();

            ulong localId = NetworkManager.Singleton ? NetworkManager.Singleton.LocalClientId : 0UL;
            var dataService = PlayerDataService.Instance;

            foreach (var ip in gameData.Players)
            {
                if (ip is Player p && !p.NetIsAI.Value)
                    SpawnChipForPlayer(p, localId, dataService);
            }

            // Late-joiner support - new humans get a chip as soon as their Player object replicates.
            if (gameData.OnPlayerNetworkSpawnedUlong != null && !_watchingPlayerSpawnEvent)
            {
                gameData.OnPlayerNetworkSpawnedUlong.OnRaised += HandlePlayerSpawnedDuringModal;
                _watchingPlayerSpawnEvent = true;
            }

            // ClearStaleChipsFromAllStrips above removes EVERY chip under a strip, AI included -
            // it cannot tell one apart from a hand-placed leftover, and should not have to. So the
            // AI chips are rebuilt here rather than left to whichever call happened to run last.
            if (config != null)
                RefreshAIPreviewChips(Mathf.Max(0, config.PlayerCount - CurrentPartyHumanCount));
        }

        void SpawnChipForPlayer(Player p, ulong localId, PlayerDataService dataService)
        {
            if (p == null || _playerChips.ContainsKey(p)) return;

            var startTile = FindTileForDomain(p.NetDomain.Value) ?? FindTileForDomain(Domains.Jade);
            if (startTile == null || startTile.AvatarStripTransform == null)
            {
                CSDebug.LogWarning($"[DomainPicker] No suitable tile (or strip) found for player {p.Name} - chip not spawned.");
                return;
            }

            var chip = Instantiate(chipPrefab, startTile.AvatarStripTransform);
            Sprite sprite = dataService != null ? dataService.GetAvatarSprite(p.NetAvatarId.Value) : null;
            bool isLocal = p.OwnerClientId == localId;
            chip.Set(sprite, isLocal);
            chip.SetLabel(p.Name, SeatRole(isLocal, p.OwnerClientId == NetworkManager.ServerClientId));
            _playerChips[p] = chip;

            // Hook for future domain changes - closure captures the player so we know
            // whose chip to move when this fires.
            NetworkVariable<Domains>.OnValueChangedDelegate handler =
                (_, newDomain) => HandlePlayerDomainChanged(p, newDomain);
            p.NetDomain.OnValueChanged += handler;
            _domainHandlers[p] = handler;

            // The local pilot's own row takes the shared vessel panel back from an AI seat.
            if (isLocal) MarkEditedSeat();
        }

        readonly List<DomainAvatarChip> _aiChips = new();

        // What the AI chips currently show, so a RefreshRoster that changes nothing does not
        // destroy and re-roll them - chips that reshuffle their avatars on every refresh read
        // as the roster changing when it has not. Cleared with the chips.
        string _aiChipSignature;

        /// <summary>
        /// Show the AI the match will seat, as chips under the domain each will actually join.
        ///
        /// <para>The bots do not exist yet - <c>ServerPlayerVesselInitializerWithAI</c> spawns them
        /// in the game scene from <c>GameDataSO.RequestedAIBackfillCount</c> - so these are a
        /// PREVIEW of a roster, not a view of one. That is exactly why the placement runs the
        /// spawner's own <c>GetBalancedDomain</c> over the same counts it will use: a preview that
        /// distributed them its own way would be a promise the match then breaks.</para>
        ///
        /// <para>The avatar is random per chip because a bot has no profile to read one from, and
        /// four seats showing icon 0 read as one player repeated.</para>
        /// </summary>
        void RefreshAIPreviewChips(int aiCount)
        {
            if (chipPrefab == null || gameData == null) return;

            // The LIVE domain count off the config, never gameData.RequestedDomainCount - that
            // is only written at commit, so reading it here placed every chip against a stale
            // count (its default of 1 made the active set [Jade] alone: every AI under one tile).
            int domainCount = config != null ? config.DomainCount : DefaultDomainCount;
            var activeDomains = ServerPlayerVesselInitializerWithAI.BuildActiveDomains(domainCount);
            if (activeDomains == null || activeDomains.Count == 0) return;

            var humans = new List<Player>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && !p.NetIsAI.Value) humans.Add(p);

            var humanCounts = GameDataSO.BuildHumanCounts(humans, activeDomains);

            // Rebuild only when what the chips SAY changes. A refresh that changes nothing must
            // not destroy and re-roll them - reshuffling avatars on every ready-count tick reads
            // as the roster changing when it has not.
            var signature = new System.Text.StringBuilder();
            signature.Append(aiCount).Append('/').Append(domainCount);
            foreach (var d in activeDomains)
                signature.Append('/').Append(d).Append(':')
                         .Append(humanCounts.TryGetValue(d, out var hc) ? hc : 0);
            if (config != null)
                foreach (var placed in config.AIDomains)
                    signature.Append('#').Append(placed);

            // What the hull icons say: each AI's pick, which domains are humans' (ally vs
            // opponent), and the local pilot's own domain (which allies this pilot may pick for).
            var humanDomains = new HashSet<Domains>();
            foreach (var h in humans) humanDomains.Add(h.NetDomain.Value);
            var localPilot = LocalOwnedPlayerQuiet();
            var localDomain = localPilot ? localPilot.NetDomain.Value : Domains.Blue;
            if (config != null)
                foreach (var v in config.AIVessels)
                    signature.Append('v').Append((int)v);
            foreach (var d in activeDomains)
                if (humanDomains.Contains(d)) signature.Append('h').Append(d);
            signature.Append('L').Append(localDomain);
            string sig = signature.ToString();
            if (sig == _aiChipSignature && _aiChips.Count == Mathf.Max(0, aiCount)) return;
            _aiChipSignature = sig;

            foreach (var chip in _aiChips)
                if (chip) Destroy(chip.gameObject);
            _aiChips.Clear();
            _aiSeatDomains.Clear();

            if (aiCount <= 0)
            {
                MarkEditedSeat();
                RefreshVesselPicker();
                return;
            }

            var totalCounts = new Dictionary<Domains, int>(humanCounts);
            var dataService = PlayerDataService.Instance;

            for (int i = 0; i < aiCount; i++)
            {
                // A PLACED bot sits exactly where the host put it - ALWAYS, even when the domain
                // sits past the current DomainCount prefix (placing on Gold in a two-domain lobby
                // is the host widening the match, and the spawner honours it the same way). Only
                // the top-up seats past the placement list draw balanced - and a placed domain is
                // never written into a count dict that lacks its key, because GetBalancedDomain
                // requires a domain in BOTH dicts and a half-known key starves its tie-break.
                bool placedChip = config != null && i < config.AIDomains.Count &&
                                  config.AIDomains[i] != Domains.Blue;
                Domains domain;
                if (placedChip)
                {
                    domain = config.AIDomains[i];
                    if (totalCounts.ContainsKey(domain)) totalCounts[domain]++;
                }
                else
                {
                    domain = ServerPlayerVesselInitializerWithAI.GetBalancedDomain(totalCounts, humanCounts);
                    totalCounts[domain] = totalCounts.TryGetValue(domain, out var t) ? t + 1 : 1;
                }

                // The seat lineup draws every AI seat, whether or not a tile is there to hold its chip.
                _aiSeatDomains.Add(domain);

                var tile = FindTileForDomain(domain);
                if (tile == null || tile.AvatarStripTransform == null) continue;

                var seat = Instantiate(chipPrefab, tile.AvatarStripTransform);
                seat.Set(dataService != null ? dataService.GetRandomAvatarSprite() : null, false);
                seat.SetLabel(AiSeatName(i, domain, humanDomains), "AI");

                // The ✕ lives ON the chip - this strip IS the roster the player looks at. Only a
                // placed bot is kickable (on the host every bot is placed - a balanced chip here is
                // only a client drawing before the host's roster lands), only for the host, and
                // only while the match can spare a seat. The ordinal names the placement.
                int ordinal = i;
                seat.SetKickable(placedChip && !IsClientMode && CanKickAi,
                                 () => HandleKickAIRequested(ordinal));

                // The hull this seat will fly: an opponent's pinned hull, or an ally's pick - and
                // an ally on the local pilot's own team is tappable to step it.
                DrawAiSeatHull(seat, ordinal, domain, placedChip, humanDomains, localDomain);
                _aiChips.Add(seat);
            }

            // The seats moved, so the shared vessel panel may be pointing at one that is gone, and the
            // selected AI's pick may have changed (a guest learns it here, from the host's roster).
            MarkEditedSeat();
            RefreshVesselPicker();
        }

        /// <summary>A seat row's role line: "You / Host", "You", "Host" or "Pilot".</summary>
        static string SeatRole(bool isLocal, bool isHost) =>
            isLocal ? (isHost ? "You / Host" : "You") : (isHost ? "Host" : "Pilot");

        /// <summary>
        /// What an AI seat row is called: the hull it will fly when that is already decided (a
        /// picked hull, else an opponent's pinned hull), otherwise just "AI pilot". A bot has no
        /// profile, so its hull is the only name it has.
        ///
        /// <para>Resolved by the SAME rule as the chip's icon and hover label
        /// (<see cref="AIHullSeating.SeatHull"/>, as in <see cref="DrawAiSeatHull"/>). It used to
        /// check the opponent seat FIRST and name the card's pinned hull there, so a host who picked
        /// another hull for an opponent AI saw the new icon under the old name ("Squirrel" in
        /// Regatta) until they hovered and the hover label, which read the pick, replaced it.</para>
        /// </summary>
        string AiSeatName(int ordinal, Domains domain, ICollection<Domains> humanDomains)
        {
            var pick = AllyHullPickerAvailable && config != null ? config.AIVesselAt(ordinal) : VesselClassType.Random;
            var hull = CardVessel(AIHullSeating.SeatHull(OpponentHull, domain, humanDomains, pick));
            return hull && !string.IsNullOrEmpty(hull.Name) ? hull.Name : "AI pilot";
        }

        #region Ally hull picker

        /// <summary>
        /// Whether this card lets teammates pick their ally AI's hulls: an arena card (several
        /// hulls to choose from). Every other card pins its hull, so there is nothing to pick.
        /// </summary>
        bool AllyHullPickerAvailable =>
            _selectedGame && _selectedGame.ArenaRules && _selectedGame.DistinctHullCount > 1 &&
            !_weeklyChallengeLocked;

        /// <summary>The card's pinned opponent hull (Regatta: the Squirrel), Random when none.</summary>
        VesselClassType OpponentHull =>
            _selectedGame && _selectedGame.OpponentAIVessel ? _selectedGame.OpponentAIVessel.Class : VesselClassType.Random;

        /// <summary>The card's own SO_Vessel for <paramref name="hull"/> (for its icon), or null.</summary>
        SO_Vessel CardVessel(VesselClassType hull)
        {
            if (_selectedGame && _selectedGame.OpponentAIVessel && _selectedGame.OpponentAIVessel.Class == hull)
                return _selectedGame.OpponentAIVessel;
            return _selectedGame && _selectedGame.Vessels != null
                ? _selectedGame.Vessels.FirstOrDefault(v => v && v.Class == hull)
                : null;
        }

        /// <summary>
        /// Draw one AI chip's hull (<see cref="AIHullSeating.SeatHull"/>): the picked hull's icon, else the
        /// card's pinned opponent hull on an opponent seat, else the random avatar. Tappable for the HOST
        /// on every seat (a whole test grid from one panel) and for anyone else on their own team's allies.
        /// </summary>
        void DrawAiSeatHull(DomainAvatarChip seat, int ordinal, Domains domain, bool placed,
                            ICollection<Domains> humanDomains, Domains localDomain)
        {
            bool picker = AllyHullPickerAvailable && config != null;
            bool opponent = AIHullSeating.IsOpponentSeat(OpponentHull, domain, humanDomains);
            if (!picker && !opponent) return;

            var pick = picker ? config.AIVesselAt(ordinal) : VesselClassType.Random;
            var shown = CardVessel(AIHullSeating.SeatHull(OpponentHull, domain, humanDomains, pick));
            bool mine = domain == localDomain && humanDomains.Contains(domain);
            bool tappable = picker && placed && (!IsClientMode || mine);   // AIHullSeating.MayPick, read from this machine
            // A tap SELECTS the seat: the shared vessel panel then picks this AI's hull.
            seat.SetHull(shown ? shown.IconActive : null, tappable ? () => SelectVesselSeat(ordinal) : null);
            seat.SetEditing(tappable && _vesselSeat == ordinal);

            // The icon alone is small at strip size: name the hull on hover, and offer its card.
            if (shown)
            {
                string seatLabel = opponent ? $"{domain} AI  ·  opponent" : $"{domain} AI";
                seat.SetHullInfo(VesselInfoPopup.DisplayName(shown), () => ShowVesselInfo(shown, seatLabel));
            }
        }

        /// <summary>Open the vessel info card for an AI seat's hull, over this modal.</summary>
        void ShowVesselInfo(SO_Vessel vessel, string seatLabel)
        {
            if (!vesselInfoPopup)
                vesselInfoPopup = vesselInfoPopupPrefab
                    ? Instantiate(vesselInfoPopupPrefab, transform, false)
                    : VesselInfoPopup.Build((RectTransform)transform,
                        selectedGameDescription ? selectedGameDescription.font : null);
            vesselInfoPopup.Show(vessel, seatLabel);
        }

        /// <summary>
        /// Point the shared vessel panel at <paramref name="seat"/>: an AI seat this pilot may pick for, or
        /// <see cref="OwnVesselSeat"/>. Tapping the seat already selected gives the panel back to the
        /// pilot's own hull, so one tap opens an AI's pick and a second closes it.
        /// </summary>
        void SelectVesselSeat(int seat)
        {
            if (seat != OwnVesselSeat && !MaySelectAiSeat(seat)) return;
            seat = NextVesselSeat(_vesselSeat, seat);
            if (seat == _vesselSeat) return;

            _vesselSeat = seat;
            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
            MarkEditedSeat();
            RefreshVesselPicker();
            RefreshSeatLineup();     // the selected pedestal lights (Arcade has no vessel strip to do it)
        }

        /// <summary>The selected seat after AI <paramref name="kicked"/> leaves: the selection follows its AI - back
        /// to the pilot's own seat with the kicked one, one place down for the bots after it.</summary>
        internal static int SeatAfterKick(int selected, int kicked) =>
            selected == OwnVesselSeat || selected < kicked ? selected
            : selected == kicked ? OwnVesselSeat : selected - 1;

        /// <summary>The seat the shared vessel panel edits after a tap on <paramref name="tapped"/>: that seat, or
        /// the pilot's own hull when the tapped AI seat was already selected (the second tap closes it).</summary>
        internal static int NextVesselSeat(int current, int tapped) =>
            tapped != OwnVesselSeat && tapped == current ? OwnVesselSeat : tapped;

        /// <summary>Whether this pilot may pick AI <paramref name="ordinal"/>'s hull here: an Arena card with
        /// the picker, a placed seat, and (on a guest) an ally on their own team - the
        /// <see cref="AIHullSeating.MayPick"/> rule the host enforces, read from this machine.</summary>
        bool MayEditAiSeat(int ordinal)
        {
            if (!AllyHullPickerAvailable || config == null) return false;
            if (ordinal < 0 || ordinal >= config.AIDomains.Count) return false;
            var domain = config.AIDomains[ordinal];
            if (domain == Domains.Blue) return false;
            if (!IsClientMode) return true;
            var self = LocalOwnedPlayerQuiet();
            return self && self.NetDomain.Value == domain;
        }

        /// <summary>
        /// Whether this pilot may select AI <paramref name="ordinal"/>'s pedestal: to pick its hull
        /// (<see cref="MayEditAiSeat"/>), or - on any card, Arcade included - for the HOST to move that AI to another
        /// team and, where the card offers the AI row, set its own difficulty (the seat card, section 259). A guest
        /// only reads each AI's level off its pedestal.
        /// </summary>
        bool MaySelectAiSeat(int ordinal)
        {
            if (MayEditAiSeat(ordinal)) return true;
            if (IsClientMode || config == null) return false;
            return ordinal >= 0 && ordinal < config.AIDomains.Count && config.AIDomains[ordinal] != Domains.Blue;
        }

        /// <summary>The domains the humans in the lobby sit on (an AI there is an ally, elsewhere an opponent).</summary>
        HashSet<Domains> HumanDomains()
        {
            var domains = new HashSet<Domains>();
            if (gameData == null) return domains;
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) domains.Add(p.NetDomain.Value);
            return domains;
        }

        /// <summary>
        /// Hulls AI <paramref name="ordinal"/> may not take on an arena card: one another pilot has claimed,
        /// or one another AI already flies. Empty elsewhere (hulls are not exclusive). The host's rule for a
        /// pick and a cycle alike; the strip draws the same set locked.
        /// </summary>
        HashSet<VesselClassType> TakenHullsForAiSeat(int ordinal)
        {
            var taken = new HashSet<VesselClassType>();
            if (!ArenaHullsExclusive || config == null || gameData == null) return taken;

            foreach (var ip in gameData.Players)
                if (ip is Player p && p && p.IsSpawned && AIHullSeating.IsConcrete(p.ArenaHullClaim))
                    taken.Add(p.ArenaHullClaim);
            for (int i = 0; i < config.AIVessels.Count; i++)
                if (i != ordinal && AIHullSeating.IsConcrete(config.AIVessels[i]))
                    taken.Add(config.AIVessels[i]);
            return taken;
        }

        /// <summary>Mark which seat row the vessel panel is editing: the selected AI's, or the local pilot's own.
        /// The local pilot's row is pressable whenever an AI seat could be selected, to take the panel back.</summary>
        void MarkEditedSeat()
        {
            bool picker = AllyHullPickerAvailable && _activePanel is ArenaLaunchPanel;
            var self = LocalOwnedPlayerQuiet();
            foreach (var kv in _playerChips)
            {
                if (!kv.Value) continue;
                bool own = kv.Key && kv.Key == self;
                kv.Value.SetHull(null, own && picker ? () => SelectVesselSeat(OwnVesselSeat) : null);
                kv.Value.SetEditing(own && picker && _vesselSeat == OwnVesselSeat);
            }
            for (int i = 0; i < _aiChips.Count; i++)
                if (_aiChips[i]) _aiChips[i].SetEditing((picker || SeatDifficultyAvailable) && _vesselSeat == i && MaySelectAiSeat(i));
            // The AI row follows the selection: the selected AI's own level, or every AI's (the card's).
            ShowAIDifficultyForEditedSeat();
        }

        /// <summary>The < > arrows with an AI seat selected: ask the host to step its hull. The host decides
        /// on every peer, itself included, so there is one rule.</summary>
        void RequestAiSeatCycle(int ordinal, int direction)
        {
            if (arcadeConfigSyncManager && arcadeConfigSyncManager.IsSpawned)
            {
                arcadeConfigSyncManager.RequestAllyVesselCycle(ordinal, direction);
                return;
            }

            // Offline / no lobby object: this machine IS the authority.
            ApplyAllyVesselCycle(LocalOwnedPlayerQuiet(), ordinal, direction);
        }

        /// <summary>A hull tile with an AI seat selected: ask the host to put that AI in it.</summary>
        void RequestAiSeatVessel(int ordinal, VesselClassType hull)
        {
            if (arcadeConfigSyncManager && arcadeConfigSyncManager.IsSpawned)
            {
                arcadeConfigSyncManager.RequestAIVessel(ordinal, hull);
                return;
            }

            ApplyAIVesselSet(LocalOwnedPlayerQuiet(), ordinal, hull);
        }

        /// <summary>HOST: a pilot asked to put AI <paramref name="ordinal"/> in <paramref name="hull"/>.</summary>
        void HandleAIVesselSetRequested(ulong clientId, int ordinal, int hull)
        {
            if (IsClientMode || !UsesLaunchPanels || gameData == null) return;
            ApplyAIVesselSet(FindHumanPlayer(clientId), ordinal, (VesselClassType)hull);
        }

        /// <summary>The human Player owned by <paramref name="clientId"/>, or null.</summary>
        Player FindHumanPlayer(ulong clientId)
        {
            if (gameData == null) return null;
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value && !p.IsInitializedAsAI && p.OwnerClientId == clientId)
                    return p;
            return null;
        }

        /// <summary>
        /// HOST: whether <paramref name="requester"/> may pick AI <paramref name="ordinal"/>'s hull
        /// (<see cref="AIHullSeating.MayPick"/>): the host any seat, an opponent's included; a guest only their own
        /// team's allies. Says why in the ArcadeLaunch channel when it refuses.
        /// </summary>
        bool MayRequesterPickAiSeat(Player requester, int ordinal)
        {
            if (IsClientMode || config == null || !AllyHullPickerAvailable) return false;
            if (ordinal < 0 || ordinal >= config.AIDomains.Count) return false;

            var seatDomain = config.AIDomains[ordinal];
            if (requester && AIHullSeating.MayPick(requester.OwnerClientId == NetworkManager.ServerClientId,
                    requester.NetDomain.Value, seatDomain))
                return true;

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Ally hull pick refused - AI {ordinal} ({seatDomain}) is not on " +
                $"{(requester ? requester.NetName.Value.ToString() : "an unknown pilot")}'s team.");
            return false;
        }

        /// <summary>
        /// HOST: put AI <paramref name="ordinal"/> in <paramref name="hull"/>, if the requester may pick that
        /// seat, the card lists the hull, and no other pilot or AI holds it (arena seating).
        /// </summary>
        void ApplyAIVesselSet(Player requester, int ordinal, VesselClassType hull)
        {
            if (!MayRequesterPickAiSeat(requester, ordinal) || !MaySetAiHullUnderSelection(requester, ordinal)) return;
            if (!AIHullSeating.IsConcrete(hull) || !_availableShips.Any(v => v && v.Class == hull)) return;

            config.SyncAIVesselSlots();
            if (config.AIVessels[ordinal] == hull || TakenHullsForAiSeat(ordinal).Contains(hull)) return;

            config.AIVessels[ordinal] = hull;
            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] AI {ordinal} ({config.AIDomains[ordinal]}) will fly {hull}.");

            _aiChipSignature = null;   // the icon changed even though the seat did not
            RefreshRoster();
            BroadcastRosterToClients();
        }

        /// <summary>HOST: a pilot asked to step ally AI <paramref name="ordinal"/>'s hull.</summary>
        void HandleAllyVesselCycleRequested(ulong clientId, int ordinal, int direction)
        {
            if (IsClientMode || !UsesLaunchPanels || gameData == null) return;
            ApplyAllyVesselCycle(FindHumanPlayer(clientId), ordinal, direction);
        }

        /// <summary>
        /// HOST: step AI <paramref name="ordinal"/>'s hull for <paramref name="requester"/>
        /// (<see cref="AIHullSeating.MayPick"/>): the host may step any seat, an opponent's included;
        /// a guest only their own team's allies. Under arena seating the step skips hulls another
        /// pilot has claimed and hulls another AI already flies. On an opponent seat "auto" is the
        /// card's pinned hull.
        /// </summary>
        void ApplyAllyVesselCycle(Player requester, int ordinal, int direction)
        {
            if (!MayRequesterPickAiSeat(requester, ordinal) || !MaySetAiHullUnderSelection(requester, ordinal)) return;

            config.SyncAIVesselSlots();
            var seatDomain = config.AIDomains[ordinal];
            var taken = TakenHullsForAiSeat(ordinal);

            var roster = _availableShips.Where(v => v).Select(v => v.Class).Distinct().ToList();
            if (!AIHullSeating.TryCycle(roster, config.AIVessels[ordinal], direction, taken, out var next))
                return;

            config.AIVessels[ordinal] = next;
            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Ally AI {ordinal} ({seatDomain}) will fly {next}.");

            _aiChipSignature = null;   // the icon changed even though the seat did not
            RefreshRoster();
            BroadcastRosterToClients();
        }

        #endregion

        void HandlePlayerDomainChanged(Player p, Domains newDomain)
        {
            if (!_playerChips.TryGetValue(p, out var chip) || chip == null)
            {
                // The chip is GONE - destroyed by a modal close, a panel switch, or a strip
                // sweep - while the NetDomain subscription survived. Returning here is how a
                // player's second domain pick "vanished" their avatar: the event that should
                // move the chip is the one moment we know a chip is missing, so respawn it
                // (SpawnChipForPlayer parents it under the player's current-domain tile).
                _playerChips.Remove(p);
                SpawnChipForPlayer(p,
                    NetworkManager.Singleton ? NetworkManager.Singleton.LocalClientId : 0UL,
                    PlayerDataService.Instance);
                RefreshStartAvailability();
                return;
            }

            var tile = FindTileForDomain(newDomain) ?? FindTileForDomain(Domains.Jade);
            if (tile == null || tile.AvatarStripTransform == null) return;
            chip.transform.SetParent(tile.AvatarStripTransform, worldPositionStays: false);

            // A human moving team changes which AI chips are their allies (and which are
            // opponents), so the AI strip redraws. Signature-gated: a no-op when nothing moved.
            RefreshRoster();
        }

        void DespawnAllChips()
        {
            foreach (var kv in _domainHandlers)
            {
                if (kv.Key != null && kv.Key.NetDomain != null)
                    kv.Key.NetDomain.OnValueChanged -= kv.Value;
            }
            _domainHandlers.Clear();

            foreach (var chip in _playerChips.Values)
                if (chip) Destroy(chip.gameObject);
            _playerChips.Clear();

            foreach (var chip in _aiChips)
                if (chip) Destroy(chip.gameObject);
            _aiChips.Clear();
            _aiSeatDomains.Clear();
            _aiChipSignature = null;

            if (_watchingPlayerSpawnEvent && gameData != null
                && gameData.OnPlayerNetworkSpawnedUlong != null)
            {
                gameData.OnPlayerNetworkSpawnedUlong.OnRaised -= HandlePlayerSpawnedDuringModal;
            }
            _watchingPlayerSpawnEvent = false;
        }

        void HandlePlayerSpawnedDuringModal(ulong ownerClientId)
        {
            if (gameData == null) return;
            ulong localId = NetworkManager.Singleton ? NetworkManager.Singleton.LocalClientId : 0UL;
            var dataService = PlayerDataService.Instance;

            foreach (var ip in gameData.Players)
            {
                if (ip is Player p && p.OwnerClientId == ownerClientId && !p.NetIsAI.Value)
                {
                    SpawnChipForPlayer(p, localId, dataService);
                    break;
                }
            }
            RefreshSeatLineup();
        }

        DomainInfoData FindTileForDomain(Domains d)
        {
            foreach (var item in ActiveDomainTiles)
                if (item && item.Domain == d) return item;
            return null;
        }

        /// <summary>
        /// Destroys any DomainAvatarChip GameObjects already parented under tile strips
        /// (e.g. from a previous modal session, or hand-placed editor chips). Keeps
        /// the strip clean for our managed chip set.
        /// </summary>
        void ClearStaleChipsFromAllStrips()
        {
            foreach (var item in ActiveDomainTiles)
            {
                if (!item || item.AvatarStripTransform == null) continue;
                for (int i = item.AvatarStripTransform.childCount - 1; i >= 0; i--)
                {
                    var child = item.AvatarStripTransform.GetChild(i);
                    if (child.TryGetComponent<DomainAvatarChip>(out _))
                        Destroy(child.gameObject);
                }
            }
        }

        /// <summary>
        /// Refreshes the selected-vs-unselected sprite and interactability on each tile.
        /// The Blue tile is always hidden (Random is gone; Jade is the unpicked default).
        /// Tiles outside <c>ActiveDomains[0..DC-1]</c> are dimmed and non-interactable.
        /// Does not touch chip lifecycle.
        /// </summary>
        void RefreshTileVisibility()
        {
            if (config == null) return;

            var selected = config.SelectedDomain;

            foreach (var item in ActiveDomainTiles)
            {
                if (!item) continue;

                // Blue is the "no team" sentinel; never expose it in the modal.
                if (item.Domain == Domains.Blue)
                {
                    item.gameObject.SetActive(false);
                    continue;
                }

                item.gameObject.SetActive(true);

                // EVERY domain is pickable, always. The domain count is a property of how the
                // MATCH is scored, not a gate on which colour a player may fly: dimming Gold
                // because this card was configured for two domains reads as "Gold is locked",
                // which is a progression claim the game does not make anywhere else.
                //
                // The ONE exception is a weekly challenge, where the domain is part of the fixed
                // ask like the intensity - and there the tiles are dimmed precisely BECAUSE the
                // choice has already been made, which is the honest reading.
                item.SetInteractable(!_weeklyChallengeLocked);
                item.SetSelected(item.Domain == selected);
            }
        }

        void SyncGameDataDomain()
        {
            // Domain is synced via Player.NetDomain.Value in HandleDomainSelected.
            // No additional GameDataSO field needed.
        }

        #endregion

        #region Commit

        /// <summary>
        /// The single commit point: the host publishes intensity, player count and domain count,
        /// every human is reset to Jade, the chips spawn, and the same panel opens on every client.
        ///
        /// <para>There is no Confirm button any more - one panel has nowhere to go - so this runs
        /// automatically when a card opens, and it commits SILENTLY: the sting acknowledges a
        /// button press, and a confirmation sound for merely opening a card reads as having agreed
        /// to something.</para>
        ///
        /// <para>Idempotent: repeated entry short-circuits at the
        /// <c>_isConfigurationCommitted</c> gate, which is re-armed on the next card open and on
        /// close.</para>
        /// </summary>
        void CommitConfiguration()
        {
            if (_isConfigurationCommitted) return;
            _isConfigurationCommitted = true;

            if (!IsClientMode && arcadeConfigSyncManager && _selectedGame != null)
            {
                arcadeConfigSyncManager.CommitConfiguration(
                    (int)_selectedGame.Mode,
                    config.Intensity,
                    config.PlayerCount,
                    _selectedGame.MaxSeats,
                    CurrentPartyHumanCount,
                    config.DomainCount,
                    (int)config.AIDifficulty);
            }

            // Local: spawn chips (after the server reset to Jade) and refresh the tiles the panel
            // is already showing. SpawnChipsForAllPlayers is idempotent - it calls DespawnAllChips
            // first - so no duplicate chips leak.
            SpawnChipsForAllPlayers();
            RefreshTileVisibility();
        }

        void ResetCommitGuard() => _isConfigurationCommitted = false;

        /// <summary>
        /// Modal close (back/cancel) - host notifies clients to close too.
        /// Wire ALL close/back buttons to this method instead of ModalWindowOut() directly.
        /// </summary>
        public void OnCloseModal()
        {
            CloseAndNotifyClients();
        }

        void CloseAndNotifyClients()
        {
            if (_closing) return;
            _closing = true;

            if (arcadeConfigSyncManager && !IsClientMode)
                arcadeConfigSyncManager.NotifyConfigClosed();

            _isClientMode = false;

            // Clear stale state so the modal never reopens showing a
            // previously-selected game (e.g. after returning from a game scene).
            _selectedGame = null;
            if (config) config.ResetState();

            // Re-arm the modal-side commit guard so the next session's commit is allowed to fire.
            ResetCommitGuard();

            _localPlayerReady = false;
            _readyCount = 0;
            _vesselConfirmed = false;
            _vesselSeat = OwnVesselSeat;
            ReleaseArenaHullClaim();
            ReleaseCrewPick();
            ClearVesselSelectionGate();

            // A satellite arena is the expensive half of the preview - it must never outlive the
            // window somebody was looking at it through.
            ShutDownPreview();

            // Hide() closes the panel's OWN window when it has one; ModalWindowOut below is a
            // no-op on a modal that was never opened, so both routes end with everything shut.
            if (_activePanel) _activePanel.Hide();

            ModalWindowOut();
            _closing = false;
        }

        /// <summary>
        /// Start/Confirm button - called by ALL players (host and clients).
        /// Confirms the player's domain + vessel choices and enters the waiting state.
        /// When all human players have confirmed, the host auto-launches the game.
        /// </summary>
        public void OnStartGameClicked()
        {
            // The one-panel layout subscribes this to the panel's Start button, and a prefab may
            // ALSO carry an inspector onClick to it - plus a player can simply double-click. Ready
            // is a latch, so the second call is a no-op rather than a second sting and a second
            // ConfirmLocalPlayerReady.
            if (_localPlayerReady) return;

            // A DISABLED button is not the whole gate. `OnStartGameClicked` is public, a prefab may
            // carry its own onClick to it, and the modal's gamepad path drives rows rather than
            // the button - so the one place that must refuse a spent attempt is the handler, not
            // the control.
            if (!CanStartWeeklyChallenge())
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                    "[ArcadeConfigModal] Start refused - this week's challenge attempt is spent.");
                return;
            }

            // Same shape for the Arena's vessel gate: the disabled button is not the whole gate.
            if (RequiresVesselConfirmation && !_vesselConfirmed)
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    "[ArcadeConfigModal] Start refused - no vessel confirmed yet.");
                return;
            }

            // And for a mode that cannot end without an opponent: a one-team lobby never starts it.
            if (IsOneTeamLobby())
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    "[ArcadeConfigModal] Start refused - every pilot is on one team.");
                return;
            }

            // Ready-up is a round trip through the host. With no host listening (a Relay drop whose
            // recovery failed) the ServerRpc goes nowhere and latching would strand the player on
            // "Waiting for others..." for good - so refuse, loudly, and keep the button.
            var nm = NetworkManager.Singleton;
            if (arcadeConfigSyncManager && (nm == null || !nm.IsListening))
            {
                CSDebug.LogWarning("[ArcadeConfigModal] Start refused - no network host is running " +
                                   "(the connection dropped and was not recovered). Reconnect or restart, then try again.");
                return;
            }

            // A host can be listening while this scene's sync manager is not on the network (it was
            // never spawned, or a host restart despawned it). An RPC on an unspawned behaviour throws
            // inside Netcode, after the latch below - the same stranding, so the same refusal.
            if (arcadeConfigSyncManager && !arcadeConfigSyncManager.IsSpawned)
            {
                CSDebug.LogWarning("[ArcadeConfigModal] Start refused - the arcade config sync manager is not " +
                                   "spawned on the network, so ready-up cannot reach the host. Reconnect or restart, then try again.");
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-2] [ArcadeConfigModal] OnStartGameClicked (confirming ready)");
            audioSystem.PlayMenuAudio(MenuAudioCategory.Confirmed);

            // Start is the commit for every card: a card without a SELECT VESSEL step only wrote its
            // hull provisionally (on open, maybe before this Player existed), so write it now.
            if (config) SyncLocalPlayerVesselType(config.SelectedShip, commit: true);

            // Show "Waiting for others..." and hide the Start button
            _localPlayerReady = true;
            if (_activePanel) _activePanel.SetReadyUpState(true);
            if (RequiresVesselConfirmation) RefreshVesselPicker();   // a ready pilot's CHANGE leaves
            RefreshRoster();

            // Tell the server this player is ready
            if (arcadeConfigSyncManager)
            {
                arcadeConfigSyncManager.ConfirmLocalPlayerReady();
            }
            else
            {
                // No sync manager - single player or no multiplayer setup.
                // Launch directly.
                HandleAllPlayersReady();
            }
        }

        /// <summary>
        /// True if the local player is the launch authority - i.e. they sync the
        /// authoritative launch config into GameDataSO and their SceneLoader
        /// performs the actual scene load. Three cases hold launch authority:
        /// (a) no sync manager at all (legacy solo path),
        /// (b) sync manager exists but the local player is not in a multi-human
        ///     party session (PartyMembers <= 1, i.e. just self - presence-lobby
        ///     membership is irrelevant),
        /// (c) the local player is the host of an active multi-human party session.
        ///
        /// Non-host party clients return false: they skip the data sync but still
        /// raise InvokeGameLaunch locally so SceneLoader shows the loading splash
        /// and enters LoadingGame - its connected-client guard defers the actual
        /// scene load to the server's Netcode scene replication.
        /// </summary>
        internal static bool ShouldLocalPlayerLaunch(HostConnectionDataSO data, bool hasSyncManager)
        {
            if (!hasSyncManager) return true;
            if (data == null) return true;

            bool inActiveParty = data.PartyMembers != null && data.PartyMembers.Count > 1;
            if (!inActiveParty) return true;

            return data.IsPartyHost;
        }

        /// <summary>
        /// Called on ALL instances (host + clients) when every human player
        /// has pressed Start/Confirm. The host syncs launch config and loads the
        /// scene; clients show the loading splash and close their modal (they'll
        /// be pulled into the game scene via Netcode scene replication).
        /// </summary>
        void HandleAllPlayersReady()
        {
            // The scene now holds TWO of this component (the arcade modal and the Maelstrom's own
            // window), and BOTH subscribe to the sync manager - so this fires on the instance that
            // was never opened too, where _selectedGame is null and the launch sync can only log
            // its red NULL error. An instance with no game selected has nothing to launch and
            // nothing to close; the open instance handles everything, including InvokeGameLaunch.
            if (_selectedGame == null)
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    "[ArcadeConfigModal] AllPlayersReady ignored - no game selected on this " +
                    "modal instance (the open instance launches).");
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-2] [ArcadeConfigModal] All players ready!");

            // Armed for the WHOLE launch, not just the ModalWindowOut at the end: the scene
            // transition InvokeGameLaunch starts can take this modal down through a route of its
            // own, and any close that is not marked as a launch now broadcasts a dismissal.
            _launching = true;

            bool shouldLaunch = ShouldLocalPlayerLaunch(hostConnectionData, arcadeConfigSyncManager != null);

            // The setup that is about to fly is the one to remember - written here, before the
            // config below is reset, and never on a mere ready press (a pilot who readies and
            // whose party then dismisses the card has not launched anything).
            RememberLaunchPreference(shouldLaunch);

            // And the CARD it is flying, so leaving the match lands back on this panel instead of on
            // HOME (MenuReturnCard). Every instance writes it; a guest's menu stands down on the way
            // back and follows the host's re-opened lobby instead.
            MenuReturnCard.Remember(_selectedGame.Mode, _weeklyChallengeLocked);

            if (shouldLaunch)
            {
                audioSystem.PlayMenuAudio(MenuAudioCategory.LetsGo);
                SyncAllGameDataForLaunch();
                RaiseLaunchDataSynced();
            }

            // Arm (or stand down) the weekly challenge on EVERY instance, not just the launch
            // authority: IsWeeklyChallenge and the attempt clock are LOCAL state each machine
            // evaluates against its own pilot's stats, and the objective is personal. Standing it
            // down explicitly matters as much as arming it - nothing else clears the flag, so an
            // ordinary launch after a challenge would otherwise still be running the attempt.
            ArmWeeklyChallengeForLaunch();

            // Every instance raises the launch event. On the launch authority,
            // SceneLoader.LaunchGame loads the scene; on non-host party clients
            // it shows the loading splash, enters LoadingGame, and arms the
            // splash fade, while its connected-client guard defers the actual
            // scene load to the server's Netcode scene replication. Without
            // this, clients sit on the menu/modal with no transition visual
            // until the network scene load arrives.
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-2] [ArcadeConfigModal] Calling gameData.InvokeGameLaunch() (launchAuthority={shouldLaunch})");
            gameData.InvokeGameLaunch();

            // Clear runtime state so it can't resurface after returning to menu
            _selectedGame = null;
            _weeklyChallengeLocked = false;
            _pendingWeeklyChallenge = false;
            if (config) config.ResetState();

            // Close the modal on all instances. The preview window and the panel come down with
            // it through HandleSelfClosed (hooked to OnModalClosed), so this route needs no
            // teardown of its own - deliberately NOT CloseAndNotifyClients(), which would tell the
            // party the config was DISMISSED, the opposite of what just happened. HandleSelfClosed
            // now makes that notify itself on every other route, so this one has to name itself.
            ModalWindowOut();
            _launching = false;
        }

        /// <summary>
        /// Dress the panel for a weekly challenge — or undress it for an ordinary card, which is
        /// just as important: the panel is a shared scene object, so every override applied here
        /// has to be handed back when the next card opens.
        ///
        /// <para>Four things change, and each is a consequence of the same fact — a weekly
        /// challenge is a FIXED ask with one attempt, not a lobby:</para>
        /// <list type="bullet">
        /// <item>The BRIEFING is the challenge's objective ("Score 20 combat points in 1:30").
        /// The card's own copy sells the mode, which is not what this run is about.</item>
        /// <item>The objective BOX is hidden. It exists to pair a mode's win condition with a live
        /// counter, and here there is nothing to count until the run starts - a box repeating the
        /// briefing beside a 0 says the same thing twice, and one of them wrongly.</item>
        /// <item>Add AI is gone: the seat count is pinned to the card's minimum, so there is no
        /// seat for a bot to take. Intensity and domain are pinned with it.</item>
        /// <item>The preview stays live but stops offering the stick — a free flight in the same
        /// arena on the way in is a rehearsal, and a way to spend the pad with the modal open.</item>
        /// </list>
        ///
        /// <para><b>What is NOT pinned is the mode's END CONDITIONS.</b> The run plays the mode at
        /// its own authored race target — a weekly challenge is a full match of that mode with a
        /// personal objective on top, not a shortened variant. The controls are locked because the
        /// ASK is fixed; the mode is not altered.</para>
        /// </summary>
        void ApplyWeeklyChallengePresentation()
        {
            if (!_activePanel) return;

            bool weekly = _weeklyChallengeLocked;

            _activePanel.SetBriefingOverride(weekly ? _weeklyChallengeObjective : null);

            // Passed either way, never only switched OFF: the panel is a shared scene object, so an
            // override applied for a challenge has to be handed back when the next ordinary card
            // opens, or Add AI is gone from every card after it.
            _activePanel.SetAddAIAvailable(!weekly);
            _activePanel.SetLeaderboardAvailable(weekly);

            RefreshStartAvailability();

            if (_activePanel is MinigameLaunchPanel minigamePanel)
            {
                minigamePanel.SetPreviewFocusEnabled(!weekly);

                // Stated here as well as in ArmPreviewForGame: the preview arms asynchronously and
                // may not have a definition at all, and the box must never be left showing the
                // previous card's win condition in the meantime.
                if (weekly) minigamePanel.HideObjective();
            }
        }

        /// <summary>
        /// False only when this is a weekly-challenge session whose attempt is already spent.
        /// Every ordinary card, and a challenge with an attempt left, answers true.
        /// </summary>
        bool CanStartWeeklyChallenge()
        {
            if (!_weeklyChallengeLocked) return true;

            var service = WeeklyChallengeService.Instance;
            return service == null || service.CanAttempt;
        }

        /// <summary>
        /// Open this week's leaderboard over the launch panel.
        ///
        /// <para>The arcade modal is NOT closed first. The board is a detour, not a destination -
        /// the player is mid-decision about a card, and closing the card underneath them means
        /// re-opening it to get back. The leaderboard window sits on top and hands focus back when
        /// it closes.</para>
        /// </summary>
        void OpenWeeklyLeaderboard()
        {
            var window = ResolveLeaderboardModal();
            if (!window)
            {
                CSDebug.LogWarning("[ArcadeConfigModal] No WeeklyChallengeLeaderboardModal in the " +
                                 "scene - wire one on this modal, or run FrogletTools > UI " +
                                 "> Wire Weekly Challenge Leaderboard.");
                return;
            }

            window.Open();
        }

        WeeklyChallengeLeaderboardModal ResolveLeaderboardModal()
        {
            if (leaderboardModal) return leaderboardModal;

            // Inactive included: the window is authored switched off, which is exactly the state
            // it is in every time this runs.
            leaderboardModal = FindAnyObjectByType<WeeklyChallengeLeaderboardModal>(
                FindObjectsInactive.Include);
            return leaderboardModal;
        }

        /// <summary>
        /// Hands the launch to <see cref="WeeklyChallengeService"/> when this session is the weekly
        /// challenge, and clears the flag when it is not. Safe with no service present (the
        /// feature is simply off) and safe on a card that merely happens to be this week's mode.
        /// </summary>
        void ArmWeeklyChallengeForLaunch()
        {
            if (!gameData) return;

            var service = WeeklyChallengeService.Instance;

            if (_weeklyChallengeLocked && service != null)
            {
                service.BeginAttempt(gameData);
                return;
            }

            // An ordinary launch: drop anything a quit-to-menu left armed or running, or the old
            // attempt would tick (and finish) against this match.
            service?.AbandonAttempt();
            gameData.IsWeeklyChallenge = false;
        }

        void SyncAllGameDataForLaunch()
        {
            if (!gameData || config?.SelectedGame == null)
            {
                CSDebug.LogError("[FLOW-2] [ArcadeConfigModal] SyncAllGameDataForLaunch - gameData or config.SelectedGame is null.");
                return;
            }

            var selectedGame = config.SelectedGame;
            gameData.SyncFromArcadeGame(selectedGame);

            int humanCount = CurrentPartyHumanCount;

            // Single source of truth - GameDataSO owns the player count computation
            gameData.ConfigurePlayerCounts(config.PlayerCount, humanCount);

            // The AI seats exactly as the panel shows them (ArcadeSeatTerms): entry i of each list is bot i - its
            // placed domain, an ally's picked hull, its level. Reconciled first only as a backstop; a roster that
            // moves here is one the player never saw, and SyncLaunchRosterAsShown says so.
            SyncLaunchRosterAsShown();

            // And where every human stands - the domain the panel shows them on is the one they fly
            // (GameDataSO.LaunchDomains; the match's spawn seats them there).
            HoldLaunchDomains();

            // Domain count - controls how many domains AI can be assigned to
            gameData.RequestedDomainCount = config.DomainCount;

            // The row's intensity (what is on screen flies) and Switchback's seed mode.
            SyncLaunchTermsFromRow();

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-2] [ArcadeConfigModal] SyncAllGameDataForLaunch - " +
                      $"Scene={selectedGame.SceneName}, Mode={selectedGame.Mode}, IsMultiplayer={selectedGame.IsMultiplayer}, " +
                      $"HumanCount={humanCount}, ConfigPlayerCount={config.PlayerCount}, " +
                      $"AIBackfill={gameData.RequestedAIBackfillCount}, AIDifficulty={gameData.RequestedAIDifficulty}, " +
                      $"Vessel={gameData.selectedVesselClass.Value}, Intensity={gameData.SelectedIntensity.Value}");

            // gameData.ActiveSession IS HCS.PartySession (single backing field
            // - see Docs/PartySystem/ARCHITECTURE.md Q4). No hand-off needed.
        }

        #endregion

        #region Client-side RPC handlers

        /// <summary>
        /// Called on non-host clients when the host opens the arcade config modal.
        /// Opens the same modal in client mode with host-only controls disabled.
        /// </summary>
        void HandleConfigOpenedOnClient(int gameModeInt, int intensity, int playerCount, int maxPlayers, int domainCount)
        {
            // TWO instances of this component live in the scene and BOTH subscribe to these
            // broadcast events: the paneled arcade modal, and the Maelstrom panel's own window -
            // which carries this component only as its ModalWindowManager and authors NO launch
            // panels. Without this gate the panel-less instance also "opened" on every client
            // and drew its LEGACY detail view - the retired video path's solid white rectangle -
            // over the real panel, with its chip spawn producing the "No suitable tile"
            // warnings. A modal that cannot draw a launch panel does not follow remote opens;
            // the legacy client screens died with the one-panel layout.
            if (!UsesLaunchPanels) return;

            // A guest who is FLYING cannot be shown anything. Freestyle is not just "the appshell
            // is on another screen": ScreenSwitcher.HandleEnterFreestyle has closed every modal,
            // faded the screens CanvasGroup out and handed the pad to the vessel; NavigateTo
            // refuses outright and ModalWindowIn
            // refuses to open at all while that input gate is engaged. So the host's open landed,
            // drew nothing, and the guest kept flying while the party sat in a lobby - and because
            // the open is an EDGE, nothing ever delivered it again.
            //
            // Being pulled into the host's card is a host-driven move, so leaving freestyle is part of it. The
            // re-entry is deferred to the END of the exit transition, never the start: the start
            // event runs another CloseAllModals, which would close whatever we opened.
            if (Switcher && Switcher.IsInFreestyle)
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    $"[ArcadeConfigModal] Host opened mode={gameModeInt} while this guest is in freestyle - leaving freestyle first.");

                if (Switcher.RequestExitFreestyle(() =>
                    {
                        _freestyleExitDeadline = 0f;
                        HandleConfigOpenedOnClient(gameModeInt, intensity, playerCount, maxPlayers, domainCount);
                    }))
                {
                    // Hold the reconcile off while the blend runs - InFreestyle goes false at the
                    // START of the exit, so without this it would fire a second, half-transitioned
                    // open a second later. A DEADLINE rather than a flag: if the callback is ever
                    // dropped, the reconcile takes over again instead of the guest being stuck,
                    // which is the exact failure this whole path exists to end.
                    _freestyleExitDeadline = Time.unscaledTime + FreestyleExitGraceSeconds;
                    return;
                }
            }

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch, $"[ArcadeConfigModal] HandleConfigOpenedOnClient - mode={gameModeInt}, intensity={intensity}, " +
                      $"players={playerCount}, max={maxPlayers}, domains={domainCount}");

            _isClientMode = true;
            _launching = false;
            // A generation this guest has never drawn is a NEW lobby: the one moment its own
            // remembered domain should be re-picked. A re-draw of the same lobby (the guest
            // tapping the card to get back in) must not override a pick made since.
            int previousGeneration = _appliedLobbyGeneration;
            _appliedLobbyGeneration = arcadeConfigSyncManager ? arcadeConfigSyncManager.CurrentLobby.Generation : 0;
            bool freshLobby = _appliedLobbyGeneration != previousGeneration;

            // Re-arm the commit guard. Clients never commit - CommitConfiguration runs on the
            // host's card open - but a player who was previously the party host might carry a
            // stale _isConfigurationCommitted=true. Reset for hygiene.
            ResetCommitGuard();

            // Look up the SO_ArcadeGame by mode so we can show the same game info
            SO_ArcadeGame game = arcadeConfigSyncManager.FindGameByMode(gameModeInt);
            if (game == null)
            {
                CSDebug.LogWarning($"[ArcadeConfigModal] Client could not find game for mode {gameModeInt}. " +
                                 $"gameList injected={arcadeConfigSyncManager != null}");
                return;
            }

            _selectedGame = game;
            _vesselConfirmed = false;
            _vesselSeat = OwnVesselSeat;
            ReleaseArenaHullClaim();

            config.ResetState();
            config.SelectedGame = game;
            config.DomainCount  = Mathf.Clamp(domainCount, MinDomainsForGame, MaxSupportedDomains);
            config.Intensity    = intensity;
            config.PlayerCount  = playerCount;
            // Not carried by the open event: read off the lobby itself, which is the value that
            // raised it (the open runs from the replicated snapshot, never ahead of it).
            config.AIDifficulty = AIDifficultyRules.Resolve(
                arcadeConfigSyncManager ? arcadeConfigSyncManager.CurrentLobby.AIDifficulty : 0);

            SelectLaunchPanel(game);

            BuildAvailableShips(game);
            InitializeGameMetaView(game);
            ApplyAIDifficultyPresentation();
            InitializeConfigControls(game);
            RefreshSwitchbackSeedPicker();
            InitializeDefaultShipFromAvailable();
            RefreshVesselPicker();
            RefreshStartAvailability();
            InitializeDomainSelection();
            ApplyHostOnlyInteractability();
            ResetReadyUpUI();
            ResetVesselSelection();

            // Move the APP SHELL to the window the card belongs to first, so the card the host
            // opened is drawn on it rather than over whatever the guest was looking at. An Arena card
            // sits over the Arena grid. (An arcade card used to pull the guest to the ARK screen, back
            // when ARK was the arcade; ARK is the Elemental Converter now, so an arcade card stays
            // over whatever the guest has open.)
            if (Switcher && _activePanel is ArenaLaunchPanel) Switcher.FollowHostToArenaWindow();

            // A panel with a window of its own (Arena, Maelstrom) opened it in SelectLaunchPanel;
            // this window is only the surface for the panels that are its children - the same
            // gate OpenFor applies on the host.
            if (!_activePanel || !_activePanel.HostModal)
            {
                ModalWindowIn();
            }

            // The panel SelectLaunchPanel brought up is the whole surface and is already showing -
            // the host has committed PC + DC + intensity, and there is no second screen to move to.

            // Same chip-spawn pattern as the host path so clients see live
            // chip movement when any player picks. Server has reset every human's
            // NetDomain to Jade as part of CommitConfiguration, so all chips spawn
            // on the Jade tile.
            SpawnChipsForAllPlayers();
            RefreshTileVisibility();
            if (freshLobby) RestoreRememberedDomain();
            RefreshRoster();
        }

        // Which lobby GENERATION this guest has actually drawn. The replicated LobbySnapshot is
        // state; every path that turns it into a modal is an EDGE (OnValueChanged, the initial
        // read in OnNetworkSpawn, the replay in OnEnable), and an edge that is missed is missed
        // forever. Comparing the generation this guest DREW against the one the host is
        // BROADCASTING is the state-shaped question, and it is the only one that can heal.
        int _appliedLobbyGeneration;
        float _nextLobbyReconcileTime;

        // Comfortably longer than any camera blend the exit can pick, and a ceiling rather than a
        // schedule: it only ever delays the fallback.
        const float FreestyleExitGraceSeconds = 6f;
        float _freestyleExitDeadline;

        /// <summary>True when this guest's config no longer matches the host's replicated roster.</summary>
        bool ClientRosterDrifted(ArcadeConfigSyncManager.LobbySnapshot lobby)
        {
            if (config.PlayerCount != Mathf.Max(1, lobby.PlayerCount)) return true;
            var placed = lobby.PlacedAiDomains();
            if (config.AIDomains.Count != placed.Length) return true;
            for (int i = 0; i < placed.Length; i++)
                if ((int)config.AIDomains[i] != placed[i]) return true;
            return false;
        }

        /// <summary>
        /// Self-heal: if the host's lobby is open and this guest is not showing it, show it.
        ///
        /// <para>Every delivery path for the open is an edge, and each one has a real way to be
        /// missed - the modal was mid-scene-load when the value landed, the guest was flying so
        /// the open drew nothing, the modal's GameObject never re-enabled so <c>OnEnable</c>'s
        /// replay never ran again (<c>ModalWindowOut</c> fades a CanvasGroup; it does not
        /// deactivate). A guest in that state had no route back in at all: the host was sitting
        /// in the card, so no further change was coming, and tapping the card registers a game
        /// PICK rather than opening anything. This is the same shape as ScreenSwitcher's
        /// self-healing input gate - read the live state, do not trust that the event fired.</para>
        ///
        /// <para>It re-opens only for a generation this guest has never drawn, so a guest who
        /// dismissed the card themselves is not fought with; a host who re-opens (a new
        /// generation) reaches them either way.</para>
        /// </summary>
        void ReconcileClientLobby()
        {
            if (!UsesLaunchPanels || !arcadeConfigSyncManager) return;

            // Once a second: this compares two ints, but it also asks Netcode whether this peer is
            // a client, and there is nothing here worth a per-frame answer.
            if (Time.unscaledTime < _nextLobbyReconcileTime) return;
            _nextLobbyReconcileTime = Time.unscaledTime + 1f;

            if (Time.unscaledTime < _freestyleExitDeadline) return;

            // A guest who chose to FLY is left alone. Only a host-driven open pulls a player out
            // of freestyle (see the exit in HandleConfigOpenedOnClient) - this is the catch-up
            // path, and catching up must never take the ship off somebody who is using it. They
            // get the card the moment they land, because nothing here has been recorded as drawn.
            if (Switcher && (Switcher.IsInFreestyle || Switcher.IsFreestyleSettling)) return;

            if (!arcadeConfigSyncManager.IsSpawned || !ArcadeConfigSyncManager.IsPartyClient)
            {
                // Solo, offline, or the host - there is no remote lobby to follow, and a stale
                // generation must not survive into the next party this machine joins.
                _appliedLobbyGeneration = 0;
                return;
            }

            var lobby = arcadeConfigSyncManager.CurrentLobby;

            if (!lobby.IsOpen)
            {
                if (_appliedLobbyGeneration != 0 && IsClientMode) HandleConfigClosedOnClient();
                _appliedLobbyGeneration = 0;
                return;
            }

            if (lobby.Generation == _appliedLobbyGeneration)
            {
                // Same lobby, but the roster drawn here can still drift from the host's: a roster
                // event that landed while this instance was gated out, or two writes collapsed into
                // one delta. The host kicked an AI and a guest kept drawing it (2026-10 playtest).
                // The snapshot is the truth - once a second, redraw from it when they disagree.
                if (IsClientMode && config != null && ClientRosterDrifted(lobby))
                {
                    CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                        $"[ArcadeConfigModal] Guest roster drifted from lobby gen {lobby.Generation} " +
                        $"(drawn pc={config.PlayerCount} ai=[{string.Join(",", config.AIDomains)}], " +
                        $"host pc={lobby.PlayerCount} ai={lobby.AiCount}) - redrawing from the snapshot.");
                    HandleRosterChangedOnClient(lobby.PlayerCount, lobby.DomainCount, lobby.PlacedAiDomains(),
                                                lobby.PlacedAiVessels(), lobby.PlacedAiDifficulties());
                }
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeConfigModal] Lobby gen {lobby.Generation} was never drawn on this guest " +
                $"(showing {_appliedLobbyGeneration}) - opening it now.");

            HandleConfigOpenedOnClient(lobby.GameMode, lobby.Intensity, lobby.PlayerCount,
                                       lobby.MaxPlayers, lobby.DomainCount);
        }

        /// <summary>
        /// Called on non-host clients when the host closes the modal or starts a game.
        /// </summary>
        void HandleConfigClosedOnClient()
        {
            // Same two-instance gate as HandleConfigOpenedOnClient: the Maelstrom window's copy
            // of this component never opened, so it has nothing to close - and ModalWindowOut on
            // it would play a close animation on a window the player may be using.
            if (!UsesLaunchPanels) return;

            _isClientMode = false;
            _vesselConfirmed = false;
            _vesselSeat = OwnVesselSeat;
            ReleaseArenaHullClaim();
            _appliedLobbyGeneration = 0;
            DespawnAllChips();

            // A panel in its own window is closed through the panel, exactly as the host's close
            // does it - ModalWindowOut below only reaches THIS window. Under the same _closing
            // guard, because that window reports its close back as OnHostModalClosed and a guest
            // must not answer it with a second close broadcast.
            _closing = true;
            if (_activePanel) _activePanel.Hide();
            ModalWindowOut();
            _closing = false;
        }

        /// <summary>
        /// Disables host-only controls when in client mode.
        /// Intensity buttons and player count stepper become non-interactable.
        /// Domain selection, vessel selection, and the Start/Confirm button remain
        /// interactive for all players (host and clients).
        /// </summary>
        void ApplyHostOnlyInteractability()
        {
            bool isHost = !IsClientMode;

            // Intensity buttons - read-only for clients
            foreach (var button in ActiveIntensityButtons)
            {
                if (!button) continue;
                var uiButton = button.GetComponent<Button>();
                if (uiButton) uiButton.interactable = isHost;
            }

            if (_activePanel) _activePanel.SetHostControlsInteractable(isHost);

            // Steppers - visible for all, but only host can change them
            if (pcStepper) pcStepper.SetInteractable(isHost);
            if (dcStepper) dcStepper.SetInteractable(isHost);
        }

        /// <summary>
        /// Resets the ready-up UI to its initial state: Start button visible,
        /// "Waiting for others..." label hidden.
        /// </summary>
        void ResetReadyUpUI()
        {
            _localPlayerReady = false;
            _readyCount = 0;
            if (_activePanel) _activePanel.SetReadyUpState(false);
            if (RequiresVesselConfirmation) RefreshVesselPicker();   // no longer ready: CHANGE is offered again
        }

        #endregion
    }
}
