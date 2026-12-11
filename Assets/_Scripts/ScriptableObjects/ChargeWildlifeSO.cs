using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Charge standard's wildlife (Garrett, 2026-12-09): "every charge game has some fauna that players can score
    /// small points off of in order to end a game between two highly defensive opponents [...] start spawning more
    /// fauna variety." In every Charge arcade game listed in <see cref="Modes"/>, a cell's fauna roster is
    /// <see cref="Species"/> - a handful each of many kinds (the Ray, the grown creatures, the older fish, very few
    /// QuadFish) - instead of whatever its arena authors for other modes. A game in <see cref="KeepArenaFaunaModes"/>
    /// flies its arena's creatures as a MECHANIC (Kelpwood's school, the Jewel Wasp's hosts), so it keeps them and
    /// gets the standard species on top.
    ///
    /// <para>The points side is on each game's scoring rule (<c>ScoringRuleSO.creaturesPerPayout</c>): N kills pay
    /// one hit on a pilot. Both halves are written from one table by <c>Tools/Build/author_charge_wildlife.py</c>.
    /// The species are the shipped configs CLONED (never the Lifeforms assets themselves), so the Spawn Matrix and
    /// every other user of those assets is untouched.</para>
    ///
    /// <para>The roster rule is <see cref="WildlifeStandardSO.RosterFor"/>, shared with the Mass-Space standard. Read by <c>Cell.FaunaRoster</c> from synced inputs only (the game mode), so the roster, and with it the
    /// fauna sync's config index, is the same on every peer. At I4 the element ladder pins these species to the
    /// game's element like any authored roster (<see cref="ElementLadderFaunaSO.PinnedTo"/>).</para>
    /// </summary>
    [CreateAssetMenu(fileName = "ChargeWildlife", menuName = "ScriptableObjects/Game/Charge Wildlife")]
    public class ChargeWildlifeSO : WildlifeStandardSO
    {
        public const string ResourcePath = "ChargeWildlife";

        static ChargeWildlifeSO _cached;
        static bool _looked;

        /// <summary>The project's Charge wildlife from Resources, or null.</summary>
        public static ChargeWildlifeSO Load()
        {
            if (_looked) return _cached;
            _looked = true;
            _cached = Resources.Load<ChargeWildlifeSO>(ResourcePath);
            return _cached;
        }
    }
}
