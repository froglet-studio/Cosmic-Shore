using UnityEngine;
using CosmicShore.Data;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEngine.Serialization;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using System.Linq;

namespace CosmicShore.Gameplay
{
/// <summary>
/// The fleet's movement base. It carries TWO flight models, selected per vessel by
/// <c>vectorFlightModel</c>:
///
/// <b>SCALAR (default, historical).</b> A single smoothed <see cref="speed"/> eased toward
/// <see cref="ComputeThrottleTarget"/>, integrated along <c>VesselStatus.Course</c>.
///
/// <b>VECTOR (opt-in).</b> A world-space <see cref="_velocity"/> is integrated directly: thrust
/// is applied along the <b>NOSE</b>, momentum carries you along the old line, and
/// <see cref="Grip"/> rotates the two back together. Course and Speed are then DERIVED from that
/// vector rather than being the primitives.
///
/// <b>Why the vector model exists.</b> The scalar model's throttle is a number with no direction,
/// so it can only push along Course. Outside a drift Course == forward and that is fine. Inside
/// one they are different vectors, and pushing along Course means squeezing the throttle mid-drift
/// digs you DEEPER into the slide — the drift reads as ice rather than as driving. No amount of
/// tuning fixes that, because the thrust direction is wrong; it needs the second vector.
///
/// <b>THE IDENTITY (this is why the flag is cheap and needs no fleet retune).</b> Outside a drift
/// the two models are provably the same computation. Grip forces <c>v = forward·s</c>, so
/// <c>dot(v, forward) == |v| == speed</c>; the nose step
/// <c>v += forward·(step(speed, target) − speed)</c> leaves <c>|v| = step(speed, target)</c>,
/// which is exactly what <see cref="AdvanceSpeed"/> writes; <c>Course = v/|v| = forward</c>, which
/// is exactly what the scalar branch writes; and <c>position += |v|·Course·dt</c> is the same
/// integration. Both paths call the same <see cref="StepTowardTarget"/>, so this is one shared
/// function, not two implementations that happen to agree. A vessel with the flag OFF is
/// bit-identical to before the flag existed, and a vessel with it ON differs only inside the
/// drift window.
/// </summary>
public partial class VesselTransformer : MonoBehaviour
{
    protected const float LERP_AMOUNT = 1.5f;

    [SerializeField] protected bool toggleManualThrottle;
    [SerializeField] protected bool decayBoost = false;
    [SerializeField] float MaxBoostMultiplier = 5f;
    [SerializeField] float BoostDecayRate = 0.1f;

    [Tooltip("Collapse drift onto a single analog trigger: the left trigger's 0-1 travel is the " +
             "drift amount (one bound drift tier, e.g. the Squirrel) or is remapped across " +
             "no-drift → single → sharp (two stacked tiers, e.g. the Scarab), and the right trigger no " +
             "longer feeds drift (freed for another ability, e.g. the Squirrel's tube). Leave off " +
             "for the default two-trigger drift where both triggers sum (e.g. Manta).")]
    [SerializeField] bool singleTriggerDrift = false;

    [Tooltip("Hold the cruise speed the vessel carried INTO a drift for the drift's whole " +
             "duration: the throttle stops feeding speed the moment the drift starts, and the " +
             "latched value is flown until it ends. Combined with the course lock (drift damping " +
             "0) that makes a drift a pure change of HEADING — velocity direction and magnitude " +
             "both frozen, i.e. a momentum-preserving slide (the Dolphin). Leave off for the " +
             "legacy drift, where the throttle keeps driving speed while drifting (the Squirrel, " +
             "whose racing drift is throttle-modulated).")]
    [SerializeField] bool holdSpeedWhileDrifting = false;

    [Tooltip("Seconds the brake takes to shed one full unboosted cruise's worth of speed once " +
             "the pilot's throttle target reaches ZERO, so \"throttle at minimum\" ends in a real " +
             "stop instead of an exponential tail that never lands. Only ever engages when the " +
             "commanded target is 0 — a vessel with a non-zero MinimumSpeed (the one-thumb hulls' " +
             "10) is untouched, as is any deceleration toward a lower-but-nonzero cruise, and so " +
             "is the whole of the fall above rate / LERP_AMOUNT. 0 disables it " +
             "and restores the legacy tail. See MinimumThrottleBrake.")]
    [SerializeField, Min(0f)] float minimumThrottleBrakeSeconds = MinimumThrottleBrake.DefaultBrakeSeconds;

    #region Flight model
    /// <summary>What the throttle is allowed to do while the vessel is drifting. Only consulted
    /// by the VECTOR flight model — on the scalar path the throttle is always live.</summary>
    public enum DriftThrottlePolicy
    {
        /// <summary>Thrust keeps acting, along the NOSE. Aiming out of a slide and squeezing is
        /// how you recover — the racer's answer.</summary>
        Live = 0,

        /// <summary>No acceleration for the drift's duration. With Grip 0 this freezes the
        /// velocity vector outright — direction AND magnitude — so the drift is a hard
        /// momentum lock rather than a steering option. The Dolphin's authored mechanic.</summary>
        Locked = 1,
    }

    [Header("Flight model")]
    [Tooltip("Integrate a world-space VELOCITY VECTOR instead of a scalar speed along Course.\n\n" +
             "OFF (default) is the fleet's historical scalar model and is untouched.\n\n" +
             "ON fixes the drift defect: the scalar model applies thrust along COURSE, so " +
             "squeezing the throttle mid-drift digs you DEEPER into the slide instead of pulling " +
             "you out — the drift reads as ice rather than as driving. Under the vector model " +
             "thrust always acts along the NOSE while momentum carries you down the old line.\n\n" +
             "OUTSIDE A DRIFT THE TWO MODELS ARE PROVABLY IDENTICAL (see the class docs), so " +
             "this flag changes behaviour only inside the drift window and needs no retune.")]
    [SerializeField] bool vectorFlightModel = false;

    [Tooltip("VECTOR MODEL ONLY. Ceiling on |velocity| while drifting, as a multiple of the " +
             "current throttle target. Vector addition lets momentum + nose-thrust exceed the " +
             "target during a drift — a real speed payoff for a clean line, which the scalar " +
             "model cannot produce — and this bounds it so drifting cannot become the dominant " +
             "way to go fast. 1 = no overshoot at all. Ignored outside a drift, which is what " +
             "keeps the no-drift identity exact.")]
    [SerializeField, Min(1f)] float driftOvershootCeiling = 1.25f;

    [Tooltip("VECTOR MODEL ONLY. Whether the throttle keeps acting during a drift (see the " +
             "enum's own docs).")]
    [SerializeField] DriftThrottlePolicy driftThrottlePolicy = DriftThrottlePolicy.Live;

    [Header("Inertia (vector model only)")]
    [Tooltip("VECTOR MODEL ONLY. Grip OUTSIDE a drift, per second, at cruise: how fast momentum swings back onto the " +
             "nose in ordinary flight. 0 (default) = momentum snaps onto the nose (you fly where you point), the " +
             "fleet's behaviour and the no-drift identity. Above 0 the hull OVERSTEERS: the nose turns a little " +
             "sharper than the travel does and the path catches up, a slip of about turn rate / grip degrees in a " +
             "steady turn. The Rhino, 2026-11-19 (Garrett: \"over steering as the rhino turns a little sharper than " +
             "it changes direction\").")]
    [SerializeField, Min(0f)] float inertialGripAtCruise = 0f;

    [Tooltip("VECTOR MODEL ONLY. The same grip at Inertial Grip Speed and above; between them it is lerped by speed, " +
             "so a lower value here makes a fast hull slide wider. Ignored while Inertial Grip At Cruise is 0.")]
    [SerializeField, Min(0f)] float inertialGripAtSpeed = 0f;

    [Tooltip("VECTOR MODEL ONLY. The speed, u/s, at which the grip reaches Inertial Grip At Speed.")]
    [SerializeField, Min(1f)] float inertialGripSpeed = 1000f;
    #endregion

    /// <summary>
    /// How fast momentum rotates back onto the nose while drifting — the tyres' bite. Written
    /// every frame by <see cref="ApplyAnalogDrift"/> from the active drift tier's authored
    /// damping (0 = no convergence at all, a pure frozen slide), and zeroed by
    /// <see cref="RestoreDriftBase"/>. Was named <c>DriftDamping</c>; the new name is what it has
    /// always meant. A `[HideInInspector] public` runtime mirror — prefab-serialized values are
    /// stale garbage, exactly like <see cref="ThrottleScaler"/>.
    /// </summary>
    [FormerlySerializedAs("DriftDamping")]
    [HideInInspector] public float Grip = 0f;

    [Header("Events")]
    [SerializeField] private ScriptableEventBoostChanged boostChanged;

    #region Vessel
    protected IVessel Vessel;
    protected IVesselStatus VesselStatus => Vessel?.VesselStatus;
    protected ResourceSystem ResourceSystem => VesselStatus?.ResourceSystem;
    #endregion

        protected IInputStatus InputStatus => VesselStatus?.InputStatus;

        protected float speed;
        protected Quaternion accumulatedRotation;

        [HideInInspector] public float MinimumSpeed;
        [HideInInspector] public float ThrottleScaler;

        public float DefaultMinimumSpeed = 10f;
        public float DefaultThrottleScaler = 50f;
        public ElementalFloat ThrottleScalerMultiplier = new(1f);

        /// <summary>
        /// How much this hull's BOOST SPEED scales with an element — per vessel, authored on the
        /// prefab, off by default.
        ///
        /// <para>This replaced a fleet-wide <c>ElementalAbilityHandler.Multiplier(Element.Time)</c>
        /// read inside <see cref="CurrentBoostAmount"/>. That read was introduced for the Sparrow
        /// (2026-07-14, <c>2d84aa7b9</c>) and justified as "1x for vessels without a map", which was
        /// true only while the Sparrow owned the only authored map. Measured at removal, across
        /// eight vessels: Manta and Sparrow used it as intended; Dolphin, Scarab, Squirrel and
        /// Urchin each pinned their map's Time entry to 1.0 purely to defend against it, spending a
        /// tuning slot to ask a base class not to act; and Rhino and Serpent were silently applying
        /// Time TWICE to one ability — the Rhino to its ramp's wind-up rate AND its ceiling (which
        /// <c>Docs</c> and <c>regatta_balance.py</c> both stated it did not reach), the Serpent to
        /// its boost's duration AND its speed.</para>
        ///
        /// <para>Boost speed is a property of a HULL, so it is authored on the hull. Only a vessel
        /// whose design says "this element makes my boost faster" enables it; every other hull
        /// leaves it off and <see cref="CurrentBoostAmount"/> is arithmetically unchanged for them.
        /// Shipped: Manta 1 -> 1.3 floored at 0.7, Sparrow 1 -> 1.5 floored at 0.5, both on Time,
        /// preserving their curves exactly. (The retired map's <c>MinMultiplier</c> was a FLOOR, not
        /// the value at rest — every migrated multiplier is anchored at 1 when the element is at
        /// rest, so an element can only ever ADD to the hull's authored baseline.) Follows
        /// <see cref="ThrottleScalerMultiplier"/>, which has been a per-prefab ElementalFloat on
        /// this class all along.</para>
        /// </summary>
        public ElementalFloat BoostSpeedMultiplier = new(1f);

        public float PitchScaler = 130f;
        public float YawScaler = 130f;
        public float RollScaler = 130f;
        public float RotationThrottleScaler = 0f;

