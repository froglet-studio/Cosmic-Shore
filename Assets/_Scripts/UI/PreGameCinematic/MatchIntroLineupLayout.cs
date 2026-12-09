using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// Where each card of the match intro's line-up sits and when it rises (Frogma Rev 186 "Match intro",
    /// Docs/MENU_REDESIGN_B.md section 268.11). Pure: no Unity objects, so the order and the fit are tested in edit mode.
    ///
    /// <para>The pilots stand team by team in domain order (Jade first, then Ruby, Blue, Gold), each team in its
    /// roster order with the local pilot first in theirs. Cards rise one beat apart in that order. The row is
    /// centred and sized to fit the width it is given: the board's 244 x 395 card when it fits, narrower cards
    /// for a full nine-vessel match (the card drops its details under 170 units wide on its own).</para>
    /// </summary>
    public static class MatchIntroLineupLayout
    {
        /// <summary>One pilot as the line-up orders them.</summary>
        public readonly struct Seat
        {
            public readonly int Index;      // the pilot's index in the list given to Order
            public readonly Domains Team;
            public readonly bool IsYou;

            public Seat(int index, Domains team, bool isYou)
            {
                Index = index;
                Team = team;
                IsYou = isYou;
            }
        }

        /// <summary>A team's run of cards in the row: its domain, its first seat and its count.</summary>
        public readonly struct TeamRun
        {
            public readonly Domains Team;
            public readonly int First, Count;
            public readonly float X, Width;   // the run's left edge and width, in row units from the row's left

            public TeamRun(Domains team, int first, int count, float x, float width)
            {
                Team = team;
                First = first;
                Count = count;
                X = x;
                Width = width;
            }
        }

        /// <summary>The row's measures: card size, gaps and each card's left edge.</summary>
        public sealed class Row
        {
            public float CardWidth, CardHeight, Width;
            public readonly List<float> CardX = new();
            public readonly List<TeamRun> Teams = new();
        }

        static int TeamRank(Domains d) => d switch
        {
            Domains.Jade => 0,
            Domains.Ruby => 1,
            Domains.Blue => 2,
            Domains.Gold => 3,
            _ => 4,
        };

        /// <summary>
        /// The line-up order: by team (Jade, Ruby, Blue, Gold, then any other), the local pilot first in their team,
        /// everyone else in the order given. Stable, so the same roster always lines up the same way.
        /// </summary>
        public static List<Seat> Order(IReadOnlyList<Domains> teams, int localIndex)
        {
            var seats = new List<Seat>(teams.Count);
            for (int i = 0; i < teams.Count; i++) seats.Add(new Seat(i, teams[i], i == localIndex));
            // insertion sort: stable and tiny (at most nine pilots)
            for (int i = 1; i < seats.Count; i++)
            {
                var s = seats[i];
                int j = i - 1;
                while (j >= 0 && Before(s, seats[j]))
                {
                    seats[j + 1] = seats[j];
                    j--;
                }
                seats[j + 1] = s;
            }
            return seats;
        }

        static bool Before(in Seat a, in Seat b)
        {
            int ra = TeamRank(a.Team), rb = TeamRank(b.Team);
            if (ra != rb) return ra < rb;
            if (a.Team != b.Team) return (int)a.Team < (int)b.Team;
            return a.IsYou && !b.IsYou;
        }

        /// <summary>
        /// Lays the ordered seats out in a row <paramref name="maxWidth"/> wide at most: cards of
        /// <paramref name="cardWidth"/> x <paramref name="cardHeight"/> (shrunk evenly when they do not fit),
        /// <paramref name="gap"/> between cards and <paramref name="teamGap"/> between teams.
        /// </summary>
        public static Row Fit(IReadOnlyList<Seat> seats, float maxWidth, float cardWidth, float cardHeight,
                              float gap, float teamGap)
        {
            var row = new Row();
            int n = seats.Count;
            if (n == 0 || cardWidth <= 0f) return row;

            int teamBreaks = 0;
            for (int i = 1; i < n; i++)
                if (seats[i].Team != seats[i - 1].Team) teamBreaks++;
            int cardGaps = n - 1 - teamBreaks;

            float gaps = cardGaps * gap + teamBreaks * teamGap;
            float w = Mathf.Min(cardWidth, Mathf.Max(1f, (maxWidth - gaps) / n));
            row.CardWidth = w;
            row.CardHeight = cardHeight * (w / cardWidth);

            float x = 0f;
            int first = 0;
            for (int i = 0; i < n; i++)
            {
                if (i > 0)
                {
                    if (seats[i].Team != seats[i - 1].Team)
                    {
                        // close the run behind: from its first card's left edge to its last card's right edge
                        row.Teams.Add(new TeamRun(seats[first].Team, first, i - first, row.CardX[first], x - row.CardX[first]));
                        x += teamGap;
                        first = i;
                    }
                    else x += gap;
                }
                row.CardX.Add(x);
                x += w;
            }
            row.Teams.Add(new TeamRun(seats[first].Team, first, n - first, row.CardX[first], x - row.CardX[first]));
            row.Width = x;
            return row;
        }

        /// <summary>
        /// How far card <paramref name="order"/> has risen at line-up time <paramref name="t"/>: 0 before its beat,
        /// 1 once it has landed. Each card starts <paramref name="stagger"/> seconds after the one before it and takes
        /// <paramref name="rise"/> seconds, eased out.
        /// </summary>
        public static float Rise(int order, float t, float stagger, float rise)
        {
            float lt = t - order * Mathf.Max(0f, stagger);
            if (lt <= 0f) return 0f;
            if (rise <= 0f) return 1f;
            float u = Mathf.Clamp01(lt / rise);
            return 1f - (1f - u) * (1f - u) * (1f - u);
        }

        /// <summary>The line-up's length: every card risen, then the hold.</summary>
        public static float Duration(int cards, float stagger, float rise, float hold) =>
            cards <= 0 ? 0f : (cards - 1) * Mathf.Max(0f, stagger) + Mathf.Max(0f, rise) + Mathf.Max(0f, hold);
    }
}
