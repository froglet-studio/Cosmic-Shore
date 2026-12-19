using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Tuning for the quasicrystal flora's STAR SHIELDS (<c>QuasicrystalStarShields</c>,
    /// <c>QuasicrystalStarField</c>, Docs/ECOSYSTEM.md 37.12).
    ///
    /// A slow interference field runs through every quasicrystal colony. Where it is bright the
    /// struts ARM - a real shield, the ordinary state in every respect - and where it fades they
    /// drop it, so twelve-strut icosahedral stars light up round the lattice's local symmetry
    /// centres, dissolve, and light up round others while the structure itself holds still.
    ///
    /// This asset holds the dials only. Everything that changes at runtime - where the field is
    /// on its loop, which struts it has armed, the sweep's place - is in
    /// <c>QuasicrystalStarShields</c>.
    ///
    /// Place the asset at <c>Resources/QuasicrystalStarShieldConfig</c>. With no asset the
    /// defaults below apply, and the default is OFF.
    /// </summary>
    [CreateAssetMenu(fileName = "QuasicrystalStarShieldConfig",
        menuName = "ScriptableObjects/Ecology/Quasicrystal Star Shield Config")]
    public class QuasicrystalStarShieldConfigSO : ScriptableObject
    {
        [Header("Field")]
        [Tooltip("Master switch. Off arms nothing; struts the field armed while it was on drop their " +
                 "shields over the next sweeps, at the same budget, and then the system costs nothing.")]
        [SerializeField] bool enabled = false;

        [Tooltip("Blend weight, 0 to 1. The field is multiplied by it before the thresholds are read, so " +
                 "lowering it lights fewer stars and for less of the loop; below armAt / 6 (0.83 at the " +
                 "default) nothing arms, and what is armed drops. This is the dial gameplay multiplies at " +
                 "runtime (QuasicrystalStarShields.RuntimeWeight).")]
        [Range(0f, 1f)]
        [SerializeField] float weight = 1f;

        [Header("Path of the offset in perp space")]
        [Tooltip("How far the field's offset wanders from the window centre, in lattice edge lengths. " +
                 "At 0 the stars sit on the plant hearts and never move. Inside 0.3 the bright centres are " +
                 "twelve-coordinated, so the stars are whole (99% of armed struts in a whole star at the " +
                 "default thresholds). Wider gives more variety and more PARTIAL stars (90% at 0.45).")]
        [Range(0f, 1.2f)]
        [SerializeField] float pathRadius = 0.3f;

        [Tooltip("Whole turns each perp axis makes per loop. Integers, so the loop closes exactly; pairwise " +
                 "coprime, so the path does not retrace itself inside one loop.")]
        [SerializeField] Vector3Int pathFrequencies = new(3, 4, 5);

        [Tooltip("Phase of each axis at the start of the loop, in radians. Chosen so the loop does not start " +
                 "at the window centre on all three axes at once.")]
        [SerializeField] Vector3 pathPhases = new(0f, 1.3f, 2.1f);

        [Tooltip("Seconds for one whole loop when the budget below is not what limits it. This is the " +
                 "FASTEST the field moves: a colony too large for the budget simply runs its loop slower.")]
        [Min(30f)]
        [SerializeField] float loopSeconds = 600f;

        [Header("Thresholds (the contrast curve)")]
        [Tooltip("A strut ARMS when the weighted field at either of its ends reaches this. The field is 6 at " +
                 "a vertex the offset sits exactly on and falls off as 6 - pi^2 d^2 with the perp distance d, " +
                 "so 5.0 lights the vertices within 0.32. Lower arms more of the lattice at once and more " +
                 "partial stars; measured on a 9,096-strut patch at path radius 0.3, with the drop value half " +
                 "a point under: 4.5 arms 10% at a time (94% of it in whole stars), 5.0 arms 5% (99%), 5.4 " +
                 "arms 2% (100%).")]
        [Range(0f, 6f)]
        [SerializeField] float armAt = 5f;

        [Tooltip("An armed strut DROPS when the weighted field falls to this. Kept under the arm value so a " +
                 "strut on the edge of a star does not arm and drop on alternate sweeps.")]
        [Range(0f, 6f)]
        [SerializeField] float dropAt = 4.5f;

        [Header("Budget (what keeps it cheap)")]
        [Tooltip("Struts whose field is evaluated per frame, across every colony in the game. Twelve cosines " +
                 "each, no allocation. The whole population is swept at this rate; one sweep is one still " +
                 "picture of the field.")]
        [Min(1)]
        [SerializeField] int strutsPerFrame = 128;

        [Tooltip("The most shields raised or dropped per second on average, across every colony in the game " +
                 "(and never more than one in a frame). Each is " +
                 "one ordinary shield transition (a material stamp, a shared mesh, and one debris entity on " +
                 "a drop). A sweep that needs a change it cannot yet afford waits, and the field with it. At " +
                 "the default thresholds and radius a strut changes about 0.94 times per loop, so a 600 s loop " +
                 "asks for about 1.6 changes a second per thousand struts.")]
        [Min(0.1f)]
        [SerializeField] float maxChangesPerSecond = 12f;

        [Tooltip("A dropped star shield folds back into its strut where it stands: one stamp on the strut's own " +
                 "render entity, and no debris entity. Off, each drop sheds debris as a broken shield does. " +
                 "Read when a strut is laid.")]
        [SerializeField] bool foldDrops = true;

        [Tooltip("The furthest the field may advance per sweep, as a share of the loop. It bounds how many " +
                 "struts one sweep can change, which is what makes the budget self-limiting: a larger " +
                 "population or a tighter budget slows the loop instead of smearing the pattern.")]
        [Range(0.00005f, 0.01f)]
        [SerializeField] float maxLoopSharePerSweep = 0.004f;

        public bool Enabled => enabled;
        public float Weight => Mathf.Clamp01(weight);
        public float PathRadius => Mathf.Max(0f, pathRadius);
        public Vector3Int PathFrequencies => pathFrequencies;
        public Vector3 PathPhases => pathPhases;
        public float LoopSeconds => Mathf.Max(30f, loopSeconds);
        // Never 0: a field weighted to nothing must arm nothing and hold nothing.
        public float ArmAt => Mathf.Max(0.01f, armAt);
        public float DropAt => Mathf.Clamp(dropAt, 0.005f, ArmAt);
        public int StrutsPerFrame => Mathf.Max(1, strutsPerFrame);
        public float MaxChangesPerSecond => Mathf.Max(0.1f, maxChangesPerSecond);
        public bool FoldDrops => foldDrops;
        public float MaxLoopSharePerSweep => Mathf.Clamp(maxLoopSharePerSweep, 0.00005f, 0.01f);
    }
}