        [Tooltip("Pitch and yaw rate multiplier while IsTranslationRestricted (the stationary / " +
                 "turret stance). Stopped, the vessel is an aiming platform rather than a flying " +
                 "one, so it swings onto targets faster. Applies to the WHOLE rate — the " +
                 "throttle-derived term as well as the Pitch/Yaw scaler. ROLL is deliberately " +
                 "not scaled. 1 = no change while stopped.")]
        [SerializeField, Min(0f)] float restrictedTurnMultiplier = 3f;

        /// <summary>
        /// The nose closes a LEFTOVER gap - one a discontinuous command left behind (a 180 degree
        /// flip, an ability that turns the command) - no faster than this multiple of the vessel's
        /// own combined max turn rate. It never binds while flying: the command turns at most at
        /// that rate, so a nose that IS the command is always under the cap.
        /// </summary>
        const float NoseCatchUpTurnRateMultiple = 1.5f;

        /// <summary>Pitch/yaw rate scalar for this frame — <c>restrictedTurnMultiplier</c> while
        /// the vessel is translation-restricted, 1 otherwise. Read at use time (the stance is
        /// toggled mid-flight), and applied by both this class's Pitch/Yaw and the overrides in
        /// <see cref="SingleStickVesselTransformer"/>, which is what the Sparrow and Serpent
        /// actually run — a base-only change would not reach either of them.</summary>
        protected float TurnScalar =>
            (VesselStatus != null && VesselStatus.IsTranslationRestricted ? restrictedTurnMultiplier : 1f)
            * Mathf.Max(0f, ExternalTurnRateMultiplier);

        /// <summary>
        /// ROTATION rate multiplier an ABILITY owns while it runs — 1 = no effect. Folded into
        /// <see cref="TurnScalar"/> (pitch/yaw) and <see cref="RollScalar"/> (roll), so it reaches
        /// this class's Pitch/Yaw/Roll AND every override (SingleStickVesselTransformer,
        /// ScarabVesselTransformer) and <see cref="MaxTurnRateDegreesPerSecond"/>, which the AI's
        /// reachability test reads. Unlike <c>restrictedTurnMultiplier</c> it DOES reach roll: an
        /// ability that says "you are held" means every axis you could swing on.
        ///
        /// One writer at a time, same contract as <see cref="BankIntoTurnSuppressed"/>: the
        /// setter is responsible for handing it back at 1, and <see cref="ResetTransformer"/>
        /// clears it so an interrupted ability cannot strand a slowed turn. Its writers today, one
        /// per hull: the Rhino's sword binding in super-shielded mass (<c>ShieldSkimmerScaleDriver</c>,
        /// RHINO_ENERGY_SWORD.md § "Binding"), the Tiger Moth's drop hold (<c>TigerMothDropExecutor</c>)
        /// and the Stoat's steering at speed (<c>StoatPathfinderExecutor</c>, with its flight clock).
        /// </summary>
        public float ExternalTurnRateMultiplier { get; set; } = 1f;

        /// <summary>Roll rate scalar for this frame — <see cref="ExternalTurnRateMultiplier"/>
        /// alone (the translation-restricted stance deliberately does not speed roll). Applied
        /// by this class's <see cref="Roll"/> and by every override, the same reach
        /// <see cref="TurnScalar"/> needs.</summary>
        protected float RollScalar => Mathf.Max(0f, ExternalTurnRateMultiplier);

        /// <summary>
        /// The vessel's own FLIGHT CLOCK, as a multiple of real time — 1 = no effect. A time warp: the
        /// hull flies the path it was already flying, only sooner. It scales every step of this class's
        /// own flight together (the steering in Pitch/Yaw/Roll, the nose's follow toward the command, and
        /// <c>MoveShipVector</c>'s grip, engine spool and travel), so the curvature of the path is
        /// unchanged and only the rate along it moves; the published <c>VesselStatus.Speed</c> is the real
        /// speed (× this). Overrides of those methods and the scalar model do not read it. Modifier
        /// ageing stays on real time (a shove lasts as long as it lasts).
        ///
        /// <para>One writer at a time, the <see cref="ExternalTurnRateMultiplier"/> contract: the setter
        /// hands it back at 1 and <see cref="ResetTransformer"/> clears it. Its one writer is the Stoat's
        /// pathfinder boost (<c>StoatPathfinderExecutor</c>, <c>R_VesselActions/STOAT_DIPOLE.md</c>).</para>
        /// </summary>
        public float FlightTimeScale { get; set; } = 1f;

        /// <summary>This frame's step of the vessel's own flight clock (<see cref="FlightTimeScale"/>).</summary>
        protected float FlightDeltaTime => Time.deltaTime * Mathf.Max(0f, FlightTimeScale);

        /// <summary>
        /// While true the transformer applies NO bank-into-turn — an ability owns the roll axis
        /// for its duration and is the only thing rolling the vessel. Default false; cleared by
        /// <see cref="ResetTransformer"/>, and every setter is responsible for clearing it (the
        /// same contract as <see cref="BlockRotationOverride"/>, which the strafing roll already
        /// borrows for its duration).
        ///
        /// It exists because the bank and an ability's roll are the SAME rotation about the SAME
        /// axis, so they simply add — and the bank is the bigger term. The Sparrow's strafing roll
        /// triggers on a FULL stick deflection, which is exactly when the bank is at maximum: its
        /// authored 15° landed on top of ~20-25° of opposing bank, so the vessel visibly rolled
        /// the WRONG way (the camera reads the root's up, so that is the horizon tilt the pilot
        /// actually sees) and the authored number described nothing that happened on screen.
        ///
        /// Pitch and yaw are untouched — the vessel still turns exactly as hard while the ability
        /// holds the roll.
        ///
        /// Applied by this class's <see cref="Roll"/> AND by every override — see
        /// <see cref="SingleStickVesselTransformer"/> (what the Sparrow and Serpent actually run)
        /// and ScarabVesselTransformer. A base-only gate would reach neither of the two vessels
        /// that have an ability wanting it, the same trap <see cref="TurnScalar"/> documents.
        /// </summary>
        public bool BankIntoTurnSuppressed { get; set; }

        /// <summary>
        /// The fastest this vessel can swing its nose right now, in degrees per second — the exact
        /// quantity <see cref="Pitch"/> and <see cref="Yaw"/> apply at full stick, including the
        /// throttle-derived term and the translation-restricted multiplier.
        ///
        /// The MINIMUM of the two axes, deliberately: a turn onto an arbitrary bearing is some
        /// blend of pitch and yaw, so the worst axis is the rate that can be relied on. Every
        /// shipped vessel authors the two equal today, which makes the choice free — it matters
        /// only if someone authors a vessel that turns faster in one plane than the other, and
        /// there the conservative read is the correct one for anything reasoning about what the
        /// vessel can and cannot reach.
        ///
        /// Live rather than authored: <c>BeginDrift</c> multiplies the scalers and <c>EndDrift</c>
        /// restores them, so this follows a drifting vessel's real agility instead of its
        /// resting one.
        /// </summary>
        public float MaxTurnRateDegreesPerSecond =>
            (speed * RotationThrottleScaler + Mathf.Min(PitchScaler, YawScaler)) * TurnScalar;

        /// <summary>
        /// The tightest circle this vessel can fly at its current speed and turn rate,
        /// <c>R = v / ω</c>. Nothing inside that circle can be reached by turning — see
        /// <see cref="PursuitReachability"/>, which is what consumes this.
        ///
        /// It has to be derived rather than authored because it is not a property of the vessel at
        /// all: it is a property of the vessel AT THIS SPEED. A Dolphin at 60 u/s turns inside 31
        /// units and at 300 u/s needs 156, off the same authored 110°/s.
        /// </summary>
        public float MinTurnRadius =>
            PursuitReachability.MinTurnRadius(Mathf.Abs(speed), MaxTurnRateDegreesPerSecond);

        private readonly List<ShipThrottleModifier> ThrottleModifiers = new();
        private readonly List<ShipVelocityModifier> VelocityModifiers = new();

        private float speedModifierMax = 6f;
        private float velocityModifierMax = 100f;
        protected float throttleMultiplier = 1f;
        public float SpeedMultiplier => throttleMultiplier;

        /// <summary>
        /// The orientation the pilot's stick input has COMMANDED so far — the target the visible
        /// hull slerps toward at <see cref="RotationFollowRate"/> per second. Read-only. An
        /// autopilot that steers off <c>transform.forward</c> alone sees the hull up to ~80°
        /// behind its own input in a hard turn and overshoots every corner; this is the term it
        /// needs to lead that lag (the Skim Race pilot, <c>SkimRaceDriver</c>).
        /// </summary>
        public Quaternion CommandedRotation => accumulatedRotation;

        /// <summary>Per-second fraction with which an AI, autopilot or remote hull's rotation, and
        /// every hull's smoothed cruise speed, close on their commanded values (the shared
        /// <c>LERP_AMOUNT</c>). Read-only. Exact for every AI and autopilot hull; a local HUMAN
        /// pilot's nose has no lag at all (<see cref="NoseFollowFraction"/>), so anything that
        /// predicts a particular hull reads <see cref="NoseFollowRate"/> instead.</summary>
        public static float RotationFollowRate => LERP_AMOUNT;

        /// <summary>This hull's nose follow rate per second, as <see cref="NoseFollowFraction"/>
        /// applies it: <see cref="RotationFollowRate"/> for an AI, autopilot or remote hull (or the AI skill's own
        /// <see cref="AINoseFollowPerSecond"/> when a mode sets one); for this
        /// machine's human pilot, their device's rate (<see cref="PilotNoseFollowPerSecond"/>: the pad
        /// 1.5, touch 9), or <see cref="float.PositiveInfinity"/> (the nose IS the command) on a device
        /// with no lag. For a predictor of this hull's path (the Stoat's foresight).</summary>
        public float NoseFollowRate
        {
            get
            {
                if (!IsLocalHumanPilot)
                    return AINoseFollowPerSecond < 0f ? LERP_AMOUNT
                         : AINoseFollowPerSecond > 0f ? AINoseFollowPerSecond : float.PositiveInfinity;
                float rate = PilotNoseFollowPerSecond;
                return rate > 0f ? rate : float.PositiveInfinity;
            }
        }

        /// <summary>The boost ceiling this hull's skim boost saturates at. Read-only.</summary>
        public float MaxBoost => MaxBoostMultiplier;

        protected Vector3 velocityShift = Vector3.zero;

        // Tracks whether the body flare is currently raised, so the rest-state material write
        // happens on the transition instead of every frame. Starts true so the first
        // ApplyVelocityModifiers pass normalizes the material once, as it always did.
        bool _bodyFlaring = true;

        // Same edge-trigger for the engine flare. Seeded true so the first pass writes the
        // rest state once.
        bool _engineFlaring = true;

        /// <summary>Current additive world-space displacement (the ModifyVelocity channel),
        /// summed on top of speed * Course by MoveShip. Read-only view for systems that need
        /// the vessel's ACTUAL travel direction (e.g. barrel-roll bridging prisms).</summary>
        public Vector3 VelocityShift => velocityShift;

        /// <summary>When set, trail prisms orient along this rotation instead of the vessel's
        /// facing. Owned by the barrel-roll controller for the roll duration; null restores
        /// normal facing-aligned trail.</summary>
        public Quaternion? BlockRotationOverride { get; set; }
        private bool isActive;

