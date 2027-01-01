using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using DG.Tweening;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Puppeteers the Scarab's hull: the bones of Scarab.fbx (Tools/Build/vessel_model/specs/scarab.py,
    /// 2026-10-18), or the parts of the retired procedural <see cref="ScarabHullBuilder"/> /
    /// <see cref="ScarabHullForm"/> by their old names. Design record: R_VesselActions/SCARAB.md §3.0.
    ///
    /// A vessel that does not move its own parts does not read as flying, however good the
    /// flight model underneath it is. AMPLITUDES ARE FLEET-SCALE ON PURPOSE — `RhinoAnimation`
    /// (80° wings, 25° fuselage) is the calibration, and "if you can't see it from the chase
    /// camera it isn't doing its job" (the 50 u fixed chase of ScarabCameraSettingsSO).
    ///
    /// THE PIPELINE: every driven part has ONE writer — a per-channel <see cref="AngularSpring"/>
    /// this component owns. All contributors (flight pose, drift language, event flourishes,
    /// idle life) SUM into one target per channel per frame, upstream of the spring; event
    /// flourishes enter as velocity IMPULSES, so a dash flourish peaks immediately and decays
    /// through the same spring instead of fighting an easing. The base class's Idle() branch is
    /// overridden into the same path (base Update routes to Idle() INSTEAD of puppetry when the
    /// input goes idle — a second writer lerping parts to rest would fight every held pose).
    ///
    /// INPUTS ARE SOURCED HERE, NOT FROM THE DISPATCH ARGS. The base passes one-thumb hulls
    /// (pitch, yaw, 0, 0) — the Scarab's throttle arg was ALWAYS zero, so the elytra throttle
    /// sweep was dead code from the day it shipped (D-2 in the branch record). This class reads
    /// the vessel's real controls: the analog right trigger (autopilot reads as fully held —
    /// the transformer's own rule, mirrored so an AI Scarab doesn't cruise with slack wing
    /// cases), the raw left stick for the horn (the spring IS the filter; easing + spring is
    /// two low-pass filters on the pilot's aim instrument), and the eased stick for the body.
    /// Slip — the angle between the nose and the actual course — is DERIVED GEOMETRY, so the
    /// drift language works identically on every peer with no flag replication.
    ///
    /// The motion is a beetle's, not an aircraft's:
    /// - <b>Elytra</b> crack open outward under yaw and speed (outside of the turn opens
    ///   further), sweep back under real throttle, and the OUTSIDE case air-brakes in a drift.
    /// - <b>Legs</b> hang when slow / tuck at speed (normalized against the LIVE top speed, so
    ///   Time levels don't pin them tucked), row fore/aft with pitch, and paddle INTO the slide
    ///   during a drift.
    /// - <b>Horn</b> leads the turn on a fast critically-damped spring — the pilot's aim line.
    /// - <b>Antennae</b> are the secondary-motion showcase: heavy under-damped springs that lag,
    ///   whip on the juke, and scan at idle.
    /// - <b>The juke</b> kicks the whole silhouette open (the impulses), and for its half second every
    ///   part plays its own move in the turn (<see cref="ScarabDashPose"/>, cloned from the Vessel
    ///   Studio): cases lift, legs curl and throw open, the horn leads, antennae whip, nozzles push.
    ///   It is shaped by the dash's direction, which every peer is sent.
    /// </summary>
    class ScarabAnimation : VesselAnimation
    {
        [SerializeField] Transform LeftElytron;
        [SerializeField] Transform RightElytron;
        [SerializeField] Transform Horn;
        [SerializeField] Transform[] LeftLegs = new Transform[3];
        [SerializeField] Transform[] RightLegs = new Transform[3];
        [SerializeField] Transform LeftAntenna;
        [SerializeField] Transform RightAntenna;
        [SerializeField] Transform LeftJet;
        [SerializeField] Transform RightJet;

        [Header("Flight pose (degrees — see the class note on fleet scale)")]
        [Tooltip("Degrees the wing cases crack open at full stick.")]
        [SerializeField] float elytraFlare = 40f;
        [Tooltip("Degrees the wing cases ride open just from carrying speed.")]
        [SerializeField] float elytraCruiseFlare = 14f;
        [Tooltip("Degrees the wing cases sweep back along the hull under throttle.")]
        [SerializeField] float elytraSweep = 16f;
        [Tooltip("Degrees the horn swings against the nose.")]
        [SerializeField] float hornScaler = 34f;
        [Tooltip("Degrees the legs hang DOWN when slow — landing gear out.")]
        [SerializeField] float legHang = 42f;
        [Tooltip("Degrees the legs fold UP against the shell at speed.")]
        [SerializeField] float legTuck = 30f;
        [Tooltip("Degrees the legs row fore/aft with pitch.")]
        [SerializeField] float legRow = 26f;
        [Tooltip("Fraction of the vessel's LIVE top speed at which the legs are fully tucked. " +
                 "Normalized against ScarabVesselTransformer.CurrentTopSpeed so the Time " +
                 "element's higher ceiling doesn't pin the fleet's best throttle read at " +
                 "'tucked' from two-thirds throttle up.")]
        [SerializeField, Range(0.2f, 1f)] float legTuckAtTopSpeedFraction = 0.8f;
        [Tooltip("Fallback top speed when the transformer isn't the Scarab's (never expected " +
                 "on this vessel; keeps the read sane on a miswired prefab). Kept in step with " +
                 "ScarabVesselTransformer.baseTopSpeed by hand — it is a fallback, so it cannot " +
                 "adopt the live value the way the normal path does.")]
        [SerializeField, Min(1f)] float fallbackTopSpeed = 216f;
        [Tooltip("Degrees of antenna response to the stick (the personality is the spring, " +
                 "not the amplitude).")]
        [SerializeField] float antennaScaler = 16f;

        [Header("Drift language (slip-driven — works on every peer)")]
        [Tooltip("Slip angle (nose vs course, degrees) at which the drift pose is fully on.")]
        [SerializeField, Min(1f)] float driftSlipFullDegrees = 25f;
        [Tooltip("Extra degrees the OUTSIDE wing case opens as an air brake in a full drift.")]
        [SerializeField] float driftElytraBrake = 24f;
        [Tooltip("Degrees the legs paddle into the slide in a full drift.")]
        [SerializeField] float driftLegPaddle = 22f;

        [Header("Springs (rad/s, damping ratio — per part group)")]
        [Tooltip("The horn is the pilot's aim instrument: fast and critically damped, ~0.13 s " +
                 "to settle, never a wobble.")]
        [SerializeField] Vector2 hornSpring = new(30f, 1f);
        [SerializeField] Vector2 elytraSpring = new(20f, 0.95f);
        [Tooltip("Under-damped so a leg genuinely settles — ζ 0.6 is ~8-16% visible overshoot; " +
                 "the 0.8 the first draft used measures 1.5% and reads as nothing at 50 u.")]
        [SerializeField] Vector2 legSpring = new(12f, 0.6f);
        [SerializeField] Vector2 antennaSpring = new(22f, 0.4f);
        [Tooltip("The engine nozzles, which move only in a dash.")]
        [SerializeField] Vector2 jetSpring = new(30f, 0.8f);

        [Header("Juke flourish (velocity impulses, degrees/second)")]
        [Tooltip("Kick thrown into both wing cases (outward) when a dash's roll starts — on " +
                 "EVERY peer, off ScarabJukeController.OnJukeRollStarted.")]
        [SerializeField] float jukeElytraKick = 320f;
        [SerializeField] float jukeLegKick = 260f;
        [SerializeField] float jukeAntennaKick = 520f;
        [Tooltip("Owner-local extra: a velocity-shift jump (snap dash, knockback) above this " +
                 "many u/s kicks the legs and antennae — flight feel the stick never sees.")]
        [SerializeField, Min(1f)] float shoveKickThreshold = 25f;

        [Header("Moving parts in a dash (Vessel Studio, Scarab page)")]
        [Tooltip("Moving parts in a dash: how much the wing cases, legs, horn, antennae and nozzles move on their own during " +
                 "a dash. 0 = they only twitch as it starts (the Scarab before 2027-01-01), 1 = as decided in the Vessel " +
                 "Studio. Flight is never affected.")]
        [SerializeField, Range(0f, 1.5f)] float dashPartsAmount = 1f;
        [SerializeField] ScarabDashParts dashParts = new();

        [Header("Idle life (slow periodic motion, chase-camera scale)")]
        [Tooltip("Degrees of slow leg ripple when slow or idle. Sub-5° is sub-5px at 50 u.")]
        [SerializeField] float idleLegRipple = 10f;
        [SerializeField] float idleAntennaScan = 18f;
        [SerializeField] float idleElytraBreathe = 7f;
        [Tooltip("Breaths per second-ish; each channel runs its own phase so the set never " +
                 "moves as one rack.")]
        [SerializeField, Min(0.01f)] float idleRateHz = 0.25f;

        [Header("Wiring")]
        [Tooltip("The juke controller whose OnJukeRollStarted drives the dash flourish. " +
                 "Resolved from the root when empty.")]
        [SerializeField] ScarabJukeController jukeController;

        [Header("Audio")]
        [Tooltip("FMOD event for the dash's whoosh, played at the visual roll's start on every " +
                 "machine (spatialized). Leave empty for silence.")]
        [SerializeField] EventReference jukeWhooshEvent;

        [Header("Hull flare (MPB — the part-per-mesh answer to the base's material clone)")]
        [Tooltip("How hard FlareBody(1) lifts the hull's _ColorMultiplier. The base class's " +
                 "flare API writes renderer.materials on a SkinnedMeshRenderer this vessel " +
                 "doesn't render; these overrides drive the visible hull through per-renderer " +
                 "MaterialPropertyBlocks instead — get-modify-set, restored by writing the rest " +
                 "value, never cleared (the shared-channel law: EchoSight drives the same " +
                 "property).")]
        [SerializeField, Min(0f)] float flareGain = 2.5f;

        // ---- spring state: 3 channels per driven part, one writer -------------------------
        struct Springs
        {
            public AngularSpring.State Pitch, Yaw, Roll;
            // The part's rest and its parent's orientation, both in the HULL frame (the transform
            // the juke's roll spins), captured once at the authored pose. On the procedural hull
            // both parts hang off that frame at identity and these are identity; on the model the
            // parts are BONES whose parents point wherever the rig points, and a parent-space
            // Euler would roll a bone it meant to pitch (VesselAnimation.RotatePartFromRestInFrame).
            public Quaternion RestInHull, ParentFromHull;
        }

        readonly Dictionary<Transform, Springs> _springs = new();
        readonly Dictionary<Transform, Vector2> _springParams = new(); // x = omega, y = zeta

        static readonly int ColorMultiplierId = Shader.PropertyToID("_ColorMultiplier");
        readonly List<Renderer> _flareRenderers = new();
        readonly List<int> _flareMaterialCounts = new();   // cached: sharedMaterials ALLOCATES per read
        MaterialPropertyBlock _flareBlock;
        float _appliedFlare = 1f;
        int _flareReassertFrame;
        const int FlareReassertIntervalFrames = 30;        // the round-robin-heal cadence class

        float _idlePhase;
        float _previousShove;
        float _lastJukeFlourishTime = float.NegativeInfinity;

        // The dash being played: its own clock, started by the juke's roll on every machine that plays it.
        readonly Vector3[] _dashPose = new Vector3[ScarabDashPose.PartCount];
        Vector2 _dash;
        float _dashElapsed, _dashDuration, _dashStrength01, _dashFirmness;
        bool _dashCommitted;
        ScarabVesselTransformer _scarabTransformer;
        ScarabHullBuilder _hullBuilder;

        // ---- procedural element morphs ------------------------------------------------------
        // The Scarab's hull is generated, not an FBX, so its element morphs are the baked
        // geometry deltas ScarabHullBuilder carries (base + four extremes of the same pure
        // form) rather than blend shapes. This component owns only TIME and FEEL: the weights
        // glide on the fleet's shared VesselElementalMorphConfigSO (same duration, same ease,
        // same [0,10] band via NormalizedMorphWeight as every blend-shape vessel), tweens drive
        // the cached weights, and LateUpdate is the single push into the builder — after
        // base.LateUpdate, mirroring the base's write-last-wins defense for shape keys.
        readonly float[] _morphWeights = new float[4];       // ScarabHullForm.MorphElements order
        readonly Tween[] _morphTweens = new Tween[4];
        VesselElementalMorphConfigSO _procMorphConfig;
        bool _morphDirty;

        protected override void ResolveParts()
        {
            // The model's BONES first (the fleet convention: the elytra are the forewings, `wing`;
            // .L = the pilot's left; legs indexed aft to fore as the placeholder's were), the
            // procedural builder's part names after, so either hull resolves. Resolution is
            // case-insensitive, so `antenna.L` / `horn` serve both. An authored reference wins.
            LeftElytron = ResolvePart(LeftElytron, "wing.L", "elytron.l");
            RightElytron = ResolvePart(RightElytron, "wing.R", "elytron.r");
            Horn = ResolvePart(Horn, "horn");
            LeftAntenna = ResolvePart(LeftAntenna, "antenna.L");
            RightAntenna = ResolvePart(RightAntenna, "antenna.R");
            LeftJet = ResolvePart(LeftJet, "jet.L");   // the model only: the procedural hull has no nozzles
            RightJet = ResolvePart(RightJet, "jet.R");

            for (int i = 0; i < LeftLegs.Length; i++)
                LeftLegs[i] = ResolvePart(LeftLegs[i], LegBoneNames[i, 0], LegPartNames[i, 0]);
            for (int i = 0; i < RightLegs.Length; i++)
                RightLegs[i] = ResolvePart(RightLegs[i], LegBoneNames[i, 1], LegPartNames[i, 1]);

            CaptureRestRotations(LeftElytron, RightElytron, Horn, LeftAntenna, RightAntenna, LeftJet, RightJet);
            CaptureRestRotations(LeftLegs);
            CaptureRestRotations(RightLegs);

            RegisterSpring(Horn, hornSpring);
            RegisterSpring(LeftElytron, elytraSpring);
            RegisterSpring(RightElytron, elytraSpring);
            RegisterSpring(LeftAntenna, antennaSpring);
            RegisterSpring(RightAntenna, antennaSpring);
            RegisterSpring(LeftJet, jetSpring);
            RegisterSpring(RightJet, jetSpring);
            foreach (var leg in LeftLegs) RegisterSpring(leg, legSpring);
            foreach (var leg in RightLegs) RegisterSpring(leg, legSpring);

            ReportUnresolvedParts();
        }

        static readonly string[,] LegBoneNames = { { "leg.1.L", "leg.1.R" }, { "leg.2.L", "leg.2.R" }, { "leg.3.L", "leg.3.R" } };
        static readonly string[,] LegPartNames = { { "leg.l1", "leg.r1" }, { "leg.l2", "leg.r2" }, { "leg.l3", "leg.r3" } };

        void RegisterSpring(Transform part, Vector2 springParams)
        {
            if (!part) return;
            Transform hull = HullFrameOf(part);
            Quaternion toHull = Quaternion.Inverse(hull.rotation);
            _springs[part] = new Springs
            {
                RestInHull = toHull * part.rotation,
                ParentFromHull = part.parent ? Quaternion.Inverse(toHull * part.parent.rotation) : Quaternion.identity,
            };
            _springParams[part] = springParams;
        }

        /// <summary>The hull frame a part is posed in: the vessel root's child that holds it (the
        /// prefab's ScarabHull, which the juke's 360-degree roll spins), so the parts roll with the
        /// hull as they did when they were its direct children.</summary>
        Transform HullFrameOf(Transform part)
        {
            Transform t = part;
            while (t.parent && t.parent != transform) t = t.parent;
            return t == part || !t.parent ? transform : t;
        }

        public override void Initialize(IVesselStatus vesselStatus)
        {
            base.Initialize(vesselStatus);
            _scarabTransformer = vesselStatus.VesselTransformer as ScarabVesselTransformer;
            _hullBuilder = GetComponentInChildren<ScarabHullBuilder>(true);
            // The model (Scarab.fbx, nested under the prefab's ScarabHull) is found, not wired: its
            // sub-objects' fileIDs exist only after Unity imports it. The base drives its Charge /
            // Mass / Space / Time blend shapes by name; the flare needs the renderer; and the
            // springs swing the cases and struts past the bind-pose bounds, so it must not be culled
            // on them.
            if (!SkinnedMeshRenderer) SkinnedMeshRenderer = GetComponentInChildren<SkinnedMeshRenderer>(true);
            if (SkinnedMeshRenderer) SkinnedMeshRenderer.updateWhenOffscreen = true;

            // Detach-first: a vessel swap re-runs Initialize on live components, and a stranded
            // handler is the recorded triple-shipped bug class. The teardown in OnDisable is
            // unconditional for the same reason.
            if (!jukeController) jukeController = GetComponent<ScarabJukeController>();
            if (jukeController)
            {
                jukeController.OnJukeRollStarted -= HandleJukeRollStarted;
                jukeController.OnJukeRollStarted += HandleJukeRollStarted;
            }

            InitializeProceduralMorphs(vesselStatus);
            CollectFlareRenderers();
        }

        void InitializeProceduralMorphs(IVesselStatus vesselStatus)
        {
            if (!_hullBuilder) return;
            var resources = vesselStatus.ResourceSystem;
            if (resources == null) return;

            _procMorphConfig = VesselElementalMorphConfigSO.LoadDefault();

            resources.OnElementLevelChange -= HandleElementLevelForMorph;  // detach-first
            resources.OnElementLevelChange += HandleElementLevelForMorph;

            // Seed the spawn silhouette instantly — the event only covers CHANGES, and a vessel
            // can spawn (or swap in) mid-session with levels already earned.
            foreach (var element in ScarabHullForm.MorphElements)
                GlideMorph(element, resources.GetLevel(element), instant: true);
        }

        void HandleElementLevelForMorph(Element element, int level) =>
            GlideMorph(element, level, instant: false);

        void GlideMorph(Element element, int level, bool instant)
        {
            int index = System.Array.IndexOf(ScarabHullForm.MorphElements, element);
            if (index < 0) return;   // None/Omni are not morph targets

            float target = VesselElementalMorphConfigSO.NormalizedMorphWeight(level);
            _morphTweens[index]?.Kill();

            if (instant || _procMorphConfig == null || _procMorphConfig.MorphDuration <= 0f)
            {
                _morphWeights[index] = target;
                _morphDirty = true;
                return;
            }

            _morphTweens[index] = DOTween
                .To(() => _morphWeights[index],
                    weight => { _morphWeights[index] = weight; _morphDirty = true; },
                    target, _procMorphConfig.MorphDuration)
                .SetEase(_procMorphConfig.MorphEase)
                .SetLink(gameObject);
        }

        void OnDisable()
        {
            if (jukeController)
                jukeController.OnJukeRollStarted -= HandleJukeRollStarted;

            // Never leave a half-played flourish or a lifted flare behind (pooling / vessel
            // swap safety): springs to rest velocity, hull back to rest brightness.
            foreach (var part in new List<Transform>(_springs.Keys))
            {
                var settled = _springs[part];
                settled.Pitch = settled.Yaw = settled.Roll = default;
                _springs[part] = settled;
            }
            _dashDuration = 0f;
            ApplyFlare(1f);
        }

        void OnEnable()
        {
            // Re-attach after a disable cycle (the subscription is torn down above). Initialize
            // has not run on a fresh spawn yet — jukeController is null there and the attach
            // happens in Initialize instead.
            if (jukeController)
            {
                jukeController.OnJukeRollStarted -= HandleJukeRollStarted;
                jukeController.OnJukeRollStarted += HandleJukeRollStarted;
            }
        }

        protected override void OnDestroy()
        {
            base.OnDestroy();
            if (jukeController)
                jukeController.OnJukeRollStarted -= HandleJukeRollStarted;
            if (VesselStatus?.ResourceSystem != null)
                VesselStatus.ResourceSystem.OnElementLevelChange -= HandleElementLevelForMorph;
        }

        /// <summary>Single writer for the procedural morph push, AFTER the base's shape-key
        /// write (the same authoritative-last ordering the base documents). Idempotent when no
        /// weight moved this frame — the builder rewrites nothing.</summary>
        protected override void LateUpdate()
        {
            base.LateUpdate();
            if (!_morphDirty || !_hullBuilder) return;
            _morphDirty = false;
            _hullBuilder.ApplyElementMorphWeights(_morphWeights[0], _morphWeights[1],
                                                  _morphWeights[2], _morphWeights[3]);
        }

        // ---- the one pose pipeline --------------------------------------------------------

        protected override void PerformShipPuppetry(float pitch, float yaw, float roll, float throttle)
            => DrivePose(idle: false);

        /// <summary>Base Update routes here INSTEAD of puppetry whenever the input reads idle.
        /// Routing it into the same pipeline (with the sticks at zero) is what keeps one writer
        /// per channel — the base implementation is a second writer lerping parts to rest.</summary>
        protected override void Idle() => DrivePose(idle: true);

        void DrivePose(bool idle)
        {
            var status = VesselStatus;
            if (status == null) return;
            var input = status.InputStatus;
            float dt = Time.deltaTime;

            // -------- signals ---------------------------------------------------------------
            Vector2 rawStick = !idle && input != null ? input.LeftNormalizedJoystickPosition : Vector2.zero;
            Vector2 easedStick = !idle && input != null ? input.EasedLeftJoystickPosition : Vector2.zero;

            // The vessel's REAL throttle (D-2): the analog right trigger (on a phone the
            // set-and-hold slider, which an idle frame does not release), with the
            // transformer's own autopilot rule mirrored so AI wing cases ride swept.
            float throttle01 = status.AutoPilotEnabled ? 1f
                : (!idle || ScarabVesselTransformer.ThrottleIsSetAndHold(input))
                    ? ScarabVesselTransformer.PilotThrottle01(input)
                    : 0f;

            float topSpeed = _scarabTransformer ? _scarabTransformer.CurrentTopSpeed : fallbackTopSpeed;
            float speed01 = Mathf.Clamp01(status.Speed / Mathf.Max(1f, topSpeed * legTuckAtTopSpeedFraction));

            // Peer-agreement fallback (review finding): AutoPilotEnabled and the analog trigger
            // are LOCAL state — an AI's autopilot flag never replicates and a replica's trigger
            // reads 0 — so a sweep driven by them alone splits per spectator: the host saw an AI
            // Scarab swept while every client saw slack wing cases at full flight speed. Speed
            // DOES replicate, so the cases also ride back with speed pressure; the same hull now
            // reads the same on every machine, and a fast coast sweeping is aerodynamically
            // honest rather than a compromise.
            throttle01 = Mathf.Max(throttle01, speed01);

            // Slip: how hard the nose disagrees with the travel direction — geometry, not a
            // flag, so every peer computes the same drift pose off replicated motion.
            float slip = 0f;
            if (status.Course.sqrMagnitude > 1e-4f && status.Speed > 1f)
                slip = Vector3.SignedAngle(transform.forward, status.Course, transform.up);
            float drift01 = Mathf.Clamp01(Mathf.Abs(slip) / driftSlipFullDegrees);
            float slipSign = Mathf.Sign(slip);

            // Owner-local shove read (snap dash, knockbacks): a jump on the velocity-shift
            // channel kicks the limbs. Remote peers get the juke's kick from the event instead.
            var transformer = status.VesselTransformer;
            float shove = transformer ? transformer.VelocityShift.magnitude : 0f;
            // The juke's own displacement rides this channel on the owner — the event kick
            // already covers it, so the shove read stands down briefly or the owner's flourish
            // would double while every peer's plays once.
            if (shove - _previousShove > shoveKickThreshold
                && Time.time - _lastJukeFlourishTime > 0.35f)
                KickLimbs(0.6f);
            _previousShove = shove;

            // Idle life fades in as flight fades out, and each channel runs its own phase.
            _idlePhase += dt * idleRateHz * Mathf.PI * 2f;
            float idle01 = Mathf.Clamp01(1f - speed01 * 2f) * (idle ? 1f : 0.6f);

            AdvanceDash(dt);

            // -------- targets ---------------------------------------------------------------
            float baseFlare = elytraCruiseFlare * speed01;
            float turn = Mathf.Clamp(easedStick.x, -1f, 1f);
            float sweep = -elytraSweep * throttle01;
            float breathe = Mathf.Sin(_idlePhase) * idleElytraBreathe * idle01;
            // Outside of the turn opens further; outside of the SLIDE air-brakes.
            float flareRight = baseFlare + elytraFlare * Mathf.Max(0f, turn)
                               + driftElytraBrake * drift01 * Mathf.Max(0f, -slipSign) + breathe;
            float flareLeft = baseFlare + elytraFlare * Mathf.Max(0f, -turn)
                              + driftElytraBrake * drift01 * Mathf.Max(0f, slipSign) + breathe;
            StepPart(RightElytron, 0f, sweep, -flareRight, dt, ScarabDashPose.RightWing, dashParts.wingStiffness);
            StepPart(LeftElytron, 0f, -sweep, flareLeft, dt, ScarabDashPose.LeftWing, dashParts.wingStiffness);

            // Horn: raw stick on a fast critical spring — the aim line must not lag or wobble.
            StepPart(Horn, -rawStick.y * hornScaler, rawStick.x * hornScaler * 0.5f, 0f, dt, ScarabDashPose.Horn);

            // Antennae: gentle stick response + idle scan; the ζ 0.4 spring is the show.
            float scan = Mathf.Sin(_idlePhase * 0.7f + 1.3f) * idleAntennaScan * idle01;
            StepPart(LeftAntenna, -easedStick.y * antennaScaler + scan,
                     -easedStick.x * antennaScaler * 0.5f, 0f, dt, ScarabDashPose.LeftAntenna);
            StepPart(RightAntenna, -easedStick.y * antennaScaler + scan,
                     -easedStick.x * antennaScaler * 0.5f, 0f, dt, ScarabDashPose.RightAntenna);

            StepPart(LeftJet, 0f, 0f, 0f, dt, ScarabDashPose.LeftJet);
            StepPart(RightJet, 0f, 0f, 0f, dt, ScarabDashPose.RightJet);

            // Legs: signed hang↔tuck arc off measured speed, fore/aft row with pitch, a paddle
            // into the slide while drifting, and a travelling ripple at idle.
            float leg = Mathf.Lerp(legHang, -legTuck, speed01);
            float row = legRow * easedStick.y;
            float paddle = driftLegPaddle * drift01 * slipSign;
            for (int i = 0; i < LeftLegs.Length; i++)
            {
                float stagger = i == 1 ? 0.65f : 1f;
                float phase = i == 1 ? -1f : 1f;
                float ripple = Mathf.Sin(_idlePhase * 2f + i * 1.05f) * idleLegRipple * idle01;
                StepPart(LeftLegs[i], row * phase + paddle, 0f, leg * stagger + ripple, dt,
                         ScarabDashPose.LeftLeg + i, dashParts.legStiffness);
                StepPart(RightLegs[i], row * phase - paddle, 0f, -(leg * stagger + ripple), dt,
                         ScarabDashPose.RightLeg + i, dashParts.legStiffness);
            }
        }

        /// <summary>The dash's share of this frame: what each part adds to its flight pose, and how firmly its spring follows.
        /// Both are zero outside a dash, so the parts settle back on their own springs.</summary>
        void AdvanceDash(float dt)
        {
            bool playing = _dashElapsed < _dashDuration;
            float q = playing ? _dashElapsed / _dashDuration : 1f;
            _dashFirmness = playing ? ScarabDashPose.Firmness(q, _dashCommitted, _dashStrength01, dashPartsAmount) : 0f;
            ScarabDashPose.Parts(_dash, q, _dashCommitted, _dashStrength01, playing ? dashPartsAmount : 0f, dashParts, _dashPose);
            if (playing) _dashElapsed += dt;
        }

        /// <param name="dashSlot">The part's slot in <see cref="ScarabDashPose"/>, whose offset is added to the pose.</param>
        /// <param name="dashStiffness">Spring speed while a dash holds the part; 0 keeps the part's own.</param>
        void StepPart(Transform part, float pitch, float yaw, float roll, float dt, int dashSlot, float dashStiffness = 0f)
        {
            if (!part || !_springs.TryGetValue(part, out var springs)) return;
            var p = _springParams[part];
            if (dashStiffness > 0f) p.x = Mathf.Lerp(p.x, dashStiffness, _dashFirmness);
            Vector3 dash = _dashPose[dashSlot];
            springs.Pitch = AngularSpring.Step(springs.Pitch, pitch + dash.x, p.x, p.y, dt);
            springs.Yaw = AngularSpring.Step(springs.Yaw, yaw + dash.y, p.x, p.y, dt);
            springs.Roll = AngularSpring.Step(springs.Roll, roll + dash.z, p.x, p.y, dt);
            _springs[part] = springs;

            // Composed in the HULL frame onto the rest captured there, then carried into the part's
            // parent space. On the procedural hull (parent = the hull frame, rest = identity) this is
            // exactly the old `Euler * rest`; on the model's bones it keeps pitch a pitch.
            part.localRotation = springs.ParentFromHull
                * Quaternion.Euler(springs.Pitch.Position, springs.Yaw.Position, springs.Roll.Position)
                * springs.RestInHull;
        }

        // ---- event flourishes -------------------------------------------------------------

        /// <summary>
        /// The dash's start, on EVERY machine that plays the juke's visual turn (the owner
        /// directly, remote peers via the ClientRpc): the whole beetle kicks itself open
        /// (symmetric impulses), and <see cref="AdvanceDash"/> then plays each part's own move
        /// for the dash's duration. Photons only (the cosmetic-path law).
        /// </summary>
        /// <param name="dash">The dash's direction across the hull (x right, y up).</param>
        /// <param name="strength01">The juke's analog strength (1 for a committed dash): the
        /// whole flourish scales with it, so a fine-adjust nudge twitches where a dash splays.</param>
        void HandleJukeRollStarted(Vector2 dash, float duration, float strength01, bool committed)
        {
            _lastJukeFlourishTime = Time.time;
            _dash = dash;
            _dashElapsed = 0f;
            _dashDuration = duration;
            _dashStrength01 = strength01;
            _dashCommitted = committed;
            Kick(RightElytron, roll: -jukeElytraKick * strength01);
            Kick(LeftElytron, roll: jukeElytraKick * strength01);
            KickLimbs(strength01);
            Kick(Horn, pitch: -jukeAntennaKick * 0.3f * strength01);
            if (!jukeWhooshEvent.IsNull && AudioSystem.Instance)
                AudioSystem.Instance.PlaySFXEvent(jukeWhooshEvent, transform.position);
        }

        void KickLimbs(float scale)
        {
            for (int i = 0; i < LeftLegs.Length; i++)
            {
                Kick(LeftLegs[i], roll: jukeLegKick * scale);
                Kick(RightLegs[i], roll: -jukeLegKick * scale);
            }
            Kick(LeftAntenna, pitch: -jukeAntennaKick * scale);
            Kick(RightAntenna, pitch: -jukeAntennaKick * scale);
        }

        void Kick(Transform part, float pitch = 0f, float yaw = 0f, float roll = 0f)
        {
            if (!part || !_springs.TryGetValue(part, out var springs)) return;
            AngularSpring.AddImpulse(ref springs.Pitch, pitch);
            AngularSpring.AddImpulse(ref springs.Yaw, yaw);
            AngularSpring.AddImpulse(ref springs.Roll, roll);
            _springs[part] = springs;
        }

        // ---- hull flare (MPB overrides of the base's material-clone API) --------------------

        void CollectFlareRenderers()
        {
            _flareRenderers.Clear();
            _flareMaterialCounts.Clear();
            var builder = _hullBuilder ? _hullBuilder : GetComponentInChildren<ScarabHullBuilder>(true);
            if (!builder)
            {
                // The model: one skinned renderer, every slot flared together (the procedural hull
                // flared all of its parts' submeshes the same way).
                if (SkinnedMeshRenderer) AddFlareRenderer(SkinnedMeshRenderer);
                return;
            }
            var own = builder.GetComponent<MeshRenderer>();
            if (own) AddFlareRenderer(own);
            for (int i = 0; i < builder.transform.childCount; i++)
            {
                var r = builder.transform.GetChild(i).GetComponent<MeshRenderer>();
                if (r) AddFlareRenderer(r);
            }
        }

        void AddFlareRenderer(Renderer r)
        {
            _flareRenderers.Add(r);
            // Counted ONCE here: the sharedMaterials getter returns a fresh managed array per
            // access, and ApplyFlare runs per frame through a shove's decaying tail (the
            // velocity-modifier envelope calls FlareBody every frame) — reading it there was a
            // per-renderer per-frame allocation (review finding). The count is fixed at emit
            // (two submeshes per part, four slots on the model) and CollectFlareRenderers re-runs on Initialize.
            _flareMaterialCounts.Add(r.sharedMaterials.Length);
        }

        void ApplyFlare(float multiplier)
        {
            // Quantized so a continuously-decaying caller (the velocity-modifier envelope feeds
            // FlareBody a cosine tail every frame) stamps at most 64 steps per unit of range
            // instead of every frame; 1/64 on a 1..3.5 multiplier is invisible.
            multiplier = Mathf.Round(multiplier * 64f) / 64f;

            // Early-out with a HEAL WINDOW rather than a pure cache compare: EchoSight restores
            // this same float to the MATERIAL's rest (it cannot know about a flare in progress),
            // which a stale cache would then never overwrite — the boost flare read as dead for
            // the rest of the boost (review finding). While any Flare* caller is live the value
            // is re-asserted every half second, the same self-heal posture as the vision band's
            // round-robin. Accepted limitation, recorded in SCARAB.md: while a flare VARIES and
            // a local Echo Sight marks this hull in the same frames, the two writers alternate —
            // two live writers of one scalar cannot both win.
            if (Mathf.Approximately(multiplier, _appliedFlare) && Time.frameCount < _flareReassertFrame)
                return;
            _appliedFlare = multiplier;
            _flareReassertFrame = Time.frameCount + FlareReassertIntervalFrames;

            _flareBlock ??= new MaterialPropertyBlock();
            for (int i = 0; i < _flareRenderers.Count; i++)
            {
                var r = _flareRenderers[i];
                if (!r) continue;
                // PER-MATERIAL-INDEX blocks, matching how every sibling writer of these
                // renderers works (VesselVisionShading, EchoSightVesselHighlighter): Unity gives
                // a per-index block precedence over — not merged with — the renderer-wide block,
                // and the vision band stamps every submesh of every vessel renderer, so a
                // renderer-wide flare write never reaches the screen (review finding). Per-index
                // get-modify-set composes with their channels; restore is writing the rest value
                // — never SetPropertyBlock(null), which erases everyone (CLAUDE.md law).
                for (int m = 0; m < _flareMaterialCounts[i]; m++)
                {
                    r.GetPropertyBlock(_flareBlock, m);
                    _flareBlock.SetFloat(ColorMultiplierId, multiplier);
                    r.SetPropertyBlock(_flareBlock, m);
                }
            }
        }

        public override void FlareEngine() => ApplyFlare(1f + flareGain);
        public override void StopFlareEngine() => ApplyFlare(1f);
        public override void FlareBody() => ApplyFlare(1f + flareGain);
        public override void FlareBody(float amount) => ApplyFlare(1f + Mathf.Clamp01(amount) * flareGain);
        public override void StopFlareBody() => ApplyFlare(1f);

        protected override void AssignTransforms()
        {
            Transforms.Add(LeftElytron);
            Transforms.Add(RightElytron);
            Transforms.Add(Horn);
            Transforms.Add(LeftAntenna);
            Transforms.Add(RightAntenna);
            Transforms.Add(LeftJet);
            Transforms.Add(RightJet);
            for (int i = 0; i < LeftLegs.Length; i++) Transforms.Add(LeftLegs[i]);
            for (int i = 0; i < RightLegs.Length; i++) Transforms.Add(RightLegs[i]);
        }
    }
}
