using System;
using System.Collections.Generic;
using System.Threading;
using CosmicShore.Utility;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using UnityEngine;
using UnityEngine.Serialization;
using CosmicShore.ScriptableObjects;
using CosmicShore.Data;
using System.Linq;

namespace CosmicShore.Gameplay
{
    public class VesselPrismController : MonoBehaviour
    {
        [SerializeField] private PrismEventChannelWithReturnSO _onPrismSpawnedEventChannel;

        [Header("References")]
        [SerializeField] Skimmer skimmer;

        [Header("Base Scale (used instead of prefab)")]
        [SerializeField] private Vector3 BaseScale = new Vector3(10f, 5f, 5f);

        [SerializeField] private PrismType prismType;

        [Header("Wave Settings")]
        [SerializeField] float initialWavelength = 4f;
        [SerializeField] float minWavelength = 1f;
        [SerializeField] float defaultWaitTime = 0.5f;
        float wavelength;

        [Header("Block Scaling")]
        [SerializeField] float minBlockScale = 1f;
        [SerializeField] float maxBlockScale = 1f;

        [Header("Runtime Toggles")]
        [SerializeField] bool waitTillOutsideSkimmer = true;
        [SerializeField] bool shielded = false;

        [Header("Elemental (per-vessel, authored on the prefab)")]
        [Tooltip("MASS -> trail prism VOLUME multiplier (evaluated live each spawn). Authored as " +
                 "an ElementalFloat on the vessel prefab (the Manta maps it to Mass, 1 -> 2.5; " +
                 "the Squirrel now fixes it at a constant with Enabled off - see Value); " +
                 "applied as the cube root per axis so prism volume scales linearly with the level. " +
                 "Disabled (1x) on vessels that don't map Mass to their trail.")]
        [SerializeField] ElementalFloat trailVolume = new(1f);

        [Tooltip("BASE 'armoured drift line': when enabled on this vessel, prisms laid while " +
                 "DRIFTING arrive shielded (regular shield, never SuperShield - fauna keep their " +
                 "devastate sink). NO elemental gate - this was the Squirrel's Mass level-5 " +
                 "'Heavy Trail' until Mass took the boost ring; the drift line is armoured for " +
                 "every pilot now, which is what keeps a reason to drift.")]
        [FormerlySerializedAs("massUpgradeShieldsTrail")]
        [SerializeField] bool driftShieldsTrail = false;

        [Tooltip("While DRIFTING, slide each prism back along its own length so no part of it lies ahead of the " +
                 "nose. The drift still reads in the trail (the prisms keep the nose's angle and the drift trail's " +
                 "length and spacing: the trail tells the story, Docs/claude/DESIGN_PHILOSOPHY_EMERGENCE.md); only " +
                 "their place moves. Off, a drift prism is centred on the hull, so on a narrow-gap hull (the " +
                 "Dolphin) its front half lies on the line the hull flies down when the drift ends, and the hull " +
                 "breaks it (Caleb, 2026-11-18/19).")]
        [SerializeField] bool driftKeepsNoseClear = false;

        [Tooltip("How far behind the nose a drift prism's front end sits, world units (Drift Keeps Nose Clear).")]
        [SerializeField, Min(0f)] float driftNoseClearance = 2f;

        [Tooltip("MASS level-5 'Shielded Turn Trails' (the Manta's Yawstery): prisms laid while " +
                 "a hard TURN is held arrive shielded once the Mass upgrade is live (regular " +
                 "shield, never SuperShield). The turn window is whatever drives SetTurnTrail " +
                 "above half intensity. Off on every vessel whose Mass 5 means something else.")]
        [SerializeField] bool turnUpgradeShieldsTrail = false;

        [Header("Braker Maker (the Rhino's Mass, 2026-12-14)")]
        [Tooltip("MASS 'Braker Maker' (rw-rhino-ubcxqh, R_VesselActions/RHINO_REWORK.md section 5): while the hull is " +
                 "SLOWING (its transformer reports ITrailSlowingSource.Slowing01, 0..1) the trail's prisms are laid larger, " +
                 "x(1 + (growth - 1) x slowing). The Rhino authors growth 1.5 at rest to 3.0 at Mass 10. Disabled (1x) on " +
                 "every other hull. Read at the replicated level, so every peer lays the same prism.")]
        [SerializeField] ElementalFloat brakeGrowth = new(1f);

        [Tooltip("MASS level-5 'Berm' on the Rhino: prisms laid while slowing (Slowing01 at or above the threshold below) " +
                 "arrive shielded once the Mass upgrade is live (regular shield only). Off on every other hull.")]
        [SerializeField] bool brakeUpgradeShieldsTrail = false;

        [Tooltip("How hard the hull must be slowing (0..1 of its bleed) for Berm to shield what it lays.")]
        [SerializeField, Range(0.01f, 1f)] float brakeShieldThreshold = 0.25f;

        [Tooltip("How much fatter the OUTER lane's prisms get at full turn intensity (X " +
                 "multiplier; 1 disables the flare). Visual flare only — it exaggerates the " +
                 "bank without changing what the trail is worth.")]
        [SerializeField, Min(1f)] float turnFlareMaxScale = 2f;

        float _turnFlare01;
        int _turnFlareLaneSign;

        [Header("Speed shape (the Manta's trail)")]
        [Tooltip("When enabled, a two-rail prism's X, Y and Z come from speed and turning (uniform width, " +
                 "longer toward Soar, taller at a crawl and in a Yawstery, inside rail shorter and outside " +
                 "longer in a turn) instead of BaseScale x the scalers. Off on every vessel that does not author it. " +
                 "Picked in the Manta Trail Lab (Docs/Manta/POLISH.md).")]
        [SerializeField] TrailSpeedShape speedShape = new();

