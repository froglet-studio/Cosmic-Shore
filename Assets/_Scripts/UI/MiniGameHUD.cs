using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Threading;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Cysharp.Threading.Tasks;
using CosmicShore.Soap;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Gameplay;
using CosmicShore.UI;
using Reflex.Attributes;
using Reflex.Core;
using Reflex.Injectors;
namespace CosmicShore.UI
{
    [RequireComponent(typeof(MiniGameHUDView))]
    public class MiniGameHUD : MonoBehaviour
    {
        [Header("Words (empty shows nothing)")]
        [Tooltip("The skip button's label on the first-login guide.")]
        [SerializeField] string skipLabel = "SKIP >";

        [Header("Data")]
        [Inject] protected GameDataSO gameData;
        [Inject] protected Container _diContainer;

        [Header("Objective Indicator")]
        [Tooltip("Auto-creates an off-screen objective indicator at runtime when the game mode supports one (SkimRace, Joust). Disable to wire your own indicator manually in the scene.")]
        [SerializeField] protected bool autoCreateObjectiveIndicator = true;
        ObjectiveIndicator _autoCreatedIndicator;
        // Mode the auto-created indicator's provider was resolved for; a client can reach
        // Start() before the config ClientRpc lands (see RefreshObjectiveProviderForCurrentMode).
        GameModes _objectiveProviderMode = GameModes.Random;
        IObjectiveProvider _objectiveProvider;

        [Header("View")]
        [SerializeField] protected MiniGameHUDView view;

        [Header("Related UI Components")]
        [SerializeField] private Scoreboard scoreboard;

        [Tooltip("Connecting panel (sibling of the HUD with its own camera + CanvasGroup), shown ~2s " +
                 "before the pre-game cinematic. The HUD hides (CG 0) while it's up. Leave null in scenes without it.")]
        [SerializeField] private ConnectingPanelController connectingPanel;

        [Header("Volume / Pause Button (universal domain-volume gauge)")]
        [Tooltip("The in-game pause button. The domain-volume hex gauge is auto-attached to it so the SAME gauge trains as the pause button across every gameplay scene. Leave null to auto-find a button named \"Volume / Pause Button\" under the HUD canvas.")]
        [SerializeField] protected UnityEngine.UI.Button volumePauseButton;
        [Tooltip("Optional pre-placed indicator. Leave null to attach/create one on the volume-pause button at runtime.")]
        [SerializeField] protected DomainVolumeIndicator volumeIndicator;

        [Header("Event Channels")]
        [SerializeField] private ScriptableEventInt onMoundDroneSpawned;
        [SerializeField] private ScriptableEventInt onQueenDroneSpawned;
        [SerializeField] private ScriptableEventVesselHUDData onShipHUDInitialized;
        [SerializeField] private ScriptableEventNoParam OnResetForReplay;

        [Header("Pre-Game Cinematic")]
        [SerializeField] private PreGameCinematicController preGameCinematic;
        [SerializeField] private Vector3 cinematicLookAtCenter = Vector3.zero;
        [SerializeField] private bool enablePreGameCinematic = true;

        [Header("AI Tracking")]
        [SerializeField] protected bool isAIAvailable;

        [Header("Avatar Icons")]
        [SerializeField] protected SO_ProfileIconList profileIconList;
        [SerializeField] protected SO_AIProfileList aiProfileList;

        protected IRoundStats localRoundStats;
        protected Dictionary<string, PlayerScoreEntry> _aiCards = new();
        private Dictionary<IRoundStats, Action> _aiScoreHandlers = new();
        private PlayerScoreEntry _localPlayerCard;
        private Dictionary<string, AIProfile> _assignedAIProfiles = new();

        private CancellationTokenSource _lifecycleCts;
        private bool _readyButtonUnlocked;

        private void OnValidate()
        {
            if (view == null) view = GetComponent<MiniGameHUDView>();
        }

        private void Awake()
        {
            HideRetiredPipPanel();

            if (enablePreGameCinematic && preGameCinematic == null)
                EnsurePreGameCinematic();
        }

        /// <summary>
        /// The picture-in-picture rear view is RETIRED in favour of the full-screen look-back
        /// camera (<c>VesselRearView</c>, Docs/REAR_VIEW.md), so the panel must never appear.
        ///
        /// <para><b>Retiring it in code rather than only in the prefab is the load-bearing
        /// half.</b> <c>Pip.prefab</c>'s own root ships INACTIVE, but both
        /// <c>CORE/GameCanvas.prefab</c> and <c>Panels/MiniGameHUD.prefab</c> carry an
        /// <c>m_IsActive: 1</c> override on their nested instance — so the panel is on by
        /// default and was only ever switched off by a vessel announcing it was not the local
        /// pilot's. Simply removing the grant would therefore have left a dead panel showing a
        /// stale render texture in every mode. The overrides are corrected too, but fifteen
        /// scenes carry structural FORKS of that canvas (Docs/GAMECANVAS.md §9) and a fork's own
        /// copy is out of the prefab's reach; this stand-down is what covers them.</para>
        /// </summary>
        void HideRetiredPipPanel()
        {
            // Resolve the view here too: it is auto-wired only in OnValidate (editor-only), so a
            // scene fork that lost the serialized reference would otherwise stand nothing down.
            if (view == null) view = GetComponent<MiniGameHUDView>();
            if (view != null && view.Pip != null)
                view.Pip.SetActive(false);
        }

        /// <summary>
        /// Auto-creates a PreGameCinematicController with a skip button
        /// when none is assigned via Inspector.
        /// </summary>
        private void EnsurePreGameCinematic()
        {
            // Check if one already exists in the scene
            preGameCinematic = FindAnyObjectByType<PreGameCinematicController>();
            if (preGameCinematic != null) return;

            // Create the cinematic controller
            var cinematicGO = new GameObject("PreGameCinematic");
            cinematicGO.transform.SetParent(transform.parent, false);
            preGameCinematic = cinematicGO.AddComponent<PreGameCinematicController>();

            // Create skip button on the HUD canvas
            var skipGO = new GameObject("SkipCinematicButton");
            skipGO.transform.SetParent(transform.parent, false);

            var skipRect = skipGO.AddComponent<RectTransform>();
            skipRect.anchorMin = new Vector2(1f, 0f);
            skipRect.anchorMax = new Vector2(1f, 0f);
            skipRect.pivot = new Vector2(1f, 0f);
            skipRect.anchoredPosition = new Vector2(-30f, 30f);
            skipRect.sizeDelta = new Vector2(120f, 45f);

            var skipImage = skipGO.AddComponent<Image>();
            skipImage.color = new Color(0f, 0f, 0f, 0.5f);

            var skipButton = skipGO.AddComponent<Button>();
            skipButton.targetGraphic = skipImage;

            // Add text label
            var textGO = new GameObject("Text");
            textGO.transform.SetParent(skipGO.transform, false);

            var textRect = textGO.AddComponent<RectTransform>();
            textRect.anchorMin = Vector2.zero;
            textRect.anchorMax = Vector2.one;
            textRect.sizeDelta = Vector2.zero;

            var tmpText = textGO.AddComponent<TextMeshProUGUI>();
            tmpText.text = skipLabel;
            tmpText.fontSize = 18;
            tmpText.alignment = TextAlignmentOptions.Center;
            tmpText.color = Color.white;

            var skipCanvasGroup = skipGO.AddComponent<CanvasGroup>();

            preGameCinematic.SetupSkipButton(skipButton, skipCanvasGroup);
        }

        protected virtual void OnEnable()
        {
            _lifecycleCts?.Cancel();
            _lifecycleCts?.Dispose();
            _lifecycleCts = new CancellationTokenSource();

            _readyButtonUnlocked = false;
            CleanupUI();
        }

        protected virtual void Start()
        {
            SubscribeToEvents();

            EnsureReadyButtonWiring();
            EnsureObjectiveIndicator();
            EnsureVolumeIndicator();
            EnsureSpectatorBadge();
            EnsurePilotSwapIndicator();
            PrewarmPauseMenu();

            // If OnClientReady already fired before we subscribed (client race condition:
            // RPCs can resolve in the same frame as scene load, before Start() runs),
            // handle it now. LocalPlayer.Vessel being set means InitializePair() already ran.
            if (gameData?.LocalPlayer?.Vessel != null)
            {
                HandleClientReady().Forget();
            }
        }

