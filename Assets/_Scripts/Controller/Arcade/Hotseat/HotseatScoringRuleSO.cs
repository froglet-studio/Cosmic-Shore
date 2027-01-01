using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat: points, not golf. One point for every second a pilot is alone in the nucleus (the <c>NucleusHeld</c> metric),
    /// first to <see cref="GameDataSO.GoalTargetCount"/> wins. Every pilot has a colour of their own, so the platform's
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
        [Tooltip("A pilot's score on their row: {score} their points.")]
        [SerializeField] string pilotScoreText = "{score}";

        protected override int TargetCount(GameDataSO gameData) => gameData.GoalTargetCount;

        public override bool IsObjectiveReached(GameDataSO gameData, out Domains winner)
        {
            winner = Domains.Blue;
            int target = TargetCount(gameData);
            if (target <= 0) return false;

            foreach (var domain in GameDataSO.ActiveDomains)
            {
                if (DomainValue(gameData, domain) < target) continue;
                winner = domain;
                return true;
            }
            return false;
        }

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

        public override ScoreReveal BuildReveal(GameDataSO gameData, IRoundStats localStats, bool didWin) =>
            new(didWin ? victoryHeader : defeatHeader,
                TemplateText.Fill(didWin ? revealWonLine : revealLostLine, "diff", DomainDelta(gameData).ToString()),
                Mathf.RoundToInt(localStats.Score), false);
    }
}