        [Header("Stretch at very high speed (the fleet rule)")]
        [Tooltip("Past 600 u/s the gap between prisms grows and each prism lengthens and thins, complete at 1100 u/s " +
                 "(the Manta's limits, the same for every hull; Caleb, 2026-11-17). A hull that never flies that fast " +
                 "never stretches. Not used by a vessel with the speed shape on, which stretches through it.")]
        [SerializeField] TrailStretch stretch = new();

        // The vessel's yaw rate at the last lay (rad/s, + = turning right), measured lay to lay for the speed
        // shape's inside/outside rails. Only kept while the speed shape is on.
        float _layYawRate;
        Vector3 _lastLayForward;
        float _lastLayTime = -1f;
        // Every trail lays by distance (TrailSpeedShape.StepLay): the spacing behind this lay (unwarped)
        // and how far behind the vessel it goes (world units).
        float _laySpacing;
        float _layBack;

        [Header("Gap Settings")]
        [SerializeField] float offset;
        public float Offset => offset;
        public float Gap;
        public float MinimumGap = 1f;
        public Vector3 TargetScale;

        [Header("Spawner Control")]
        [SerializeField] bool spawnerEnabled = true;
        bool trailPenUp; // painting pen-up - independent of spawnerEnabled (see SetSpawnerPaused)
        bool tierHold;   // device-tier creation hold - independent of both (see SetTierHold)
        float waitTime;
        [SerializeField] float startDelay = 2.1f;

        // Trails
        public Trail Trail = new Trail();
        readonly Trail Trail2 = new Trail();

        protected IVesselStatus vesselStatus;

        // Scaling helpers
        float Xscale;
        public float XScaler = 1f;
        public float YScaler = 1f;
        public float ZScaler = 1f;

        /// <summary>
        /// A runtime multiplier on the laid prism's WIDTH (x), on top of everything else that
        /// sizes it. 1 = no change, which is every vessel that never writes it.
        ///
        /// <para>It exists because <see cref="SetNormalizedXScale"/> is a NORMALIZED dial capped at
        /// <see cref="maxBlockScale"/> and eased by an async lerp that restarts on every call - it
        /// cannot express a width that tracks an element level live, and two lerps in flight write
        /// the same field on alternating frames. A single owner writing one float per frame can.
        /// The Butterfly's Mass mode is that owner (<c>SpreadWingsActionExecutor</c>).</para>
        ///
        /// <para>A widened prism is STATED rather than grown, so the lay admits it past the
        /// pool's scale window (<see cref="Prism.AdmitTargetScale"/>, AFTER Initialize) - the
        /// interactive pool clamps x at 40, and without the admission every width past it is
        /// trimmed silently, which reads as "the element stopped doing anything".</para>
        /// </summary>
        public float WidthMultiplier { get; set; } = 1f;

        /// <summary>
        /// The height sibling of <see cref="WidthMultiplier"/>: every prism laid is this many times THICKER
        /// (its Y scale), 1 = as authored. Same single-owner contract and the same pool-window admission —
        /// the Stoat's Mass mode is its owner (<c>StoatModeExecutor</c>, the thick trail).
        /// </summary>
        public float ThicknessMultiplier { get; set; } = 1f;

        /// <summary>
        /// While set, every prism this controller lays arrives SHIELDED (the regular tier). A
        /// runtime sibling of the authored <see cref="shielded"/> flag, for an ability that armours
        /// its trail only while a MODE is live (the Butterfly's Mass-mode level 5). Composes with
        /// the drift/turn upgrade rules by OR, never replaces them.
        /// </summary>
        public bool ForceShielded { get; set; }

        // Cancellation
        CancellationTokenSource cts;
        
        bool     _dangerMode;

        // Properties
        /// <summary>The prism type this vessel lays (read by the painting toy's capture/restore).</summary>
        public PrismType SpawnPrismType => prismType;
        /// <summary>The factory channel this vessel spawns through (read by the painting toy's restore).</summary>
        public PrismEventChannelWithReturnSO PrismSpawnChannel => _onPrismSpawnedEventChannel;
        public float MinWaveLength => minWavelength;
        /// <summary>The live wavelength (drift and other rules change it); read by <c>TrailDiagnostics</c>.</summary>
        public float Wavelength => wavelength;
        /// <summary>The spacing behind the last lay, unwarped (the distance lay's nominal spacing).</summary>
        public float LaySpacing => _laySpacing;
        /// <summary>Lay gates for diagnostics: a painting/ability pen-up and the device-tier hold.</summary>
        public bool PenUp => trailPenUp;
        public bool TierHeld => tierHold;
        /// <summary>Whether a drift prism is kept behind the nose (<see cref="driftKeepsNoseClear"/>), for diagnostics.</summary>
        public bool DriftKeepsNoseClear => driftKeepsNoseClear;
        public ushort TrailLength => (ushort)Trail.TrailList.Count;

