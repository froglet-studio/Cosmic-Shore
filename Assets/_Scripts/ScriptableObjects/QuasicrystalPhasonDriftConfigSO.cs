using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Tuning for the quasicrystal flora's PHASON DRIFT (<c>QuasicrystalPhasonDrift</c>,
    /// <c>QuasicrystalPhasonWindow</c>, Docs/ECOSYSTEM.md 37.13).
    ///
    /// The lattice is a slice through six dimensions, and the slice has a window. The drift slides
    /// that window, slowly and without end, along a closed path. A strut whose end falls outside
    /// it is DESTROYED - the ordinary destruction, so whatever rode it drops into space - and the
    /// plant grows the strut the new window allows instead, a short hop away. The crystals do not
    /// move and no plant dies of it: the struts re-tile round the hearts.
    ///
    /// This asset holds the dials only. Where the window is, where the sweep stands and what it
    /// has dissolved are in <c>QuasicrystalPhasonDrift</c>.
    ///
    /// Place the asset at <c>Resources/QuasicrystalPhasonDriftConfig</c>. With no asset the
    /// defaults below apply, and the default is OFF.
    /// </summary>
    [CreateAssetMenu(fileName = "QuasicrystalPhasonDriftConfig",
        menuName = "ScriptableObjects/Ecology/Quasicrystal Phason Drift Config")]
    public class QuasicrystalPhasonDriftConfigSO : ScriptableObject
    {
        /// <summary>The furthest the window may be carried, in edge lengths
        /// (<c>QuasicrystalPhasonWindow.MaxRadius</c>; a test holds the two equal).</summary>
        public const float MaxRadius = 0.4f;

        [Header("Drift")]
        [Tooltip("Master switch. Off walks the window home at the same slow pace, dissolving what the shipped " +
                 "lattice does not hold and letting the plants regrow what it does, and then the system costs " +
                 "nothing and the lattice is the static one again.")]
        [SerializeField] bool enabled = false;

        [Tooltip("Blend weight, 0 to 1, multiplied onto the radius. This is the dial gameplay multiplies at " +
                 "runtime (QuasicrystalPhasonDrift.RuntimeWeight): 0 brings the window home.")]
        [Range(0f, 1f)]
        [SerializeField] float weight = 1f;

        [Header("Path of the window in perp space")]
        [Tooltip("How far the window wanders from where it shipped, in lattice edge lengths. It decides how " +
                 "much of the structure differs from the shipped lattice at any moment: about 5% of its struts " +
                 "are gone, and as many new ones stand a hop away, at 0.05 to 0.1; 13% at 0.2; 20% at 0.3 " +
                 "(measured on a 3,216-strut patch). No heart can leave " +
                 "the window below 0.85, and the founding crystal keeps all twelve of its struts below 0.48; " +
                 "the dial stops at 0.4. At 0.1 a heart away from the origin holds nine to twelve.")]
        [Range(0f, MaxRadius)]
        [SerializeField] float driftRadius = 0.1f;

        [Tooltip("Whole turns each perp axis makes per loop. Integers, so the loop closes exactly. Lower " +
                 "numbers make a shorter path and so less re-tiling per loop: at radius 0.1, (1, 2, 3) " +
                 "replaces about 49% of struts per loop and (3, 4, 5) about 100%.")]
        [SerializeField] Vector3Int pathFrequencies = new(1, 2, 3);

        [Tooltip("Phase of each axis at the start of the loop, in radians.")]
        [SerializeField] Vector3 pathPhases = new(0f, 1.3f, 2.1f);

        [Tooltip("Seconds for one whole loop when the budget below is not what limits it. This is the " +
                 "FASTEST the window moves: a colony too large for the dissolve ration runs its loop slower.")]
        [Min(60f)]
        [SerializeField] float loopSeconds = 3600f;

        [Header("Thresholds")]
        [Tooltip("How far inside the window BOTH ends of an edge must be before a plant may lay a strut " +
                 "there, in edge lengths. A strut dissolves only once an end is outside, so this gap is what " +
                 "stops a strut on the window's face from being laid and dissolved on alternate sweeps, and " +
                 "it makes the old strut go before the new one a hop away can come. Edges inside the gap " +
                 "stand empty, so wider means a sparser structure mid-drift: in simulation 0.004 kept 94% to " +
                 "100% of a patch's struts standing (99% on average) and 0.01 kept 88% to 100% (97%).")]
        [Range(0.002f, 0.05f)]
        [SerializeField] float layMargin = 0.004f;

        [Header("Budget (what keeps it cheap)")]
        [Tooltip("Struts tested per frame, across every colony in the game. Most cost one compare (a strut " +
                 "deeper in the shipped window than the window has moved cannot be outside); the rest cost " +
                 "thirty dot products. No allocation.")]
        [Min(1)]
        [SerializeField] int strutsPerFrame = 128;

        [Tooltip("The most struts dissolved per second on average, across every colony in the game (and " +
                 "never more than one in a frame). Each is one ordinary prism destruction. A sweep that needs " +
                 "one it cannot yet afford waits at that strut, and the window waits with it. At the defaults " +
                 "the drift replaces roughly 60% to 80% of a colony's struts per loop, so one a second carries " +
                 "a 5,600-strut colony round in about two hours and a 12,000-strut one in about three.")]
        [Min(0.05f)]
        [SerializeField] float maxDissolvesPerSecond = 1f;

        [Tooltip("The furthest the window may move per sweep of the population, in edge lengths. Never more " +
                 "than half the lay margin, whatever is set here: that is what guarantees a strut that left " +
                 "the window has been dissolved before its replacement may be laid.")]
        [Range(0.0005f, 0.02f)]
        [SerializeField] float maxStepPerSweep = 0.002f;

        public bool Enabled => enabled;
        public float Weight => Mathf.Clamp01(weight);
        public float DriftRadius => Mathf.Clamp(driftRadius, 0f, MaxRadius);
        public Vector3Int PathFrequencies => pathFrequencies;
        public Vector3 PathPhases => pathPhases;
        public float LoopSeconds => Mathf.Max(60f, loopSeconds);
        public float LayMargin => Mathf.Clamp(layMargin, 0.002f, 0.05f);
        public int StrutsPerFrame => Mathf.Max(1, strutsPerFrame);
        public float MaxDissolvesPerSecond => Mathf.Max(0.05f, maxDissolvesPerSecond);
        public float MaxStepPerSweep => Mathf.Min(Mathf.Clamp(maxStepPerSweep, 0.0005f, 0.02f), 0.5f * LayMargin);
    }
}