        // ----------------------------- Analog Drift -----------------------------
        private Vector3 _driftBaseRotations;
        private bool _hasDriftBase;
        private bool _singleDriftActive;
        private bool _sharpDriftActive;
        private bool _singleDriftParamsSet;
        private bool _sharpDriftParamsSet;
        private float _singleDriftRotMult = 1f;
        private float _singleDriftDamp;
        private float _sharpDriftRotMult = 1f;
        private float _sharpDriftDamp;
        /// <summary>
        /// The smoothed analog drift-trigger sum this frame — 0 released, 1 at the single tier,
        /// 2 buried — and <b>the drift BLEND's own value, not a reading of the control.</b>
        /// <see cref="ApplyAnalogDrift"/> is the consumer it exists for.
        ///
        /// It is right for anything describing the drift the pilot is actually getting, and wrong
        /// for anything gating a rule on "is the pilot holding this", because everything that
        /// makes it good at the first job disqualifies it from the second: on a non-gamepad device
        /// it is EASED (so it ramps in over ~80 ms and keeps decaying after release), on those
        /// devices it is derived from the drift TIER FLAGS rather than from the trigger at all (a
        /// single tier reads 1 of 2), the deferred ease-out zeroes it, and it is written only
        /// inside <see cref="Update"/>, which early-returns on an inactive or stationary vessel —
        /// so it does not go stale, it FREEZES.
        ///
        /// The Scarab spent two playtests learning that. Its REVERSE modifier gated on a public
        /// 0..1 accessor over this field, then on a raw trigger read, then on a hysteretic latch
        /// over that read, and none behaved like the button the pilot thought they were holding —
        /// because none of them was one. It was moved onto a real bound button, and then the whole
        /// mechanic was retired; the accessor went with it (a public surface that must never be
        /// read is a trap generator, not a trap record) and this comment is what survives. General
        /// rule: <b>a value smoothed for one consumer is not a reading of the thing it was
        /// smoothed from</b> — gate a rule on a control, and leave the eased copy to the feel it
        /// was built for.
        /// </summary>
        private float _frameTriggerSum;
        private bool _driftEaseOutPending;
        private const float DRIFT_EASE_SPEED = 12f; // ~83ms for 0→1 ramp
        public bool IsDriftActive => _singleDriftActive || _sharpDriftActive || _driftEaseOutPending;

        private bool _driftSpeedHeld;
        private float _heldDriftSpeed;

        /// <summary>True while <see cref="holdSpeedWhileDrifting"/> is pinning the cruise speed
        /// to the value the vessel carried into the current drift. Read by the MoveShip
        /// overrides so the manual-throttle channel is disabled alongside the throttle target
        /// (see <see cref="RefreshDriftSpeedHold"/>).</summary>
        public bool IsDriftSpeedHeld => _driftSpeedHeld;

        /// <summary>Whether a drift on this hull keeps the speed it began at (<see cref="holdSpeedWhileDrifting"/>):
        /// an autopilot must not start one before the hull is up to speed (AIPilot.CanCommitAt).</summary>
        public bool HoldsSpeedWhileDrifting => holdSpeedWhileDrifting;

        // ----------------------------- Update Loop -----------------------------
        static readonly Unity.Profiling.ProfilerMarker s_pmUpdate = new("Vessel.Transformer.Update");
        protected virtual void Update()
        {
            using var __pm = s_pmUpdate.Auto();
            if (!isActive || VesselStatus == null || VesselStatus.IsStationary)
                return;

            // Trail prisms orient by blockRotation (facing). During velocity≠forward states
            // (barrel roll) the roll controller overrides it with the actual travel
            // direction so bridging prisms follow the true path — replicates for free via
            // the owner-written n_BlockRotation.
            VesselStatus.blockRotation = BlockRotationOverride ?? transform.rotation;

            if (decayBoost) DecayBoost();

            // Smooth trigger sum for non-analog input to simulate a quick trigger pull
            float rawTriggerSum = GetTriggerSum();
            bool needsEasing = InputStatus != null
                            && InputStatus.ActiveInputDevice != InputDeviceType.Gamepad;
            _frameTriggerSum = needsEasing
                ? Mathf.MoveTowards(_frameTriggerSum, rawTriggerSum, DRIFT_EASE_SPEED * Time.deltaTime)
                : rawTriggerSum;

            // Finish deferred ease-out once the smoothed value decays to zero
            if (_driftEaseOutPending && _frameTriggerSum < 0.01f)
            {
                _frameTriggerSum = 0f;
                _driftEaseOutPending = false;
                RestoreDriftBase();
                if (VesselStatus != null)
                    VesselStatus.IsDrifting = false;
            }

            ApplyAnalogDrift();
            RotateShip();
        
            if (VesselStatus.IsTranslationRestricted)
            {
                // Restricted stance: no throttle, no course travel. Velocity modifiers still
                // AGE here (previously they froze mid-flight and lurched out the instant the
                // stance was released), but only those flagged ignoresTranslationRestriction
                // actually displace — today just the Sparrow's strafing-roll dodge.
                ApplyVelocityModifiers(translationRestricted: true);
                MoveRestricted();
                return;
            }

            ApplyThrottleModifiers();
            ApplyVelocityModifiers();
            MoveShip();
        }

        /// <summary>Position update while <c>IsTranslationRestricted</c>: throttle and course
        /// travel are off, so the only displacement is the exempt ModifyVelocity channel (see
        /// <see cref="ShipVelocityModifier.ignoresTranslationRestriction"/>). Deliberately does
        /// NOT write <c>VesselStatus.Speed</c> or <c>Course</c> — a restricted vessel's reported
        /// speed/heading is unchanged from before this branch existed, so nothing downstream
        /// (gun velocity inheritance, telemetry, the speed tunnel) shifts behaviour.</summary>
        protected virtual void MoveRestricted()
        {
            if (velocityShift.sqrMagnitude <= 0f) return;
            transform.position += velocityShift * (WarpFieldRuntime.ScaleAt(transform.position) * Time.deltaTime);
        }

        // The multiplier this transformer last raised on boostChanged. NaN = raise on the next
        // decay whatever the value (set on initialize and reset, which write the multiplier
        // without raising).
        float _lastRaisedBoost = float.NaN;

        protected virtual void DecayBoost()
        {
            if (VesselStatus == null) return;

                // Decay toward 1.0
        
            VesselStatus.BoostMultiplier = VesselStatus.BoostMultiplier > 1 ? 
                    VesselStatus.BoostMultiplier - BoostDecayRate * Time.deltaTime:
                    Mathf.Min(1f, VesselStatus.BoostMultiplier + BoostDecayRate * Time.deltaTime);

            // Raise only when the value moved since this transformer last raised it. At rest the
            // multiplier sits at 1.0 and an unconditional raise ran every listener every frame -
            // and the channel is global, so on every peer each vessel's rest fanned out to every
            // vessel's HUD and boost audio. A writer that changes the multiplier and raises itself
            // (skim boost, reset-boost, consume-boost) is caught here on its next decay step.
            if (Mathf.Approximately(_lastRaisedBoost, VesselStatus.BoostMultiplier))
                return;
            _lastRaisedBoost = VesselStatus.BoostMultiplier;

            boostChanged?.Raise(new BoostChangedPayload
            {
                BoostMultiplier = VesselStatus.BoostMultiplier,
                MaxMultiplier = MaxBoostMultiplier,
                SourceDomain = Domains.Blue,
                VesselStatus = VesselStatus
            });
        }

        // ----------------------------- Initialization -----------------------------
        public virtual void Initialize(IVessel vessel)
        {
            Vessel = vessel;
            _lastRaisedBoost = float.NaN;
            // ResetTransformer();
        }
    
        public void ToggleActive(bool active) => isActive = active;

        /// <summary>True while this transformer flies its hull (the machine that simulates it, outside a hold).</summary>
        public bool IsActive => isActive;

        // ----------------------------- Reset State -----------------------------
        public virtual void ResetTransformer()
        {
            // Core speed/rotation
            MinimumSpeed = DefaultMinimumSpeed;
            ThrottleScaler = DefaultThrottleScaler;
            speed = 0f;
            throttleMultiplier = 1f;
            _speedTrackingRate = 0f;
            _lastRaisedBoost = float.NaN;   // the next decay re-announces the boost to its listeners

            // Rotation - reset to face forward
            accumulatedRotation = Quaternion.identity;
            transform.rotation = Quaternion.identity;

            // Movement
            BankIntoTurnSuppressed = false;   // an interrupted ability must not strand the roll axis
            ExternalTurnRateMultiplier = 1f;  // ...nor a slowed turn
            FlightTimeScale = 1f;             // ...nor a warped clock
            velocityShift = Vector3.zero;
            _bodyFlaring = true;   // force one rest-state material write on the next pass
            _engineFlaring = true;

            // Vector flight model: drop the momentum vector and re-seed on the next frame from
            // whatever `speed` is by then, so an inherited-speed swap (SetInitialSpeed after a
            // reset) still works and a respawn does not carry the previous life's heading.
            _velocity = Vector3.zero;
            _lastPublishedSpeed = 0f;
            _lastPublishedCourse = Vector3.zero;
            _vectorSeeded = false;

            // Drift
            _singleDriftActive = false;
            _sharpDriftActive = false;
            _singleDriftParamsSet = false;
            _sharpDriftParamsSet = false;
            _driftEaseOutPending = false;
            _driftSpeedHeld = false;
            _heldDriftSpeed = 0f;
            _frameTriggerSum = 0f;   // never carry a previous life's held trigger into the blend
            RestoreDriftBase();
            _singleDriftRotMult = 1f;
            _singleDriftDamp = 0f;
            _sharpDriftRotMult = 1f;
            _sharpDriftDamp = 0f;

            // Remove lingering modifiers and states
            ThrottleModifiers.Clear();
            VelocityModifiers.Clear();
        }

        // ----------------------------- Rotation Logic -----------------------------
        protected virtual void RotateShip()
        {
            // Apply rotational inputs
            Roll();
            Yaw();
            Pitch();

            Quaternion target = InputStatus != null && InputStatus.IsGyroEnabled
                ? accumulatedRotation * InputStatus.GetGyroRotation()
                : accumulatedRotation;

            transform.rotation = Quaternion.Slerp(
                transform.rotation, target, NoseFollowFraction(target, FlightDeltaTime));
        }

        /// <summary>
        /// This frame's slerp fraction from the hull's rotation toward the commanded one. EVERY
        /// transformer's RotateShip goes through here (base, single-stick, gun, command), so one
        /// rule holds for the whole fleet.
        ///
        /// <para><b>A human pilot has no steering lag</b> (Garrett, 2026-10-21: "get rid of all
        /// steering lag"), on every device: the nose IS the rotation the stick has commanded, this
        /// frame. The fleet value, <c>LERP_AMOUNT * dt</c>, was a first-order lag with a 0.67 s time
        /// constant: while turning at w the nose trailed the command by w / 1.5 - eighty degrees at
        /// the Squirrel's full 120 deg/s - and kept swinging for a second after the input stopped,
        /// which a pilot reads as their own and counter-steers into. It was taken off touch first
        /// (a per-hull <c>touchNoseResponse</c>, five hulls, retired with this) and is now gone for
        /// pads, keyboards and mice too. The steady turn RATE is unchanged; only the lag behind it
        /// is gone.</para>
        ///
        /// <para><b>Except where a device's dial asks for a lag</b> (<see cref="PilotNoseFollowPerSecond"/>):
        /// the pad keeps the fleet lag, 1.5/s (Garrett, 2026-10-23: "it is responsive, but eases into its
        /// target from the repeated lerp. we want to keep this on gamepad"); touch has its own dial,
        /// shipped at 9 (0.11 s), short enough that a thumb on glass, already damped by friction, only
        /// loses its hard starts and stops.</para>
        ///
        /// <para>Two things keep it smooth. The command itself is integrated from eased stick rates,
        /// so it never jumps; and a LEFTOVER gap - one a discontinuous command left behind (a 180
        /// degree flip, an ability that rotates the command, a pad handing over mid-turn) - is closed
        /// no faster than <see cref="NoseCatchUpTurnRateMultiple"/> times the hull's own combined max
        /// turn rate, so it reads as a fast turn, never a snap (vessel rule 43: the camera is
        /// hard-attached).</para>
        ///
        /// <para><b>AI, autopilot and remote hulls keep the fleet lag.</b> The autopilots model it
        /// (<c>SkimRacePilot</c> leads every corner by <see cref="RotationFollowRate"/>, trained
        /// pilots learned against it), and a remote player's replica is not ours to simulate.</para>
        /// </summary>
        protected float NoseFollowFraction(Quaternion target, float dt)
        {
            float fleet = LERP_AMOUNT * dt;
            if (!IsLocalHumanPilot)
            {
                // An AI pilot's skill may set its own rate (AINoseFollowPerSecond); unset, the fleet lag.
                if (AINoseFollowPerSecond < 0f) return fleet;
                if (AINoseFollowPerSecond > 0f) return Mathf.Min(1f, AINoseFollowPerSecond * dt);
                return NoLagFraction(target, dt, fleet);
            }

            float pilotRate = PilotNoseFollowPerSecond;
            if (pilotRate > 0f) return 1f - Mathf.Exp(-pilotRate * dt);

            return NoLagFraction(target, dt, fleet);
        }