        /// <summary>
        /// The SECOND ribbon. Vessels whose spawn pattern lays a double trail put every other
        /// prism here (see <see cref="CreateBlock"/>), so anything reasoning about "the vessel's
        /// whole trail" has to walk both — reading only <see cref="Trail"/> silently misses half
        /// the mass. Read-only on purpose: the controller owns what goes in.
        /// </summary>
        public Trail SecondaryTrail => Trail2;
        /// <summary>
        /// The AUTHORED z extent of a trail prism — <see cref="BaseScale"/>.z alone.
        ///
        /// **This is not the length a prism is actually laid at.** `CreateBlock` multiplies it by
        /// `ZScaler`, the boost scale, and the cube-rooted MASS volume multiplier before spawning,
        /// so on an upgraded vessel the real prism is materially longer than this. Sizing anything
        /// geometric off this property is how the `waitTillOutsideSkimmer` clearance delay came to
        /// turn a prism's collider on while it was still inside the ship; that call site now
        /// measures the local `scale.z` instead, leaving this with no consumer in the controller.
        /// Kept as public surface, but reach for the spawn-time `scale` if you need real geometry.
        /// </summary>
        public float TrailZScale => BaseScale.z; // <- from BaseScale now

        /// <summary>The AUTHORED block size (<see cref="BaseScale"/>), for a hull that lays extra trails of the same
        /// block (the Brittle Star's Creation Mode corners). The same caveat as <see cref="TrailZScale"/>: the real lay
        /// multiplies it by the scalers, the boost scale and MASS.</summary>
        public Vector3 TrailBaseScale => BaseScale;

        // Guards on the waitTillOutsideSkimmer clearance delay (see CreateBlock). Neither is a
        // tuning dial: the speed floor stops a stationary or near-stationary vessel dividing its
        // way to an infinite delay, and the ceiling stops a slow lay leaving a prism collider-less
        // (and therefore un-hittable by ANYONE, since this delay is not owner-scoped) for longer
        // than the self-trail grace would have covered anyway.
        // Keyed by vessel name so one unwired hull cannot spam a loop that runs per prism.
        static readonly HashSet<string> _warnedNoSkimmer = new();

        const float MinClearanceSpeed = 1f;
        const float MaxClearanceWaitSeconds = 2f;

        public event Action<Prism> OnBlockSpawned;
        /// <summary>Static event: fired each time a danger block is created during overheat. Param = owner player name.</summary>
        public static event Action<string> OnDangerBlockCreated;

        private void OnDisable()
        {
            StopSpawn();

            // Deliberately NO ClearTrails() here. The wake OUTLIVES its vessel - mass is
            // conserved, the prisms stay in the world, and a rider must still be able to ride
            // them - so the Trail containers must stay live too. Clearing on disable emptied
            // the lists while every laid prism still pointed at them, and "member of an empty
            // container" reads as a one-block prismscape: the topology routed riders of any
            // DESPAWNED vessel's trail (a swapped-away Squirrel's, always) onto the SURFACE
            // follower, whose along-z "normal" on trail prisms flung the hull everywhere and
            // whose nearest-ground search hopped it between both ribbons. The Trail objects
            // are plain C# state kept alive by the prisms that reference them; they die with
            // their last prism, which is the correct lifetime. Explicit resets that MEAN to
            // drop the bookkeeping (a game-mode turn reset, the cell-swap drain) still call
            // ClearTrails() themselves - and Clear() now un-stamps membership so even those
            // leave honest container-less prisms behind, never members of an empty list.
        }

        /// <summary>Initializes and starts spawning.</summary>
        public void Initialize(IVesselStatus vesselStatus)
        {
            this.vesselStatus = vesselStatus;

            // The vessel's own wake is the one trail whose dead prisms go back to the pool after their death
            // effect (PrismRecycler; Trail.RecycleDestroyedMembers says why nothing else opts in). Set here, not
            // in the field initializer: `Trail` is a serialized field, so Unity replaces that instance on load.
            Trail.RecycleDestroyedMembers = true;
            Trail2.RecycleDestroyedMembers = true;

            waitTime = defaultWaitTime;
            wavelength = initialWavelength;
            XScaler = minBlockScale;
        }

        public void StartSpawn()
        {
            if (cts != null)
                StopSpawn();
            
            cts = CancellationTokenSource.CreateLinkedTokenSource(this.GetCancellationTokenOnDestroy());
            spawnerEnabled = true;
            
            _ = SpawnLoopAsync(cts.Token);
        }
        
        /// <summary>
        /// Stops ALL ongoing async operations (spawn loop, delayed restarts, lerps)
        /// and disables further spawning until re-initialized or a new CTS is created.
        /// </summary>
        public void StopSpawn()
        {
            spawnerEnabled = false;

            if (cts == null) 
                return;
            
            cts.Cancel();
            cts.Dispose();
            cts = null;
        }

        /// <summary>
        /// Pen-up / pen-down for systems that sculpt with the trail (e.g. the fly-by-numbers
        /// painting toy). Deliberately an INDEPENDENT axis from <see cref="spawnerEnabled"/> /
        /// <see cref="StopSpawn"/>/<see cref="StartSpawn"/> (which gameplay vessel actions own):
        /// pen-up only gates block creation, so it never resurrects a spawn loop an ability
        /// stopped, an ability's StartSpawn never overrides a held pen, and pen-down resumes
        /// instantly (no <see cref="startDelay"/>) when the loop is alive.
        /// </summary>
        public void SetSpawnerPaused(bool paused) => trailPenUp = paused;

        /// <summary>Read-only: is the spawn loop running (started by the turn, not stopped by an ability)? An ability
        /// that lays its own trail beside this one (the Brittle Star's Creation Mode pentagon) lays only while this
        /// is, so it never builds before the turn starts or after an ability stopped the trail.</summary>
        public bool SpawnerEnabled => spawnerEnabled;

