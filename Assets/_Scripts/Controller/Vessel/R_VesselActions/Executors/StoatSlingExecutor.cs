using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's SLINGSHOT is the SWING (<c>R_VesselActions/STOAT_DIPOLE.md</c> §1b "The swing"): a small BLACK HOLE, no
    /// white hole, no orbit. Since 2026-12-09 (Yash, <c>Docs/Stoat/CONTROLS_PLAN.md</c>) the pilot AIMS it: the left stick
    /// flies the hull one-thumbed, the RIGHT STICK's position is a wireframe reticle's place on a plane ahead of the nose (let go
    /// and it returns to rest), and the RIGHT TRIGGER places the hole where the reticle is. Pass beside it and it SWINGS you
    /// toward itself (ω = v / d, capped; from level with it, so the hole is the centre of the turn) until you have turned the
    /// angle the trigger asks (<see cref="StoatSlingMath.SwingTriggerDegrees"/>, read every frame while it is held; a hole
    /// let go of before it catches turns you <see cref="StoatSlingConfigSO.PlacedSqueeze"/>), then lets you go on that
    /// heading. The pilot flying the hull sees the reticle and where the swing will throw them
    /// (<see cref="StoatSwingReticle"/>); nobody else sees anything. ONE slingshot: the swing's own speed-up is kept as
    /// momentum, with no second push at the exit (<see cref="StoatSlingConfigSO.SwingKickShare"/> ships 0).
    ///
    /// <para><b>A placed hole lives <see cref="StoatSlingConfigSO.SwingSeconds"/></b> whether or not the trigger is held
    /// (Yash, 2026-12-10), so a tap places one. Up to two are up at once; a third press replaces the older. Letting go of
    /// the trigger ends the swing at once only when it was held as a hole caught you. Every collapse throws that hole's
    /// Charge ripple (<see cref="StoatRippleExecutor"/>). The left trigger is not the swing's: it is the neck latch's.</para>
    ///
    /// <para><b>The pair and the stroke.</b> A second hole placed on the OTHER side of the nose while the first is up and
    /// not yet swinging you makes the two the pair: between them the pulls cancel, you fly straight on, and the cancelled
    /// pull is paid as flight clock (<see cref="PairSpeedBonus"/>, <see cref="StoatSlingMath.PairFlingClock"/>). A hole
    /// placed while another swings you is a STROKE: it catches you under <see cref="StoatSlingConfigSO.SwimRule"/>. Each
    /// hole in reach turns the nose toward itself by its own share (<see cref="StoatSlingMath.SwingStep"/>).</para>
    ///
    /// <para><b>Mass and Time 5.</b> MASS makes the hole heavier: its GM is <see cref="StoatSlingConfigSO.PoleGM"/> ×
    /// <see cref="StoatSlingConfigSO.HolePull"/>, so it pulls more prisms from further out and swallows more; no vessel
    /// feels it. TIME 5, Chain: a swing that starts while the last throw's speed is still fading gets that speed back
    /// (<see cref="StoatSlingMath.ChainFlingClock"/>).</para>
    ///
    /// <para><b>Where it runs.</b> The press and release replicate, and the owner publishes the aim (the hole's place in
    /// the hull's frame) on <see cref="R_VesselActionHandler.NetStoatDipoleSink"/>, so every peer lays its own copy of each
    /// hole from its own copy of the hull's pose. The swing itself is flown on the simulating machine only (an owned hole
    /// moves no vessel, <see cref="BlackHoleVesselPull"/>); the squeeze is not replicated.</para>
    /// </summary>
    public sealed class StoatSlingExecutor : ShipActionExecutorBase
    {
        public enum Side { Left = 0, Right = 1 }

        [Header("Config")]
        [Tooltip("Every number of the swing: the hole, the turn, the warp, the autopilot, the audio slots.")]
        [SerializeField] StoatSlingConfigSO config;

        [Tooltip("The Stoat's chase camera: pulled back through a turn by how far it goes, pushed in (a wider view) on the " +
                 "straight slingshot. Moves only the local player's own camera. Empty = the default chase always.")]
        [SerializeField] StoatChaseCameraConfigSO chaseCamera;
        readonly StoatChaseCamera _chaseCamera = new();

        // The autopilot's numbers: the mode's own copy when it has one (AIModeTuning, e.g. StoatSlingConfig_Slingshot trained
        // in the real game), resolved once the pilot's mode is known; this config otherwise. Only the AI's reads go through
        // it - the mechanic itself, and a person flying this hull, read `config`.
        StoatSlingConfigSO _aiConfig;
        StoatSlingConfigSO AIConfig
        {
            get
            {
                if (!_aiConfig) _aiConfig = AIModeTuning.ForPilot(config, _status);
                return _aiConfig ? _aiConfig : config;
            }
        }

        struct Hold
        {
            public bool Holding;
            public float HeldFor;   // seconds, for devices with no analog trigger
            public float Peak;      // the deepest squeeze of the hold - the (optional) fling kick
            public float Now;       // the squeeze this frame (0 once let go)
            public bool Caught;     // a hole started swinging the hull while this hold was down: letting go ends the swing
            public bool OnLift;     // touch: this hold places its hole when it ends, not when it starts
        }

        Hold _hold;
        IVesselStatus _status;
        ToggleTranslationModeActionExecutor _stance;
        InputEvents? _boundInput;
        readonly List<ShipActionSO> _bindScratch = new();
        float _aiLastSlingTime = float.NegativeInfinity;

        StoatModeExecutor _mode;
        StoatRippleExecutor _ripple;
        StoatPathfinderExecutor _pathfinder;
        bool _resolvedSiblings;
        float _lastTiming = -1f;
        float _lastLaunchAt = float.NegativeInfinity;
        float _momentumClock = 1f;       // the flight clock the last fling threw the hull at
        float _momentumAge = float.PositiveInfinity;   // seconds the last fling's momentum has faded (Time 5 holds it in a chained swing)
        bool _chained;                   // Time 5: this pass got the last throw's speed back

        /// <summary>One placed black hole.</summary>
        struct SwingHoleState
        {
            public BlackHole Hole;
            public bool Up;             // the hole is up (every peer)
            public bool WasNear;        // the hull has been within its reach (every peer: the Mass-5 shield on the collapse)
            public bool Passed;         // flown past without a swing: it lives on, but warps nothing and the AI stops waiting
            public Vector3 Pos;
            public float Reach;
            public float LaidAt;
            public float Squeeze;       // the turn it asks once the trigger is not held (placedSqueeze, or a touch lift's)
            public int CapturedAtLay;   // the hole's CapturedCount when it was laid (Space-5 Accretion counts from it)
            public float Accretion;     // Space-5 Accretion: its ripple's reach bonus, 0..accretionMax
            public int RivalSeen;       // the feed: the hole's feed count already paid toward a level
            public int Swallowed;       // the feed: every prism it fed on since it was placed (its stone's gate)
            public Quaternion Laid;     // the hull's rotation at the press (the reticle's lattice frame)
            public float LaidDistance;  // how far from the hull it was laid (the straight slingshot ramps up over it)
            public bool Lone;           // placed alone: a turn hole, which a second hole across the nose makes the pair
            public bool Pair;           // one of two placed on opposite sides of the nose: the straight warp
            public StoatSlingMath.SwingPull Pull;   // its part in the swing (the simulating machine)
        }

        /// <summary>A hole that has collapsed but still swallows through its fade: the feed keeps counting it, and when the
        /// fade ends it leaves its stone (<see cref="LayStone"/>).</summary>
        struct FadingHole
        {
            public BlackHole Hole;
            public int Seen;            // its feed count already paid toward a level
            public int Swallowed;       // every prism it fed on since it was placed (the stone's gate)
            public Vector3 Pos;
            public Quaternion Rot;
            public float Until;         // when its fade ends
        }

        /// <summary>A stone with a set life (<see cref="StoatSlingConfigSO.StoneLifetime"/> above 0).</summary>
        struct TimedStone
        {
            public Prism Prism;
            public float DieAt;
        }

        // The feed: prisms swallowed toward the next level (carried from hole to hole), and the holes still fading.
        int _feedBanked;
        readonly List<FadingHole> _fading = new(4);
        readonly List<TimedStone> _timedStones = new(4);

        // The swing: up to two placed holes; each one in reach turns the hull toward itself.
        readonly SwingHoleState[] _swing = new SwingHoleState[2];
        bool _swinging;             // a hole is swinging the hull (the simulating machine)
        float _lastLayAt = float.NegativeInfinity;   // the last hole laid (every peer): the spawn rate counts from it
        Vector3 _passNet;           // the pass so far: the hull's turn, axis × degrees
        float _passPulled;          // ...the degrees the holes spent on it
        float _passSeconds;         // ...and its length
        float _pairPush;            // the forward push the pass has earned so far, 0..1 (0 with one hole)
        float _correct;             // the left stick's eased push with (+) or against (-) the swing's turn, -1..1
        float _correctScale = 1f;   // the correction's time scale for the swing's turn rate (SwingCorrectRateScale); kept for the tail
        Vector3 _turnRate;          // the hull's eased turn, axis × degrees a second (the simulating machine; Turn)

        bool AnyHoleUp => _swing[0].Up || _swing[1].Up;
        // A hole still to come: up and not flown past. The press warp and the autopilot's next press read it.
        bool AnyHoleAhead => (_swing[0].Up && !_swing[0].Passed) || (_swing[1].Up && !_swing[1].Passed);

        // The aim (Yash, 2026-12-09): the reticle's place on the aim plane (the unit disc; the centre, on the nose line, at
        // rest) and the hole's place in the hull's frame if the trigger were pressed now. The owner works it out (a person from
        // the right stick, an autopilot from its target) and publishes it; every other peer reads it off the wire.
        Vector2 _aim;
        Vector3 _aimLocal;
        bool _placesOnLift;
        Vector4 _aimSent;
        // The least the published aim moves before it is sent again, world units (a wire detail, not a feel number).
        const float AimSendStep = 0.5f;

        StoatSwingReticle _reticle;  // the pilot flying this hull on this machine only (Yash, 2026-12-03)

        /// <summary>The deepest squeeze of the current (or last) hold, 0..1.</summary>
        public float Hold01 => _hold.Peak;
        /// <summary>The trigger's squeeze this frame, 0..1 (0 once let go).</summary>
        public float Squeeze01 => _hold.Now;
        /// <summary>True while the trigger is held.</summary>
        public bool IsHoldingAny => _hold.Holding;
        /// <summary>Where a hole would be placed now, world space (every peer; the reticle draws it for the local pilot).</summary>
        public Vector3 AimPoint => _status != null && _status.Transform
            ? StoatSlingMath.AimWorld(_status.Transform.position, _status.Transform.rotation, _aimLocal) : Vector3.zero;
        /// <summary>
        /// Where the reticle is drawn (world space) and how far the right stick has pushed it off the nose line (0 at rest,
        /// 1 at full tilt), for the person flying this hull here while this mode flies the swing; false for an AI seat, a
        /// remote peer or a mode without the swing. The neck latch aims along it (Garrett via Yash, 2026-12-19).
        /// </summary>
        public bool TryGetPilotAim(out Vector3 reticleWorld, out float tilt01)
        {
            reticleWorld = AimPoint;
            float outward = config != null ? config.AimSideMax * Mathf.Max(0.01f, config.AimReach(_status)) : 0f;
            tilt01 = outward > 0f ? Mathf.Clamp01(new Vector2(_aimLocal.x, _aimLocal.y).magnitude / outward) : 0f;
            return config != null && IsLocalHumanPilot && (!_mode || _mode.UsesOrbit);
        }
        /// <summary>True while the swing turns the hull (the simulating machine). The warp and the HUD's Time card read it.</summary>
        public bool IsOrbiting => _swinging;
        /// <summary>How well a release RIGHT NOW would be timed, 0..1: the swing has no window, so 1 while it swings you.</summary>
        public float Timing01 => _swinging ? 1f : 0f;
        /// <summary>How far through the turn its trigger asks for the swing is, 0..1 (the HUD's Time card).</summary>
        public float SweetProgress01 => _swinging ? Mathf.Max(Progress01(_swing[0].Pull), Progress01(_swing[1].Pull)) : 0f;
        /// <summary>Seconds since the last fling (+infinity before the first). The HUD's Mass and Time cards.</summary>
        public float SinceLaunch => Time.time - _lastLaunchAt;
        /// <summary>Space-5 Accretion on the swing: how much of the ripple-reach bonus a hole has earned, 0..1 (the fuller of
        /// the two when both are up).</summary>
        public float Accretion01 => config && config.AccretionMax > 0f ? Mathf.Clamp01(TopAccretion / config.AccretionMax) : 0f;
        /// <summary>The Charge ripple an open hole would throw now, as a share of the largest (Accretion full), 0..1; empty
        /// with no hole. With both up, the larger of the two. HUD only.</summary>
        public float RippleCharge01 => AnyHoleUp && config ? (1f + TopAccretion) / (1f + config.AccretionMax) : 0f;
        float TopAccretion => Mathf.Max(_swing[0].Up ? _swing[0].Accretion : 0f, _swing[1].Up ? _swing[1].Accretion : 0f);
        static float Progress01(in StoatSlingMath.SwingPull pull) => pull.Pulling ? Mathf.Clamp01(pull.Turned / Mathf.Max(1f, pull.Want)) : 0f;
        /// <summary>The last fling's timing, 0..1, or −1 before the first.</summary>
        public float LastTiming => _lastTiming;
        public StoatSlingConfigSO Config => config;
        /// <summary>The last fling's momentum as a flight-clock warp, fading to 1 (the pathfinder reads it).</summary>
        public float MomentumWarp => config ? StoatSlingMath.MomentumWarp(_momentumClock, 1f, _momentumAge, config.MomentumSeconds) : 1f;
        /// <summary>True while this pass is a chained swing (Time 5): it got the last throw's speed back.</summary>
        public bool IsChained => _swinging && _chained;

        /// <summary>True while a swing's black hole is up, either side's (every peer), and while one swings the hull (the
        /// simulating machine).</summary>
        public bool IsSwingUp => AnyHoleUp;
        public bool IsSwinging => _swinging;
        /// <summary>The forward push the pass between two holes has earned so far, 0..1 (0 with one hole; the simulating
        /// machine).</summary>
        public float PairPush01 => _swinging ? _pairPush : 0f;
        /// <summary>How much faster than the swing's warp the hull flies while two holes pull against each other (the
        /// pathfinder adds it to <see cref="StoatSlingConfigSO.OrbitSpeedBonus"/>).</summary>
        public float PairSpeedBonus => config ? config.PairSpeedBonus * PairPush01 : 0f;
        /// <summary>The turn the swing plans now, degrees (the chase camera pulls back by it, <see cref="StoatChaseCamera"/>): the
        /// pulling hole's angle for this pass, the left stick's correction included. 0 with no swing, and while two holes pull
        /// against each other (the pair flies straight).</summary>
        public float PlannedTurnDegrees
        {
            get
            {
                if (!_swinging) return 0f;
                bool left = _swing[0].Pull.Pulling, right = _swing[1].Pull.Pulling;
                if (left == right) return 0f;
                return left ? _swing[0].Pull.Want : _swing[1].Pull.Want;
            }
        }

        /// <summary>The straight slingshot's speed-up now, as a share of a laid hole's warp (the pathfinder multiplies it in):
        /// it grows as the hull closes on a hole that was aimed straight and is still ahead
        /// (<see cref="StoatSlingMath.StraightPassBonus"/>), the larger of the two holes'. 0 with none, and for an autopilot.</summary>
        public float StraightPassBonus
        {
            get
            {
                if (!config || config.StraightPassBonus <= 0f) return 0f;
                float bonus = 0f;
                for (int i = 0; i < 2; i++)
                    if (_swing[i].Up && !_swing[i].Passed && !_swing[i].Pull.Pulling)
                        bonus = Mathf.Max(bonus, StoatSlingMath.StraightPassBonus(_swing[i].Pull.Straight, _swing[i].Pull.Distance,
                            _swing[i].LaidDistance, config.StraightPassBonus));
                return bonus;
            }
        }

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            _aiConfig = null;
            _lastLayAt = float.NegativeInfinity;
            _hold = default;
            _lastLaunchAt = float.NegativeInfinity;
            _aim = Vector2.zero;
            _aimSent = default;
            _aimLocal = RestAim();
            _status.AimsWithRightStick = true;   // desktop: the mouse aims, WASD flies (InputController reads it)
            DropHoles();
            _resolvedSiblings = false;
            _lastTiming = -1f;
            _stance = TryGetComponent<ActionExecutorRegistry>(out var registry) ? registry.Get<ToggleTranslationModeActionExecutor>() : null;
            if (_reticle == null && config != null && config.Reticle && config.Reticle.Material) _reticle = new StoatSwingReticle(config.Reticle);
            if (config == null)
                CSDebug.LogError($"[Stoat] {name}: StoatSlingExecutor has no StoatSlingConfig — the triggers will sling nothing. " +
                                 "Wire Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset on the prefab.");
        }

        /// <summary>Trigger PRESS: a black hole is placed where the reticle is (on touch, when the hold ENDS instead:
        /// <see cref="StoatSlingConfigSO.TouchPlacesOnLift"/>). Every peer runs it from the replicated press.</summary>
        public void BeginHold()
        {
            ResolveSiblings();
            if (_mode && !_mode.UsesOrbit) return;
            if (_hold.Holding) return;
            bool autopilot = config != null && _status != null && _status.AutoPilotEnabled;
            _hold = new Hold
            {
                Holding = true,
                // An autopilot writes no trigger, so its fixed squeeze is the hold from the start.
                Peak = autopilot ? AIConfig.AutopilotHold01 : 0f,
                OnLift = !autopilot && _placesOnLift,
            };
            if (config == null) return;
            PlayOneShot(config.HoldStartEvent);
            // A tapped hole turns placedSqueeze; an autopilot's, its own fixed squeeze (it never holds; its rows were trained on it).
            if (!_hold.OnLift) LaySwing(autopilot ? _hold.Peak : config.PlacedSqueeze);
        }

        /// <summary>Trigger RELEASE. A touch hold places its hole now, its squeeze the length of the hold. Otherwise: if a
        /// hole caught the hull while this hold was down, the swing lets go at once; a hole that has not caught lives on
        /// (<see cref="StoatSlingConfigSO.SwingSeconds"/>), so a tap places one. Every peer runs it.</summary>
        public void Release()
        {
            if (!_hold.Holding) return;
            var ended = _hold;
            _hold.Holding = false;
            _hold.Now = 0f;
            if (config == null || _status == null) return;
            if (ended.OnLift)
            {
                LaySwing(Mathf.Max(config.PlacedSqueeze, ended.Peak));
                return;
            }
            if (!ended.Caught || !_swinging || !MantaStingActionExecutor.IsSimAuthority(_status) ||
                !_status.VesselTransformer || !_status.Transform) return;
            Fling(_status.VesselTransformer, _status.Transform);
        }

        /// <summary>A mode switch or a reset: the trigger lets go and both holes collapse without a fling. Every peer runs it.</summary>
        public void ReleaseAll()
        {
            for (int i = 0; i < 2; i++)
                if (_swing[i].Up) EndSwing(i, flung: false);
            _hold.Holding = false;
            _hold.Now = 0f;
            _turnRate = Vector3.zero;
        }

        void ResolveSiblings()
        {
            if (_resolvedSiblings) return;
            _resolvedSiblings = true;
            if (!TryGetComponent<ActionExecutorRegistry>(out var registry)) return;
            _mode = registry.Get<StoatModeExecutor>();
            _ripple = registry.Get<StoatRippleExecutor>();
            _pathfinder = registry.Get<StoatPathfinderExecutor>();
        }

        /// <summary>The speed the hull is actually flying: the swing's turn ω = v / d comes from it.</summary>
        float FlightSpeed() => Mathf.Max(_status.Speed, 1f);

        /// <summary>The engine's own speed: the published speed with the flight-clock warp taken out, so the warp paces the
        /// flight without compounding into the (optional) fling kick.</summary>
        float EngineSpeed()
        {
            var transformer = _status.VesselTransformer;
            float clock = transformer ? Mathf.Max(1f, transformer.FlightTimeScale) : 1f;
            return Mathf.Max(_status.Speed / clock, 1f);
        }

        /// <summary>
        /// True while a swing hole is up and warps the hull's flight clock: from the press
        /// (<see cref="StoatSlingConfigSO.CatchWarpFromPress"/>) or once it swings you. The pathfinder, the one writer of the
        /// clock, reads it. A hole flown past gives none (it lives on to eat prisms, but a hole left behind is no speed).
        /// </summary>
        public bool WarpsFlight => config && config.CatchWarpShare > 0f && (_swinging || (AnyHoleAhead && config.CatchWarpFromPress));

        /// <summary>
        /// Space 5 — Accretion on the swing: while a hole is up it STEALS what falls in (in your domain), and every capture
        /// since it was laid adds accretionPerPrism to ITS ripple's reach, to accretionMax. Each hole counts its own. Every
        /// peer runs this on its own copy — the upgrade bit, the name and the domain are replicated, and the gravity field
        /// counts captures on every peer.
        /// </summary>
        void StepAccretion()
        {
            if (!AnyHoleUp) return;
            var abilities = _status.ElementalAbilityHandler;
            bool active = _status.Player != null && abilities && abilities.IsUpgradeActive(Element.Space);
            for (int i = 0; i < 2; i++)
            {
                var black = _swing[i].Up ? _swing[i].Hole : null;
                if (!black) continue;
                if (!active)
                {
                    if (black.PrismCapture == BlackHole.PrismCaptureRule.Steal) black.PrismCapture = BlackHole.PrismCaptureRule.Default;
                    continue;
                }
                black.PrismCapture = BlackHole.PrismCaptureRule.Steal;
                black.CaptureDomain = _status.Domain;
                black.CaptureOwnerName = _status.PlayerName;
                float before = _swing[i].Accretion;
                int stolen = black.CapturedCount - _swing[i].CapturedAtLay;
                _swing[i].Accretion = StoatSlingMath.AccretionBonus(stolen, config.AccretionPerPrism, config.AccretionMax);
                if (_swing[i].Accretion > before)
                    CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] Accretion (hole {i}): {stolen} stolen, ripple +{_swing[i].Accretion:P0}");
            }
        }

        // ------------------------------------------------------------------ the swing (STOAT_DIPOLE.md §1b)

        /// <summary>
        /// A hole is placed at the aim (Yash, 2026-12-09), on every peer from the replicated press and the published aim.
        /// Three cases:
        /// <list type="bullet">
        /// <item>a STROKE: another hole is near (it has had the hull in its reach), so this one catches you under
        /// <see cref="StoatSlingConfigSO.SwimRule"/>;</item>
        /// <item>the PAIR (Yash, 2026-12-10: the straight warp, no new button): another hole is up, not yet swinging you,
        /// and this one is on the other side of the nose: you shoot straight between them;</item>
        /// <item>otherwise a LONE hole: you curl round it and come out turned - by as much of the trigger's turn as the
        /// right stick was tilted (<see cref="StoatSlingMath.AimStraight"/>; Yash, 2026-12-10). Placed with the stick at
        /// rest it is on the nose line and turns you 0 degrees: it catches you as you fly through and throws you straight
        /// on, the forward slingshot.</item>
        /// </list>
        /// A new hole waits <see cref="StoatSlingConfigSO.LayCooldownSeconds"/> after the last (the spawn rate, Charge). Two
        /// can be up; a third replaces the older. Held still, owned by this hull, so it pulls no vessel.
        /// </summary>
        void LaySwing(float squeeze)
        {
            var hull = _status.Transform;
            if (hull == null) return;
            if (!StoatSlingMath.LayReady(Time.time - _lastLayAt, config.LayCooldownSeconds(_status)))
            {
                CSDebug.LogVerbose(CSLogChannel.BlackHole, "[Stoat] press inside the spawn-rate cooldown: no hole");
                return;
            }
            // A free place, or the older hole's (it collapses first).
            int i = !_swing[0].Up ? 0 : !_swing[1].Up ? 1 : _swing[0].LaidAt <= _swing[1].LaidAt ? 0 : 1;
            if (_swing[i].Up) EndSwing(i, flung: false);
            var bh = BlackHoleRegistry.Config;
            if (!BlackHoleRegistry.CanSpawn(1))
            {
                CSDebug.LogVerbose(CSLogChannel.BlackHole,
                    $"[Stoat] swing refused — needs one free of {bh.MaxBlackHoles} wormholes ({BlackHoleRegistry.Count} live).");
                return;
            }

            // Space is reach: the replicated tier, so every peer starts and ends the swing at the same distance.
            float reach = config.SwingReach * Mathf.Max(1f, config.OrbitReach.EvaluateReplicated(_status));
            ref var other = ref _swing[1 - i];
            var at = StoatSlingMath.AimWorld(hull.position, hull.rotation, _aimLocal);
            bool stroke = StoatSlingMath.Strokes(other.Up, other.WasNear, (other.Pos - hull.position).magnitude, other.Reach);
            bool pair = !stroke && other.Up && !other.Pull.Pulling &&
                        StoatSlingMath.OppositeSides(_aimLocal, StoatSlingMath.AimLocal(hull.position, hull.rotation, other.Pos));
            if (pair)
            {
                other.Lone = false;
                other.Pair = true;
            }
            // Mass is the hole's weight (what prisms feel), from the replicated level so every peer lays the same hole.
            float strength = StoatSlingMath.HoleStrength(config.PoleGM, config.HolePull.EvaluateReplicated(_status), bh.GmPerStrength);
            var hole = BlackHoleRegistry.Spawn(at, strength, Vector3.zero, hull.up, config.SwingHorizon, HolePolarity.Sink);
            if (hole == null) return;
            hole.OwnerVessel = OwnerTransform();
            _lastLayAt = Time.time;
            // The feed counts what the hole swallows of everyone but its owner (BlackHole.RivalCapturedCount).
            hole.OwnerDomain = _status.Domain;

            _swing[i] = new SwingHoleState
            {
                Hole = hole,
                Up = true,
                Pos = at,
                Reach = reach,
                LaidAt = Time.time,
                Squeeze = Mathf.Clamp01(squeeze),
                Laid = hull.rotation,
                LaidDistance = (at - hull.position).magnitude,
                CapturedAtLay = hole.CapturedCount,
                Lone = !pair && !stroke,
                Pair = pair,
                // An autopilot's hole keeps its whole turn (it is let go when it faces its target, StepPull).
                Pull = new StoatSlingMath.SwingPull
                {
                    Stroke = stroke, Straight = _status.AutoPilotEnabled ? 0f : AimStraight(),
                    // A person's tilt asks its own turn, up to 180 at full tilt on a tap; an autopilot's trained turn is its own.
                    TiltTurn = _status.AutoPilotEnabled ? 0f : config.TiltTurnShare,
                    Distance = (at - hull.position).magnitude,   // known from the press, so the straight ramp starts at 0
                },
                RivalSeen = FeedCount(hole),
            };
            // A swing is a launch: leave the hold-still stance, which would otherwise pin the hull.
            if (_status.IsTranslationRestricted && _stance) _stance.EndStance();
            CSDebug.LogVerbose(CSLogChannel.BlackHole,
                $"[Stoat] {(pair ? "pair" : stroke ? "stroke" : "lone")} hole placed {_aimLocal.z:F0} u ahead, " +
                $"{new Vector2(_aimLocal.x, _aimLocal.y).magnitude:F0} u off the nose, reach {reach:F0} u");
        }

        /// <summary>The squeeze the swing reads this frame: the trigger's while it is held (a touch hold places on its lift,
        /// so it sets nothing until then), else the squeeze the newest up hole was placed with.</summary>
        float SwingSqueeze()
        {
            if (_hold.Holding && !_hold.OnLift) return _hold.Now;
            bool first = _swing[0].Up && (!_swing[1].Up || _swing[0].LaidAt >= _swing[1].LaidAt);
            return first ? _swing[0].Squeeze : _swing[1].Up ? _swing[1].Squeeze : config.PlacedSqueeze;
        }

        /// <summary>
        /// A frame with a swing hole up. The simulating machine: passing beside a hole starts its pull; every pulling hole
        /// turns the heading toward itself (<see cref="StoatSlingMath.SwingStep"/>: one hole is the single swing, two cancel
        /// on the middle line) until one has pulled its angle (the autopilot on one hole: until it faces its target), then
        /// the fling. Every peer: a hole that is not pulling collapses when its life (swingSeconds) is over; flown past
        /// without a swing it lives on (<see cref="StoatSlingMath.HolePassed"/>).
        /// </summary>
        void StepSwing(float dt)
        {
            var hull = _status.Transform;
            if (!hull) return;
            for (int i = 0; i < 2; i++)
            {
                if (!_swing[i].Up) continue;
                if (!_swing[i].Hole || _swing[i].Hole.IsDespawning) { EndSwing(i, flung: false); continue; }
                var toHole = _swing[i].Pos - hull.position;
                _swing[i].Pull.Distance = toHole.magnitude;
                _swing[i].Pull.Up = true;
                _swing[i].Pull.Reach = _swing[i].Reach;
                if (_swing[i].Pull.Distance <= _swing[i].Reach) _swing[i].WasNear = true;
                _swing[i].Passed = StoatSlingMath.HolePassed(hull.forward, toHole, _swing[i].Reach, _swing[i].Pull.Pulling);
            }
            // The angle the one trigger asks of the holes now (one squeeze for both: no lean).
            float squeeze = SwingSqueeze();
            StoatSlingMath.SwingTriggers(ref _swing[0].Pull, ref _swing[1].Pull, squeeze, squeeze,
                config.SwingMinDegrees, config.SwingMaxDegrees, 0f);

            var transformer = _status.VesselTransformer;
            if (MantaStingActionExecutor.IsSimAuthority(_status) && transformer && !_status.IsTranslationRestricted)
            {
                for (int i = 0; i < 2; i++)
                {
                    if (!_swing[i].Up || _swing[i].Pull.Pulling ||
                        !StoatSlingMath.SwingStarts(hull.position, hull.forward, _swing[i].Pos, _swing[i].Reach, config.SwingCatchDegrees)) continue;
                    _swing[i].Pull.Pulling = true;
                    _swing[i].Pull.Axis = StoatSlingMath.SwingAxis(hull.forward, _swing[i].Pos - hull.position, hull.up);
                    _swing[i].Pull.Turned = 0f;
                    if (_hold.Holding) _hold.Caught = true;
                    CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] hole {i} pulls from {_swing[i].Pull.Distance:F0} u");
                    // A stroke caught: Hand-over lets the old hole go now (the swing goes on round this one); Both pull keeps
                    // it and counts the pair's turn from here.
                    if (_swing[i].Pull.Stroke && StoatSlingMath.StrokeCatch(ref _swing[1 - i].Pull, config.SwimRule))
                        EndSwing(1 - i, flung: false);
                    if (_swinging) continue;
                    _swinging = true;
                    _passNet = Vector3.zero;
                    _passPulled = _passSeconds = _pairPush = _correct = 0f;
                    _correctScale = 1f;
                    // Time 5, Chain: a swing started while the last throw is still fading gets that throw's speed back.
                    _chained = config.ChainsSwings(_status) && StoatSlingMath.ChainKeeps(_momentumAge, config.MomentumSeconds);
                    if (_chained) _momentumAge = 0f;
                    PlayOneShot(config.SwingStartEvent);
                    if (IsLocalHumanPilot) HapticController.PlaySkim(1f);
                }
                for (int i = 0; i < 2; i++)
                    _swing[i].Pull.CircleHold = _swing[i].Up && _swing[i].Pull.Pulling
                        ? StoatSlingMath.HoldCircle(hull.forward, _swing[i].Pos - hull.position, config.SwingCatchDegrees, config.SwingHoldGain)
                        : 0f;
                if (_swinging && StepPull(transformer, hull, dt)) return;
            }

            for (int i = 0; i < 2; i++)
            {
                if (_swing[i].Up && StoatSlingMath.HoleCollapses(Time.time - _swing[i].LaidAt, config.SwingSeconds, _swing[i].Pull.Pulling))
                    EndSwing(i, flung: false);
            }
        }

        /// <summary>One frame of the pull (the simulating machine). True when it flung the hull.</summary>
        bool StepPull(VesselTransformer transformer, Transform hull, float dt)
        {
            // Both pull: a stroke's hole left 2 × its reach behind while the other still swings you collapses alone.
            for (int i = 0; i < 2; i++)
                if (_swing[i].Up && StoatSlingMath.StrokeDropsFar(_swing[i].Pull, _swing[1 - i].Pull, config.SwimRule))
                    EndSwing(i, flung: false);
            if (!_swinging) return false;
            ref var left = ref _swing[0].Pull;
            ref var right = ref _swing[1].Pull;
            bool both = left.Pulling && right.Pulling;
            bool autopilot = _status.AutoPilotEnabled;
            // The AI is let go once it faces its target: alone, a hole may turn it the most.
            if (autopilot) left.AloneDegrees = right.AloneDegrees = config.SwingMaxDegrees;
            float speed = FlightSpeed();
            StoatSlingMath.SwingWants(ref left, ref right, speed, config.SwingMinDegrees, config.SwingMaxDegrees);

            bool done;
            if (autopilot && !both)
            {
                // One hole: it is let go once it faces its target.
                ref var only = ref left.Pulling ? ref left : ref right;
                var ai = _status.AIPilot;
                var toTarget = ai ? ai.TargetPosition - hull.position : hull.forward;
                // The eased turn goes on after the throw (StoatSlingMath.EaseTail): let go that much early.
                float off = Mathf.Max(0f, Vector3.Angle(hull.forward, toTarget) - StoatSlingMath.EaseTail(_turnRate, config.SwingEaseSeconds));
                done = StoatSlingMath.SwingAiLetsGo(only.Turned, off, config.SwingMinDegrees, only.Want,
                    AIConfig.AiSwingFaceDegrees, StoatSlingMath.OnSwingSide(hull.forward, toTarget, only.Axis));
            }
            else
            {
                // A person's left stick corrects the swing: against the turn the holes pull for less and let go sooner, with it
                // a little more. Eased, so a jab never ends a swing in a frame; the throw is one-way, so it cannot flicker.
                if (!autopilot)
                {
                    // Its times follow the swing's turn rate, so it answers in the same angle of turn at any speed.
                    float pullRate = Mathf.Min(config.SwingDegreesPerSecond, Mathf.Max(
                        left.Pulling ? StoatSlingMath.SwingPullRate(speed, left.Distance) : 0f,
                        right.Pulling ? StoatSlingMath.SwingPullRate(speed, right.Distance) : 0f));
                    _correctScale = StoatSlingMath.SwingCorrectRateScale(pullRate, config.SwingCorrectReferenceRate);
                    _correct = StoatSlingMath.EaseCorrect(_correct, SwingCorrectTarget(hull, left, right), dt, config.SwingCorrectEaseSeconds * _correctScale);
                    left.Want = StoatSlingMath.SwingCorrectWant(left.Want, _correct, config.SwingCorrectCut, config.SwingCorrectAdd);
                    right.Want = StoatSlingMath.SwingCorrectWant(right.Want, _correct, config.SwingCorrectCut, config.SwingCorrectAdd);
                }
                done = StoatSlingMath.PassEnds(left, right);
            }
            // Swung far out past a hole's reach (a slow turn on a wide pass): let go where it points.
            bool far = (left.Pulling && left.Distance > 2f * _swing[0].Reach) || (right.Pulling && right.Distance > 2f * _swing[1].Reach);
            if (done || far) { Fling(transformer, hull); return true; }

            var net = StoatSlingMath.SwingStep(ref left, ref right, speed, config.SwingDegreesPerSecond, config.PairStraighten,
                config.PairFullBalance, config.PairPresenceReach, dt, out float pulled, out var raw);
            // The hull follows the holes' turn smoothly (Yash, 2026-12-04: "gradual slurping").
            // Against the stick the hull turns at a share of the swing's rate, and answers sooner (0 correction, and every AI: as it was).
            Turn(transformer, hull, (dt > 1e-6f ? net / dt : Vector3.zero) * StoatSlingMath.SwingCorrectTurnShare(_correct, config.SwingCorrectRateCut), dt,
                StoatSlingMath.CorrectedTailSeconds(config.SwingEaseSeconds, _correct, config.SwingCorrectTailCut, _correctScale));
            _passNet += raw;       // the push reads the raw pulls: a clean line still earns more
            _passPulled += pulled;
            _passSeconds += dt;
            _pairPush = StoatSlingMath.PairPush01(StoatSlingMath.PairCancel01(_passNet.magnitude, _passPulled),
                StoatSlingMath.PairClose01(_passPulled, _passSeconds, config.SwingDegreesPerSecond));
            return false;
        }

        /// <summary>The left stick's push with (+) or against (-) the swing's turn now, before the ease
        /// (<see cref="StoatSlingMath.SwingCorrectTarget"/>): the turn the stick asks of the hull
        /// (<see cref="StoatPathfinderExecutor.StickTurnAxis"/>) against the pulling holes' turn axis.</summary>
        float SwingCorrectTarget(Transform hull, in StoatSlingMath.SwingPull left, in StoatSlingMath.SwingPull right)
        {
            if (!_pathfinder || config.SwingCorrectCut <= 0f && config.SwingCorrectAdd <= 0f) return 0f;
            var swing = (left.Pulling ? left.Axis : Vector3.zero) + (right.Pulling ? right.Axis : Vector3.zero);
            if (swing.sqrMagnitude < 1e-4f) return 0f;   // two holes pulling opposite ways: nothing to correct
            return StoatSlingMath.SwingCorrectTarget(hull.TransformDirection(_pathfinder.StickTurnAxis()), swing.normalized,
                config.SwingCorrectDeadZone, config.SwingCorrectCurve);
        }

        /// <summary>
        /// One frame of the hull's turn (the simulating machine): its rate eases toward <paramref name="target"/> (axis × degrees
        /// a second; <see cref="StoatSlingMath.EaseTurn"/>) and the hull turns by it, its course with it. Zero target: the turn
        /// dies away after a throw, so the hull settles onto its heading instead of stopping dead.
        /// </summary>
        void Turn(VesselTransformer transformer, Transform hull, Vector3 target, float dt, float easeSeconds = -1f)
        {
            _turnRate = StoatSlingMath.EaseTurn(_turnRate, target, dt, easeSeconds >= 0f ? easeSeconds : config.SwingEaseSeconds);
            float degrees = _turnRate.magnitude * dt;
            var heading = hull.forward;
            if (degrees > 1e-4f)
            {
                var axis = _turnRate.normalized;
                heading = Quaternion.AngleAxis(degrees, axis) * hull.forward;
                transformer.ApplyRotation(degrees, axis);
            }
            transformer.SetCourseVelocity(heading);
        }

        /// <summary>After a throw, or with a hole up and nothing pulling: the eased turn dies away (the simulating machine).</summary>
        void StepTurnTail(float dt)
        {
            if (_swinging || _turnRate.sqrMagnitude < 1e-4f) return;
            var transformer = _status.VesselTransformer;
            var hull = _status.Transform;
            if (!MantaStingActionExecutor.IsSimAuthority(_status) || !transformer || !hull || _status.IsTranslationRestricted)
            {
                _turnRate = Vector3.zero;
                return;
            }
            // A person still pushing against the turn stops it sooner (the correction goes on reading the stick after the throw).
            float ease = config.SwingEaseSeconds;
            if (!_status.AutoPilotEnabled && _pathfinder && config.SwingCorrectTailCut > 0f)
            {
                _correct = StoatSlingMath.EaseCorrect(_correct, StoatSlingMath.SwingCorrectTarget(
                    hull.TransformDirection(_pathfinder.StickTurnAxis()), _turnRate.normalized, config.SwingCorrectDeadZone,
                    config.SwingCorrectCurve), dt, config.SwingCorrectEaseSeconds * _correctScale);
                ease = StoatSlingMath.CorrectedTailSeconds(ease, _correct, config.SwingCorrectTailCut, _correctScale);
            }
            Turn(transformer, hull, Vector3.zero, dt, ease);
            if (_turnRate.sqrMagnitude < 1e-2f) _turnRate = Vector3.zero;
        }

        /// <summary>
        /// Let go by the swing (the simulating machine), on the heading it turned you onto; every pulling hole collapses. ONE
        /// slingshot (2026-11-19): the swing's own speed-up (the warp from its start) is kept as momentum - after a pass
        /// between two holes, raised by the pull that cancelled (<see cref="StoatSlingMath.PairFlingClock"/>). A second push
        /// - the hold's squeeze × Mass's power - is paid only as <see cref="StoatSlingConfigSO.SwingKickShare"/> of it (0 ships).
        /// </summary>
        void Fling(VesselTransformer transformer, Transform hull)
        {
            _swinging = false;
            float kick = 0f;
            if (config.SwingKickShare > 0f)
            {
                float power = config.LaunchPower.EvaluateLive(_status);
                float squeeze = StoatSlingMath.SlingBoost(EngineSpeed(), _hold.Peak, config.SlingBoostMin, config.SlingBoostMax);
                kick = config.SwingKickShare * StoatSlingMath.CappedKick(squeeze * power, _status.Speed, config.SpeedCapShare);
                kick = StoatSlingMath.WarpCappedKick(kick, transformer.FlightTimeScale, EngineSpeed(), config.WarpKickCapCruise);
            }
            if (config.ChainsSwings(_status))
            {
                // Time 5, Chain: its own throw is read without the kept speed, then it flies at the larger of the two.
                ResolveSiblings();
                float own = StoatSlingMath.PairFlingClock(
                    StoatSlingMath.ChainOwnClock(transformer.FlightTimeScale, _pathfinder ? _pathfinder.SwingClock : 0f),
                    _pairPush, config.PairFlingShare, config.SpeedCapShare);
                _momentumClock = StoatSlingMath.ChainFlingClock(own, MomentumWarp);
            }
            else _momentumClock = StoatSlingMath.PairFlingClock(transformer.FlightTimeScale, _pairPush, config.PairFlingShare, config.SpeedCapShare);
            _momentumAge = 0f;
            _chained = false;
            _lastLaunchAt = Time.time;
            _lastTiming = 1f;
            // The modifier starts at 1.5× its amount and fades over the duration (VesselTransformer); the kick raises the
            // displacement cap for its own life only (vessel §4.ab2).
            if (kick > 0f) transformer.ModifyVelocity(hull.forward * (kick / 1.5f), config.SlingBoostSeconds, false, kick * 1.05f);
            PlayOneShot(config.SwingFlingEvent);
            CSDebug.LogVerbose(CSLogChannel.BlackHole,
                $"[Stoat] flung after {_passNet.magnitude:F0}° of raw turn ({_passPulled:F0}° pulled, forward push {_pairPush:P0}): " +
                $"clock {_momentumClock:F2}, kick {kick:F0}");
            _pairPush = 0f;
            for (int i = 0; i < 2; i++)
                if (_swing[i].Up && _swing[i].Pull.Pulling) EndSwing(i, flung: true);
        }

        /// <summary>One hole collapses (every peer, its own copy): the black hole goes and ITS Charge ripple is thrown
        /// from it, with its own Accretion - two holes, two ripples. When its fade ends it leaves its stone
        /// (<see cref="LayStone"/>; super-shielded at Mass 5).</summary>
        void EndSwing(int i, bool flung)
        {
            if (!_swing[i].Up) return;
            var ended = _swing[i];
            _swing[i] = default;
            // It goes on swallowing through its fade: the feed keeps counting it until it is gone, then it leaves its stone.
            _fading.Add(new FadingHole
            {
                Hole = ended.Hole,
                Seen = ended.RivalSeen,
                Swallowed = ended.Swallowed,
                Pos = ended.Pos,
                Rot = ended.Laid,
                Until = Time.time + HoleFadeSeconds,
            });
            _swinging = _swinging && _swing[1 - i].Up && _swing[1 - i].Pull.Pulling;
            if (ended.Hole && !ended.Hole.IsDespawning) ended.Hole.BeginDespawn(HoleFadeSeconds);
            if (ended.Hole && ended.Hole.PrismCapture == BlackHole.PrismCaptureRule.Steal) ended.Hole.PrismCapture = BlackHole.PrismCaptureRule.Default;
            ResolveSiblings();
            if (_ripple) _ripple.Detonate(ended.Pos, config.RippleSeparation, ended.Accretion);
            CSDebug.LogVerbose(CSLogChannel.BlackHole,
                $"[Stoat] swing hole {i} collapsed ({(flung ? "flung" : ended.WasNear ? "passed close" : "untouched")})");
        }

        /// <summary>A collapsed hole's fade: it still swallows for this long, then it is gone and its stone is laid.</summary>
        const float HoleFadeSeconds = 0.25f;

        /// <summary>
        /// The feed (Yash, 2026-12-04; confirmed 2026-12-10): every <see cref="StoatSlingConfigSO.PrismsPerFeedLevel"/>
        /// prisms the placed holes swallow of everyone but their owner (<see cref="BlackHole.RivalCapturedCount"/>: rival and
        /// neutral prisms, so a hole in your own trail pays nothing) is one whole petal of
        /// <see cref="StoatSlingConfigSO.FeedElement"/> (Mass), granted to the base like a collected crystal. The count
        /// carries from hole to hole. Every peer counts its own copy, but only the machine that simulates the hull grants
        /// (its levels travel to the others from there), and a silenced Stoat takes nothing (SILENCE.md §3). A hole whose
        /// fade has ended leaves its stone here, on every peer.
        /// </summary>
        void StepFeed()
        {
            int fresh = 0;
            for (int i = 0; i < 2; i++)
                if (_swing[i].Up && _swing[i].Hole) fresh += TakeFresh(_swing[i].Hole, ref _swing[i].RivalSeen, ref _swing[i].Swallowed);
            for (int k = _fading.Count - 1; k >= 0; k--)
            {
                var fading = _fading[k];
                if (fading.Hole) fresh += TakeFresh(fading.Hole, ref fading.Seen, ref fading.Swallowed);
                if (Time.time < fading.Until)
                {
                    _fading[k] = fading;
                    continue;
                }
                _fading.RemoveAt(k);
                LayStone(fading);
            }
            StepTimedStones();
            int perLevel = config.PrismsPerFeedLevel;
            if (fresh <= 0 || perLevel <= 0) return;
            if (!MantaStingActionExecutor.IsSimAuthority(_status) || VesselSilence.IsSilenced(_status)) return;
            int levels = StoatSlingMath.FeedLevels(ref _feedBanked, fresh, perLevel);
            var resources = _status.ResourceSystem;
            if (levels <= 0 || !resources) return;
            resources.GrantPetals(config.FeedElement, levels);
            CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] fed: +{levels} {config.FeedElement} ({_feedBanked}/{perLevel} toward the next)");
        }

        /// <summary>What a hole has swallowed that FEEDS: everyone's prisms but its owner's, or every prism
        /// (<see cref="StoatSlingConfigSO.FeedOwnDomain"/>).</summary>
        int FeedCount(BlackHole hole) => config.FeedOwnDomain ? hole.CapturedCount : hole.RivalCapturedCount;

        int TakeFresh(BlackHole hole, ref int seen, ref int swallowed)
        {
            int now = FeedCount(hole), fresh = Mathf.Max(0, now - seen);
            seen = now;
            swallowed += fresh;
            return fresh;
        }

        /// <summary>The feed toward the next petal, 0..1 (the HUD's Mass gauge); 0 with the feed off.</summary>
        public float FeedProgress01 => config != null && config.PrismsPerFeedLevel > 0
            ? Mathf.Clamp01(_feedBanked / (float)config.PrismsPerFeedLevel) : 0f;

        /// <summary>How near a placed hole is to leaving its stone, 0..1: what the fullest hole (up, or still fading) has fed
        /// on against <see cref="StoatSlingConfigSO.StoneMinSwallowed"/>; 0 with no hole or the stone off.</summary>
        public float StoneProgress01
        {
            get
            {
                if (config == null || !config.StoneEnabled) return 0f;
                int most = -1;
                for (int i = 0; i < 2; i++)
                    if (_swing[i].Up) most = Mathf.Max(most, _swing[i].Swallowed);
                for (int k = 0; k < _fading.Count; k++) most = Mathf.Max(most, _fading[k].Swallowed);
                if (most < 0) return 0f;
                int needed = config.StoneMinSwallowed;
                return needed <= 0 ? 1f : Mathf.Clamp01(most / (float)needed);
            }
        }

        /// <summary>The HUD's Mass gauge: the feed toward the next petal while the feed is on
        /// (<see cref="StoatSlingConfigSO.PrismsPerFeedLevel"/> above 0); with the feed off (shipped since 2026-12-19) how
        /// near a hole is to leaving its stone, so the card never sits on a meter nothing fills (vessel rule 15).</summary>
        public float MassGauge01 => config != null && config.PrismsPerFeedLevel > 0 ? FeedProgress01 : StoneProgress01;

        /// <summary>
        /// The stone (Yash, 2026-12-10, <c>Docs/Stoat/MASS_PLAN.md</c>): a hole that fed on at least
        /// <see cref="StoatSlingConfigSO.StoneMinSwallowed"/> prisms leaves ONE shielded prism of its owner's domain where it
        /// was, sized by the Stoat's Mass petals now (the replicated count, so every peer lays the same stone). Every peer
        /// lays its own copy from its own copy of the hole, as it lays the hole.
        /// </summary>
        void LayStone(in FadingHole fading)
        {
            if (!config.StoneEnabled || !StoatSlingMath.LeavesStone(fading.Swallowed, config.StoneMinSwallowed)) return;
            float scale = StoatSlingMath.StoneScale(config.MassPetals(_status), config.StoneScaleAtZero, config.StoneScalePerPetal,
                config.StoneScaleMin, config.StoneScaleMax);
            if (config.StoneShield(_status) == SeedWallActionSO.ShieldMode.SuperShield) scale *= config.SuperStoneScale;
            var stone = StoatStone.Lay(_status, fading.Pos, fading.Rot, config.StoneBaseScale, scale, config.StoneShield(_status));
            if (!stone) return;
            if (config.StoneLifetime > 0f) _timedStones.Add(new TimedStone { Prism = stone, DieAt = Time.time + config.StoneLifetime });
            CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] stone laid x{scale:F1} after {fading.Swallowed} prisms");
        }

        // A stone with a set life goes when it is over (stoneLifetime 0, the shipped value, keeps none here).
        void StepTimedStones()
        {
            for (int k = _timedStones.Count - 1; k >= 0; k--)
            {
                var timed = _timedStones[k];
                if (timed.Prism && Time.time < timed.DieAt) continue;
                _timedStones.RemoveAt(k);
                if (timed.Prism) timed.Prism.Damage(Vector3.zero, _status.Domain, _status.PlayerName, devastate: true);
            }
        }

        /// <summary>Both holes go with no ripple and no fling (a vessel swap, a despawn, a fresh Initialize).</summary>
        void DropHoles()
        {
            for (int i = 0; i < 2; i++)
            {
                if (_swing[i].Hole && !_swing[i].Hole.IsDespawning) _swing[i].Hole.BeginDespawn(HoleFadeSeconds);
                _swing[i] = default;
            }
            // A hole dropped this way leaves no stone, and neither does one still fading.
            _fading.Clear();
            _swinging = false;
            _chained = false;
            _pairPush = 0f;
            _turnRate = Vector3.zero;
        }

        // ------------------------------------------------------------------ frame

        /// <summary>The person flying this hull on this machine: no AI seat, no autopilot, the local owner. Only they get the
        /// haptics.</summary>
        bool IsLocalHumanPilot => _status != null && _status.Player != null && _status.IsLocalUser &&
                                  !_status.IsInitializedAsAI && !_status.AutoPilotEnabled;

        void Update()
        {
            if (config == null || _status == null) return;
            var input = _status.InputStatus;
            bool analog = input != null && input.ActiveInputDevice == InputDeviceType.Gamepad;
            bool autopilot = _status.AutoPilotEnabled;
            Track(input != null ? input.RightTriggerAnalog : 0f, analog, autopilot);
            // The last throw's momentum fades - except through a chained swing (Time 5), which keeps it until it throws.
            if (!(_swinging && _chained)) _momentumAge += Time.deltaTime;

            StepAccretion();
            StepFeed();
            if (AnyHoleUp) StepSwing(Time.deltaTime);
            StepTurnTail(Time.deltaTime);

            ResolveSiblings();
            // The Lookout's view has its own autopilot at the stick, which presses nothing (StoatOmniHunt): no hole is placed.
            if (autopilot && MantaStingActionExecutor.IsSimAuthority(_status) && (!_mode || _mode.UsesOrbit) &&
                !StoatOmniHunt.ViewUpFor(_status)) AutopilotSwing();
        }

        /// <summary>
        /// The aim and the reticle, once everything has moved this frame (Yash, 2026-12-10: the reticle was "very
        /// jaggery"). The reticle is one world-space mesh built from the hull's pose and the stick; this script, the input
        /// reader and the hull's transformer all run in Update in no set order, so built there it could be drawn a frame
        /// behind the hull it hangs in front of (and a frame behind the thumb): 100 u ahead, any turn showed as a shake.
        /// LateUpdate reads this frame's stick, this frame's hull and this frame's swing.
        /// </summary>
        void LateUpdate()
        {
            if (config == null || _status == null) return;
            StepAim(_status.InputStatus, _status.AutoPilotEnabled);
            TickReticle();
            float bonus = config.StraightPassBonus;
            _chaseCamera.Tick(_status, chaseCamera, PlannedTurnDegrees, bonus > 0f ? StraightPassBonus / bonus : 0f, Time.deltaTime);
        }

        /// <summary>
        /// The swing an autopilot cannot press (the arcade rule: never assume an AI can use a human's input). It AIMS at the
        /// side its target is on (<see cref="StoatSlingMath.AiAim"/>, kept published so every peer lays the same hole) and
        /// TAPS the trigger for a turn it wants (target at least <c>aiSlingMinTurnDegrees</c> off the nose, far enough away,
        /// every <c>aiSlingIntervalSeconds</c>; or for the warp on a long leg, <c>aiWarpMinDistance</c>), while no hole of
        /// its own is still ahead of it. Steering toward its target it passes beside the hole and is swung; it is let go
        /// once it faces its target (<see cref="StepPull"/>). Every edge through the REPLICATED path, so every peer runs the
        /// same swing a human's would. Simulating machine only.
        /// </summary>
        void AutopilotSwing()
        {
            var handler = _status.ActionHandler;
            var ai = _status.AIPilot;
            var hull = _status.Transform;
            if (!handler || !ai || !hull || !ResolveBoundInput(handler, out var ie)) return;
            // A tap: a placed hole lives without the trigger.
            if (_hold.Holding)
            {
                handler.StopShipControllerActionsReplicated(ie);
                return;
            }
            // Bearing from the steering point, range from the objective: on a race line the steering point sits one look-ahead
            // away, inside AiSlingMinDistance at cruise (StoatDipoleMath.AutopilotGauge).
            var local = StoatDipoleMath.AutopilotGauge(hull.InverseTransformPoint(ai.TargetPosition),
                                                       (ai.ObjectivePosition - hull.position).magnitude);
            _aimLocal = StoatSlingMath.AiAim(local, config.AimAhead, config.AimSideMax, config.AimMinSide,
                AIConfig.AiAimSharpDegrees, config.AimReach(_status));
            if (AnyHoleAhead || AIConfig.AiSlingMinTurnDegrees <= 0f || Time.time - _aiLastSlingTime < AIConfig.AiSlingIntervalSeconds) return;
            if (!StoatSlingMath.AutopilotPress(local, AIConfig.AiSlingMinTurnDegrees, AIConfig.AiSlingMinDistance,
                                               AIConfig.AiWarpMinDistance, out _)) return;
            _aiLastSlingTime = Time.time;
            PublishAim(handler);                                  // the aim goes out with the press
            handler.PerformShipControllerActionsReplicated(ie);   // the black hole is placed on the turn's side
        }

        /// <summary>Which input event the sling is bound to on THIS vessel (the right trigger's, when both sides' actions are
        /// bound): read off the binding maps and retried until it succeeds (they fill after executors initialize, vessel
        /// contract rule 6).</summary>
        bool ResolveBoundInput(R_VesselActionHandler handler, out InputEvents ie)
        {
            if (_boundInput.HasValue) { ie = _boundInput.Value; return true; }
            InputEvents? found = null;
            foreach (InputEvents candidate in System.Enum.GetValues(typeof(InputEvents)))
            {
                _bindScratch.Clear();
                handler.CollectBoundActions(candidate, _bindScratch);
                foreach (var action in _bindScratch)
                    if (action is StoatSlingActionSO sling && (!found.HasValue || sling.Side == Side.Right))
                        found = candidate;
            }
            _bindScratch.Clear();
            _boundInput = found;
            ie = found ?? default;
            return found.HasValue;
        }

        // ------------------------------------------------------------------ the aim (Yash, 2026-12-09)

        /// <summary>The aim at rest (Yash, 2026-12-10): on the nose line, <see cref="StoatSlingConfigSO.AimAhead"/> ahead.
        /// A hole placed there throws you straight on.</summary>
        Vector3 RestAim() => config == null ? Vector3.zero : StoatSlingMath.AimOffset(Vector2.zero, Vector3.right, Vector3.up,
            config.AimAhead, config.AimSideMax, config.AimReach(_status));

        /// <summary>How straight a hole placed at the aim now would throw the hull, 0..1: 1 with the right stick at rest,
        /// 0 from <see cref="StoatSlingConfigSO.AimBendFullTilt"/> of its range out. Read from the published offset, so
        /// every peer agrees.</summary>
        float AimStraight() => StoatSlingMath.AimStraight(_aimLocal, config.AimSideMax, config.AimReach(_status), config.AimBendFullTilt);

        /// <summary>
        /// One frame of the aim. The right stick's POSITION is the reticle's place, in the hull's own frame, for the person
        /// flying this hull here; let go and it eases back to rest, on the nose line
        /// (<see cref="StoatSlingMath.AimTarget"/>, <see cref="StoatSlingMath.AimEase"/>, <see cref="StoatSlingMath.AimOffset"/>); an autopilot aims in
        /// <see cref="AutopilotSwing"/>. The owner publishes the result (and whether a touch hold places on its lift) on
        /// <see cref="R_VesselActionHandler.NetStoatDipoleSink"/>; every other peer reads it there, so each lays the hole
        /// where the owner aimed.
        /// </summary>
        void StepAim(IInputStatus input, bool autopilot)
        {
            var hull = _status.Transform;
            if (!hull) return;
            var handler = _status.ActionHandler;
            bool networked = handler && handler.IsSpawned;
            if (networked && !handler.IsOwner)
            {
                var sent = handler.NetStoatDipoleSink.Value;
                _aimLocal = sent == Vector4.zero ? RestAim() : (Vector3)sent;
                _placesOnLift = sent.w > 0.5f;
                return;
            }
            if (IsLocalHumanPilot && input != null)
            {
                var target = StoatSlingMath.AimTarget(input.RightNormalizedJoystickPosition, config.AimDeadZone, config.AimCurve);
                bool atRest = target == Vector2.zero;
                // A touch hold that places on its lift keeps the reticle where the drag left it: the lift itself centres
                // the stick, and the hole belongs where the thumb was.
                if (!(atRest && _hold.Holding && _hold.OnLift))
                    _aim = StoatSlingMath.AimEase(_aim, target, Time.deltaTime, atRest ? config.AimReturnSeconds : config.AimEaseSeconds);
                // The hull's own right and up (aimFrame Hull, Yash 2026-12-13): the same stick is the same place at any
                // heading. The Camera setting reads the view instead, and mirrors when the view is not behind the hull.
                var view = config.AimFrame == StoatSlingMath.AimFrame.Camera ? Camera.main : null;
                StoatSlingMath.AimPlaneAxes(config.AimFrame, hull.rotation, view, view ? view.transform.rotation : Quaternion.identity,
                    out var right, out var up);
                _aimLocal = StoatSlingMath.AimOffset(_aim, right, up, config.AimAhead, config.AimSideMax, config.AimReach(_status));
                _placesOnLift = config.TouchPlacesOnLift && input.ActiveInputDevice == InputDeviceType.Touch;
            }
            else if (!autopilot) _placesOnLift = false;
            if (networked) PublishAim(handler);
        }

        /// <summary>The owner's aim onto the wire, when it has moved (xyz the hull-frame offset, w the touch lift flag).</summary>
        void PublishAim(R_VesselActionHandler handler)
        {
            if (!handler || !handler.IsSpawned || !handler.IsOwner) return;
            var now = new Vector4(_aimLocal.x, _aimLocal.y, _aimLocal.z, _placesOnLift ? 1f : 0f);
            if (((Vector3)(now - _aimSent)).sqrMagnitude < AimSendStep * AimSendStep && now.w == _aimSent.w) return;
            _aimSent = now;
            handler.NetStoatDipoleSink.Value = now;
        }

        /// <summary>
        /// The swing reticle (Yash, 2026-12-03): built and shown for the person flying this hull on this machine only, while
        /// the mode flies the swing; an AI seat, a remote peer or a spectator builds nothing. In the pilot's domain signal
        /// colour from the worn colour set.
        /// </summary>
        void TickReticle()
        {
            if (_reticle == null) return;
            var hull = _status.Transform;
            if (!hull || !IsLocalHumanPilot || (_mode && !_mode.UsesOrbit))
            {
                _reticle.Hide();
                return;
            }
            var set = PrismLit.ColorSet;
            var pilot = new StoatSwingReticle.Pilot
            {
                Show = true,
                Position = hull.position,
                Forward = hull.forward,
                Up = hull.up,
                TurnRate = _turnRate,
                SteerRate = _pathfinder ? _pathfinder.StickSteerRate() : Vector3.zero,
                Speed = FlightSpeed(),
                SqueezeA = SwingSqueeze(),
                SqueezeB = SwingSqueeze(),
                OneTrigger = true,
                Colour = set ? set.GetDomainSignalColor(_status.Domain) : Color.white,
            };
            // The wireframe of the hole a press would place now, in a free place, once the spawn rate allows one.
            bool canPlace = StoatSlingMath.LayReady(Time.time - _lastLayAt, config.LayCooldownSeconds(_status));
            int ghost = !canPlace ? -1 : !_swing[0].Up ? 0 : !_swing[1].Up ? 1 : -1;
            _reticle.Tick(pilot, ReticleHole(0, ghost == 0, hull), ReticleHole(1, ghost == 1, hull), config.SwingRules, Time.time,
                Time.deltaTime);
        }

        StoatSwingReticle.Hole ReticleHole(int i, bool ghost, Transform hull) => ghost
            ? new StoatSwingReticle.Hole
            {
                Up = true,
                Ghost = true,
                Horizon = config.SwingHorizon,
                Position = StoatSlingMath.AimWorld(hull.position, hull.rotation, _aimLocal),
                Laid = hull.rotation,
                Pull = new StoatSlingMath.SwingPull
                {
                    Up = true,
                    Reach = config.SwingReach * Mathf.Max(1f, config.OrbitReach.EvaluateReplicated(_status)),
                    Straight = AimStraight(),
                    TiltTurn = config.TiltTurnShare,
                },
            }
            : new StoatSwingReticle.Hole
            {
                Up = _swing[i].Up,
                Position = _swing[i].Pos,
                Laid = _swing[i].Laid,
                Pair = _swing[i].Pair,
                Pull = _swing[i].Pull,
            };

        void Track(float rawAnalog, bool analog, bool autopilot)
        {
            if (!_hold.Holding)
            {
                _hold.Now = 0f;
                return;
            }
            _hold.HeldFor += Time.deltaTime;
            // A touch hold that places on its lift has no trigger to read: the length of the hold is its squeeze.
            float sample = StoatSlingMath.Hold01(rawAnalog, _hold.HeldFor, analog && !_hold.OnLift, config.HoldRampSeconds, autopilot,
                AIConfig.AutopilotHold01);
            _hold.Now = sample;
            _hold.Peak = StoatSlingMath.Peak(_hold.Peak, sample);
        }

        /// <summary>The transform <see cref="BlackHoleVesselPull"/> knows this vessel by (its
        /// <c>VesselStatus</c>'s).</summary>
        Transform OwnerTransform() => _status is Component c ? c.transform : _status.Transform;

        void PlayOneShot(EventReference reference)
        {
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlayVesselSFXEvent(reference, transform.position, _status);
        }

        // A vessel swap or despawn drops the squeeze and collapses the hole.
        void OnDisable()
        {
            _reticle?.Hide();
            _chaseCamera.Release();
            DropHoles();
            _hold = default;
            _boundInput = null;
            if (_status != null) _status.AimsWithRightStick = false;
            _momentumAge = float.PositiveInfinity;
            _chained = false;
            _feedBanked = 0;
        }

        void OnDestroy()
        {
            _reticle?.Dispose();
            _reticle = null;
        }
    }
}
