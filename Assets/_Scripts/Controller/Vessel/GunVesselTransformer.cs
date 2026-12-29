using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Urchin's flight model: ordinary free flight until it latches onto a prismscape,
    /// then a RIDE whose form follows the prismscape's DIMENSION
    /// (<see cref="PrismscapeDimension"/>):
    ///
    ///  * 1D trail  → GRIND the ribbon (<see cref="TrailFollower"/> is the centerline
    ///    kernel). Trail prisms are authored with Z PARALLEL to the trail. The hull rides ON
    ///    the trail and its ATTITUDE IS ENTIRELY THE PILOT'S - roll, yaw and pitch all run
    ///    exactly as in free flight, which is the shape the original shipped with
    ///    (<c>GunShipController.Slide</c>). Only the throttle is re-purposed: signed speed
    ///    along the ribbon, with forward/reverse resolved from the pilot's facing against the
    ///    trail axis (the original's dot-product scheme). Because the hull's forward IS the
    ///    rail while riding, an ordinary roll already spins the pilot around the trail - no
    ///    positional orbit is needed, and imposing one swung the hull bodily on a curve.
    ///  * 2D surface (and the boundary of a 3D volume, which is locally the same thing) →
    ///    ROLL across the aggregate surface, marble-madness style
    ///    (<see cref="BlockscapeFollower"/>). Gyroid and Schwarz-P prisms are authored with Z
    ///    ORTHOGONAL to the surface, so the ride follows a smoothed plane over those normals
    ///    with momentum - and running off a sheet's edge WRAPS around the rim onto the other
    ///    side. Attitude is the PILOT'S here too: the surface constrains POSITION, never
    ///    aim. The rider must never feel a prism's edges or the gaps between prisms.
    ///
    /// Round 4 of the Urchin Controls Lab (Garrett 2026-12-13: "rails are fast, surfaces are fun, and volumes are
    /// closer to flying") makes the three dimensions three separately tuned experiences, each switchable back:
    /// a rail flown the SAME AS FLYING with curve carry, carve and rounded corners (<see cref="RailControl"/>), a 2D
    /// HALF-PIPE (<see cref="PrismscapeHalfPipe"/>) and 3D GUIDED FLIGHT (<see cref="PrismscapeCurrent"/>), with a
    /// flora plant ridden as the dimension most of its prisms read as (<see cref="PrismscapeScape"/>).
    ///
    /// Attaching is two flags and no reparenting - <c>VesselAttachPrismEffectSO</c> sets
    /// <see cref="IVesselStatus.IsAttached"/> and <c>.AttachedPrism</c> on contact, this
    /// transformer edge-detects them and routes to the follower the prism's topology calls
    /// for. Either way the payoff per prism visited is the same one rule: a destroyed prism
    /// is RESTORED, your own is GROWN (Mass-scaled, shielded at Mass 5), an enemy's is
    /// STOLEN. That is the whole of the original "Trail Rider" ability, now dimension-blind.
    /// </summary>
    public partial class GunVesselTransformer : VesselTransformer
    {
        /// <summary>
        /// The 1D ride kernel - projects ALONG a trail from a block index and supports
        /// reversing. NOT <c>BlockscapeFollower</c>, which crawls FACES and is the 2D kernel;
        /// the two expose near-identical members, which is exactly how the field got silently
        /// pointed at the wrong one during the vessel-layer port.
        /// </summary>
        TrailFollower trailFollower;

        /// <summary>The 2D ride kernel - rolls across prism faces and hops to adjacent
        /// prisms, so a gyroid/Schwarz shell is one continuous floor.</summary>
        BlockscapeFollower surfaceFollower;

        enum RideMode { None = 0, Trail = 1, Surface = 2 }
        RideMode _rideMode;

        /// <summary>
        /// True while the vessel is RIDING a prismscape: attached, with a live ride kernel under
        /// it. False in free flight, and false the moment a launch off a ribbon's end or a Slip
        /// clears the attach flags — the next <see cref="MoveShip"/> ends the ride, so this reads
        /// "attached and not flying" with no extra state. Read by <see cref="PrismCradleSource"/>
        /// (Docs/PRISM_ANIMATION.md §4.7.2), which is why it is a property and not a peek at the
        /// attach flag: <c>VesselStatus.IsAttached</c> is set on CONTACT, before the ride is
        /// admitted, and a refused attach clears it again on the same frame.
        /// </summary>
        public bool IsRiding => attached && _rideMode != RideMode.None;

        [Tooltip("Ammo gained per second while riding a prismscape. Doubled on a shielded prism.")]
        [SerializeField] float rechargeRate = .1f;

        public float ProjectileScale = 1f;
        public Vector3 BlockScale = new(4f, 4f, 1f);

        [Tooltip("How much volume a friendly prism gains as you ride over it. Scaled by MASS " +
                 "- the Urchin's Trail Rider ability.")]
        [SerializeField] ElementalFloat growthAmount = new ElementalFloat(1);

        [Tooltip("Signed throttle below this magnitude parks the rider. TrailFollower divides " +
                 "its inter-prism distance by throttle*speed, so a literal zero is an infinite " +
                 "time-to-next-block; and XDiff idles NEAR its rest value, never exactly on it.")]
        [SerializeField] float throttleDeadband = 0.1f;

        [Tooltip("The XDiff value that reads as neutral. XDiff is the dual-stick SPEED axis " +
                 "and RESTS AT 0.5 (GamepadInputStrategy: (right.x - left.x + 2) / 4), not at " +
                 "0 - the 2023 slide was authored against an older input scale and porting its " +
                 "0.2 made a hands-off vessel creep at 37% throttle. Push above this to ride " +
                 "the direction latched at attach, pull below it to back up.")]
        [SerializeField] float throttleRestPosition = 0.5f;

        [Tooltip("TRUE facing hysteresis: the forward/reverse mapping flips only when the " +
                 "pilot's aim crosses to the OTHER side of broadside by at least this much " +
                 "(dot with the ribbon axis). Around a bend the axis sweeps under a steady " +
                 "nose and the dot wanders through zero - a plain re-latch band flipped the " +
                 "ride's direction on every wander, a rapid back-and-forth jitter at the apex. " +
                 "Inside the buffer the latched direction simply holds.")]
        [SerializeField] float facingFlipThreshold = 0.35f;

        [Tooltip("How quickly the hull is drawn onto the rail after latching on (1/s, " +
                 "exponential). The ride sits ON the trail; this only eases the offset the " +
                 "hull had at the moment of contact, so attaching never pops it sideways.")]
        [SerializeField] float railSettleRate = 4f;

        [Tooltip("Extra clearance beyond the prism's surface while grinding, world units. The " +
                 "ride solves the exact distance from the trail axis to the prism's FACE, so " +
                 "this is only the hull's own half-thickness - raise it until the ship reads " +
                 "as sitting ON the trail rather than sunk into it.")]
        [SerializeField] float rideSurfaceClearance = 1.5f;

        [Tooltip("What a REVERSE command in free flight is worth against the same pull forward. " +
                 "1 = exactly symmetric, which is what the RAIL already does (the grind feeds " +
                 "TrailFollower Abs(throttle), so backing up a ribbon is as fast as running it " +
                 "forward) and therefore what 'one throttle mapping' means. Lower it only if " +
                 "reverse reads as too loose in open space - it cannot make the two modes agree " +
                 "and disagree at the same time.")]
        [SerializeField, Range(0f, 1f)] float reverseThrottleScale = 1f;

        [Header("One-thumb sphere (rework rw-urchin-1xe8jv, URCHIN_REWORK.md)")]
        [Tooltip("ON: a human pilot drives forward on RT and reverse on LT (analog, RT - LT), on " +
                 "a trail and off it, and steers off the LEFT STICK ALONE: off a trail it pitches " +
                 "and yaws with no roll input (a sphere does not care about roll); on a trail " +
                 "left/right rolls round the rail and up/down points along it. OFF: the dual-stick " +
                 "XDiff throttle and two-stick steering the Urchin shipped with. The AI flies " +
                 "the same controls (AIPilot writes the triggers and the left stick).")]
        [SerializeField] bool triggerThrottle;

        [Tooltip("One-thumb sphere on a trail: degrees per second the hull rolls round the rail " +
                 "at full left stick, before the speed term. Matches the fleet's roll feel at " +
                 "cruise; raise it if orbiting the rail feels sluggish.")]
        [SerializeField] float railRollRate = 120f;

        [Tooltip("One-thumb sphere on a trail: seconds the camera eases to a new rail pose - when the " +
                 "hull latches on, and when releasing both triggers works out forward and back again " +
                 "from where you face. The hull's camera blend length.")]
        [SerializeField] float railRelatchBlend = 0.35f;

        [Tooltip("ON (the reworked Urchin): a prism you ride grows in PROFILE - wider and taller " +
                 "across the rail - and never longer, so the line you ride stays one clean track. " +
                 "OFF: the authored growth vector, as before the rework.")]
        [SerializeField] bool growProfile;

        [Tooltip("How quickly the grind speed chases the throttle (1/s, exponential) - the " +
                 "rail's WEIGHT. This is what makes letting go coast to a stop, a reversal " +
                 "swing through zero, and a friendly->hostile prism transition read as a " +
                 "deceleration instead of a 15x speed snap.")]
        [SerializeField] float trailInertiaRate = 6f;

        [Tooltip("How fast the speed CARRIED off a ride bleeds back to ordinary cruise " +
                 "(world units per second). This IS the length of the launch, and it is a rate " +
                 "rather than a duration, so it does not scale itself: a friendly grind runs at " +
                 "300 (x1.2 off the end of a ribbon) against a 65 u/s free-flight top, and 36 " +
                 "u/s spends the ~8 seconds getting back to cruise that the feel was tuned to. " +
                 "Left at the old 12 it would have been 25 seconds - a glide the pilot never " +
                 "lands from, which reads as a permanent speed bonus rather than as momentum. " +
                 "It only ever removes EXCESS - a ride slower than the throttle target hands " +
                 "nothing over and the vessel accelerates normally.")]
        [SerializeField] float detachSpeedDecayRate = 36f;

        [Tooltip("What running OUT of ribbon multiplies the grind speed by on the way into free " +
                 "flight. 1 = the old behaviour (leave at exactly the speed you were riding). " +
                 "The kick is along the EXIT TANGENT and nothing else, because every launch in " +
                 "the game is aimed by GEOMETRY - Hijack puts its burrs on the rail-end tangent " +
                 "and Skein's breaks are trimmed to one - so a lateral or vertical impulse would " +
                 "throw the pilot off the very thing the arena aimed them at.")]
        [SerializeField, Min(1f)] float endLaunchSpeedKick = 1.2f;

        [Tooltip("Seconds after launching off the end of a ribbon during which THAT ribbon " +
                 "cannot re-latch the vessel. A curved trail whose end doubles back would " +
                 "otherwise snatch the launch away in the same breath it was granted. Only " +
                 "the ribbon just left is refused - fly straight off one rail into another " +
                 "and the new one takes you immediately.")]
        [SerializeField] float endLaunchReattachGrace = 0.35f;

        /// <summary>How the one-thumb stick works on a rail.</summary>
        public enum RailControl
        {
            /// <summary>The rework's 180-degree arc: stick up/down points the nose along the rail or out from it,
            /// sideways orbits the rail (URCHIN_REWORK.md section 3).</summary>
            Arc = 0,
            /// <summary>The stick pitches and yaws exactly as in flight; the rail carries you, turns you round its
            /// bends and rolls you over its edge when you steer across it (Urchin Controls Lab, Garrett's pick).</summary>
            SameAsFlying = 1,
        }

        /// <summary>How a 2D prismscape is ridden.</summary>
        public enum SurfaceRide
        {
            /// <summary>The marble on the ground prism's plane (<see cref="BlockscapeFollower"/>).</summary>
            Marble = 0,
            /// <summary>The half-pipe marble on the blended floor (<see cref="PrismscapeHalfPipe"/>).</summary>
            HalfPipe = 1,
        }

        /// <summary>How a 3D prismscape is ridden.</summary>
        public enum VolumeRide
        {
            /// <summary>Rolled on its boundary like a surface (the shipped ride).</summary>
            Marble = 0,
            /// <summary>Flown through, the network guiding you subtly (<see cref="PrismscapeCurrent"/>).</summary>
            GuidedFlight = 1,
        }

        [Header("Prismscape rides: rail fast, surface fun, volume guided (Urchin Controls Lab, rounds 2-4)")]
        [Tooltip("How the one-thumb stick works on a rail. Same as flying is the lab's pick.")]
        [SerializeField] RailControl railControl = RailControl.SameAsFlying;

        [Tooltip("Same as flying: how much of the rail's own turn each frame is carried into your nose and up. " +
                 "1 = the rail swings you round its bends and twists and your stick only adds to that; 0 = you steer every bend.")]
        [Range(0f, 1f)] [SerializeField] float railCurveCarry = 1f;

        [Tooltip("Same as flying: degrees per second you roll round the rail when you steer across it while moving " +
                 "(strongest 22.5 degrees off the rail, none along it, none past 45, so aiming wide never carves). 0 = off.")]
        [SerializeField] float railCarveRate = 120f;

        [Tooltip("Same as flying: how fast (1/s) the hull rolls about its own forward to keep its up square to the rail " +
                 "(a one-thumb sphere has no roll input; this is its roll on a rail). Full strength once the nose is " +
                 "railRollAlignFullAt degrees off the rail, nothing looking straight along it. 0 = off.")]
        [SerializeField] float railRollAlignRate = 6f;

        [Tooltip("Degrees the nose must be off the rail for the roll alignment to work at full rate. Below it the " +
                 "roll eases in, so a nose barely off the rail is rolled gently.")]
        [Range(1f, 90f)] [SerializeField] float railRollAlignFullAt = 20f;

        [Tooltip("Rounds the rail prism's cross-section toward a pipe for the ride height, so rolling over an edge " +
                 "never bumps over the corner. 0 = the exact box, 1 = fully round.")]
        [Range(0f, 1f)] [SerializeField] float railCornerRound = 1f;

        [Tooltip("How a 2D prismscape (gyroid, Borromean, Schwarz) is ridden.")]
        [SerializeField] SurfaceRide surfaceRide = SurfaceRide.HalfPipe;

        [Tooltip("The half-pipe's numbers.")]
        [SerializeField] PrismscapeHalfPipe halfPipe = new();

        [Tooltip("How a 3D prismscape (quasicrystal, nested gyroid) is ridden.")]
        [SerializeField] VolumeRide volumeRide = VolumeRide.GuidedFlight;

        [Tooltip("Guided flight's numbers.")]
        [SerializeField] PrismscapeCurrent guidedFlight = new();

        [Tooltip("A flora plant rides as the dimension MOST of its prisms read as, so one plant is one ride. " +
                 "Off: each prism's own reading decides, and a crowded 2D plant can start a 3D ride on some prisms.")]
        [SerializeField] bool routeByPlant = true;

        [Tooltip("Seconds after a surface or volume ride ends before the same scape can start another, so flying off " +
                 "its rim (or out of a volume) is not caught again on the way out.")]
        [SerializeField] float scapeReattachGrace = 0.6f;

        /// <summary>True while the 2D ride is the half-pipe (else the marble).</summary>
        bool _halfPipeOn;

        /// <summary>The scape a surface or volume ride just left, refused until <see cref="_scapeBlockedUntil"/>.</summary>
        object _leftScape;
        float _scapeBlockedUntil;

        /// <summary>Guided flight: whether the volume being flown is the pilot's own.</summary>
        bool _volumeOwned;

        /// <summary>Rail roll alignment: the way it last rolled, which breaks a tie (see
        /// <see cref="PrismscapeRideMath.RollToClearRadians"/>).</summary>
        int _railRollSide = 1;

        /// <summary>Curve carry: the rail's axis last frame.</summary>
        Vector3 _lastRailAxis;
        bool _hasLastRailAxis;

        /// <summary>The speed a ride handed to free flight, decaying toward the ordinary
        /// throttle target. 0 = nothing carried, and the vessel flies exactly as before.</summary>
        float _carriedSpeed;

        /// <summary>The ribbon a launch just left, refused by <see cref="IsReattachBlocked"/>
        /// until <see cref="_reattachBlockedUntil"/>. Held as a plain reference, never a prism -
        /// the whole ribbon is what must not re-latch, not the one terminal block.</summary>
        Trail _launchedFromTrail;
        float _reattachBlockedUntil;

        /// <summary>
        /// Set by <see cref="LaunchOffRibbonEnd"/>, consumed by the <see cref="EndRide"/> the
        /// NEXT frame runs. One shot, because a ride has exactly one exit method and three ways
        /// to reach it: only running OUT of ribbon is being thrown, and Slip - or a trail cleared
        /// under the rider - is letting go, which should hand over exactly what it was doing.
        /// </summary>
        bool _pendingLaunchKick;

        bool attached = false;
        CameraManager cameraManager;

        /// <summary>The hull's offset from the rail at the moment of contact, decayed to zero
        /// so the ride settles ON the trail without a snap.</summary>
        Vector3 _railOffset;

        /// <summary>+1 when the nose agrees with <see cref="TrailFollower.IndexOrderHeading"/>.
        /// Flips only past <see cref="facingFlipThreshold"/> the other way - hysteresis, so aiming near
        /// broadside cannot flap the throttle mapping.</summary>
        int _facingSign = 1;

        // One-thumb rail aim (URCHIN_REWORK.md section 3): the direction "away from the rail" the
        // hull's up holds, the side the stick's centre looks to (the last roll direction), whether
        // a trigger was held last frame, and when the current ease to a new rail pose ends.
        Vector3 _railRadial = Vector3.up;
        int _railChirality = 1;
        bool _railTriggersHeld;
        float _railBlendEnd;

        /// <summary>The grind's smoothed signed throttle - the rail's momentum.</summary>
        float _grindThrottle;

        [SerializeField] int ammoIndex = 0;

        /// <summary>
        /// ONE throttle mapping, on the rail and off it. <see cref="ReadThrottle"/> is the signed
        /// axis the grind has always run on — rest parks, push forward runs the ribbon, pull back
        /// runs it the other way — and free flight now reads exactly the same stick the same way,
        /// which is the whole of "the Urchin can go backwards while flying".
        ///
        /// <b>This re-centres the forward half as well, and that is the point rather than a side
        /// effect.</b> The base axis is raw <c>XDiff</c> in [0, 1], which rests at 0.5 — so a
        /// hands-off Urchin used to cruise at half throttle (32.5 u/s) and a full pull-back was
        /// the stop. Re-centred, full forward is unchanged at the authored 65 u/s, the CENTRE is
        /// the stop, and the bottom half of the stick — which used to be a long, mushy run of
        /// deceleration into a stop that only existed at the very end of it — is reverse. The
        /// pilot learns one stick, and the answer to "which way does this stick position send me"
        /// stops depending on whether there happens to be a ribbon under the hull.
        ///
        /// The Urchin can afford the centre-stop that falls out of this where most hulls could
        /// not: its <c>DefaultMinimumSpeed</c> is already 0, so a full pull-back has always been a
        /// genuine stop (<see cref="MinimumThrottleBrake"/> lands it), and this only moves WHERE
        /// on the stick that stop lives.
        /// </summary>
        protected override float ThrottleAxis
        {
            get
            {
                float axis = ReadThrottle();
                return axis < 0f ? axis * reverseThrottleScale : axis;
            }
        }

        /// <summary>The Urchin is the one hull whose throttle can command a negative cruise.</summary>
        public override bool CanReverse => true;

        public override void Initialize(IVessel vessel)
        {
            base.Initialize(vessel);
            // One-thumb hull: the touch strategy, the puppetry and the AI all steer it off the left stick.
            if (triggerThrottle) Vessel.VesselStatus.IsSingleStickControls = true;
            cameraManager = CameraManager.Instance;
            trailFollower = GetComponent<TrailFollower>();
            surfaceFollower = GetComponent<BlockscapeFollower>();

            if (!trailFollower)
                CSDebug.LogError(
                    $"{name}: GunVesselTransformer needs a TrailFollower on the same GameObject - " +
                    "without it the vessel can attach to a trail but never move along it.");

            // Detach-first, above any gate: Initialize re-runs on a LIVE component (vessel
            // swap, ownership change) and a stale subscription - or a stale launch - would pay
            // the previous pilot. A carry left standing would hand the incoming pilot a free
            // 300 u/s they never rode for.
            ClearLaunchState();

            if (surfaceFollower)
            {
                surfaceFollower.OnPrismCrossed -= ApplyPrismscapePayoff;
                surfaceFollower.OnPrismCrossed += ApplyPrismscapePayoff;
            }

            // The cradle (Docs/PRISM_ANIMATION.md §4.7.2) is ENSURED here rather than authored on
            // the prefab, so an Urchin cannot be wired without it — the same reasoning as the
            // lockup on every HUD. The component only ever reports while IsRiding, so on a remote
            // replica (transformer inactive, never attaches) it is inert.
            if (!TryGetComponent<PrismCradleSource>(out _))
                gameObject.AddComponent<PrismCradleSource>();
        }

        void OnDisable()
        {
            if (surfaceFollower) surfaceFollower.OnPrismCrossed -= ApplyPrismscapePayoff;
            PathLightOff();
        }

        // The prismscape payoff RESTORES destroyed prisms it rides over (ApplyPrismscapePayoff), so while an Urchin
        // exists PrismRecycler must not hand a dead vessel-trail prism back to the pool (the restore would revive a
        // prism already re-issued elsewhere, and the ride would lose the restorable skeleton it bridges over).
        // Awake/OnDestroy, not OnEnable/OnDisable: a remote replica's transformer is inactive but the replicated
        // ride can still restore, and the hold must be the same on every peer.
        void Awake() => PrismRecycler.AddTrailRestorer();
        void OnDestroy() => PrismRecycler.RemoveTrailRestorer();

        /// <summary>
        /// A respawn / turn reset must not inherit the previous life's launch. `speed` is zeroed
        /// by the base, and a carry left standing would immediately floor the throttle target
        /// back up to a ride speed the new life never earned.
        /// </summary>
        public override void ResetTransformer()
        {
            ClearLaunchState();
            base.ResetTransformer();
        }

        void ClearLaunchState()
        {
            _carriedSpeed = 0f;
            _launchedFromTrail = null;
            _reattachBlockedUntil = 0f;
            _pendingLaunchKick = false;
            _leftScape = null;
            _scapeBlockedUntil = 0f;
            guidedFlight?.Leave();
        }

        /// <summary>
        /// The hull flies the one-thumb sphere (<see cref="triggerThrottle"/>): RT/LT throttle and the
        /// left stick, and nothing else, for a human and the AI alike (Garrett 2026-12-11: "it should
        /// definitely only fly with the controls the vessel has"). AIPilot reads
        /// <see cref="FliesOnTriggers"/> and writes the triggers instead of XDiff.
        /// </summary>
        bool OneThumb => triggerThrottle && InputStatus != null;

        /// <summary>This hull's throttle is RT - LT, not the dual-stick XDiff. AIPilot drives it that way.</summary>
        public bool FliesOnTriggers => triggerThrottle;

        protected override void Pitch()
        {
            if (!OneThumb) { base.Pitch(); return; }
            // Off a trail: the one-thumb pitch (SingleStickVesselTransformer). On a trail: the
            // same stick points the hull along the rail, up one way and down the other; the
            // facing hysteresis below decides which way the throttle runs.
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.y * (speed * RotationThrottleScaler + PitchScaler) * TurnScalar * FlightDeltaTime,
                transform.right) * accumulatedRotation;
        }

        protected override void Yaw()
        {
            if (!OneThumb) { base.Yaw(); return; }
            if (StickRollsRoundRide) return; // left/right is the roll round the ride (Roll)
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + YawScaler) * TurnScalar * FlightDeltaTime,
                transform.up) * accumulatedRotation;
        }

        protected override void Roll()
        {
            if (!OneThumb) { base.Roll(); return; }
            // A sphere takes no roll input in open space, nor on a rail flown the same as flying.
            if (!StickRollsRoundRide || BankIntoTurnSuppressed) return;
            // While riding the hull's forward IS the rail, so a roll about it orbits the rail.
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.x * railRollRate * RollScalar * FlightDeltaTime,
                transform.forward) * accumulatedRotation;
        }

        /// <summary>
        /// True when the one-thumb stick's sideways axis orbits the ride instead of yawing: the rework's arc on a rail,
        /// and the marble on a surface. Same-as-flying rails and the half-pipe keep the stick's yaw.
        /// </summary>
        bool StickRollsRoundRide => IsRiding &&
            ((_rideMode == RideMode.Trail && railControl == RailControl.Arc) ||
             (_rideMode == RideMode.Surface && !_halfPipeOn));

        /// <summary>The half-pipe owns attitude: it reads the stick itself (turn about the floor, look up and down)
        /// and <see cref="Slide"/> applies it, so free flight's rotation passes stand down while it rides.</summary>
        protected override void RotateShip()
        {
            if (attached && _halfPipeOn) return;
            base.RotateShip();
        }

        protected override void MoveShip()
        {
            if (VesselStatus.IsAttached && !attached)
            {
                if (IsReattachBlocked(VesselStatus.AttachedPrism) || !TryBeginRide())
                {
                    // A refused attach must release the flags, or the vessel is stuck in ride
                    // mode with nothing under it and free flight never resumes.
                    VesselStatus.IsAttached = false;
                    VesselStatus.AttachedPrism = null;
                }
                else
                {
                    // The ride owns attitude from here: start it from the hull's ACTUAL pose so
                    // any rotation input accumulated this frame doesn't fire as a turn the
                    // pilot never saw.
                    accumulatedRotation = transform.rotation;

                    if (IsLocalPilotCamera && cameraManager != null)
                    {
                        // Pull the camera in while riding: the prismscape is the thing to
                        // read, and the ride is close-quarters.
                        cameraManager.SetNormalizedCloseCameraDistance(1);
                    }
                }
            }
            else if (!VesselStatus.IsAttached && attached)
            {
                LeaveRide();
            }

            attached = VesselStatus.IsAttached;

            // A follower that let go on its own (its trail was cleared, or its ground prism
            // was destroyed) leaves VesselStatus.IsAttached true, so without this the vessel
            // would ride a null trail: frozen in place, one exception per frame. Hand it back
            // to free flight - through the SAME exit as every other detach, so this one is not
            // the one case that skips the ride teardown: it used to clear the flags and set
            // `attached` false in place, which meant the `else if` above could never fire for
            // it, so _rideMode stayed stale and the ride camera stayed pulled in for the rest
            // of the life. It would also have been the one exit that dropped the speed carry.
            if (attached && _rideMode != RideMode.None && !RideHasGround())
            {
                VesselStatus.IsAttached = false;
                VesselStatus.AttachedPrism = null;
                attached = false;
                LeaveRide();
            }

            if (attached && _rideMode != RideMode.None)
            {
                Slide();
            }
            else
            {
                // Free flight owns the bleed-off. Ticked BEFORE base.MoveShip so the frame the
                // carry expires is the frame the ordinary throttle target takes over.
                TickCarriedSpeed();
                TickGuidedFlight();
                base.MoveShip();
            }

            TickPathLight();
        }

        /// <summary>Routes the attach to the follower the prism's topology calls for.</summary>
        bool TryBeginRide()
        {
            var prism = VesselStatus.AttachedPrism;
            if (!prism) return false;

            // NOT `prism.Trail != null` - `Trail` is the general lay container and the gyroid /
            // Schwarz shells are laid INTO one, so a Trail reference is membership evidence,
            // never shape evidence. The topology read resolves the layer's declared dimension
            // (Trail.Dimension) or, container-less, a spatial census.
            var dimension = routeByPlant ? PrismscapeScape.RideDimensionOf(prism) : PrismscapeTopology.DimensionOf(prism);

            // 0D is NOT rideable. A lone prism has no extent to travel along, and letting one
            // be attachable is how a mis-stamped ribbon (a ring whose prisms lost their
            // container, say) got ridden as a SURFACE - the marble on trail prisms, with its
            // along-z "normal" and free ribbon-hopping. Refusing here means such a prism reads
            // as ordinary mass and the vessel simply flies on; a genuine singleton is rare by
            // construction, since almost all prisms belong to a 1D or 2D lay.
            if (dimension == PrismscapeDimension.Singleton) return false;

            if (dimension == PrismscapeDimension.Trail)
            {
                if (!trailFollower || !trailFollower.Attach(prism)) return false;
                _rideMode = RideMode.Trail;
                guidedFlight.Leave();
                SeedTrailRide();
                return true;
            }

            // 3D, guided: not an attach at all. The hull keeps flying and the network guides it; the contact only
            // starts (or keeps) the guidance and pays the prism it touched. Returning false clears the attach flags.
            if (dimension == PrismscapeDimension.Volume && volumeRide == VolumeRide.GuidedFlight)
            {
                bool fresh = !guidedFlight.Active;
                guidedFlight.Enter(prism);
                // Paid first: the payoff steals what is not yours, so the speed reads what the prism is NOW, the
                // same rule a surface reads after rolling onto a prism.
                ApplyPrismscapePayoff(prism);
                _volumeOwned = prism.Domain == VesselStatus.Domain;
                if (fresh)
                    CSDebug.LogVerbose(CSLogChannel.PrismscapeRide,
                        "[GunVesselTransformer] Guided flight through a Volume prismscape.");
                return false;
            }

            // 2D, the half-pipe (and a 3D volume when volumes ride as surfaces).
            if (surfaceRide == SurfaceRide.HalfPipe)
            {
                Vector3 arrival = VesselStatus.Course * VesselStatus.Speed;
                halfPipe.Begin(prism, transform.position, transform.rotation, arrival);
                _halfPipeOn = true;
                _rideMode = RideMode.Surface;
                guidedFlight.Leave();
                CSDebug.LogVerbose(CSLogChannel.PrismscapeRide,
                    $"[GunVesselTransformer] Half-pipe on a {dimension} prismscape.");
                return true;
            }

            // surfaceRide = Marble: a Surface (and, with volumeRide = Marble, a Volume) rides the
            // shipped face kernel - a Surface ridden ON, a Volume on its boundary, locally the
            // same act. (Singletons were refused above; a SINGLETON must never reach
            // TrailFollower even when it carries a one-block Trail: Trail.Project on a single
            // block has zero inter-block distance and never terminates.)
            if (!surfaceFollower) return false;
            surfaceFollower.Attach(prism);
            _rideMode = RideMode.Surface;
            guidedFlight.Leave();
            CSDebug.LogVerbose(CSLogChannel.PrismscapeRide,
                $"[GunVesselTransformer] Riding a {dimension} prismscape.");
            return true;
        }

        /// <summary>
        /// Seed the ride from the moment of contact: the hull's offset from the rail (decayed
        /// away by <see cref="railSettleRate"/> rather than snapped), the grind throttle from
        /// the stick (so latching on while holding forward carries your speed onto the rail),
        /// and - critically - the facing sign from the direction the follower LATCHED, which
        /// it took from the vessel's COURSE.
        ///
        /// Seeding facing from the nose instead is what made "forward" a coin flip: you fly
        /// INTO a trail, so at the instant of contact the nose is usually across the ribbon,
        /// dot(forward, axis) is near zero, and its sign is noise. Push forward and you were
        /// as likely to be sent back the way you came as onward - which is exactly the
        /// reported "forward swung me around, backward worked better". Taking it from the
        /// latched direction means push-forward-at-attach always means "keep going the way I
        /// was flying", and the hysteresis band then holds that until the pilot genuinely
        /// turns to look the other way.
        /// </summary>
        void SeedTrailRide()
        {
            // _facingSign is "does the NOSE agree with IndexOrderHeading", and the follower's
            // latched Direction is "does TRAVEL agree with it" - the same fact only while the
            // vessel is flying nose-first. Now that it can arrive backwards, the two are composed:
            // nose vs index = (travel vs index) x (nose vs travel).
            //
            // Getting this wrong is invisible on a forward attach and wrong on every reverse one.
            // A pilot backing into a ribbon is holding the stick BACK, the grind reads that as "go
            // opposite my nose", and an uncomposed seed claims the nose already points the way they
            // are travelling - so the rail would fire them off the way they CAME, in the same
            // breath it caught them, while they were still asking to keep backing up. It is the
            // mirror of the defect the seed itself was written to fix (seeding from the nose, where
            // dot(forward, axis) is noise at the moment of contact).
            int noseVsTravel = Vector3.Dot(transform.forward, VesselStatus.Course) < 0f ? -1 : 1;
            _facingSign = (int)trailFollower.Direction * noseVsTravel;
            _grindThrottle = ReadThrottle();
            _railOffset = transform.position - (trailFollower.CenterlinePoint + RideSurfaceOffset());
            _railRadial = transform.up;
            _railChirality = 1;
            _railTriggersHeld = Mathf.Abs(_grindThrottle) > throttleDeadband;
            _railBlendEnd = Time.time + railRelatchBlend;
            _hasLastRailAxis = false;
        }

        /// <summary>
        /// The offset from the ride line out to the ridden prism's SURFACE - what keeps the
        /// hull ON the trail instead of inside it. A single-ribbon wake (the Sparrow's, laid
        /// with no gap to signal a one-thumb vessel) puts its block centres exactly on the ride
        /// line, so riding the line bare buries the ship in every prism it passes through.
        ///
        /// WHICH WAY round the prism is the pilot's ROLL, and it costs no new state: the
        /// direction is the hull's own UP, flattened across the trail. Roll the ship and its up
        /// sweeps around its forward - which while riding IS the trail axis - so the ship walks
        /// around the prism's z axis, belly always toward the rail. Attitude stays entirely the
        /// pilot's (round 11) and POSITION follows from it, so nothing can fight the stick.
        ///
        /// HOW FAR is the exact box cross-section, not a constant: a prism is a scaled cube, so
        /// the distance from its z axis to its face along a direction with axis-components
        /// (u, v) is min(halfX/u, halfY/v). Riding a wide flat trail therefore sits close on
        /// its broad faces and far out at its edges, exactly as a surface should.
        ///
        /// Reads TargetScale (authored), never the live scale, so a block still blooming in -
        /// or one the payoff is GROWING under the rider - cannot drag the ship around.
        /// </summary>
        Vector3 RideSurfaceOffset() => RideSurfaceOffsetFor(trailFollower.AttachedPrism, transform.up, RibbonAxis());

        /// <summary><see cref="RideSurfaceOffset"/> for any prism, hull up and ribbon axis: the path light's ghost
        /// rides the same surface the hull does.</summary>
        Vector3 RideSurfaceOffsetFor(Prism prism, Vector3 up, Vector3 axis)
        {
            if (!prism) return Vector3.zero;

            var t = prism.transform;
            // axis: the TRAIL's direction, not the prism's

            // The hull's own up, flattened across the trail. Degenerate only when the pilot is
            // aiming straight along the rail, where any perpendicular will do.
            Vector3 radial = up - axis * Vector3.Dot(up, axis);
            radial = radial.sqrMagnitude > 1e-6f ? radial.normalized : t.up;

            Vector3 scale = prism.TargetScale;
            if (scale.x <= 0f || scale.y <= 0f) scale = t.localScale;
            Vector3 half = new Vector3(Mathf.Abs(scale.x), Mathf.Abs(scale.y), Mathf.Abs(scale.z)) * 0.5f;

            // Shielded mass is ridden as the CUBOID ITS SHELL IS NESTED IN. Both shield meshes
            // are the box's circumscribing dual - vertices at CIRCUMSCRIBING_SCALE x the box's
            // half-extents - so the factor is read from the generator rather than guessed, and
            // a super-shielded prism's spikes are inside the same envelope.
            var props = prism.prismProperties;
            if (props != null && (props.IsShielded || props.IsSuperShielded))
                half *= OctahedronMeshGenerator.CIRCUMSCRIBING_SCALE;

            // The SUPPORT of the box along the radial: sum of each axis' half-extent times how
            // much that axis leans along the radial. This is the box's silhouette envelope
            // measured in the TRAIL's frame, which is what a rider going around it needs -
            // a prism at a strange angle (a drift block yawed off the ribbon) then reads as
            // effectively WIDER, exactly as its sweep along the trail makes it, and the rider
            // clears it instead of clipping through a corner.
            //
            // Support rather than a literal trail-aligned AABB, because an AABB about an axis
            // is not well defined without arbitrarily choosing which way is "up" around the
            // trail - and the answer would change with that choice. The support needs no such
            // choice, and reduces to exactly the box half-extent for a prism square to the
            // ribbon (the Sparrow case is unchanged).
            //
            // railCornerRound rounds that box's cross-section toward a pipe (0 = the exact box above), so rolling
            // round the rail glides over its edges instead of stepping out over each corner.
            var onAxes = new Vector3(Vector3.Dot(radial, t.right), Vector3.Dot(radial, t.up), Vector3.Dot(radial, t.forward));
            float surface = PrismscapeRideMath.RoundedBoxSupport(half, onAxes, railCornerRound);

            return radial * (surface + rideSurfaceClearance);
        }

        /// <summary>
        /// One-thumb rail facing: while a trigger is held, which way is forward along the rail is
        /// LOCKED, so rolling and pointing never flip the run. On letting go of both triggers it is
        /// worked out again from where the nose points (the stick's sign says which half of the arc
        /// it is on), and the camera eases to the new pose over <see cref="railRelatchBlend"/>.
        /// </summary>
        void UpdateRailFacing(Vector3 axis, bool triggersHeld)
        {
            bool released = _railTriggersHeld && !triggersHeld;
            _railTriggersHeld = triggersHeld;
            if (!released) return;

            float y = InputStatus.EasedLeftJoystickPosition.y;
            if (Mathf.Abs(y) < 0.15f) return; // looking out from the rail: either way is as near
            int faceSign = Vector3.Dot(transform.forward, axis) < 0f ? -1 : 1;
            int sign = y < 0f ? -faceSign : faceSign;
            if (sign == _facingSign) return;
            _facingSign = sign;
            _railBlendEnd = Time.time + railRelatchBlend;
        }

        /// <summary>
        /// One-thumb rail attitude (URCHIN_REWORK.md section 3, confirmed by Garrett 2026-12-11). The
        /// hull's up always points away from the rail. Stick left/right turns that "away" round the
        /// rail (the hull orbits the ribbon; <see cref="RideSurfaceOffset"/> follows the up). Stick
        /// up/down points the nose along a 180-degree arc: full up along the rail the forward way,
        /// full down the other, centre straight out to the side - the side of the last roll
        /// direction (the arc's chirality), chosen only while no trigger is held.
        /// </summary>
        void RailAim(Vector3 axis, float dt)
        {
            Vector2 stick = InputStatus.EasedLeftJoystickPosition;

            Vector3 r = _railRadial - axis * Vector3.Dot(_railRadial, axis);
            if (r.sqrMagnitude < 1e-6f) r = transform.up - axis * Vector3.Dot(transform.up, axis);
            if (r.sqrMagnitude < 1e-6f) r = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right);
            r.Normalize();
            if (!BankIntoTurnSuppressed && stick.x != 0f)
                r = Quaternion.AngleAxis(-stick.x * railRollRate * RollScalar * dt, axis) * r;
            if (!_railTriggersHeld && Mathf.Abs(stick.x) > 0.3f) _railChirality = stick.x > 0f ? 1 : -1;
            _railRadial = r;

            Vector3 along = axis * _facingSign;
            Vector3 side = Vector3.Cross(r, along) * _railChirality;
            float theta = Mathf.Clamp(stick.y, -1f, 1f) * 90f * Mathf.Deg2Rad;
            Vector3 forward = along * Mathf.Sin(theta) + side * Mathf.Cos(theta);
            var target = Quaternion.LookRotation(forward, r);

            float remain = _railBlendEnd - Time.time;
            accumulatedRotation = remain > 0f
                ? Quaternion.Slerp(transform.rotation, target, Mathf.Clamp01(dt / remain))
                : target;
        }

        /// <summary>
        /// The ribbon's axis at the rider, in INDEX ORDER, preferring the CONTINUOUS spline
        /// tangent over the block-to-block central difference.
        ///
        /// <see cref="TrailFollower.IndexOrderHeading"/> is a step function - it only changes
        /// when the block index changes - so transporting the orbit frame against it kicked
        /// the grind once per block, a tick at exactly the trail's periodicity. The follower's
        /// <see cref="TrailFollower.TravelHeading"/> is the Catmull-Rom tangent and IS
        /// continuous through crossings; multiplying by the travel direction re-expresses it
        /// in index order, making it a drop-in with the same sign convention. The dot guard
        /// keeps a stale or reflected tangent from inverting the frame, and the discrete axis
        /// remains the fallback (parked before the first walk, degenerate geometry).
        /// </summary>
        Vector3 RibbonAxis()
        {
            Vector3 discrete = trailFollower.IndexOrderHeading;
            Vector3 travel = trailFollower.TravelHeading;
            if (travel.sqrMagnitude <= 1e-6f) return discrete;

            Vector3 continuous = travel.normalized * (int)trailFollower.Direction;
            return Vector3.Dot(continuous, discrete) > 0f ? continuous : discrete;
        }

        /// <summary>
        /// The 1D ride ran out of ribbon. Clear the attach flags so the next
        /// <see cref="MoveShip"/> ends the ride properly, and fence the ribbon just left so it
        /// cannot immediately re-latch what it just released.
        /// </summary>
        void LaunchOffRibbonEnd()
        {
            _launchedFromTrail = trailFollower ? trailFollower.AttachedTrail : null;
            _reattachBlockedUntil = Time.time + Mathf.Max(0f, endLaunchReattachGrace);
            _pendingLaunchKick = true;

            VesselStatus.IsAttached = false;
            VesselStatus.AttachedPrism = null;
        }

        /// <summary>
        /// True while <paramref name="prism"/> belongs to the ribbon a launch just left and the
        /// grace has not expired. Scoped to that ONE ribbon on purpose: a blanket "no attaching
        /// for N seconds" would also refuse the next rail the pilot aimed for, which is the
        /// manoeuvre the launch exists to enable.
        /// </summary>
        bool IsReattachBlocked(Prism prism)
        {
            if (_leftScape != null && Time.time < _scapeBlockedUntil && PrismscapeScape.InScape(prism, _leftScape))
                return true;
            if (_launchedFromTrail == null || Time.time >= _reattachBlockedUntil) return false;
            return prism && prism.Trail == _launchedFromTrail;
        }

        /// <summary>Refuse <paramref name="scape"/> for <see cref="scapeReattachGrace"/>.</summary>
        void BlockScape(object scape)
        {
            if (scape == null) return;
            _leftScape = scape;
            _scapeBlockedUntil = Time.time + Mathf.Max(0f, scapeReattachGrace);
        }

        /// <summary>
        /// Hand free flight the speed the ride was doing, to be bled off by
        /// <see cref="TickCarriedSpeed"/> rather than snapped away.
        ///
        /// Only EXCESS is carried: a ride slower than what the pilot could fly anyway
        /// (hostile terrain at 20 u/s) hands over nothing, so this can never brake a vessel and
        /// can never be a free speed floor - it is strictly momentum the pilot already had.
        /// </summary>
        void CarrySpeedIntoFreeFlight(float rideSpeed)
        {
            // A new detach REPLACES whatever the last one left bleeding off. A ride writes
            // VesselStatus.Speed authoritatively, so a pilot who launched at 300, brushed a
            // hostile ribbon and crawled at 20 really IS doing 20 when they let go - keeping the
            // old carry would hand back speed the vessel no longer had.
            _carriedSpeed = 0f;

            if (rideSpeed <= 0f || InputStatus == null) return;

            float natural = NaturalForwardTarget;
            if (rideSpeed <= natural) return;

            _carriedSpeed = rideSpeed;
            // Write the smoothed cruise field directly: the whole point is that the handoff is
            // seamless, and letting `speed` lerp UP to the carried value would read as the
            // vessel accelerating after it let go rather than coasting.
            speed = rideSpeed;
        }

        /// <summary>One frame of the bleed-off, at a constant, readable
        /// <see cref="detachSpeedDecayRate"/> u/s rather than an exponential tail that never
        /// quite lands.</summary>
        void TickCarriedSpeed()
        {
            if (_carriedSpeed <= 0f || InputStatus == null) return;

            // Asking to go BACKWARDS forfeits the claim on forward momentum outright. The carry is
            // only ever a FLOOR under the throttle target, so left standing it would keep re-flooring
            // a reverse command for the whole ~8 s of its decay - the pilot pulls back, brakes
            // through zero, and then gets shoved forward again the moment they ease off. The
            // momentum itself is not deleted: it lives in the smoothed `speed` field, which still
            // has to decelerate all the way down and back through zero before the vessel reverses.
            if (base.ComputeThrottleTarget() < 0f)
            {
                _carriedSpeed = 0f;
                return;
            }

            float natural = NaturalForwardTarget;
            _carriedSpeed = Mathf.MoveTowards(_carriedSpeed, natural,
                                              Mathf.Max(0f, detachSpeedDecayRate) * Time.deltaTime);
            if (_carriedSpeed <= natural) _carriedSpeed = 0f;
        }

        /// <summary>
        /// The ordinary throttle target, floored by whatever speed a ride handed over. MAX, not
        /// a replacement: the pilot's throttle takes back over the instant it can beat the
        /// decaying carry, and a boost during the glide is not thrown away.
        /// </summary>
        protected override float ComputeThrottleTarget()
        {
            float natural = base.ComputeThrottleTarget();

            // Guided flight: the more the network carries you, the nearer your speed comes to the terrain's.
            if (guidedFlight != null && guidedFlight.Active)
                natural *= PrismscapeRideMath.GuidedSpeedFactor(guidedFlight.TerrainSpeed(_volumeOwned),
                                                                 DefaultThrottleScaler, guidedFlight.Guidance);

            // A reverse command is never floored by a carry. The carry exists so that letting go of
            // a rail hands the pilot their momentum instead of a stale cruise; a pilot who is
            // actively asking to go the other way is not being cheated of momentum, they are
            // spending it.
            if (natural < 0f) return natural;

            return _carriedSpeed > natural ? _carriedSpeed : natural;
        }

        /// <summary>
        /// The ordinary throttle target as the CARRY sees it - clamped to forward.
        ///
        /// The carry is a forward-momentum ledger and every one of its comparisons ("is the ride
        /// faster than what the pilot could fly anyway", "has the bleed-off landed") is a
        /// magnitude question. Left signed, a decay toward a NEGATIVE target walks the carry down
        /// past zero, where <see cref="TickCarriedSpeed"/>'s own `&lt;= 0` guard freezes it a hair
        /// below zero forever and <see cref="ComputeThrottleTarget"/> then pins the vessel at that
        /// value - a permanent near-stop, arrived at from a feature about going fast.
        /// </summary>
        float NaturalForwardTarget => Mathf.Max(0f, base.ComputeThrottleTarget());

        /// <summary>The one exit from a ride: end it and give the pilot their camera back.</summary>
        void LeaveRide()
        {
            EndRide();
            if (IsLocalPilotCamera && cameraManager != null)
                cameraManager.SetNormalizedCloseCameraDistance(0);
        }

        void EndRide()
        {
            // Momentum outlives the ride. Read BEFORE Detach, which zeroes the follower's own
            // ride speed. Every exit routes through here - running off the end of a ribbon,
            // Slip, a trail that was cleared under the rider - so "an Urchin keeps its speed
            // when it lets go" is one rule with one implementation rather than a property of
            // one particular exit.
            //
            // ...and exactly one of those three is being THROWN rather than letting go, which is
            // the whole of what the kick distinguishes. Consumed here so it cannot survive into
            // a later exit: LaunchOffRibbonEnd already cleared the attach flags, so the next
            // frame's MoveShip lands here and nothing else can get between them.
            float carried = VesselStatus != null ? VesselStatus.Speed : 0f;
            if (_pendingLaunchKick)
            {
                _pendingLaunchKick = false;
                carried *= Mathf.Max(1f, endLaunchSpeedKick);
            }
            CarrySpeedIntoFreeFlight(carried);

            if (trailFollower) trailFollower.Detach();
            if (surfaceFollower) surfaceFollower.Detach();
            if (_halfPipeOn)
            {
                BlockScape(halfPipe.Scape);
                halfPipe.End();
                _halfPipeOn = false;
            }
            _rideMode = RideMode.None;
            _grindThrottle = 0f;

            // Hand free flight the attitude the ride actually left the hull in - during a ride
            // the slerp application keeps accumulatedRotation and the transform close, but a
            // residual gap on detach would fire as an uncommanded turn.
            accumulatedRotation = transform.rotation;
        }

        /// <summary>
        /// The gameplay camera is a SINGLE global rig, so only the machine-local pilot may
        /// move it. Gating on !AutoPilotEnabled alone was not enough: a REMOTE player's Urchin
        /// is not on autopilot either, so every attach/detach they made yanked the local
        /// player's camera in and out.
        /// </summary>
        bool IsLocalPilotCamera =>
            !VesselStatus.AutoPilotEnabled &&
            VesselStatus.Player != null && VesselStatus.Player.IsLocalPilot;

        /// <summary>
        /// True when the ride still has ground under it. A follower can drop its own
        /// attachment (TrailFollower.Detach from HandleOldestRemoved, a cleared trail) without
        /// touching VesselStatus, which would leave Slide() dereferencing a null trail; when
        /// that happens the vessel must fall back to free flight rather than freeze.
        /// </summary>
        bool RideHasGround()
        {
            switch (_rideMode)
            {
                // BlockscapeFollower exposes no IsAttached - its AttachedPrism IS its
                // attachment state, and it goes (fake-)null when the ground prism is
                // destroyed, which is exactly the case this guard exists to catch.
                case RideMode.Trail:   return trailFollower && trailFollower.IsAttached;
                case RideMode.Surface: return _halfPipeOn || (surfaceFollower && surfaceFollower.AttachedPrism);
                default:               return false;
            }
        }

        void Slide()
        {
            float dt = Time.deltaTime;
            float throttle = ReadThrottle();

            // The rail has WEIGHT: the grind speed chases the stick instead of being it, so
            // letting go coasts to a stop, a reversal swings through zero rather than
            // snapping, and a friendly->hostile prism transition (300 -> 20) reads as braking
            // instead of a 15x jolt. The 2D marble already rode on this and it is what made
            // the surface feel right; the rail wants the same.
            if (_rideMode == RideMode.Trail)
                _grindThrottle = Mathf.Lerp(_grindThrottle, throttle, 1f - Mathf.Exp(-trailInertiaRate * dt));
            else
                _grindThrottle = throttle;

            throttle = _rideMode == RideMode.Trail ? _grindThrottle : throttle;
            bool moving = Mathf.Abs(throttle) > throttleDeadband;

            if (_rideMode == RideMode.Trail)
            {
                // ---- The rail grind, restored to the shape the original shipped with
                // (GunShipController.Slide, "When attached move down the direction you are
                // looking"): the hull rides ON the trail and its ATTITUDE IS ENTIRELY THE
                // PILOT'S. Everything the ride imposed on top of that - a positional orbit at
                // a radius, and a per-frame twist dragging the hull's up onto the orbit radial
                // - is gone. Those were an over-literal reading of "roll should rotate them
                // around the trail": while riding, the hull's forward IS the rail, so an
                // ordinary Roll() already spins the pilot around it. The imposed twist instead
                // fought the stick every frame and, on a curving ribbon, swung the hull
                // bodily - which is what "it swung me around" was. ----

                // Which way is "forward"? The pilot's FACING against the ribbon's stable
                // index-order axis - the original's dot-product scheme. The axis never flips
                // with travel (unlike Course), so there is no feedback loop. TRUE hysteresis:
                // the mapping FLIPS only when the aim crosses well past broadside the other
                // way; anywhere inside the buffer the latched direction holds, so a bend
                // sweeping the axis under a steady nose cannot flap the ride.
                Vector3 axis = RibbonAxis();
                bool triggersHeld = OneThumb && Mathf.Abs(ReadThrottle()) > throttleDeadband;
                bool railArc = OneThumb && railControl == RailControl.Arc;
                if (railArc)
                {
                    UpdateRailFacing(axis, triggersHeld);
                }
                else
                {
                    float facingDot = Vector3.Dot(transform.forward, axis);
                    if (_facingSign > 0 ? facingDot < -facingFlipThreshold
                                        : facingDot > facingFlipThreshold)
                        _facingSign = -_facingSign;
                }

                // Direction only re-latches while the smoothed throttle is meaningfully off
                // zero, which is what makes a reversal SWING THROUGH ZERO: the stick flips,
                // the grind coasts down, and the direction changes as it passes through the
                // deadband - not as an instant about-face at whatever speed you were doing.
                // One-thumb: only while a trigger is HELD, so a coast after letting go never
                // reverses when releasing works out forward again (UpdateRailFacing).
                if (moving && (!railArc || triggersHeld))
                {
                    int travelSign = throttle > 0f ? _facingSign : -_facingSign;
                    trailFollower.SetDirection(travelSign > 0
                        ? TrailFollowerDirection.Forward
                        : TrailFollowerDirection.Backward);
                }

                // ALWAYS tick the follower - it owns the ride's speed and therefore the coast.
                // Cutting the call at the deadband (as this did) made releasing the stick a
                // hard stop, which no rail grind should be.
                trailFollower.Throttle = Mathf.Abs(throttle);
                trailFollower.RideTheTrail();               // advances CenterlinePoint, writes Speed + Course

                // Out of rail: LAUNCH. The rest of this frame still runs on the ride (the
                // hull finishes on the terminal block with the pilot's own attitude), and the
                // next MoveShip sees the cleared flags, ends the ride and hands free flight the
                // speed the grind was doing. Course is whatever the last successful projection
                // wrote - the ribbon's own tangent - so the vessel leaves along the rail and
                // then flies its nose, which is what makes aiming the exit a real decision.
                if (trailFollower.ReachedEnd) LaunchOffRibbonEnd();

                // Attitude: EXACTLY free flight's. Roll, yaw and pitch all run untouched, so
                // the pilot aims and rolls while the rail carries them.
                // One-thumb: the stick rolls round the rail and points along the arc instead
                // (RailAim, URCHIN_REWORK.md section 3).
                if (railArc) RailAim(axis, dt);
                else if (OneThumb) RailAssist(axis, dt); // pitch and yaw already ran in RotateShip, as in flight
                else
                {
                    Roll();
                    Yaw();
                    Pitch();
                }

                // Position: on the prism's SURFACE, not buried in its middle. The only thing
                // between the hull and that surface point is the offset it had at the instant
                // of contact, decayed away - so the ride settles onto the trail rather than
                // snapping onto it.
                _railOffset = Vector3.Lerp(_railOffset, Vector3.zero, 1f - Mathf.Exp(-railSettleRate * dt));
                transform.position = trailFollower.CenterlinePoint + RideSurfaceOffset() + _railOffset;
            }
            else if (_halfPipeOn)
            {
                if (!HalfPipeStep(dt, moving ? throttle : 0f)) return;
            }
            else
            {
                // Rolling: the pilot keeps full steering - the surface constrains position,
                // not attitude. These are the same protected rotation passes free flight runs;
                // they accumulate into accumulatedRotation, which the ride applies below
                // exactly the way RotateShip applies it in free flight.
                Roll();
                Yaw();
                Pitch();

                // NO belly alignment. Easing the hull's up onto the surface normal was a
                // per-frame torque the pilot had to hold against - it restricted pitch and
                // roll to the plane and fought the camera, so you could not look and shoot
                // where you pleased. The SURFACE CONSTRAINS POSITION, NEVER ATTITUDE - the
                // same rule the 1D grind arrived at (round 11), for the same reason. Motion
                // still follows the plane, because the crawl direction is the steered forward
                // PROJECTED onto it; aim freely and you simply travel by the component that
                // lies along the surface.

                // SIGNED throttle (pull backs up along the surface), zeroed inside the
                // deadband. The follower ticks EVERY frame regardless: a marble released
                // mid-roll glides to rest through its inertia model - a hard stop here would
                // delete the momentum that makes the ride read as rolling.
                surfaceFollower.Throttle = moving ? throttle : 0f;
                surfaceFollower.RideTheTrail();             // writes Speed (momentum magnitude)
            }

            // Apply the ride attitude the same way free flight's RotateShip applies input
            // attitude. Slide() replaces base.MoveShip entirely, so without this the
            // accumulated rotation is a backlog nothing consumes - the hull never turns during
            // the ride, and detaching slams the whole backlog at once.
            // Through the fleet's one follow rule (no lag for a human pilot, the catch-up cap for a
            // rail that turns the command abruptly; VesselTransformer.NoseFollowFraction).
            // A same-as-flying rail is the exception: RotateShip already turned the hull this frame, and the rail's
            // own turn added since (RailAssist) is applied by the next one, so the nose follows at flight's rate.
            if (!(_rideMode == RideMode.Trail && OneThumb && railControl == RailControl.SameAsFlying))
                transform.rotation = Quaternion.Slerp(transform.rotation, accumulatedRotation,
                                                      NoseFollowFraction(accumulatedRotation, dt));

            // Keep the fleet's smoothed cruise field tracking the ride, so DETACHING hands
            // back a speed that matches what the pilot was doing rather than snapping to a
            // stale cruise. AdvanceSpeed, never ComputeThrottleTarget: AdvanceSpeed is the one
            // path every transformer's MoveShip runs through.
            AdvanceSpeed(VesselStatus.Speed);

            SlideActions();
        }

        /// <summary>
        /// Same-as-flying rail assists (Urchin Controls Lab round 2, Garrett: "make it a little easier to roll over the
        /// edge and around a curve"). CURVE CARRY turns the whole commanded attitude with the rail's own turn since last
        /// frame, so a bend or a helix's twist carries the nose and up with it and the stick only adds to that. CARVE
        /// rolls you round the rail when you steer across it while moving; the ride position follows the hull's up
        /// (<see cref="RideSurfaceOffset"/>), so a held turn walks you over the prism's edge onto the next face. ROLL
        /// ALIGNMENT, between the two, rolls the hull about its own forward so its up stays square to the rail.
        /// </summary>
        void RailAssist(Vector3 axis, float dt) =>
            RailAssistStep(ref accumulatedRotation, ref _lastRailAxis, ref _hasLastRailAxis, ref _railRollSide,
                           axis, _grindThrottle, dt);

        /// <summary>
        /// <see cref="RailAssist"/> on any attitude and assist state: the path light's ghost runs the same assists
        /// on its own copy of them.
        /// </summary>
        void RailAssistStep(ref Quaternion attitude, ref Vector3 lastAxis, ref bool hasLastAxis, ref int rollSide,
                            Vector3 axis, float grindThrottle, float dt)
        {
            if (hasLastAxis && railCurveCarry > 0f)
            {
                var bend = Quaternion.FromToRotation(lastAxis, axis);
                attitude = Quaternion.Slerp(Quaternion.identity, bend, railCurveCarry) * attitude;
            }
            lastAxis = axis;
            hasLastAxis = true;

            if (BankIntoTurnSuppressed) return;

            // ROLL ALIGNMENT (Garrett 2026-12-14): a one-thumb sphere has no roll input, so on a rail the rail rolls it -
            // about the hull's own forward, keeping its up as square to the rail as it can be. The aim never moves. Pitch
            // the nose off the rail and the hull rolls a quarter turn the way it last went; the ride position follows
            // the up (RideSurfaceOffset), so holding the pitch walks you on round the rail, and the carve below carries
            // a nose held across the rail on round it. The ribbon's smoothed axis stands in for the attached prism's
            // forward: trail prisms are laid with +Z along the trail, and the axis has no step at each block.
            if (railRollAlignRate > 0f)
            {
                Vector3 f = attitude * Vector3.forward;
                Vector3 u = attitude * Vector3.up;
                float roll = PrismscapeRideMath.RollToClearRadians(f, u, axis, railRollAlignRate, railRollAlignFullAt,
                                                                   dt, ref rollSide);
                if (roll != 0f)
                    attitude = Quaternion.AngleAxis(roll * Mathf.Rad2Deg, f) * attitude;
            }

            if (railCarveRate <= 0f) return;
            Vector3 forward = attitude * Vector3.forward;
            Vector3 radial = Vector3.ProjectOnPlane(attitude * Vector3.up, axis);
            if (radial.sqrMagnitude < 1e-6f) return;
            float phi = PrismscapeRideMath.CarveRollRadians(forward, axis, radial.normalized, grindThrottle,
                                                            railCarveRate * RollScalar, dt);
            if (phi != 0f)
                attitude = Quaternion.AngleAxis(phi * Mathf.Rad2Deg, axis) * attitude;
        }

        /// <summary>
        /// One frame of the half-pipe. Writes the hull's position, speed, course and commanded attitude; pays the
        /// payoff on each prism it rolls onto; on flying off the scape, clears the attach flags so the next
        /// <see cref="MoveShip"/> ends the ride and hands free flight the speed. False when the ride ended.
        /// </summary>
        bool HalfPipeStep(float dt, float throttle)
        {
            Vector2 stick = InputStatus != null ? InputStatus.EasedLeftJoystickPosition : Vector2.zero;
            var ground = halfPipe.Ground ? halfPipe.Ground : VesselStatus.AttachedPrism;
            bool owned = ground && ground.Domain == VesselStatus.Domain;
            Vector3 position = transform.position;
            var outcome = halfPipe.Step(dt, stick, throttle, owned,
                                        YawScaler * TurnScalar, PitchScaler * TurnScalar,
                                        ref position, out Quaternion attitude);
            transform.position = position;
            accumulatedRotation = attitude;

            Vector3 v = halfPipe.Velocity;
            VesselStatus.Speed = v.magnitude;
            if (v.sqrMagnitude > 0.01f) VesselStatus.Course = v.normalized;

            if (outcome == PrismscapeHalfPipe.Outcome.Crossed) ApplyPrismscapePayoff(halfPipe.Ground);
            if (outcome != PrismscapeHalfPipe.Outcome.FlewOff) return true;

            // Flown off: leave along the way you were travelling, at the speed you had.
            transform.rotation = attitude;
            VesselStatus.IsAttached = false;
            VesselStatus.AttachedPrism = null;
            return false;
        }

        /// <summary>
        /// One frame of guided flight, BEFORE free flight moves the hull: the network's turn goes onto the commanded
        /// attitude and its lane nudge onto the position. Ends on its own when no prism of the volume is in reach.
        /// </summary>
        void TickGuidedFlight()
        {
            if (!guidedFlight.Active) return;
            object scape = guidedFlight.Scape;
            Vector3 course = transform.forward * (speed < 0f ? -1f : 1f);
            Vector2 st = InputStatus != null ? InputStatus.EasedLeftJoystickPosition : Vector2.zero;
            float stick = Mathf.Max(Mathf.Abs(st.x), Mathf.Abs(st.y));
            float ratio = Mathf.Abs(speed) / Mathf.Max(1f, DefaultThrottleScaler);
            if (!guidedFlight.Step(Time.deltaTime, transform.position, course, speed, ratio, stick,
                                   out Quaternion turn, out Vector3 nudge))
            {
                BlockScape(scape);
                return;
            }
            accumulatedRotation = turn * accumulatedRotation;
            transform.position += nudge;

            // The same roll as a rail's (RailAssist): about the hull's own forward, up square to the line the
            // network is guiding along, as strong as the guidance.
            if (BankIntoTurnSuppressed) return;
            Vector3 f = accumulatedRotation * Vector3.forward;
            float roll = guidedFlight.RollToClear(f, accumulatedRotation * Vector3.up, Time.deltaTime);
            if (roll != 0f)
                accumulatedRotation = Quaternion.AngleAxis(roll * Mathf.Rad2Deg, f) * accumulatedRotation;
        }

        /// <summary>
        /// Signed throttle in [-1, 1], zero at the stick's rest. XDiff is the dual-stick
        /// speed axis and lives in [0, 1] with rest at <see cref="throttleRestPosition"/>.
        /// </summary>
        float ReadThrottle()
        {
            if (InputStatus == null) return 0f;

            if (OneThumb)
                return Mathf.Clamp(InputStatus.RightTriggerAnalog - InputStatus.LeftTriggerAnalog, -1f, 1f);

            float span = Mathf.Max(0.01f, Mathf.Max(throttleRestPosition, 1f - throttleRestPosition));
            return Mathf.Clamp((InputStatus.XDiff - throttleRestPosition) / span, -1f, 1f);
        }

        void SlideActions()
        {
            var rs = VesselStatus.ResourceSystem;
            var prism = VesselStatus.AttachedPrism;
            if (rs == null || !prism) return;

            // ResourceSystem.ChangeResourceAmount indexes its list WITHOUT a bounds check and
            // this runs every frame of a ride - guard here; an absent meter is an authoring
            // gap on one prefab, not a condition the shared resource layer should tolerate.
            if (rs.Resources == null || ammoIndex < 0 || ammoIndex >= rs.Resources.Count) return;

            // Riding recharges ammo, and a SHIELDED prism pays double - the reward for having
            // reinforced your own prismscape before riding it.
            float rate = prism.prismProperties.IsShielded ? rechargeRate * 2f : rechargeRate;
            rs.ChangeResourceAmount(ammoIndex, rate * Time.deltaTime);
        }

        /// <summary>
        /// The ride's payoff, per prism visited, identical in every dimension: restore it if
        /// destroyed, GROW it if it is yours (Mass-scaled; in profile when growProfile), STEAL it if it
        /// is not. Called by <see cref="TrailFollower"/> on block crossings (via
        /// <see cref="FinalBlockSlideEffects"/>) and by <see cref="BlockscapeFollower"/> on
        /// prism hops.
        /// </summary>
        public void ApplyPrismscapePayoff(Prism prism)
        {
            if (!prism) return;

            VesselStatus.AttachedPrism = prism;

            if (prism.destroyed) prism.Restore();

            if (prism.Domain == VesselStatus.Domain)
            {
                // EvaluateLive, not .Value: element scaling is read at USE time so a MASS
                // level that moved mid-ride is reflected on the very next prism. Profile growth
                // takes the prism's local X and Y (across the rail) and leaves Z (along it).
                float g = growthAmount.EvaluateLive(VesselStatus);
                if (growProfile) prism.GrowAlong(new Vector3(g, g, 0f));
                else prism.Grow(g);
            }
            else
            {
                // In a Frenzy cell the steal destroys the prism instead (FrenzyVesselRules).
                FrenzyVesselRules.StealOrDestroy(prism, VesselStatus.PlayerName, VesselStatus.Domain,
                                                 VesselStatus.Course * VesselStatus.Speed);
            }
        }

        /// <summary>
        /// MASS level-5 "Mend": the next GAP on the trail being ridden - the first contiguous run
        /// of destroyed prisms ahead in the direction of travel, within
        /// <paramref name="lookAhead"/> world units of the hull. Fills <paramref name="into"/>
        /// (cleared first) and returns true when there is one. Live prisms before the gap are
        /// skipped; the run ends at the first live prism after it.
        /// </summary>
        public bool FindGapAhead(float lookAhead, List<Prism> into)
        {
            into.Clear();
            if (!IsRiding || _rideMode != RideMode.Trail || !trailFollower) return false;
            var trail = trailFollower.AttachedTrail;
            if (trail == null) return false;

            var list = trail.TrailList;
            int step = (int)trailFollower.Direction;
            if (step == 0) step = 1;
            float maxSqr = lookAhead * lookAhead;
            Vector3 from = transform.position;

            for (int i = trailFollower.AttachedIndex + step; i >= 0 && i < list.Count; i += step)
            {
                var prism = list[i];
                if (!prism) break;
                if ((prism.transform.position - from).sqrMagnitude > maxSqr) break;
                if (prism.destroyed) into.Add(prism);
                else if (into.Count > 0) break;
            }
            return into.Count > 0;
        }

        /// <summary>
        /// Restore every prism of the gap ahead (<see cref="FindGapAhead"/>). Restoring is the
        /// ride's own payoff (the books treat it like riding over them), done in one press.
        /// Returns how many prisms came back.
        /// </summary>
        public int MendGapAhead(float lookAhead)
        {
            if (!FindGapAhead(lookAhead, _gapScratch)) return 0;
            int mended = 0;
            foreach (var prism in _gapScratch)
            {
                if (!prism || !prism.destroyed) continue;
                prism.SetGhostPreview(false);
                prism.Restore();
                mended++;
            }
            _gapScratch.Clear();
            return mended;
        }

        readonly List<Prism> _gapScratch = new();

        /// <summary>Kept as <see cref="TrailFollower"/>'s callback surface.</summary>
        public void FinalBlockSlideEffects()
        {
            if (trailFollower) ApplyPrismscapePayoff(trailFollower.AttachedPrism);
        }
    }
}