        /// <summary>
        /// Device-tier creation hold: a THIRD independent axis beside <see cref="spawnerEnabled"/>
        /// and the pen, owned only by <c>MenuCrystalClickHandler</c>'s tier trail policy (on
        /// MobileLow the menu backdrop lays no trail, and freestyle trail waits while the cell is
        /// over its prism budget - Docs/PLATFORM_UNIFICATION.md §3.6). Creation-side only: a
        /// spawner that waits, which is the sanctioned lever - it never removes a prism. Its own
        /// bool so it can neither release a pen a fold, painting or cell swap is holding, nor be
        /// released by one of them.
        /// </summary>
        public void SetTierHold(bool held) => tierHold = held;

        // Frenzy hold: a FOURTH independent axis, owned only by the spawn loop itself. While the cell around the hull is in
        // a Frenzy that stops trails (FrenzyVesselRules, Garrett 2026-12-17), nothing is laid; it lifts the moment the
        // Frenzy does. Re-read a few times a second, not every frame (the lookup walks the active cells).
        const float FrenzyHoldRecheckSeconds = 0.25f;
        bool frenzyHold;
        float frenzyHoldCheckedAt = float.NegativeInfinity;

        /// <summary>True while a Frenzy in the hull's cell holds its trail.</summary>
        public bool FrenzyHoldsTrail => frenzyHold;

        void RefreshFrenzyHold()
        {
            if (Time.time - frenzyHoldCheckedAt < FrenzyHoldRecheckSeconds) return;
            frenzyHoldCheckedAt = Time.time;
            frenzyHold = FrenzyVesselRules.HoldsTrail(transform.position);
        }

        public void ToggleBlockWaitTime(bool extended)
        {
            waitTime = extended ? defaultWaitTime * 3f : defaultWaitTime;
        }

        public void SetNormalizedXScale(float normalized)
        {
            if (Mathf.Approximately(Xscale, normalized)) return;
            Xscale = Mathf.Min(normalized, 1f);
            float newScale = Mathf.Max(minBlockScale, maxBlockScale * Xscale);
            
            if (cts != null)
                _ = LerpXScalerAsync(XScaler, newScale, 1.5f, cts.Token);
        }

        public void SetDotProduct(float amount)
        {
            ZScaler = Mathf.Max(minBlockScale, maxBlockScale * (1f - Mathf.Abs(amount)));
            wavelength = Mathf.Max(minWavelength, initialWavelength * Mathf.Abs(amount));
        }

        /// <summary>
        /// Turn-trail state (the Manta's Yawstery): while a hard turn is held, the OUTER lane's
        /// prisms flare fatter with turn intensity — the bank is legible from across the cell
        /// — and, on a vessel that authors <see cref="turnUpgradeShieldsTrail"/>, prisms laid
        /// during the turn arrive SHIELDED once the Mass level-5 upgrade is live (regular
        /// shield only, per-spawn snapshot — the Heavy Trail rule with the drift swapped for
        /// the turn). Drive it every frame from whatever owns the turn
        /// (<c>YawsteryActionExecutor</c> on touch, <c>MantaAnalogTurnBoostExecutor</c> on
        /// gamepad/keyboard); 0 clears it.
        /// </summary>
        /// <param name="amount01">Turn intensity, 0..1.</param>
        /// <param name="turnSign">+1 turning right, -1 turning left — the OUTER lane is the
        /// opposite wing.</param>
        public void SetTurnTrail(float amount01, int turnSign)
        {
            _turnFlare01 = Mathf.Clamp01(amount01);
            _turnFlareLaneSign = -turnSign;
        }


        /// <summary>How hard the hull is slowing right now (0..1), from a transformer that reports it
        /// (<see cref="ITrailSlowingSource"/>, the Rhino's); 0 on every other hull.</summary>
        float BrakeSlowing01()
        {
            if (!brakeGrowth.Enabled && !brakeUpgradeShieldsTrail) return 0f;
            return vesselStatus?.VesselTransformer is ITrailSlowingSource source ? Mathf.Clamp01(source.Slowing01) : 0f;
        }

        /// <summary>Main spawn loop using UniTask.</summary>
        async UniTaskVoid SpawnLoopAsync(CancellationToken ct)
        {
            await UniTask.Delay(TimeSpan.FromSeconds(startDelay), cancellationToken: ct);

            await DistanceSpawnLoopAsync(ct);
        }