        /// <summary>
        /// Connects the Ready button to the scene's game controller in code when it is not already
        /// wired through a persistent UnityEvent.
        ///
        /// <see cref="MiniGameControllerBase.OnReadyClicked"/> is public on the BASE class, so the
        /// per-scene UnityEvent hookups that name a concrete controller type
        /// (<c>SkimRaceController</c>, <c>JoustController</c>, ...) never needed to be
        /// per-scene at all - and each one was an override parked in the scene, masking the shared
        /// prefab. Resolving it here means a NEW game-mode scene can drop GameCanvas.prefab in and
        /// the Ready button works with zero inspector wiring.
        ///
        /// A scene that already carries a persistent listener targeting a controller is left
        /// completely alone, so nothing double-fires while the old wiring is still in place.
        /// </summary>
        protected virtual void EnsureReadyButtonWiring()
        {
            var button = view != null ? view.ReadyButton : null;
            if (button == null) return;

            // The waiting state listens to the press whoever starts the countdown.
            button.onClick.RemoveListener(OnLocalReadyPressed);
            button.onClick.AddListener(OnLocalReadyPressed);

            if (HasPersistentControllerListener(button)) return;

            var controller = FindAnyObjectByType<MiniGameControllerBase>(FindObjectsInactive.Include);
            if (controller == null) return;   // menu / tool scenes have no controller - nothing to wire

            // Idempotent: removing first means a re-entry (scene reload replay, HUD re-enable)
            // can never stack a second runtime listener on the same button.
            button.onClick.RemoveListener(controller.OnReadyClicked);
            button.onClick.AddListener(controller.OnReadyClicked);
        }

        /// <summary>
        /// True when the button already has an inspector-authored call into a game controller.
        /// Checked against the live target object rather than the serialized type name, so a
        /// renamed or subclassed controller still counts.
        /// </summary>
        static bool HasPersistentControllerListener(Button button)
        {
            for (int i = 0, n = button.onClick.GetPersistentEventCount(); i < n; i++)
            {
                var target = button.onClick.GetPersistentTarget(i);
                if (target is MiniGameControllerBase) return true;
                if (target is Component c && c.GetComponent<MiniGameControllerBase>() != null) return true;
            }
            return false;
        }

        /// <summary>
        /// Auto-creates an off-screen objective indicator and the matching
        /// provider for the current game mode, if the scene doesn't already
        /// have one. The indicator is created even without a matching provider
        /// so the UI element is always visible in debug mode - useful for
        /// verifying that rendering works before wiring up provider logic.
        /// </summary>
        protected virtual void EnsureObjectiveIndicator()
        {
            if (!autoCreateObjectiveIndicator) return;
            if (FindAnyObjectByType<ObjectiveIndicator>() != null) return;

            IObjectiveProvider provider = gameData != null
                ? CreateObjectiveProviderForGameMode(gameData.GameMode)
                : null;

            _objectiveProvider = provider;
            _objectiveProviderMode = gameData != null ? gameData.GameMode : GameModes.Random;

            Transform canvasRoot = transform.parent != null ? transform.parent : transform;
            _autoCreatedIndicator = ObjectiveIndicator.CreateRuntime(canvasRoot, provider);
        }

        /// <summary>
        /// Re-resolves the objective provider if the game mode changed since the indicator was
        /// built. <see cref="Start"/> can run BEFORE
        /// <c>MultiplayerMiniGameControllerBase.SyncGameConfigToClients_ClientRpc</c> lands on a
        /// client, so the first resolve can be made against whatever mode this machine happened to
        /// be carrying (the previous game's, or the menu's) - which silently gives the arrow
        /// another mode's provider, e.g. one that points at other PLAYERS in a mode whose
        /// objective is a crystal. Cheap and idempotent: a no-op whenever the mode already agrees.
        /// </summary>
        protected void RefreshObjectiveProviderForCurrentMode()
        {
            if (gameData == null || _autoCreatedIndicator == null) return;
            if (gameData.GameMode == _objectiveProviderMode) return;

            _objectiveProviderMode = gameData.GameMode;

            // Retire the stale provider's GameObject; CreateProviderComponent makes a new child
            // each call, so without this the old one keeps running its OnEnable subscriptions.
            var stale = _objectiveProvider as MonoBehaviour;

            var fresh = CreateObjectiveProviderForGameMode(gameData.GameMode);
            _objectiveProvider = fresh;
            _autoCreatedIndicator.Configure(fresh);

            if (stale != null) Destroy(stale.gameObject);
        }

        /// <summary>
        /// Warms the (inactive) pause menu panel under this HUD's canvas at scene start,
        /// so the first pause tap doesn't pay the panel's whole activation cost (child
        /// Awake/OnEnable, layout, TMP mesh generation) as a mid-gameplay hitch. The
        /// panel starts inactive in every scene and therefore cannot warm itself.
        /// </summary>
        void PrewarmPauseMenu()
        {
            var canvas = GetComponentInParent<Canvas>();
            Transform root = canvas ? canvas.transform : transform.root;
            var pauseMenu = root.GetComponentInChildren<PauseMenu>(true);
            if (pauseMenu != null)
                pauseMenu.Prewarm();
        }

        /// <summary>
        /// ESCAPE — or the pad's START — presses this scene's Volume / Pause button. That is the
        /// whole implementation on purpose: the key does not open the overview itself, it invokes
        /// the BUTTON, so whatever that button is authored to do in this scene is exactly what the
        /// key does and the two can never say different things. The same one gesture
        /// (<see cref="OverviewGesture"/>) exits freestyle in Menu_Main, so the loop reads the
        /// same everywhere.
        ///
        /// <para>It is also what lets a mouse pilot keep flying: the only control they would
        /// otherwise need a cursor for is this button, so the mouse scheme never hands the cursor
        /// back mid-flight. It is released when the overview actually opens — the pause path
        /// pauses the input controller, and the strategy unlocks it there.</para>
        ///
        /// <para>Guarded on <c>PauseSystem.Paused</c> because the button OPENS the overview rather
        /// than toggling it: re-invoking it while the menu is already up would just re-show an
        /// open panel. Closing is the panel's own Resume button, which the released cursor can
        /// reach.</para>
        /// </summary>
        protected virtual void Update()
        {
            // Two paused-ness tests, because the multiplayer overview never freezes time:
            // OnClickMultiplayerPauseButton pauses only the local player's input, so PauseSystem
            // alone would let a second Escape re-invoke the button on an already-open panel.
            if (CosmicShore.Core.PauseSystem.Paused) return;
            // `?.` on an interface reference skips Unity's destroyed-object check, so a Player torn
            // down by a replay's scene reload passed it and threw every frame. Test it as an Object.
            var localPlayer = gameData != null ? gameData.LocalPlayer : null;
            if (localPlayer is UnityEngine.Object lpo && !lpo) return;
            if (localPlayer?.InputStatus?.Paused == true) return;
            if (!OverviewGesture.RequestedThisFrame()) return;

            // The cached field, never ResolveVolumePauseButton(): that falls back to a
            // GetComponentsInChildren sweep of the whole canvas, and a scene with no such button
            // would pay for it every frame. Start already resolved it.
            if (volumePauseButton && volumePauseButton.isActiveAndEnabled
                                  && volumePauseButton.interactable)
                volumePauseButton.onClick.Invoke();
        }

        /// <summary>
        /// Attaches the universal domain-volume hex gauge to this scene's "Volume /
        /// Pause Button" so the same gauge trains players as the in-game pause button
        /// everywhere (it mirrors MenuMiniGameHUD.EnsureDomainVolumeIndicator for the
        /// menu). The button keeps its authored onClick (open PauseMenu) - the gauge
        /// only replaces the button's face. Runs in Start so the injected gameData can
        /// be handed to the runtime-added component (which never gets Reflex injection).
        /// </summary>
        protected virtual void EnsureVolumeIndicator()
        {
            var button = ResolveVolumePauseButton();
            if (!button) return;

            if (!volumeIndicator)
                volumeIndicator = button.GetComponent<DomainVolumeIndicator>();
            if (!volumeIndicator)
                volumeIndicator = button.gameObject.AddComponent<DomainVolumeIndicator>();

            volumeIndicator.SetGameData(gameData);
        }

