using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Squirrel "Oak Trunk" tube ability. Pressing the ability trigger lays an <b>arrangement of
    /// prisms</b> straight out in front of the vessel: a long tube of thick danger prisms along the
    /// nose / flight direction so a Squirrel flying straight rockets through the hollow centre and
    /// skims the whole danger wall (10x boost energy per danger skim) while it obstructs everyone
    /// else - danger prisms slam any vessel body that touches them, friendly fire included (locked
    /// design). No preview; it just places.
    ///
    /// The placement is led by the vessel's speed (<see cref="LeadSeconds"/>) so it appears a fixed
    /// travel-time ahead. Every ring is laid through the shared <see cref="BoostRingBuilder"/> (the
    /// same primitive behind the omnicrystal and joust rings): real conserved mass from the dedicated
    /// <b>Boost</b> prism POOL, blooming in (continuity law) with a FULL-SIZE collider from frame 0,
    /// registering with <see cref="PrismSpatialIndex"/>, and only ever removed by an active force
    /// (skim/ability/fauna) - never a timer. See <c>SQUIRREL_TUBE.md</c>.
    /// Everything below is designer-tunable; the <see cref="Radius"/> in particular must be tuned
    /// in-editor so a level-0 Space Skimmer sphere reaches the ring while the vessel body clears it.
    /// </summary>
    [CreateAssetMenu(fileName = "SquirrelTubeAction", menuName = "ScriptableObjects/Vessel Actions/Squirrel Tube")]
    public class SquirrelTubeActionSO : ShipActionSO
    {
        [Header("Prism")]
        [Tooltip("Lay the wall as danger prisms (slam on body contact, 10x skim energy).")]
        [SerializeField] private bool danger = true;

        [Header("Tube Geometry")]
        [Tooltip("Radius of the prism ring in world units. Tune so a level-0 Space skimmer sphere " +
                 "reaches the ring from the axis while the vessel body flies clear of it.")]
        [SerializeField] private float radius = 8f;

        [Tooltip("Prisms per ring at the resting Mass level. More segments = a denser, more " +
                 "skimmable wall. Mass multiplies it (segmentsMultiplierAtFullMass).")]
        [SerializeField] private int segments = 8;

        [Tooltip("Number of rings along the axis. Length = (rings - 1) * ringSpacing. Make it long.")]
        [SerializeField] private int rings = 44;

        [Tooltip("Distance between rings along the tube axis (world units).")]
        [SerializeField] private float ringSpacing = 6f;

        [Tooltip("Uniform world scale each wall prism grows to. Larger = thicker trunk.")]
        [SerializeField] private float prismScale = 6f;

        [Header("Placement")]
        [Tooltip("Seconds of travel ahead of the vessel the tube mouth forms - the offset is " +
                 "speed * leadSeconds, so a faster Squirrel places it further out.")]
        [SerializeField] private float leadSeconds = 1f;

        [Tooltip("Minimum offset ahead of the vessel (world units), so the tube never forms on top " +
                 "of the vessel when slow or stopped.")]
        [SerializeField] private float forwardOffset = 24f;

        [Header("Spawn / Cooldown")]
        [Tooltip("Wall prisms laid per frame, to spread the spawn spike.")]
        [SerializeField] private int spawnPerFrame = 24;

        [Tooltip("Seconds before the ability can be used again after it forms. Keep it long.")]
        [SerializeField] private float cooldown = 20f;

        [Header("Elemental (Time) - how often")]
        [Tooltip("TIME -> cooldown: multiplier on Cooldown at Time level 10 (1 at resting level, " +
                 "extrapolates into the deficit band so debuffed Time LENGTHENS the cooldown). " +
                 "Moved back from Mass to Time 2026-12-11 (canon finding:tempo-leaks: a shorter " +
                 "cooldown is Time's verb), number unchanged. The asset key never changed.")]
        [FormerlySerializedAs("cooldownMultiplierAtFullMass")]
        [SerializeField] private float cooldownMultiplierAtFullTime = 0.5f;

        [Tooltip("Floor for the Time cooldown multiplier so overcharge can never zero the cooldown.")]
        [SerializeField] private float minCooldownMultiplier = 0.35f;

        [Header("Elemental (Mass) - how much")]
        [Tooltip("MASS -> prisms per ring: multiplier on Segments at Mass level 10 (1 at resting " +
                 "level, rounded to whole prisms, never below Segments). The ring is this hull's " +
                 "mass-CREATION ability, so Mass owns how much danger mass each ring lays: 8 -> 12 " +
                 "at level 10 with the shipped asset (canon finding:tempo-leaks, 2026-12-11). Read " +
                 "at the REPLICATED level, because every peer lays the ring for itself.")]
        [SerializeField, Min(1f)] private float segmentsMultiplierAtFullMass = 1.5f;

        [Tooltip("MASS level-5 'Twin Rings': extra rings added to the tube while the Mass " +
                 "elemental upgrade is active (per-deploy snapshot).")]
        [SerializeField] private int upgradeExtraRings = 1;

        public bool Danger => danger;
        public float Radius => radius;
        public int Segments => Mathf.Max(3, segments);
        public int Rings => Mathf.Max(1, rings);
        public float RingSpacing => Mathf.Max(0.01f, ringSpacing);
        public float PrismScale => Mathf.Max(0.01f, prismScale);
        public float LeadSeconds => Mathf.Max(0f, leadSeconds);
        public float ForwardOffset => forwardOffset;
        public int SpawnPerFrame => Mathf.Max(1, spawnPerFrame);
        public float Cooldown => Mathf.Max(0f, cooldown);
        public float CooldownMultiplierAtFullTime => cooldownMultiplierAtFullTime;
        public float SegmentsMultiplierAtFullMass => segmentsMultiplierAtFullMass;
        public float MinCooldownMultiplier => Mathf.Max(0.01f, minCooldownMultiplier);
        public int UpgradeExtraRings => Mathf.Max(0, upgradeExtraRings);

        /// <summary>Total axial length the tube spans, from the first ring to the last.</summary>
        public float Length => (Rings - 1) * RingSpacing;
        /// <summary>It lays a ring of danger prisms, which every peer lays for itself: an AI's press must run on every peer (<see cref="ShipActionSO.AutopilotPressTravels"/>).</summary>
        public override bool AutopilotPressTravels => true;


        public override void StartAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
            => execs?.Get<SquirrelTubeActionExecutor>()?.Begin(this, vesselStatus);

        public override void StopAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
            => execs?.Get<SquirrelTubeActionExecutor>()?.Commit(this, vesselStatus);
    }
}
