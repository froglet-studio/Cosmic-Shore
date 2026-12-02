using System.Collections.Generic;

namespace CosmicShore.UI
{
    /// <summary>The lobby's team set-ups (Docs/MENU_REDESIGN_B.md section 259), in the order their cards are authored.</summary>
    public enum TeamPreset
    {
        EvenTeams = 0,
        FriendsVsAi = 1,
        MeAndAiVsFriends = 2,
    }

    /// <summary>
    /// Which team each AI seat takes under a set-up. Pure: teams are indices into the card's team order (Jade,
    /// Ruby, Gold), so the rule is tested without a lobby. The humans stay where they are - a pilot picks their
    /// own team.
    /// </summary>
    public static class TeamPresetDeal
    {
        public const int Count = 3;

        /// <summary>
        /// Fill <paramref name="deal"/> with <paramref name="aiCount"/> team indices.
        /// <paramref name="humansPerTeam"/> holds the humans on each of the card's teams; <paramref name="mine"/>
        /// is the local pilot's team. Even teams fills the smallest team first (the first of equals); friends
        /// against the AI puts every AI on the first team no human is on (the smallest when every team has one);
        /// you and the AI against your friends puts every AI on your team.
        /// </summary>
        public static void Deal(TeamPreset preset, IReadOnlyList<int> humansPerTeam, int mine, int aiCount, List<int> deal)
        {
            deal.Clear();
            int teams = humansPerTeam.Count;
            if (teams == 0) return;
            var tally = new int[teams];
            for (int t = 0; t < teams; t++) tally[t] = humansPerTeam[t];

            int away = Smallest(tally);
            for (int t = 0; t < teams; t++)
                if (tally[t] == 0) { away = t; break; }
            if (mine < 0 || mine >= teams) mine = 0;

            for (int i = 0; i < aiCount; i++)
            {
                switch (preset)
                {
                    case TeamPreset.FriendsVsAi:
                        deal.Add(away);
                        break;
                    case TeamPreset.MeAndAiVsFriends:
                        deal.Add(mine);
                        break;
                    default:
                        int t = Smallest(tally);
                        tally[t]++;
                        deal.Add(t);
                        break;
                }
            }
        }

        static int Smallest(int[] tally)
        {
            int best = 0;
            for (int t = 1; t < tally.Length; t++)
                if (tally[t] < tally[best]) best = t;
            return best;
        }
    }
}
