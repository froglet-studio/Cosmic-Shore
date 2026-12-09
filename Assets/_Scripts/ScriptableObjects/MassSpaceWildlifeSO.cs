using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Mass-Space standard's wildlife (Garrett, 2026-12-09: "modify every mass-space arcade game [...] to give them
    /// more reasonable and diverse ecology"). Before it, most Mass-Space games spawned nothing, or the same tadpole and
    /// shark pair in every arena. In every game listed in <see cref="WildlifeStandardSO.Modes"/>, a cell's fauna roster
    /// is a small varied mix of the MASS and SPACE forms of the grown creatures (the Ray, Lantern, Clawfish, Nettle,
    /// Ammon, Plume, Brittle Star), one Space shark to keep the grazers in check and a single QuadFish slot. The grazers
    /// eat mass outside a nucleus (<c>Cell.IsPreyForHerbivore</c>), so a team's trail is under pressure in every game,
    /// as it is in Brood Rush.
    ///
    /// <para>Written from <c>Tools/Build/mass_space_wildlife.json</c> by <c>Tools/Build/author_mass_space_wildlife.py</c>.
    /// Games whose creatures are the game itself (Wildlife Liberation's quarry) are not listed; games whose creatures
    /// are a mechanic keep them (<see cref="WildlifeStandardSO.KeepArenaFaunaModes"/>). At I4 the element ladder pins
    /// these species to the game's element like any authored roster.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "MassSpaceWildlife", menuName = "ScriptableObjects/Game/Mass-Space Wildlife")]
    public class MassSpaceWildlifeSO : WildlifeStandardSO
    {
        public const string ResourcePath = "MassSpaceWildlife";

        static MassSpaceWildlifeSO _cached;
        static bool _looked;

        /// <summary>The project's Mass-Space wildlife from Resources, or null.</summary>
        public static MassSpaceWildlifeSO Load()
        {
            if (_looked) return _cached;
            _looked = true;
            _cached = Resources.Load<MassSpaceWildlifeSO>(ResourcePath);
            return _cached;
        }
    }
}
