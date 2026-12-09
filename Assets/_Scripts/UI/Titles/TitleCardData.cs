using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Titles;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>One tracker on the card: a short label and its value, already in words ("Jousts", "1,284").</summary>
    [Serializable]
    public struct TitleTracker
    {
        public string Label;
        public string Value;

        public TitleTracker(string label, string value)
        {
            Label = label;
            Value = value;
        }
    }

    /// <summary>
    /// Everything one title card shows (card A, Docs/MENU_REDESIGN_B.md 268.7). Built for the local player by
    /// <see cref="ForLocalPlayer()"/>; carried to other players as <see cref="ToCompact"/> (presence, the in-match
    /// Player.NetTitleCard); drawn by <see cref="TitleCardView"/>. Words in it are the player's own (callsign) or already
    /// filled from authored text; the view adds the rest from the catalog and the style.
    /// </summary>
    [Serializable]
    public struct TitleCardData
    {
        public const int MaxBadges = 3;
        public const int MaxTrackers = 3;
        /// <summary>The compact form fits a FixedString512Bytes with room to spare.</summary>
        public const int MaxCompactBytes = 480;

        /// <summary>The pilot portrait's id (PilotRecord.Id); empty: none.</summary>
        public string PilotId;
        /// <summary>The player's name on the card.</summary>
        public string Callsign;
        /// <summary>The pilot's display name, for a caller that resolves it (the card does not show it).</summary>
        public string PilotName;
        public int AvatarId;
        public Domains Domain;
        public VesselClassType Vessel;
        public TitleRef Banner;
        public TitleRef[] Badges;
        public TitleTracker[] Trackers;
        /// <summary>When true <see cref="Theme"/> sets the halo; otherwise the banner's family does.</summary>
        public bool HasTheme;
        public TitleFamily Theme;
        public bool IsYou;
        public bool IsAI;

        /// <summary>Art a caller already holds (not carried in the compact form). Null: the style resolves it.</summary>
        [NonSerialized] public Sprite Avatar;
        [NonSerialized] public Sprite Hull;

        /// <summary>A card with no titles: a name, a team and a vessel (another player before their payload arrives, an AI).</summary>
        public static TitleCardData Plain(string callsign, Domains domain, VesselClassType vessel, bool isAI, bool isYou = false) =>
            new()
            {
                Callsign = callsign ?? string.Empty,
                Domain = domain,
                Vessel = vessel,
                IsAI = isAI,
                IsYou = isYou,
                Badges = Array.Empty<TitleRef>(),
                Trackers = Array.Empty<TitleTracker>(),
            };

        /// <summary>The family whose halo the card wears.</summary>
        public TitleFamily HaloFamily(TitleCatalogSO catalog)
        {
            if (HasTheme) return Theme;
            return catalog && !Banner.IsEmpty && catalog.TryGetFamily(Banner.Key, out var f) ? f : TitleFamily.Spirit;
        }

        // ----- The local player -----

        /// <summary>The local player's card from their saved picks.</summary>
        public static TitleCardData ForLocalPlayer()
        {
            var profile = PlayerDataService.Instance != null ? PlayerDataService.Instance.CurrentProfile : null;
            return ForLocalPlayer(profile?.Identity?.Display);
        }

        /// <summary>The local player's card with these picks (the Customize page's unsaved draft).</summary>
        public static TitleCardData ForLocalPlayer(ProfileDisplay picks)
        {
            var profile = PlayerDataService.Instance != null ? PlayerDataService.Instance.CurrentProfile : null;
            var hangar = UGSDataService.Instance != null && UGSDataService.Instance.Hangar.IsLoaded
                ? UGSDataService.Instance.Hangar.Data : null;
            return Build(TitleCatalogSO.Load(), picks, profile, hangar, TitleDataService.Current, TitleDataService.Earned);
        }

        /// <summary>Pure: the card from the picks and the records. Unheld picks are dropped; an empty banner shows the
        /// best held title; empty trackers show the first ladders.</summary>
        public static TitleCardData Build(TitleCatalogSO catalog, ProfileDisplay picks, PlayerProfileData profile,
            HangarCloudData hangar, TitleData titles, IReadOnlyList<TitleRef> earned)
        {
            var card = Plain(profile?.Identity?.DisplayName, Domains.Jade, VesselClassType.Random, false, true);
            card.PilotId = profile?.Identity?.FavouritePilot ?? string.Empty;
            card.AvatarId = profile?.Identity?.AvatarId ?? 0;
            if (hangar != null && Enum.TryParse(hangar.PreferredVessel, out VesselClassType preferred))
                card.Vessel = preferred;

            card.Banner = TitleProgress.Held(earned, picks?.Banner);
            if (card.Banner.IsEmpty) card.Banner = BestHeld(earned);

            var badges = new List<TitleRef>(MaxBadges);
            if (picks?.Badges != null)
                foreach (var key in picks.Badges)
                {
                    var held = TitleProgress.Held(earned, key);
                    if (!held.IsEmpty && badges.Count < MaxBadges) badges.Add(held);
                }
            card.Badges = badges.ToArray();

            if (!string.IsNullOrEmpty(picks?.Theme) && Enum.TryParse(picks.Theme, true, out TitleFamily theme))
            {
                card.HasTheme = true;
                card.Theme = theme;
            }

            card.Trackers = BuildTrackers(catalog, picks?.Trackers, profile, hangar, titles);
            return card;
        }

        static TitleRef BestHeld(IReadOnlyList<TitleRef> earned)
        {
            TitleRef best = default;
            if (earned == null) return best;
            foreach (var t in earned)
                if (best.IsEmpty || t.Rarity > best.Rarity) best = t;
            return best;
        }

        static TitleTracker[] BuildTrackers(TitleCatalogSO catalog, List<string> keys, PlayerProfileData profile,
            HangarCloudData hangar, TitleData titles)
        {
            var list = new List<TitleTracker>(MaxTrackers);
            if (!catalog) return list.ToArray();
            if (keys != null)
                foreach (var key in keys)
                    if (list.Count < MaxTrackers && TryTracker(catalog, key, profile, hangar, titles, out var t)) list.Add(t);
            if (list.Count == 0)
                foreach (var l in catalog.Ladders)
                    if (list.Count < MaxTrackers && l is { PerVessel: false } &&
                        TryTracker(catalog, TitleCatalogSO.LadderKey(l), profile, hangar, titles, out var t)) list.Add(t);
            return list.ToArray();
        }

        /// <summary>A tracker for a ladder (its short label and number) or a match title (its name and times earned).</summary>
        public static bool TryTracker(TitleCatalogSO catalog, string key, PlayerProfileData profile, HangarCloudData hangar,
            TitleData titles, out TitleTracker tracker)
        {
            tracker = default;
            if (!catalog || string.IsNullOrEmpty(key)) return false;
            if (catalog.TryGetLadder(key, out var ladder, out string vessel))
            {
                long value = TitleProgress.LadderValue(ladder, vessel, hangar, profile, titles);
                tracker = new TitleTracker(ladder.Short, value.ToString("N0", CultureInfo.CurrentCulture));
                return true;
            }
            if (catalog.TryGetMatchTitle(key, out var match))
            {
                tracker = new TitleTracker(match.Name, (titles?.CountOf(key) ?? 0).ToString("N0", CultureInfo.CurrentCulture));
                return true;
            }
            return false;
        }

        // ----- The compact form (presence, Player.NetTitleCard) -----

        [Serializable]
        class Compact
        {
            public int v = 1;
            public string p;
            public string c;
            public int a;
            public int d;
            public int s;
            public string b;
            public string[] g;
            public string[] t;
            public int th = -1;
            public bool ai;
        }

        /// <summary>The card as a short JSON string (at most <see cref="MaxCompactBytes"/> UTF-8 bytes: trackers, then
        /// badges, are dropped if it would be longer). IsYou is not carried: the reader decides it.</summary>
        public string ToCompact()
        {
            var c = new Compact
            {
                p = PilotId ?? string.Empty,
                c = Callsign ?? string.Empty,
                a = AvatarId,
                d = (int)Domain,
                s = (int)Vessel,
                b = Banner.ToString(),
                g = Array.ConvertAll(Badges ?? Array.Empty<TitleRef>(), x => x.ToString()),
                t = Array.ConvertAll(Trackers ?? Array.Empty<TitleTracker>(), x => (x.Label ?? "") + "|" + (x.Value ?? "")),
                th = HasTheme ? (int)Theme : -1,
                ai = IsAI,
            };
            string json = JsonUtility.ToJson(c);
            if (Encoding.UTF8.GetByteCount(json) > MaxCompactBytes) { c.t = Array.Empty<string>(); json = JsonUtility.ToJson(c); }
            if (Encoding.UTF8.GetByteCount(json) > MaxCompactBytes) { c.g = Array.Empty<string>(); json = JsonUtility.ToJson(c); }
            if (Encoding.UTF8.GetByteCount(json) > MaxCompactBytes) { c.c = string.Empty; json = JsonUtility.ToJson(c); }
            return json;
        }

        /// <summary>Reads <see cref="ToCompact"/>'s form. False (and a default card) for anything else.</summary>
        public static bool TryFromCompact(string compact, out TitleCardData card)
        {
            card = default;
            if (string.IsNullOrEmpty(compact)) return false;
            Compact c;
            try { c = JsonUtility.FromJson<Compact>(compact); }
            catch (ArgumentException) { return false; }
            if (c == null || c.v != 1) return false;

            card = Plain(c.c, Enum.IsDefined(typeof(Domains), c.d) ? (Domains)c.d : Domains.Jade,
                Enum.IsDefined(typeof(VesselClassType), c.s) ? (VesselClassType)c.s : VesselClassType.Random, c.ai);
            card.PilotId = c.p ?? string.Empty;
            card.AvatarId = c.a;
            card.Banner = TitleRef.Parse(c.b);
            var badges = new List<TitleRef>(MaxBadges);
            if (c.g != null)
                foreach (var g in c.g)
                {
                    var r = TitleRef.Parse(g);
                    if (!r.IsEmpty && badges.Count < MaxBadges) badges.Add(r);
                }
            card.Badges = badges.ToArray();
            var trackers = new List<TitleTracker>(MaxTrackers);
            if (c.t != null)
                foreach (var t in c.t)
                {
                    if (string.IsNullOrEmpty(t) || trackers.Count >= MaxTrackers) continue;
                    int bar = t.IndexOf('|');
                    trackers.Add(bar < 0 ? new TitleTracker(t, string.Empty) : new TitleTracker(t.Substring(0, bar), t.Substring(bar + 1)));
                }
            card.Trackers = trackers.ToArray();
            if (c.th >= 0 && c.th <= 5)
            {
                card.HasTheme = true;
                card.Theme = (TitleFamily)c.th;
            }
            return true;
        }

        /// <summary><see cref="TryFromCompact"/>, or a default card.</summary>
        public static TitleCardData FromCompact(string compact) => TryFromCompact(compact, out var card) ? card : default;
    }
}
