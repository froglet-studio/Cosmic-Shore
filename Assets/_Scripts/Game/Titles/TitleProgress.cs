using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.UI;

namespace CosmicShore.Titles
{
    /// <summary>
    /// The rarity rules, read side (Docs/Titles/TITLE_CODEX.md "Rarities"). The server decides counts and Unbroken;
    /// this turns what it keeps, and the numbers the game already saves for the ladders, into the titles a player
    /// holds at their best rarity. Pure: every input is a record.
    /// </summary>
    public static class TitleProgress
    {
        /// <summary>A match title's rarity: Common once, Rare at <paramref name="rareAt"/>, Epic at
        /// <paramref name="epicAt"/>, Legendary when Unbroken. False when never earned.</summary>
        public static bool TryMatchRarity(int count, bool unbroken, int rareAt, int epicAt, out TitleRarity rarity)
        {
            rarity = TitleRarity.Common;
            if (unbroken) { rarity = TitleRarity.Legendary; return true; }
            if (count <= 0) return false;
            rarity = count >= epicAt ? TitleRarity.Epic : count >= rareAt ? TitleRarity.Rare : TitleRarity.Common;
            return true;
        }

        /// <summary>The highest ladder step <paramref name="value"/> reaches. False below the first step.</summary>
        public static bool TryLadderRarity(LadderDef ladder, long value, out TitleRarity rarity)
        {
            rarity = TitleRarity.Common;
            bool reached = false;
            if (ladder?.Steps == null) return false;
            foreach (var step in ladder.Steps)
            {
                if (step == null || value < step.At) continue;
                if (!reached || step.Rarity > rarity) rarity = step.Rarity;
                reached = true;
            }
            return reached;
        }

        /// <summary>
        /// The number a ladder counts. <paramref name="vessel"/> names the vessel of a per-vessel ladder. Any record
        /// may be null (not loaded): it counts 0.
        /// </summary>
        public static long LadderValue(LadderDef ladder, string vessel, HangarCloudData hangar, PlayerProfileData profile,
            TitleData titles)
        {
            if (ladder == null) return 0;
            switch (ladder.Source)
            {
                case TitleLadderSource.SquirrelJoustsWon: return SquirrelCounter(hangar, "JoustsWon");
                case TitleLadderSource.SquirrelPrismsStolen: return SquirrelCounter(hangar, "PrismsStolen");
                case TitleLadderSource.MvpTitlesEarned: return titles?.CountOf("mvp") ?? 0;
                case TitleLadderSource.DrifterTitlesEarned: return titles?.CountOf("drifter") ?? 0;
                case TitleLadderSource.GamesInOneVessel:
                    return hangar?.Vessels != null && vessel != null && hangar.Vessels.TryGetValue(vessel, out var v) && v != null
                        ? v.GamesPlayed : 0;
                case TitleLadderSource.PrismsDamaged:
                {
                    long sum = 0;
                    if (hangar?.Vessels != null)
                        foreach (var rec in hangar.Vessels.Values)
                            if (rec != null) sum += rec.TotalPrismsDamaged;
                    return sum;
                }
                case TitleLadderSource.CrystalsEarned: return profile?.Economy?.LifetimeCrystalsEarned ?? 0;
                case TitleLadderSource.HoursFlown:
                    return profile?.Lifecycle != null ? (long)(profile.Lifecycle.TotalFlightTimeSeconds / 3600f) : 0;
                default: return 0;
            }
        }

        const string Squirrel = "Squirrel";

        static long SquirrelCounter(HangarCloudData hangar, string counter) =>
            hangar?.Vessels != null && hangar.Vessels.TryGetValue(Squirrel, out var rec) && rec?.Counters != null &&
            rec.Counters.TryGetValue(counter, out int n) ? n : 0;

        /// <summary>
        /// Every title the player holds, once each at its best rarity: match titles from <paramref name="titles"/>,
        /// ladders from the saved numbers (a per-vessel ladder once per vessel that reached a step), and the gift titles
        /// the profile holds, at their fixed rarity.
        /// </summary>
        public static List<TitleRef> Earned(TitleCatalogSO catalog, TitleData titles, HangarCloudData hangar,
            PlayerProfileData profile)
        {
            var earned = new List<TitleRef>();
            if (!catalog) return earned;

            foreach (var m in catalog.MatchTitles)
            {
                if (m == null) continue;
                var row = titles?.Find(m.Key);
                if (row != null && TryMatchRarity(row.count, row.unbroken, catalog.RareAt, catalog.EpicAt, out var r))
                    earned.Add(new TitleRef(m.Key, r));
            }

            foreach (var l in catalog.Ladders)
            {
                if (l == null) continue;
                if (!l.PerVessel)
                {
                    if (TryLadderRarity(l, LadderValue(l, null, hangar, profile, titles), out var r))
                        earned.Add(new TitleRef(TitleCatalogSO.LadderKey(l), r));
                    continue;
                }
                if (hangar?.Vessels == null) continue;
                foreach (var name in hangar.Vessels.Keys)
                    if (TryLadderRarity(l, LadderValue(l, name, hangar, profile, titles), out var r))
                        earned.Add(new TitleRef(TitleCatalogSO.LadderKey(l, name), r));
            }

            var gifts = profile?.Identity?.GiftTitles;
            if (gifts != null)
                foreach (var key in gifts)
                    if (catalog.TryGetGift(key, out var g) && Held(earned, key).IsEmpty)
                        earned.Add(new TitleRef(g.Key, g.Rarity));
            return earned;
        }

        /// <summary>The held title for a key at its best rarity, or an empty title when it is not held.</summary>
        public static TitleRef Held(IReadOnlyList<TitleRef> earned, string key)
        {
            if (earned == null || string.IsNullOrEmpty(key)) return default;
            foreach (var t in earned)
                if (t.Key == key) return t;
            return default;
        }
    }
}
