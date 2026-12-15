using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.Core
{
    /// <summary>
    /// The vessel's flower at the end of a round (Loop Atlas P8, loop <c>arc.flower</c>): when the local player won an
    /// element game at Intensity 3 or above, the petal of that element on the hull they flew is lit and saved to the
    /// account (HANGAR_DATA, the hull's own record, through <see cref="UGSStatsManager.ReportPetal"/>). The rule is
    /// <see cref="VesselFlowerRules"/>; this reads the round off <see cref="GameDataSO"/> and writes the result.
    /// Called once per result by the scoreboard, which says the lit petal (breath hole 0: the beat shows progress the
    /// round really made).
    /// </summary>
    public static class VesselFlower
    {
        /// <summary>
        /// Lights the petal this round earned, if any. True only when a petal was lit that was not lit before; then
        /// <paramref name="hull"/> and <paramref name="petal"/> say which.
        /// </summary>
        public static bool TryLightPetal(GameDataSO gameData, bool won, out VesselClassType hull, out ArcadeCategory petal)
        {
            hull = VesselClassType.Any;
            petal = ArcadeCategory.None;
            if (gameData == null) return false;

            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 0;
            if (!VesselFlowerRules.Earns(won, intensity, gameData.IsArenaMatch)) return false;

            var metric = gameData.ScoringRule != null ? gameData.ScoringRule.Metric : (ScoringMetric?)null;
            if (!VesselFlowerRules.TryPetalFor(gameData.GameMode, metric, out petal)) return false;

            // Interfaces over Unity objects: liveness, never a null check (VesselLiveness).
            var player = gameData.LocalPlayer;
            if (!player.IsAlive() || !player.Vessel.IsAlive() || !player.Vessel.VesselStatus.IsAlive()) return false;
            hull = player.Vessel.VesselStatus.VesselType;
            if (hull is VesselClassType.Any or VesselClassType.Random) return false;

            var stats = UGSStatsManager.Instance;
            return stats && stats.ReportPetal(hull.ToString(), petal);
        }
    }
}
