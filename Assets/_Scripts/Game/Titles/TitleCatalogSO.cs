using System;
using System.Collections.Generic;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Titles
{
    /// <summary>
    /// Every title a pilot can earn: the 25 match titles, the 8 lifetime ladders, the rarity rules and their words.
    /// Written from Docs/Titles/titles.json by Tools/Build/author_title_catalog.py (the words stay as authored in the
    /// asset once written: the writer stands down on a word someone changed). Loaded from
    /// Resources/Titles/TitleCatalog. The server (Tools/UGS/CloudCode/titles.js) keeps its own copy of the keys and
    /// counts; the writer checks the two agree.
    /// </summary>
    [CreateAssetMenu(fileName = "TitleCatalog", menuName = "ScriptableObjects/Titles/Title Catalog")]
    public class TitleCatalogSO : ScriptableObject
    {
        public const string ResourcePath = "Titles/TitleCatalog";
        public const string LadderPrefix = "ladder.";

        [Header("Families")]
        [SerializeField] List<TitleFamilyWords> families = new();

        [Header("Match titles")]
        [SerializeField] List<MatchTitleDef> matchTitles = new();

        [Header("Lifetime ladders")]
        [SerializeField] List<LadderDef> ladders = new();

        [Header("Gift titles (given once by the game, never counted by the server)")]
        [SerializeField] List<GiftTitleDef> giftTitles = new();

        [Header("Rarity (the server owns these counts; shown here for the words)")]
        [Tooltip("Times a match title is earned to show Rare.")]
        [SerializeField] int rareAt = 10;
        [Tooltip("Times a match title is earned to show Epic.")]
        [SerializeField] int epicAt = 50;
        [Tooltip("The same match title in this many finished matches running makes it Unbroken (Legendary).")]
        [SerializeField] int streakLength = 10;
        [Tooltip("Omni crystals the server pays, once per title, when it becomes Unbroken.")]
        [SerializeField] int streakOmni = 5;

        [Header("Words")]
        [Tooltip("Common, Rare, Epic, Legendary, in that order.")]
        [SerializeField] string[] rarityNames = new string[4];
        [Tooltip("An Unbroken title's name, filled with {title} (\"Unbroken {title}\").")]
        [SerializeField] string unbrokenName = "";
        [Tooltip("The word beside a gift title's rarity (\"Gift\": \"Common · Gift\").")]
        [SerializeField] string giftName = "";

        public IReadOnlyList<TitleFamilyWords> Families => families;
        public IReadOnlyList<MatchTitleDef> MatchTitles => matchTitles;
        public IReadOnlyList<LadderDef> Ladders => ladders;
        public IReadOnlyList<GiftTitleDef> GiftTitles => giftTitles;
        public string GiftName => giftName ?? string.Empty;
        public int RareAt => rareAt;
        public int EpicAt => epicAt;
        public int StreakLength => streakLength;
        public int StreakOmni => streakOmni;

        /// <summary>How many titles there are to hold (match titles, ladders and gifts; a per-vessel ladder counts once).</summary>
        public int Count => matchTitles.Count + ladders.Count + (giftTitles?.Count ?? 0);

        static TitleCatalogSO s_loaded;

        /// <summary>The shipped catalog (Resources/Titles/TitleCatalog). Null only when the asset is missing.</summary>
        public static TitleCatalogSO Load()
        {
            if (!s_loaded) s_loaded = Resources.Load<TitleCatalogSO>(ResourcePath);
            return s_loaded;
        }

        public string RarityName(TitleRarity rarity)
        {
            int i = (int)rarity;
            return rarityNames != null && i >= 0 && i < rarityNames.Length ? rarityNames[i] ?? string.Empty : string.Empty;
        }

        public string FamilyName(TitleFamily family) => FamilyWords(family)?.Name ?? string.Empty;

        public TitleFamilyWords FamilyWords(TitleFamily family)
        {
            foreach (var f in families)
                if (f != null && f.Family == family) return f;
            return null;
        }

        public bool TryGetMatchTitle(string key, out MatchTitleDef def)
        {
            foreach (var m in matchTitles)
                if (m != null && m.Key == key) { def = m; return true; }
            def = null;
            return false;
        }

        public bool TryGetGift(string key, out GiftTitleDef def)
        {
            if (giftTitles != null && !string.IsNullOrEmpty(key))
                foreach (var g in giftTitles)
                    if (g != null && g.Key == key) { def = g; return true; }
            def = null;
            return false;
        }

        /// <summary>
        /// The ladder a key names: "ladder.joust", or "ladder.hull.Manta" for a per-vessel ladder (vessel "Manta").
        /// </summary>
        public bool TryGetLadder(string key, out LadderDef def, out string vessel)
        {
            def = null;
            vessel = string.Empty;
            if (string.IsNullOrEmpty(key) || !key.StartsWith(LadderPrefix, StringComparison.Ordinal)) return false;
            string rest = key.Substring(LadderPrefix.Length);
            int dot = rest.IndexOf('.');
            string ladderKey = dot < 0 ? rest : rest.Substring(0, dot);
            foreach (var l in ladders)
            {
                if (l == null || l.Key != ladderKey) continue;
                if (l.PerVessel != (dot >= 0)) return false;
                def = l;
                vessel = dot < 0 ? string.Empty : rest.Substring(dot + 1);
                return true;
            }
            return false;
        }

        /// <summary>The key a ladder's titles are stored under ("ladder.joust", "ladder.hull.Manta").</summary>
        public static string LadderKey(LadderDef ladder, string vessel = null) =>
            ladder == null ? string.Empty
            : ladder.PerVessel ? $"{LadderPrefix}{ladder.Key}.{vessel}" : LadderPrefix + ladder.Key;

        public bool Has(string key) =>
            TryGetMatchTitle(key, out _) || TryGetLadder(key, out _, out _) || TryGetGift(key, out _);

        /// <summary>
        /// The words for a title at a rarity. A match title keeps its name at every rarity except Legendary, which is
        /// its Unbroken name; a ladder's name is its step at that rarity. False for a key the catalog does not hold.
        /// </summary>
        public bool TryDescribe(TitleRef title, out TitleWords words)
        {
            words = default;
            if (title.IsEmpty) return false;

            if (TryGetMatchTitle(title.Key, out var m))
            {
                bool unbroken = title.Rarity == TitleRarity.Legendary;
                string name = unbroken ? TemplateText.Fill(unbrokenName, "title", m.Name) : m.Name;
                words = new TitleWords(m.Key, name, m.Family, title.Rarity, false, unbroken, m.How,
                    RarityName(title.Rarity), FamilyName(m.Family));
                return true;
            }

            if (TryGetGift(title.Key, out var g))
            {
                words = new TitleWords(g.Key, g.Name, g.Family, g.Rarity, false, false, g.How, RarityName(g.Rarity),
                    FamilyName(g.Family), isGift: true);
                return true;
            }

            if (TryGetLadder(title.Key, out var l, out string vessel))
            {
                var step = StepAt(l, title.Rarity);
                string name = step == null ? string.Empty : TemplateText.Fill(step.Name, "vessel", vessel);
                words = new TitleWords(title.Key, name, l.Family, title.Rarity, true, false, l.Counts,
                    RarityName(title.Rarity), FamilyName(l.Family));
                return true;
            }
            return false;
        }

        /// <summary><see cref="TryDescribe"/>, or empty words for a key the catalog does not hold.</summary>
        public TitleWords Describe(TitleRef title) => TryDescribe(title, out var w) ? w : default;

        public static LadderStepDef StepAt(LadderDef ladder, TitleRarity rarity)
        {
            if (ladder?.Steps == null) return null;
            foreach (var s in ladder.Steps)
                if (s != null && s.Rarity == rarity) return s;
            return null;
        }

        /// <summary>The family of any key, or false for an unknown key.</summary>
        public bool TryGetFamily(string key, out TitleFamily family)
        {
            if (TryGetMatchTitle(key, out var m)) { family = m.Family; return true; }
            if (TryGetLadder(key, out var l, out _)) { family = l.Family; return true; }
            if (TryGetGift(key, out var g)) { family = g.Family; return true; }
            family = TitleFamily.Spirit;
            return false;
        }

        /// <summary>For edit-mode tests: a catalog built in memory.</summary>
        internal void SetForTests(List<TitleFamilyWords> f, List<MatchTitleDef> m, List<LadderDef> l, string[] rarity,
            string unbroken, List<GiftTitleDef> gifts = null)
        {
            giftTitles = gifts ?? new List<GiftTitleDef>();
            families = f;
            matchTitles = m;
            ladders = l;
            rarityNames = rarity;
            unbrokenName = unbroken;
        }
    }
}
