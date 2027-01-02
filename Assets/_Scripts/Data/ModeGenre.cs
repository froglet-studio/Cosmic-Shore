namespace CosmicShore.Data
{
    /// <summary>
    /// What KIND of game a mode is, said in elements.
    ///
    /// <para>A card's genre badge is a promise about what you will be doing: a <b>race</b> is
    /// TIME, <b>making or taking mass</b> is MASS, <b>destroying or reducing mass</b> is SPACE,
    /// and <b>working other vessels or the wildlife over</b> is CHARGE. Four categories, one or
    /// two petals, read at a glance off a grid of twenty-odd cards.</para>
    ///
    /// <para><b>It is keyed on the MODE, with the METRIC as the fallback.</b> A mode's genre is
    /// usually predictable from <see cref="ScoringMetric"/> - a mode scored on prisms destroyed
    /// IS a destruction mode - but it is not the SAME fact, and the two places they part company
    /// are the reason this table exists. Tollway and Scarab Scramble are both scored on
    /// <see cref="ScoringMetric.Goals"/> and are not the same kind of game: one is a ball race,
    /// the other is acquisition - a toll raises a monument, and the arena is built out of the
    /// scoring. Scurry is scored on <see cref="ScoringMetric.Crystals"/>, which reads as a race
    /// and is a gather. So the explicit rows below win, and any mode with no row falls through to
    /// <see cref="TryElementForMetric"/>, which is what keeps a new mode from drawing nothing
    /// merely because nobody has been asked about it yet.</para>
    ///
    /// <para><b>A genre can be TWO elements.</b> Brood Rush contests the nucleus by laying claim
    /// mass inside it and tearing the other side's out - MASS and SPACE - and a card that could
    /// only say one of those would be advertising half the mode. Two is the ceiling: a badge that
    /// needs three elements is a mode whose genre nobody can state, which is a design question
    /// rather than a UI one.</para>
    ///
    /// <para><b>It is a RULE, so it lives in code rather than in an authored table.</b> An
    /// authored row can disagree with the behaviour under it; this cannot. The same argument
    /// <c>ToyDefinitionSO.Category</c> is abstract-and-in-code for.</para>
    ///
    /// <para><b>An unclassified mode draws NO petal</b>, which is the honest state and is what
    /// tells you a newly-added metric has not been given a genre yet. <c>ModeGenreTests</c> makes
    /// that loud rather than silent: it sweeps every <see cref="ScoringMetric"/> member and fails
    /// on any that does not classify, and pins every shipped card's answer.</para>
    ///
    /// <para>Pure and Unity-free, so it compiles into the extracted <c>CosmicShore.Data</c> leaf
    /// assembly beside the enums it relates.</para>
    /// </summary>
    public static class ModeGenre
    {
        /// <summary>
        /// The one or two elements standing for the kind of game a mode is. The mode's own row
        /// wins; a mode with no row falls back to what its <paramref name="metric"/> implies.
        /// Returns false - and leaves both elements <see cref="Element.None"/> - when neither
        /// answers, so the caller draws nothing rather than the wrong thing. A null
        /// <paramref name="metric"/> means "this mode has no metric to read" (Maelstrom, which
        /// draws OTHER modes), and is not the same as the enum's zero.
        /// <paramref name="secondary"/> is <see cref="Element.None"/> for the usual single-genre
        /// card.
        /// </summary>
        public static bool TryElementsFor(GameModes mode, ScoringMetric? metric,
                                          out Element primary, out Element secondary)
        {
            secondary = Element.None;

            switch (mode)
            {
                // ACQUISITION, not a race. Both of these are scored on a metric that reads as a
                // race (Crystals, Goals) and neither is one: Scurry is a gather, and a Tollway
                // toll is paid in mass - every ring that pays raises a 255-prism monument on the
                // spot, so the arena ends the match built out of the scoring.
                case GameModes.Scurry:
                case GameModes.Tollway:
                    primary = Element.Mass;
                    return true;

                // The Scarab's ball game is its MASS card (Garrett, 2026-10-27): a ball is a
                // crystal made into mass and driven home. Its Time card is Scarab Rally, a ring race.
                case GameModes.ScarabScramble:
                    primary = Element.Mass;
                    return true;

                // BOTH. The nucleus claim is won by laying your own mass inside it and taken by
                // tearing the other side's out, so the mode is a making game and a destroying
                // game at once and the card says both.
                case GameModes.BroodRush:
                    primary = Element.Mass;
                    secondary = Element.Space;
                    return true;
            }

            if (metric.HasValue) return TryElementForMetric(metric.Value, out primary);

            primary = Element.None;
            return false;
        }

        /// <summary>
        /// The modes moved to the arcade's PARTY category (Garrett, 2026-11-17, Docs/ArcadeRestructure/PLAN.md): games
        /// that do not teach how the HyperSea works, so they train for no arena. Their genre elements above are kept, so
        /// their intensity ladders and analytics are unchanged; only the arcade's category and the card's petals change.
        /// A party game bends any rule it likes, and its card description says which.
        /// </summary>
        public static bool IsParty(GameModes mode)
        {
            switch (mode)
            {
                // A gather of many crystals: fun, but the HyperSea has several omni crystals, so it teaches nothing.
                case GameModes.Scurry:
                // A ball game, not control of the cell (Garrett, 2026-11-17). Tollway stays a Mass game.
                case GameModes.ScarabScramble:
                // A shuffle of other modes; it has no element of its own.
                case GameModes.Maelstrom:
                // The nucleus is held by being alone in it, not by the mass laid there.
                case GameModes.Hotseat:
                    return true;
                default:
                    return false;
            }
        }

        /// <summary>
        /// The arcade category a mode files under: a party row first, then its genre (Mass, Space or both are one
        /// category), and a mode with no genre is Party.
        /// </summary>
        public static ArcadeCategory CategoryFor(GameModes mode, ScoringMetric? metric)
        {
            if (IsParty(mode)) return ArcadeCategory.Party;
            if (!TryElementsFor(mode, metric, out var primary, out _)) return ArcadeCategory.Party;
            switch (primary)
            {
                case Element.Time: return ArcadeCategory.Time;
                case Element.Charge: return ArcadeCategory.Charge;
                case Element.Mass:
                case Element.Space: return ArcadeCategory.MassSpace;
                default: return ArcadeCategory.Party;
            }
        }

        /// <summary>
        /// The fallback: the element standing for the kind of game a METRIC describes, for a mode
        /// with no row of its own. Returns false for a metric with no genre yet.
        /// </summary>
        public static bool TryElementForMetric(ScoringMetric metric, out Element element)
        {
            switch (metric)
            {
                // RACE - get there, thread them, put them through, before anyone else does.
                case ScoringMetric.Crystals:
                case ScoringMetric.OmniCrystals:
                case ScoringMetric.ElementalCrystals:
                case ScoringMetric.Goals:
                case ScoringMetric.SwitchesThreaded:
                // Get to the nucleus first and keep the line that stays in it.
                case ScoringMetric.NucleusHeld:
                    element = Element.Time;
                    return true;

                // MAKING MASS - the score is mass you have put on the board and still hold.
                // PrismsStolen belongs here rather than with destruction because nothing is
                // removed from the arena to score it: mass changes hands and your holdings grow.
                case ScoringMetric.PrismsRemaining:
                case ScoringMetric.PrismsStolen:
                case ScoringMetric.VolumeRemaining:
                // The books (VC + VD) pay making and destroying as one pair; the games scored on them are the
                // build games, so the card reads Mass, as Treeline's does.
                case ScoringMetric.VolumeBooks:
                    element = Element.Mass;
                    return true;

                // DESTRUCTION - the score is mass taken off the board, whether it is a prism, a
                // volume of one, or a creature's body.
                case ScoringMetric.PrismsDestroyed:
                case ScoringMetric.VolumeDestroyed:
                case ScoringMetric.LifeformsKilled:
                    element = Element.Space;
                    return true;

                // WORKING PILOTS OVER - the score comes off another vessel: a joust, a bullet, a
                // rocket, a debuff. The one family whose subject is a pilot rather than mass.
                case ScoringMetric.Jousts:
                case ScoringMetric.CombatPoints:
                case ScoringMetric.PetalsTaken:
                    element = Element.Charge;
                    return true;

                default:
                    element = Element.None;
                    return false;
            }
        }
    }
}