        /// <summary>
        /// Returns the serialized volume-pause button, or auto-finds one named
        /// "Volume / Pause Button" under the HUD canvas so the gauge appears without
        /// per-prefab wiring (the GameCanvas prefabs already carry that button).
        /// </summary>
        UnityEngine.UI.Button ResolveVolumePauseButton()
        {
            if (volumePauseButton) return volumePauseButton;

            var canvas = GetComponentInParent<Canvas>();
            Transform root = canvas ? canvas.transform : transform.root;
            foreach (var btn in root.GetComponentsInChildren<UnityEngine.UI.Button>(true))
            {
                if (btn && btn.name == "Volume / Pause Button")
                {
                    volumePauseButton = btn;
                    return btn;
                }
            }
            return null;
        }

        IObjectiveProvider CreateObjectiveProviderForGameMode(GameModes mode)
        {
            switch (mode)
            {
                case GameModes.SkimRace:
                    return CreateProviderComponent<SkimRaceObjectiveProvider>("ObjectiveProvider_SkimRace");
                case GameModes.Joust:
                    return CreateProviderComponent<JoustObjectiveProvider>("ObjectiveProvider_Joust");
                case GameModes.AstroLeague:
                    return CreateProviderComponent<AstroLeagueObjectiveProvider>("ObjectiveProvider_AstroLeague");
                case GameModes.DogFight:
                    return CreateProviderComponent<DogFightObjectiveProvider>("ObjectiveProvider_DogFight");
                case GameModes.Rampage:
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Rampage");
                case GameModes.ScarabScramble:
                    return CreateProviderComponent<ScarabScrambleObjectiveProvider>("ObjectiveProvider_ScarabScramble");
                case GameModes.WreckingBall:
                    // Scramble's provider on purpose: your team's nearest live ball, else the
                    // nearest forge-source crystal - the ball IS the demolition tool here, and a
                    // pilot with no ball needs the crystal that makes one.
                    return CreateProviderComponent<ScarabScrambleObjectiveProvider>("ObjectiveProvider_WreckingBall");
                case GameModes.Broadside:
                    // Dog Fight's provider on purpose: the nearest OPPOSING pilot. It is the
                    // same question in a mixed fleet as in a single-hull one - which way is
                    // the fight - and the arrow must not try to name a weapon, because seven
                    // hulls answer "what do I do when I get there" differently.
                    return CreateProviderComponent<DogFightObjectiveProvider>("ObjectiveProvider_Broadside");
                case GameModes.Undertow:
                    // The Bends' provider on purpose: the nearest pilot this player may bend. The
                    // domain check is the whole point (teammates cannot be caught in your plate),
                    // and a caged arena is exactly where "which way is the fight" needs answering.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Undertow");
                case GameModes.Switchback:
                    // The arrow is a gate race's ONLY answer to "which of these identical rings
                    // is mine next" - the gates are deliberately all neutral, so nothing in the
                    // shared world says whose turn a ring is.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Switchback");
                case GameModes.Waystation:
                    // Same provider, and it matters MORE here than in any other gate race: a
                    // cluster is a knot of identical rings a few hundred units across, and the
                    // one you owe is the only thing telling you which way out of the knot your
                    // next FOLD is aimed from.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Waystation");
                case GameModes.Headlong:
                    // Same provider: it asks whichever GateRaceController is in the scene, and on
                    // a lapped circuit "your next gate" is the only thing that distinguishes two
                    // pilots on the same ring at the same moment.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Headlong");
                case GameModes.Tollway:
                    return CreateProviderComponent<TollwayObjectiveProvider>("ObjectiveProvider_Tollway");
                case GameModes.Breakwater:
                    // Same provider again: Breakwater is a GateRaceController like the other two,
                    // and its stations are identical to each other AND to every domain, so the
                    // arrow is the only thing that says which one is yours next.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Breakwater");
                case GameModes.Salvo:
                    // Same provider as Rampage on purpose: the arrow answers "where is the
                    // nearest managed omni crystal", and in Salvo that crystal IS the missile
                    // economy (the wingman reload), so it is the one thing worth pointing at.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Salvo");
                case GameModes.Hijack:
                    return CreateProviderComponent<HijackObjectiveProvider>("ObjectiveProvider_Hijack");
                case GameModes.Railrush:
                    // Dog Fight's provider on purpose: the nearest OPPOSING pilot. The score is a spike in a
                    // rival's hull, so "which way is the fight" is the one question; the rails are in plain sight.
                    return CreateProviderComponent<DogFightObjectiveProvider>("ObjectiveProvider_Railrush");
                case GameModes.Skein:
                    // Mandatory rather than a nicety, for Switchback's reason: every ring on the
                    // cable is neutral Blue, so nothing in the SHARED world says whose turn a ring
                    // is. The arrow is per-viewer by construction, which is what a per-pilot fact
                    // needs - and repainting the next ring in the pilot's domain colour would
                    // spend the switch vocabulary's RESERVED colour on a ring that hands nobody a
                    // domain.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Skein");
                case GameModes.Redline:
                    // Same provider as Headlong: a lapped circuit of identical neutral rings,
                    // and "your next gate" is the only thing that tells two pilots on the same
                    // ring at the same moment apart.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Redline");
                case GameModes.GrizzlyTime:
                    // Redline's answer on the Grizzly's circuit: identical neutral rings, so
                    // the per-viewer arrow is the only thing that names YOUR next gate.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_GrizzlyTime");
                case GameModes.Slingshot:
                    // Redline's answer on the Stoat's circuit: identical neutral rings, so the
                    // per-viewer arrow is the only thing that names YOUR next gate.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Slingshot");
                case GameModes.Warpline:
                    // The same answer on the Stoat's warp circuit: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Warpline");
                case GameModes.ThresherTime:
                    // Grizzly Time's answer on the Thresher's circuit: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_ThresherTime");
                case GameModes.WrasseRun:
                    // The same answer on the Wrasse and Grouper's circuit: the arrow names the ring the
                    // Grouper must carry the kite's plane through.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_WrasseRun");
                case GameModes.BurrowRun:
                    // The same answer on the Meerkat's wormhole circuit: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_BurrowRun");
                case GameModes.ScarabRally:
                    // Switchback's answer on the Scarab's ring race: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_ScarabRally");
                case GameModes.Thornline:
                    // Switchback's answer on the Shrike's sling race: neutral rings, a per-viewer arrow (the thorn sits
                    // straight behind the ring it points at).
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Thornline");
                case GameModes.Spearline:
                    // Switchback's answer on the Swordfish's sealed circuit: neutral rings, a per-viewer arrow (the seal
                    // sits in the ring's mouth, so the arrow points at what to cut).
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Spearline");
                case GameModes.DecoyRun:
                    // the Jacks' Time race: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_DecoyRun");
                case GameModes.Breach:
                    // the Orca's Time race: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Breach");
                case GameModes.SlipLine:
                    // the Honeyguide's Time race: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_SlipLine");
                case GameModes.PerchRun:
                    // the Goby's Time race: neutral rings, a per-viewer arrow.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_PerchRun");
                case GameModes.SerpentTime:
                    // The circuit answer once more, on the Serpent's pellet circuit.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_SerpentTime");
                case GameModes.BrittleStarTime:
                    // ...and on the Brittle Star's Speed Mode circuit.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_BrittleStarTime");
                case GameModes.LanternRun:
                    // ...and on the Angler's paint-and-dash circuit: the arrow names the next ring, the clusters are
                    // what the pilot paints on the way.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_LanternRun");
                case GameModes.Regatta:
                    // Same provider once more: a lapped circuit of neutral rings. The rails are
                    // painted per DOMAIN and say which lane is yours; they say nothing about which
                    // ring is next, so the arrow is still the only per-pilot answer.
                    return CreateProviderComponent<RaceGateObjectiveProvider>("ObjectiveProvider_Regatta");
                case GameModes.Bloomrush:
                    // Rampage's provider again, and again on purpose: the nearest managed omni
                    // crystal is the Kabloom trigger — the "cash in now?" half of the mode's
                    // one decision, and exactly what the arrow should point at.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Bloomrush");
                case GameModes.Dustup:
                    // The Bends' provider: the nearest pilot this player may dust. The domain
                    // check is the whole point - the dust spares teammates - and a duel between
                    // the fleet's two slowest-turning hulls is won by whoever FINDS the other.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Dustup");
                case GameModes.SerpentHood:
                    // The Bends' provider again: the nearest pilot this player may snipe. In a 3,600 u cell the
                    // duel is won by whoever FINDS the other first, then lines them up - the arrow answers the
                    // first half; the scope, the nests and the cloak are the second.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_SerpentHood");
                case GameModes.Jackstraw:
                    // The Bends' provider again: the nearest pilot this player may strike. In the heap the hard half
                    // is finding a line through the sticks to them; the arrow answers where, the whip answers how.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Jackstraw");
                case GameModes.Bullrush:
                    // The Bends' provider again: the nearest pilot this player may gore. A gore is a ram from behind at
                    // speed, so the arrow answers who; the Ramp Spool's straight line answers how.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Bullrush");
                case GameModes.Windrow:
                    // Tapestry's answer: the nearest opposing pilot is where their freshest row is, because a trail is
                    // laid behind its pilot. That is the raid half; laying your own needs no arrow.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Windrow");
                case GameModes.Landslide:
                    // Cleave's answer: the densest hostile mass still standing, where a plough pass breaks the most.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Landslide");
                case GameModes.Flatline:
                    // The Bends' provider: the nearest pilot this player may hit. The panes hide pilots from rounds
                    // and the cords reach through them, so the question every second is where the rival is.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Flatline");
                case GameModes.Riposte:
                    // The Bends' provider again: the nearest pilot this player may strike. The sword lands only while
                    // the Swordfish is the faster, so the arrow answers where and the ramp answers how.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Riposte");
                case GameModes.Kelpwood:
                    // The Bends' provider again: the nearest pilot this player may bite. In the kelp the hard half is
                    // keeping them under the nose long enough to lock; the arrow answers where.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Kelpwood");
                case GameModes.Corona:
                    // The Bends' provider again: the nearest pilot this player may graze. The way to them is through
                    // the gates, and the cash-out is always the heart, so the arrow only has to answer who.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Corona");
                case GameModes.Shockfront:
                    // The Stoat's charge duel: the arrow answers "which rival do I sling past?", Dustup's question.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Shockfront");
                case GameModes.Fulmen:
                    // The Stoat's space race: the contested omni crystal IS the weapon, Rampage's question.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Fulmen");
                case GameModes.Sentry:
                    // The Bends' provider again: the nearest pilot this player may zap. A sentinel stands where the
                    // soliton formed, so the question is where the rival is about to fly; the heart is always the
                    // other answer, and the shells make it plain.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Sentry");
                case GameModes.Warren:
                    // Tapestry's answer: the nearest opposing pilot is where their freshest mass is, laid behind them,
                    // and so where a soliton's swallow raids. Your own mass needs no arrow - you lay it where you fly.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Warren");
                case GameModes.CaveIn:
                    // Shatterplane's answer: the densest standing hostile mass, the nearest big plate still up. A
                    // soliton formed beside it swallows it and fires it at whatever stands past its way out.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_CaveIn");
                case GameModes.Standoff:
                    // The Bends' provider again: the nearest pilot this player may blast. The posts hide pilots and
                    // the bombs fly through them, so the question every second is where the rival is.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Standoff");
                case GameModes.Harvest:
                    // Rampage's provider again: the nearest managed omni crystal, in the field's clear centre. The
                    // sheaves are in plain sight; the crystal is the windmill - the one thing worth racing to.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Harvest");
                case GameModes.Glasshouse:
                    // Rampage's provider: the nearest managed omni crystal. In the garden that crystal is the next
                    // SEED (and a creature), the one thing a pilot has to go and fetch; the planting and the tending
                    // happen wherever the pilot lets go of the lure.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Glasshouse");
                case GameModes.PodHunt:
                    // The Bends' provider: the nearest pilot this crew may blast. The gunners fly the missiles; the
                    // helm's job is to bring a rival into their reach.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_PodHunt");
                case GameModes.IceShelf:
                    // Rampage's provider: the nearest managed omni crystal - a missile for every seat, the ammunition
                    // that keeps rival gunners off the shelf.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_IceShelf");
                case GameModes.DepthCharge:
                    // Rampage's provider, in Rampage's own forest: the nearest managed omni crystal (a missile per
                    // seat). The forest itself is in plain sight.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_DepthCharge");
                case GameModes.Flitstrike:
                    // The Bends' provider: the nearest pilot this player may strike. The Flit is a short dart along the
                    // nose, so the whole question is where the rival is and how to come at them dead ahead.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Flitstrike");
                case GameModes.Honeycomb:
                    // Rampage's provider: the nearest managed omni crystal. In Honeycomb that crystal is the next HIVE -
                    // the comb of your prisms and the Ratel's hive puzzle - the one thing worth flying to.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Honeycomb");
                case GameModes.Woodpecker:
                    // Densest standing hostile mass (Sirocco's answer): the forest rings the cell, and the arrow names the
                    // stand worth pecking through - the point Woodpecker's AI pecking runs steer to.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Woodpecker");
                case GameModes.Haul:
                    // Rampage's provider: the nearest managed omni crystal - a Windmill, whose spinning ball steals
                    // everything it sweeps. The bales hang in plain sight.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Haul");
                case GameModes.Hedgerow:
                    // Rampage's provider: the nearest managed omni crystal - each one re-shields every active wall
                    // the Serpent owns. The hedges stand in plain sight.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Hedgerow");
                case GameModes.Longshot:
                    // Rampage's provider: the nearest managed omni crystal. The lances hang in plain sight, and the
                    // scope's reticle is the aid that matters.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Longshot");
                case GameModes.Chum:
                    // Rampage's provider: the nearest managed omni crystal, which is a creature for the school - the
                    // one thing to fetch. The reef's shoals hang in plain sight; the brush finds them.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Chum");
                case GameModes.Starweave:
                case GameModes.Tapestry:
                    // (Starweave shares it: a rival's freshest weave is behind them, which is where a raid goes.)
                    // The same provider, answering the RAID half of the mode: the nearest
                    // opposing pilot is where the freshest opposing paint is, because a pilot's
                    // wake is laid behind them. The PAINT half needs no arrow - you paint where
                    // you are.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Tapestry");
                case GameModes.Palisade:
                    // Tapestry's answer: the nearest rival, whose freshest afterimages are behind them. Building needs no
                    // arrow - you build where you are.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Palisade");
                case GameModes.CleanerRam:
                    // The Bends' provider again: the nearest pilot this player may ram. The ram happens on the kite's
                    // board, so the Grouper's whole job is putting a rival under it; the arrow answers where.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_CleanerRam");
                case GameModes.Reefbuild:
                    // Tapestry's answer: the BUILD half needs no arrow (the kite lays the reef where it loops), and the
                    // nearest opposing pilot is where the freshest opposing reef is - the raid half.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Reefbuild");
                case GameModes.Blastline:
                    // Shatterplane's provider: the densest mass this player may destroy - where a Space loop's blast
                    // takes the most.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Blastline");
                case GameModes.Bends:
                    // The provider was written for this mode and borrowed by three others before
                    // the mode itself was registered: the nearest pilot this player may bend.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Bends");
                case GameModes.Cleave:
                    // The arena surrounds you, so "where is mass" has no answer - but "where is
                    // there still a LOT of it" does, and on the 2,160-unit open rungs it is far
                    // from obvious. Densest hostile mass, the query Cleave's AI raids with.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Cleave");
                case GameModes.Shatterplane:
                    // Densest standing hostile mass again: the plates are the only breakable mass in the cell, so the
                    // arrow names the nearest big plate still standing. Not a crystal: a crystal is a spare ring, and
                    // it already floats on a plate's axis in front of it.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Shatterplane");
                case GameModes.Larder:
                    // The Bends' provider: the nearest pilot this player may hit. Paint is a cone off the nose, so the
                    // question every second is where the rival is; the wreckage hides them from the missiles.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Larder");
                case GameModes.Thornbush:
                    // Rampage's provider: the nearest managed crystal. To a Shrike a crystal is a missile plant where it
                    // was taken, the one thing worth fetching; the nests go wherever the pilot docks in the heap.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Thornbush");
                case GameModes.Lancefall:
                    // Shatterplane's provider: the densest standing hostile mass - the nearest big plate still standing.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Lancefall");
                case GameModes.Marionette:
                    // The Bends' provider: the nearest pilot this player may strike. The creature is the weapon, so the
                    // question is which rival hull to ride it into.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Marionette");
                case GameModes.Gorge:
                    // Rampage's provider: the nearest managed omni crystal, which hatches a predator the wasp rides at
                    // once. The reef's shoals hang in plain sight.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Gorge");
                case GameModes.Treeline:
                    // Rampage's provider: the nearest managed omni crystal (the Squirrel's bursts into a ring of shielded
                    // blocks, mass on the books). The avenues stand in plain sight.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Treeline");
                case GameModes.Undermine:
                    // Cave-in's answer: the densest standing hostile mass - a rival's warren or the nearest plate still
                    // up. A soliton formed beside it swallows it; your own mass needs no arrow, you lay it where you fly.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Undermine");
                case GameModes.Stingherd:
                    // The Bends' provider: the nearest pilot this player may sting. The herd is driven, not flown, so
                    // the question is which rival hull to drive it at.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Stingherd");
                case GameModes.Trawl:
                    // Densest standing hostile mass: the net scores where prisms are packed tight enough to smash into
                    // each other, so the arrow names the nearest big sheaf still standing.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Trawl");
                case GameModes.Snap:
                    // The Bends' provider: the nearest pilot this pair may hit. The Goby's half of the hunt is turning
                    // its nose onto them to lock; the arrow answers where.
                    return CreateProviderComponent<BendsObjectiveProvider>("ObjectiveProvider_Snap");
                case GameModes.DenBuilder:
                    // Rampage's provider, Glasshouse's reason: the nearest omni crystal is the one thing to fetch; the
                    // dens are built wherever the pair perches.
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_DenBuilder");
                case GameModes.Riptide:
                    // Densest standing hostile mass, Shatterplane's reason: the plates are the field, and the Goby AI
                    // routes its islands through the same question.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Riptide");
                case GameModes.Sirocco:
                    // Same provider, same reason: the forest rings the cell, so the arrow names
                    // the densest standing hostile stand - the point Sirocco's AI erosion runs
                    // steer to. NOT Rampage's crystal: here the crystal is a pickup, not the weapon.
                    return CreateProviderComponent<HostileMassObjectiveProvider>("ObjectiveProvider_Sirocco");
                case GameModes.WildlifeLiberation:
                    // The nearest living creature, any colour - wildlife is quarry whatever it
                    // wears, and fauna are client-local, so this peer's registry IS what the
                    // pilot can shoot.
                    return CreateProviderComponent<WildlifeObjectiveProvider>("ObjectiveProvider_WildlifeLiberation");
                case GameModes.BroodRush:
                    // The nucleus: control is decided only by mass laid inside it, and every
                    // wave hatched under a claim is the score. Hidden while you are inside it.
                    return CreateProviderComponent<BroodRushObjectiveProvider>("ObjectiveProvider_BroodRush");
                case GameModes.Scurry:
                    // Rampage's provider: the nearest collectable MANAGED crystal. Scurry's
                    // crystals are neutral and manager-spawned, so this names exactly the
                    // scoring crystals and never a lifeform heart (SkimRace's own-domain filter
                    // would reject every one of them).
                    return CreateProviderComponent<RampageObjectiveProvider>("ObjectiveProvider_Scurry");
                case GameModes.Tandava:
                    // the swarm: one opponent loose in a closed cell - "where is it" is the whole question
                    return CreateProviderComponent<TandavaObjectiveProvider>("ObjectiveProvider_Tandava");
                case GameModes.TandavaSevering:
                    // Tandava's fork (Voyage 2): the same question, asked of its own controller
                    return CreateProviderComponent<TandavaSeveringObjectiveProvider>("ObjectiveProvider_TandavaSevering");
                default:
                    return null;
            }
        }