        /// <summary>
        /// The lay loop, every hull: every frame, lay when the vessel has flown a wavelength since the last prism
        /// (<see cref="TrailSpeedShape.StepLay"/>), placed back along the course to the exact wavelength point, so
        /// the spacing is even at every speed and the mass laid per second is the same at every frame rate. It
        /// replaced the timed lay (<c>UniTask.Delay(wavelength / speed)</c>, which ended on a frame and so laid up to
        /// half as much on a 30 fps phone as at 60 fps, and twice as much at 120; Docs/Manta/POLISH.md, round
        /// "trail lay by distance, fleet-wide"). Same gates as the timed loop, and a prism at least every 3 s while
        /// they hold.
        /// </summary>
        async UniTask DistanceSpawnLoopAsync(CancellationToken ct)
        {
            float travelled = float.PositiveInfinity, sinceLay = 0f;
            Vector3 lastPos = transform.position;
            while (!ct.IsCancellationRequested)
            {
                float warp = WarpFieldRuntime.ScaleAt(transform.position);
                // The distance actually flown since the last loop, read from the hull's position rather than
                // Speed x deltaTime: this loop runs BEFORE VesselTransformer.Update moves the hull, so this frame's
                // Speed x deltaTime has not been flown yet. Counting it placed the prism a whole frame's flight
                // too far back, and after a long frame (an editor hitch) right up against the previous one.
                Vector3 pos = transform.position;
                float moved = Vector3.Distance(pos, lastPos);
                lastPos = pos;
                // A jump far beyond the speed (a respawn or teleport) restarts the trail instead of laying across it.
                if (moved > Mathf.Max(vesselStatus.Speed, 10f) * Mathf.Max(Time.deltaTime, 0.1f) * 4f + 50f)
                {
                    travelled = float.PositiveInfinity;
                    moved = 0f;
                }
                RefreshFrenzyHold();
                if (spawnerEnabled && !trailPenUp && !tierHold && !frenzyHold && !vesselStatus.IsAttached && vesselStatus.Speed > 3f * warp)
                {
                    float step = moved;
                    sinceLay += Time.deltaTime;
                    // Lay spacing in unwarped lengths (it stretches past 600 u/s), then back into the warped world.
                    float nominal = LaySpacingAt(vesselStatus.Speed / Mathf.Max(warp, 1e-4f));
                    float wl = nominal * warp;
                    // Every prism is sized to the NOMINAL spacing, so lengths stay regular whatever the frame did.
                    _laySpacing = speedShape.FrameAwareSpacing ? nominal : wavelength;
                    bool lay = TrailSpeedShape.StepLay(ref travelled, step, wl, out float back);
                    if (!lay && sinceLay >= 3f)
                    {
                        lay = true; back = 0f; travelled = 0f;
                    }
                    // A long frame (a hitch, a low frame rate at Top Speed) can fly past several spacing points: lay
                    // each one back along the path, so the trail stays even. Past the cap, the rest open one gap.
                    for (int n = 0; lay; n++)
                    {
                        sinceLay = 0f;
                        _layBack = back;
                        if (n == 0 && speedShape.Enabled) MeasureLayYawRate();
                        if (Mathf.Approximately(Gap, 0f))
                        {
                            CreateBlock(ApplyBoostGap(0f), Trail);
                        }
                        else
                        {
                            CreateBlock(ApplyBoostGap(Gap * 0.5f), Trail);
                            CreateBlock(ApplyBoostGap(-Gap * 0.5f), Trail2);
                        }
                        _layBack = 0f;
                        if (n >= TrailSpeedShape.MaxLaysPerFrame - 1) { travelled = Mathf.Repeat(travelled, wl); break; }
                        lay = TrailSpeedShape.NextLay(ref travelled, wl, out back);
                    }
                }
                else
                {
                    // Gated off (stopped, pen up, too slow): the next prism goes down as soon as the gate opens.
                    travelled = float.PositiveInfinity;
                    sinceLay = 0f;
                }

                await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
        }

        /// <summary>
        /// Where a drift prism moves so none of it lies ahead of the nose: back along its own axis by half its length
        /// plus <paramref name="clearance"/>. Its angle and length are untouched, so the drift still reads in the trail.
        /// Full whenever the nose is not pointing back against the travel (nose.course 0 and up, a sideways drift
        /// included, where the prisms are longest); faded out as the nose turns past broadside (to nose.course -0.25),
        /// because a hull flying backwards would meet a prism slid back along its nose in the path it is travelling.
        /// Pure, so it is testable.
        /// </summary>
        public static Vector3 DriftNoseClearShift(Vector3 prismAxis, Vector3 course, float length, float clearance)
        {
            float k = TrailSpeedShape.Smooth(-0.25f, 0f, Vector3.Dot(prismAxis.normalized, course.normalized));
            return -prismAxis.normalized * ((length * 0.5f + clearance) * k);
        }

        /// <summary>
        /// The gap between prisms on one rail at this (unwarped) speed: the wavelength, stretched past 600 u/s (the
        /// speed shape's own stretch on the Manta, <see cref="TrailStretch"/> on every other hull), times the hull's
        /// spawn rule (<see cref="ApplyBoostSpawnDelay"/>: the Sparrow family's unboosted x2, the Shrike's and the Brittle
        /// Star's spacing multipliers). Those rules were written as a multiplier on the timed delay
        /// <c>wavelength / speed</c>, so the same multiplier on the spacing lays exactly what they meant.
        /// </summary>
        float LaySpacingAt(float speed)
        {
            float spacing = speedShape.Enabled
                ? speedShape.LaySpacing(wavelength, speed)
                : stretch.LaySpacing(wavelength, speed);
            return spacing * Mathf.Max(0.1f, ApplyBoostSpawnDelay(1f));
        }

        /// <summary>
        /// The yaw rate since the previous lay, signed so a right turn is positive (the speed shape's
        /// convention, <see cref="TrailSpeedShape.ArcFactor"/>). Lay to lay rather than per frame: the
        /// shape only reads it at a lay, and a lay is at most 3 s from the last (or it reads 0).
        /// </summary>
        void MeasureLayYawRate()
        {
            var ship = vesselStatus.ShipTransform;
            Vector3 forward = ship.forward;
            float now = Time.time, dt = now - _lastLayTime;
            _layYawRate = _lastLayTime >= 0f && dt > 1e-4f && dt <= 3.5f
                ? Vector3.SignedAngle(_lastLayForward, forward, ship.up) * Mathf.Deg2Rad / dt
                : 0f;
            _lastLayForward = forward;
            _lastLayTime = now;
        }

        async UniTask LerpXScalerAsync(float from, float to, float duration, CancellationToken ct)
        {
            float elapsed = 0f;
            while (elapsed < duration && !ct.IsCancellationRequested)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / duration);
                XScaler = Mathf.Lerp(from, to, t);
                await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
            XScaler = to;
        }

        /// <summary>
        /// Widest each rail may be squeezed to, as a fraction of the slab's half-width. See
        /// <see cref="ClampHalfGap"/>.
        /// </summary>
        const float RailFloorFraction = 0.95f;

        bool _gapOverrunReported;

