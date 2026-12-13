using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A MURMURATION species' world data: a <see cref="LightFaunaDataSO"/> (speeds, mouth, feeding, wither) that also
    /// names the flock rule its creatures fly (<see cref="MurmurationCore"/>, Docs/MURMURATION_FAUNA.md). Bound through a
    /// lifeform config's <c>SpeciesDataOverride</c>, so ANY LightFauna body (a Swift, a Dragonfly, a Tern, a QuadFish)
    /// flies in a flock without a prefab or a class of its own: every creature bound to one of these assets is one flock
    /// (<see cref="MurmurationFlock"/>).
    ///
    /// <para>Authored by <c>Tools/Build/author_murmuration_cell.py</c>; the rule's numbers are
    /// <see cref="MurmurationParams.Lab"/>'s (the approved lab cards'), which <c>Tools/Build/murmuration_harness</c>
    /// flies headless against each card's signature.</para>
    /// </summary>
    [CreateAssetMenu(
        fileName = "MurmurationDataSO",
        menuName = "ScriptableObjects/LifeForms/FaunaPrefab/Murmuration Data")]
    public class MurmurationDataSO : LightFaunaDataSO
    {
        [Header("Murmuration")]
        [Tooltip("The flock rule and its numbers, in the lab's units (one bird spacing, sim seconds). Field names are the lab's species.py PARAMS.")]
        [SerializeField] MurmurationParams flock = MurmurationParams.Lab(MurmurationRule.SpindleSwifts);

        [Tooltip("World units in one lab unit (one bird spacing). About a body length and a half.")]
        [Min(1f)] [SerializeField] float unitScale = 30f;

        [Tooltip("How fast the flock's roost drifts round the cell, along its band (world units a second). 0 = it holds where it gathered.")]
        [Min(0f)] [SerializeField] float roostDrift = 6f;

        [Tooltip("How quickly a member's velocity follows the flock's wish (1/s).")]
        [Min(0.1f)] [SerializeField] float agility = 3f;

        [Tooltip("A member whose stomach is emptier than this share leaves the flock to forage on its own steering, and rejoins once it has eaten. 0 = never leaves (it eats only what the flock flies it past).")]
        [Range(0f, 1f)] [SerializeField] float forageBelow = 0.35f;

        [Tooltip("The flock reacts to vessels (Hourglass parts round them, Flashburst bursts from them).")]
        [SerializeField] bool reactsToVessels;

        [Tooltip("A vessel's radius to the flock, in world units.")]
        [Min(0f)] [SerializeField] float vesselRadius = 15f;

        public MurmurationParams Flock => flock;
        public float UnitScale => unitScale;
        public float RoostDrift => roostDrift;
        public float Agility => agility;
        public float ForageBelow => forageBelow;
        public bool ReactsToVessels => reactsToVessels;
        public float VesselRadius => vesselRadius;

        /// <summary>Sim seconds in one real second: the rule's cruise (V0 lab units a sim second) flown at the species'
        /// own cruise (the middle of its min and max speed).</summary>
        public float TimeScale => 0.5f * (minSpeed + maxSpeed) / Mathf.Max(1e-3f, flock.V0 * unitScale);
    }
}