        T CreateProviderComponent<T>(string objectName) where T : MonoBehaviour, IObjectiveProvider
        {
            var go = new GameObject(objectName);
            go.transform.SetParent(transform, false);
            var component = go.AddComponent<T>();
            if (_diContainer != null)
                GameObjectInjector.InjectRecursive(go, _diContainer);
            return component;
        }

        protected virtual void OnDisable()
        {
            UnsubscribeFromEvents();

            _lifecycleCts?.Cancel();
            _lifecycleCts?.Dispose();
            _lifecycleCts = null;
        }

        /// <summary>
        /// Mid-turn scene exits (pause-menu Main Menu) destroy the HUD without
        /// OnMiniGameTurnEnd ever firing, leaking the per-stats handlers onto the
        /// players' RoundStats - which live on the persistent Player NetworkObjects
        /// and survive into the next game. Mirror the turn-end cleanup here so
        /// destruction always detaches them. See Docs/ScoringSystem/BUGS.md B15.
        /// </summary>
        protected virtual void OnDestroy()
        {
            if (localRoundStats != null)
                localRoundStats.OnScoreChanged -= UpdateScoreUI;

            foreach (var kvp in _aiScoreHandlers)
                kvp.Key.OnScoreChanged -= kvp.Value;
            _aiScoreHandlers.Clear();
        }