        /// <summary>No lag: the nose IS the command, except that a leftover gap is closed no faster than
        /// <see cref="NoseCatchUpTurnRateMultiple"/> times the hull's combined max turn rate, so it never snaps.</summary>
        float NoLagFraction(Quaternion target, float dt, float fleet)
        {
            float t = 1f;
            float gap = Quaternion.Angle(transform.rotation, target);
            if (gap > 1e-3f)
                t = Mathf.Min(t, MaxCombinedTurnRateDegreesPerSecond() * NoseCatchUpTurnRateMultiple * dt / gap);

            return Mathf.Max(t, fleet);
        }

        /// <summary>
        /// An AI pilot's nose follow rate per second, set by a mode's AI skill (Switchback's difficulty ladder,
        /// <c>SwitchbackController.aiNoseFollowByIntensity</c>): below 0, the fleet lag (<c>LERP_AMOUNT</c>, every mode that
        /// sets nothing); 0, no lag, as a human on a keyboard; above 0, that rate. Ignored while this machine's human flies
        /// the hull. Server-side state: an AI hull's flight runs where its AI runs, and peers see the replicated pose.
        /// </summary>
        public float AINoseFollowPerSecond { get; set; } = -1f;

        /// <summary>
        /// The local human pilot's nose follow rate per second for the device they fly with, or 0 for
        /// no lag: the pad's <see cref="GamepadFlightConfigSO.NoseFollowPerSecond"/> (1.5, the fleet lag),
        /// touch's <see cref="TouchControlProfileLibrarySO.NoseFollowPerSecond"/> (9); keyboard and mouse
        /// have none. One dial per device, never per hull.
        /// </summary>
        float PilotNoseFollowPerSecond => InputStatus.ActiveInputDevice switch
        {
            InputDeviceType.Gamepad => GamepadFlightConfigSO.Instance.NoseFollowPerSecond,
            InputDeviceType.Touch => TouchControlProfileLibrarySO.Instance
                ? TouchControlProfileLibrarySO.Instance.NoseFollowPerSecond
                : 0f,
            _ => 0f,
        };

        /// <summary>
        /// True only while THIS machine's human flies the hull. A handheld selects the touch strategy
        /// for every <c>InputController</c> on it, so the device alone cannot tell a human from the
        /// AI players and the menu's autopilot; the autopilot flag and the local-pilot test can. Same
        /// test as the gun hull's camera gate (<c>GunVesselTransformer.IsLocalPilotCamera</c>).
        /// </summary>
        bool IsLocalHumanPilot =>
            InputStatus != null && VesselStatus != null && !VesselStatus.AutoPilotEnabled
            && VesselStatus.Player != null && VesselStatus.Player.IsLocalPilot;

        /// <summary>The fastest the command can rotate with every axis at full stick at once -
        /// pitch, yaw and roll are applied as three rotations per frame, so their rates combine
        /// as a vector. The catch-up cap is measured against THIS rather than
        /// <see cref="MaxTurnRateDegreesPerSecond"/> (one axis), or a full pitch+yaw+roll turn
        /// would hit the cap in steady flight and fall back toward the fleet lag.</summary>
        float MaxCombinedTurnRateDegreesPerSecond()
        {
            float fromSpeed = speed * RotationThrottleScaler;
            float pitch = (fromSpeed + PitchScaler) * TurnScalar;
            float yaw = (fromSpeed + YawScaler) * TurnScalar;
            float roll = (fromSpeed + RollScaler) * RollScalar;
            return Mathf.Sqrt(pitch * pitch + yaw * yaw + roll * roll);
        }

        // ----------------------------- Public Controls -----------------------------
        /// <summary>
        /// How many times this vessel has been TELEPORTED — a discontinuous pose write rather
        /// than travel. Monotonic; only ever compared for CHANGE, never for magnitude.
        ///
        /// <para>It exists because a system that watches a vessel's motion cannot tell a jump
        /// from a fast frame by looking at the distance. <c>GateRaceController</c> sweeps
        /// <c>prev -> cur</c> against the next ring and guards with a plausible-speed step, which
        /// rejects a LONG teleport by accident and credits a SHORT one — so the Butterfly's Fold
        /// could thread a gate it never flew through. A counter makes it a FACT the mover states
        /// rather than a magnitude the watcher guesses at, and a watcher that compares counts is
        /// correct across any frame ordering and any number of jumps in one frame.</para>
        /// </summary>
        public int TeleportCount { get; private set; }

        /// <summary>A <see cref="SetPose"/> that moves the hull less than this (squared, 1 cm) is a re-seed of its
        /// rotation and momentum, not a jump, and leaves <see cref="TeleportCount"/> alone.</summary>
        const float ZeroLengthPoseSqr = 1e-4f;

        /// <summary>
        /// Say that this vessel jumped. For a discontinuity that does NOT go through
        /// <see cref="SetPose"/> — <c>VesselController.Teleport</c> writes the transform directly
        /// through <c>VesselHelper</c>.
        /// </summary>
        public void NotifyTeleported() => TeleportCount++;

        public void SetPose(Pose pose)
        {
            Vector3 from = transform.position;
            // A pose write that does not MOVE the hull jumps nowhere, so it is not a teleport: the Honeyguide lands every
            // ride (slip, jet, reel) with a zero-length SetPose to seed its heading and momentum, and counting it made every
            // race watcher drop that frame's flown step - a ride that crossed a ring's plane in its last frame threaded
            // nothing (Garrett's Slip Line race, 2026-11-13: the rival's ring 10 went uncounted and it circled for 65 s).
            if ((pose.position - from).sqrMagnitude > ZeroLengthPoseSqr) TeleportCount++;
            transform.SetPositionAndRotation(pose.position, pose.rotation);

            // Everything that FOLLOWS the vessel - its ribbons and the camera on it - is carried
            // across the jump here, on every machine, because this is the one place every pose
            // write lands (TeleportContinuity; a Butterfly fold gate transit is the case that
            // needed it to be seamless rather than merely correct).
            float jumpSpeed = VesselStatus != null ? VesselStatus.Speed : speed;
            TeleportContinuity.OnTeleported(transform, from, pose.position, jumpSpeed, VesselStatus);
            accumulatedRotation = pose.rotation;

            // A pose write is a teleport, so momentum must follow the new facing rather than the
            // old one. Outside a drift grip would snap it back within a frame anyway; mid-drift
            // (a Wanderway return, a swap while sliding) it would otherwise keep flying the old
            // heading out of a hull that is now pointing somewhere else.
            if (_vectorSeeded) SetCourseVelocity(pose.rotation * Vector3.forward);
        }

        /// <summary>
        /// Seed the smoothed cruise speed so a freshly-spawned vessel continues at an inherited
        /// velocity instead of the post-<see cref="ResetTransformer"/> dead stop (speed = 0). Used
        /// by the menu vessel swap so the new ship keeps the previous ship's speed; MoveShip then
        /// eases from here toward the current throttle target as normal.
        /// </summary>
        public void SetInitialSpeed(float initialSpeed) => speed = initialSpeed;

        /// <summary>
        /// Turn the hull to <paramref name="rotation"/> NOW: the nose and the command both, so the follow step has no
        /// gap left to close. Not a teleport (<see cref="TeleportCount"/> does not move, nothing is carried): an
        /// ability that turns the hull continuously on its own clock calls it every frame. Its one caller is the Tiger
        /// Moth's landing, which pitches the hull into its drop line (<c>TigerMothDropExecutor</c>,
        /// <c>R_VesselActions/TIGER_MOTH.md</c>). Momentum follows the new facing, as <see cref="SetPose"/>'s does.
        /// </summary>
        public void SetRotationImmediate(Quaternion rotation)
        {
            transform.rotation = rotation;
            accumulatedRotation = rotation;
            if (_vectorSeeded) SetCourseVelocity(rotation * Vector3.forward);
        }

        /// <summary>
        /// Take over a hull that is ALREADY IN FLIGHT from wherever it is right now.
        ///
        /// <para>A transformer only simulates on the machine that flies its hull; everywhere else
        /// it is switched off and the hull is posed by replication. So the integrator state it
        /// keeps for itself - the orientation it is slerping toward, the smoothed scalar speed and
        /// the vector model's momentum - is stale on every machine that was NOT flying it. A hull
        /// handed to another pilot mid-match (<c>PilotSwap</c>) would otherwise snap back to that
        /// stale orientation and lurch from a dead stop on the frame its new simulation starts.
        /// This re-seeds all three from the live transform and the replicated
        /// <c>VesselStatus.Speed</c>, which is exactly what every peer is drawing.</para>
        /// </summary>
        public void AdoptCurrentMotion()
        {
            accumulatedRotation = transform.rotation;
            if (VesselStatus != null) speed = VesselStatus.Speed;
            _vectorSeeded = false;   // re-seeds from the live facing and speed on the next move
        }

        public void FlatSpinShip(float YAngle)
        {
            accumulatedRotation = Quaternion.AngleAxis(180, transform.up) * accumulatedRotation;
        }

        // SpinShip(Vector3) - a SNAP re-aim onto a supplied heading - is DELETED (Sep 2026).
        // Its only three callers were vessel-on-vessel weapon effects (the Sparrow's guns and
        // rocket, the Urchin's spikes, the Rhino's sword), and **A VESSEL MAY NOT MOVE AN
        // OPPOSING VESSEL**: being shoved and re-aimed by somebody else's weapon is the one hit
        // a pilot cannot answer with flying. What a weapon may take from another pilot is their
        // ELEMENTAL CRYSTALS (Docs/ELEMENTAL_ECONOMY.md). GentleSpinShip below survives because
        // its callers are a vessel deflecting off MASS it flew into - self-caused, and the
        // flight model rather than a weapon. Tools/Build/check_vessel_on_vessel_motion.py fails
        // the build if a victim-facing effect reaches for either of them again.

        public void GentleSpinShip(Vector3 newDirection, Vector3 newUp, float amount)
        {
            if (SafeLookRotation.TryGet(newDirection, newUp, out var rotation, this, logError: false))
                accumulatedRotation = Quaternion.Slerp(accumulatedRotation, rotation, amount);
        }

        public void ApplyRotation(float angle, Vector3 axis)
        {
            accumulatedRotation = Quaternion.AngleAxis(angle, axis) * accumulatedRotation;
        }

