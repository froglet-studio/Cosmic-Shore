using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat: points, not golf. One point for every second a pilot is the nearest to the centre of the nucleus
    /// (the <c>NucleusHeld</c> metric), and most when the clock runs out wins. A tie goes to the higher <c>Score</c>, which
    /// carries <see cref="HotseatRules.Tiebreak"/>. Every pilot has a colour of their own, so the platform's
    /// domain race is a race between pilots.
    /// </summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Scoring Rules/Hotseat", fileName = "HotseatScoringRule")]
    public class HotseatScoringRuleSO : ScoringRuleSO
    {
        [Header("Words")]
        [Tooltip("The reveal's header when the local pilot won.")]
        [SerializeField] string victoryHeader = "VICTORY";
        [Tooltip("The reveal's header when the local pilot lost.")]
        [SerializeField] string defeatHeader = "DEFEAT";
        [Tooltip("The reveal's label on a win: {diff} the points ahead of the runner-up.")]
        [SerializeField] string revealWonLine = "WON BY {diff}";
        [Tooltip("The reveal's label on a loss: {diff} the points behind the winner.")]
        [SerializeField] string revealLostLine = "LOST BY {diff}";
        [Tooltip("The reveal's label on a win with the points level.")]
        [SerializeField] string revealWonTieLine = "TIED - YOU WERE CLOSER";
        [Tooltip("The reveal's label on a loss with the points level.")]
        [SerializeField] string revealLostTieLine = "TIED - THEY WERE CLOSER";
        [Tooltip("A pilot's score on their row: {score} their points.")]
        [SerializeField] string pilotScoreText = "{score}";

        /// <summary>Only the clock ends it.</summary>
        public override bool IsObjectiveReached(GameDataSO gameData, out Domains winner)
        {
            winner = Domains.Blue;
            return false;
        }

        public override Domains ResolveWinner(GameDataSO gameData)
        {
            var order = ResolvePlacementOrder(gameData);
            return order.Count > 0 ? order[0] : Domains.Blue;
        }

        public override List<Domains> ResolvePlacementOrder(GameDataSO gameData) =>
            base.ResolvePlacementOrder(gameData)
                .OrderByDescending(d => DomainValue(gameData, d))
                .ThenByDescending(d => gameData.RoundStatsList.Where(s => s != null && s.Domain == d).Sum(s => s.Score))
                .ToList();

        public override void AssignScores(GameDataSO gameData, Domains winner, float finishTime)
        {
            foreach (var stats in gameData.RoundStatsList)
                if (stats != null) stats.Score = LiveMetric(stats);
        }

        public override List<ScoreResult> BuildResults(GameDataSO gameData) =>
            gameData.RoundStatsList.Where(s => s != null)
                .OrderByDescending(s => s.Score)
                .ThenBy(s => s.Name, System.StringComparer.Ordinal)
                .Select((s, i) => new ScoreResult(i + 1, s.Name, s.Domain, s.Score,
                    TemplateText.Fill(pilotScoreText, "score", Mathf.RoundToInt(s.Score).ToString()), null))
                .ToList();

        public override ScoreReveal BuildReveal(GameDataSO gameData, IRoundStats localStats, bool didWin)
        {
            int diff = DomainDelta(gameData);
            string line = diff == 0 ? (didWin ? revealWonTieLine : revealLostTieLine)
                : TemplateText.Fill(didWin ? revealWonLine : revealLostLine, "diff", diff.ToString());
            return new ScoreReveal(didWin ? victoryHeader : defeatHeader, line, LiveMetric(localStats), false);
        }
    }
}