        protected virtual void SubscribeToEvents()
        {
            if (gameData != null)
            {
                gameData.OnClientReady.OnRaised += OnClientReady;
                gameData.OnMiniGameTurnStarted.OnRaised += OnMiniGameTurnStarted;
                gameData.OnMiniGameTurnStarted.OnRaised += ShowLocalVesselHUD;
                gameData.OnMiniGameTurnEnd.OnRaised += OnMiniGameTurnEnd;

                var resetEvent = OnResetForReplay != null ? OnResetForReplay : gameData.OnResetForReplay;
                if (resetEvent != null) resetEvent.OnRaised += ResetForReplay;
            }

            if (onMoundDroneSpawned != null) onMoundDroneSpawned.OnRaised += OnMoundDroneSpawned;
            if (onQueenDroneSpawned != null) onQueenDroneSpawned.OnRaised += OnQueenDroneSpawned;
            if (onShipHUDInitialized != null) onShipHUDInitialized.OnRaised += OnShipHUDInitialized;
        }

        protected virtual void UnsubscribeFromEvents()
        {
            if (gameData != null)
            {
                gameData.OnClientReady.OnRaised -= OnClientReady;
                gameData.OnMiniGameTurnStarted.OnRaised -= OnMiniGameTurnStarted;
                gameData.OnMiniGameTurnStarted.OnRaised -= ShowLocalVesselHUD;
                gameData.OnMiniGameTurnEnd.OnRaised -= OnMiniGameTurnEnd;

                var resetEvent = OnResetForReplay != null ? OnResetForReplay : gameData.OnResetForReplay;
                if (resetEvent != null) resetEvent.OnRaised -= ResetForReplay;
            }

            if (onMoundDroneSpawned != null) onMoundDroneSpawned.OnRaised -= OnMoundDroneSpawned;
            if (onQueenDroneSpawned != null) onQueenDroneSpawned.OnRaised -= OnQueenDroneSpawned;
            if (onShipHUDInitialized != null) onShipHUDInitialized.OnRaised -= OnShipHUDInitialized;
        }

        private void OnClientReady()
        {
            HandleClientReady().Forget();
        }

