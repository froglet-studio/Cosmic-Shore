namespace CosmicShore.Data
{
    /// <summary>
    /// The vessel's flower (Loop Atlas proposal P8, loop <c>arc.flower</c>): three petals per hull, one for each of its
    /// element games - Time, Charge and Mass-Space - lit the first time the player wins a game of that kind in that hull
    /// at Intensity 3 or above. The player's own pass through the elemental loop: each petal is the arcade game that trains
    /// for one arena game (Regatta, Broadside, Brood Rush; <see cref="BreathRules.ArenaFor"/>).
    ///
    /// <para>The petals ARE the arcade's element categories (<see cref="ArcadeCategory"/>), so Mass and Space count as one
    /// petal, as the arcade restructure merged them (Docs/ArcadeRestructure/PLAN.md, ruling 2). A Party game, an arena match
    /// and a game with no genre light nothing. Pure, so it is tested without a scene (VesselFlowerRulesTests).</para>
    /// </summary>
    public static class VesselFlowerRules
    {
        /// <summary>The lowest rung that lights a petal: I3 is where the standard element ladder adds the element's
        /// crystals (the arcadegame skill's intensity ladder), so a win there is a real clear of the element.</summary>
        public const int MinIntensity = 3;

        /// <summary>The three petals, in the flower's order (first petal at the top, then clockwise).</summary>
        public static readonly ArcadeCategory[] Petals = { ArcadeCategory.Time, ArcadeCategory.Charge, ArcadeCategory.MassSpace };

        /// <summary>The petal a mode's games light: its arcade category when that is an element category.</summary>
        public static bool TryPetalFor(GameModes mode, ScoringMetric? metric, out ArcadeCategory petal)
        {
            petal = ModeGenre.CategoryFor(mode, metric);
            return IsPetal(petal);
        }

        /// <summary>True for the three element categories, false for None and Party.</summary>
        public static bool IsPetal(ArcadeCategory category) =>
            category == ArcadeCategory.Time || category == ArcadeCategory.Charge || category == ArcadeCategory.MassSpace;

        /// <summary>Whether a round's result can light a petal: a win, at <see cref="MinIntensity"/> or above, in an
        /// arcade game (an arena match is what the petals train FOR, so it lights none).</summary>
        public static bool Earns(bool won, int intensity, bool isArenaMatch) =>
            won && intensity >= MinIntensity && !isArenaMatch;

        /// <summary>The petal's place in <see cref="Petals"/>; -1 for a category that is not a petal.</summary>
        public static int IndexOf(ArcadeCategory petal) => System.Array.IndexOf(Petals, petal);
    }
}
