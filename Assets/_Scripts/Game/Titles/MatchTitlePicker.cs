using System;
using System.Collections.Generic;

namespace CosmicShore.Titles
{
    /// <summary>
    /// Gives every pilot of a finished match one title (Docs/Titles/TITLE_CODEX.md, the six rules):
    /// 1 MVP first: first place, or in a team game the best place on the winning team.
    /// 2 Photo Finish: second place within the title's floor (a fraction of the winner's score).
    /// 3 Then the widest lead: each lead title goes to the pilot who led its stat (ties to the higher place), if the
    ///   lead reaches the floor; the widest leads over the match's average are given first; one title per pilot; a
    ///   title whose leader already holds one is not given.
    /// 4 Nobody leaves empty: Scenic Route if last and finished, Wingman on a winning team, First Flight on a first
    ///   match, Never Quit if furthest behind at the half, else Busy Hands. These may repeat.
    /// Pure and deterministic, so every peer that sees the same synced stats picks the same titles.
    /// </summary>
    public static class MatchTitlePicker
    {
        public const string Mvp = "mvp";

        public static List<MatchTitleAward> Pick(TitleCatalogSO catalog, IReadOnlyList<MatchTitlePilot> pilots, bool teamGame)
        {
            var awards = new List<MatchTitleAward>();
            if (!catalog || pilots == null || pilots.Count == 0) return awards;

            var given = new Dictionary<MatchTitlePilot, (MatchTitleDef def, float value)>();
            var taken = new HashSet<string>();

            // 1 MVP
            if (TryFind(catalog, TitleStat.FirstPlace, out var mvpDef))
            {
                var mvp = BestPlaced(pilots, p => p.Finished && (!teamGame || p.OnWinningTeam));
                if (mvp != null) { given[mvp] = (mvpDef, mvp.Score); taken.Add(mvpDef.Key); }
            }

            // 2 Photo Finish
            if (TryFind(catalog, TitleStat.CloseSecond, out var photo))
            {
                var first = BestPlaced(pilots, p => p.Rank == 1);
                var second = BestPlaced(pilots, p => p.Rank == 2 && p.Finished);
                if (first != null && second != null && !given.ContainsKey(second))
                {
                    float gap = Math.Abs(first.Score - second.Score);
                    float scale = Math.Max(Math.Abs(first.Score), 1e-4f);
                    if (gap / scale <= photo.Floor) { given[second] = (photo, second.Score); taken.Add(photo.Key); }
                }
            }

            // 3 The widest lead
            var leads = new List<(MatchTitlePilot pilot, MatchTitleDef def, float value, float margin, int order)>();
            int order = 0;
            foreach (var def in catalog.MatchTitles)
            {
                order++;
                if (def == null || !IsLeadStat(def.Stat) || taken.Contains(def.Key)) continue;
                if (!TryLeader(pilots, def.Stat, out var leader, out float best, out float mean)) continue;
                if (best <= 0f || best < def.Floor) continue;
                float margin = (best - mean) / Math.Max(Math.Abs(mean), 1e-4f);
                leads.Add((leader, def, best, margin, order));
            }
            leads.Sort((a, b) =>
            {
                int c = b.margin.CompareTo(a.margin);
                if (c != 0) return c;
                c = a.pilot.Rank.CompareTo(b.pilot.Rank);
                return c != 0 ? c : a.order.CompareTo(b.order);
            });
            foreach (var lead in leads)
            {
                if (given.ContainsKey(lead.pilot) || taken.Contains(lead.def.Key)) continue;
                given[lead.pilot] = (lead.def, lead.value);
                taken.Add(lead.def.Key);
            }

            // 4 Nobody leaves empty
            int lastRank = 0;
            foreach (var p in pilots) lastRank = Math.Max(lastRank, p.Rank);
            MatchTitlePilot furthestBehind = null;
            foreach (var p in pilots)
                if (!given.ContainsKey(p) && p.HasHalfDeficit &&
                    (furthestBehind == null || p.HalfDeficit > furthestBehind.HalfDeficit ||
                     (p.HalfDeficit == furthestBehind.HalfDeficit && p.Rank < furthestBehind.Rank)))
                    furthestBehind = p;

            foreach (var p in pilots)
            {
                if (given.ContainsKey(p)) continue;
                MatchTitleDef def = null;
                float value = p.Score;
                if (p.Rank == lastRank && pilots.Count > 1 && p.Finished && TryFind(catalog, TitleStat.LastAndFinished, out var scenic)) def = scenic;
                else if (teamGame && p.OnWinningTeam && TryFind(catalog, TitleStat.WinningTeamNoOther, out var wing)) def = wing;
                else if (p.FirstMatchOfMode && TryFind(catalog, TitleStat.FirstMatchOfMode, out var first)) def = first;
                else if (p == furthestBehind && p.Finished && TryFind(catalog, TitleStat.FurthestBehindAtHalf, out var never))
                {
                    def = never;
                    value = p.HalfDeficit;
                }
                else if (TryFind(catalog, TitleStat.AbilityTime, out var busy))
                {
                    def = busy;
                    value = p.Stats.TryGetValue(TitleStat.AbilityTime, out float t) ? t : 0f;
                }
                if (def != null) given[p] = (def, value);
            }

            foreach (var p in pilots)
            {
                if (!given.TryGetValue(p, out var g)) continue;
                awards.Add(new MatchTitleAward(p.Name, p.UgsPlayerId, p.IsAI, p.Domain, p.Rank,
                    new TitleRef(g.def.Key, TitleRarity.Common), g.value, g.def.Key == Mvp, 0));
            }
            awards.Sort((a, b) => a.Rank.CompareTo(b.Rank));
            return awards;
        }

        public static bool IsLeadStat(TitleStat stat) => (int)stat >= (int)TitleStat.LongestDrift;

        static bool TryFind(TitleCatalogSO catalog, TitleStat stat, out MatchTitleDef def)
        {
            foreach (var m in catalog.MatchTitles)
                if (m != null && m.Stat == stat) { def = m; return true; }
            def = null;
            return false;
        }

        static MatchTitlePilot BestPlaced(IReadOnlyList<MatchTitlePilot> pilots, Func<MatchTitlePilot, bool> where)
        {
            MatchTitlePilot best = null;
            foreach (var p in pilots)
                if (where(p) && (best == null || p.Rank < best.Rank)) best = p;
            return best;
        }

        /// <summary>The pilot with the most of a stat (ties to the higher place), and the match's average of it.
        /// False when no pilot has the stat.</summary>
        static bool TryLeader(IReadOnlyList<MatchTitlePilot> pilots, TitleStat stat, out MatchTitlePilot leader,
            out float best, out float mean)
        {
            leader = null;
            best = 0f;
            float sum = 0f;
            int n = 0;
            foreach (var p in pilots)
            {
                if (!p.Stats.TryGetValue(stat, out float v)) continue;
                sum += v;
                n++;
                if (leader == null || v > best || (v == best && p.Rank < leader.Rank)) { leader = p; best = v; }
            }
            mean = n > 0 ? sum / n : 0f;
            return leader != null;
        }
    }
}