        /// <summary>
        /// Bound the two-rail lay's HOLE against the slab it is cutting into.
        ///
        /// A two-rail lay is a slab of total width <c>BaseScale.x * XScaler</c> with a hole of
        /// width <see cref="Gap"/> taken out of its middle: each rail runs from <c>|halfGap|</c>
        /// out to the slab's half-width, so its width is
        /// <c>BaseScale.x * XScaler / 2 - |halfGap|</c> and the slab's OUTER edge stays put
        /// however far the hole opens.
        ///
        /// Nothing else bounds the two against each other - <see cref="Gap"/> and
        /// <see cref="XScaler"/> are driven independently (<c>GrowTrailAction</c> moves
        /// both, on separate weights, with no clamp on the gap) - and a hole wider than its slab
        /// gives a ZERO OR NEGATIVE rail. That does not fail loudly:
        /// <c>PrismScaleAnimator.SetTargetScale</c> silently clamps the axis up to its 0.5 floor
        /// while <c>xShift</c> still throws the rail <c>|halfGap|</c> out to the side, so the
        /// vessel flies on with a pair of slivers somewhere off its flank and reads as having no
        /// trail at all - the "a silent clamp is indistinguishable from a config that never
        /// applied" trap, one layer down.
        ///
        /// So it is bounded here, at the one place that knows both numbers, leaving each rail
        /// <see cref="RailFloorFraction"/> of the slab's half-width. Checked against every shipped
        /// two-rail vessel AT REST - Rhino 1.00/1.425, Squirrel 9.25/9.50, Manta 9.00/9.50,
        /// Dolphin 0.50/1.425, Serpent 0.50/1.425 - and against their <c>maxBlockScale</c>
        /// ceilings, which only widen the slab and so only loosen the bound: no authored
        /// configuration is touched, and this can only ever bite on runaway growth.
        /// </summary>
        float ClampHalfGap(float halfGap)
        {
            float limit = BaseScale.x * XScaler * 0.5f * RailFloorFraction;
            if (Mathf.Abs(halfGap) <= limit) return halfGap;

            if (!_gapOverrunReported)
            {
                _gapOverrunReported = true;
                CSDebug.LogWarning(
                    $"[PrismSpawner] {name}: trail Gap {Gap:0.##} is wider than the slab it cuts " +
                    $"(BaseScale.x {BaseScale.x:0.##} x XScaler {XScaler:0.##}). Rails would be laid " +
                    "with zero or negative width, off to the vessel's flank. Clamping - but whatever " +
                    "drives Gap is the thing to fix. Reported once per vessel.");
            }
            return Mathf.Clamp(halfGap, -limit, limit);
        }

