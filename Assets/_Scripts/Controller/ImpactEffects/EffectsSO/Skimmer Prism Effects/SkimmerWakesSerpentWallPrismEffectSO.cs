using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Serpent's skimmer wakes its seed walls (R_VesselActions/SERPENT_SEED_WALL.md, "Cost"): every prism the
    /// skimmer meets is handed to <see cref="SerpentWallAssembler.WakeWallsOf"/>, and each active wall the Serpent
    /// owns with an edge in reach of that prism looks there first on its next sweep. So flying a trail past a wall
    /// grows the wall along it at once, while the rest of the edge is visited a few chunks a sweep. It takes and
    /// moves nothing itself: the sweep still decides what is stolen, with every rule it always had.
    ///
    /// <para>Quiet (<see cref="FeelsLikeASkim"/> false): the Serpent's skims feel exactly as they did with no prism
    /// effects. Skimmer contacts run on every peer, as the walls are rebuilt on every peer.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "SkimmerWakesSerpentWallPrismEffect",
        menuName = "ScriptableObjects/Impact Effects/Skimmer - Prism/SkimmerWakesSerpentWallPrismEffectSO")]
    public class SkimmerWakesSerpentWallPrismEffectSO : SkimmerPrismEffectSO
    {
        public override bool FeelsLikeASkim => false;

        public override void Execute(SkimmerImpactor impactor, PrismImpactor prismImpactee)
        {
            if (!impactor || !impactor.Skimmer || !prismImpactee) return;
            SerpentWallAssembler.WakeWallsOf(impactor.Skimmer.VesselStatus, prismImpactee.Prism);
        }
    }
}