        private async UniTaskVoid HandleClientReady()
        {
            var ct = _lifecycleCts?.Token ?? CancellationToken.None;

            try
            {
                // The config ClientRpc has landed by now, so the game mode is authoritative -
                // rebuild the objective arrow's provider if Start() resolved it against a stale one.
                RefreshObjectiveProviderForCurrentMode();
                RefreshGoalStack();

                CleanupUI();
                HideLocalVesselHUD();
                UpdateTurnMonitorDisplay(string.Empty);
                UpdateLifeformCounterDisplay("0");
                view.UpdateScoreUI("0");
                ToggleReadyButton(false);

                // Connecting panel: hide the HUD (CG 0) while the panel (its own camera + reveal) holds
                // ~2s, then restore the HUD. The panel is a sibling with its own CanvasGroup, so it stays
                // visible while the HUD is hidden. The panel also HOLDS on the arena-ready gate
                // (PrismTrailBuilder.PollArenaReady): every announced build executed, every streamed
                // lay drained, AND every laid prism fully grown — the whole structure exists at full
                // scale before the player gets past the connecting screen. Nothing lays or blooms in
                // view during play. SetLoadGateHolding lets Prism boost creation-queue draining
                // while the screen is covered (gameplay slicing untouched).
                if (connectingPanel != null)
                {
                    Hide();
                    LoadInsights.Mark("Connecting panel shown (holding for arena build)");
                    PrismTrailBuilder.SetLoadGateHolding(true);
                    try
                    {
                        // The intro is made ready the moment the arena is, while the panel still covers
                        // it: its arena read and caption UI used to land on the reveal frame.
                        bool introPrepared = false;
                        await connectingPanel.ShowAsync(ct, () =>
                        {
                            if (!PrismTrailBuilder.PollArenaReady()) return false;
                            if (!introPrepared)
                            {
                                introPrepared = true;
                                PrepareIntro();
                            }
                            return true;
                        });
                    }
                    finally
                    {
                        PrismTrailBuilder.SetLoadGateHolding(false);
                    }
                }
                else
                {
                    // No panel wired in this mode — still hold on the same arena-ready gate
                    // (per-frame poll on static builder state; the wait is bounded by the build
                    // itself plus the builder's hard cap).
                    PrismTrailBuilder.SetLoadGateHolding(true);
                    try
                    {
                        while (!PrismTrailBuilder.PollArenaReady())
                            await UniTask.Yield(PlayerLoopTiming.Update, ct);
                    }
                    finally
                    {
                        PrismTrailBuilder.SetLoadGateHolding(false);
                    }

                    // Announce this machine's build even with no panel to draw it: a PEER's panel
                    // is waiting on this answer, and a mode that happens not to wire a connecting
                    // panel must not be able to hold everyone else on their loading screen.
                    gameData?.LocalPlayer?.ReportArenaReady();
                }

                // Load Time Insights ENDPOINT: the arena is complete (laid + fully grown) and the
                // connecting screen is done — the pre-game cinematic shows next. Everything after
                // this line is gameplay ceremony (cinematic, Ready, countdown), not load.
                LoadInsights.CompleteLoad("Loaded — arena complete (laid + grown), connecting screen done");
                Show();

                // A pilot who rejoined a running match (MatchRejoin, section 103) joined the turn while the panel was up:
                // no intro and no Ready - nobody else will press Ready again, so it would wait for good. Straight into
                // the race; OnMiniGameTurnStarted has already set up the score and the cards.
                if (gameData != null && gameData.IsTurnRunning)
                {
                    ShowLocalVesselHUD();
                    UpdateScoreUI();
                    return;
                }

                // Play pre-game cinematic if available
                if (enablePreGameCinematic && preGameCinematic != null)
                {
                    Transform playerTarget = gameData?.LocalPlayer?.Vessel?.Transform;
                    if (playerTarget != null)
                    {
                        bool cinematicDone = false;
                        void OnDone() => cinematicDone = true;
                        // Unsubscribed below: an anonymous handler stacked one per match on a controller
                        // that outlives none of them, each still flipping a finished match's flag.
                        preGameCinematic.OnCinematicFinished += OnDone;
                        try
                        {
                            // Every pilot's title card, lined up at the intro's end (Frogma Rev 186).
                            preGameCinematic.SetLineup(LineupCards(), ResolveDomainColor);
                            // The mode's own intro (a random one from its arena family); the orbit
                            // when the mode has none. Docs/IntroCameras/README.md.
                            preGameCinematic.Play(cinematicLookAtCenter, playerTarget, gameData.GameMode,
                                                  gameData.Vessels, LocalAccent());

                            while (!cinematicDone)
                                await UniTask.Yield(PlayerLoopTiming.PreUpdate, ct);
                        }
                        finally
                        {
                            preGameCinematic.OnCinematicFinished -= OnDone;
                        }
                    }
                }

                _readyButtonUnlocked = true;
                // The turn can have been joined while the intro played (a rejoin whose roster raised ClientReady
                // before the seat claim did): no Ready for a running turn.
                if (gameData != null && gameData.IsTurnRunning) return;
                ToggleReadyButton(true);
            }
            catch (OperationCanceledException)
            {
                // cancelled - nothing to do
            }
        }

        readonly List<TitleCardData> _lineupCards = new();

        /// <summary>
        /// One title card per pilot in the match, for the intro's line-up (Frogma Rev 186 "Match intro",
        /// Docs/MENU_REDESIGN_B.md section 268.11). A pilot's own card (their picks, replicated by the titles
        /// foundation) when it has arrived; otherwise a plain card from their callsign, team and vessel. AI pilots
        /// always get a plain card. The team is always this match's, and You is this machine's pilot.
        /// </summary>
        private List<TitleCardData> LineupCards()
        {
            _lineupCards.Clear();
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return _lineupCards;
            for (int i = 0, n = players.Count; i < n; i++)
            {
                var p = players[i];
                if (p == null) continue;
                bool ai = p.IsInitializedAsAI;
                bool you = !ai && p.IsLocalPilot;
                TitleCardData card = default;
                if (ai || !(p is Player networked && networked.TryGetTitleCard(out card)))
                {
                    card = TitleCardData.Plain(p.Name, p.Domain, p.Vessel?.VesselStatus?.VesselType ?? default, ai, you);
                    card.AvatarId = p.AvatarId;
                    if (ai) card.Avatar = ResolveAIAvatarSprite(p.Name);
                }
                // this match's team, and You / AI as this machine sees them (the legacy single-player spawn is not
                // network-spawned, so IsLocalPilot, not the payload, says who is flying here)
                card.Domain = p.Domain;
                card.IsYou = you;
                card.IsAI = ai;
                _lineupCards.Add(card);
            }
            return _lineupCards;
        }

        // The local pilot's domain colour, for the intro's lower third.
        private Color LocalAccent()
        {
            var player = gameData != null ? gameData.LocalPlayer : null;
            return player != null && gameData.ThemeManagerData != null
                ? gameData.ThemeManagerData.GetDomainUIAccentColor(player.Domain)
                : Color.white;
        }

        // The intro's library, pick, arena read and caption UI, made ready behind the connecting panel.
        private void PrepareIntro()
        {
            if (!enablePreGameCinematic || preGameCinematic == null) return;
            if (gameData != null && gameData.IsTurnRunning) return;   // a rejoiner joins a running turn: no intro
            Transform playerTarget = gameData?.LocalPlayer?.Vessel?.Transform;
            if (playerTarget == null) return;
            preGameCinematic.Prepare(cinematicLookAtCenter, playerTarget, gameData.GameMode, gameData.Vessels,
                                     LocalAccent());
        }

        private void ResetForReplay()
        {
            Show();
            _readyButtonUnlocked = true;
            CleanupUI();
            HideLocalVesselHUD();

            UpdateTurnMonitorDisplay(string.Empty);
            UpdateLifeformCounterDisplay("0");
            view.UpdateScoreUI("0");
        }

        protected virtual void OnMiniGameTurnStarted()
        {
            RefreshGoalStack();

            localRoundStats = gameData.LocalRoundStats;
            if (localRoundStats != null)
                localRoundStats.OnScoreChanged += UpdateScoreUI;

            SetupLocalPlayerCard();
            if (isAIAvailable) SetupAICards();
        }