        // ----------------------------- Analog Drift Logic -----------------------------
        /// <summary>
        /// Called by DriftActionSO to register drift parameters. Saves base rotation
        /// scalers on the first call and stores the target multiplier/damping.
        /// </summary>
        public void BeginDrift(float rotMult, float dampTarget, bool isSharp)
        {
            _driftEaseOutPending = false;

            if (!_hasDriftBase)
            {
                _driftBaseRotations = new Vector3(PitchScaler, YawScaler, RollScaler);
                _hasDriftBase = true;
            }

            if (isSharp)
            {
                _sharpDriftRotMult = rotMult;
                _sharpDriftDamp = dampTarget;
                _sharpDriftActive = true;
                _sharpDriftParamsSet = true;
            }
            else
            {
                _singleDriftRotMult = rotMult;
                _singleDriftDamp = dampTarget;
                _singleDriftActive = true;
                _singleDriftParamsSet = true;
            }

            RefreshDriftSpeedHold();
        }

        /// <summary>
        /// Called by DriftActionSO when a drift level ends. Drift params persist for
        /// analog interpolation; only the active flag is cleared. Base rotations are
        /// restored only when all drift levels are inactive.
        /// </summary>
        public void EndDrift(bool isSharp)
        {
            if (isSharp)
                _sharpDriftActive = false;
            else
                _singleDriftActive = false;

            // Release the speed hold on the RELEASE, not at the end of the non-gamepad course
            // ease-out: letting go of the drift is what hands the throttle back, and on the
            // Dolphin that same instant starts the boost discharge, which needs to be able to
            // accelerate the vessel immediately.
            RefreshDriftSpeedHold();

            if (!_singleDriftActive && !_sharpDriftActive)
            {
                bool needsEasing = InputStatus != null
                                && InputStatus.ActiveInputDevice != InputDeviceType.Gamepad;
                if (needsEasing)
                    _driftEaseOutPending = true;
                else
                    RestoreDriftBase();
            }
        }

        /// <summary>
        /// Latch or release the drift speed hold from the live drift-tier flags. The capture
        /// happens on the RISING edge only, so a second tier engaging mid-drift (the Squirrel's
        /// sharp tier stacking onto single) can never re-latch a speed the pilot has already
        /// drifted into, and one tier ending while another still runs leaves the original
        /// captured value in place.
        /// </summary>
        private void RefreshDriftSpeedHold()
        {
            bool shouldHold = holdSpeedWhileDrifting && (_singleDriftActive || _sharpDriftActive);
            if (shouldHold == _driftSpeedHeld) return;

            _driftSpeedHeld = shouldHold;
            if (!shouldHold) return;

            // The throttle is disabled from here, so the captured value has to reproduce the
            // vessel's ACTUAL cruise output - including the manual-throttle scaling MoveShip is
            // about to stop applying (no shipped vessel enables toggleManualThrottle today; this
            // keeps the hold honest if one ever does). `throttleMultiplier` is deliberately NOT
            // folded in: impact throttle modifiers stay live through the drift, so a danger prism
            // still slows a drifting vessel exactly as it slows a flying one.
            _heldDriftSpeed = toggleManualThrottle && InputStatus != null
                ? speed * Mathf.Clamp01(InputStatus.Throttle)
                : speed;
        }

        private void RestoreDriftBase()
        {
            if (!_hasDriftBase) return;
            PitchScaler = _driftBaseRotations.x;
            YawScaler = _driftBaseRotations.y;
            RollScaler = _driftBaseRotations.z;
            Grip = 0f;
            _hasDriftBase = false;
        }

        /// <summary>
        /// Returns the analog drift intensity (0-2). With the default two-trigger drift
        /// (e.g. Manta) both analog triggers sum, so one trigger reaches 1 (single drift) and
        /// both reach 2 (sharp). With <see cref="singleTriggerDrift"/> on, only the left trigger
        /// feeds drift, and how its 0-1 travel maps depends on how many drift tiers the hull
        /// binds to it:
        /// <list type="bullet">
        /// <item>ONE tier (the Squirrel: a single <see cref="DriftActionSO"/>, no sharp tier) —
        /// the pull IS the drift amount, 0-1: a feathered trigger is a light drift, a buried
        /// trigger is the tier's full authored drift, linearly in between.</item>
        /// <item>TWO stacked tiers (the Scarab: single + sharp on the same trigger) — the 0-1
        /// travel is remapped across 0-2 so one trigger spans no-drift → single → sharp.</item>
        /// </list>
        /// For non-gamepad input, returns a binary value based on which drift level is active.
        /// </summary>
        private float GetTriggerSum()
        {
            if (InputStatus == null)
                return 0f;

            if (InputStatus.ActiveInputDevice == InputDeviceType.Gamepad)
            {
                if (!singleTriggerDrift)
                    return InputStatus.LeftTriggerAnalog + InputStatus.RightTriggerAnalog;

                // A hull that never binds a sharp tier has exactly one drift to scale, so the
                // trigger's travel maps straight onto it instead of maxing out at half-pull.
                return _sharpDriftParamsSet
                    ? InputStatus.LeftTriggerAnalog * 2f
                    : InputStatus.LeftTriggerAnalog;
            }

            // Non-gamepad fallback: binary intensity
            if (_sharpDriftActive) return 2f;
            if (_singleDriftActive) return 1f;
            return 0f;
        }

        /// <summary>
        /// Applies drift rotation scaling and damping each frame proportional to
        /// the trigger intensity. Non-analog inputs are smoothed via MoveTowards
        /// in Update() to simulate a quick human trigger pull.
        /// </summary>
        private void ApplyAnalogDrift()
        {
            if (!_hasDriftBase || VesselStatus == null || (!VesselStatus.IsDrifting && !_driftEaseOutPending))
                return;

            float triggerSum = _frameTriggerSum;

            // Determine which drift params to use, falling back to whichever tier has been configured
            float singleMult = _singleDriftParamsSet ? _singleDriftRotMult : _sharpDriftRotMult;
            float sharpMult = _sharpDriftParamsSet ? _sharpDriftRotMult : singleMult;
            float singleDamp = _singleDriftParamsSet ? _singleDriftDamp : _sharpDriftDamp;
            float sharpDamp = _sharpDriftParamsSet ? _sharpDriftDamp : singleDamp;

            float effectiveMult;
            float effectiveDamp;

            // Damping is inverted: higher value = course follows forward faster = less drift.
            // At triggerSum 0 we want full damping (no drift feel), ramping down toward the
            // configured values as triggers are pulled.
            const float noDriftDamp = 1f;

            if (triggerSum <= 1f)
            {
                // 0→1: no drift → full single drift
                effectiveMult = Mathf.Lerp(1f, singleMult, triggerSum);
                effectiveDamp = Mathf.Lerp(noDriftDamp, singleDamp, triggerSum);
            }
            else
            {
                // 1→2: full single drift → full sharp drift
                float t = triggerSum - 1f;
                effectiveMult = Mathf.Lerp(singleMult, sharpMult, t);
                effectiveDamp = Mathf.Lerp(singleDamp, sharpDamp, t);
            }

            PitchScaler = _driftBaseRotations.x * effectiveMult;
            YawScaler = _driftBaseRotations.y * effectiveMult;
            RollScaler = _driftBaseRotations.z * effectiveMult;
            Grip = effectiveDamp;
        }

