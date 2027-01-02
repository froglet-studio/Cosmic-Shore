using System;
using System.Collections.Generic;
using System.Threading;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using Reflex.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Runs a mode preview <b>inside the arcade modal's window</b>. Selecting a card starts the
    /// preview on its own: the mode's arena stands up as a satellite cell, the player's vessel is
    /// relocated into it, and the <b>AI flies it</b> — the window shows a game already being
    /// played, the way the old video showed one. Tapping the window takes the stick from the AI;
    /// tapping outside (or Escape / gamepad Start) gives it back, and the AI keeps flying. The
    /// window never grows, the modal never closes, and the menu scene behind it never changes.
    ///
    /// <para><b>The AI retarget is load-bearing.</b> <see cref="AIPilot"/> carries a serialized
    /// <c>CellRuntimeDataSO</c> — the scene's shared asset — so a vessel relocated 120k units into
    /// a satellite arena would keep hunting the MENU cell's crystals and immediately fly back out
    /// of the arena, leaving the window showing a lone vessel in empty space. The session
    /// retargets the pilot onto the satellite's own runtime instance for the duration and restores
    /// it on the way out.</para>
    ///
    /// <para><b>Local only.</b> No <c>NetworkObject</c> is created and <see cref="GameDataSO"/>'s
    /// launch fields are never written — Menu_Main hosts the party and that asset is the real
    /// launch config. The vessel is the player's OWN menu vessel: there is exactly one local pilot
    /// at any moment, which the occlusion corridor and speed tunnel (single-writer globals bound
    /// to the local pilot) require.</para>
    ///
    /// <para><b>Mass is conserved, and the teardown is POOL-SAFE.</b> The arena is created by an
    /// explicit player action and struck by one; the strike goes through
    /// <see cref="Cell.StrikeSatelliteWorld"/>, which returns pooled prisms to their pool and
    /// hands back the instantiated remainder for a frame-sliced drain — never a bare
    /// <c>Destroy</c>, which corrupts the pool's accounting and with it every trail in the scene
    /// (Docs/ECOSYSTEM.md §19; Docs/ModePreview/ARCHITECTURE.md).</para>
    /// </summary>
    public class ModePreviewSession : MonoBehaviour
    {
        /// <summary>
        /// <b>Showing</b> is the state a card opens in: the arena is up and its own camera is
        /// drawing it, and NOTHING outside the arena has been touched - not the player's hull, not
        /// its pose, not the gameplay camera. <b>Live</b> is after the tap, when the vessel is
        /// actually in there and the player is flying it.
        ///
        /// <para>The split is what makes backing out seamless. Everything that has to be UNDONE on
        /// the way out - a networked hull swap, a teleport, the camera loan, the AI's retarget - is
        /// now only ever done by an explicit tap IN, so the common path (open a card, look at it,
        /// press back) has nothing to unwind at all.</para>
        /// </summary>
        enum State { Idle = 0, Standing = 1, Showing = 2, Live = 3, Striking = 4 }

        [Header("Menu wiring")]
        [SerializeField, Tooltip("Cell prefab the satellite arena is instantiated from. Leave empty " +
                                 "to clone whatever prefab the scene's own cell came from.")]
        GameObject cellPrefab;

        [SerializeField, Tooltip("Menu vessel spawner, used to fly the mode's own hull. Leave empty " +
                                 "to keep whatever the player is already flying.")]
        MenuServerPlayerVesselInitializer vesselInitializer;

        [Header("Placement")]
        [SerializeField, Tooltip("How far from the menu world the satellite arena is parked. Must " +
                                 "stay well beyond every gameplay camera's far clip (8000 in " +
                                 "Menu_Main) so the menu view can never see it.")]
        float arenaDistance = 120000f;

        [Header("Timing")]
        [SerializeField, Tooltip("Seconds to wait for the arena's world to finish building before " +
                                 "giving up and showing 'preview not available'.")]
        float buildTimeoutSeconds = 45f;

        [SerializeField, Tooltip("Seconds to let the arena settle after it builds, before the " +
                                 "vessel is placed and the window goes live.")]
        float settleSeconds = 0.5f;

        [Inject] GameDataSO gameData;
        [Inject] MenuFreestyleEventsContainerSO freestyleEvents;

        // Handed to the satellite arena: a runtime Instantiate gets no injection of its own, and
        // Cell.gameData (and every spawner it starts) is [Inject].
        [Inject] Container _container;

        readonly ModePreviewArena _arena = new();

        State _state = State.Idle;
        ModePreviewWindow _window;
        ModePreviewDefinitionSO _definition;

        // The intensity the standing arena was built for. Held here rather than read live so a
        // rebuild is decided by comparing what IS standing against what was asked for, never by
        // whatever the config asset happens to say at the moment the check runs.
        int _intensity = 1;

        // The world the host picked for the match (WorldLibrarySO), or null for the mode's own arena.
        WorldLibrarySO.World _world;

        /// <summary>The cell the match will build: the mode's own for this intensity, or the picked world's.</summary>
        CellConfigDataSO CellFor(ModePreviewDefinitionSO definition)
        {
            var own = definition.ResolveCell(_intensity);
            var library = _world != null ? WorldLibrarySO.Load() : null;
            return library ? library.ConfigFor(library.ModeFor(definition.Mode), _world, own) : own;
        }
        ModePreviewRunner _runner;
        bool _runnerStarted;
        bool _autoStartPending;
        Pose _vesselHomePose;
        bool _hasVesselHome;
        VesselClassType _modeVessel = VesselClassType.Any;
        VesselClassType _restoreVesselClass = VesselClassType.Any;
        CellRuntimeDataSO _restoreAICellData;
        bool _hasAIRetarget;
        bool _navigationWasEnabled = true;
        CancellationTokenSource _cts;
        bool _subscribed;

        /// <summary>Raised when a preview stops, for any reason.</summary>
        public event Action<GameModes, ModePreviewOutcome> OnPreviewEnded;

        /// <summary>
        /// The preview's objective moved: (delta, total). Raised only for real increases, so a
        /// listener can pop a "+N" without re-deriving what changed.
        /// </summary>
        public event Action<int, int> OnObjectiveProgress;

        /// <summary>True from the moment an arena starts standing until its strike completes.</summary>
        public bool IsActive => _state != State.Idle;

        /// <summary>True once the player has tapped in and is flying the arena themselves.</summary>
        public bool IsFlying => _state == State.Live;

        /// <summary>True while the scene's preview session is anywhere but Idle. Read by the
        /// device-tier trail policy (MenuCrystalClickHandler): a preview shows a mode as it plays,
        /// trail included, so the menu's trail hold stands down for it.</summary>
        public static bool AnyActive => s_session && s_session.IsActive;

        /// <summary>The scene's preview session (null before its Start). Lets a per-frame reader - the first-login
        /// guide's step finder - skip a scene-wide FindObjectsByType.</summary>
        public static ModePreviewSession Current => s_session;
        static ModePreviewSession s_session;

        // Enter Play Mode runs without a domain reload: last session's object must not answer.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_session = null;

        [Header("Arena view")]
        [SerializeField, Tooltip("Radius the scale model is fitted to. Arbitrary units - the camera " +
                                 "frames this same number, so it only decides the model's own " +
                                 "resolution against the far clip, never how big it looks.")]
        [Min(1f)] float modelRadius = 500f;

        [SerializeField, Tooltip("Samples taken across the whole structure to build the model. The " +
                                 "silhouette is what reads at this size, so ~1-2k carries it; " +
                                 "higher just costs vertices (24 each).")]
        [Min(64)] int modelPointBudget = 1500;

        [SerializeField, Tooltip("Degrees per second the arena camera orbits the cell while the " +
                                 "card is just being LOOKED at. Slow: it is a world holding still " +
                                 "to be read, not a showreel.")]
        [Min(0f)] float arenaOrbitDegreesPerSecond = 4f;

        // Guards the tap: entering flight is async (a networked hull swap), so a second tap while
        // the first is still landing must not run the whole entry twice.
        bool _enteringFlight;

        // Whether the screen was NOT the gameplay rig when this flight was asked for (the menu's
        // own camera). Only then may the preview stand the rig down from the screen.
        bool _screenCameraWasMenu;

        /// <summary>The window this session draws into (null while detached) - what a guided path
        /// spotlights for the player to tap. Nothing outside the window may tap it for them.</summary>
        public ModePreviewWindow Window => _window;

        /// <summary>The mode being previewed, or <see cref="GameModes.Random"/> when idle.</summary>
        public GameModes ActiveMode { get; private set; } = GameModes.Random;

        // ── Lifecycle ────────────────────────────────────────────────────────

        // Start, not OnEnable: [Inject] fields land after Awake and before Start.
        void Start()
        {
            s_session = this;
            Subscribe();
        }

        void OnDestroy()
        {
            if (s_session == this) s_session = null;
            Unsubscribe();
            Detach();
            // Before AbortHard, which early-returns when already Idle. Forfeited, not restored:
            // the scene is going away and the next loader owns the pause state.
            ForfeitMenuPauseRestore();
            RestoreNavigation();
            // Never create GameObjects while the scene closes, and never raise into subscribers
            // that are being destroyed alongside us.
            AbortHard(strikeWorld: false, notify: false);
        }

        void Subscribe()
        {
            if (_subscribed || gameData == null) return;
            gameData.OnLaunchGame.OnRaised += HandleLaunchRequested;

            // Entering freestyle (the lava lamp) while a preview holds the vessel would leave
            // the player flying 120k units from the world they think they are in, with the
            // gameplay camera still rendering into a window nobody can see. Normally the modal
            // closing stops the preview first, but this is the guarantee, not the usual path.
            if (freestyleEvents && freestyleEvents.OnGameStateTransitionStart)
                freestyleEvents.OnGameStateTransitionStart.OnRaised += HandleFreestyleEntered;

            _subscribed = true;
        }

        void Unsubscribe()
        {
            if (!_subscribed || gameData == null) return;
            gameData.OnLaunchGame.OnRaised -= HandleLaunchRequested;

            if (freestyleEvents && freestyleEvents.OnGameStateTransitionStart)
                freestyleEvents.OnGameStateTransitionStart.OnRaised -= HandleFreestyleEntered;

            _subscribed = false;
        }

        void HandleFreestyleEntered() => Stop(ModePreviewOutcome.Abandoned);

        void Update()
        {
            // Auto-start driver. Deferred to Update rather than fired inside SetDefinition so a
            // card change lands AFTER the previous arena's strike has fully completed (state
            // returns to Idle), and so a click that arrives before the local vessel exists just
            // waits instead of failing.
            // The arena camera's slow orbit, driven from here so the arena itself owns no clock.
            // Unscaled: the menu can hold timeScale at 0 while a card is open.
            if (_state == State.Showing)
                _arena.TickArenaCamera(Time.unscaledDeltaTime, arenaOrbitDegreesPerSecond,
                    _window ? _window.VisibleView : new Rect(0f, 0f, 1f, 1f));

            if (!_autoStartPending || _state != State.Idle) return;
            if (!_definition || !_definition.CanTestFlight) { _autoStartPending = false; return; }

            var player = gameData?.LocalPlayer;
            if (!Alive(player?.Vessel) || !player.IsLocalUser) return;   // not ready yet - retry

            _autoStartPending = false;
            StartArena(player);
        }

        // ── Attachment (the modal owns both ends) ────────────────────────────

        /// <summary>
        /// Bind to the modal's preview window. The modal mediates because the window lives inside
        /// its prefab while this lives in the scene, and a prefab cannot hold a scene reference.
        /// </summary>
        public void Attach(ModePreviewWindow window)
        {
            if (_window == window) return;

            Detach();
            _window = window;
            if (!_window) return;

            _window.OnFocusRequested += HandleFocusRequested;
            _window.OnFocusReleased += HandleFocusReleased;
        }

        /// <summary>Unbind from the window. Anything running keeps running until Stop.</summary>
        public void Detach()
        {
            if (!_window) { _window = null; return; }

            _window.OnFocusRequested -= HandleFocusRequested;
            _window.OnFocusReleased -= HandleFocusReleased;
            _window.HoldRelease = false;   // a hold never outlives the window it was placed on
            _window = null;
        }

        /// <summary>
        /// A card was selected: preview <paramref name="definition"/>, starting on its own —
        /// no tap required, the AI flies until the player takes over. A null (or unflyable)
        /// definition shows the honest "preview not available" state instead. Switching cards
        /// strikes the standing arena first; a satellite cell is the expensive half of this
        /// feature and must never outlive the card it belongs to.
        /// </summary>
        public void SetDefinition(ModePreviewDefinitionSO definition, VesselClassType modeVessel,
                                  int intensity = 1, bool sparringPartner = false,
                                  WorldLibrarySO.World world = null)
        {
            bool sameWorld = world == _world;
            _world = world;

            _modeVessel = modeVessel;
            _wantsSparringPartner = sparringPartner;
            intensity = Mathf.Max(1, intensity);

            // A re-arm on the SAME card is the common case (the player nudged the intensity row),
            // and it must only pay for a rebuild when the arena would actually differ: standing a
            // satellite costs a multi-second cell build plus a networked hull swap, so rebuilding
            // an identical world would make the intensity row feel broken while changing nothing
            // on screen. A mode whose intensity is not an arena at all - Skim Race's track length,
            // the Maelstrom's pool - authors one cell and is never rebuilt.
            bool sameCard = _definition == definition &&
                            _state is State.Standing or State.Showing or State.Live;
            bool sameArena = !definition ||
                             (sameWorld && (_world != null || !definition.ArenaDiffers(intensity, _intensity)));

            // ...but a gate race's MODEL is its course, and every course setting is per-intensity
            // even where the cell is shared (all the vessel Time games run one cell at every
            // rung). The model costs a mesh, not a cell build, so while the card is only being
            // looked at a new rung re-stands it; in flight the rings alone follow, below.
            bool modelCourseChanges = sameCard && intensity != _intensity &&
                                      (_state is State.Standing or State.Showing) &&
                                      definition && RaceCourseSource.For(definition.Mode) != null;
            if (sameCard && sameArena && !modelCourseChanges)
            {
                bool courseChanges = intensity != _intensity && _gateCourse && _gateCourse.IsRaised;
                _intensity = intensity;

                // The ARENA is the same but a gate course is not: every course setting is
                // per-intensity (mouths, corners, laps) even where the cell is shared. Rings are
                // markers - re-standing them costs nothing like a cell build - so the course
                // follows the row while the world stays up.
                if (courseChanges)
                {
                    // The structure hangs on THIS course, so it goes with it. An immediate destroy
                    // rather than the retiring-root drain: no shipped card reaches here with one -
                    // Breakwater's arena differs per intensity, so its nudge rebuilds the world.
                    _arena.StrikeCourseStructure();
                    StrikeGateCourse();
                    RaiseGateCourse(definition, definition.ResolveCell(intensity));
                    if (_state == State.Live) _gateCourse.Track(gameData?.LocalPlayer?.Vessel);
                }
                return;
            }

            if (IsActive) Stop(ModePreviewOutcome.Abandoned);
            _definition = definition;
            _intensity = intensity;

            if (definition && definition.CanTestFlight)
            {
                _window?.ShowLoading(definition.Mode.ToString());
                _autoStartPending = true;
            }
            else
            {
                _window?.ShowUnavailable();
                _autoStartPending = false;
            }
        }

        // ── Standing the arena ───────────────────────────────────────────────

        void StartArena(IPlayer player)
        {
            _state = State.Standing;
            ActiveMode = _definition.Mode;

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = CancellationTokenSource.CreateLinkedTokenSource(this.GetCancellationTokenOnDestroy());
            StandAsync(_cts.Token).Forget();
        }

        /// <summary>
        /// What a card OPENS on: a scale model of the mode's world, and nothing else.
        ///
        /// <para>It does not stand the real cell. Standing one to look at costs a full per-prism
        /// build - the Boneyard alone is ~69k prisms, on top of the menu world that is already live
        /// - which is a multi-second freeze per card and a frame-rate collapse for as long as it is
        /// up. The model spawns NO PRISMS and no ecology (<see cref="CellMiniatureBuilder"/>, the
        /// same path the Cell Selector toy already uses to show a world you have not chosen yet),
        /// so browsing cards costs a mesh each.</para>
        /// </summary>
        async UniTaskVoid StandAsync(CancellationToken ct)
        {
            var definition = _definition;

            try
            {
                // One frame first, so the modal has painted before the generation pass - a card
                // that freezes on the click reads as the click having failed.
                await UniTask.Yield(PlayerLoopTiming.Update, ct);

                var origin = Vector3.right * arenaDistance;
                var config = CellFor(definition);

                if (!_arena.StandModel(definition, _intensity, config, gameData, origin,
                                       modelRadius, modelPointBudget))
                {
                    // A grown world or a barren cell authors no environment prefab, so there is no
                    // structure to model. Honest label, not an empty frame - and a LOUD line,
                    // because this branch used to fail silently and "NO LEVEL PREVIEW AVAILABLE"
                    // with an empty console is undiagnosable.
                    CSDebug.LogWarning($"[ModePreview] {definition.Mode} could not stand a model " +
                                       $"(config {(config ? config.CellName : "NULL")}, " +
                                       $"intensity {_intensity}).");
                    _state = State.Showing;
                    Stop(ModePreviewOutcome.Abandoned);
                    _window?.ShowUnavailable();
                    return;
                }

                var texture = _window ? _window.LiveTexture : null;
                if (!_arena.BeginArenaCamera(texture))
                    throw new InvalidOperationException("the arena camera could not be started");

                _state = State.Showing;
                _window?.GoLive();      // the surface now has a camera drawing into it
            }
            catch (OperationCanceledException)
            {
                // Superseded or destroyed - whoever cancelled owns the unwind.
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[ModePreview] Preview of {definition.Mode} failed: {e.Message}.");

                // Showing, not Live: Stop() unwinds either, and claiming the vessel is in there
                // when the stand FAILED would send the teardown looking for a hull swap and a
                // teleport that never happened.
                _state = State.Showing;
                Stop(ModePreviewOutcome.Abandoned);

                // Last, so the strike's own window writes cannot overwrite it: an arena that
                // could not be stood up has exactly one honest thing to say.
                _window?.ShowUnavailable();
            }
        }

        // ── Focus (who holds the stick) ──────────────────────────────────────

        /// <summary>
        /// The tap. This is where the vessel ARRIVES - the hull swap, the teleport, the AI's
        /// retarget and the camera loan all happen here rather than when the card opened, so a
        /// player who only looked at a card never paid for any of them.
        /// </summary>
        void HandleFocusRequested()
        {
            if (_state == State.Live) { GrantStick(); return; }
            if (_state != State.Showing || _enteringFlight) return;

            EnterFlightAsync(_cts?.Token ?? this.GetCancellationTokenOnDestroy()).Forget();
        }

        async UniTaskVoid EnterFlightAsync(CancellationToken ct)
        {
            _enteringFlight = true;
            _screenCameraWasMenu = !GameplayRigIsScreen();
            try
            {
                var definition = _definition;
                if (!definition) return;

                // THE REAL CELL, built here rather than when the card opened. This is the
                // multi-second, tens-of-thousands-of-prisms build, and the tap is the only moment
                // anybody has asked for it - browsing cards must never pay it.
                var player = gameData?.LocalPlayer;
                var template = ResolveTemplateCell(player);
                if (!template)
                    throw new InvalidOperationException("no active Cell to clone a satellite from");

                // Keep the MODEL (or the standing world) on screen while anything builds beside
                // it. The window used to flip to "LOADING <MODE>" for the whole multi-second
                // build, replacing a perfectly good live view with a wall of text - which also
                // read as the panel being stuck whenever anything else (a domain pick) happened
                // during it. The live view IS the loading feedback; the label is kept only for
                // the rare tap-in with nothing standing to show.
                if (!((_arena.ModelStanding || _arena.IsStanding) && _arena.ArenaCameraLive))
                    _window?.ShowLoading(definition.Mode.ToString());

                var origin = Vector3.right * arenaDistance;
                var config = CellFor(definition);
                var prefab = cellPrefab ? cellPrefab : template.gameObject;

                // A world you tapped OUT of stays standing - ReturnToArenaView keeps showing it -
                // so tapping back in REUSES it. Stand() refuses a second arena by design (its
                // first line is `if (IsStanding) return false`), which made every second tap-in
                // throw "the arena could not be stood up" and burn the card to UNAVAILABLE.
                // Rebuilding an identical world would also charge the multi-second build for a
                // state change that is purely "who holds the stick". A standing arena is always
                // THIS card's at THIS intensity: SetDefinition strikes it on any card change and
                // on any intensity whose arena differs.
                if (!_arena.IsStanding &&
                    !_arena.Stand(definition, config, template, prefab, origin, _container, _intensity))
                    throw new InvalidOperationException("the arena could not be stood up");

                // The satellite builds without a veil (it is beside the menu, not instead of it),
                // so we wait on the cell rather than on a screen hold.
                if (!await WaitWhile(() => _arena.Cell && _arena.Cell.IsSwappingConfig, ct))
                    throw new TimeoutException(
                        $"{(config ? config.CellName : definition.Mode.ToString())} never finished building");

                if (settleSeconds > 0f)
                    await UniTask.Delay((int)(settleSeconds * 1000f),
                        ignoreTimeScale: true, cancellationToken: ct);

                // The mode's own hull. Flying Rampage as a Squirrel teaches nothing about
                // Rampage, and RequestSwap already preserves pose, speed and domain.
                await SwapVessel(ResolveVessel(definition), remember: true, ct);

                // A racing card's race: the mode's own rings, from the same course source the
                // match builds from, plus any structure the match hangs on them (Breakwater's
                // stations). Stood once per arena - a tap back into a standing world resumes the
                // same course. BEFORE the park, because a race starts the pilot on its own line.
                RaiseGateCourse(definition, config);

                // Relocate the vessel and point its autopilot at the ARENA's runtime data -
                // without this the AI keeps hunting the menu cell's crystals 120k units away and
                // flies straight back out of the arena.
                ParkVesselInArena(definition);
                RetargetAIToArena();

                // The gameplay camera takes the window from the arena camera. Order matters: the
                // arena camera only stands down once the gameplay one has the texture, so the
                // surface never has a frame with nobody drawing into it - which is the white
                // rectangle this window is built to never show.
                if (!HandCameraToWindow(out var missing))
                    throw new InvalidOperationException($"no gameplay camera to lend ({missing})");
                _arena.EndArenaCamera();
                _arena.StrikeModel();     // the real world is up; the model has nothing left to say

                _state = State.Live;
                _window?.GoLive();
                GrantStick();
                if (_gateCourse && _gateCourse.IsRaised) _gateCourse.Track(gameData?.LocalPlayer?.Vessel);

                // The objective counts from the take-over, which is now also the arrival.
                if (!_runnerStarted) StartRunner(definition);

                // The coach: the Lesson, then the Mentor (TRAINING_PLAN §4). After the stick is
                // granted, so the first step's condition reads a vessel the player is flying.
                StartDrill(definition);

                // A duel needs somebody to duel: modes that seat two or more get a sparring
                // partner - a dummy in the mode's own hull, nothing clever.
                SpawnSparringPartnerAsync(definition).Forget();
            }
            catch (OperationCanceledException)
            {
                // Superseded or destroyed - whoever cancelled owns the unwind.
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[ModePreview] Could not enter flight: {e.Message}.");

                // The real cell may be half-standing; take it down and go back to the model, which
                // is the state the card was in and can be in again for free.
                Stop(ModePreviewOutcome.Abandoned);
                _window?.ShowUnavailable();
            }
            finally
            {
                _enteringFlight = false;
            }
        }

        void GrantStick()
        {
            var player = gameData?.LocalPlayer;
            if (player == null || !Alive(player.Vessel)) return;

            player.Vessel.ToggleAIPilot(false);
            player.InputController?.SetPause(false);

            // ...AND the menu's GLOBAL pause, which is the other half of "who holds the stick"
            // and was missing. ScreenSwitcher pauses the game on every non-HOME screen to free
            // CPU for the UI, and the arcade card lives on one - so by the time a card is open
            // PauseSystem.Paused is true and Time.timeScale is 0. Both halves of flight die on
            // that: InputController.Update returns BEFORE any strategy runs (so no strategy ever
            // writes a stick, a trigger or a throttle), and VesselTransformer integrates on
            // Time.deltaTime, so even a vessel handed perfect input moves by zero. Clearing
            // InputStatus.Paused alone - which is all this did - grants a stick that cannot
            // reach the ship. MenuCrystalClickHandler.TransitionToFreestyle has always lifted
            // this for the lava lamp; the preview is the same handover and needs the same lift.
            //
            // Reported as "the Wrecking Ball microgame loaded but the Scarab would not move when
            // I pulled the trigger" - the Scarab because it is the hull with no cruise floor and
            // a throttle that is one analog channel, so a frozen world reads as a broken ship
            // rather than as a slow one.
            TakeMenuOffPause();

            // The pad flies the ship, so it must stop driving the UI at the same time. The
            // EventSystem half; direct device polls (the modal's B-to-close) check
            // ModePreviewWindow.AnyHasFocus instead.
            TakeNavigation();

            _window?.GrantFocus(player.Vessel.VesselStatus != null &&
                                player.Vessel.VesselStatus.IsSingleStickControls);
        }

        // ── EventSystem navigation (the pad flies the ship, so it stops driving the UI) ──────

        // Recorded once, on the FIRST hand-over, and given back exactly once. It used to be re-read on
        // every grant and given back only on a focus release: a second grant saved the already-off
        // value, so the release turned navigation OFF for good, and a preview ended by Stop, a launch
        // or teardown without a release never gave it back at all. Either way every modal after it
        // refused to open (ModalWindowManager: "sendNavigationEvents has been leaked"), and with the
        // Arcade and Toy Box windows refusing, no vessel could be launched (2026-10-19 play test).
        bool _navigationTaken;

        void TakeNavigation()
        {
            var events = EventSystem.current;
            if (!events) return;
            if (!_navigationTaken)
            {
                _navigationWasEnabled = events.sendNavigationEvents;
                _navigationTaken = true;
            }
            events.sendNavigationEvents = false;
        }

        void RestoreNavigation()
        {
            if (!_navigationTaken) return;
            _navigationTaken = false;
            if (EventSystem.current) EventSystem.current.sendNavigationEvents = _navigationWasEnabled;
        }

        // The menu behind this window runs PAUSED (ScreenSwitcher pauses on every non-HOME
        // screen; PauseSystem.TogglePauseGame also sets Time.timeScale = 0). Flight needs it
        // lifted, and the card needs it back. Tracked as "did WE lift it?" rather than read back
        // off PauseSystem, so this can only ever restore a pause it removed - a preview that runs
        // while the menu happens to be unpaused (the card opened from the HOME hub rather than
        // the arcade screen) must not hand the menu a pause it never had.
        bool _liftedMenuPause;

        void TakeMenuOffPause()
        {
            if (_liftedMenuPause || !CosmicShore.Core.PauseSystem.Paused) return;
            _liftedMenuPause = true;
            CosmicShore.Core.PauseSystem.TogglePauseGame(false);
        }

        /// <summary>
        /// Put the menu's pause back. The ONE route that may do this is the focus release - the
        /// player handing the stick back while the card, its screen and the whole menu stay
        /// exactly where they were. Leaving it unpaused there would run the lava lamp behind a
        /// modal built on the assumption that it does not.
        /// </summary>
        void RestoreMenuPause()
        {
            if (!_liftedMenuPause) return;
            _liftedMenuPause = false;
            CosmicShore.Core.PauseSystem.TogglePauseGame(true);
        }

        /// <summary>
        /// Drop the lift WITHOUT re-pausing: the menu is being LEFT, so its pause state stops
        /// being this window's business and belongs to whoever loads next.
        ///
        /// <para><b>This is not a tidy-up, it is a correctness requirement.</b>
        /// <c>SceneLoader.LaunchGame</c> and this session are BOTH subscribers to
        /// <c>GameDataSO.OnLaunchGame</c>, and SceneLoader wins the order (it is a Bootstrap
        /// object subscribed at app start; this one subscribes when Menu_Main loads). SceneLoader
        /// unpauses as its very first statement, so a restore here fires immediately AFTER it and
        /// hands the loading match <c>Time.timeScale = 0</c> - launching a game out of a flying
        /// preview would start it frozen. The old comment here claimed the game scene's own
        /// <c>MiniGame</c> unpauses on entry and made the restore safe; it does not.
        /// <c>MiniGame</c> is the legacy single-player base (two subclasses), not the
        /// <c>MiniGameControllerBase</c> hierarchy every shipped mode uses, and nothing in that
        /// hierarchy touches <c>PauseSystem</c> at all - <c>SceneLoader.LaunchGame</c> is the
        /// only producer.</para>
        ///
        /// <para>The failure directions are not symmetric, which is why teardown forfeits rather
        /// than restoring: forfeiting wrongly leaves the MENU running unpaused (some CPU, behind
        /// a modal, until the next screen change re-pauses it), while restoring wrongly freezes a
        /// MATCH.</para>
        /// </summary>
        void ForfeitMenuPauseRestore() => _liftedMenuPause = false;

        /// <summary>
        /// Tapping out puts the vessel BACK, rather than leaving it flying under AI. The whole
        /// point of the two phases is that a card is only ever in one of two states - a world you
        /// are looking at, or a world you are in - so releasing returns to the first. It also puts
        /// the unwind under an explicit user action with the window still on screen, instead of
        /// deferring it to modal-close where it used to race the next card.
        /// </summary>
        void HandleFocusReleased()
        {
            RestoreNavigation();

            RestoreMenuPause();

            if (_state != State.Live) return;

            ExitFlightAsync(_cts?.Token ?? this.GetCancellationTokenOnDestroy()).Forget();
        }

        async UniTaskVoid ExitFlightAsync(CancellationToken ct)
        {
            try
            {
                var player = gameData?.LocalPlayer;
                if (player != null && Alive(player.Vessel))
                {
                    CrewSeat.ReturnHumansToHull(player.Vessel);   // a crew seat must not keep reading input after the exit
                    player.InputController?.SetPause(true);
                    player.Vessel.ToggleAIPilot(true);
                }

                StopRunner();
                StopDrill();
                if (_gateCourse) _gateCourse.Track(null);   // the rings stay; nothing is counting

                // Pen the local trail up across the teleport home: a spawner left live for even
                // one frame after SetPose lays a prism bridging 120k units of empty space.
                SetLocalTrailPaused(true);
                RestoreAITarget();
                DespawnSparringPartner();
                ReturnVesselHome();
                await RestoreVessel(ct);
                SetLocalTrailPaused(false);

                ReturnToArenaView();
            }
            catch (OperationCanceledException)
            {
                // Superseded - Stop() owns the rest.
            }
        }

        /// <summary>
        /// Back to "a world you are looking at": the gameplay camera goes home and the arena's own
        /// camera takes the window again. Same order as the entry, for the same reason - the
        /// surface never has a frame with nobody drawing into it.
        /// </summary>
        void ReturnToArenaView()
        {
            if (_state == State.Idle || _state == State.Striking) return;

            var texture = _window ? _window.LiveTexture : null;
            if ((_arena.ModelStanding || _arena.IsStanding) && _arena.BeginArenaCamera(texture))
            {
                CameraManager.Instance?.EndWindowedPlayerCamera();
                _state = State.Showing;
                _window?.GoLive();
                return;
            }

            // No arena left to look at. Say so rather than leaving a surface with nothing behind
            // it - a blank frame reads as a broken card, and this window has exactly three honest
            // states.
            CameraManager.Instance?.EndWindowedPlayerCamera();
            _window?.ShowUnavailable();
        }

        // ── Stopping ─────────────────────────────────────────────────────────

        /// <summary>
        /// Stop the preview and put everything back. Idempotent. The unwind is a single
        /// SERIALIZED sequence (~a second: vessel home, hull swap AWAITED, arena struck and
        /// drained) and the session stays in <c>Striking</c> until every step lands — which is
        /// what lets the auto-start driver re-enter the NEXT preview safely: the first playtest's
        /// "leave and come back and everything goes to chaos" was this teardown racing the next
        /// entry, most concretely the fire-and-forget restore swap still holding
        /// <c>MenuServerPlayerVesselInitializer.IsSwapping</c> while the next preview's
        /// <c>RequestSwap</c> arrived and was silently dropped.
        /// </summary>
        public void Stop(ModePreviewOutcome outcome = ModePreviewOutcome.Abandoned)
        {
            if (_state is State.Idle or State.Striking) return;

            var mode = ActiveMode;
            _state = State.Striking;

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            StopRunner();
            StopDrill();
            StrikeGateCourse();

            _window?.ReleaseFocus();          // routes through HandleFocusReleased → AI back on
            RestoreNavigation();              // and when no window held focus (detached first), still give the pad back

            StopAsync(mode, outcome).Forget();
        }

        async UniTaskVoid StopAsync(GameModes mode, ModePreviewOutcome outcome)
        {
            var ct = this.GetCancellationTokenOnDestroy();

            try
            {
                // Pen the local trail up across the teleport: a spawner left live for even a
                // frame after SetPose lays a prism bridging 120k units of empty space.
                SetLocalTrailPaused(true);

                CameraManager.Instance?.EndWindowedPlayerCamera();
                RestoreAITarget();
                DespawnSparringPartner();
                ReturnVesselHome();

                // AWAITED, not fire-and-forget: the next preview cannot be allowed to start
                // until the hull restore has fully landed, or its own swap request is dropped
                // by the initializer's in-flight guard.
                await RestoreVessel(ct);

                SetLocalTrailPaused(false);

                // Pool-safe retire + frame-sliced drain. Never a bare Destroy: pooled prisms
                // destroyed outright corrupt the pool and break every trail in the scene -
                // which is precisely how the first teardown killed the lava lamp.
                var retiring = _arena.BeginStrike();
                if (retiring)
                {
                    // The retiring root sits far outside every camera's far clip, so nothing
                    // rewards finishing the drain fast - but every Destroy in a slice is paid ON
                    // that frame, in the menu the player just returned to. 500/frame read as a
                    // hitch train on the way back to the lava lamp; smaller slices trade drain
                    // DURATION (invisible) for frame cost (visible).
                    const int PrismsPerFrame = 150;
                    var prisms = retiring.GetComponentsInChildren<Prism>(true);
                    for (int i = 0; i < prisms.Length; i++)
                    {
                        if (prisms[i]) Destroy(prisms[i].gameObject);
                        if ((i + 1) % PrismsPerFrame == 0)
                            await UniTask.Yield(PlayerLoopTiming.Update, ct);
                    }
                    Destroy(retiring);
                }
            }
            catch (OperationCanceledException)
            {
                // Scene teardown mid-unwind - the unload destroys the remainder.
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[ModePreview] Unwinding the {mode} preview hit: {e.Message}.");
            }
            finally
            {
                _arena.FinishStrike();
                SetLocalTrailPaused(false);
                _state = State.Idle;
                ActiveMode = GameModes.Random;
                OnPreviewEnded?.Invoke(mode, outcome);
            }
        }

        /// <summary>
        /// Pen-up for the LOCAL vessel's trail spawner. Last-writer-wins with the painting toy's
        /// pen (same flag), which is acceptable here: the window is seconds wide and the runner
        /// re-asserts its pen at the next stroke boundary.
        /// </summary>
        void SetLocalTrailPaused(bool paused)
        {
            // Alive() first: a launch mid-preview destroys the menu vessel while LocalPlayer still
            // names it, and `?.` on the interface-typed chain cannot see that (bug ledger
            // E-1f2ed4d48a / E-43417aef52, "Unwinding the ... preview hit: VesselStatus destroyed").
            var vessel = gameData?.LocalPlayer?.Vessel;
            if (!Alive(vessel)) return;
            var controller = vessel.VesselStatus?.VesselPrismController;
            if (controller) controller.SetSpawnerPaused(paused);
        }

        /// <summary>
        /// Drop everything immediately. "Hard" means no awaits and no animation - it does NOT mean
        /// no unwind, and the first version read it that way with three separate consequences:
        ///
        /// <para>(1) <b>The camera loan was never returned.</b> CameraManager survives the scene
        /// change (DontDestroyOnLoad), so after a launch mid-preview it sat following the menu
        /// vessel the scene load then destroyed - the MissingReferenceException on VesselController
        /// landed in the NEXT scene, seconds after anything preview-related was visible.</para>
        ///
        /// <para>(2) <b>The world was destroyed BLUNTLY.</b> FinishStrike on a standing arena
        /// Destroy()s a built world outright: pooled trail prisms die by Destroy (the pool
        /// corruption the strike path exists to prevent), live fauna die mid-teardown with their
        /// death effects running, and shielded prisms request shed-shatter stamps on render
        /// entities that are already gone (the [PrismClock] STRICT refusals). The launch path now
        /// runs the same pool-safe BeginStrike as an ordinary tap-out and destroys the retiring
        /// root at once - the scene is ending, so the over-frames drain buys nothing.</para>
        ///
        /// <para>(3) On the OnDestroy path the strike must be SKIPPED
        /// (<paramref name="strikeWorld"/> false): StrikeSatelliteWorld creates the retiring-root
        /// GameObject, and creating objects while the scene closes is exactly Unity's "some
        /// objects were not cleaned up when closing the scene" complaint. Everything scene-owned
        /// dies with the scene; only the camera loan, the AI retarget and the runtime SO instance
        /// need explicit hands.</para>
        /// </summary>
        void AbortHard(bool strikeWorld = true, bool notify = true)
        {
            if (_state == State.Idle) return;

            var mode = ActiveMode;

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            StopRunner();
            StopDrill();
            StrikeGateCourse();

            // Both callers of AbortHard - the launch and OnDestroy - are LEAVING the menu, so
            // the lift is forfeited here, never restored.
            ForfeitMenuPauseRestore();
            RestoreNavigation();

            CameraManager.Instance?.EndWindowedPlayerCamera();
            RestoreAITarget();
            DespawnSparringPartner();
            ReturnVesselHome();

            if (strikeWorld && _arena.IsStanding)
            {
                var retiring = _arena.BeginStrike();
                if (retiring) Destroy(retiring);
            }

            _arena.FinishStrike();
            SetLocalTrailPaused(false);
            _state = State.Idle;
            ActiveMode = GameModes.Random;

            // (4) A hard abort ENDS THE PREVIEW, so it has to say so. Stop() raises this and
            // AbortHard did not, which meant the one route that reaches here on its own - a
            // LAUNCH - never told the window it had nothing left to draw. The frame then sat on
            // screen holding the last picture its RenderTexture ever received, over the top of
            // whatever the player did next. Suppressed on the OnDestroy path for the same reason
            // the strike is: subscribers are being torn down alongside us.
            if (notify) OnPreviewEnded?.Invoke(mode, ModePreviewOutcome.Abandoned);
        }

        // The menu is being LEFT, so the pause lift is forfeited rather than restored - see
        // ForfeitMenuPauseRestore: SceneLoader.LaunchGame has already unpaused for the match by
        // the time this runs, and re-pausing here would load it frozen.
        void HandleLaunchRequested()
        {
            ForfeitMenuPauseRestore();
            AbortHard();
        }

        // ── Vessel + AI bookkeeping ──────────────────────────────────────────

        void ParkVesselInArena(ModePreviewDefinitionSO definition)
        {
            var vessel = gameData?.LocalPlayer?.Vessel;
            if (!Alive(vessel) || vessel.VesselStatus == null) return;

            if (!_hasVesselHome)
            {
                var t = vessel.VesselStatus.Transform;
                _vesselHomePose = new Pose(t.position, t.rotation);
                _hasVesselHome = true;
            }

            // A race starts on its own line - behind its first ring (Skein: its collar), pointed
            // through it - rather than on the cell ring the definition mirrors for every mode.
            // Read the out-var inside the `if` it was assigned in: routed through a bool and a
            // `?:`, the compiler cannot prove it assigned (CS0165).
            Pose pose;
            if (_gateCourse != null && _gateCourse.TryGetStartPose(out var startPose))
                pose = startPose;
            else
                pose = _arena.SpawnPose(definition);
            vessel.SetPose(pose);

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ModePreview] Spawn for {definition.Mode}: pos {pose.position - _arena.Origin} " +
                $"(cell-relative), ring={definition.SpawnFromCellRing}, " +
                $"nucleus={( _arena.Cell ? _arena.Cell.ExpectedNucleusWorldRadius : -1f):0.#}, " +
                $"dist={definition.SpawnDistanceOutsideNucleus:0.#}, " +
                $"floor={definition.ResolveSpawnRingRadiusFloor(_arena.Intensity):0.#} " +
                $"(intensity {_arena.Intensity}), formation={definition.SpawnFormation}.");
        }

        void ReturnVesselHome()
        {
            if (!_hasVesselHome) return;

            var vessel = gameData?.LocalPlayer?.Vessel;
            if (Alive(vessel)) vessel.SetPose(_vesselHomePose);
            _hasVesselHome = false;
        }

        void RetargetAIToArena()
        {
            var pilot = ResolveAIPilot();
            if (!pilot || _arena.RuntimeInstance == null) return;

            if (!_hasAIRetarget)
            {
                _restoreAICellData = pilot.CellData;
                _hasAIRetarget = true;
            }

            pilot.RetargetCell(_arena.RuntimeInstance);
        }

        void RestoreAITarget()
        {
            if (!_hasAIRetarget) return;
            _hasAIRetarget = false;

            var pilot = ResolveAIPilot();
            if (pilot) pilot.RetargetCell(_restoreAICellData);
            _restoreAICellData = null;
        }

        /// <summary>
        /// Whether an <see cref="IVessel"/> reference is a LIVE object. The interface type is the
        /// trap: Unity's destroyed-object fake-null only runs through UnityEngine.Object-typed
        /// references, so `vessel == null` is FALSE for a destroyed VesselController held as an
        /// IVessel - which is how a stale Vessel passed every readiness check here and then threw
        /// MissingReferenceException inside EnterFlightAsync, whose catch shows "NO LEVEL PREVIEW
        /// AVAILABLE". Every vessel-aliveness test in this file routes through this.
        /// </summary>
        static bool Alive(IVessel vessel) => vessel is UnityEngine.Object obj && obj;

        bool _wantsSparringPartner;
        Player _sparringPlayer;

        /// <summary>
        /// Bumped every time the preview stands its partner down. The spawn request is
        /// FIRE-AND-FORGET, so a preview that ends while the AI is still spawning cannot despawn
        /// something that does not exist yet - the arrival watcher compares this against the
        /// generation it captured and despawns a partner nobody is waiting for any more.
        /// </summary>
        int _sparringGeneration;

        /// <summary>
        /// A DUMMY OPPONENT for a mode that needs one - Joust previews as a joust, not a solo lap.
        ///
        /// <para>Reuses <see cref="MenuServerPlayerVesselInitializer.RequestSpawnAiCompanion"/> -
        /// the Spawn Matrix's release chain, an ordinary networked AI player - rather than any
        /// parallel bot. Server-only: the companion replicates to the party and only the host may
        /// spawn. The request is fire-and-forget with no handle back, so the new player is FOUND:
        /// the AI set is snapshotted first and the arrival is whoever appears that was not there
        /// before.</para>
        /// </summary>
        async UniTaskVoid SpawnSparringPartnerAsync(ModePreviewDefinitionSO definition)
        {
            if (!_wantsSparringPartner || _sparringPlayer != null) return;
            if (!vesselInitializer) return;
            var nm = Unity.Netcode.NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;      // a party client cannot spawn networked bots

            int generation = _sparringGeneration;

            var before = new HashSet<Player>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p.NetIsAI.Value) before.Add(p);

            // Their seat, their hull, a domain that is not yours - a duel wants two colours.
            var localDomain = gameData?.LocalPlayer?.Domain ?? Domains.Jade;
            var domain = Domains.Ruby;
            foreach (var d in GameDataSO.ActiveDomains)
                if (d != localDomain) { domain = d; break; }

            vesselInitializer.RequestSpawnAiCompanion(ResolveVessel(definition), domain,
                                                      _arena.SpawnPose(definition, seat: 1));

            // Find the arrival. Deliberately NOT cancelled by `ct`: the request is already
            // away, so a cancelled watcher would orphan the AI it was sent to collect. The loop
            // is bounded by its own deadline instead, and a partner nobody wants any more is
            // despawned on arrival (the generation check below).
            Player arrival = null;
            float deadline = Time.unscaledTime + 5f;
            while (Time.unscaledTime < deadline && arrival == null)
            {
                await UniTask.Yield(PlayerLoopTiming.Update);
                nm = Unity.Netcode.NetworkManager.Singleton;
                if (!nm || !nm.IsServer || gameData == null) return;   // menu torn down under us
                foreach (var ip in gameData.Players)
                {
                    if (ip is not Player p || !p.NetIsAI.Value || before.Contains(p)) continue;
                    arrival = p;
                    break;
                }
            }

            if (arrival == null)
            {
                CSDebug.LogWarning("[ModePreview] Sparring partner never arrived - previewing solo.");
                return;
            }

            if (generation != _sparringGeneration)
            {
                // The preview ended while this one was spawning. Nobody could have despawned it -
                // it did not exist when the teardown ran - so it cleans itself up here.
                DespawnAiPlayer(arrival);
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    "[ModePreview] Sparring partner arrived after the preview ended - despawned.");
                return;
            }

            _sparringPlayer = arrival;

            // Hunt THIS arena, not the menu 120k units away.
            var pilot = Alive(_sparringPlayer.Vessel) ? _sparringPlayer.Vessel.VesselStatus?.AIPilot : null;
            if (pilot && _arena.RuntimeInstance) pilot.RetargetCell(_arena.RuntimeInstance);

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ModePreview] Sparring partner up for {definition.Mode} ({domain}).");
        }

        /// <summary>
        /// Take the dummy down with the preview: the platform's own AI despawn order (vessel,
        /// then player). Server-only, mirroring the spawn.
        /// </summary>
        void DespawnSparringPartner()
        {
            // Bumped FIRST: it orphans any request still in flight, so an AI that arrives after
            // this point despawns itself rather than flying on in a struck arena.
            _sparringGeneration++;

            var partner = _sparringPlayer;
            _sparringPlayer = null;
            DespawnAiPlayer(partner);
        }

        /// <summary>
        /// Take an AI companion down the way the platform spawns it: vessel NetworkObject first,
        /// then the player's. Server-only, mirroring the spawn.
        /// </summary>
        static void DespawnAiPlayer(Player partner)
        {
            if (partner == null) return;

            var nm = Unity.Netcode.NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;

            if (Alive(partner.Vessel) &&
                partner.Vessel is UnityEngine.Component vesselComponent &&
                vesselComponent.TryGetComponent(out Unity.Netcode.NetworkObject vesselNO) &&
                vesselNO.IsSpawned)
                vesselNO.Despawn(true);

            if (partner && partner.NetworkObject && partner.NetworkObject.IsSpawned)
                partner.NetworkObject.Despawn(true);
        }

        AIPilot ResolveAIPilot()
        {
            var vessel = gameData?.LocalPlayer?.Vessel;
            return vessel?.VesselStatus?.AIPilot;
        }

        /// <summary>
        /// The hull the preview flies. The definition wins when it names one; otherwise
        /// <see cref="VesselClassType.Any"/> defers to the mode's own vessel list, which is what
        /// a vessel-locked mode already declares on its <c>SO_ArcadeGame</c>.
        /// </summary>
        VesselClassType ResolveVessel(ModePreviewDefinitionSO definition) =>
            definition.Vessel != VesselClassType.Any ? definition.Vessel : _modeVessel;

        async UniTask SwapVessel(VesselClassType target, bool remember, CancellationToken ct)
        {
            var player = gameData?.LocalPlayer;
            if (!vesselInitializer || !Alive(player?.Vessel)) return;
            if (target is VesselClassType.Any or VesselClassType.Random) return;

            // An in-flight swap must FINISH first: RequestSwap silently drops a request while
            // one is running (its _isSwapping guard), which is how a rapid leave-and-re-enter
            // ended up flying the wrong hull.
            await WaitWhile(() => vesselInitializer && vesselInitializer.IsSwapping, ct);

            var current = player.Vessel.VesselStatus.VesselType;
            if (target == current) return;

            if (remember) _restoreVesselClass = current;

            // The new hull announces itself as the player's vessel (VesselCameraCustomizer ->
            // OnInitializePlayerCamera -> CameraManager.SetupGamePlayCameras), which makes the
            // gameplay rig the SCREEN camera. In the menu that is wrong twice over: the menu
            // loses its own camera, and BeginWindowedPlayerCamera then refuses the loan (it never
            // lends the rig while it is the screen), so every card whose hull differs from the
            // menu's failed with "no gameplay camera to lend" (Waystation's Butterfly, Caleb's
            // 2026-10-20 play test). A preview's swap leaves the screen camera as it found it.
            bool rigWasScreen = GameplayRigIsScreen();

            vesselInitializer.RequestSwap(target);
            await WaitWhile(() => vesselInitializer && vesselInitializer.IsSwapping, ct);

            if (!rigWasScreen) StandGameplayRigDownFromScreen();
        }

        /// <summary>True while the gameplay rig ("CM PlayerCam") is the camera drawing the screen.</summary>
        static bool GameplayRigIsScreen()
        {
            var manager = CameraManager.Instance;
            if (!manager) return false;
            var active = manager.GetActiveController() as CustomCameraController;
            return active && active.transform == manager.GetCloseCamera();
        }

        /// <summary>
        /// Hand the screen back to the menu's scene camera after a swap made the gameplay rig
        /// the screen view. A rig that is lent to this window keeps drawing into it: the loan
        /// is re-taken (or ended) by the caller, which owns the window.
        /// </summary>
        static void StandGameplayRigDownFromScreen()
        {
            var manager = CameraManager.Instance;
            if (manager && GameplayRigIsScreen()) manager.DeactivateAllCameras();
        }

        async UniTask RestoreVessel(CancellationToken ct)
        {
            var target = _restoreVesselClass;
            _restoreVesselClass = VesselClassType.Any;
            if (target is VesselClassType.Any or VesselClassType.Random) return;

            await SwapVessel(target, remember: false, ct);
        }

        /// <summary>
        /// Lends the gameplay camera to the preview window. On failure <paramref name="missing"/>
        /// names the ONE piece that was not there: five different absences used to share the
        /// message "no gameplay camera to lend" (ledger E-1eea72bc60, four machines), so the
        /// report could not say which to fix. Diagnostic text only - it reaches the log, never
        /// the player.
        /// </summary>
        bool HandCameraToWindow(out string missing)
        {
            var manager = CameraManager.Instance;
            var vessel = gameData?.LocalPlayer?.Vessel;
            var texture = _window ? _window.LiveTexture : null;
            missing = !manager ? "no CameraManager"
                : !Alive(vessel) ? "the local vessel is gone"
                : vessel.VesselStatus == null ? "the vessel has no status"
                : !_window ? "the preview window is gone"
                : !texture ? "the preview window has no live texture"
                : null;
            if (missing != null) return false;

            // The swap's announcement can land after IsSwapping clears; the menu never wants the
            // rig as its screen camera, so take it down again before asking for the loan.
            if (_screenCameraWasMenu) StandGameplayRigDownFromScreen();

            if (manager.BeginWindowedPlayerCamera(vessel.VesselStatus.CameraFollowTarget, texture) != null)
                return true;
            missing = "CameraManager would not start a windowed player camera";
            return false;
        }

        // ── The drill (Lesson + Mentor) ─────────────────────────────────────

        DrillRunner _drill;
        DrillCoachView _coach;
        string _drillModeName;
        string _drillVesselName;

        /// <summary>
        /// The drill's hold on the card's Play button moved: true while a forced Lesson runs
        /// (D2), false once the Mentor starts or the run ends. The modal re-decides Start's
        /// availability on it.
        /// </summary>
        public event Action OnDrillGateChanged;

        /// <summary>True while a forced Lesson holds the card's Play button shut.</summary>
        public bool DrillHoldsPlay => _drill && _drill.HoldsExit;

        /// <summary>The caption shown beside a held Play button, authored in the drill library.</summary>
        public string DrillHoldCaption => _drill && _drill.Library ? _drill.Library.Strings.PlayLockedCaption : null;

        /// <summary>
        /// The words the coach uses for {mode} and {vessel} - the card's display name and the
        /// hull's. Passed by the modal, which owns the card; null names simply drop any line
        /// that quotes them (a missing fact, never a placeholder).
        /// </summary>
        public void SetDrillNames(string modeName, string vesselName)
        {
            _drillModeName = modeName;
            _drillVesselName = vesselName;
        }

        void StartDrill(ModePreviewDefinitionSO definition)
        {
            var vessel = gameData?.LocalPlayer?.Vessel;
            if (!definition || !Alive(vessel)) return;

            if (!_drill)
            {
                _drill = gameObject.AddComponent<DrillRunner>();
                _drill.OnChanged += HandleDrillChanged;
                _drill.OnGhostDemoChanged += HandleGhostDemoChanged;
            }

            var nm = NetworkManager.Singleton;
            bool started = _drill.Begin(new DrillContext
            {
                Vessel = vessel,
                Mode = definition.Mode,
                Metric = definition.ObjectiveMetric,
                ModeName = _drillModeName,
                VesselName = _drillVesselName,
                GateCourse = GateCourse,
                PartyGuest = nm && nm.IsListening && !nm.IsServer,
            });
            if (!started) return;

            var host = _window ? _window.SurfaceRect : null;
            _coach = host ? DrillCoachView.Ensure(host) : null;
            if (_coach) _coach.Bind(_drill);
            HandleDrillChanged();
        }

        void StopDrill()
        {
            if (_drill) _drill.Stop();
            if (_coach) _coach.Bind(null);
            ApplyDrillHold(false);
        }

        bool _drillHoldApplied;

        void HandleDrillChanged() => ApplyDrillHold(DrillHoldsPlay);

        /// <summary>
        /// A Ghost Demo step (TRAINING_PLAN §10.7): the autopilot takes the stick to show the step
        /// (true), then gives it back (false) - the same two halves GrantStick and ExitFlightAsync
        /// use, input pause and autopilot, and only while the player is IN the window. Every exit
        /// route takes the stick itself, which is why the runner's Stop never raises this.
        /// </summary>
        void HandleGhostDemoChanged(bool demo)
        {
            if (_state != State.Live) return;
            var player = gameData?.LocalPlayer;
            if (player == null || !Alive(player.Vessel)) return;

            if (demo) CrewSeat.ReturnHumansToHull(player.Vessel);   // the ghost flies the hull, not a crew seat's human
            player.InputController?.SetPause(demo);
            player.Vessel.ToggleAIPilot(demo);
        }

        void ApplyDrillHold(bool hold)
        {
            if (_window) _window.HoldRelease = hold;
            if (hold == _drillHoldApplied) return;
            _drillHoldApplied = hold;
            OnDrillGateChanged?.Invoke();
        }

        // ── Objective ────────────────────────────────────────────────────────

        void StartRunner(ModePreviewDefinitionSO definition)
        {
            if (!definition) return;
            if (!_runner) _runner = gameObject.AddComponent<ModePreviewRunner>();

            _runnerStarted = true;

            // A gate race counts its OWN crossings: SwitchesThreaded is the match's replicated
            // scoring token and a preview never writes it.
            System.Func<int> localCount = null;
            if (_gateCourse && _gateCourse.IsRaised)
            {
                var course = _gateCourse;
                localCount = () => course ? course.Threaded : 0;
            }
            else if (_arena.Stage is { } stage) localCount = () => stage.Score;   // a mode that runs its own preview keeps its own score
            _runner.Begin(gameData?.LocalPlayer?.RoundStats, definition, HandleRunnerFinished, localCount);

            // The beside-the-window HUD (mode title, objective sentence, "0 / 200" progress, the
            // countdown) is RETIRED and now DELETED: the launch panel's OBJECTIVE BOX is the one
            // readout, and it deliberately shows no target and no clock. The runner still runs -
            // it feeds the box through OnObjectiveProgress.

            _lastRunnerProgress = _runner.Progress;
            _runner.OnProgressChanged -= HandleRunnerProgress;   // never double-subscribe
            _runner.OnProgressChanged += HandleRunnerProgress;
        }

        int _lastRunnerProgress;

        void HandleRunnerProgress()
        {
            if (!_runner) return;
            int now = _runner.Progress;
            int delta = now - _lastRunnerProgress;
            _lastRunnerProgress = now;
            if (delta > 0) OnObjectiveProgress?.Invoke(delta, now);
        }

        void StopRunner()
        {
            _runnerStarted = false;
            if (_runner)
            {
                _runner.OnProgressChanged -= HandleRunnerProgress;
                _runner.Stop();
            }
        }

        /// <summary>
        /// The objective completing does not tear anything down — the window is a place you can
        /// keep flying in. It just stops counting.
        /// </summary>
        void HandleRunnerFinished(ModePreviewOutcome outcome) { }

        /// <summary>
        /// The racing card's course, or null when the card is not a gate race or nothing is
        /// standing. What the drill's Mentor listens to for gate and lap moments.
        /// </summary>
        public ModePreviewGateCourse GateCourse =>
            _gateCourse && _gateCourse.IsRaised ? _gateCourse : null;

        ModePreviewGateCourse _gateCourse;

        void RaiseGateCourse(ModePreviewDefinitionSO definition, CellConfigDataSO config)
        {
            if (RaceCourseSource.For(definition.Mode) == null) return;   // not a gate race
            if (_gateCourse && _gateCourse.IsRaised) return;               // resumed

            if (!_gateCourse) _gateCourse = gameObject.AddComponent<ModePreviewGateCourse>();
            float nucleus = _arena.Cell ? _arena.Cell.ExpectedNucleusWorldRadius : 0f;
            if (!_gateCourse.Raise(definition.Mode, _intensity, config, nucleus, _arena.Origin,
                                   gameData ? gameData.ThemeManagerData : null))
                return;

            // The structure the match hangs on these rings (Breakwater's stations), from the
            // prefab the mode's scene controller spawns, posed by the same source. Mass in the
            // satellite world: it retires with the arena's own world on strike.
            if (definition.CourseStructurePrefab)
                _arena.BuildCourseStructure(definition.CourseStructurePrefab, _gateCourse.Source,
                                            _gateCourse.CellLocalCourse, _intensity);
        }

        void StrikeGateCourse()
        {
            if (_gateCourse) _gateCourse.Strike();
        }

        /// <summary>Kept for the HUD's API surface; nothing binds it to a button any more.</summary>
        public void RequestExit() => Stop();

        // ── Helpers ──────────────────────────────────────────────────────────

        Cell ResolveTemplateCell(IPlayer player)
        {
            var origin = player.Vessel.VesselStatus != null
                ? player.Vessel.VesselStatus.Transform.position
                : transform.position;

            // Unity's lifetime-aware operator, not ??: a destroyed Cell is non-null by reference.
            var containing = Cell.FindCellContaining(origin);
            return containing ? containing : Cell.FindNearestActiveCell(origin);
        }

        /// <summary>
        /// Poll until <paramref name="condition"/> is false or the build timeout elapses; false
        /// on timeout. Written out rather than composed from a timeout combinator because a
        /// wedged build is an ordinary outcome here, not an exceptional one. Unscaled, because
        /// the menu is free to touch timeScale around it.
        /// </summary>
        async UniTask<bool> WaitWhile(Func<bool> condition, CancellationToken ct)
        {
            float elapsed = 0f;
            while (condition())
            {
                if (elapsed >= buildTimeoutSeconds) return false;
                elapsed += Time.unscaledDeltaTime;
                await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
            return true;
        }
    }
}