        protected virtual void OnMiniGameTurnEnd()
        {
            if (localRoundStats != null)
                localRoundStats.OnScoreChanged -= UpdateScoreUI;

            CleanupLocalPlayerCard();
            if (isAIAvailable) CleanupAICards();

            UpdateTurnMonitorDisplay(string.Empty);
            UpdateLifeformCounterDisplay(string.Empty);
        }

        private void SetupLocalPlayerCard()
        {
            if (gameData.LocalPlayer == null || view.PlayerScoreEntryPrefab == null)
                return;

            // Avoid duplicate - reuse existing card if already created
            if (_localPlayerCard != null)
                return;

            var localPlayer = gameData.LocalPlayer;
            var card = Instantiate(view.PlayerScoreEntryPrefab, view.PlayerScoreContainer);
            var teamColor = ResolveDomainColor(localPlayer.RoundStats?.Domain ?? Domains.Jade);
            card.Setup(localPlayer.Name, 0, teamColor, true, 0);

            var sprite = ResolveAvatarSprite(localPlayer.AvatarId);
            card.SetAvatar(sprite);

            _localPlayerCard = card;
        }

        /// <summary>
        /// Single source of truth for a domain's UI color - the same ColorSet the vessels
        /// and prisms read from (ThemeManagerData.ColorSet -> TrailHighlightColor). Neutral
        /// gray if the theme isn't available. See Docs/ScoringSystem/REFACTOR.md R5.
        /// </summary>
        protected Color ResolveDomainColor(Domains domain) =>
            gameData != null && gameData.ThemeManagerData != null
                ? gameData.ThemeManagerData.GetDomainUIColor(domain)
                : ColorTrace.Retrace(ColorTrace.Ui, Color.gray);

        private void CleanupLocalPlayerCard()
        {
            if (_localPlayerCard != null)
            {
                Destroy(_localPlayerCard.gameObject);
                _localPlayerCard = null;
            }
        }

        private void SetupAICards()
        {
            // Avoid duplicates - skip if cards already exist
            if (_aiCards.Count > 0)
                return;

            _aiScoreHandlers.Clear();
            AssignAIProfiles();

            int staggerIdx = 1; // 0 is the local player card
            foreach (var stats in gameData.RoundStatsList)
            {
                if (stats == localRoundStats) continue;

                var card = Instantiate(view.PlayerScoreEntryPrefab, view.PlayerScoreContainer);
                var teamColor = ResolveDomainColor(stats.Domain);
                card.Setup(stats.Name, (int)stats.Score, teamColor, false, staggerIdx++);

                // Resolve avatar: try AI profile first, then fall back to player AvatarId
                var avatarSprite = ResolveAIAvatarSprite(stats.Name);
                if (avatarSprite == null)
                {
                    var player = gameData.Players.FirstOrDefault(p => p.Name == stats.Name);
                    if (player != null)
                        avatarSprite = ResolveAvatarSprite(player.AvatarId);
                }
                card.SetAvatar(avatarSprite);

                _aiCards[stats.Name] = card;

                Action handler = () => UpdateAICard(stats);
                _aiScoreHandlers[stats] = handler;
                stats.OnScoreChanged += handler;
            }
        }

        private void UpdateAICard(IRoundStats stats)
        {
            if (_aiCards.TryGetValue(stats.Name, out var card))
                card.UpdateScore((int)stats.Score);
        }

        private void CleanupAICards()
        {
            foreach (var kvp in _aiScoreHandlers)
            {
                kvp.Key.OnScoreChanged -= kvp.Value;
            }
            _aiScoreHandlers.Clear();
            _aiCards.Clear();
            view.ClearPlayerList();
        }

        /// <summary>
        /// The avatar art this HUD was wired with. Exposed so a sibling surface that shows the
        /// same faces - the connecting panel's pilot roster - reads the SAME list rather than
        /// carrying a second reference to it that can drift.
        /// </summary>
        public SO_ProfileIconList ProfileIcons => profileIconList;

        protected Sprite ResolveAvatarSprite(int avatarId)
        {
            if (profileIconList == null || profileIconList.ProfileIcons == null)
                return null;

            foreach (var icon in profileIconList.ProfileIcons)
            {
                if (icon.Id == avatarId)
                    return icon.IconSprite;
            }

            return profileIconList.ProfileIcons.Count > 0
                ? profileIconList.ProfileIcons[0].IconSprite
                : null;
        }

        /// <summary>
        /// Assigns random AI profiles from the AI profile list to each AI player.
        /// Cached in _assignedAIProfiles so the same profile is used throughout the game.
        /// Only assigns to actual AI players, not to remote human players in multiplayer.
        /// </summary>
        protected void AssignAIProfiles()
        {
            _assignedAIProfiles.Clear();
            if (aiProfileList == null || aiProfileList.AiProfiles == null || aiProfileList.AiProfiles.Count == 0)
                return;

            // Collect only actual AI players, skipping local player and remote human players
            var aiStatsList = new List<IRoundStats>();
            foreach (var stats in gameData.RoundStatsList)
            {
                if (stats == localRoundStats) continue;

                var player = gameData.Players.FirstOrDefault(p => p.Name == stats.Name);
                if (player != null && !player.IsInitializedAsAI)
                    continue; // skip remote human players

                aiStatsList.Add(stats);
            }

            // An AI is named after its pilot (ServerPlayerVesselInitializerWithAI seats SO_AIProfileList.ForSeat), so
            // its portrait is that pilot's: the one its pedestal showed on the configure panel. A name the list does
            // not hold (a template-named or Maelstrom-dealt seat) keeps a drawn portrait.
            var picked = aiProfileList.PickRandom(aiStatsList.Count);
            for (int i = 0; i < aiStatsList.Count; i++)
            {
                var own = aiProfileList.FindByName(aiStatsList[i].Name);
                if (own.HasValue) _assignedAIProfiles[aiStatsList[i].Name] = own.Value;
                else if (i < picked.Count) _assignedAIProfiles[aiStatsList[i].Name] = picked[i];
            }
        }

        /// <summary>
        /// Returns the avatar sprite for an AI player from the assigned AI profile.
        /// Returns null if no AI profile is assigned for this player name, or the player has no
        /// name yet: a seat a client is still reclaiming shows up before its name syncs, and a
        /// null key made every domain-panel rebuild throw (B46, 1,636 times on one client).
        /// </summary>
        protected Sprite ResolveAIAvatarSprite(string playerName)
        {
            if (string.IsNullOrEmpty(playerName)) return null;
            if (_assignedAIProfiles.TryGetValue(playerName, out var profile))
                return profile.AvatarSprite;
            return null;
        }

        private void OnMoundDroneSpawned(int count)
        {
            view.LeftNumberDisplay.transform.parent.parent.gameObject.SetActive(count > 0);
            view.LeftNumberDisplay.text = count.ToString();
        }

        private void OnQueenDroneSpawned(int count)
        {
            view.RightNumberDisplay.transform.parent.parent.gameObject.SetActive(count > 0);
            view.RightNumberDisplay.text = count.ToString();
        }

        private void OnShipHUDInitialized(ShipHUDData data)
        {
            if (!data.ShipHUD) return;

            Hide();

            foreach (Transform child in data.ShipHUD.GetComponentsInChildren<Transform>(false))
            {
                if (child == data.ShipHUD.transform) continue;
                child.SetParent(transform.parent, false);
                child.SetSiblingIndex(0);
            }

            data.ShipHUD.gameObject.SetActive(true);
        }

        protected virtual void UpdateScoreUI()
        {
            if (localRoundStats == null) return;
            var score = (int)localRoundStats.Score;
            view.UpdateScoreUI(score.ToString(CultureInfo.InvariantCulture));

            if (_localPlayerCard != null)
                _localPlayerCard.UpdateScore(score);
        }

        /// <summary>
        /// Still wired to the <c>PipData</c> SOAP channel by the HUD prefab, and deliberately
        /// deaf to what it is told: the panel is retired (see <see cref="HideRetiredPipPanel"/>),
        /// so an <c>IsActive: true</c> arriving from anywhere — a resurrected <c>Pip</c> grant, a
        /// stray raise — must not be able to put it back on screen. Kept rather than unwired
        /// because the listener lives in prefab YAML across every game-mode canvas, and a
        /// method that quietly does the right thing beats fifteen scenes' worth of dangling
        /// UnityEvent targets.
        /// </summary>
        public void OnPipInitialized(PipData data) => HideRetiredPipPanel();

