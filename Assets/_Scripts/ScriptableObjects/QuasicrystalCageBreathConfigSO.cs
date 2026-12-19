using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Tuning for the quasicrystal flora's CAGE BREATH (<c>QuasicrystalCageBreath</c>,
    /// <c>QuasicrystalCages</c>, Docs/ECOSYSTEM.md 37.17).
    ///
    /// A colony that asks for it (FloraVariantTuning.QuasicrystalCageBreath) keeps the shipped lattice and
    /// growth, and adds two things. Each plant, on its own clock, hops four struts across a rhombic
    /// dodecahedron to the mirror seat inside it and brings them home a few seconds later. And a strut wears
    /// its element's state while a cage it is an edge of is complete: Mass shields thin rhombohedra, Charge
    /// makes rhombic icosahedra dangerous, Space shields rhombic dodecahedra, Time makes rhombic triacontahedra
    /// dangerous (Garrett, 2026-12-12).
    ///
    /// This asset holds the dials only; the colonies' books are in <c>QuasicrystalCageBreath</c>. Place the
    /// asset at <c>Resources/QuasicrystalCageBreathConfig</c>. With no asset the defaults below apply. No
    /// colony breathes unless its own config asks.
    /// </summary>
    [CreateAssetMenu(fileName = "QuasicrystalCageBreathConfig",
        menuName = "ScriptableObjects/Ecology/Quasicrystal Cage Breath Config")]
    public class QuasicrystalCageBreathConfigSO : ScriptableObject
    {
        [Header("Hops")]
        [Tooltip("Master switch for the hops. Off stops new hops and lets every hop that is out come home; the " +
                 "cages go on deciding the states. The quasicages console command overrides it for a session.")]
        [SerializeField] bool hopsEnabled = true;

        [Tooltip("Seconds between one plant's hops. A colony of twenty plants makes twenty hops in this time.")]
        [Range(0.2f, 30f)]
        [SerializeField] float secondsPerHop = 1.6f;

        [Tooltip("Hops one plant may have away from home at once. Each is four struts.")]
        [Range(0, 12)]
        [SerializeField] int hopsOutPerPlant = 4;

        [Tooltip("The least and most seconds a hop stays out before its plant brings it home.")]
        [SerializeField] Vector2 dwellSeconds = new(3f, 9f);

        [Tooltip("Struts a plant looks at for somewhere to hop before giving up this turn.")]
        [Range(1, 32)]
        [SerializeField] int tries = 10;

        [Tooltip("Seconds a strut takes to glide across. Its collider is at the far seat from the first frame; " +
                 "only the picture travels.")]
        [Range(0.1f, 3f)]
        [SerializeField] float glideSeconds = 0.55f;

        [Tooltip("Seconds past its dwell after which a hop that still cannot come home whole is brought home " +
                 "with whichever of its struts can move, and its places are given back to the plant to regrow.")]
        [Range(2f, 120f)]
        [SerializeField] float giveUpSeconds = 20f;

        [Header("States")]
        [Tooltip("The state the edges of a complete thin rhombohedron wear on a MASS colony.")]
        [SerializeField] BreathingCrystalStrutState massMakes = BreathingCrystalStrutState.Shield;

        [Tooltip("The state the edges of a complete rhombic icosahedron wear on a CHARGE colony.")]
        [SerializeField] BreathingCrystalStrutState chargeMakes = BreathingCrystalStrutState.Danger;

        [Tooltip("The state the edges of a complete rhombic dodecahedron wear on a SPACE colony.")]
        [SerializeField] BreathingCrystalStrutState spaceMakes = BreathingCrystalStrutState.Shield;

        [Tooltip("The state the edges of a complete rhombic triacontahedron wear on a TIME colony.")]
        [SerializeField] BreathingCrystalStrutState timeMakes = BreathingCrystalStrutState.Danger;

        [Header("Budget, for all breathing colonies together")]
        [Tooltip("The most hops started or brought home in one frame.")]
        [Range(1, 16)]
        [SerializeField] int maxHopsPerFrame = 2;

        [Tooltip("The most strut state changes in one frame. A shield change is the dear one. What does not fit " +
                 "waits its turn, so a burst costs a slower change, never a hitch.")]
        [Range(1, 256)]
        [SerializeField] int maxStateChangesPerFrame = 24;

        [Tooltip("Struts looked at each frame for one that has been destroyed, so its cages are let go.")]
        [Range(8, 1024)]
        [SerializeField] int sweepPerFrame = 96;

        public bool HopsEnabled => hopsEnabled;
        public float SecondsPerHop => Mathf.Max(0.2f, secondsPerHop);
        public int HopsOutPerPlant => Mathf.Max(0, hopsOutPerPlant);
        public float DwellMin => Mathf.Max(0.5f, Mathf.Min(dwellSeconds.x, dwellSeconds.y));
        public float DwellMax => Mathf.Max(DwellMin, Mathf.Max(dwellSeconds.x, dwellSeconds.y));
        public int Tries => Mathf.Clamp(tries, 1, 32);
        public float GlideSeconds => Mathf.Clamp(glideSeconds, 0.1f, 3f);
        public float GiveUpSeconds => Mathf.Max(2f, giveUpSeconds);
        public int MaxHopsPerFrame => Mathf.Max(1, maxHopsPerFrame);
        public int MaxStateChangesPerFrame => Mathf.Max(1, maxStateChangesPerFrame);
        public int SweepPerFrame => Mathf.Max(8, sweepPerFrame);

        /// <summary>The state a strut of a colony of this element wears while a cage it is on is complete.</summary>
        public BreathingCrystalStrutState StateFor(Element element) => element switch
        {
            Element.Mass => massMakes,
            Element.Charge => chargeMakes,
            Element.Space => spaceMakes,
            _ => timeMakes,
        };
    }
}