        // ----------------------------- Movement Logic -----------------------------
        protected virtual void Pitch()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.YSum * (speed * RotationThrottleScaler + PitchScaler) * TurnScalar * FlightDeltaTime,
                transform.right) * accumulatedRotation;
        }

        protected virtual void Yaw()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.XSum * (speed * RotationThrottleScaler + YawScaler) * TurnScalar * FlightDeltaTime,
                transform.up) * accumulatedRotation;
        }

        protected virtual void Roll()
        {
            if (InputStatus == null || ApplyHeldRoll() || BankIntoTurnSuppressed) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.YDiff * (speed * RotationThrottleScaler + RollScaler) * RollScalar * FlightDeltaTime,
                transform.forward) * accumulatedRotation;
        }

        bool _heldRollActive;
        float _heldRollApplied;

        /// <summary>
        /// Roll as an ANGLE (<see cref="IInputStatus.HoldsRollAngle"/>): the Dolphin's aim on a phone, where
        /// the phone is an augmented-reality window and the hull rolls exactly as far as the phone has turned
        /// since the aim began (Garrett, 2026-10-22: "1 to 1 roll like augmented reality not a control that
        /// sends the vessel into a roll"). Each frame applies the change in the held angle to the COMMAND
        /// only; the hull follows through the touch nose lag (<see cref="NoseFollowFraction"/>,
        /// <c>TouchControlProfiles.noseFollowPerSecond</c>, 9/s: 0.11 s), which filters the attitude
        /// sensor's jitter and still settles on exactly the phone's angle (Garrett, 2026-10-23: "have the
        /// dolphin's 1:1 roll accept a bit of this smoothing since i did notice a slight jitter"). It
        /// first wrote the step into the hull too, for zero lag, and the sensor noise reached the
        /// hard-attached camera unfiltered. Letting go keeps the roll where it is. Returns true while the
        /// angle is held, so the rate roll stands down.
        /// </summary>
        bool ApplyHeldRoll()
        {
            if (!InputStatus.HoldsRollAngle)
            {
                _heldRollActive = false;
                return false;
            }

            // The angle is measured from where the phone was when the hold began, so the hull's roll at
            // that moment is zero on the same scale.
            if (!_heldRollActive)
            {
                _heldRollActive = true;
                _heldRollApplied = 0f;
            }

            float step = Mathf.DeltaAngle(_heldRollApplied, InputStatus.HeldRollDegrees);
            _heldRollApplied += step;

            // An ability that owns the roll axis still owns it; the phone's turn is consumed, not stored.
            if (BankIntoTurnSuppressed || step == 0f) return true;

            // Clockwise from behind is a negative angle about forward (Euler(0, 0, 90) * up = left).
            var turn = Quaternion.AngleAxis(-step, transform.forward);
            accumulatedRotation = turn * accumulatedRotation;
            return true;
        }

        protected float CurrentBoostAmount()
        {
            float boostAmount = 1f;
            if (VesselStatus.IsBoosting)
                // Element → boost speed, per hull, via this prefab's own BoostSpeedMultiplier.
                // Exactly 1x (and arithmetically a no-op) on every hull that leaves it disabled.
                boostAmount = VesselStatus.BoostMultiplier
                              * BoostSpeedMultiplier.EvaluateLive(VesselStatus);

            if (VesselStatus.IsChargedBoostDischarging)
                boostAmount *= VesselStatus.ChargedBoostCharge;

            return boostAmount;
        }

        /// <summary>
        /// The throttle STICK, as this transformer reads it. The fleet default is the raw dual-stick
        /// speed axis <c>XDiff</c>, which lives in <b>[0, 1]</b> — so the default hull can be asked
        /// for anything from a dead stop to full cruise and never for reverse.
        ///
        /// It is a seam rather than an inlined read because "how far is the pilot pushing" and
        /// "what cruise does that buy" are two different questions, and only the first one differs
        /// per hull. A transformer that re-centres the axis (<c>GunVesselTransformer</c>, whose
        /// throttle is SIGNED about the stick's rest so pulling back means reverse) overrides this
        /// and inherits the formula below unchanged — rather than re-typing
        /// <c>axis × scaler × multiplier × boost + minimum</c>, which is the shape that drifts the
        /// first time one of those four terms is retuned.
        ///
        /// <b>A negative axis is a REVERSE command</b>, and <see cref="MinimumSpeed"/> is added to
        /// the SIGNED result — so a hull authoring a non-zero floor can never fully reverse. That
        /// is coherent rather than a gap: <c>MinimumSpeed</c> is the statement "this hull cannot
        /// stop", and a hull that cannot stop has no business backing up.
        /// </summary>
        protected virtual float ThrottleAxis => InputStatus.XDiff;

        /// <summary>
        /// Whether this transformer's <see cref="ThrottleAxis"/> can command a NEGATIVE cruise —
        /// i.e. whether this hull flies backwards. False for the whole fleet bar the Urchin.
        ///
        /// Read by the two places that must behave differently for such a hull and cannot infer it
        /// from a single frame's numbers: the terminal brake (which must mirror, rather than clamp
        /// a reversing vessel to a stop at zero) and <see cref="VesselJet"/> (which turns a hull's
        /// plumes around when it travels backwards). Deliberately a CODE property and not a
        /// serialized field: it is a property of the flight model a hull runs, so it must be true
        /// on a remote replica — where the transformer is switched off and never writes anything —
        /// and it must not be authorable onto a hull whose <see cref="ThrottleAxis"/> cannot
        /// actually go negative.
        /// </summary>
        public virtual bool CanReverse => false;

        /// <summary>The steady-state cruise speed the smoothed `speed` field is moving toward
        /// this frame — throttle × boost + minimum. Single source of the formula for
        /// <see cref="AdvanceSpeed"/> in every transformer.</summary>
        protected virtual float ComputeThrottleTarget()
            => ThrottleAxis * ThrottleScaler * ThrottleScalerMultiplier.EvaluateLive(VesselStatus) * CurrentBoostAmount()
               + MinimumSpeed;

        /// <summary>
        /// The steady-state cruise speed this transformer is heading for RIGHT NOW, virtual so a
        /// subclass that overrides the formula (<c>SingleStickVesselTransformer</c>) answers for
        /// itself. Exposed because an ability that regulates speed has to know which way it is
        /// going — the Rhino's graded ramp picks its acceleration rate off <c>target >= speed</c>
        /// — and a second copy of `throttle x scaler x boost + minimum` in an executor would be
        /// wrong on whichever vessel adopts that ability next.
        /// </summary>
        public float CurrentThrottleTarget => ComputeThrottleTarget();

        /// <summary>
        /// The scalar flight model's tracked cruise speed - the value <see cref="StepTowardTarget"/>
        /// steps toward <see cref="CurrentThrottleTarget"/> - BEFORE the impact slow, the warp field
        /// and flight time scale reach it. <c>VesselStatus.Speed</c> is the published speed after
        /// all of those, so an ability asking "is my speed below its target?" must ask this one.
        /// </summary>
        public float TrackedSpeed => speed;

        float _speedTrackingRate;

        /// <summary>Put the cruise speed into constant-rate tracking: instead of the default
        /// exponential lerp, speed moves toward the throttle target at a fixed
        /// <paramref name="unitsPerSecond"/> — a linear ramp with a steady, readable slope.
        /// Used by ramp boosts (e.g. the Rhino's full-speed-straight run) for constant
        /// acceleration up and, with a higher rate, the fast return down after release.
        /// Auto-reverts to the normal smoothing once the speed lands on the target.</summary>
        public void SetSpeedTrackingRate(float unitsPerSecond)
            => _speedTrackingRate = Mathf.Max(0f, unitsPerSecond);

        /// <summary>
        /// One frame of tracking from <paramref name="current"/> toward <paramref name="target"/> —
        /// constant-rate while a tracking rate is set (see <see cref="SetSpeedTrackingRate"/>),
        /// exponential lerp otherwise. Returns the new value rather than writing anything, because
        /// BOTH flight models step through here: the scalar path applies it to
        /// <see cref="speed"/>, the vector path to the velocity's nose component. That shared call
        /// is what makes the no-drift identity an identity instead of a coincidence.
        ///
        /// The tracking rate is cleared ONLY on landing, and left completely alone otherwise — the
        /// Rhino's ramp boost latches it across frames and a mid-ramp boost must resume, so this
        /// must never consume it speculatively.
        /// </summary>
        protected float StepTowardTarget(float current, float target, float dt)
        {
            // A held drift pins the smoothed cruise speed at the value the vessel carried in:
            // the caller still computes a throttle target, it simply never reaches `speed` -
            // which IS what "the throttle is disabled during the drift" means mechanically.
            // This lives here rather than in ComputeThrottleTarget because AdvanceSpeed is the
            // one path every transformer's MoveShip runs through, so a subclass that overrides
            // the target (SingleStickVesselTransformer) is covered without knowing about drift.
            // _speedTrackingRate is deliberately left alone: a ramp boost that was mid-ramp
            // resumes on release instead of being silently consumed by the pinned value.
            //
            // MERGE NOTE: upstream authored this against the older void `AdvanceSpeed`, which
            // assigned `speed` and returned. This method is now the shared pure step BOTH flight
            // models run through, so the pinned value is RETURNED rather than written — writing
            // the field here would have left the vector model integrating a velocity whose
            // magnitude nothing had agreed to. The vector model's equivalent of this hold is
            // `DriftThrottlePolicy.Locked`, which stops nose acceleration for the drift's
            // duration; a vessel should author one or the other, not both.
            if (_driftSpeedHeld)
                return _heldDriftSpeed;

            if (_speedTrackingRate > 0f)
            {
                float next = Mathf.MoveTowards(current, target, _speedTrackingRate * dt);
                if (Mathf.Approximately(next, target))
                    _speedTrackingRate = 0f;
                return next;
            }

            // The exponential owns the whole fall except its last stretch, where it stops
            // arriving. A zero target is the pilot asking for a STOP, so that stretch gets a
            // constant rate that actually lands on 0 - see MinimumThrottleBrake for why this is
            // in the shared step rather than a third per-vessel copy of the same idea.
            float stepped = Mathf.Lerp(current, target, LERP_AMOUNT * dt);
            return MinimumThrottleBrake.Apply(
                stepped, current, target,
                MinimumThrottleBrake.RateFor(ThrottleScaler, minimumThrottleBrakeSeconds), dt,
                symmetric: CanReverse);
        }

        /// <summary>Advance the smoothed cruise speed one frame toward
        /// <paramref name="target"/>. Scalar path only.</summary>
        protected void AdvanceSpeed(float target)
            => speed = StepTowardTarget(speed, target, Time.deltaTime);

        // ----------------------------- Vector flight model -----------------------------

        /// <summary>World-space momentum. Authoritative only while <c>vectorFlightModel</c> is on;
        /// <see cref="speed"/> and <c>VesselStatus.Course</c> are then derived from it every
        /// frame (and <see cref="speed"/> is still published, because the fleet's rotation math
        /// reads it as <c>speed * RotationThrottleScaler</c>).</summary>
        Vector3 _velocity;
        float _lastPublishedSpeed;
        Vector3 _lastPublishedCourse;
        bool _vectorSeeded;

        /// <summary>How strongly this frame's travel is a drift: 0 outside the drift window,
        /// rising to 1 at full analog trigger. Shared by both models so the drift blend and the
        /// overshoot ceiling can never disagree about whether a drift is happening.</summary>
        protected float DriftBlend01()
            => VesselStatus != null && (VesselStatus.IsDrifting || _driftEaseOutPending) && _hasDriftBase
                ? Mathf.Clamp01(_frameTriggerSum)
                : 0f;

        /// <summary>
        /// Speed gained along the NOSE this frame (world units, already multiplied by dt). This is
        /// the ONLY thing a vessel's flight policy has to supply — everything else about the
        /// vector model (grip, publishing, the modifier channels, integration, external-write
        /// re-seeding) is owned here.
        ///
        /// Base policy: track <see cref="ComputeThrottleTarget"/> proportionally, exactly as the
        /// scalar path does, but measured along the nose instead of along the travel direction.
        /// <see cref="DriftThrottlePolicy.Locked"/> returns 0 for the drift's duration.
        /// </summary>
        protected virtual float ComputeNoseAcceleration(float dt)
        {
            if (driftThrottlePolicy == DriftThrottlePolicy.Locked && DriftBlend01() > 0f)
                return 0f;

            float along = Vector3.Dot(_velocity, transform.forward);
            return StepTowardTarget(along, ComputeThrottleTarget(), dt) - along;
        }

        /// <summary>
        /// Magnitude policy, applied after grip and thrust. Base implementation is the drift
        /// overshoot ceiling and nothing else — deliberately the IDENTITY outside a drift, which
        /// is what keeps the no-drift equivalence exact. Vessels with a real speed model of their
        /// own (the Scarab's release-only drag + hard ceiling) replace it wholesale.
        ///
        /// <b>THE CEILING BOUNDS GAIN — IT MUST NEVER BRAKE.</b> Clamping to
        /// <c>ComputeThrottleTarget() × ceiling</c> outright looks equivalent and is not: a vessel
        /// that ENTERED the drift fast gets slammed down to its current cruise target on the very
        /// first drift frame. That shipped for one round and was exactly the two symptoms reported
        /// on the Dolphin — "loses a ton of speed when the drift is initiated" (its boosted 357
        /// u/s hitting a 55 u/s ceiling, because `ChargeBoostAction.BeginCharge` clears the boost
        /// on drift entry so the target collapses to the unboosted cruise) and "controls its speed
        /// during the drift" (the ceiling tracking `XDiff`, so the scissor throttle moved the
        /// clamp). Taking <c>speedBeforeThrust</c> as a floor makes this bound this frame's
        /// INCREASE only; a fast entry then decays toward the target through
        /// <see cref="ComputeNoseAcceleration"/>, which is where deceleration belongs.
        /// </summary>
        /// <param name="speedBeforeThrust">|velocity| at the top of the frame (grip preserves
        /// magnitude, so this is also the post-grip magnitude).</param>
        protected virtual float ShapeSpeed(float speedNow, float speedBeforeThrust, float dt)
        {
            // Inertia (outside a drift): momentum off the nose plus thrust along it could add up past the target, a
            // speed gain from merely turning. Bound the GAIN to the target (never brake below the entry speed).
            if (DriftBlend01() <= 0f && HasInertialGrip)
                return Mathf.Min(speedNow, Mathf.Max(speedBeforeThrust, ComputeThrottleTarget()));
            if (DriftBlend01() <= 0f) return speedNow;
            float ceiling = Mathf.Max(speedBeforeThrust, ComputeThrottleTarget() * driftOvershootCeiling);
            return Mathf.Min(speedNow, ceiling);
        }

        /// <summary>
        /// World-space velocity change applied this frame by a force that is NOT along the nose —
        /// a chain, a tether, a current. ALREADY MULTIPLIED BY dt, exactly like
        /// <see cref="ComputeNoseAcceleration"/>, so the two read the same way at the call site.
        /// VECTOR MODEL ONLY.
        ///
        /// It exists because the vector model had no door for a lateral force: grip only ever
        /// rotates momentum TOWARD the nose, thrust only ever pushes ALONG it, and
        /// <see cref="ShapeSpeed"/> can change only the magnitude. Anything that has to bend the
        /// path from outside the hull would otherwise have to fork <c>MoveShip</c> — the mistake
        /// that already gives the fleet four transformers.
        ///
        /// Default is exactly <see cref="Vector3.zero"/>, and adding a float zero is an identity
        /// on every component, so every existing vessel is BIT-IDENTICAL.
        ///
        /// <b>A force applied here is rotated back toward the nose by the NEXT frame's grip.</b>
        /// A vessel that needs momentum to persist off-nose must also lower
        /// <see cref="NoseConvergence"/> (or turn the nose with it), or grip erases the force as
        /// fast as it is applied.
        /// </summary>
        /// <param name="velocity">Momentum after grip and nose thrust this frame.</param>
        protected virtual Vector3 ComputeExternalAcceleration(Vector3 velocity, float dt)
            => Vector3.zero;

        /// <summary>
        /// How much of the remaining angle between momentum and the NOSE is closed this frame:
        /// 1 snaps momentum onto the nose outright (the fleet default — you fly where you point),
        /// 0 lets momentum keep whatever direction it has (a pure slide). VECTOR MODEL ONLY.
        ///
        /// The default body is the drift expression this method was extracted from, unchanged, so
        /// every existing vessel is bit-identical: outside a drift it returns 1, and inside one it
        /// blends toward the active tier's authored grip.
        /// </summary>
        protected virtual float NoseConvergence(float dt)
        {
            float driftAmount = DriftBlend01();
            float rest = InertialConvergence(dt);
            return driftAmount > 0f
                ? Mathf.Clamp01(Mathf.Lerp(rest, GripFraction(dt), driftAmount))
                : rest;
        }

        /// <summary>The frame rate the drift-course blend was tuned at: one frame at this rate keeps exactly the analog
        /// drift amount, as the per-frame blend always did.</summary>
        public const float DriftCourseReferenceFps = 60f;

        // The analog drift amount the drift-course blend saw last frame (0 outside a drift): the start of this frame's ramp.
        float _lastDriftCourseAmount;

        /// <summary>The share of the drifted course a frame of <paramref name="dt"/> seconds keeps while the analog drift
        /// amount moves from <paramref name="previousAmount"/> to <paramref name="driftAmount"/> (0..1). The blend
        /// compounds every frame, so it is run as the 60 fps frames this frame stands for: <c>k = ceil(dt × 60 - 0.05)</c>
        /// (a frame within 5% of 1/60 s is one step) sub-steps whose amounts are interpolated along the frame's ramp, each kept to the power <c>dt × 60 / k</c>.
        /// A 60 fps frame keeps exactly <paramref name="driftAmount"/>, as the per-frame blend always did. Pure, for the
        /// tests.</summary>
        public static float DriftCourseShare(float previousAmount, float driftAmount, float dt)
        {
            float a = Mathf.Clamp01(driftAmount);
            if (dt <= 0f) return a;
            float frames = dt * DriftCourseReferenceFps;
            int k = Mathf.Max(1, Mathf.CeilToInt(frames - 0.05f));
            float exponent = frames / k;
            float from = Mathf.Clamp01(previousAmount);
            float share = 1f;
            for (int i = 1; i <= k; i++)
            {
                float ai = Mathf.Lerp(from, a, (float)i / k);
                if (ai <= 0f) return 0f;
                if (ai < 1f) share *= Mathf.Pow(ai, exponent);
            }
            return share;
        }

        /// <summary>True when this hull flies with inertia outside a drift (<see cref="inertialGripAtCruise"/> above 0 on
        /// the vector model): the nose leads and the travel follows.</summary>
        public bool HasInertialGrip => vectorFlightModel && inertialGripAtCruise > 0f;

        /// <summary>The fraction of the nose-ward angle closed this frame OUTSIDE a drift: 1 (snap, the fleet default)
        /// unless <see cref="inertialGripAtCruise"/> is authored, then <c>1 - e^(-grip dt)</c> with the grip lerped from
        /// cruise to <see cref="inertialGripSpeed"/>.</summary>
        float InertialConvergence(float dt)
        {
            if (!HasInertialGrip) return 1f;
            float grip = Mathf.Lerp(inertialGripAtCruise, inertialGripAtSpeed, Mathf.Clamp01(speed / inertialGripSpeed));
            return InertialGripMath.Convergence(grip, dt);
        }

        /// <summary>
        /// Degrees between where the hull points and where it travels (0 when momentum sits on the nose). The
        /// inertia's oversteer and every drift both show here. VECTOR MODEL: read from the momentum vector; scalar: from
        /// Course.
        /// </summary>
        public float SlipDegrees
        {
            get
            {
                Vector3 travel = vectorFlightModel ? _velocity : VesselStatus != null ? VesselStatus.Course : transform.forward;
                return travel.sqrMagnitude > 1e-6f ? Vector3.Angle(transform.forward, travel) : 0f;
            }
        }

        /// <summary>
        /// Add <paramref name="amount"/> u/s to the hull's speed along its travel, never past <paramref name="ceiling"/>
        /// (and never lowering a speed already above it). The speed then decays toward the throttle target at whatever
        /// tracking rate is live, so a kick on a high-inertia hull lasts. The Rhino's Slingshot (Time level 5).
        /// </summary>
        public void KickSpeed(float amount, float ceiling)
        {
            if (amount <= 0f) return;
            float next = Mathf.Max(speed, Mathf.Min(speed + amount, ceiling));
            if (next <= speed) return;
            if (vectorFlightModel)
            {
                Vector3 dir = _velocity.sqrMagnitude > 1e-6f ? _velocity.normalized : transform.forward;
                _velocity = dir * next;
                _lastPublishedSpeed = next;
            }
            speed = next;
        }

        /// <summary>Fraction of the remaining nose-ward angle that grip closes this frame.
        /// Frame-rate independent (<c>1 − e^(−k·dt)</c>) rather than the scalar path's raw
        /// <c>k·dt</c>: at 60 fps the two differ by ~0.4% at the Squirrel's authored grip, so this
        /// does not perturb the tuning, but it stops a frame-rate drop from loosening the back
        /// end. Applies only inside the drift window, so it cannot touch the identity claim.</summary>
        float GripFraction(float dt) => Grip > 0.0001f ? 1f - Mathf.Exp(-Grip * dt) : 0f;

        /// <summary>
        /// Re-aim the momentum vector along <paramref name="direction"/>, preserving its
        /// magnitude. The vector model's counterpart to <see cref="SetInitialSpeed"/>: anything
        /// that legitimately dictates a vessel's TRAVEL direction from outside calls this instead
        /// of writing <c>VesselStatus.Course</c>. (Writing Course still works — see
        /// <see cref="SyncExternalWrites"/> — this is just the explicit door.)
        /// </summary>
        public void SetCourseVelocity(Vector3 direction)
        {
            if (direction.sqrMagnitude < 1e-6f) return;
            Vector3 unit = direction.normalized;
            _velocity = unit * _velocity.magnitude;
            _lastPublishedCourse = unit;
            if (VesselStatus != null) VesselStatus.Course = unit;
        }

        void SeedVectorState()
        {
            if (_vectorSeeded) return;
            _velocity = transform.forward * speed;
            _lastPublishedSpeed = speed;
            _lastPublishedCourse = transform.forward;
            _vectorSeeded = true;
        }

        /// <summary>
        /// Adopt writes that came from OUTSIDE this transformer since our last publish. Two of
        /// them exist and both are load-bearing:
        ///
        /// <b>speed</b> — the menu vessel swap's <see cref="SetInitialSpeed"/> and spawn's
        /// <see cref="ResetTransformer"/> write the scalar directly. Without this a swap would
        /// silently drop the new hull to a dead stop.
        ///
        /// <b>Course</b> — <c>AIPilot</c> writes <c>VesselStatus.Course = desiredDirection</c> at
        /// drift entry, and that write IS the AI's drift: the course locks onto the objective
        /// while the nose swings away, which is how a drifting AI lays trail, skims and fires
        /// along an axis that is not its heading. The scalar path honours it for free by reading
        /// Course back and slerping FROM it; a vector model that derived Course purely from its
        /// own state would overwrite the AI every frame and the manoeuvre would silently stop
        /// working. Detecting it here keeps AIPilot unchanged and keeps the two models' AI
        /// behaviour matched.
        /// </summary>
        void SyncExternalWrites()
        {
            if (!Mathf.Approximately(speed, _lastPublishedSpeed))
            {
                Vector3 dir = _velocity.sqrMagnitude > 1e-6f ? _velocity.normalized : transform.forward;
                _velocity = dir * speed;
                _lastPublishedSpeed = speed;
            }

            Vector3 course = VesselStatus.Course;
            if (course.sqrMagnitude <= 1e-6f) return;
            Vector3 unit = course.normalized;
            if (Vector3.Dot(unit, _lastPublishedCourse) < 0.99999f)
            {
                _velocity = unit * _velocity.magnitude;
                _lastPublishedCourse = unit;
            }
        }

        protected virtual void MoveShip()
        {
            if (VesselStatus == null || InputStatus == null) return;

            if (vectorFlightModel) MoveShipVector();
            else MoveShipScalar();
        }

        void MoveShipVector()
        {
            // The flight's own clock (a time warp scales the path's RATE, never its shape).
            float dt = FlightDeltaTime;
            SeedVectorState();
            SyncExternalWrites();

            // 1) GRIP — momentum rotates back onto the nose. Outside a drift this snaps outright
            //    (convergence 1); inside one it closes only as fast as the active drift tier's
            //    authored grip allows (0 = never, a pure frozen slide).
            //
            //    GRIP RUNS BEFORE THRUST, AND THE ORDER IS LOAD-BEARING. Thrust-then-grip leaves
            //    |v| = sqrt(s² + d² + 2sd·cosθ) for a frame in which the nose turned by θ, which
            //    is *not* the scalar model's s + d — the no-drift equivalence would then hold only
            //    while flying dead straight, and drift by a second-order term whenever the vessel
            //    turned. Resolving grip first makes v exactly forward·s before thrust is measured,
            //    so the identity is unconditional instead of approximate. It is also the more
            //    honest physics: this frame's thrust should not itself be rotated by this frame's
            //    grip.
            float speedNow = _velocity.magnitude;
            if (speedNow > 1e-4f)
            {
                float convergence = NoseConvergence(dt);
                _velocity = Vector3.Slerp(_velocity / speedNow, transform.forward, convergence) * speedNow;
            }
            else
            {
                _velocity = Vector3.zero;
            }

            // 2) THRUST ALONG THE NOSE — never along the current course. This one line is the
            //    whole point of the model: mid-drift the engine pushes where you POINT, so aiming
            //    out of a slide and squeezing is how you recover.
            _velocity += transform.forward * ComputeNoseAcceleration(dt);

            // 2b) EXTERNAL FORCE — the one thing thrust and grip together cannot express: a pull
            //     that is not along the nose (the Thresher's chain). Zero for every vessel that does
            //     not override it, and adding an exact zero leaves _velocity bit-identical.
            _velocity += ComputeExternalAcceleration(_velocity, dt);

            // 3) Magnitude policy (drift overshoot ceiling; the Scarab replaces this entirely).
            //    speedNow is still the pre-thrust magnitude here — grip preserves magnitude — and
            //    the ceiling needs it as a floor so it can only bound GAIN, never brake.
            speedNow = ShapeSpeed(_velocity.magnitude, speedNow, dt);
            _velocity = speedNow > 1e-4f ? _velocity.normalized * speedNow : Vector3.zero;

            // `speed` stays the fleet's API — the rotation scalers read it — so it tracks the
            // vector's magnitude exactly.
            speed = speedNow;
            _lastPublishedSpeed = speedNow;

            // Modifier channels are UNCHANGED by the flight model and must stay live during a
            // drift: throttleMultiplier is how a danger prism slows you and velocityShift is how
            // knockback moves you. Freezing either while drifting would make a drifting vessel
            // immune to danger prisms — a locked-design violation wearing a feel change's costume.
            float effectiveSpeed = speedNow * throttleMultiplier;

            if (toggleManualThrottle)
                effectiveSpeed = Mathf.Lerp(0, effectiveSpeed, InputStatus.Throttle);

            // Warp field: see MoveShipScalar.
            float warp = WarpFieldRuntime.ScaleAt(transform.position);
            effectiveSpeed *= warp;

            // The REAL speed: what the hull covers per second of the world's clock.
            VesselStatus.Speed = effectiveSpeed * Mathf.Max(0f, FlightTimeScale);
            VesselStatus.Course = speedNow > 1e-4f ? _velocity / speedNow : transform.forward;
            _lastPublishedCourse = VesselStatus.Course;

            transform.position += (effectiveSpeed * VesselStatus.Course + velocityShift * warp) * dt;
        }

        void MoveShipScalar()
        {
            // Smooth throttle speed calculation
            AdvanceSpeed(ComputeThrottleTarget());

            // Modifiers scale this frame's output speed only. Multiplying into the
            // persistent smoothed `speed` field compounds the modifier every frame,
            // saturating any sub-1 multiplier to a near-stop within a few frames -
            // which makes modifier strength untunable (a 0.5 floor and a 0.0 floor
            // both collapse to ~zero).
            float effectiveSpeed = speed * throttleMultiplier;

            // The manual-throttle channel is a throttle too, so a held drift silences it as well;
            // its contribution at the moment of capture is already folded into the held value.
            if (toggleManualThrottle && !_driftSpeedHeld)
                effectiveSpeed = Mathf.Lerp(0, effectiveSpeed, InputStatus.Throttle);

            // Drift course: blend between "go forward" and "drift course" based on analog intensity
            if ((VesselStatus.IsDrifting || _driftEaseOutPending) && _hasDriftBase)
            {
                float driftAmount = Mathf.Clamp01(_frameTriggerSum);

                // Compute the drifted course (slow convergence toward facing direction)
                Vector3 driftedCourse = Grip > 0.001f
                    ? Vector3.Slerp(VesselStatus.Course, transform.forward,
                        Grip * Time.deltaTime).normalized
                    : VesselStatus.Course;

                // Blend: at driftAmount 0, Course = forward (no drift feel);
                // at driftAmount 1, Course = fully drifted. The blend compounds every frame, so it runs as the 60 fps
                // frames it was tuned at (DriftCourseShare): a per-frame share pulled the course onto the nose
                // twice as hard at 60 fps as at 30 during the 83 ms trigger ramp, so an AI commit drift kept its
                // locked course 2-5x longer on a 30 fps device (the Dolphin read 2x the Brood Rush field there).
                VesselStatus.Course = Vector3.Slerp(transform.forward, driftedCourse, DriftCourseShare(_lastDriftCourseAmount, driftAmount, Time.deltaTime));
                _lastDriftCourseAmount = driftAmount;
            }
            else
            {
                VesselStatus.Course = transform.forward;
                _lastDriftCourseAmount = 0f;
            }

            // A REVERSING vessel publishes a POSITIVE Speed and a REVERSED Course — never a
            // negative Speed. `speed` is signed internally because that is the only way the
            // smoothed cruise field can travel continuously through zero, but the two things the
            // rest of the game reads are a MAGNITUDE and a DIRECTION OF TRAVEL, and it reads them
            // separately as often as it reads them together:
            //
            //   * `Course * Speed` is the true world velocity either way — inherited projectile
            //     velocity, debris impulse, an AI's lead on a rival. Both splits get this right.
            //   * `Speed` ALONE is a magnitude everywhere it is read on its own: the speed
            //     tunnel's absolute FOV mapping, `wavelength / Speed` trail spacing, the
            //     spawner's `Speed > 3` gate, telemetry. A negative would break every one of them.
            //   * `Course` ALONE is where the vessel is HEADING: `TrailFollower` latches its grind
            //     direction from it, and the prism spawner lays along it. A reversing Urchin's
            //     wake therefore extends out past its own nose, and backing into a ribbon latches
            //     the grind going the way the hull is actually travelling — both emergent, with
            //     nothing in either system taught about reverse.
            //
            // Unreachable for every hull that cannot command reverse: `speed` tracks a target that
            // is never negative and starts from zero, and `throttleMultiplier` is clamped
            // non-negative — so this branch is a provable no-op for the rest of the fleet.
            if (effectiveSpeed < 0f)
            {
                effectiveSpeed = -effectiveSpeed;
                VesselStatus.Course = -VesselStatus.Course;
            }

            // Warp field (Docs/WARP_FIELD.md): the vessel is warp-sized here, so it travels in
            // warp-sized lengths — its output speed and its additive velocity channel (knockback,
            // a black hole's pull) both scale, and in its own frame nothing changed. The internal
            // `speed` stays unwarped: the turn scalers read it, and angles are scale-free. The
            // PUBLISHED Speed is the warped world speed, which is what replicates and what the
            // trail's wavelength timing divides by. Exactly 1 with no field.
            float warp = WarpFieldRuntime.ScaleAt(transform.position);
            effectiveSpeed *= warp;

            VesselStatus.Speed = effectiveSpeed;

            transform.position += (effectiveSpeed * VesselStatus.Course + velocityShift * warp) * Time.deltaTime;
        }

        // ----------------------------- Modifiers -----------------------------
        public void ModifyThrottle(float amount, float duration)
        {
            ThrottleModifiers.Add(new ShipThrottleModifier(amount, duration, 0));
        }

        private void ApplyThrottleModifiers()
        {
            float accumulatedThrottleModification = 1f;

            for (int i = ThrottleModifiers.Count - 1; i >= 0; i--)
            {
                var modifier = ThrottleModifiers[i];
                modifier.elapsedTime += Time.deltaTime;
                ThrottleModifiers[i] = modifier;

                if (modifier.elapsedTime >= modifier.duration)
                {
                    ThrottleModifiers.RemoveAt(i);
                    if (ThrottleModifiers.Count == 0 && VesselStatus.IsSlowed)
                    {
                        VesselStatus.IsSlowed = false;
                        Vessel.RemoveSlowedShipTransformFromGameData();
                    }
                }
                else if (modifier.initialValue < 1f)
                {
                    accumulatedThrottleModification *= Mathf.Lerp(modifier.initialValue, 1f, modifier.elapsedTime / modifier.duration);
                    // On the TRANSITION only: the add is a ServerRpc + ClientRpc broadcast, and
                    // it used to go out every frame for as long as the slow lasted.
                    if (!VesselStatus.IsSlowed)
                    {
                        VesselStatus.IsSlowed = true;
                        Vessel.AddSlowedShipTransformToGameData();
                    }
                }
                else
                {
                    accumulatedThrottleModification += Mathf.Lerp(modifier.initialValue - 1f, 0f, modifier.elapsedTime / modifier.duration);
                }
            }

            accumulatedThrottleModification = Mathf.Clamp(accumulatedThrottleModification, 0f, speedModifierMax);

            if (accumulatedThrottleModification < 0.001f && VesselStatus.IsSlowed)
            {
                VesselStatus.IsSlowed = false;
                Vessel.RemoveSlowedShipTransformFromGameData();
            }

            throttleMultiplier = Mathf.Max(accumulatedThrottleModification, 0f);

            // Edge-triggered, like the body flare: FlareEngine/StopFlareEngine used to write through
            // SkinnedMeshRenderer.materials[3], which allocated the array (and instanced the
            // materials) on every call - and this ran every frame for every flying hull. They now
            // write a per-slot property block, and only on a change (VesselAnimation.ApplyFlare).
            bool engineFlaring = throttleMultiplier > 1f;
            if (engineFlaring != _engineFlaring)
            {
                if (engineFlaring) VesselStatus.VesselAnimation?.FlareEngine();
                else VesselStatus.VesselAnimation?.StopFlareEngine();
                _engineFlaring = engineFlaring;
            }
        }

        /// <param name="translationRestricted">While true, every modifier still ages out, but
        /// only those flagged <see cref="ShipVelocityModifier.ignoresTranslationRestriction"/>
        /// contribute displacement.</param>
        private void ApplyVelocityModifiers(bool translationRestricted = false)
        {
            Vector3 accumulatedVelocity = Vector3.zero;
            float ceiling = velocityModifierMax;

            for (int i = VelocityModifiers.Count - 1; i >= 0; i--)
            {
                var modifier = VelocityModifiers[i];
                modifier.elapsedTime += Time.deltaTime;
                VelocityModifiers[i] = modifier;

                if (modifier.elapsedTime >= modifier.duration)
                    VelocityModifiers.RemoveAt(i);
                else if (!translationRestricted || modifier.ignoresTranslationRestriction)
                {
                    accumulatedVelocity += ((Mathf.Cos(modifier.elapsedTime * Mathf.PI / modifier.duration) / 2) + 1) * modifier.initialValue;
                    // A live modifier may RAISE the shared ceiling (ShipVelocityModifier.ceiling).
                    if (modifier.ceiling > ceiling) ceiling = modifier.ceiling;
                }
            }

            velocityShift = Vector3.ClampMagnitude(accumulatedVelocity, ceiling);

            var sqrMag = velocityShift.sqrMagnitude;

            if (sqrMag > 0.01f)
            {
                VesselStatus.VesselAnimation?.FlareBody(sqrMag / 4000);
                _bodyFlaring = true;
            }
            else if (_bodyFlaring)
            {
                // Edge-triggered on the way DOWN only: StopFlareBody writes through
                // `renderer.materials[0]`, which clones the material and allocates the array on
                // every call. Harmless-looking when this method only ran while flying, but it
                // now also runs for a stopped vessel, so pay it once per flare→rest transition.
                // Seeded true so the first pass still normalizes the material exactly as before.
                VesselStatus.VesselAnimation?.StopFlareBody();
                _bodyFlaring = false;
            }
        }

        public void TranslateShip(Vector3 nudgeVector)
        {
            transform.position += nudgeVector;
        }

        public void ModifyVelocity(Vector3 amount, float duration)
            => ModifyVelocity(amount, duration, false);

        /// <param name="ignoresTranslationRestriction">Opt this displacement out of the
        /// <c>IsTranslationRestricted</c> hold (see
        /// <see cref="ShipVelocityModifier.ignoresTranslationRestriction"/>). Reserved for
        /// dodges that must remain available in a stance that pins the vessel — do not set it
        /// to make an ordinary ability work while stopped.</param>
        public void ModifyVelocity(Vector3 amount, float duration, bool ignoresTranslationRestriction)
            => ModifyVelocity(amount, duration, ignoresTranslationRestriction, 0f);

        /// <param name="ceiling">Raise the velocity ceiling to this many u/s while this
        /// displacement lives (see <see cref="ShipVelocityModifier.ceiling"/>); 0 or anything
        /// under the vessel's own ceiling leaves that ceiling in charge.</param>
        public void ModifyVelocity(Vector3 amount, float duration, bool ignoresTranslationRestriction, float ceiling)
        {
            VelocityModifiers.Add(new ShipVelocityModifier(amount, duration, 0, ignoresTranslationRestriction,
                                                           Mathf.Max(0f, ceiling)));
        }

        /// <summary>The ceiling every displacement shares unless a live one raises it
        /// (<see cref="ShipVelocityModifier.ceiling"/>), u/s.</summary>
        public float VelocityModifierCeiling => velocityModifierMax;

        /// <summary>
        /// The hull's unboosted full-throttle speed, u/s: <see cref="MinimumSpeed"/> + <see cref="ThrottleScaler"/>
        /// (the fleet table's "cruise" for every hull whose speed comes from its throttle). A
        /// yardstick for anything that must feel the same to a slow hull and a fast one — a black
        /// hole's felt pull is measured in it (Docs/BLACK_HOLE.md §12).
        /// </summary>
        public float CruiseSpeed => Mathf.Max(0f, MinimumSpeed) + Mathf.Max(0f, ThrottleScaler);
    }
}
