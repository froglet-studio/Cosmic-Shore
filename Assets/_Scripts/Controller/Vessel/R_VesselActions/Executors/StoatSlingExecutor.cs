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
    /// The Stoat's SLINGSHOT is the SWING (Yash, 2026-11-11, <c>R_VesselActions/STOAT_DIPOLE.md</c> §1b "The swing"): a
    /// small BLACK HOLE, no white hole, no orbit. PRESS lays it <see cref="StoatSlingConfigSO.SwingAhead"/> ahead and
    /// <see cref="StoatSlingConfigSO.SwingSide"/> to the pressed side. Pass beside it and it SWINGS you toward itself
    /// (ω = v / d, capped; from level with it, so the hole is the centre of the turn) until you have turned the angle its
    /// TRIGGER asks (Yash, 2026-12-03, <see cref="StoatSlingMath.SwingTriggerDegrees"/>, read every frame: a touch the least,
    /// all the way in a full 180), then lets you go on that heading. The pilot flying the hull sees where it will throw them
    /// (<see cref="StoatSwingReticle"/>, 2026-12-03); nobody else sees anything.
    /// ONE slingshot (2026-11-19): the swing's own speed-up is kept as momentum, with no second push at the exit
    /// (<see cref="StoatSlingConfigSO.SwingKickShare"/> ships 0).
    ///
    /// <para><b>One hole per trigger, up while it is held</b> (Yash, 2026-12-03). LT owns the left hole and RT the right; both
    /// can be up together. A hole collapses <see cref="StoatSlingConfigSO.SwingReleaseSeconds"/> after its trigger is let go,
    /// or at <see cref="StoatSlingConfigSO.SwingSeconds"/> with the trigger still held; letting go while it swings you lets
    /// you go at once. Every collapse throws that hole's Charge ripple (<see cref="StoatRippleExecutor"/>).</para>
    ///
    /// <para><b>The pair.</b> Each hole in reach turns the nose toward itself by its own share
    /// (<see cref="StoatSlingMath.SwingStep"/>). Between two holes the pulls cancel on the middle line, so you fly straight
    /// on; the cancelled pull is paid as flight clock (<see cref="PairSpeedBonus"/> in the pass,
    /// <see cref="StoatSlingMath.PairFlingClock"/> at the throw). Off the middle the nearer hole wins and you turn its way.
    /// The TRIGGERS lean the pair (Yash, 2026-12-03, <see cref="StoatSlingMath.PairLean"/>): squeezed about evenly (within
    /// <see cref="StoatSlingConfigSO.PairTriggerMargin"/>) the pass flies straight; squeeze one harder and space bends its
    /// way, the softer trigger's hole dampening the bend by the difference.
    /// Each hole is laid where the hull is when its trigger is pressed: nothing snaps the second to the first. A pair
    /// STRAIGHTENS the pass (<see cref="StoatSlingConfigSO.PairStraighten"/>, Yash 2026-12-03): with both holes up and near,
    /// the turn is cut by how evenly they would pull, so a pass about the middle flies straight and only one close by a hole
    /// bends; a lone hole bends in full. The first hole to pull its angle ends the pass and every pulling hole lets go with
    /// it.</para>
    ///
    /// <para><b>Mass and Time 5</b> (Yash, 2026-12-04: "Use the proposals"). MASS makes the hole heavier: its GM is
    /// <see cref="StoatSlingConfigSO.PoleGM"/> × <see cref="StoatSlingConfigSO.HolePull"/>, so it pulls more prisms from
    /// further out and swallows more (Space-5 Accretion counts them); no vessel feels it. TIME 5, Chain: a swing that starts
    /// while the last throw's speed is still fading gets that speed back and throws at the larger of the two
    /// (<see cref="StoatSlingMath.ChainFlingClock"/>), never more than one swing gives.</para>
    ///
    /// <para><b>Retired 2026-11-21</b> (Yash: "make sure all AI uses our latest slingshot mechanics, and delete all other old
    /// pathfinding and other mechanics"): the catch orbit and its aimed exit, the skim sling, the trampoline and the crystal
    /// style. Every pilot, human or AI, in every mode, flies the swing; there is no other path.</para>
    ///
    /// <para><b>Where it runs.</b> The press and release replicate per side, so every peer lays and collapses its own copy of
    /// each hole from the replicated edges. The swing itself is flown on the simulating machine only (an owned hole moves no
    /// vessel, <see cref="BlackHoleVesselPull"/>); the squeeze is not replicated.</para>
    /// </summary>
    public sealed class StoatSlingExecutor : ShipActionExecutorBase
    {
        public enum Side { Left = 0, Right = 1 }

        [Header("Config")]
        [Tooltip("Every number of the swing: the hole, the turn, the warp, the autopilot, the audio slots.")]
        [SerializeField] StoatSlingConfigSO config;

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
            public float Now;       // the squeeze this frame - its hole's turn (0 once let go)
        }

        readonly Hold[] _holds = new Hold[2];
        IVesselStatus _status;
        ToggleTranslationModeActionExecutor _stance;
        readonly InputEvents?[] _boundInput = new InputEvents?[2];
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
        float _launchShieldUntil = float.NegativeInfinity;   // Mass 5: the fling's trail is shielded until

        /// <summary>One trigger's black hole.</summary>
        struct SwingHoleState
        {
            public BlackHole Hole;
            public bool Up;             // the hole is up (every peer)
            public bool WasNear;        // the hull has been within its reach (every peer: the Mass-5 shield on the collapse)
            public Vector3 Pos;
            public float Reach;
            public float LaidAt;
            public float ReleasedAt;    // when its trigger was let go (read only while the trigger is not held)
            public int CapturedAtLay;   // the hole's CapturedCount when it was laid (Space-5 Accretion counts from it)
            public float Accretion;     // Space-5 Accretion: its ripple's reach bonus, 0..accretionMax
            public Quaternion Laid;     // the hull's rotation at the press (the reticle's lattice frame)
            public bool Lone;           // laid by one trigger alone: a turn hole, which the other trigger can make the pair
            public bool Pair;           // one of the pair laid by both triggers together: the straight warp
            public StoatSlingMath.SwingPull Pull;   // its part in the swing (the simulating machine)
        }

        // The swing: a black hole per trigger; each one in reach turns the hull toward itself.
        readonly SwingHoleState[] _swing = new SwingHoleState[2];
        bool _swinging;             // a hole is swinging the hull (the simulating machine)
        float _lastLayAt = float.NegativeInfinity;   // the last hole laid (every peer): the spawn rate counts from it
        Vector3 _passNet;           // the pass so far: the hull's turn, axis × degrees
        float _passPulled;          // ...the degrees the holes spent on it
        float _passSeconds;         // ...and its length
        float _pairPush;            // the forward push the pass has earned so far, 0..1 (0 with one hole)
        Vector3 _turnRate;          // the hull's eased turn, axis × degrees a second (the simulating machine; Turn)

        bool AnyHoleUp => _swing[0].Up || _swing[1].Up;

        StoatSwingReticle _reticle;  // the pilot flying this hull on this machine only (Yash, 2026-12-03)

        public bool IsHolding(Side side) => _holds[(int)side].Holding;
        /// <summary>The deepest squeeze of the current (or last) hold, 0..1.</summary>
        public float Hold01(Side side) => _holds[(int)side].Peak;
        /// <summary>This trigger's squeeze this frame, 0..1 (0 once let go): its hole's turn.</summary>
        public float Squeeze01(Side side) => _holds[(int)side].Now;
        /// <summary>True while either trigger is held.</summary>
        public bool IsHoldingAny => _holds[0].Holding || _holds[1].Holding;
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
        /// <summary>True while this side's hole is up (every peer).</summary>
        public bool IsHoleUp(Side side) => _swing[(int)side].Up;
        /// <summary>The forward push the pass between two holes has earned so far, 0..1 (0 with one hole; the simulating
        /// machine).</summary>
        public float PairPush01 => _swinging ? _pairPush : 0f;
        /// <summary>How much faster than the swing's warp the hull flies while two holes pull against each other (the
        /// pathfinder adds it to <see cref="StoatSlingConfigSO.OrbitSpeedBonus"/>).</summary>
        public float PairSpeedBonus => config ? config.PairSpeedBonus * PairPush01 : 0f;

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            _aiConfig = null;
            _lastLayAt = float.NegativeInfinity;
            _holds[0] = default;
            _holds[1] = default;
            _lastLaunchAt = float.NegativeInfinity;
            DropHoles();
            _resolvedSiblings = false;
            _lastTiming = -1f;
            _stance = TryGetComponent<ActionExecutorRegistry>(out var registry) ? registry.Get<ToggleTranslationModeActionExecutor>() : null;
            if (_reticle == null && config != null && config.Reticle && config.Reticle.Material) _reticle = new StoatSwingReticle(config.Reticle);
            if (config == null)
                CSDebug.LogError($"[Stoat] {name}: StoatSlingExecutor has no StoatSlingConfig — the triggers will sling nothing. " +
                                 "Wire Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset on the prefab.");
        }

        /// <summary>Trigger PRESS: this trigger's black hole is laid ahead on its side. The other trigger's hole is left alone.</summary>
        public void BeginHold(Side side)
        {
            ResolveSiblings();
            if (_mode && !_mode.UsesOrbit) return;
            int i = (int)side;
            if (_holds[i].Holding) return;
            _holds[i].Holding = true;
            _holds[i].HeldFor = 0f;
            // An autopilot writes no trigger, so its fixed squeeze is the hold from the start.
            _holds[i].Peak = config != null && _status != null && _status.AutoPilotEnabled ? AIConfig.AutopilotHold01 : 0f;
            if (config == null) return;
            PlayOneShot(config.HoldStartEvent);
            LaySwing(side);
        }

        /// <summary>Trigger RELEASE: while its hole swings you, you are let go at once. Otherwise the hole collapses
        /// <see cref="StoatSlingConfigSO.SwingReleaseSeconds"/> later (<see cref="StepSwing"/>, every peer).</summary>
        public void Release(Side side)
        {
            int i = (int)side;
            if (!_holds[i].Holding) return;
            _holds[i].Holding = false;
            if (config == null || _status == null) return;
            _swing[i].ReleasedAt = Time.time;
            if (!_swing[i].Up || !_swing[i].Pull.Pulling || !MantaStingActionExecutor.IsSimAuthority(_status) ||
                !_status.VesselTransformer || !_status.Transform) return;
            // Both pull: letting go of one hole of a stroke while the other still swings you collapses only that one.
            ref var other = ref _swing[1 - i];
            if (config.SwimRule == StoatSlingMath.SwimRule.BothPull && (_swing[i].Pull.Stroke || other.Pull.Stroke) &&
                other.Up && other.Pull.Pulling)
                EndSwing(side, flung: false);
            else Fling(_status.VesselTransformer, _status.Transform);
        }

        /// <summary>A mode switch or a reset: both triggers let go and both holes collapse without a fling. Every peer runs it.</summary>
        public void ReleaseAll()
        {
            for (int i = 0; i < 2; i++)
            {
                if (_swing[i].Up) EndSwing((Side)i, flung: false);
                _holds[i].Holding = false;
            }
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
        /// clock, reads it.
        /// </summary>
        public bool WarpsFlight => config && config.CatchWarpShare > 0f && AnyHoleUp && (_swinging || config.CatchWarpFromPress);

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
                    CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] Accretion ({(Side)i}): {stolen} stolen, ripple +{_swing[i].Accretion:P0}");
            }
        }

        // ------------------------------------------------------------------ the swing (STOAT_DIPOLE.md §1b)

        /// <summary>
        /// The press (Yash, 2026-12-05, "lone turn, paired warp"). Three cases, decided on every peer from the replicated presses:
        /// <list type="bullet">
        /// <item>the PAIR: the other trigger was pressed at most <see cref="StoatSlingConfigSO.PairWindowSeconds"/> ago, is still
        /// held and laid a lone hole: that hole is moved and both are laid <see cref="StoatSlingConfigSO.SwingAhead"/> ahead and
        /// <see cref="StoatSlingConfigSO.SwingSide"/> aside, for the straight warp between them;</item>
        /// <item>a STROKE (2026-12-04): the other hole is near, so this one is laid as its mirror beside you and catches you;</item>
        /// <item>otherwise a LONE hole, laid at once <see cref="StoatSlingConfigSO.LoneAhead"/> ahead and
        /// <see cref="StoatSlingConfigSO.LoneSide"/> to the pressed side: you curl round it and come out turned.</item>
        /// </list>
        /// A new hole waits <see cref="StoatSlingConfigSO.LayCooldownSeconds"/> after the last (the spawn rate, Charge); the
        /// pair's second hole never waits. Held still, owned by this hull, so it pulls no vessel.
        /// </summary>
        void LaySwing(Side side)
        {
            var hull = _status.Transform;
            if (hull == null) return;
            int i = (int)side;
            ref var other = ref _swing[1 - i];
            bool pair = StoatSlingMath.PairPress(other.Up, other.Lone, _holds[1 - i].Holding, Time.time - other.LaidAt,
                config.PairWindowSeconds);
            if (!pair && !StoatSlingMath.LayReady(Time.time - _lastLayAt, config.LayCooldownSeconds(_status)))
            {
                CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] {side} press inside the spawn-rate cooldown: no hole");
                return;
            }
            // One per trigger: a press over this side's live hole (still inside its release delay) collapses it first.
            if (_swing[i].Up) EndSwing(side, flung: false);
            var bh = BlackHoleRegistry.Config;
            if (!BlackHoleRegistry.CanSpawn(1))
            {
                CSDebug.LogVerbose(CSLogChannel.BlackHole,
                    $"[Stoat] {side} swing refused — needs one free of {bh.MaxBlackHoles} wormholes ({BlackHoleRegistry.Count} live).");
                return;
            }

            // Space is reach: the replicated tier, so every peer starts and ends the swing at the same distance.
            float reach = config.SwingReach * Mathf.Max(1f, config.OrbitReach.EvaluateReplicated(_status));
            if (pair) RelayAsPair(1 - i, hull);
            bool stroke = !pair && StoatSlingMath.Strokes(other.Up, other.WasNear, (other.Pos - hull.position).magnitude, other.Reach);
            var at = pair
                ? StoatSlingMath.SwingHole(hull.position, hull.forward, hull.right, side == Side.Right, config.SwingAhead, config.SwingSide)
                : stroke
                    ? StoatSlingMath.StrokeHole(hull.position, hull.forward, hull.right, other.Pos, config.SwimLeanDegrees,
                        config.SwimMirrorReachShare * reach)
                    : StoatSlingMath.SwingHole(hull.position, hull.forward, hull.right, side == Side.Right, config.LoneAhead, config.LoneSide);
            // Mass is the hole's weight (what prisms feel), from the replicated level so every peer lays the same hole.
            float strength = StoatSlingMath.HoleStrength(config.PoleGM, config.HolePull.EvaluateReplicated(_status), bh.GmPerStrength);
            var hole = BlackHoleRegistry.Spawn(at, strength, Vector3.zero, hull.up, config.SwingHorizon, HolePolarity.Sink);
            if (hole == null) return;
            hole.OwnerVessel = OwnerTransform();
            _lastLayAt = Time.time;

            _swing[i] = new SwingHoleState
            {
                Hole = hole,
                Up = true,
                Pos = at,
                Reach = reach,
                LaidAt = Time.time,
                ReleasedAt = Time.time,
                Laid = hull.rotation,
                CapturedAtLay = hole.CapturedCount,
                Lone = !pair && !stroke,
                Pair = pair,
                Pull = new StoatSlingMath.SwingPull { Stroke = stroke },
            };
            // A swing is a launch: leave the hold-still stance, which would otherwise pin the hull.
            if (_status.IsTranslationRestricted && _stance) _stance.EndStance();
            CSDebug.LogVerbose(CSLogChannel.BlackHole, pair
                ? $"[Stoat] {side} press made the pair: both holes {config.SwingAhead:F0} u ahead, {config.SwingSide:F0} u aside"
                : stroke
                    ? $"[Stoat] {side} stroke hole laid {(at - hull.position).magnitude:F0} u away, mirrored, reach {reach:F0} u"
                    : $"[Stoat] {side} lone hole laid {config.LoneAhead:F0} u ahead, {config.LoneSide:F0} u aside, reach {reach:F0} u");
        }

        /// <summary>The pair: the other trigger's lone hole moves to its pair place (from where the hull is now) and becomes
        /// one of the pair. It is moved, not collapsed, so it throws no Charge ripple. If it had already caught the hull, the
        /// swing round it stops and the pair takes over.</summary>
        void RelayAsPair(int k, Transform hull)
        {
            ref var lone = ref _swing[k];
            var at = StoatSlingMath.SwingHole(hull.position, hull.forward, hull.right, k == (int)Side.Right, config.SwingAhead, config.SwingSide);
            if (lone.Hole) lone.Hole.transform.position = at;
            if (lone.Pull.Pulling) _swinging = false;
            lone.Pos = at;
            lone.Laid = hull.rotation;
            lone.LaidAt = Time.time;
            lone.WasNear = false;
            lone.Lone = false;
            lone.Pair = true;
            lone.Pull = default;
        }

        /// <summary>
        /// A frame with a swing hole up. The simulating machine: passing beside a hole starts its pull; every pulling hole
        /// turns the heading toward itself (<see cref="StoatSlingMath.SwingStep"/>: one hole is the single swing, two cancel
        /// on the middle line) until one has pulled its angle (the autopilot on one hole: until it faces its target), then
        /// the fling. Every peer: a hole that is not pulling collapses once passed untouched (moving away beyond its reach),
        /// its release delay after its trigger is let go, or out of time.
        /// </summary>
        void StepSwing(float dt)
        {
            var hull = _status.Transform;
            if (!hull) return;
            for (int i = 0; i < 2; i++)
            {
                if (!_swing[i].Up) continue;
                if (!_swing[i].Hole || _swing[i].Hole.IsDespawning) { EndSwing((Side)i, flung: false); continue; }
                var toHole = _swing[i].Pos - hull.position;
                _swing[i].Pull.Distance = toHole.magnitude;
                _swing[i].Pull.Up = true;
                _swing[i].Pull.Reach = _swing[i].Reach;
                if (_swing[i].Pull.Distance <= _swing[i].Reach) _swing[i].WasNear = true;
            }
            // The angle each trigger asks of its hole now, and the pair's lean from the two squeezes.
            StoatSlingMath.SwingTriggers(ref _swing[0].Pull, ref _swing[1].Pull, _holds[0].Now, _holds[1].Now,
                config.SwingMinDegrees, config.SwingMaxDegrees, config.PairTriggerMargin);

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
                    CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] {(Side)i} hole pulls from {_swing[i].Pull.Distance:F0} u");
                    // A stroke caught: Hand-over lets the old hole go now (the swing goes on round this one); Both pull keeps
                    // it and counts the pair's turn from here.
                    if (_swing[i].Pull.Stroke && StoatSlingMath.StrokeCatch(ref _swing[1 - i].Pull, config.SwimRule))
                        EndSwing((Side)(1 - i), flung: false);
                    if (_swinging) continue;
                    _swinging = true;
                    _passNet = Vector3.zero;
                    _passPulled = _passSeconds = _pairPush = 0f;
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
                if (!_swing[i].Up || _swing[i].Pull.Pulling) continue;
                bool passed = Vector3.Dot(hull.forward, _swing[i].Pos - hull.position) < 0f && _swing[i].Pull.Distance > _swing[i].Reach;
                if (passed || StoatSlingMath.HoleCollapses(_holds[i].Holding, Time.time - _swing[i].ReleasedAt, config.SwingReleaseSeconds,
                        Time.time - _swing[i].LaidAt, config.SwingSeconds, pulling: false))
                    EndSwing((Side)i, flung: false);
            }
        }

        /// <summary>One frame of the pull (the simulating machine). True when it flung the hull.</summary>
        bool StepPull(VesselTransformer transformer, Transform hull, float dt)
        {
            // Both pull: a stroke's hole left 2 × its reach behind while the other still swings you collapses alone.
            for (int i = 0; i < 2; i++)
                if (_swing[i].Up && StoatSlingMath.StrokeDropsFar(_swing[i].Pull, _swing[1 - i].Pull, config.SwimRule))
                    EndSwing((Side)i, flung: false);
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
            else done = StoatSlingMath.PassEnds(left, right);
            // Swung far out past a hole's reach (a slow turn on a wide pass): let go where it points.
            bool far = (left.Pulling && left.Distance > 2f * _swing[0].Reach) || (right.Pulling && right.Distance > 2f * _swing[1].Reach);
            if (done || far) { Fling(transformer, hull); return true; }

            var net = StoatSlingMath.SwingStep(ref left, ref right, speed, config.SwingDegreesPerSecond, config.PairStraighten,
                config.PairFullBalance, config.PairPresenceReach, dt, out float pulled, out var raw);
            // The hull follows the holes' turn smoothly (Yash, 2026-12-04: "gradual slurping").
            Turn(transformer, hull, dt > 1e-6f ? net / dt : Vector3.zero, dt);
            _passNet += raw;       // the push reads the raw pulls: a clean line still earns more
            _passPulled += pulled;
            _passSeconds += dt;
            _pairPush = StoatSlingMath.PairPush01(StoatSlingMath.PairCancel01(_passNet.magnitude, _passPulled),
                StoatSlingMath.PairClose01(_passPulled, _passSeconds, config.SwingDegreesPerSecond));
            return false;
        }

        /// <summary>
        /// One frame of the hull's turn (the simulating machine): its rate eases toward <paramref name="target"/> (axis × degrees
        /// a second; <see cref="StoatSlingMath.EaseTurn"/>) and the hull turns by it, its course with it. Zero target: the turn
        /// dies away after a throw, so the hull settles onto its heading instead of stopping dead.
        /// </summary>
        void Turn(VesselTransformer transformer, Transform hull, Vector3 target, float dt)
        {
            _turnRate = StoatSlingMath.EaseTurn(_turnRate, target, dt, config.SwingEaseSeconds);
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
            Turn(transformer, hull, Vector3.zero, dt);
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
                float peak = Mathf.Max(_swing[0].Pull.Pulling ? _holds[0].Peak : 0f, _swing[1].Pull.Pulling ? _holds[1].Peak : 0f);
                float squeeze = StoatSlingMath.SlingBoost(EngineSpeed(), peak, config.SlingBoostMin, config.SlingBoostMax);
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
                if (_swing[i].Up && _swing[i].Pull.Pulling) EndSwing((Side)i, flung: true);
        }

        /// <summary>One side's hole collapses (every peer, its own copy): the black hole goes and ITS Charge ripple is thrown
        /// from it, with its own Accretion - two holes, two ripples. A hull that came within its reach lays its trail shielded
        /// for the kick's length (Mass 5).</summary>
        void EndSwing(Side side, bool flung)
        {
            int i = (int)side;
            if (!_swing[i].Up) return;
            var ended = _swing[i];
            _swing[i] = default;
            _swinging = _swinging && _swing[1 - i].Up && _swing[1 - i].Pull.Pulling;
            if (ended.Hole && !ended.Hole.IsDespawning) ended.Hole.BeginDespawn(0.25f);
            if (ended.Hole && ended.Hole.PrismCapture == BlackHole.PrismCaptureRule.Steal) ended.Hole.PrismCapture = BlackHole.PrismCaptureRule.Default;
            if (flung || ended.WasNear) _launchShieldUntil = Time.time + config.SlingBoostSeconds;
            ResolveSiblings();
            if (_ripple) _ripple.Detonate(ended.Pos, config.RippleSeparation, ended.Accretion);
            CSDebug.LogVerbose(CSLogChannel.BlackHole,
                $"[Stoat] {side} swing hole collapsed ({(flung ? "flung" : ended.WasNear ? "passed close" : "untouched")})");
        }

        /// <summary>Both holes go with no ripple and no fling (a vessel swap, a despawn, a fresh Initialize).</summary>
        void DropHoles()
        {
            for (int i = 0; i < 2; i++)
            {
                if (_swing[i].Hole && !_swing[i].Hole.IsDespawning) _swing[i].Hole.BeginDespawn(0.25f);
                _swing[i] = default;
            }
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
            Track(Side.Left, input != null ? input.LeftTriggerAnalog : 0f, analog, autopilot);
            Track(Side.Right, input != null ? input.RightTriggerAnalog : 0f, analog, autopilot);
            var prisms = _status.VesselPrismController;
            if (prisms) prisms.ForceShielded = Time.time < _launchShieldUntil && config.ShieldsLaunchTrail(_status);
            // The last throw's momentum fades - except through a chained swing (Time 5), which keeps it until it throws.
            if (!(_swinging && _chained)) _momentumAge += Time.deltaTime;

            StepAccretion();
            if (AnyHoleUp) StepSwing(Time.deltaTime);
            StepTurnTail(Time.deltaTime);
            TickReticle();

            ResolveSiblings();
            if (autopilot && MantaStingActionExecutor.IsSimAuthority(_status) && (!_mode || _mode.UsesOrbit)) AutopilotSwing();
        }

        /// <summary>
        /// The swing an autopilot cannot press (the arcade rule: never assume an AI can use a human's input). It presses toward
        /// a turn it wants (target at least <c>aiSlingMinTurnDegrees</c> off the nose, far enough away, every
        /// <c>aiSlingIntervalSeconds</c>; or for the warp on a long leg, <c>aiWarpMinDistance</c>) and HOLDS the trigger while
        /// its hole is up - a hole lives only while its trigger is held - letting go once the hole is gone. The hole sits on
        /// the turn's side, so steering toward its target it passes beside it and is swung; it is let go once it faces its
        /// target (<see cref="StepPull"/>). A press for the warp alone lays BOTH holes when
        /// <see cref="StoatSlingConfigSO.AiWarpPressesPair"/> is on, and it flies between them for the forward slingshot. Every
        /// edge through the REPLICATED path, so every peer runs the same swing a human's would. Simulating machine only.
        /// </summary>
        void AutopilotSwing()
        {
            var handler = _status.ActionHandler;
            var ai = _status.AIPilot;
            var hull = _status.Transform;
            if (!handler || !ai || !hull) return;
            for (int i = 0; i < 2; i++)
                if (_holds[i].Holding && !_swing[i].Up && ResolveBoundInput((Side)i, handler, out var held))
                    handler.StopShipControllerActionsReplicated(held);
            if (AnyHoleUp || IsHoldingAny || AIConfig.AiSlingMinTurnDegrees <= 0f || Time.time - _aiLastSlingTime < AIConfig.AiSlingIntervalSeconds) return;
            // Bearing from the steering point, range from the objective: on a race line the steering point sits one look-ahead
            // away, inside AiSlingMinDistance at cruise (StoatDipoleMath.AutopilotGauge).
            var local = StoatDipoleMath.AutopilotGauge(hull.InverseTransformPoint(ai.TargetPosition),
                                                       (ai.ObjectivePosition - hull.position).magnitude);
            if (!StoatSlingMath.AutopilotPress(local, AIConfig.AiSlingMinTurnDegrees, AIConfig.AiSlingMinDistance,
                                               AIConfig.AiWarpMinDistance, out bool turnLeft)) return;
            var side = turnLeft ? Side.Left : Side.Right;
            if (!ResolveBoundInput(side, handler, out var ie)) return;
            _aiLastSlingTime = Time.time;
            // No turn wanted, only the warp: both holes, and the straight line between them (two free wormholes, or one side).
            bool pair = AIConfig.AiWarpPressesPair && BlackHoleRegistry.CanSpawn(2) &&
                        !StoatSlingMath.TryAutopilotSide(local, AIConfig.AiSlingMinTurnDegrees, AIConfig.AiSlingMinDistance, out _);
            handler.PerformShipControllerActionsReplicated(ie);   // the black hole is laid ahead on the turn's side, and held
            if (pair && ResolveBoundInput(turnLeft ? Side.Right : Side.Left, handler, out var other))
                handler.PerformShipControllerActionsReplicated(other);
        }

        /// <summary>Which input event this side's sling is bound to on THIS vessel — read off the
        /// binding maps and retried until it succeeds (they fill after executors initialize,
        /// vessel contract rule 6).</summary>
        bool ResolveBoundInput(Side side, R_VesselActionHandler handler, out InputEvents ie)
        {
            int i = (int)side;
            if (_boundInput[i].HasValue) { ie = _boundInput[i].Value; return true; }
            foreach (InputEvents candidate in System.Enum.GetValues(typeof(InputEvents)))
            {
                _bindScratch.Clear();
                handler.CollectBoundActions(candidate, _bindScratch);
                foreach (var action in _bindScratch)
                    if (action is StoatSlingActionSO sling && sling.Side == side)
                    {
                        _boundInput[i] = candidate;
                        _bindScratch.Clear();
                        ie = candidate;
                        return true;
                    }
            }
            _bindScratch.Clear();
            ie = default;
            return false;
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
                SqueezeA = _holds[0].Now,
                SqueezeB = _holds[1].Now,
                Colour = set ? set.GetDomainSignalColor(_status.Domain) : Color.white,
            };
            _reticle.Tick(pilot, ReticleHole(0), ReticleHole(1), config.SwingRules, Time.time, Time.deltaTime);
        }

        StoatSwingReticle.Hole ReticleHole(int i) => new()
        {
            Up = _swing[i].Up,
            Position = _swing[i].Pos,
            Laid = _swing[i].Laid,
            Pair = _swing[i].Pair,
            Pull = _swing[i].Pull,
        };

        void Track(Side side, float rawAnalog, bool analog, bool autopilot)
        {
            int i = (int)side;
            if (!_holds[i].Holding)
            {
                _holds[i].Now = 0f;
                return;
            }
            _holds[i].HeldFor += Time.deltaTime;
            float sample = StoatSlingMath.Hold01(rawAnalog, _holds[i].HeldFor, analog, config.HoldRampSeconds, autopilot, AIConfig.AutopilotHold01);
            _holds[i].Now = sample;
            _holds[i].Peak = StoatSlingMath.Peak(_holds[i].Peak, sample);
        }

        /// <summary>The transform <see cref="BlackHoleVesselPull"/> knows this vessel by (its
        /// <c>VesselStatus</c>'s).</summary>
        Transform OwnerTransform() => _status is Component c ? c.transform : _status.Transform;

        void PlayOneShot(EventReference reference)
        {
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlaySFXEvent(reference, transform.position);
        }

        // A vessel swap or despawn drops the squeeze and collapses the hole.
        void OnDisable()
        {
            _reticle?.Hide();
            DropHoles();
            _holds[0] = default;
            _holds[1] = default;
            _boundInput[0] = null;
            _boundInput[1] = null;
            _launchShieldUntil = float.NegativeInfinity;
            _momentumAge = float.PositiveInfinity;
            _chained = false;
            var prisms = _status?.VesselPrismController;
            if (prisms) prisms.ForceShielded = false;
        }

        void OnDestroy()
        {
            _reticle?.Dispose();
            _reticle = null;
        }
    }
}
