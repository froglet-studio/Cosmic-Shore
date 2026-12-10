using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// One category's standard wildlife: the arcade games it covers (<see cref="Modes"/>) spawn <see cref="Species"/>, a
    /// handful each of many kinds, instead of whatever their arenas author for other modes. A game in
    /// <see cref="KeepArenaFaunaModes"/> flies its arena's creatures as a MECHANIC (a school, a host, the chum a pilot
    /// feeds), so it keeps them and gets the standard species after them.
    ///
    /// <para>Two standards share this shape: the Charge games' (<see cref="ChargeWildlifeSO"/>, Garrett 2026-12-09) and
    /// the Mass-Space games' (<see cref="MassSpaceWildlifeSO"/>, Garrett 2026-12-09: "give them more reasonable and
    /// diverse ecology"). A game is in at most one. Read by <c>Cell.FaunaRoster</c> from synced inputs only (the game
    /// mode), so the roster, and with it the fauna sync's config index, is the same on every peer. The species are the
    /// shipped Lifeforms configs CLONED by each standard's writer, so the Spawn Matrix and every other user of those
    /// assets is untouched.</para>
    /// </summary>
    public abstract class WildlifeStandardSO : ScriptableObject
    {
        [Tooltip("The arcade games that fly this standard's wildlife.")]
        public List<GameModes> Modes = new();

        [Tooltip("Games whose arena creatures are part of the game itself (a school, a host, a herd): they keep them " +
                 "and get the standard species after them.")]
        public List<GameModes> KeepArenaFaunaModes = new();

        [Tooltip("The standard species, in spawn order (the same order on every peer).")]
        public List<FaunaConfigurationSO> Species = new();

        public bool AppliesTo(GameModes mode) => Modes != null && Modes.Contains(mode);

        /// <summary>
        /// The roster a cell in <paramref name="mode"/> spawns, given its arena's own species: the arena's species
        /// unchanged in a game this asset does not list; the standard species alone in one it lists; the arena's
        /// species followed by the standard ones in a game that keeps its arena's creatures.
        /// </summary>
        public IReadOnlyList<FaunaConfigurationSO> RosterFor(GameModes mode, IReadOnlyList<FaunaConfigurationSO> arena)
        {
            if (!AppliesTo(mode)) return arena;
            bool keep = KeepArenaFaunaModes != null && KeepArenaFaunaModes.Contains(mode);
            var roster = new List<FaunaConfigurationSO>();
            if (keep && arena != null) roster.AddRange(arena);
            if (Species != null) roster.AddRange(Species);
            return roster;
        }
    }
}
