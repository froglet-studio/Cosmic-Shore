using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The breath between rounds (P5, Loop Atlas loop <c>breath</c>; Garrett, 2026-11-21: "Build everything proposed"):
    /// the words of the one next step the scoreboard offers beside Play again, and where a crossing goes. One asset at
    /// <c>Assets/Resources/BreathConfig.asset</c>. Every line is authored; an empty line hides that offer.
    /// </summary>
    [CreateAssetMenu(fileName = "BreathConfig", menuName = "ScriptableObjects/Breath Config")]
    public class BreathConfigSO : ScriptableObject
    {
        public const string ResourcePath = "BreathConfig";

        [Header("Where a crossing goes")]
        [Tooltip("Every arcade card: the round's own card is found here to relaunch it at the next rung.")]
        [SerializeField] SO_GameList arcadeGames;

        [Tooltip("The arena cards: a round's crossing is the arena game its element trains for (BreathRules.ArenaFor).")]
        [SerializeField] SO_GameList arenaGames;

        [Tooltip("Rounds played this sitting before the breath offers a crossing instead of nothing (the sitting loop's " +
                 "'3 to 5 rounds a run').")]
        [SerializeField, Min(1)] int roundsBeforeCrossing = 3;

        [Header("Words")]
        [Tooltip("The next-rung offer. {intensity} is the rung.")]
        [SerializeField] string nextRungLine = "Next: Intensity {intensity}";

        [Tooltip("The crossing offer. {game} is the arena card's name.")]
        [SerializeField] string crossingLine = "Take it to {game}";

        [Tooltip("The Tide's daily job offer. {job} is the job's name.")]
        [SerializeField] string dailyJobLine = "Today's job: {job}";

        [Header("The coop pair's rung (arc.social hole 4)")]
        [Tooltip("After a won coop match (two people on one team against the AI), the pair's rung on this card when one " +
                 "is still above. {level} is the AI level they beat, {next} the one to beat next.")]
        [SerializeField] string coopBeatLine = "You two beat {level}. Next: {next}.";

        [Tooltip("The pair beat the top level on this card. {level} is its name.")]
        [SerializeField] string coopTopLine = "You two beat {level}. The top rung is yours.";

        [Tooltip("The pair won at a level above their next rung (it does not count on the ladder until the one below is " +
                 "beaten). {level} is the level they won at, {next} the rung still to beat.")]
        [SerializeField] string coopOffLadderLine = "You two won at {level}. Your rung to beat: {next}.";

        [Tooltip("The AI levels' names in ladder order: Easy, Medium, Hard, Legendary.")]
        [SerializeField] string[] coopLevelNames = { "Easy", "Medium", "Hard", "Legendary" };
        [Header("The vessel's flower (P8): the beat that says what the round paid")]
        [Tooltip("Under the scoreboard's header, once, when a round lights a new petal of the hull's flower. {vessel} is " +
                 "the hull, {petal} the petal's name below.")]
        [SerializeField] string petalLitLine = "{vessel}'s {petal} petal is lit";

        [Tooltip("The Time petal's name: lit by winning a Time game (a race) at Intensity 3 or above.")]
        [SerializeField] string timePetalName = "Time";

        [Tooltip("The Charge petal's name: lit by winning a Charge game at Intensity 3 or above.")]
        [SerializeField] string chargePetalName = "Charge";

        [Tooltip("The Mass-Space petal's name: lit by winning a Mass or a Space game (one category since the arcade " +
                 "restructure) at Intensity 3 or above.")]
        [SerializeField] string massSpacePetalName = "Mass-Space";

        public string PetalLitLine => petalLitLine;

        /// <summary>The authored name of a petal of the vessel's flower; empty for a category that is not one.</summary>
        public string PetalName(ArcadeCategory petal) => petal switch
        {
            ArcadeCategory.Time => timePetalName,
            ArcadeCategory.Charge => chargePetalName,
            ArcadeCategory.MassSpace => massSpacePetalName,
            _ => string.Empty,
        };

        public SO_GameList ArcadeGames => arcadeGames;
        public SO_GameList ArenaGames => arenaGames;
        public int RoundsBeforeCrossing => roundsBeforeCrossing;
        public string NextRungLine => nextRungLine;
        public string CrossingLine => crossingLine;
        public string DailyJobLine => dailyJobLine;
        public string CoopBeatLine => coopBeatLine;
        public string CoopTopLine => coopTopLine;
        public string CoopOffLadderLine => coopOffLadderLine;

        /// <summary>The authored name of AI level <paramref name="level"/> (1 Easy .. 4 Legendary); empty when unnamed.</summary>
        public string CoopLevelName(int level) =>
            coopLevelNames != null && level >= 1 && level <= coopLevelNames.Length ? coopLevelNames[level - 1] : string.Empty;

        /// <summary>The card for <paramref name="mode"/>, from the arcade list then the arena list; null when neither has it.</summary>
        public SO_ArcadeGame Card(GameModes mode) => Find(arcadeGames, mode) ?? Find(arenaGames, mode);

        static SO_ArcadeGame Find(SO_GameList list, GameModes mode)
        {
            if (!list || list.Games == null) return null;
            foreach (var g in list.Games)
                if (g && g.Mode == mode) return g;
            return null;
        }

        static BreathConfigSO _cached;

        /// <summary>The project's asset, cached; null (and one warning) when it is missing, so no offer is drawn.</summary>
        public static BreathConfigSO Load()
        {
            if (_cached) return _cached;
            _cached = Resources.Load<BreathConfigSO>(ResourcePath);
            if (!_cached) CSDebug.LogWarning($"[Breath] Resources/{ResourcePath} is missing - the scoreboard offers no next step.");
            return _cached;
        }
    }
}
