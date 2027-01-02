using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Scarab's movement policy (design: R_VesselActions/SCARAB.md §3.2) — the fleet's first
    /// true analog throttle. Every other vessel computes a TARGET speed and eases toward it; the
    /// Scarab INTEGRATES: the trigger's depth is how hard you push, not how fast you end up.
    ///
    /// This class is now a POLICY, not a flight model. The velocity vector, grip, the
    /// Course/Speed publish, the modifier channels, position integration and the external-write
    /// re-seed all live in <see cref="VesselTransformer"/>'s shared vector model (authored on this
    /// vessel with <c>vectorFlightModel</c>); the Scarab supplies only the two questions a vessel
    /// can answer differently — <see cref="ComputeNoseAcceleration"/> ("how hard am I pushing
    /// along the nose this frame?") and <see cref="ShapeSpeed"/> ("what bounds my speed?"). The
    /// first version of this class carried a whole fourth copy of <c>MoveShip</c>; lifting the
    /// model to the base is what let the Squirrel and Dolphin have it too.
    ///
    /// Steering is single-stick (left stick pitch/yaw, Sparrow-style) but this class deliberately
    /// extends VesselTransformer rather than SingleStickVesselTransformer: that subclass's
    /// RotateShip writes <c>Course = forward</c> every frame and its MoveShip drops the drift
    /// machinery, so a single-stick vessel cannot drift through it. The Scarab needs BOTH
    /// single-stick steering AND analog heading/course decoupling (LT drift, singleTriggerDrift on
    /// the prefab), so it takes the base and re-implements the small rotation overrides here.
    ///
    /// TIME 5 — "Snap Dash": double-tap the throttle trigger for a burst along the current course
    /// (the once-per-window edge detector below; gated on IsUpgradeActive(Element.Time) at the
    /// moment of the second tap, per the per-use snapshot law). Below Time 5 the second tap is
    /// just more throttle.
    ///
    /// THE TUMBLE (2026-12-31, SCARAB.md §3.12) — with a <see cref="ScarabTumbleConfigSO"/> whose style is a tumble, the
    /// two triggers are rolls instead of an engine and a slide: <see cref="ScarabTumble"/> owns the velocity step
    /// (<see cref="StepOwnVelocity"/>) and everything said above is the "Unity today" style, which stays selectable.
    ///
    /// AI: AIPilot has no trigger synthesis, so under autopilot the throttle reads as fully held —
    /// the single-stick "full throttle is implicit" semantic. Without this an AI Scarab would idle
    /// at MinimumSpeed forever.
    /// </summary>
    public class ScarabVesselTransformer : VesselTransformer
    {
        const float TriggerDeadzone = 0.05f; // matches GamepadInputStrategy's edge threshold

        [Header("Scarab Throttle (integrator)")]
        [Tooltip("Speed gained per second at full trigger pull (world units/s²), applied along " +
                 "the NOSE. The trigger's analog depth scales this linearly — half pull " +
                 "accelerates at half rate, so depth controls how HARD you push, and the ceiling " +
                 "controls where you end up. Independent of coastDragPerSecond: the two never " +
                 "apply on the same frame (drag is release-only), so how the two compare is a " +
                 "feel choice, not a tug of war. 90 until 2026-12-29.")]
        [SerializeField, Min(0f)] float accelerationPerSecond = 120f;

        [Tooltip("TIME: multiplier on accelerationPerSecond, x1 at rest -> x2 at Time 10 (floor x0.5). A Time-heavy " +
                 "Scarab punches up to its ceiling in half the time - the throttle's tempo, beside the ceiling Time " +
                 "already raises (ThrottleScalerMultiplier). 2026-11-18, the element-placeholder pass.")]
        [SerializeField] ElementalFloat accelerationScale = ElementalFloat.Multiplier(1f, 2f, Element.Time, 0.5f);

        [Tooltip("Speed shed per second when the trigger is released (world units/s²). The Scarab " +
                 "has no brake — releasing the throttle IS the brake, so this is deliberately " +
                 "strong: at 120 a full-speed vessel is stopped in about 1.8 seconds. " +
                 "Linear rather than proportional so it actually reaches zero instead of " +
                 "asymptotically crawling. Speed never decays below MinimumSpeed (authored 0 on " +
                 "the Scarab, so releasing brings you to a genuine stop).")]
        [SerializeField, Min(0f)] float coastDragPerSecond = 120f;

        [Tooltip("The throttle ceiling at element level 0. The EFFECTIVE ceiling is this × " +
                 "ThrottleScalerMultiplier.EvaluateLive — author that ElementalFloat on the " +
                 "prefab as the TIME element, 0.95 → 1 since the Regatta retune of 2026-11-18, was 1 → 1.5 (SCARAB.md §7: Time = top speed of the " +
                 "throttle ramp; the map's generic Time multiplier stays pinned to 1), so the " +
                 "shipped band is 205 → 216. NOTE this initializer IS the authored value: the " +
                 "Scarab prefab's transformer block was last written by Unity before these " +
                 "fields existed, so it carries no override for any of them (SCARAB.md §13). " +
                 "At accelerationPerSecond 120 the ramp to 216 is 1.8s, and coastDragPerSecond " +
                 "120 brings it back down in 1.8s.")]
        [SerializeField, Min(0f)] float baseTopSpeed = 216f;

        [Header("Snap Dash (TIME 5)")]
        [Tooltip("Two throttle-trigger presses inside this window fire the dash (seconds).")]
        [SerializeField, Min(0.05f)] float doubleTapWindowSeconds = 0.3f;
        [Tooltip("Peak dash speed injected along the current course via ModifyVelocity " +
                 "(world u/s). 500 since 2026-10-29 (Garrett: five times the old 100). The " +
                 "dash raises the displacement channel's ceiling to this for its own life, so " +
                 "the shared 100 clamp does not cut it back.")]
        [SerializeField, Min(0f)] float dashSpeed = 500f;
        [SerializeField, Min(0.05f)] float dashDurationSeconds = 0.4f;
        [Tooltip("Seconds after a Snap Dash before the next one fires (2026-10-29: 5). A tap " +
                 "inside it is just more throttle.")]
        [SerializeField, Min(0f)] float snapDashCooldownSeconds = 5f;

        [Header("Tumble (SCARAB.md §3.12)")]
        [Tooltip("RT rolls forward, LT rolls backward: every number of it, and the switch back to the throttle flight. " +
                 "Empty = the throttle flight.")]
        [SerializeField] ScarabTumbleConfigSO tumbleConfig;

        float _lastSnapDashTime = float.NegativeInfinity;

        /// <summary>True when the Snap Dash can fire (off its cooldown).</summary>
        public bool SnapDashReady => SnapDashOffCooldown(Time.time, _lastSnapDashTime, snapDashCooldownSeconds);

        /// <summary>Pure cooldown test, pinned by a test.</summary>
        public static bool SnapDashOffCooldown(float now, float lastDash, float cooldown)
            => now - lastDash >= cooldown;

        bool _triggerHeld;
        float _lastTapTime = float.NegativeInfinity;

        /// <summary>This frame's throttle depth, sampled in <see cref="ComputeNoseAcceleration"/>
        /// and re-read in <see cref="ShapeSpeed"/>. The base model calls those two in that order
        /// within one MoveShip, so the value is always fresh — sampling the input twice would
        /// risk reading a different frame's trigger between them.</summary>
        float _throttle01;

        /// <summary>This frame's trigger depth, 0..1 (what the Throttle card's wake shows).</summary>
        public float Throttle01 => _throttle01;

        // ------------------- The Tumble -------------------
        readonly ScarabTumble _tumble = new();
        readonly ScarabTumblePilot _tumblePilot = new();
        AIPilot _aiPilot;
        bool _aiTriggersWritten;
        bool _aiDriftHeld;

        public ScarabTumbleConfigSO TumbleConfig => tumbleConfig;

        /// <summary>The rolls of the machine that flies this hull. Everywhere else the transformer is switched off and
        /// <see cref="ScarabTumbleVisual"/> replays its own from the replicated triggers.</summary>
        public ScarabTumble Tumble => _tumble;

        /// <summary>The triggers are rolls right now.</summary>
        public bool Tumbles => tumbleConfig && tumbleConfig.Style != ScarabFlightStyle.UnityToday;

        /// <summary>The released-throttle drag, which the plain tumble keeps.</summary>
        public float CoastDragPerSecond => coastDragPerSecond;

        /// <summary>The Tumble flies backward past a standstill, so the jets may turn round (VesselJet).</summary>
        public override bool CanReverse => Tumbles;

        /// <summary>A committed juke counts as a landing (ScarabJukeController).</summary>
        public void NoteCommittedJuke() => _tumble.NoteCommittedJuke();

        /// <summary>A danger prism bit this hull: the chain is gone (VesselElementalDebuffByDangerPrismEffectSO).</summary>
        public override void OnDangerContact() => _tumble.BreakChain();

        public override void ResetTransformer()
        {
            base.ResetTransformer();
            _tumble.Reset();
            LetGoOfAutopilotTriggers();
        }

        void OnDisable() => LetGoOfAutopilotTriggers();

        /// <summary>The two trigger depths a tumble reads from a pilot's replicated input, on any machine. A phone has no
        /// analog triggers: its set-and-hold slider is RT and its Drift button is LT, which only the flying machine
        /// knows (<paramref name="touchDrift01"/>).</summary>
        public static void PilotTriggers(IInputStatus input, bool isAI, float touchDrift01, out float rt, out float lt)
        {
            rt = lt = 0f;
            if (input == null) return;
            if (!isAI && ThrottleIsSetAndHold(input))
            {
                rt = Mathf.Clamp01(input.Throttle);
                lt = Mathf.Clamp01(touchDrift01);
                return;
            }
            rt = Mathf.Clamp01(input.RightTriggerAnalog);
            lt = Mathf.Clamp01(input.LeftTriggerAnalog);
        }

        protected override void RotateShip()
        {
            // A half roll owns the hull's heading until it lands (StepOwnVelocity turns it).
            if (Tumbles && _tumble.Flipping) return;
            base.RotateShip();
        }

        /// <summary>During a back roll the nose keeps up with the stick: that is where a pilot aims the launch.</summary>
        protected override float NoseFollowFraction(Quaternion target, float dt)
        {
            float follow = base.NoseFollowFraction(target, dt);
            if (!Tumbles || _tumble.Style != ScarabFlightStyle.TumbleFull || _tumble.RollDirection >= 0
                || follow >= 1f || dt <= 0f) return follow;
            float rate = -Mathf.Log(1f - follow) / dt;
            float back = Mathf.Lerp(rate, _tumble.K.BackNose, _back01);
            return Mathf.Max(follow, 1f - Mathf.Exp(-back * dt));
        }

        float _back01;   // this frame's LT depth, sampled in StepOwnVelocity

        protected override bool StepOwnVelocity(ref Vector3 velocity, float dt)
        {
            if (!Tumbles)
            {
                _tumble.SetStyle(ScarabFlightStyle.UnityToday);
                if (_aiTriggersWritten) LetGoOfAutopilotTriggers();
                return false;
            }

            _tumble.SetStyle(tumbleConfig.Style);
            _tumble.K = tumbleConfig.Tuning(coastDragPerSecond);

            float rt, lt;
            if (VesselStatus.AutoPilotEnabled) DecideAutopilotTriggers(dt, out rt, out lt);
            else
            {
                if (_aiTriggersWritten) LetGoOfAutopilotTriggers();
                PilotTriggers(InputStatus, isAI: false, DriftBlend01(), out rt, out lt);
            }
            _throttle01 = rt;
            _back01 = lt;

            // The shipped drift's looser grip rides inside the full tumble's back roll; the plain rolls keep the course.
            float yaw = _tumble.Step(ref velocity, transform.forward, transform.up, rt, lt,
                Mathf.Max(0f, accelerationScale.EvaluateLive(VesselStatus)),
                ThrottleCeiling(), tumbleConfig.Style == ScarabFlightStyle.TumbleFull ? NoseConvergence(dt) : 1f, dt);
            if (yaw != 0f)
            {
                var turn = Quaternion.AngleAxis(yaw, Vector3.up);
                transform.rotation *= turn;
                accumulatedRotation *= turn;
            }

            // TIME 5 under the full tumble: a full wind lets go as the Snap Dash too, along the nose.
            if (_tumble.FullWindLaunch && VesselStatus.ElementalAbilityHandler?.IsUpgradeActive(Element.Time) == true)
                FireSnapDash(transform.forward);
            return true;
        }

        /// <summary>The autopilot's triggers. Written to the input channel too, exactly as a pad writes them, so every
        /// other machine sees an AI Scarab roll. LT presses the same drift control a person's trigger does.</summary>
        void DecideAutopilotTriggers(float dt, out float rt, out float lt)
        {
            if (!_aiTriggersWritten)
            {
                _aiTriggersWritten = true;
                _tumblePilot.Reset((uint)(VesselStatus.PlayerName ?? string.Empty).GetHashCode());
            }
            if (!_aiPilot) TryGetComponent(out _aiPilot);
            Vector3 to = _aiPilot ? _aiPilot.ObjectivePosition - transform.position : transform.forward;
            float angle = to.sqrMagnitude > 1f ? Vector3.Angle(transform.forward, to) : 0f;
            _tumblePilot.Decide(_tumble, angle, speed, ScarabTumblePilot.LandingSpread(AINoseFollowPerSecond), dt,
                                out rt, out lt);
            HoldAutopilotDrift(_tumblePilot.Braking);
            if (InputStatus == null) return;
            InputStatus.RightTriggerAnalog = rt;
            InputStatus.LeftTriggerAnalog = lt;
        }

        void HoldAutopilotDrift(bool held)
        {
            if (held == _aiDriftHeld || Vessel == null) return;
            _aiDriftHeld = held;
            if (held) Vessel.PerformShipControllerActions(InputEvents.LeftStickAction);
            else Vessel.StopShipControllerActions(InputEvents.LeftStickAction);
        }

        void LetGoOfAutopilotTriggers()
        {
            HoldAutopilotDrift(false);
            if (!_aiTriggersWritten) return;
            _aiTriggersWritten = false;
            if (InputStatus == null) return;
            InputStatus.RightTriggerAnalog = 0f;
            InputStatus.LeftTriggerAnalog = 0f;
        }

        public override void Initialize(IVessel vessel)
        {
            base.Initialize(vessel);
            Vessel.VesselStatus.IsSingleStickControls = true;
        }

        // ------------------- Single-stick steering (left stick only) -------------------
        // The SingleStickVesselTransformer pattern, minus its Course write: pitch/yaw carry
        // TurnScalar (the restricted-stance multiplier), roll is the bank into the turn and
        // deliberately does not.
        protected override void Pitch()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.y * (speed * RotationThrottleScaler + PitchScaler) * TurnScalar * Time.deltaTime,
                transform.right) * accumulatedRotation;
        }

        protected override void Yaw()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + YawScaler) * TurnScalar * Time.deltaTime,
                transform.up) * accumulatedRotation;
        }

        protected override void Roll()
        {
            if (InputStatus == null || BankIntoTurnSuppressed) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + RollScaler) * RollScalar * Time.deltaTime,
                transform.forward) * accumulatedRotation;
        }

        // ------------------- The integrator -------------------
        /// <summary>Live throttle 0..1: the right trigger's analog depth (the keyboard strategy
        /// writes RightTriggerAnalog binary from RShift, so desktop works unchanged), or on a phone
        /// the set-and-hold slider (<see cref="PilotThrottle01"/>). Autopilot reads as fully held —
        /// AIPilot produces no trigger input.</summary>
        float ReadThrottle01()
        {
            if (VesselStatus != null && VesselStatus.AutoPilotEnabled) return 1f;
            return PilotThrottle01(InputStatus);
        }

        /// <summary>
        /// A human pilot's throttle 0..1, by the device they fly with. A phone has no analog trigger
        /// (touch writes <c>RightTriggerAnalog</c> 0), so on <see cref="InputDeviceType.Touch"/> the
        /// throttle is <c>InputStatus.Throttle</c>, which the phone HUD's set-and-hold slider writes
        /// (Garrett, 2026-10-21: "scarab can have a throttle appear on mobile as a slider that is
        /// set"; SCARAB.md §3.11). Every other device keeps the right trigger's depth. Both values
        /// and the device are owner-write NetworkVariables, so every peer reads the same throttle.
        /// Shared with <c>ScarabAnimation</c> so the wing cases sweep off the throttle the hull flies on.
        /// </summary>
        public static float PilotThrottle01(IInputStatus input)
        {
            if (input == null) return 0f;
            return Mathf.Clamp01(input.ActiveInputDevice == InputDeviceType.Touch
                ? input.Throttle
                : input.RightTriggerAnalog);
        }

        /// <summary>True when the pilot's throttle is SET rather than held (the phone slider): it stays
        /// where it was left with no finger on the glass, so an idle frame is not a released throttle.</summary>
        public static bool ThrottleIsSetAndHold(IInputStatus input)
            => input != null && input.ActiveInputDevice == InputDeviceType.Touch;

        /// <summary>The Time-scaled throttle ceiling. ThrottleScalerMultiplier is the base
        /// class's existing ElementalFloat (dormant fleet-wide until now) — authored on the
        /// Scarab prefab as element Time, 0.95 → 1 (205 → 216 u/s; 1 → 1.5 until 2026-11-18).</summary>
        float ThrottleCeiling()
            => baseTopSpeed * ThrottleScalerMultiplier.EvaluateLive(VesselStatus);

        /// <summary>The LIVE top speed, Time scaling included — what anything normalizing
        /// against "how fast can this vessel go right now" must read (ScarabAnimation's leg
        /// tuck: normalized against the authored base, a Time-10 Scarab rides pinned 'tucked'
        /// from two-thirds throttle up and the fleet's best throttle read carries nothing).</summary>
        public float CurrentTopSpeed => Tumbles ? ThrottleCeiling() * _tumble.TopSpeedScale : ThrottleCeiling();

        /// <summary>Double-tap detector for the TIME-5 dash. A rising edge is the analog value
        /// crossing the same deadzone the input strategy uses for its own trigger edges; two
        /// rising edges inside the window fire the dash. The upgrade gate is read at the moment
        /// of the second tap (per-use snapshot), never cached.
        /// On a phone the dash is a flick on the slider instead (<see cref="TryTouchSnapDash"/>), so the
        /// slider's own value never counts as taps here: a flick raises and restores it, and two flicks
        /// would otherwise fire the dash twice (SCARAB.md §3.11).</summary>
        void DetectSnapDash(float throttle01)
        {
            bool held = throttle01 > TriggerDeadzone;
            bool risingEdge = held && !_triggerHeld;
            _triggerHeld = held;
            if (!risingEdge || ThrottleIsSetAndHold(InputStatus)) return;

            // Autopilot holds the trigger permanently — no edges, no dash. (Defensive: held
            // stays true under AI, so risingEdge can never fire there anyway.)
            float now = Time.time;
            bool withinWindow = now - _lastTapTime <= doubleTapWindowSeconds;
            _lastTapTime = now;
            if (!withinWindow) return;

            _lastTapTime = float.NegativeInfinity; // consume — a triple tap is not two dashes

            if (VesselStatus == null) return;
            if (!VesselStatus.ElementalAbilityHandler.IsUpgradeActive(Element.Time)) return;

            FireSnapDash(CourseOrNose());
        }

        /// <summary>
        /// The Snap Dash for a pilot with no trigger to double-tap: an autopilot reads as holding the
        /// throttle permanently (<see cref="ReadThrottle01"/>), so it can never produce the two
        /// rising edges the human gesture is. Same TIME-5 gate, read at the moment of use, and the
        /// same impulse; pacing is the caller's (<c>SnapDashAIPolicySO</c>). Refused for a vessel
        /// that is not on autopilot, so it can never fire on top of a human's own double-tap.
        /// Returns whether the dash fired.
        /// </summary>
        public bool TryAutopilotSnapDash()
        {
            if (VesselStatus == null || !VesselStatus.AutoPilotEnabled) return false;
            if (Tumbles) return false;   // the tumble's dash is a full wind's launch, for an AI as for a person
            if (VesselStatus.ElementalAbilityHandler?.IsUpgradeActive(Element.Time) != true) return false;

            return FireSnapDash(CourseOrNose());
        }

        /// <summary>
        /// The Snap Dash on a phone: a quick upward FLICK of the right thumb on the throttle slider
        /// (Garrett, 2026-10-21: "why can't the scarab just record a swipe with the right thumb for the
        /// snap dash?"). The pad's dash is a double-tap of the throttle; on a phone the throttle is the
        /// set-and-hold slider, so a flick ON it is the same gesture's twin, and it cannot be confused
        /// with the juke: a touch that starts on the slider is the slider's (FlightTouchClaims), never the
        /// right stick the juke reads. Same TIME-5 gate, read at the moment of use, and the same impulse.
        /// Only for this machine's human on touch, which is the only place the slider exists.
        /// </summary>
        public bool TryTouchSnapDash()
        {
            if (VesselStatus == null || VesselStatus.AutoPilotEnabled) return false;
            if (!ThrottleIsSetAndHold(InputStatus)) return false;
            if (Tumbles) { _tumble.Tap(); return true; }   // a flick is a tap: it links a landing and lets go of a wind
            if (VesselStatus.ElementalAbilityHandler?.IsUpgradeActive(Element.Time) != true) return false;

            return FireSnapDash(CourseOrNose());
        }

        Vector3 CourseOrNose() => VesselStatus.Course.sqrMagnitude > 1e-4f ? VesselStatus.Course : transform.forward;

        /// <summary>Fires the dash unless it is recharging; returns whether it fired.</summary>
        bool FireSnapDash(Vector3 along)
        {
            if (!SnapDashReady) return false;
            _lastSnapDashTime = Time.time;

            ModifyVelocity(along.normalized * dashSpeed, dashDurationSeconds, false, dashSpeed);
            return true;
        }

        // The Scarab's speed is state, not a tracked target, so there is no meaningful "target"
        // to report — the current speed IS it. Nothing on this vessel's path consumes it (both
        // base methods that would are overridden below); it exists so the base contract has a
        // sane answer rather than a lie.
        protected override float ComputeThrottleTarget() => speed;

        /// <summary>Thrust is the trigger's depth, full stop — no target tracking, and no drift
        /// exception: the Scarab's throttle is deliberately LIVE while drifting, because "aim out
        /// of the slide and squeeze" is the vessel's whole handling identity. (The base's
        /// DriftThrottlePolicy is therefore not consulted here.) Also the once-per-frame home for
        /// the Snap Dash edge detector, which needs the same throttle sample.</summary>
        protected override float ComputeNoseAcceleration(float dt)
        {
            _throttle01 = ReadThrottle01();
            DetectSnapDash(_throttle01);
            return _throttle01 * accelerationPerSecond * Mathf.Max(0f, accelerationScale.EvaluateLive(VesselStatus)) * dt;
        }

        /// <summary>
        /// Replaces the base drift-overshoot ceiling entirely: the Scarab already has a hard
        /// speed ceiling of its own, so a second bound keyed off a throttle target it does not
        /// have would be meaningless.
        ///
        /// COAST IS RELEASE-ONLY. Holding the throttle must never be fought by the brake: the drag
        /// is as strong as the engine at Time 0 (and was stronger until 2026-12-29), so applying it
        /// unconditionally made net acceleration NEGATIVE at full throttle and the vessel
        /// decelerated to a standstill while the trigger was buried —
        /// movement was only possible by tapping. Gating on the same deadzone the input strategy
        /// uses makes that whole class of bug impossible by construction rather than a balance to
        /// maintain between two numbers.
        /// </summary>
        protected override float ShapeSpeed(float speedNow, float speedBeforeThrust, float dt)
        {
            if (_throttle01 <= TriggerDeadzone)
                speedNow = Mathf.Max(speedNow - coastDragPerSecond * dt, 0f);
            return Mathf.Clamp(speedNow, MinimumSpeed, ThrottleCeiling());
        }
    }
}