        private void CleanupUI()
        {
            ToggleReadyButton(false);
            UpdateTurnMonitorDisplay(string.Empty);
            UpdateLifeformCounterDisplay(string.Empty);
            view.UpdateScoreUI("0");
            view.ClearPlayerList();
        }

        public void Show() => view.ToggleView(true);
        public void Hide() => view.ToggleView(false);
        public void ToggleReadyButton(bool toggle)
        {
            // Block all show requests until HandleClientReady explicitly unlocks.
            // This prevents SOAP event listeners, controller SetupNewRound, and
            // any other pathway from showing the button before the cinematic finishes.
            if (toggle && !_readyButtonUnlocked) return;
            view.ReadyButton.gameObject.SetActive(toggle);
            // A new round brings the button back: nobody is ready any more.
            if (toggle && view.ReadyWaiting) view.ReadyWaiting.Hide();
        }

        readonly List<ReadyWaitingPanel.Pilot> _readyPilots = new();

        /// <summary>
        /// The local pilot pressed Ready. With other humans in the match, show who is still picking
        /// until the countdown starts (Docs/MENU_REDESIGN_B.md section 22.2). Solo, and against AI
        /// only, the countdown follows the press at once, so there is nothing to wait for.
        /// </summary>
        void OnLocalReadyPressed()
        {
            var panel = view != null ? view.ReadyWaiting : null;
            if (!panel || gameData == null) return;

            _readyPilots.Clear();
            var players = gameData.Players;
            for (int i = 0, n = players.Count; i < n; i++)
            {
                var p = players[i];
                if (p == null || p.IsInitializedAsAI) continue;
                _readyPilots.Add(new ReadyWaitingPanel.Pilot(p.Name, ResolveAvatarSprite(p.AvatarId),
                    DomainAccent(p.Domain) ?? UITheme.Resolve(null, UIColorToken.ControlActive)));
            }
            if (_readyPilots.Count <= 1) return;
            panel.Begin(_readyPilots, gameData.LocalPlayer != null ? gameData.LocalPlayer.Name : null);
        }

        /// <summary>
        /// Resets UI state for re-entering the game flow after a connecting sequence.
        /// </summary>
        public void ShowConnectingFlow() => ResetForReplay();
        public void UpdateTurnMonitorDisplay(string message)
        {
            // Re-resolve the objective on EVERY tick, not just at the two lifecycle points.
            // The metric comes from the controller's OnNetworkSpawn, but the TARGET arrives by
            // NetworkVariable (_netCrystalCollisions -> OnCrystalTargetSynced ->
            // gameData.CrystalTargetCount, and the same shape in every other monitor), so on a
            // client it can land after both RefreshGoalStack call sites. A snapshot taken then
            // holds target 0 forever, and a goal row with no target draws NOTHING - the failure
            // is silent and permanent. Two field reads at the monitor's 1Hz beat.
            RefreshGoalStack();
            view.UpdateCountdownTimer(message);
        }
        public void UpdateLifeformCounterDisplay(string message) => view.UpdateLifeFormCounter(message);

        /// <summary>
        /// The eye under the goal stack that appears while somebody is spectating this pilot.
        /// Ensured in code rather than authored: the goal stack lives in two forked GameCanvas
        /// prefabs across a dozen scenes, so an authored badge would be a hand-edit in both and
        /// missing from whichever one the next scene copies (Docs/GAME_MODE_TOPBAR.md).
        /// </summary>
        void EnsureSpectatorBadge()
        {
            var stack = view != null ? view.GoalStack : null;
            if (stack == null) return;
            SpectatorWatchBadge.Ensure(stack.transform, gameData);
        }

        /// <summary>
        /// The arena pilot swap's targets in the top bar, between the goal stack and the score bar,
        /// tappable on a phone (Docs/GAME_MODE_TOPBAR.md §2.7). Ensured in code for the spectator
        /// badge's reason - one call reaches every scene that instances the canvas, with no prefab
        /// or scene edit - and it hides itself outside an arena match.
        /// </summary>
        void EnsurePilotSwapIndicator()
        {
            var stack = view != null ? view.GoalStack : null;
            var stackRect = stack != null ? stack.transform as RectTransform : null;
            var parent = stackRect != null ? stackRect.parent as RectTransform : transform as RectTransform;

            RectTransform scoreBar = null;
            if (view is MultiplayerHUDView mp && mp.UsesSingleDomainBar)
                scoreBar = mp.AllyDomainContainer as RectTransform;

            PilotSwapIndicator.Ensure(parent, gameData, stackRect, scoreBar);
        }

        /// <summary>
        /// Point the goal stack at this mode's objective - its glyph, its name and its target,
        /// all resolved from the mode's own ScoringRuleSO. Called once the game config is
        /// authoritative and again at turn start, because a client can reach Start() before the
        /// config ClientRpc lands; until it does the stack has no metric and draws nothing rather
        /// than another mode's objective.
        ///
        /// The COUNT does not come through here - it arrives on every monitor tick through
        /// MiniGameHUDView.UpdateCountdownTimer, the channel the ring was already on.
        /// </summary>
        protected void RefreshGoalStack()
        {
            var stack = view != null ? view.GoalStack : null;
            if (stack == null) return;

            var accent = LocalDomainAccent();
            stack.SetAccent(accent);
            // The objective arrow points at the local pilot's goal: it wears their colour too.
            if (accent.HasValue && _autoCreatedIndicator != null) _autoCreatedIndicator.SetAccent(accent.Value);

            var rule = gameData != null ? gameData.ScoringRule : null;
            stack.SetObjective(rule != null ? rule.Metric : (ScoringMetric?)null,
                               rule != null ? rule.TargetFor(gameData) : 0,
                               ResolveTurnMonitor()?.PublishesSecondsRemaining ?? false);
        }

        /// <summary>
        /// The local pilot's domain colour (its bright crystal colour, the one the score column's
        /// number wears), or null when there is no domain to wear.
        /// </summary>
        Color? LocalDomainAccent()
            => DomainAccent(gameData != null && gameData.LocalPlayer != null ? gameData.LocalPlayer.Domain : Domains.Blue);

        /// <summary>A domain's bright crystal colour, or null for no domain / no palette.</summary>
        Color? DomainAccent(Domains domain)
        {
            if (gameData == null || domain == Domains.Blue || (int)domain == 0) return null;
            var palette = gameData.ThemeManagerData != null ? gameData.ThemeManagerData.ColorSet : null;
            if (palette == null || !palette.TryGetColorSetByDomain(domain, out var set) || set == null) return null;
            var c = set.BrightCrystalColor;
            c.a = 1f;
            return c;
        }

        TurnMonitor _turnMonitor;

        /// <summary>
        /// The scene's turn monitor, resolved once. There is exactly one per gameplay scene - the
        /// same assumption (and the same one-shot lookup) EnsureReadyButtonWiring already makes for
        /// the controller, and this runs twice a turn rather than per frame.
        ///
        /// It is asked ONE question: does its display string mean seconds or a count? The string
        /// cannot answer that itself - every monitor publishes a bare integer - and Cellular Duel
        /// multiplayer has both a time monitor and a scoring rule, so guessing renders a countdown
        /// as an objective count.
        /// </summary>
        TurnMonitor ResolveTurnMonitor()
        {
            if (_turnMonitor == null)
                _turnMonitor = FindAnyObjectByType<TurnMonitor>(FindObjectsInactive.Include);
            return _turnMonitor;
        }

        private void HideLocalVesselHUD()
        {
            gameData?.LocalPlayer?.Vessel?.VesselStatus?.VesselHUDController?.HideHUD();
        }

        private void ShowLocalVesselHUD()
        {
            gameData?.LocalPlayer?.Vessel?.VesselStatus?.VesselHUDController?.ShowHUD();
        }
    }
}
