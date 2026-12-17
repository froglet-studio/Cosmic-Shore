using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Treeline scoring - a TIMED round, highest wins, on the Mass-Space VOLUME BOOKS (<see cref="VolumeLedger"/>,
    /// Garrett 2026-11-18): a pilot's score is VC, the volume they added to their own domain (rings and trail laid,
    /// prisms stolen), plus VD, the volume they took from the other domains (a steal from a rival counts in both). A
    /// team's score is its pilots' added.
    ///
    /// <para><b>The fold.</b> The books live on the server, so <c>TreelineController</c> posts each pilot's VC + VD into
    /// their replicated <c>Score</c> twice a second, and <see cref="DomainValue"/> folds a domain as the sum of those:
    /// the HUD's boxes, the winner, the placement order and the comeback all read the same number on every peer.
    /// The serialized <c>metric</c> stays <see cref="ScoringMetric.VolumeRemaining"/>, which is what names the game's
    /// element (Mass) for the standard intensity ladder; it is not what the game is scored on.</para>
    ///
    /// <para>Only the clock ends the round (<see cref="IsObjectiveReached"/> never fires). Every line the player reads
    /// is an authored template; an empty one shows nothing.</para>
    /// </summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Scoring Rules/Treeline", fileName = "TreelineScoringRule")]
    public class TreelineScoringRuleSO : ScoringRuleSO
    {
        [Header("Results text (authored; empty shows nothing)")]
        [Tooltip("A pilot's score on their row: {score} their VC + VD as a whole number. Keep it a bare number - the " +
                 "team board adds the rows up into the team's score.")]
        [SerializeField] string pilotScoreText = "{score}";

        [Tooltip("Under each pilot's row, how the score is made: {total} the score (keep it first - the share bar reads " +
                 "the line's leading number), {built} the volume they added to their own domain (rings, trail, steals), " +
                 "{taken} the volume they took from the other domains.")]
        [SerializeField] string pilotBooksLine = "{total} = {built} built + {taken} taken";

        [Tooltip("Under each team's name: its pilots' books added. {built}, {taken} and {total} as on a pilot's row; " +
                 "{left} the volume the team still owned at the end.")]
        [SerializeField] string teamBooksLine = "{built} built  {taken} taken  {total} total  {left} standing";

        [Tooltip("The reveal's header when the local pilot's domain won.")]
        [SerializeField] string victoryHeader = "VICTORY";

        [Tooltip("The reveal's header when the local pilot's domain lost.")]
        [SerializeField] string defeatHeader = "DEFEAT";

        [Tooltip("The reveal's label under the value (the local pilot's own score, built plus taken).")]
        [SerializeField] string revealLabel = "BUILT AND TAKEN";

        /// <summary>A pilot's posted books: their replicated score, never below zero.</summary>
        public static int PilotBooks(IRoundStats stats) => stats == null ? 0 : Mathf.Max(0, Mathf.RoundToInt(stats.Score));

        /// <summary>A domain's score: its pilots' posted books added.</summary>
        public override int DomainValue(GameDataSO gameData, Domains domain)
        {
            var list = gameData != null ? gameData.RoundStatsList : null;
            if (list == null) return 0;
            int sum = 0;
            for (int i = 0, n = list.Count; i < n; i++)
                if (list[i] != null && list[i].Domain == domain) sum += PilotBooks(list[i]);
            return sum;
        }

        public override bool IsObjectiveReached(GameDataSO gameData, out Domains winner)
        {
            winner = Domains.Blue;
            return false;
        }

        /// <summary>Every pilot's score is their own VC + VD from the server's books.</summary>
        public override void AssignScores(GameDataSO gameData, Domains winner, float finishTime)
        {
            foreach (var stats in gameData.RoundStatsList)
                if (stats != null) stats.Score = gameData.VolumeLedger.Get(stats.Name).Total;
        }

        public override List<ScoreResult> BuildResults(GameDataSO gameData)
        {
            var placement = ResolvePlacementOrder(gameData);
            var books = gameData.VolumeLedger;
            var ordered = gameData.RoundStatsList
                .Where(s => s != null)
                .OrderBy(s => { int i = placement.IndexOf(s.Domain); return i < 0 ? int.MaxValue : i; })
                .ThenByDescending(PilotBooks)
                .ThenBy(s => s.Name, StringComparer.Ordinal);

            var rows = ordered.Select(s =>
            {
                books.TryGet(s.Name, out var line);
                return new ScoreResultBuilder.Row(
                    s.Name,
                    s.Domain,
                    s.Score,
                    TemplateText.Fill(pilotScoreText, "score", PilotBooks(s).ToString()),
                    TemplateText.Fill(pilotBooksLine,
                        "total", PilotBooks(s).ToString(),
                        "built", BroodRushScoringRuleSO.FormatVolume(line.Created),
                        "taken", BroodRushScoringRuleSO.FormatVolume(line.Reduced)));
            }).ToList();

            return ScoreResultBuilder.BuildRanked(rows);
        }

        /// <summary>The team's books: its pilots' lines added, and what it still owned at the end.</summary>
        public override string TeamLine(GameDataSO gameData, Domains domain)
        {
            if (gameData?.RoundStatsList == null || gameData.VolumeLedger.Count == 0) return null;
            var team = gameData.VolumeLedger.Sum(
                gameData.RoundStatsList.Where(s => s != null && s.Domain == domain).Select(s => s.Name));
            string text = TemplateText.Fill(teamBooksLine,
                "built", BroodRushScoringRuleSO.FormatVolume(team.Created),
                "taken", BroodRushScoringRuleSO.FormatVolume(team.Reduced),
                "total", BroodRushScoringRuleSO.FormatVolume(team.Total),
                "left", BroodRushScoringRuleSO.FormatVolume(team.HasCount ? team.Counted : team.Remaining));
            return string.IsNullOrEmpty(text) ? null : text;
        }

        public override ScoreReveal BuildReveal(GameDataSO gameData, IRoundStats localStats, bool didWin) =>
            new ScoreReveal(didWin ? victoryHeader : defeatHeader, revealLabel, PilotBooks(localStats), false);
    }
}
