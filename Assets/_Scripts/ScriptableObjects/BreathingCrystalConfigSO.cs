using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>The state a breathing crystal's strut wears for the cage it belongs to.</summary>
    public enum BreathingCrystalStrutState
    {
        Bare = 0,
        Shield = 1,
        Danger = 2,
    }

    /// <summary>
    /// Dials for the BREATHING CRYSTAL flora (Docs/ECOSYSTEM.md 37.15): how fast every crystal plays its baked
    /// timeline, how much of a frame all of them together may spend doing it, which state each element's cage
    /// gives its edges, and how a grown crystal buds. Parameters only: what a crystal is doing lives on the crystal
    /// (<c>BreathingCrystalFlora</c>), and the session's switches on <c>BreathingCrystals</c>.
    ///
    /// <para>One asset, loaded from Resources by name. The crystal's shape and its timeline are not here: they are
    /// baked (Tools/Build/breathing_crystal_bake.py) and changing them means re-baking.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "BreathingCrystalConfig",
        menuName = "ScriptableObjects/Ecology/Breathing Crystal Config")]
    public class BreathingCrystalConfigSO : ScriptableObject
    {
        [Header("Breathing")]
        [Tooltip("Master switch. Off, a crystal still grows to its resting shape and then holds still: no strut " +
                 "moves and no state changes, and the system costs one branch a frame.")]
        [SerializeField] bool breathing = true;

        [Tooltip("Timeline seconds played per second. 1 is the pace the timeline was baked for: about 75 struts " +
                 "setting off and 140 changes of state a second in each crystal, one loop in about 70 seconds. " +
                 "This is the FASTEST a crystal breathes: when the frame budget below runs out its clock waits.")]
        [Range(0.05f, 4f)]
        [SerializeField] float pace = 1f;

        [Tooltip("Timeline seconds played per second while a crystal is still growing.")]
        [Range(0.05f, 4f)]
        [SerializeField] float growthPace = 2f;

        [Header("Budget (what keeps it cheap)")]
        [Tooltip("Milliseconds of a frame that every breathing crystal in the game may spend, together, on " +
                 "playing its timeline. When it runs out the crystals that were not reached wait, and are served " +
                 "first next frame, so a slow device shows the same breathing more slowly. Not yet profiled on a " +
                 "device: this is a ceiling to tune, not a measurement.")]
        [Range(0.1f, 8f)]
        [SerializeField] float frameBudgetMs = 1f;

        [Tooltip("The most events played in a frame across every crystal, whatever the clock says: the backstop " +
                 "for a device whose clock is too coarse to hold the budget above.")]
        [Min(8)]
        [SerializeField] int maxEventsPerFrame = 400;

        [Tooltip("The most timeline time one frame may carry a crystal forward, in seconds. A hitch is not made " +
                 "up afterwards as a burst.")]
        [Range(0.02f, 0.5f)]
        [SerializeField] float maxStepSeconds = 0.1f;

        [Tooltip("New prisms every crystal in the game may ask the pool for per second, together: growth, struts " +
                 "that come out of a heart, and regrown ones. The game finishes creating about 360 prisms a second " +
                 "at 60 frames a second, for everything in it, so asking for more only queues them. A crystal " +
                 "that needs a strut it cannot yet have waits at that moment of its timeline. At 300 a crystal " +
                 "grows in about ten seconds, and twelve in about two minutes, one after another.")]
        [Range(10f, 2000f)]
        [SerializeField] float newStrutsPerSecond = 300f;

        [Tooltip("Struts a crystal may regrow per growth tick where a pilot or a creature destroyed one. The " +
                 "timeline never waits for them: a missing strut's place still moves and changes state, and it " +
                 "is regrown wearing what the timeline says.")]
        [Min(0)]
        [SerializeField] int regrowPerTick = 4;

        [Tooltip("Struts per crystal per frame whose state is looked at again because it could not be set when " +
                 "its event played (the strut was still forming, or wore a pilot's super shield).")]
        [Min(1)]
        [SerializeField] int settlePerFrame = 32;

        [Header("Cages (one kind per element)")]
        [Tooltip("MASS answers to the thin rhombohedron (12 edges, the flat one of the lattice's two tiles): the " +
                 "state an edge of a complete one wears. About 61% of a crystal's struts on average.")]
        [SerializeField] BreathingCrystalStrutState massMakes = BreathingCrystalStrutState.Shield;

        [Tooltip("CHARGE answers to the rhombic icosahedron (40 edges). About 29% of a crystal's struts on average.")]
        [SerializeField] BreathingCrystalStrutState chargeMakes = BreathingCrystalStrutState.Danger;

        [Tooltip("SPACE answers to the rhombic dodecahedron (24 edges). About 63% of a crystal's struts on average.")]
        [SerializeField] BreathingCrystalStrutState spaceMakes = BreathingCrystalStrutState.Shield;

        [Tooltip("TIME answers to the rhombic triacontahedron (60 edges, the most symmetric cage). About 46% of a " +
                 "crystal's struts on average.")]
        [SerializeField] BreathingCrystalStrutState timeMakes = BreathingCrystalStrutState.Danger;

        [Header("Budding")]
        [Tooltip("A grown crystal buds one new crystal beside it each time it has breathed this many whole loops, " +
                 "while its species is under its cap. A loop is about 70 seconds at pace 1, so 4 is a bud every " +
                 "five minutes or so. 0 = it never buds on its own.")]
        [Min(0)]
        [SerializeField] int lapsPerBud = 4;

        [Tooltip("Clear space kept between a bud and every other breathing crystal, in the bud's lattice edges. " +
                 "A bud is turned to a new orientation, so two crystals never share a lattice: the gap is what " +
                 "keeps each its own ball.")]
        [Range(0f, 8f)]
        [SerializeField] float budGapEdges = 1.2f;

        [Tooltip("Directions a crystal tries for a bud before it gives up until its next loop.")]
        [Range(1, 64)]
        [SerializeField] int budTries = 24;

        public bool Breathing => breathing;
        public float Pace => Mathf.Clamp(pace, 0.05f, 4f);
        public float GrowthPace => Mathf.Clamp(growthPace, 0.05f, 4f);
        public float FrameBudgetMs => Mathf.Clamp(frameBudgetMs, 0.1f, 8f);
        public int MaxEventsPerFrame => Mathf.Max(8, maxEventsPerFrame);
        public float MaxStepSeconds => Mathf.Clamp(maxStepSeconds, 0.02f, 0.5f);
        public float NewStrutsPerSecond => Mathf.Clamp(newStrutsPerSecond, 10f, 2000f);
        public int RegrowPerTick => Mathf.Max(0, regrowPerTick);
        public int SettlePerFrame => Mathf.Max(1, settlePerFrame);

        public int LapsPerBud => Mathf.Max(0, lapsPerBud);
        public float BudGapEdges => Mathf.Clamp(budGapEdges, 0f, 8f);
        public int BudTries => Mathf.Clamp(budTries, 1, 64);

        /// <summary>The state a strut of an element's crystal wears for its cage class
        /// (BreathingCrystalTable.NoCage or Caged). An element with no cage of its own follows Time.</summary>
        public BreathingCrystalStrutState StateFor(Element element, int cageClass)
        {
            if (cageClass <= 0) return BreathingCrystalStrutState.Bare;
            return element switch
            {
                Element.Mass => massMakes,
                Element.Charge => chargeMakes,
                Element.Space => spaceMakes,
                _ => timeMakes,
            };
        }
    }
}
