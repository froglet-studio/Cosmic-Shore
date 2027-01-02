using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using System.Collections.Generic;
using System.Threading;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Toggles between menu state (autopilot + menu UI) and freestyle state
    /// (player control + freestyle UI) on Menu_Main.
    ///
    /// The toggle operates exclusively on <see cref="GameDataSO.LocalPlayer"/> - in multiplayer,
    /// each client has its own instance controlling only the locally-owned vessel, and other
    /// clients' vessels are unaffected by it. (The device-tier trail policy below is the one
    /// exception: it holds trail creation on EVERY vessel in this device's scene, because a party
    /// member's vessel lays its trail on this device too.)
    ///
    /// Raises SOAP transition bracket events via <see cref="MenuFreestyleEventsContainerSO"/>
    /// so decoupled systems (<see cref="Core.MainMenuController"/>, ScreenSwitcher,
    /// MainMenuCameraController, MenuMiniGameHUD) can react without direct references.
    ///
    /// Transition is triggered externally via <see cref="ToggleTransition"/> (e.g. from a UI button).
    /// </summary>
    public class MenuCrystalClickHandler : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] GameDataSO gameData;

        [Inject] MenuFreestyleEventsContainerSO freestyleEvents;

        [Header("Menu UI")]
        [Tooltip("CanvasGroups to fade OUT when entering freestyle (menu chrome, nav bar, etc).")]
        [SerializeField] CanvasGroup[] menuCanvasGroups;

        [Header("Freestyle UI")]
        [Tooltip("CanvasGroups to fade IN when entering freestyle (vessel HUD, freestyle controls, etc).")]
        [SerializeField] CanvasGroup[] freestyleCanvasGroups;

        [Header("Settings")]
        [SerializeField] float fadeDuration = 0.5f;

        [SerializeField, Tooltip("Fallback transition duration, used when no MainMenuCameraController " +
                                 "is assigned (or for initial warm-up). When a controller is wired " +
                                 "below, its per-config ActiveTransitionDuration takes precedence.")]
        float cameraTransitionDuration = 2f;

        [SerializeField, Tooltip("Camera controller on the Game GameObject. If assigned, its " +
                                 "ActiveTransitionDuration (from the active MenuCameraConfigSO's " +
                                 "blendDuration) is used, so distant framings read long (~1.5-2s) " +
                                 "while close chase framings read short (~0.7s). Leave null to " +
                                 "always use the fallback duration above.")]
        MainMenuCameraController cameraController;

        [SerializeField, Tooltip("Keep player input paused until after the camera blend completes. " +
                                 "With AI off and input paused, the vessel has no steering input and " +
                                 "cruises forward on its own minimum-speed throttle - producing a " +
                                 "seamless \"vessel settles in before you drive\" feel during the " +
                                 "transition. Especially useful with vessel-follow camera modes where " +
                                 "the camera barely moves and stray input would be the most jarring thing.")]
        bool lockInputDuringEnterTransition = true;

        bool _isInFreestyle;
        bool _isTransitioning;
        CancellationTokenSource _cts;

        // Saved menu alphas so we restore to the pre-freestyle state
        // (e.g. ArcadeScreen at 0 stays at 0, not forced to 1).
        float[] _savedMenuAlphas;

        // Device-tier trail policy (see ApplyTierTrailPolicy).
        const float TierTrailPolicySeconds = 1f;
        float _nextTierTrailPolicyAt;
        readonly HashSet<VesselPrismController> _tierHeld = new();
        readonly Dictionary<Cell, bool> _cellTrailWaiting = new();
        readonly List<Cell> _deadCells = new();
        bool _wanderSeen;
        bool _previewSeen;

        /// <summary>Whether the menu is currently in freestyle state.</summary>
        public bool IsInFreestyle => _isInFreestyle;

        /// <summary>
        /// True while a menu&lt;-&gt;freestyle blend is still running. Not the same question as
        /// <see cref="IsInFreestyle"/>, which flips at the START of a transition (deliberately -
        /// see the comment in TransitionToMenu), so anything that needs "the appshell has actually
        /// settled" has to ask this instead of inferring it from the flag.
        /// </summary>
        public bool IsTransitioning => _isTransitioning;

        void OnEnable()
        {
            _cts = new CancellationTokenSource();
            _isTransitioning = false; // Reset in case a previous transition was cancelled mid-flight

            // This handler is the only thing that knows the player has taken the stick in the
            // menu, and it is the only thing with the live local vessel to attribute that time
            // to - so it both drives the freestyle clock and banks what the clock measures.
            FlightClock.OnFreestyleSegmentCompleted -= HandleFreestyleSegmentCompleted;
            FlightClock.OnFreestyleSegmentCompleted += HandleFreestyleSegmentCompleted;
        }

        void OnDisable()
        {
            // Leaving Menu_Main mid-flight must bank the time, not drop it. Closing the segment
            // first means the handler below still sees the vessel it was flown in.
            FlightClock.OnFreestyleExited();
            FlightClock.OnFreestyleSegmentCompleted -= HandleFreestyleSegmentCompleted;

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            ReleaseTierTrailHolds();
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.ClearStats(TrailDiagSection);
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.ClearStats(CellDiagSection);
#endif
        }

        /// <summary>
        /// Menu freestyle is real flight time - see Docs/Analytics/DATA_ARCHITECTURE.md §5.
        /// Attributed to the vessel being flown right now, which is not necessarily the one the
        /// segment started in: the vessel-changer toy can swap mid-visit, and each swap is
        /// bracketed by a pause that closes the segment, so each vessel keeps its own share.
        /// </summary>
        void HandleFreestyleSegmentCompleted(float seconds)
        {
            var vesselType = gameData?.LocalPlayer?.Vessel?.VesselStatus?.VesselType;
            UGSStatsManager.Instance?.ReportFreestyleFlight(
                seconds, vesselType?.ToString() ?? string.Empty);
        }

        void Start()
        {
            // Freestyle UI starts hidden
            ApplyCanvasGroupState(freestyleCanvasGroups, 0f);
        }

        void Update()
        {
            // The two exemptions apply the frame they start or stop, not up to a second later: a
            // Wanderway tether begun under a held pen would start with no trail to ride.
            bool wander = WanderwayRun.AnyRunning, preview = ModePreviewSession.AnyActive;
            bool edge = wander != _wanderSeen || preview != _previewSeen;
            _wanderSeen = wander;
            _previewSeen = preview;

            if (!edge && Time.unscaledTime < _nextTierTrailPolicyAt) return;
            _nextTierTrailPolicyAt = Time.unscaledTime + TierTrailPolicySeconds;
            ApplyTierTrailPolicy();
            PublishTrailDiagnostics();
            HealSettledMenuGroups();
        }

        /// <summary>
        /// Once a second, with the menu settled (no flight, no blend): a menu group that is drawn but takes no
        /// input is put right, and the record says so. These groups hold the friends drawer, so one left that way
        /// shows the online list with every button dead and nothing in the log (the Join press of 2026-12-28).
        /// </summary>
        void HealSettledMenuGroups()
        {
            if (_isInFreestyle || _isTransitioning) return;
            int healed = HealUnusableGroups(menuCanvasGroups);
            if (healed == 0) return;
            CSDebug.LogWarning($"[MenuCrystalClickHandler] {healed} menu group(s) were drawn but took no input after a flight - restored.");
            NetSessionRecorder.Mark("menuGroupHealed", healed.ToString());
        }

        /// <summary>
        /// Toggles between menu and freestyle states.
        /// Safe to call from a UI Button - silently ignored while transitioning,
        /// before the local player vessel is ready, or if the local player does
        /// not own their vessel (multiplayer ownership guard).
        /// </summary>
        public void ToggleTransition()
        {
            if (_isTransitioning) return;

            // Entering is refused while the boot veil still covers the menu; leaving never is.
            if (!_isInFreestyle && !EntryAllowed(EnvironmentLoadVeil.IsCovering))
            {
                CSDebug.LogVerbose(CSLogChannel.MenuUI,
                    "[MenuCrystalClickHandler] Enter freestyle ignored: the boot veil is still up.");
                return;
            }

            var localPlayer = gameData.LocalPlayer;
            if (localPlayer?.Vessel == null) return;

            // Only the owner of the vessel can toggle their own freestyle state.
            // In multiplayer, LocalPlayer is always the locally-owned player,
            // but guard explicitly in case of edge cases.
            if (!localPlayer.IsLocalUser) return;

            if (_isInFreestyle)
                TransitionToMenu().Forget();
            else
                TransitionToFreestyle().Forget();
        }

        /// <summary>
        /// Whether freestyle may be ENTERED now. The boot world builds behind
        /// <see cref="EnvironmentLoadVeil"/>'s opaque cover before the menu is revealed, and Home's full-screen
        /// surface flies only on a double tap (<c>DoubleTapRelay</c>); this closes the routes that bypass both
        /// (the pad's Select, Submit, the toybox modals), so a press during the Garland intro cannot launch the
        /// player into the HyperSea before the menu has appeared. Nothing is gated once the menu is revealed.
        /// </summary>
        internal static bool EntryAllowed(bool bootVeilCovering) => !bootVeilCovering;

        #region Transitions

        async UniTaskVoid TransitionToFreestyle()
        {
            _isTransitioning = true;
            var ct = _cts.Token;
            var player = gameData.LocalPlayer;

            // In multiplayer, avoid touching Time.timeScale - it would freeze all
            // local rendering including other players' vessels. Only unpause for
            // single-player (local host with no remote clients).
            if (!IsMultiplayerSession())
                PauseSystem.TogglePauseGame(false);

            player.Vessel.ToggleAIPilot(false);

            // Hand steering to the player either now or after the blend, depending on the flag.
            // With AI off and input still paused, the vessel cruises forward on MinimumSpeed -
            // no erratic AI steering, no stray player input - producing the "forward only
            // during transition" feel that keeps the camera blend reading cleanly.
            if (!lockInputDuringEnterTransition)
            {
                player.InputController.SetPause(false);
                FlightClock.OnFreestyleEntered();
            }

            _isInFreestyle = true;
            _cellTrailWaiting.Clear(); // the two budgets keep separate hysteresis
            ApplyTierTrailPolicy();

            // Save current menu alphas so we can restore them exactly when exiting freestyle.
            // This preserves hidden panels (e.g. ArcadeScreen at alpha 0).
            _savedMenuAlphas = CaptureAlphas(menuCanvasGroups);

            // Raise SOAP event early so the camera blend and HUD setup start immediately.
            // The UI fade and camera blend then run in parallel.
            freestyleEvents.OnGameStateTransitionStart.Raise();

            // Run UI fade and camera transition duration in parallel. The camera controller
            // picks the duration per current mode - CrystalOrbit = long, vessel modes = short.
            // _isTransitioning stays true until both complete - prevents click spam.
            await UniTask.WhenAll(
                FadeBetweenStates(menuAlpha: 0f, freestyleAlpha: 1f, ct),
                UniTask.Delay((int)(CurrentTransitionDuration() * 1000),
                              ignoreTimeScale: true, cancellationToken: ct));

            // Release control to the player once the camera has settled.
            // The flight clock starts wherever control does - the blend is not flight time.
            if (lockInputDuringEnterTransition)
            {
                player.InputController.SetPause(false);
                FlightClock.OnFreestyleEntered();
            }

            freestyleEvents.OnGameStateTransitionEnd.Raise();
            _isTransitioning = false;
        }

        async UniTaskVoid TransitionToMenu()
        {
            _isTransitioning = true;
            var ct = _cts.Token;
            var player = gameData.LocalPlayer;

            // a crew seat (the Wrasse, the Ratel, a gunner, the Pistol, the jacks) gives its human back first, or it keeps
            // reading the touchscreen and pad under the menu (it took the hull itself, so this park looks like its own)
            CrewSeat.ReturnHumansToHull(player.Vessel);
            player.InputController.SetPause(true);
            player.Vessel.ToggleAIPilot(true);

            // Control is gone as of the line above, so the segment closes here - not after the
            // blend. Banking it now also means the vessel it is attributed to is still current.
            FlightClock.OnFreestyleExited();

            // Freestyle is OVER as of the two lines above - what remains is a camera blend, not
            // flight. Clearing here mirrors the enter path (which sets the flag before raising
            // its own start event) and is what makes this flag safe to read from the event below:
            // every subscriber that asks "are we still flying?" while handling
            // OnMenuStateTransitionStart used to be told YES, because the clear sat after the
            // await. ScreenSwitcher.HandleExitFreestyle is the one that paid for it - it
            // recomputes the home hub's visibility from that answer, found freestyle still
            // "live", and left the hub row faded out and non-interactable with nothing
            // scheduled to recompute it. ToyboxController already treated
            // OnMenuStateTransitionStart as the end of freestyle; this brings the flag into line.
            _isInFreestyle = false;
            _cellTrailWaiting.Clear(); // the two budgets keep separate hysteresis
            ApplyTierTrailPolicy();

            // Raise SOAP event early so the camera blend starts immediately.
            // The camera controller freezes the CM PlayerCam framing in the vessel's local
            // frame and eases back to the menu framing - runs in parallel with the UI fade.
            freestyleEvents.OnMenuStateTransitionStart.Raise();

            // Run UI fade and camera transition duration in parallel.
            // FadeToSavedMenuAlphas restores each menu canvas group to its pre-freestyle
            // alpha (not blindly to 1, which would force-show hidden panels like ArcadeScreen).
            // _isTransitioning stays true until both complete - prevents click spam.
            await UniTask.WhenAll(
                FadeToSavedMenuAlphas(ct),
                UniTask.Delay((int)(CurrentTransitionDuration() * 1000),
                              ignoreTimeScale: true, cancellationToken: ct));

            freestyleEvents.OnMenuStateTransitionEnd.Raise();
            _isTransitioning = false;
        }

        #endregion

        /// <summary>
        /// Blend duration to use for this transition. When a MainMenuCameraController is
        /// wired, its ActiveTransitionDuration (per-mode) wins - so CrystalOrbit reads long
        /// while vessel-follow modes read short. Otherwise falls back to the serialized value.
        ///
        /// <para>Public because it is not only a camera number: with
        /// <see cref="lockInputDuringEnterTransition"/> set, it is also exactly how long the
        /// vessel COASTS before the pilot gets the stick. Anything that places the vessel for
        /// the arrival (the Toy Box's Navigate) has to know that, or it aims at where the ship
        /// starts instead of where it ends up.</para>
        /// </summary>
        public float TransitionDuration =>
            cameraController ? cameraController.ActiveTransitionDuration : cameraTransitionDuration;

        float CurrentTransitionDuration() => TransitionDuration;

        #region Device-tier trail policy

        /// <summary>
        /// The menu's trail on a device tier that asks for less (MobileLow; Docs/PLATFORM_UNIFICATION.md
        /// §3.6): the lava lamp behind the menu lays NO trail, and freestyle trail WAITS while the
        /// pilot's cell holds more than <see cref="PlatformProfileSO.FreestyleCellPrismBudget"/> live
        /// prisms, resuming at <see cref="PlatformProfileSO.FreestyleCellPrismResume"/> once the food
        /// web has grazed room. Both are creation-side (<see cref="VesselPrismController.SetTierHold"/>):
        /// a spawner that waits, never a cap - nothing already laid is touched. A live Wanderway run
        /// is exempt, because its tether and the way home riding it need the trail, and so is a
        /// mode preview, which shows a mode as it plays (<see cref="ModePreviewSession.AnyActive"/>).
        ///
        /// On a tier that lays a lava-lamp trail (Desktop, MobileHigh), that trail waits at its own
        /// budget, <see cref="PlatformProfileSO.LavaLampCellPrismBudget"/> (B45, 2026-11-21): unbounded,
        /// it made every load out of the menu freeze longer the longer the player had idled there. It is
        /// NOT the freestyle budget: sharing it (2026-11-21 to 11-26) lifted the player's own Toy Box pen
        /// on PC once a cell reached 20,000 prisms, and far from the cell nothing grazed it back down.
        ///
        /// Applies to every vessel in the scene, not just the local one: a party member's vessel
        /// lays its trail on this device too. A tier that sets neither field returns before touching
        /// anything.
        /// </summary>
        void ApplyTierTrailPolicy()
        {
            var profile = PlatformProfile.Current;
            if (!profile || (!profile.MenuAutopilotLaysNoTrail && profile.FreestyleCellPrismBudget <= 0
                             && profile.LavaLampCellPrismBudget <= 0)) return;

            var players = gameData ? gameData.Players : null;
            if (players == null) return;

            PruneDeadCells();

            foreach (var player in players)
            {
                var controller = TrailControllerOf(player);
                if (!controller) continue;

                // The lava lamp waits at its own budget (B45): its trail grew about 2,500 prisms a minute with
                // no ceiling, and every scene load out of the menu froze for longer the longer the player had
                // sat there (13.4 s after 17 minutes; Relay drops a host at 10 s). Freestyle keeps its own.
                Vector3 at = controller.transform.position;
                bool hold = !ModePreviewSession.AnyActive
                            && (_isInFreestyle
                                ? CellTrailWaits(profile.FreestyleCellPrismBudget, profile.FreestyleCellPrismResume, at)
                                : profile.MenuAutopilotLaysNoTrail
                                  || CellTrailWaits(profile.LavaLampCellPrismBudget, profile.LavaLampCellPrismResume, at));

                controller.SetTierHold(hold);
                if (hold) _tierHeld.Add(controller);
                else _tierHeld.Remove(controller);
            }
        }

        /// <summary>A cell trail budget (freestyle's or the lava lamp's), with hysteresis: waiting starts
        /// at the budget and ends at the (lower) resume count, so the pen does not flicker at the line.</summary>
        bool CellTrailWaits(int budget, int resume, Vector3 at)
        {
            if (budget <= 0 || WanderwayRun.AnyRunning) return false;

            var cell = Cell.FindCellContaining(at) ?? Cell.FindNearestActiveCell(at);
            if (!cell) return false;

            int live = cell.LiveBlockCount;
            _cellTrailWaiting.TryGetValue(cell, out bool waiting);
            waiting = waiting ? live >= resume : live >= budget;
            _cellTrailWaiting[cell] = waiting;
            return waiting;
        }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        const string TrailDiagSection = "Trail";
        const string CellDiagSection = "Cell";
