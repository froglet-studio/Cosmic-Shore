using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Reefbuild - the Wrasse and Grouper's MASS game (WRASSEREEF.md): a TIMED reef war in the bare Barren cell, stocked
    /// with Mass crystals. Loop Mass motes and the kite lays a cluster of your prisms where the loop closed (the more
    /// motes, the far bigger the cluster); the Grouper's own trail adds to it. Rival kites pop and blast what you built.
    /// The domain with the most volume on the books at the whistle wins: VC + VD, what each pilot built in their colour
    /// plus what they took from rivals (<see cref="ScoringMetric.VolumeBooks"/>, <see cref="MassSpaceBooks"/>).
    /// </summary>
    public class ReefbuildController : WrasseReefControllerBase
    {
        protected override bool UseGolfRules => false;
        protected override bool IsTimed => true;
        protected override WrasseGrouperGuide.Plan AIPlan => WrasseGrouperGuide.Plan.Build;
        protected override GameToastSituation HintSituation => GameToastSituation.ReefbuildHint;

        protected override void ZeroCounters(IRoundStats stats)
        {
            stats.VolumeRemaining = 0f;
            stats.PrismsRemaining = 0;
            stats.BooksTotal = 0f;
            // The books count only this round (MassSpaceBooks). Every pilot is zeroed in the same pass, so clearing
            // them once per pilot is the same as once.
            MassSpaceBooks.OpenRound(gameData, rule);
        }

        protected override float MetricOf(IRoundStats stats) => MassSpaceBooks.Standing(stats, rule);

        protected override void ReadSnapshot(IRoundStats stats, out float metric, out float breakdown)
        {
            metric = MassSpaceBooks.Standing(stats, rule);
            breakdown = stats.PrismsRemaining;
        }

        protected override void WriteSnapshot(IRoundStats stats, float metric, float breakdown)
        {
            MassSpaceBooks.SetStanding(stats, rule, metric);
            stats.PrismsRemaining = (int)breakdown;
        }
    }
}
