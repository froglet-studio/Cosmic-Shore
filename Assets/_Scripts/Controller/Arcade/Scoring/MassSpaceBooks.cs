using CosmicShore.Data;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Mass-Space build games on the volume books (Garrett, 2026-12-09: "modify every mass-space arcade game to
    /// respect these changes for scoring"). A game whose rule scores <see cref="ScoringMetric.VolumeBooks"/> ranks,
    /// snapshots and shows each pilot's VC + VD (<see cref="IRoundStats.BooksTotal"/>, the replicated copy of
    /// <see cref="GameDataSO.VolumeLedger"/>) where it used to read the volume they had standing. The timed build games
    /// share one shape (zero the counters at the whistle, rank by volume at time-out, snapshot it to every client), so
    /// each of them asks here instead of reading <see cref="IRoundStats.VolumeRemaining"/> itself, and a game whose rule
    /// still scores volume standing (Glasshouse's measured garden, Ice Shelf's census) is unchanged. Like Brood Rush, the
    /// books count only the nucleus (<see cref="OpenRound"/>).
    /// </summary>
    public static class MassSpaceBooks
    {
        /// <summary>Does this rule score the books?</summary>
        public static bool ScoresBooks(ScoringRuleSO rule) => rule && rule.Metric == ScoringMetric.VolumeBooks;

        /// <summary>The volume a timed build game ranks a pilot by: their books line under a books rule, else the volume they have standing.</summary>
        public static float Standing(IRoundStats stats, ScoringRuleSO rule) =>
            stats == null ? 0f : ScoresBooks(rule) ? stats.BooksTotal : stats.VolumeRemaining;

        /// <summary>A client writes the server's whistle snapshot back into the field <see cref="Standing"/> reads.</summary>
        public static void SetStanding(IRoundStats stats, ScoringRuleSO rule, float value)
        {
            if (stats == null) return;
            if (ScoresBooks(rule)) stats.BooksTotal = value;
            else stats.VolumeRemaining = value;
        }

        /// <summary>
        /// The whistle: a round on the books counts only what was built and taken in it, and only INSIDE the nucleus
        /// (Garrett, 2026-12-09, "nucleus-only everywhere": the Brood Rush rule in every Mass-Space game). Mass laid,
        /// grown, shielded, destroyed or stolen outside scores nothing. Server only; the counters' replicated copies
        /// follow. A rule that does not score the books leaves the books alone. A cell with no nucleus counts the whole
        /// cell (an arena that still owes a nucleus (Tools/Build/mass_space_books.json), or a cell not yet up at network spawn).
        /// </summary>
        public static void OpenRound(GameDataSO gameData, ScoringRuleSO rule)
        {
            if (gameData == null || !ScoresBooks(rule)) return;
            gameData.VolumeLedger.Clear();
            var nucleus = NucleusCell();
            gameData.VolumeLedger.SetZone(nucleus ? nucleus.IsInsideNucleus : null);
            if (!nucleus)
                CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[MassSpaceBooks] {gameData.GameMode}: no cell with a " +
                                   "nucleus yet, so its books count the whole cell.");
            Zero(gameData);
        }

        /// <summary>The first live cell with a nucleus control zone (the cell a Mass-Space game is won in), or null.</summary>
        public static Cell NucleusCell()
        {
            var cells = Cell.ActiveCellsSnapshot;
            for (int i = 0; i < cells.Count; i++)
                if (cells[i] && cells[i].HasNucleusControlZone) return cells[i];
            return null;
        }

        /// <summary>The books' zone off again when a books game ends, so nothing after it inherits it.</summary>
        public static void CloseRound(GameDataSO gameData)
        {
            if (gameData != null) gameData.VolumeLedger.SetZone(null);
        }

        /// <summary>Every pilot's books copy back to 0 (the whistle, and a replay).</summary>
        public static void Zero(GameDataSO gameData)
        {
            var list = gameData?.RoundStatsList;
            if (list == null) return;
            for (int i = 0; i < list.Count; i++)
                if (list[i] != null) list[i].BooksTotal = 0f;
        }
    }
}
