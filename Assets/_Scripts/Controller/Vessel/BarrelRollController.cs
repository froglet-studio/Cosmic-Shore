using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Sparrow's barrel roll: a VESSEL DYNAMIC on the RIGHT stick (Shombith, 2026-11-24, moved off
    /// the boost button). No element and no level-5 upgrade touch it - it is how the Sparrow flies, so the
    /// Time scaling it briefly carried (rollTimeScale, 2026-11-18) is gone and the Fleet Codex lists it as
    /// a vessel dynamic with no element.
    ///
    /// Push the right stick past <see cref="engageThreshold"/> in ANY direction and the Sparrow rolls that
    /// way: the stick's direction is the sideways nudge, its horizontal half picks the spin (right half
    /// clockwise, left half counterclockwise). HOLD the stick and it keeps rolling as ONE continuous spin
    /// (Shombith, 2026-11-28): it spins up, holds full speed while the stick is pushed, and on release slows to
    /// land exactly on the next whole turn; the slide follows the stick's direction every frame. The
    /// Sparrow steers on the LEFT stick only (SingleStickVesselTransformer), so the right stick collides with
    /// nothing - the Scarab's juke (ScarabJukeController) uses its own right stick the same way.
    /// Keyboard: P ; L ' (the right stick of every keyboard strategy, the one-thumb mouse strategy included).
    /// Phone: press and HOLD the Barrel Roll card (Shombith, 2026-11-28); the steering thumb aims it (SetCardHeld).
    ///
    /// It works IDENTICALLY in the stationary/turret stance. The stance stops travel —
    /// VesselTransformer skips throttle and course travel while IsTranslationRestricted — but
    /// the roll still strafes: its ModifyVelocity displacement
    /// opts out of the restriction (ShipVelocityModifier.ignoresTranslationRestriction), making
    /// it the stopped Sparrow's dodge. The stance itself is unchanged by rolling.
    /// Clockwise on the right half of the stick circle, counterclockwise on the left —
    /// animating the model about its
    /// forward axis while a ModifyVelocity displacement orthogonal to travel (direction picked
    /// by the right stick) carries the vessel sideways. The trail becomes disjointed from
    /// facing, so for the roll duration blockRotation is overridden with the ACTUAL travel
    /// direction (Course + velocityShift): the spawn loop lays travel-aligned bridging prisms,
    /// and remote peers get the same orientation through the owner-written n_BlockRotation.
    ///
    /// The 360° spin lives on the visual child only — the camera reads the root's
    /// rotation/up, Course stays untouched, and a 360° root roll cannot be expressed through
    /// the accumulatedRotation slerp target. A very small REAL root roll (rootRollDegrees,
    /// same handedness as the animation) IS applied through VesselTransformer.ApplyRotation:
    /// it rotates the vessel's UP about its own forward/z axis, which is exactly what the
    /// two-stick Roll() does with a little YDiff, and — because the camera reads the root's
    /// up — it is the horizon tilt the pilot actually feels during the spin. It advances with
    /// the spin itself, rootRollDegrees per whole turn, so it eases in and out WITH the spin.
    ///
    /// For the roll's duration the ability OWNS THE ROLL AXIS
    /// (VesselTransformer.BankIntoTurnSuppressed). That is not decoration: the bank-into-turn
    /// and this roll are the same rotation about the same axis, so they add. When the left stick
    /// fired the roll, the trigger WAS peak bank pointing the other way: 15° of authored roll
    /// landed under ~20-25° of opposing bank and the pilot saw the horizon tilt the WRONG way. On
    /// the right stick a hard left-stick turn while rolling still banks, so the suppression stays.
    /// Pitch and yaw are untouched, so the vessel still turns exactly as hard while it rolls.
    ///
    /// Owner-driven: the right stick is a NetworkVariable every peer can read
    /// (InputStatus.n_rNorm), so the trigger is gated on IPlayer.IsLocalPilot exactly as the
    /// Scarab's juke is; the displacement replicates via the owner-authoritative NetworkTransform. Autopilot/AI
    /// vessels never produce stick input, so the roll is inert for AI (trigger synthesis
    /// is tracked in Docs/ElementalAbilitySystem/BACKLOG.md Phase 2.5).
    /// </summary>
    public class BarrelRollController : MonoBehaviour
    {
        // The Barrel Roll card is held (the phone roll, SetCardHeld).
        bool _cardHeld;

        [Header("Trigger")]
        [Tooltip("Right-stick radial magnitude that starts a roll, in any direction. Uses the " +
                 "normalized (radially clamped) stick vector, never the eased one - the per-axis " +
                 "ease makes diagonal magnitudes direction-dependent. Sits well above the input " +
                 "strategies' own deadzone so a resting stick never rolls.")]
        [SerializeField, Range(0.1f, 1f)] float engageThreshold = 0.6f;
        [Tooltip("Flip the CW/CCW mapping if the roll direction reads backwards in playtest.")]
        [SerializeField] bool invertRollDirection;

        [Header("Roll")]
        [Tooltip("Seconds for one full turn at full spin. Holding the stick spins continuously at this rate; " +
                 "the spin reaches it in under a third of a turn's time and, on release, slows to land on the next " +
                 "whole turn. Also how long the slide takes to build and to fade.")]
        [SerializeField, Min(0.1f)] float rollDurationSeconds = 0.6f;
        [Tooltip("Very small REAL roll applied to the vessel ROOT per whole turn of the spin — the " +
                 "vessel's up vector rotated about its own forward/z axis, the same thing a " +
                 "two-stick vessel does with a little YDiff, in the same direction as the visual " +
                 "animation. The camera reads the root's up, so this IS the horizon tilt the " +
                 "pilot feels. Routed through VesselTransformer.ApplyRotation " +
                 "(accumulatedRotation), so the flight orientation keeps the new bank after the " +
                 "roll, and advanced with the spin so it eases in and out with it. " +
                 "The transformer's bank-into-turn is suspended while it spins, so " +
                 "this number is the whole roll the vessel gets rather than a correction on top " +
                 "of a larger opposing bank. 0 = visual-only.")]
        [SerializeField, Range(0f, 45f)] float rootRollDegrees = 15f;
        [Tooltip("Steady sideways slide while the stick is held, through ModifyVelocity (world " +
                 "units/second; the transformer clamps its channel at 100). Builds over one roll " +
                 "and fades over one roll after release.")]
        [SerializeField, Min(0f)] float nudgeSpeed = 60f;
        [Tooltip("The transform that visually rolls. Defaults to the model's Animator " +
                 "transform, then the vessel root's first child.")]
        [SerializeField] Transform rollVisualTarget;

        // Interface-typed: AutoPilotEnabled and InputStatus are default interface members on
        // IVesselStatus (routed through AIPilot/Player) and are not visible on the concrete
        // VesselStatus type.
        IVesselStatus _status;
        bool _rolling;
        Quaternion _visualRestRotation;
        Transform _visual;
        Vector3 _localRollAxis;
        float _rollSign;
        float _turns;          // whole turns spun since the roll began
        float _spin;           // turns per second
        float _stopAt = float.NaN;   // the whole turn a released roll lands on; NaN while held

        // The spin reaches full speed in this fraction of one roll, and lands no slower than this
        // fraction of full speed, so the last degrees never crawl.
        public const float SpinUpFraction = 0.3f;
        public const float MinLandingSpin = 0.15f;

        /// <summary>True while a roll is playing.</summary>
        public bool IsRolling => _rolling;

        void Awake()
        {
            _status = GetComponent<VesselStatus>();
        }

        void Update()
        {
            if (_status == null) return;

            var transformer = _status.VesselTransformer;
            if (!transformer) return;

            Vector2 stick = ReadStick();
            bool held = stick.magnitude >= engageThreshold;

            if (!_rolling)
            {
                if (!held) return;
                BeginRoll(stick, transformer);
            }

            // CONTINUOUS WHILE HELD (Shombith, 2026-11-28: "the sparrow completes one roll stops and then rolls
            // again"). One spin, not a chain of rolls: it spins up to full speed, holds it for as long as the
            // stick is pushed, and on release slows to land exactly on the next whole turn. The old shape - a
            // smoothstep per roll and a fresh roll the frame after - came to rest at the end of every turn.
            float cruise = 1f / rollDurationSeconds;                 // turns per second
            float accel = cruise / (rollDurationSeconds * SpinUpFraction);
            float dt = Time.deltaTime;

            if (held && nudgeSpeed > 0f) AddSlide(stick, transformer, dt);

            float before = _turns;
            bool landed = StepSpin(ref _turns, ref _spin, ref _stopAt, held, cruise, accel, dt);

            ApplySpin(transformer, before, _turns);
            if (landed) EndRoll(transformer);
        }

        /// <summary>One frame of the spin, pure so the edit-mode tests can run it: held, the spin climbs to
        /// <paramref name="cruise"/> turns/s at <paramref name="accel"/> and stays there; released, it picks the
        /// whole turn to land on and slows at the constant rate that stops it exactly there. Returns true on the
        /// frame it lands (turns is then exactly that whole turn).</summary>
        public static bool StepSpin(ref float turns, ref float spin, ref float stopAt, bool held,
                                    float cruise, float accel, float dt)
        {
            if (held)
            {
                stopAt = float.NaN;
                spin = Mathf.MoveTowards(spin, cruise, accel * dt);
            }
            else
            {
                if (float.IsNaN(stopAt))
                {
                    // Land on the next whole turn, or the one after if the next is too close to stop on
                    // without a jolt (a stop harder than the spin-up).
                    stopAt = Mathf.Ceil(turns);
                    if (stopAt - turns < spin * spin / (2f * accel)) stopAt += 1f;
                }
                // Brake at the constant rate that stops the spin exactly at stopAt; until that rate reaches the
                // spin-up rate, keep spinning up, so a quick flick still makes one brisk roll instead of a crawl.
                float left = stopAt - turns;
                float brake = left > 1e-4f ? spin * spin / (2f * left) : float.PositiveInfinity;
                spin = brake < accel
                    ? Mathf.MoveTowards(spin, cruise, accel * dt)
                    : Mathf.Max(spin - brake * dt, MinLandingSpin * cruise);
            }

            turns += spin * dt;
            if (held || turns < stopAt) return false;
            turns = stopAt;
            return true;
        }

        Vector2 ReadStick()
        {
            // Autopilot, a remote pilot and a missing input all read as a released stick, so a roll in
            // progress still lands on a whole turn instead of freezing mid-spin.
            if (_status.AutoPilotEnabled) return Vector2.zero;

            // THE STICK IS REPLICATED, SO THIS MUST BE OWNER-GATED - the same predicate
            // InputController uses to decide who consumes the stick (ScarabJukeController's note).
            if (_status.Player is not { IsLocalPilot: true }) return Vector2.zero;

            // NOTE: deliberately NOT gated on IsTranslationRestricted. Stopped in the turret
            // stance the roll is still a roll - the stationary Sparrow's only dodge - so the
            // displacement is exempted from the restriction rather than dropped; see
            // ShipVelocityModifier.ignoresTranslationRestriction.
            var input = _status.InputStatus;
            if (input == null) return Vector2.zero;
            // RIGHT stick - the Sparrow steers on the left stick only. A held Barrel Roll card (a phone has no
            // right stick) stands in for it, aimed by the steering thumb.
            return RollStick(input.RightNormalizedJoystickPosition, input.LeftNormalizedJoystickPosition,
                             _cardHeld, engageThreshold);
        }

        /// <summary>
        /// The PHONE roll (Shombith, 2026-11-28: a phone has no right stick). Press and HOLD the Barrel Roll card
        /// and it rolls exactly as a held right stick does; the steering thumb picks the way it slides and spins
        /// (a centred thumb rolls right). Raised by the card's <c>AbilityCardPress</c> hold target, which the
        /// Sparrow's HUD controller points here; any device may press the card, a pad just never needs to.
        /// </summary>
        public void SetCardHeld(bool held) => _cardHeld = held;

        /// <summary>Below this the steering thumb is centred and a held card rolls to the right.</summary>
        public const float CardSteerDeadZone = 0.2f;

        /// <summary>
        /// The stick the roll reads: the right stick when it is pushed, else - while the card is held - the
        /// steering (left) stick's direction at full length, or straight right when that thumb is centred.
        /// Pure, so the edit-mode tests can drive it.
        /// </summary>
        public static Vector2 RollStick(Vector2 right, Vector2 left, bool cardHeld, float engage)
        {
            if (!cardHeld || right.magnitude >= engage) return right;
            return left.magnitude >= CardSteerDeadZone ? left.normalized : Vector2.right;
        }

        void BeginRoll(Vector2 stick, VesselTransformer transformer)
        {
            // Right half of the circle -> clockwise (positive angle about +forward is CW
            // from the pilot's seat in Unity's left-handed space); left half -> CCW. Straight
            // up or down rolls clockwise. The spin keeps this direction until it lands.
            _rollSign = (stick.x >= 0f ? 1f : -1f) * (invertRollDirection ? -1f : 1f);
            _turns = 0f;
            _spin = 0f;
            _stopAt = float.NaN;
            _rolling = true;

            _visual = ResolveVisualTarget();
            _visualRestRotation = _visual ? _visual.localRotation : Quaternion.identity;

            // Roll about the VESSEL's flight forward as seen from the visual target's
            // local frame — the model's authored axes needn't align with flight forward
            // (a raw Vector3.forward spin can read as a wrong-axis wobble or nothing).
            _localRollAxis = _visual ? _visual.InverseTransformDirection(transform.forward) : Vector3.forward;
            if (_localRollAxis.sqrMagnitude < 1e-6f) _localRollAxis = Vector3.forward;

            // The ability owns the roll axis while it spins: the transformer's bank-into-turn
            // is the same rotation about the same axis and would otherwise swamp (and reverse)
            // the root roll below. Pitch and yaw are untouched. Cleared in EndRoll AND in OnDisable.
            transformer.BankIntoTurnSuppressed = true;

            // Channelled, not unconditional: a finished ability must not log once per input.
            // IsVerbose first because the message interpolates (a [Conditional] method still
            // evaluates its arguments in the Editor).
            if (CSDebug.IsVerbose(CSLogChannel.SparrowStrafingRoll))
                CSDebug.LogVerbose(CSLogChannel.SparrowStrafingRoll,
                    $"[BarrelRoll] Started: {(_rollSign > 0f ? "CW" : "CCW")}, stick ({stick.x:F2}, {stick.y:F2})" +
                    (_status.IsTranslationRestricted ? " (stopped — dodge)" : string.Empty));
        }

        /// <summary>The sideways slide, fed as a stream of small displacements, one a frame, each living one roll
        /// (rollDurationSeconds). Summed, a steady stream reads as a steady nudgeSpeed; it builds over one roll
        /// when the stick is pushed and fades over one roll when it is released, with no step anywhere - one
        /// displacement per roll (the old shape) started at 1.5x its speed and cut off at 0.5x, a lurch every
        /// turn. The transformer's own ModifyVelocity channel, unchanged; about 36 live entries at 60 fps.</summary>
        void AddSlide(Vector2 stick, VesselTransformer transformer, float dt)
        {
            // The stick's direction picks the orthogonal nudge direction (stick up = nudge up), read every frame
            // so the slide follows the stick, projected onto the plane orthogonal to travel so the displacement
            // never adds forward/backward speed.
            //
            // Stopped, Course is STALE — MoveShip is what refreshes it and it does not run
            // while restricted, so it holds the heading from the moment the stance engaged
            // while the turret has gone on rotating freely. Project on current facing there.
            bool restricted = _status.IsTranslationRestricted;
            var ship = _status.ShipTransform ? _status.ShipTransform : transform;
            Vector3 nudge = ship.right * stick.x + ship.up * stick.y;
            nudge = Vector3.ProjectOnPlane(nudge, restricted ? transform.forward : _status.Course);
            if (nudge.sqrMagnitude < 1e-4f)
                nudge = ship.right * _rollSign;

            transformer.ModifyVelocity(nudge.normalized * (nudgeSpeed * dt / rollDurationSeconds),
                                       rollDurationSeconds, ignoresTranslationRestriction: true);
        }

        void ApplySpin(VesselTransformer transformer, float turnsBefore, float turnsNow)
        {
            if (_visual)
                _visual.localRotation = _visualRestRotation *
                                        Quaternion.AngleAxis(_rollSign * 360f * Mathf.Repeat(turnsNow, 1f), _localRollAxis);

            // Very small REAL roll on the vessel ROOT, same handedness as the visual spin:
            // the up vector rotated about the vessel's own forward, i.e. what the two-stick
            // Roll() does with a little YDiff. Routed through accumulatedRotation (which a
            // small angle CAN express, unlike the 360°), so the flight orientation keeps the
            // tilt after the roll — and the camera reads the root's up, so this is the
            // horizon tilt the pilot feels. rootRollDegrees per whole turn, advanced with the spin.
            if (rootRollDegrees > 0f && turnsNow > turnsBefore)
                transformer.ApplyRotation(_rollSign * rootRollDegrees * (turnsNow - turnsBefore), transform.forward);

            // Bridging prisms: orient along the actual travel direction each frame while
            // the displacement is live. Skipped while stopped — the stance has already
            // stopped the spawner, so there is no trail to bridge, and Speed/Course are
            // both stale there (see the projection note in AddSlide).
            if (_status.IsTranslationRestricted)
            {
                transformer.BlockRotationOverride = null;
            }
            else
            {
                var travel = _status.Speed * _status.Course + transformer.VelocityShift;
                transformer.BlockRotationOverride = travel.sqrMagnitude > 1e-4f
                    ? Quaternion.LookRotation(travel.normalized, transform.up)
                    : null;
            }
        }

        void EndRoll(VesselTransformer transformer)
        {
            if (_visual) _visual.localRotation = _visualRestRotation;
            transformer.BlockRotationOverride = null;
            transformer.BankIntoTurnSuppressed = false;
            _spin = 0f;
            _rolling = false;
        }

        Transform ResolveVisualTarget()
        {
            if (rollVisualTarget) return rollVisualTarget;
            var animator = GetComponentInChildren<Animator>();
            if (animator) return rollVisualTarget = animator.transform;
            return rollVisualTarget = transform.childCount > 0 ? transform.GetChild(0) : null;
        }

        void OnDisable()
        {
            // Never leave a half-applied roll behind (pooling / vessel swap safety).
            if (_status?.VesselTransformer)
            {
                _status.VesselTransformer.BlockRotationOverride = null;
                _status.VesselTransformer.BankIntoTurnSuppressed = false;
            }
            if (_visual && _rolling)
                _visual.localRotation = _visualRestRotation;
            _rolling = false;
            _spin = 0f;
            _cardHeld = false;
        }
    }
}
