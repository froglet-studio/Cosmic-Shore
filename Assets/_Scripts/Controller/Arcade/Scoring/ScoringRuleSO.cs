using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Per-mode scoring strategy expressed as a ScriptableObject. One concrete asset per mode
    /// (SkimRace / Joust / Crystal Capture) is dragged onto that mode's controller, which
    /// publishes it to <see cref="GameDataSO.ScoringRule"/>. Every shared scoring consumer -
    /// the network turn monitor (end condition + remaining), and (from later commits) the HUD,
    /// scoreboard and end-game cinematic - asks the rule instead of carrying per-mode forks.
    ///
    /// STATELESS: these assets are shared singletons, so a rule must be a pure function of the
    /// <see cref="GameDataSO"/> passed in - no per-game fields. The mode chooses its metric and
    /// golf/points style here; per-player formatting lives in the concrete rule (SRP).
    /// </summary>
    public abstract class ScoringRuleSO : ScriptableObject
    {
        [Header("Metric")]
        [Tooltip("The single per-player stat aggregated by Domain (drives HUD, remaining, end condition, scoreboard secondary).")]
        [SerializeField] protected ScoringMetric metric = ScoringMetric.Crystals;

        [Tooltip("Golf rules: lowest score wins (e.g. finish time). Off: highest score wins (e.g. points).")]
        [SerializeField] protected bool golfRules = true;

        [Header("Wildlife (the Charge standard)")]
        [Tooltip("Creatures a pilot must kill for one wildlife payout. The Charge standard (Garrett, 2026-12-09): " +
                 "every Charge game pays a small share for fauna so a match between two defensive teams still ends, " +
                 "while a hit on a pilot stays clearly worth more. 0 = creatures score nothing here (every non-Charge " +
                 "mode). Written by Tools/Build/author_charge_wildlife.py; never hand-tuned per game.")]
        [Min(0)] [SerializeField] protected int creaturesPerPayout = 0;

        [Tooltip("Points one wildlife payout is worth: the game's signature hit on a pilot, so N creatures " +
                 "(creaturesPerPayout) are worth exactly one hit. Paid into CombatPoints on the server " +
                 "(CombatHitScoring.CreditCreatureKill), so the HUD, the end condition and the scoreboard read it " +
                 "with every hit. Only a rule whose metric is CombatPoints pays it.")]
        [Min(0)] [SerializeField] protected int creaturePayoutPoints = 0;

        public ScoringMetric Metric => metric;
        public bool GolfRules => golfRules;
        public int CreaturesPerPayout => creaturesPerPayout;
        public int CreaturePayoutPoints => creaturePayoutPoints;

        /// <summary>True when creatures score in this mode (the Charge standard).</summary>
        public bool PaysForCreatures =>
            metric == ScoringMetric.CombatPoints && creaturesPerPayout > 0 && creaturePayoutPoints > 0;

        /// <summary>
        /// Points a pilot earns for the kill that brought their tally to <paramref name="killsSoFar"/>: one payout
        /// on every <see cref="creaturesPerPayout"/>th creature, nothing between. Whole payouts rather than a
        /// fractional point per creature, because <see cref="IRoundStats.CombatPoints"/> is an int every hit
        /// already pays into, and a game's win target and its "N strikes left" line stay in hits.
        /// </summary>
        public int PointsForCreatureKill(int killsSoFar) =>
            PaysForCreatures && killsSoFar > 0 && killsSoFar % creaturesPerPayout == 0 ? creaturePayoutPoints : 0;

        /// <summary>The metric value for one player - what the HUD card shows.</summary>
        public int LiveMetric(IRoundStats stats) => ScoringMetrics.Read(stats, metric);

        /// <summary>
        /// What one DOMAIN's score is, folded from its players' metric readings. The default -
        /// and the answer in every mode but Switchback - is the SUM, because a domain's pilots
        /// are contributing to a shared pile.
        ///
        /// <para>Override it when they are not. A mode in which every pilot works the SAME
        /// objective (Switchback: one course, flown individually) folds by the BEST pilot
        /// instead, or a domain with two pilots reads as twice the progress and wins a race it
        /// did not run.</para>
        ///
        /// <para>It exists as ONE virtual rather than as an override of the four things that
        /// need it, because a domain's score is read in four places that must never disagree -
        /// <see cref="Remaining"/>, <see cref="ResolveWinner"/>,
        /// <see cref="ResolvePlacementOrder"/> and <see cref="DomainDelta"/> - plus the HUD's
        /// own domain boxes, which the controller feeds through this same method. A mode that
        /// overrode only its end condition would win on the lead runner while the score row
        /// above it showed the team's sum.</para>
        /// </summary>
        public virtual int DomainValue(GameDataSO gameData, Domains domain) =>
            ScoringMetrics.SumByDomain(gameData, metric, domain);

        /// <summary>Remaining metric for a domain to reach the target (0 when met or for non-target modes).</summary>
        public virtual int Remaining(GameDataSO gameData, Domains domain) =>
            Mathf.Max(0, TargetCount(gameData) - DomainValue(gameData, domain));

        /// <summary>
        /// Remaining for ONE PILOT - what that pilot's own goal row and scoreboard line should
        /// read. The default is deliberately their DOMAIN's remaining, because in every mode
        /// but Switchback a pilot's objective genuinely IS the team's shared pile and a
        /// per-individual reading there would be wrong, not merely different.
        ///
        /// <para>Override it alongside <see cref="DomainValue"/> in a mode where each pilot
        /// works the same objective separately. Switchback does: with the domain folded by its
        /// BEST pilot, a trailing teammate would otherwise be shown the leader's progress ("12
        /// of 20") while their own objective arrow pointed at gate 4, and a scoreboard row that
        /// did not add up (3 gates flown beside 8 left, of a 20-gate course).</para>
        ///
        /// <para><see cref="Remaining"/> stays domain-folded and is what the END CONDITION,
        /// the loser sentinel and <see cref="DomainDelta"/> read - those are questions about
        /// the race, not about one pilot.</para>
        /// </summary>
        public virtual int RemainingForPlayer(GameDataSO gameData, IRoundStats stats) =>
            stats == null ? 0 : Remaining(gameData, stats.Domain);

        /// <summary>
        /// What this mode pays for one landed vessel-vs-vessel hit. 0 - the default, and the
        /// answer in every mode but Dog Fight - means this mode does not score gunnery; the raw
        /// hit COUNTS still accumulate on <see cref="IRoundStats"/> either way, since they are
        /// a platform fact rather than a scoring opinion.
        ///
        /// Read once per hit on the server (<c>CombatHitScoring.Credit</c>), so the weighting
        /// lives in the mode's own asset instead of being baked into the metric reader - which
        /// is what lets <c>ScoringMetric.CombatPoints</c> stay a plain cumulative int.
        /// </summary>
        public virtual int PointsForCombatHit(CombatHitClass hitClass) => 0;

        /// <summary>
        /// Server-side END condition for the current turn. SkimRace/Joust/Scurry all end
        /// when an active domain's summed metric reaches the target; override for other shapes.
        /// </summary>
        public abstract bool IsObjectiveReached(GameDataSO gameData, out Domains winner);

        /// <summary>
        /// The winning domain at game end = the FIELDED active domain with the highest metric
        /// sum. Ties break by <see cref="GameDataSO.ActiveDomains"/> order (Jade → Ruby → Gold),
        /// so identical inputs resolve identically on every machine.
        ///
        /// An active domain nobody flies for (two pilots on Ruby and Gold widen the count to 3,
        /// leaving Jade empty) sums to 0 and would otherwise win every all-zero tie by enum
        /// order - a winner with no player to name. Unfielded domains are skipped; the enum-order
        /// fallback stands only when no domain is fielded at all.
        /// </summary>
        public virtual Domains ResolveWinner(GameDataSO gameData)
        {
            Domains best = Domains.Blue;
            int bestSum = -1;
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                if (!IsFielded(gameData, d)) continue;
                int sum = DomainValue(gameData, d);
                if (sum > bestSum)
                {
                    bestSum = sum;
                    best = d;
                }
            }
            return best != Domains.Blue ? best : GameDataSO.ActiveDomains[0];
        }

        /// <summary>
        /// True when at least one pilot in <see cref="GameDataSO.RoundStatsList"/> flies for
        /// <paramref name="domain"/> - the same "fielded" set <see cref="ResolvePlacementOrder"/>
        /// ranks. A domain inside the active count can still be empty.
        /// </summary>
        protected static bool IsFielded(GameDataSO gameData, Domains domain)
        {
            var list = gameData != null ? gameData.RoundStatsList : null;
            if (list == null) return false;
            for (int i = 0, n = list.Count; i < n; i++)
                if (list[i] != null && list[i].Domain == domain) return true;
            return false;
        }

        /// <summary>
        /// Full per-DOMAIN finishing order for the current game - the generalization of
        /// <see cref="ResolveWinner"/> to every place, ordered by summed metric (descending),
        /// ties broken by enum order (Jade → Ruby → Gold) so identical inputs resolve
        /// identically on every machine. Element 0 == <see cref="ResolveWinner"/>'s pick.
        /// Ranks every domain that actually fielded players (read from the synced
        /// <see cref="GameDataSO.RoundStatsList"/>), so it is valid on every peer once the
        /// mode's final-score ClientRpc has run. The Maelstrom/Shuffle fold and the
        /// Scoreboard's placement-crystal reward consume this - TEAM totals decide domain
        /// placement, never an individual player's rank.
        /// </summary>
        public virtual List<Domains> ResolvePlacementOrder(GameDataSO gameData)
        {
            var ordered = new List<Domains>();
            var list = gameData != null ? gameData.RoundStatsList : null;
            if (list == null) return ordered;

            for (int i = 0; i < list.Count; i++)
            {
                var stats = list[i];
                if (stats == null || stats.Domain == Domains.Blue) continue;   // Blue = no-team sentinel
                if (!ordered.Contains(stats.Domain)) ordered.Add(stats.Domain);
            }

            ordered.Sort((a, b) =>
            {
                int bySum = DomainValue(gameData, b).CompareTo(DomainValue(gameData, a));
                return bySum != 0 ? bySum : ((int)a).CompareTo((int)b);
            });
            return ordered;
        }

        /// <summary>Writes each player's <c>IRoundStats.Score</c> for the final ranking.</summary>
        public abstract void AssignScores(GameDataSO gameData, Domains winner, float finishTime);

        /// <summary>The single ranked, formatted results list every end-game surface reads.</summary>
        public abstract List<ScoreResult> BuildResults(GameDataSO gameData);

        /// <summary>The local player's cinematic reveal payload.</summary>
        public abstract ScoreReveal BuildReveal(GameDataSO gameData, IRoundStats localStats, bool didWin);

        /// <summary>The metric target that ends the game (0 for non-target modes).</summary>
        protected virtual int TargetCount(GameDataSO gameData) => 0;

        /// <summary>
        /// A line the end scoreboard shows under a TEAM's name (the ladder's team header, the versus layout's head),
        /// after the team's own score. Null or empty shows nothing, which is every rule but one that has team books
        /// to say (the Mass-Space volume books, <see cref="BroodRushScoringRuleSO"/>).
        /// </summary>
        public virtual string TeamLine(GameDataSO gameData, Domains domain) => null;

        /// <summary>
        /// The target as a READABLE value - the denominator a goal readout shows ("18/30").
        /// <see cref="TargetCount"/> stays protected because it is the EXTENSION point, overridden
        /// by all eleven concrete rules; this exposes the value without widening that contract.
        /// </summary>
        public int TargetFor(GameDataSO gameData) => TargetCount(gameData);

        /// <summary>
        /// Absolute gap between the winning domain's metric sum and the best losing domain's -
        /// the "WON/LOST BY N" figure for the reveal.
        /// </summary>
        protected int DomainDelta(GameDataSO gameData)
        {
            int winnerSum = DomainValue(gameData, gameData.WinnerDomain);
            int bestLosing = 0;
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                if (d == gameData.WinnerDomain) continue;
                bestLosing = Mathf.Max(bestLosing, DomainValue(gameData, d));
            }
            return Mathf.Abs(winnerSum - bestLosing);
        }
    }
}
