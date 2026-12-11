namespace CosmicShore.Data
{
    /// <summary>What a won coop match did to the pair's ladder on that card (arc.social hole 4).</summary>
    public enum CoopRungResult
    {
        /// <summary>Not a coop pair win: nothing to say.</summary>
        None = 0,
        /// <summary>The pair beat a level that counts (Easy, or the level just above one they already beat); one is left above.</summary>
        Beat = 1,
        /// <summary>The pair beat Legendary on the ladder: the top rung.</summary>
        Top = 2,
        /// <summary>The pair won at a level above the next open one (Hard before Medium): kept off the ladder, as the
        /// analytics keeps it, so the line names the rung that is still next.</summary>
        OffLadder = 3,
    }

    /// <summary>
    /// The coop pair ladder as the game reads it (Loop Atlas arc.social hole 4), the same rule the analytics counts
    /// (Tools/Analytics/server/analytics_pairs.py, commit 6a9c01c63): a PAIR is exactly two humans, both on one team,
    /// against the AI (setup teams_vs_ai with two humans); a LADDER is one game mode's AI levels in order (Easy, Medium,
    /// Hard, Legendary, <see cref="AIDifficulty"/>); a level counts only once the same pair has beaten the level below
    /// in the same game, and Easy is open from the start. Pure, so it is tested without a scene (CoopPairLadderTests).
    /// </summary>
    public static class CoopPairLadder
    {
        /// <summary>The top rung (Legendary).</summary>
        public const int Top = (int)AIDifficulty.Legendary;

        /// <summary>A coop pair match: two distinct humans, none on another domain, and at least one AI opposing them
        /// (the analytics' teams_vs_ai with player_count_human 2; a level is named only when an AI opposed them).</summary>
        public static bool IsPair(int distinctHumans, int humansOnOtherDomains, int opponentAi) =>
            distinctHumans == 2 && humansOnOtherDomains == 0 && opponentAi > 0;

        /// <summary>
        /// The pair's highest beaten level after a win at <paramref name="level"/> (1 Easy .. 4 Legendary), from
        /// <paramref name="beaten"/> before it (0: none yet). A win counts when the level is at most one above the
        /// highest beaten (analytics_pairs.ladder_rows: the next level opens after the first win of the one below).
        /// </summary>
        public static int Climb(int beaten, int level, out CoopRungResult result)
        {
            if (beaten < 0) beaten = 0;
            if (beaten > Top) beaten = Top;
            if (level < 1 || level > Top) { result = CoopRungResult.None; return beaten; }
            if (level > beaten + 1) { result = CoopRungResult.OffLadder; return beaten; }
            result = level == Top ? CoopRungResult.Top : CoopRungResult.Beat;
            return level > beaten ? level : beaten;
        }

        /// <summary>The rung the pair still has to beat after <paramref name="beaten"/>, or 0 past the top.</summary>
        public static int Next(int beaten) => beaten >= Top ? 0 : (beaten < 0 ? 1 : beaten + 1);

        /// <summary>
        /// A stable key for the two players, whichever of them asks and in either order: a hash of the two ids, so
        /// the device keeps no partner's player id in its preferences.
        /// </summary>
        public static string PairKey(string a, string b)
        {
            if (string.IsNullOrEmpty(a) || string.IsNullOrEmpty(b)) return null;
            string joined = string.CompareOrdinal(a, b) <= 0 ? a + "|" + b : b + "|" + a;
            ulong hash = 14695981039346656037UL;                 // FNV-1a 64
            foreach (char c in joined)
            {
                hash ^= c;
                hash *= 1099511628211UL;
            }
            return hash.ToString("x16");
        }
    }
}
