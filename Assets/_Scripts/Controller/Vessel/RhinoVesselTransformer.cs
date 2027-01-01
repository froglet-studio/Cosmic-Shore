using CosmicShore.Data;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's flight since the 2026-12-14 rework (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c>): a
    /// ONE-MOUSE flier like the Sparrow with a SET-AND-HOLD THROTTLE the pilot can see, and the freight train as the hull
    /// itself rather than its Time ability (Garrett: "that is all still true but we are doing a big rhino rework that will
    /// absorb this into the vessel not tie it to time").
    ///
    /// <para><b>Steering</b> is the Stoat's: the left stick (or the mouse, <c>SingleStickMouseInputStrategy</c>) pitches,
    /// yaws and banks into the turn, on the base class's VECTOR model, so the inertial grip and the oversteer slide stay
    /// (<see cref="RhinoSlingshot"/> flings out of a slide at every level now). It is not a
    /// <see cref="SingleStickVesselTransformer"/> because that class replaces <c>MoveShip</c> with scalar flight and would
    /// drop the inertia.</para>
    ///
    /// <para><b>The throttle</b> is a value 0..1 that stays where it was set (<see cref="Throttle01"/>). The owner's human
    /// moves it: on a pad RT raises it and LT lowers it at <see cref="throttleRate"/> per second of full pull; on the
    /// one-mouse scheme each wheel notch moves its target by <see cref="wheelStep"/>; on a phone (and with a cursor on the
    /// HUD bar) the bar sets the target (<c>InputStatus.Throttle</c>, the Scarab's slider channel), and the throttle moves
    /// to it at the same rate. An AI or the autopilot holds full throttle, unless a mode's AI sets one on that same
    /// channel (<see cref="RhinoThrottleMath.AISet"/>; Bullrush's hunters do, BULLRUSH.md). The speed target is throttle x
    /// <see cref="topSpeed"/>, reached at a constant <see cref="climbRate"/> and left at <see cref="bleedRate"/>: the
    /// freight train still takes its time.</para>
    ///
    /// <para><b>Rush</b> (the Time ability, <see cref="RhinoRushExecutor"/>) is a short eased burst on top of the target,
    /// <see cref="BeginRush"/>.</para>
    /// </summary>
    public class RhinoVesselTransformer : VesselTransformer, ITopSpeedSource, ITrailSlowingSource
    {
        [Header("Rhino: freight train (base, every level)")]
        [Tooltip("Top speed at full throttle, u/s (the Momentum card's 1400, now the hull's own).")]
        [SerializeField, Min(1f)] float topSpeed = 1400f;

        [Tooltip("How fast the hull climbs toward a higher throttle target, u/s per second (Momentum's rest climb, now " +
                 "fixed: Time scales Rush instead).")]
        [SerializeField, Min(1f)] float climbRate = 110f;

        [Tooltip("How fast the hull sheds speed toward a lower throttle target, u/s per second (Momentum's bleed).")]
        [SerializeField, Min(1f)] float bleedRate = 90f;

        [Header("Rhino: set-and-hold throttle")]
        [Tooltip("How far a full trigger pull moves the throttle per second, and how fast the throttle moves to a target " +
                 "set on the bar or the wheel. 0.8 = empty to full in 1.25 s.")]
        [SerializeField, Range(0.05f, 5f)] float throttleRate = 0.8f;

        [Tooltip("How far one mouse-wheel notch moves the throttle's target (ten notches end to end).")]
        [SerializeField, Range(0.01f, 0.5f)] float wheelStep = 0.1f;

        [Tooltip("The throttle the hull spawns with.")]
        [SerializeField, Range(0f, 1f)] float startThrottle = 0.5f;

        float _throttle;
        float _throttleTarget;
        bool _barDriven;
        int _heldDirection;

        // Rush: an eased burst on top of the throttle target (RhinoRushExecutor starts it).
        float _rushKick;
        float _rushSeconds;
        float _rushAge = -1f;

        // Braker Maker reads whether the hull is slowing (VesselPrismController) - measured on every machine from its own
        // tracked speed, so a replica slows where the owner did.
        float _lastSpeed;
        float _slowing01;

        /// <summary>The set throttle, 0..1.</summary>
        public float Throttle01 => _throttle;

        /// <summary>Where the throttle is heading, 0..1 (the bar's marker).</summary>
        public float ThrottleTarget01 => _throttleTarget;

        /// <summary>The hull's live speed as a share of top speed, 0..1 (the bar's fill).</summary>
        public float Speed01 => Mathf.Clamp01(speed / Mathf.Max(1f, topSpeed));

        /// <summary>Top speed, u/s: the yardstick the Slingshot's fling and the HUD measure against.</summary>
        public float TopSpeed => topSpeed;

        /// <summary>True for the length of a Rush (the burst), not its grace.</summary>
        public bool IsRushing => _rushAge >= 0f && _rushAge < _rushSeconds;

        /// <summary>How hard the hull is slowing this frame, 0 (holding or climbing) to 1 (shedding at the full bleed).
        /// Braker Maker (Mass) grows the trail by it.</summary>
        public float Slowing01 => _slowing01;

        public override void Initialize(IVessel vessel)
        {
            base.Initialize(vessel);
            Vessel.VesselStatus.IsSingleStickControls = true;
        }

        public override void ResetTransformer()
        {
            base.ResetTransformer();
            _throttle = _throttleTarget = Mathf.Clamp01(startThrottle);
            _barDriven = false;
            _heldDirection = 0;
            _rushAge = -1f;
            _slowing01 = 0f;
            _lastSpeed = speed;
        }

        /// <summary>Set the throttle's target from the HUD bar (a tap or drag with a cursor or a finger).</summary>
        public void SetThrottleTarget(float target01)
        {
            _throttleTarget = Mathf.Clamp01(target01);
            _barDriven = true;
            if (InputStatus != null) InputStatus.Throttle = _throttleTarget;
        }

        /// <summary>Hold the throttle moving (-1 down, +1 up, 0 stop) from a held button: the Mass card's LT input on a
        /// phone, the right mouse button or Left Shift on the one-mouse scheme (<see cref="RhinoThrottleActionSO"/>). A pad
        /// reads its triggers' analog travel instead.</summary>
        public void HoldThrottle(int direction) => _heldDirection = direction > 0 ? 1 : direction < 0 ? -1 : 0;

        /// <summary>Start a Rush: <paramref name="kick"/> u/s on top of the throttle target, eased out over
        /// <paramref name="seconds"/>.</summary>
        public void BeginRush(float kick, float seconds)
        {
            _rushKick = Mathf.Max(0f, kick);
            _rushSeconds = Mathf.Max(0.05f, seconds);
            _rushAge = 0f;
        }

        protected override void Update()
        {
            float dt = Time.deltaTime;
            UpdateThrottle(dt);
            if (_rushAge >= 0f)
            {
                _rushAge += dt;
                if (_rushAge >= _rushSeconds) _rushAge = -1f;
            }
            base.Update();
            float fell = Mathf.Max(0f, _lastSpeed - speed);
            _slowing01 = dt > 0f ? Mathf.Clamp01(fell / (bleedRate * dt)) : 0f;
            _lastSpeed = speed;
        }

        void UpdateThrottle(float dt)
        {
            if (VesselStatus == null) return;
            var player = VesselStatus.Player;
            if (InputStatus == null || VesselStatus.AutoPilotEnabled || player == null || player.IsInitializedAsAI)
            {
                // An AI that has set a throttle on the replicated channel (the one a phone's slider writes) flies it, at
                // the rate a person's throttle moves. Every peer reads the same channel, so a replica follows its owner.
                if (InputStatus != null && player is { IsInitializedAsAI: true } &&
                    RhinoThrottleMath.AIHasSet(InputStatus.Throttle))
                {
                    _throttleTarget = Mathf.Clamp01(InputStatus.Throttle);
                    _throttle = Mathf.MoveTowards(_throttle, _throttleTarget, throttleRate * dt);
                    return;
                }
                // An AI that sets none, or the autopilot: full throttle (the freight train flat out), unless the mode works
                // its throttle for it (AIPilot.SetThrottleProvider): then at a pilot's own rate.
                float asked = TryGetComponent(out AIPilot pilot) ? pilot.ModeThrottle : -1f;
                _throttleTarget = asked >= 0f ? Mathf.Clamp01(asked) : 1f;
                _throttle = asked >= 0f ? Mathf.MoveTowards(_throttle, _throttleTarget, throttleRate * dt) : 1f;
                return;
            }
            if (!player.IsLocalPilot)
            {
                // Another peer's human: follow the target its owner publishes on the replicated throttle channel.
                _throttleTarget = Mathf.Clamp01(InputStatus.Throttle);
                _throttle = Mathf.MoveTowards(_throttle, _throttleTarget, throttleRate * dt);
                return;
            }

            switch (InputStatus.ActiveInputDevice)
            {
                case InputDeviceType.Gamepad:
                {
                    float pull = InputStatus.RightTriggerAnalog - InputStatus.LeftTriggerAnalog;
                    if (Mathf.Abs(pull) > 0.02f)
                    {
                        _barDriven = false;
                        _throttle = RhinoThrottleMath.Hold(_throttle, pull, throttleRate, dt);
                        _throttleTarget = _throttle;
                        InputStatus.Throttle = _throttleTarget;
                        return;
                    }
                    break;
                }
                case InputDeviceType.Touch:
                    _throttleTarget = Mathf.Clamp01(InputStatus.Throttle);
                    break;
                default:
                {
                    var mouse = Mouse.current;
                    float notches = mouse != null ? RhinoThrottleMath.WheelNotches(mouse.scroll.ReadValue().y) : 0f;
                    if (notches != 0f)
                    {
                        _barDriven = false;
                        _throttleTarget = Mathf.Clamp01(_throttleTarget + notches * wheelStep);
                    }
                    break;
                }
            }
            if (_heldDirection != 0)
                _throttleTarget = Mathf.Clamp01(_throttleTarget + _heldDirection * throttleRate * dt);
            _throttle = Mathf.MoveTowards(_throttle, _throttleTarget, throttleRate * dt);
            // Publish the target on the replicated channel (the phone slider already writes it), so every peer flies it.
            InputStatus.Throttle = _throttleTarget;
        }

        protected override float ThrottleAxis => _throttle;

        protected override float ComputeThrottleTarget()
            => _throttle * topSpeed + RhinoThrottleMath.RushBoost(_rushKick, _rushAge, _rushSeconds) + MinimumSpeed;

        protected override float ComputeNoseAcceleration(float dt)
        {
            float target = ComputeThrottleTarget();
            // The freight train: a constant climb toward a higher target and a constant bleed toward a lower one. A
            // Rush (and the eased return from it) tracks fast enough to be a burst rather than a ramp.
            float rate = speed < target ? climbRate : bleedRate;
            if (_rushAge >= 0f) rate = Mathf.Max(rate, _rushKick / Mathf.Max(0.05f, _rushSeconds * 0.25f));
            SetSpeedTrackingRate(rate);
            return base.ComputeNoseAcceleration(dt);
        }

        protected override void Pitch()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.y * (speed * RotationThrottleScaler + PitchScaler) * TurnScalar * FlightDeltaTime,
                transform.right) * accumulatedRotation;
        }

        protected override void Yaw()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + YawScaler) * TurnScalar * FlightDeltaTime,
                transform.up) * accumulatedRotation;
        }

        // The bank into the turn, from the same stick's x (the cone gives the Rhino no reason to roll on its own).
        protected override void Roll()
        {
            if (InputStatus == null || BankIntoTurnSuppressed) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + RollScaler) * RollScalar * FlightDeltaTime,
                transform.forward) * accumulatedRotation;
        }
    }

    /// <summary>The Rhino's throttle and Rush arithmetic, pure so <c>RhinoThrottleTests</c> can hold it.</summary>
    public static class RhinoThrottleMath
    {
        /// <summary>The least throttle an AI can set, so a set throttle never reads as "none set".</summary>
        public const float AIThrottleFloor = 0.01f;

        /// <summary>The value an AI writes on <c>InputStatus.Throttle</c> to hand the throttle back (full throttle).</summary>
        public const float AIThrottleUnset = 0f;

        /// <summary>True when an AI has set a throttle on the replicated channel. The channel rests at 0 on an AI seat
        /// (nothing else writes it there), and 0 is "none set": the hull then flies flat out, as it always has.</summary>
        public static bool AIHasSet(float channel) => channel > 0f;

        /// <summary>What an AI writes on the channel to fly at <paramref name="throttle01"/>: never below
        /// <see cref="AIThrottleFloor"/>, so it cannot be read as unset.</summary>
        public static float AISet(float throttle01) => Mathf.Clamp(throttle01, AIThrottleFloor, 1f);

        /// <summary>A held pull (-1..1, RT minus LT) moves the throttle at <paramref name="rate"/> per second.</summary>
        public static float Hold(float throttle, float pull, float rate, float dt)
            => Mathf.Clamp01(throttle + Mathf.Clamp(pull, -1f, 1f) * Mathf.Max(0f, rate) * Mathf.Max(0f, dt));

        /// <summary>Mouse-wheel delta to notches (Windows reports 120 per notch, others 1).</summary>
        public static float WheelNotches(float raw)
        {
            if (raw == 0f) return 0f;
            return Mathf.Abs(raw) >= 10f ? raw / 120f : Mathf.Sign(raw);
        }

        /// <summary>The Rush's burst on top of the throttle target: the whole kick at the start, eased out (a half
        /// cosine) to nothing at <paramref name="seconds"/>. 0 outside a rush (<paramref name="age"/> below 0).</summary>
        public static float RushBoost(float kick, float age, float seconds)
        {
            if (age < 0f || seconds <= 0f || age >= seconds || kick <= 0f) return 0f;
            return kick * 0.5f * (1f + Mathf.Cos(Mathf.PI * age / seconds));
        }

        /// <summary>How much a Rush adds: <paramref name="share"/> of the speed, never less than
        /// <paramref name="floor"/>.</summary>
        public static float RushKick(float speed, float floor, float share)
            => Mathf.Max(Mathf.Max(0f, floor), Mathf.Max(0f, speed) * Mathf.Max(0f, share));
    }
}
