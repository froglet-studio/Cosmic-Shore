using System;
using UnityEngine;

namespace CosmicShore.Titles
{
    /// <summary>A family's words. The halo colour comes from the colour set (<c>TitleCardColors</c>), never from here.</summary>
    [Serializable]
    public class TitleFamilyWords
    {
        public TitleFamily Family;
        [Tooltip("The family's name, as the codex and the Customize page show it (\"Combat\").")]
        public string Name = "";
        [Tooltip("The family's card theme, the halo outside the frame (\"Lance\").")]
        public string Theme = "";
    }

    /// <summary>
    /// One match title: who earns it in a finished arcade or arena match. The numbers (stat, floor) are tuning; the
    /// words are the player's. Docs/Titles/TITLE_CODEX.md is the design record.
    /// </summary>
    [Serializable]
    public class MatchTitleDef
    {
        [Tooltip("The key TITLE_DATA, presence payloads and display picks store (\"jouster\"). Never rename one.")]
        public string Key = "";
        public TitleFamily Family;
        [Tooltip("What decides it: a placement rule or the stat the pilot must lead.")]
        public TitleStat Stat;
        [Tooltip("The least a leader must reach for the title to be given (seconds, counts, volume). For Photo Finish, " +
                 "the largest gap to the winner as a fraction of the winner's score (0.02 = 2%).")]
        public float Floor;

        [Header("Words")]
        public string Name = "";
        [Tooltip("How it is earned, one sentence (the codex's \"how\").")]
        public string How = "";
        [Tooltip("The floor in words (\"2 jousts or more\").")]
        public string FloorWords = "";
        [Tooltip("The scoreboard's reason line, filled with {value} (\"{value} jousts won\"). Empty shows nothing.")]
        public string Reason = "";
    }

    /// <summary>One step of a lifetime ladder.</summary>
    [Serializable]
    public class LadderStepDef
    {
        [Tooltip("The step's title. A per-vessel ladder writes {vessel} where the vessel's name goes.")]
        public string Name = "";
        [Tooltip("The count that reaches this step (hours for the hours ladder).")]
        public long At;
        public TitleRarity Rarity;
    }

    /// <summary>A lifetime ladder: four steps of one number the game already keeps.</summary>
    [Serializable]
    public class LadderDef
    {
        [Tooltip("The key without its \"ladder.\" prefix (\"joust\"). A per-vessel ladder's titles are keyed " +
                 "\"ladder.hull.<Vessel>\".")]
        public string Key = "";
        public TitleFamily Family;
        public TitleLadderSource Source;
        [Tooltip("True when every vessel climbs its own ladder (keys ladder.<key>.<Vessel>).")]
        public bool PerVessel;
        public LadderStepDef[] Steps = Array.Empty<LadderStepDef>();

        [Header("Words")]
        [Tooltip("What it counts (\"Jousts won in a Squirrel\").")]
        public string Counts = "";
        [Tooltip("The tracker's short label on the card (\"Jousts\").")]
        public string Short = "";
    }

    /// <summary>
    /// A gift title: given once, by the game, at a fixed rarity, never counted by the server (Shombith, 2026-12-12: "one
    /// reward that welcome to the game ... Welcome title"; Frogma Rev 190, Docs/MENU_REDESIGN_B.md 268.15). The player
    /// holds it in <c>PLAYER_PROFILE.Identity.GiftTitles</c>.
    /// </summary>
    [Serializable]
    public class GiftTitleDef
    {
        [Tooltip("The key the profile stores (\"welcome\"). Never rename one: players already hold it.")]
        public string Key = "";
        public TitleFamily Family;
        [Tooltip("The rarity it always shows at.")]
        public TitleRarity Rarity;

        [Header("Words")]
        public string Name = "";
        [Tooltip("How it is given, one sentence (the Customize list's line).")]
        public string How = "";
    }

    /// <summary>A title's words at one rarity, as <see cref="TitleCatalogSO.Describe"/> answers.</summary>
    public readonly struct TitleWords
    {
        public readonly string Key;
        public readonly string Name;
        public readonly TitleFamily Family;
        public readonly TitleRarity Rarity;
        public readonly bool IsLadder;
        public readonly bool IsUnbroken;
        public readonly string How;
        public readonly string RarityName;
        public readonly string FamilyName;
        /// <summary>A gift title (<see cref="GiftTitleDef"/>): given, not earned in matches.</summary>
        public readonly bool IsGift;

        public TitleWords(string key, string name, TitleFamily family, TitleRarity rarity, bool isLadder, bool isUnbroken,
            string how, string rarityName, string familyName, bool isGift = false)
        {
            IsGift = isGift;
            Key = key;
            Name = name;
            Family = family;
            Rarity = rarity;
            IsLadder = isLadder;
            IsUnbroken = isUnbroken;
            How = how;
            RarityName = rarityName;
            FamilyName = familyName;
        }
    }
}