        static readonly Unity.Profiling.ProfilerMarker s_pmCreateBlock = new("Vessel.Prism.CreateBlock");
        /// <summary>Creates a block at offset using PrismFactory via event channel.</summary>
        void CreateBlock(float halfGap, Trail trail)
        {
            using var __pm = s_pmCreateBlock.Auto();
            if (!_onPrismSpawnedEventChannel)
            {
                CSDebug.LogError("[PrismSpawner] Prism spawn event channel is not assigned.");
                return;
            }

            halfGap = ClampHalfGap(halfGap);

            // --- Compute scale from BaseScale ---
            Vector3 scale = ApplyBoostScale(new Vector3(
                BaseScale.x * XScaler / 2f - Mathf.Abs(halfGap),
                BaseScale.y * YScaler,
                BaseScale.z * ZScaler
            ));

            // Speed shape (the Manta's trail): X, Y and Z from speed and turning, never from what is near the
            // vessel. Measured in UNWARPED lengths, since the warp scales the whole lay below.
            bool shaped = speedShape.Enabled && halfGap != 0f;
            if (shaped)
            {
                float fieldScale = WarpFieldRuntime.ScaleAt(transform.position);
                float speedHere = vesselStatus.Speed / Mathf.Max(fieldScale, 1e-4f);
                float spacing = _laySpacing > 0f ? _laySpacing : wavelength;
                scale = speedShape.Evaluate(BaseScale.y, BaseScale.z, halfGap, speedHere, _turnFlare01,
                    _layYawRate, (int)Mathf.Sign(halfGap), spacing);
            }
            else if (!speedShape.Enabled)
            {
                // The fleet stretch (past 600 u/s only): the hull's own prism, longer and thinner.
                float fieldScale = WarpFieldRuntime.ScaleAt(transform.position);
                float speedHere = vesselStatus.Speed / Mathf.Max(fieldScale, 1e-4f);
                scale = stretch.Apply(scale, speedHere, _laySpacing > 0f ? _laySpacing : wavelength);
            }

            // MASS -> trail prism volume: live per-spawn read of the prefab-authored
            // ElementalFloat (1x when disabled). Cube root per axis so VOLUME scales
            // linearly with the element level; the mass still flows through the normal
            // conserved spawn channel.
            float volumeMult = trailVolume.EvaluateLive(vesselStatus);
            if (volumeMult > 0f && !Mathf.Approximately(volumeMult, 1f))
                scale *= Mathf.Pow(volumeMult, 1f / 3f);

            // Braker Maker (the Rhino's Mass): a slowing hull lays bigger prisms.
            float slowing = BrakeSlowing01();
            float brake = BrakerMaker.Scale(brakeGrowth.Enabled ? brakeGrowth.EvaluateReplicated(vesselStatus) : 1f, slowing);
            bool braked = brake > 1.0001f;
            if (braked) scale *= brake;

            bool thickened = ThicknessMultiplier > 1.0001f;
            if (thickened) scale.y *= ThicknessMultiplier;
            bool widened = WidthMultiplier > 1.0001f || thickened || shaped || braked;
            if (WidthMultiplier > 1.0001f) scale.x *= WidthMultiplier;

            // Yawstery flare: the OUTER lane fattens with turn intensity, so a hard bank throws
            // visibly flared prisms off the outer wing. Applied BEFORE xShift is derived so
            // the flared rail still nests against the gap edge rather than drifting outboard.
            if (_turnFlare01 > 0.01f && halfGap != 0f
                && (int)Mathf.Sign(halfGap) == _turnFlareLaneSign
                && turnFlareMaxScale > 1f)
                scale.x *= Mathf.Lerp(1f, turnFlareMaxScale, _turnFlare01);

            // Warp field (Docs/WARP_FIELD.md): every length of the lay — the prism, the lane gap,
            // the offset behind the hull — shrinks with the vessel, so a shrunken vessel lays a
            // trail that looks exactly like its own to itself. Exactly 1 with no field.
            float warp = WarpFieldRuntime.ScaleAt(transform.position);
            bool warped = !Mathf.Approximately(warp, 1f);
            if (warped)
            {
                scale *= warp;
                halfGap *= warp;
            }

            // --- Position & Rotation ---
            Quaternion rot = vesselStatus.blockRotation;
            float xShift = halfGap == 0 ? 0 : (scale.x / 2f + Mathf.Abs(halfGap)) * Mathf.Sign(halfGap);
            Vector3 pos = transform.position - vesselStatus.Course * (offset * warp + _layBack)
                        + vesselStatus.ShipTransform.right * xShift;
            if (driftKeepsNoseClear && vesselStatus.IsDrifting)
                pos += DriftNoseClearShift(rot * Vector3.forward, vesselStatus.Course, scale.z,
                                           driftNoseClearance * warp);

            // --- Ask factory to spawn Interactive prism (pooled) ---
            var ret = _onPrismSpawnedEventChannel.RaiseEvent(new PrismEventData
            {
                ownDomain     = vesselStatus.Domain,
                Rotation      = rot,
                SpawnPosition = pos,
                Scale         = scale,
                PrismType     = prismType
            });

            if (!ret.SpawnedObject || !ret.SpawnedObject.TryGetComponent(out Prism prism))
            {
                CSDebug.LogError("[PrismSpawner] Factory returned null or missing Prism component.");
                return;
            }

            // Target scale (also sent in event; set here for gameplay logic)
            prism.TargetScale = scale;

            prism.ownerID = vesselStatus.PlayerName;

            // Team
            prism.ChangeTeam(vesselStatus.Domain);

            // Wait time — how long this prism's collider stays off so the vessel that laid it can
            // get clear. Measured against `scale.z`, the length this prism is ACTUALLY being laid
            // at, not the authored `TrailZScale` (= BaseScale.z) it used to use: BaseScale.z omits
            // both ZScaler and the MASS volume multiplier applied above, so an upgraded vessel
            // laying stretched mass had its collider come on while the prism was still inside the
            // ship. Un-upgraded vessels are unchanged — with ZScaler 1 and no boost/volume scaling
            // `scale.z` IS `BaseScale.z`, so this only ever lengthens the delay when the prism is
            // genuinely longer.
            //
            // Note this delay hides the prism from EVERYONE, which is why it stays a geometry
            // correction and is not the lever for self-trail contact: that is owner-scoped and
            // lives in SelfTrailContactConfigSO.
            //
            // `skimmer` is a per-vessel serialized reference, and an unwired one used to throw
            // here — on EVERY spawn, from inside the UniTaskVoid spawn loop, which swallows the
            // exception and ends the loop. That vessel then lays NOTHING for the rest of its
            // life, which on screen is a ship flying with no trail: the one symptom that reads
            // as a missing FEATURE rather than as a missing reference. Degrade to the authored
            // wait and say so once, by vessel, so the next hull authored without it loses a
            // clearance delay instead of its whole trail.
            prism.waitTime = waitTillOutsideSkimmer && skimmer
                ? Mathf.Min((skimmer.transform.localScale.z * warp + scale.z) /
                            Mathf.Max(vesselStatus.Speed, MinClearanceSpeed),
                            MaxClearanceWaitSeconds)
                : waitTime;

            if (waitTillOutsideSkimmer && !skimmer && _warnedNoSkimmer.Add(name))
                CSDebug.LogWarning(
                    $"[VesselPrismController] '{name}' has waitTillOutsideSkimmer on with no " +
                    "skimmer assigned — laying prisms with the authored wait instead. Wire the " +
                    "vessel's near-field Skimmer on this component, or switch the flag off.", this);

            if (_dangerMode)
            {
                // The flag is the whole job: Prism.Initialize sees IsDangerous and runs
                // MakeDangerous() through the real pipeline — per-domain theme danger
                // material + the one color-transition engine (clock-material or legacy;
                // Docs/PRISM_ANIMATION.md). The former direct blend/sharedMaterial write
                // here cloned materials, fought that pipeline, and was invisible on the
                // instanced render path (disabled MeshRenderer).
                try { prism.prismProperties.IsDangerous = true; } catch { /* ignore */ }

                OnDangerBlockCreated?.Invoke(vesselStatus.PlayerName);
            }

            
            // Shield. BASE 'armoured drift line': trail prisms arrive shielded while DRIFTING,
            // with NO elemental gate (per-spawn snapshot; regular shield only). Straight-line
            // trail stays unshielded - the armor is the drift line's reward, and it is the reward
            // for drifting rather than for levelling, which is why the Mass-5 gate came off.
            // 'Shielded Turn Trails' is the same rule with the drift swapped for a held hard
            // TURN (the Manta's Yawstery, above half intensity) and KEEPS its Mass-5 gate - that
            // is the Manta's shipped level-5, and nothing about this hull's re-cut touches it.
            // ForceShielded is the base branch's unconditional override and composes with both.
            if (shielded || ForceShielded || (driftShieldsTrail
                             && vesselStatus is { IsDrifting: true })
                         || (turnUpgradeShieldsTrail
                             && _turnFlare01 >= 0.5f
                             && vesselStatus.ElementalAbilityHandler?.IsUpgradeActive(Element.Mass) == true)
                         || (brakeUpgradeShieldsTrail
                             && slowing >= brakeShieldThreshold
                             && vesselStatus.ElementalAbilityHandler?.IsUpgradeActive(Element.Mass) == true))
                prism.prismProperties.IsShielded = true;

            // Add to trail & initialize
            trail.Add(prism);
            prism.prismProperties.Index = (ushort)trail.GetBlockIndex(prism);   // O(1) map read; was an O(n) IndexOf per lay
            prism.Initialize(vesselStatus.PlayerName);

            // A WIDENED prism is a stated size, not a grown one: admit it past the pool's scale
            // window AFTER Initialize (whose ResetState restores and re-clamps that window), or
            // everything past x = 40 is trimmed with no error. Un-widened lays are untouched, so
            // every vessel that never writes WidthMultiplier is byte-identical. A THICKENED prism
            // (ThicknessMultiplier, the Stoat's Mass mode) is stated the same way: y = 10 is the window.
            // A WARPED prism is a stated size too, and usually far BELOW the pool's window (the
            // trail's 0.5 floor would otherwise turn a 1% vessel's prisms into boulders).
            if (widened || warped)
            {
                prism.AdmitTargetScale(scale);
                prism.TargetScale = scale;
            }

            // AFTER Initialize (pool-reuse reset clears membership - AssignTrail's contract).
            // This stamp is what makes a wake block a member of ITS ribbon: without it every
            // wake prism either had NO container (fresh instance - the attach gate refused it)
            // or a STALE one from a previous pooled life (the gate passed against the wrong
            // ribbon and the ride followed garbage). The twin trails were always two separate
            // Trail objects; this is what finally lets a rider see that.
            prism.AssignTrail(trail);

            // Events
            OnBlockSpawned?.Invoke(prism);
        }

