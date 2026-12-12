using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;

namespace CosmicShore.UI
{
    /// <summary>
    /// Everything the Profile's CUSTOMIZE tab reads from and writes to the title foundation (Docs/Titles/UNITY_API.md,
    /// CosmicShore.Titles and the shared card), in one place, so the page itself deals only in title keys and
    /// <see cref="TitleRef"/>s: the titles the player has earned (each at its best rarity), the catalogue's size, the saved
    /// card picks (<c>PLAYER_PROFILE.Identity.Display</c>), the card built from a draft, and the save.
    /// </summary>
    public static class ProfileCustomiseSource
    {
        /// <summary>Raised when the earned titles change (a match end's Cloud Code write reached this device).</summary>
        public static event Action Changed
        {
            add => TitleDataService.Changed += value;
            remove => TitleDataService.Changed -= value;
        }

        /// <summary>The titles the player has earned, each once, at the best rarity earned.</summary>
        public static IReadOnlyList<TitleRef> Earned() => TitleDataService.Earned ?? Array.Empty<TitleRef>();

        /// <summary>How many titles there are to earn (the "12 of 157" line).</summary>
        public static int CatalogueCount()
        {
            var catalog = TitleCatalogSO.Load();
            return catalog ? catalog.Count : 0;
        }

        /// <summary>True for a gift title (Frogma Rev 190: "Welcome Aboard"), given rather than earned in matches.</summary>
        public static bool IsGift(TitleRef title)
        {
            var catalog = TitleCatalogSO.Load();
            return catalog && catalog.TryDescribe(title, out var words) && words.IsGift;
        }

        /// <summary>True for a lifetime ladder title, false for a match title (the row's kind word).</summary>
        public static bool IsLifetime(TitleRef title)
        {
            var catalog = TitleCatalogSO.Load();
            return catalog && catalog.TryDescribe(title, out var words) && words.IsLadder;
        }

        /// <summary>
        /// The theme a title gives the card: its family, as ProfileDisplay.Theme keeps it (the family's name in lower
        /// case). Empty when the title is unknown.
        /// </summary>
        public static string ThemeOf(string key)
        {
            var catalog = TitleCatalogSO.Load();
            if (!catalog || !TryEarned(key, out var title) || !catalog.TryDescribe(title, out var words)) return string.Empty;
            return words.Family.ToString().ToLowerInvariant();
        }

        /// <summary>The theme's family name as the catalogue words it ("Combat" family's own name); empty for none.</summary>
        public static string ThemeName(string theme)
        {
            var catalog = TitleCatalogSO.Load();
            return catalog && !string.IsNullOrEmpty(theme) && Enum.TryParse(theme, true, out TitleFamily family)
                ? catalog.FamilyName(family)
                : string.Empty;
        }

        /// <summary>The favourite pilot's name (the crew the favourite-pilot picker lists); empty for none.</summary>
        public static string PilotName(string pilotKey) =>
            !string.IsNullOrEmpty(pilotKey) && PilotLoadoutStore.TryGetPilot(pilotKey, out var pilot) && pilot != null
                ? pilot.DisplayName()
                : string.Empty;

        /// <summary>The vessel's name as the Hangar's roster gives it; empty when the roster does not list it.</summary>
        public static string VesselName(SO_VesselList roster, VesselClassType vessel)
        {
            if (roster == null || roster.VesselList == null) return string.Empty;
            foreach (var v in roster.VesselList)
                if (v && v.Class == vessel) return v.Name;
            return string.Empty;
        }

        /// <summary>The card picks on the profile now.</summary>
        public static ProfileDisplay Saved()
        {
            var profile = PlayerDataService.Instance ? PlayerDataService.Instance.CurrentProfile : null;
            return profile?.Identity.Display ?? new ProfileDisplay();
        }

        /// <summary>Loads the saved picks into <paramref name="draft"/>.</summary>
        public static void LoadInto(ProfileCardDraft draft)
        {
            var d = Saved();
            draft.Load(d.Banner, d.Badges, d.Theme, d.Trackers);
        }

        /// <summary>The draft as the profile's picks.</summary>
        public static ProfileDisplay ToDisplay(ProfileCardDraft draft) => new()
        {
            Banner = draft.Banner,
            Badges = new List<string>(draft.Badges),
            Theme = draft.Theme,
            Trackers = new List<string>(draft.Trackers),
        };

        /// <summary>The local player's card as the draft would make it (the page previews before SAVE).</summary>
        public static TitleCardData Card(ProfileCardDraft draft) => TitleCardData.ForLocalPlayer(ToDisplay(draft));

        /// <summary>Writes the draft to the profile. False when there is no profile service to write to.</summary>
        public static bool Save(ProfileCardDraft draft)
        {
            var service = PlayerDataService.Instance;
            if (!service) return false;
            service.SetTitleDisplay(ToDisplay(draft));
            return true;
        }

        /// <summary>The earned title with <paramref name="key"/>, at its best rarity; false when not earned.</summary>
        public static bool TryEarned(string key, out TitleRef title)
        {
            foreach (var t in Earned())
                if (t.Key == key) { title = t; return true; }
            title = default;
            return false;
        }

        /// <summary>
        /// The list's order: rarest first (Legendary to Common), then by the order the foundation gives (its catalogue
        /// order). Stable, so the list does not jump between refreshes.
        /// </summary>
        public static List<TitleRef> ByRarity(IReadOnlyList<TitleRef> earned)
        {
            var list = new List<TitleRef>(earned ?? Array.Empty<TitleRef>());
            var index = new Dictionary<string, int>();
            for (int i = 0; i < list.Count; i++) index[list[i].Key ?? string.Empty] = i;
            list.Sort((a, b) =>
            {
                int r = ((int)b.Rarity).CompareTo((int)a.Rarity);
                return r != 0 ? r : index[a.Key ?? string.Empty].CompareTo(index[b.Key ?? string.Empty]);
            });
            return list;
        }
    }
}