#endif

        /// <summary>The <c>diag</c> overlay's Trail rows (development players and the editor only): the
        /// live prism count of the local pilot's cell against the budget that applies right now (the
        /// freestyle one in the Toy Box, the lava lamp's in the menu), and whether that budget is
        /// holding the trail. Read from the same cell and numbers <see cref="ApplyTierTrailPolicy"/>
        /// decides on, once a second with it.</summary>
        void PublishTrailDiagnostics()
        {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            var controller = TrailControllerOf(gameData ? gameData.LocalPlayer : null);
            if (!controller)
            {
                // Say why instead of hiding the section: a missing row reads as "not built", not "no vessel".
                CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat(TrailDiagSection, "Cell prisms", "n/a (no local vessel)");
                CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat(TrailDiagSection, "Trail held", "n/a");
                CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.ClearStats(CellDiagSection);
                return;
            }

            Vector3 at = controller.transform.position;
            var cell = Cell.FindCellContaining(at) ?? Cell.FindNearestActiveCell(at);
            var profile = PlatformProfile.Current;
            int budget = !profile ? 0 : _isInFreestyle ? profile.FreestyleCellPrismBudget : profile.LavaLampCellPrismBudget;

            string count = cell ? cell.LiveBlockCount.ToString("N0") : "no cell";
            string limit = budget > 0 ? $" / {budget:N0} budget" : " (no budget)";
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat(TrailDiagSection, "Cell prisms", count + limit);
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat(TrailDiagSection, "Trail held",
                _tierHeld.Contains(controller) ? "YES (paused by the tier trail policy)" : "no");

            // The cell's census (phase, volume against its ladder, prisms by source, fauna): where each biome settles.
            if (cell) cell.PublishCensus(CellDiagSection);
            else CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.ClearStats(CellDiagSection);
#endif
        }

        void PruneDeadCells()
        {
            foreach (var cell in _cellTrailWaiting.Keys)
                if (!cell) _deadCells.Add(cell);
            foreach (var cell in _deadCells)
                _cellTrailWaiting.Remove(cell);
            _deadCells.Clear();
        }

        void ReleaseTierTrailHolds()
        {
            foreach (var controller in _tierHeld)
                if (controller) controller.SetTierHold(false);
            _tierHeld.Clear();
            _cellTrailWaiting.Clear();
        }

        /// <summary>The player's trail controller, or null. Each hop is checked for a destroyed
        /// object: the accessors resolve lazily (GetComponent / GetOrAdd), which a vessel torn
        /// down by a vessel swap would throw on.</summary>
        static VesselPrismController TrailControllerOf(IPlayer player)
        {
            if (!Alive(player)) return null;
            var vessel = player.Vessel;
            if (!Alive(vessel)) return null;
            var status = vessel.VesselStatus;
            return Alive(status) ? status.VesselPrismController : null;
        }

        static bool Alive(object o) => o is Object unityObject ? (bool)unityObject : o != null;

        #endregion

        #region Multiplayer Helpers

        /// <summary>
        /// Returns true when a NetworkManager is active and has remote clients connected,
        /// indicating a multiplayer party session (not just a local host).
        /// </summary>
        static bool IsMultiplayerSession()
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsListening) return false;
            return nm.ConnectedClientsIds.Count > 1;
        }

        #endregion

        #region UI Fade

        /// <summary>
        /// Fades menu canvas groups back to their saved pre-freestyle alphas,
        /// and freestyle groups to 0.
        /// </summary>
        async UniTask FadeToSavedMenuAlphas(CancellationToken ct)
        {
            if (fadeDuration <= 0f)
            {
                ApplyCanvasGroupStates(menuCanvasGroups, _savedMenuAlphas);
                ApplyCanvasGroupState(freestyleCanvasGroups, 0f);
                return;
            }

            float[] menuStartAlphas = CaptureAlphas(menuCanvasGroups);
            float[] freestyleStartAlphas = CaptureAlphas(freestyleCanvasGroups);
            float[] menuTargets = _savedMenuAlphas ?? CaptureAlphas(menuCanvasGroups);

            // The end state is applied however the blend ends. The loop sets alpha only; a blend that was cancelled
            // part-way (this object disabled mid-blend) used to leave the menu groups drawn and taking no input.
            try
            {
                float elapsed = 0f;
                while (elapsed < fadeDuration)
                {
                    elapsed += Time.unscaledDeltaTime;
                    float t = Mathf.Clamp01(elapsed / fadeDuration);

                    LerpCanvasGroupAlphasToTargets(menuCanvasGroups, menuStartAlphas, menuTargets, t);
                    LerpCanvasGroupAlphas(freestyleCanvasGroups, freestyleStartAlphas, 0f, t);

                    await UniTask.Yield(ct);
                }
            }
            finally
            {
                ApplyCanvasGroupStates(menuCanvasGroups, menuTargets);
                ApplyCanvasGroupState(freestyleCanvasGroups, 0f);
            }
        }

        async UniTask FadeBetweenStates(float menuAlpha, float freestyleAlpha, CancellationToken ct)
        {
            if (fadeDuration <= 0f)
            {
                ApplyCanvasGroupState(menuCanvasGroups, menuAlpha);
                ApplyCanvasGroupState(freestyleCanvasGroups, freestyleAlpha);
                return;
            }

            float[] menuStartAlphas = CaptureAlphas(menuCanvasGroups);
            float[] freestyleStartAlphas = CaptureAlphas(freestyleCanvasGroups);

            // As in FadeToSavedMenuAlphas: the end state is applied however the blend ends.
            try
            {
                float elapsed = 0f;
                while (elapsed < fadeDuration)
                {
                    elapsed += Time.unscaledDeltaTime;
                    float t = Mathf.Clamp01(elapsed / fadeDuration);

                    LerpCanvasGroupAlphas(menuCanvasGroups, menuStartAlphas, menuAlpha, t);
                    LerpCanvasGroupAlphas(freestyleCanvasGroups, freestyleStartAlphas, freestyleAlpha, t);

                    await UniTask.Yield(ct);
                }
            }
            finally
            {
                ApplyCanvasGroupState(menuCanvasGroups, menuAlpha);
                ApplyCanvasGroupState(freestyleCanvasGroups, freestyleAlpha);
            }
        }

        static float[] CaptureAlphas(CanvasGroup[] groups)
        {
            if (groups is not { Length: > 0 }) return System.Array.Empty<float>();

            var alphas = new float[groups.Length];
            for (int i = 0; i < groups.Length; i++)
                alphas[i] = groups[i] ? groups[i].alpha : 0f;
            return alphas;
        }

        static void LerpCanvasGroupAlphas(CanvasGroup[] groups, float[] startAlphas, float targetAlpha, float t)
        {
            if (groups is not { Length: > 0 }) return;

            for (int i = 0; i < groups.Length; i++)
            {
                if (!groups[i]) continue;
                groups[i].alpha = Mathf.Lerp(startAlphas[i], targetAlpha, t);
            }
        }

        static void LerpCanvasGroupAlphasToTargets(CanvasGroup[] groups, float[] startAlphas, float[] targetAlphas, float t)
        {
            if (groups is not { Length: > 0 }) return;

            for (int i = 0; i < groups.Length; i++)
            {
                if (!groups[i]) continue;
                float target = (targetAlphas != null && i < targetAlphas.Length) ? targetAlphas[i] : 1f;
                groups[i].alpha = Mathf.Lerp(startAlphas[i], target, t);
            }
        }

        // A group at or under this alpha is hidden: it takes no input. Above it, it is drawn and takes input.
        const float DrawnAlpha = 0.01f;

        static void ApplyCanvasGroupState(CanvasGroup[] groups, float alpha)
        {
            if (groups is not { Length: > 0 }) return;

            foreach (var cg in groups)
            {
                if (!cg) continue;
                cg.alpha = alpha;
                cg.blocksRaycasts = alpha > DrawnAlpha;
                cg.interactable = alpha > DrawnAlpha;
            }
        }

        internal static void ApplyCanvasGroupStates(CanvasGroup[] groups, float[] alphas)
        {
            if (groups is not { Length: > 0 }) return;

            for (int i = 0; i < groups.Length; i++)
            {
                if (!groups[i]) continue;
                float alpha = (alphas != null && i < alphas.Length) ? alphas[i] : 1f;
                groups[i].alpha = alpha;
                groups[i].blocksRaycasts = alpha > DrawnAlpha;
                groups[i].interactable = alpha > DrawnAlpha;
            }
        }

        /// <summary>
        /// A group the player can see that takes no input: drawn, and not both interactable and hit by the pointer.
        /// Pure, so it is tested without a scene.
        /// </summary>
        internal static bool DrawnButUnusable(float alpha, bool interactable, bool blocksRaycasts) =>
            alpha > DrawnAlpha && !(interactable && blocksRaycasts);

        /// <summary>Gives input back to every group that is <see cref="DrawnButUnusable"/>. Returns how many it changed.</summary>
        internal static int HealUnusableGroups(CanvasGroup[] groups)
        {
            if (groups is not { Length: > 0 }) return 0;

            int healed = 0;
            foreach (var cg in groups)
            {
                if (!cg || !DrawnButUnusable(cg.alpha, cg.interactable, cg.blocksRaycasts)) continue;
                cg.interactable = true;
                cg.blocksRaycasts = true;
                healed++;
            }
            return healed;
        }

        #endregion
    }
}