        public List<Prism> GetLastTwoBlocks()
        {
            if (Trail2.TrailList.Count > 0)
                return new List<Prism> { Trail.TrailList[^1], Trail2.TrailList[^1] };
            return null;
        }
        
        /// <param name="dangerMat">LEGACY — ignored. The danger paint comes from the
        /// state pipeline (per-domain theme danger material via IsDangerous →
        /// Prism.Initialize → MakeDangerous), never a direct renderer write
        /// (Docs/PRISM_ANIMATION.md §3.8). Parameter kept for caller compatibility.</param>
        public void EnableDangerMode(Material dangerMat, Vector3 scaleMult, float lerpSeconds = 0f,
            float blendSeconds = 0f, bool append = true)
        {
            _dangerMode = true;
            LerpScaleMultipliers(scaleMult, lerpSeconds);
        }

        public void DisableDangerMode(float lerpSeconds = 0f)
        {
            _dangerMode = false;
            LerpScaleMultipliers(Vector3.one, lerpSeconds);
        }


        async void LerpScaleMultipliers(Vector3 targetMult, float seconds)
        {
            float t = 0f;
            float dur = Mathf.Max(0f, seconds);
            float sx0 = XScaler, sy0 = YScaler, sz0 = ZScaler;
            float sx1 = Mathf.Max(0.0001f, targetMult.x);
            float sy1 = Mathf.Max(0.0001f, targetMult.y);
            float sz1 = Mathf.Max(0.0001f, targetMult.z);

            if (dur <= 0f)
            {
                XScaler = sx1; YScaler = sy1; ZScaler = sz1;
                return;
            }

            var ct = this.GetCancellationTokenOnDestroy();
            while (t < dur && !ct.IsCancellationRequested)
            {
                t += Time.deltaTime;
                float a = Mathf.Clamp01(t / dur);
                XScaler = Mathf.Lerp(sx0, sx1, a);
                YScaler = Mathf.Lerp(sy0, sy1, a);
                ZScaler = Mathf.Lerp(sz0, sz1, a);
                await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
            XScaler = sx1; YScaler = sy1; ZScaler = sz1;
        }

        public void ClearTrails()
        {
            Trail.Clear();
            Trail2.Clear();
        }

        protected virtual Vector3 ApplyBoostScale(Vector3 scale)
        {
            return scale;
        }
        
        protected virtual float ApplyBoostGap(float halfGap)
        {
            return halfGap;
        }
        
        protected virtual float ApplyBoostSpawnDelay(float delay)
        {
            return delay;
        }
    }

    /// <summary>A transformer that knows how hard its hull is slowing (the Rhino's throttle): the trail's Braker Maker reads it.</summary>
    public interface ITrailSlowingSource
    {
        /// <summary>0 holding speed or speeding up, 1 slowing at the hull's full bleed.</summary>
        float Slowing01 { get; }
    }

    /// <summary>Braker Maker's rule, pure so <c>RhinoReworkTests</c> can hold it.</summary>
    public static class BrakerMaker
    {
        /// <summary>The trail prism's scale while slowing: 1 + (growth - 1) x slowing.</summary>
        public static float Scale(float growth, float slowing01) =>
            1f + Mathf.Max(0f, growth - 1f) * Mathf.Clamp01(slowing01);
    }
}
