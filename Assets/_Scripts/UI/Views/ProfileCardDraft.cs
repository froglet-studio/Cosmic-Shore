using System;
using System.Collections.Generic;

namespace CosmicShore.UI
{
    /// <summary>
    /// The player's card picks while the Profile's CUSTOMIZE tab edits them (Frogma Rev 186 Custom, Docs/MENU_REDESIGN_B.md
    /// §268.11): the banner title, the badges, the theme and the three trackers, each a title key from the Title Codex. The
    /// page edits this draft, the card previews it, SAVE writes it to the profile and RESET puts the saved picks back.
    ///
    /// <para>One list does every pick: the slot the player pressed is the list's <see cref="Slot"/>, and pressing a title
    /// sets the banner or the theme, or adds a badge or a tracker (pressing one already there takes it off; a full row
    /// drops its oldest). Plain C# with string keys, so the rules are tested without the title data.</para>
    /// </summary>
    public sealed class ProfileCardDraft
    {
        /// <summary>The card's slots, in the page's order. Values are serialized by the page: keep them.</summary>
        public enum Slot
        {
            Banner = 0,
            Badges = 1,
            Theme = 2,
            Pilot = 3,
            Trackers = 4,
        }

        /// <summary>How many badges the card shows (card A: down its right edge).</summary>
        public const int MaxBadges = 3;

        /// <summary>How many trackers the card shows (card A: three numbers at its foot).</summary>
        public const int MaxTrackers = 3;

        string _banner = string.Empty, _theme = string.Empty;
        readonly List<string> _badges = new(), _trackers = new();
        string _savedBanner = string.Empty, _savedTheme = string.Empty;
        readonly List<string> _savedBadges = new(), _savedTrackers = new();

        public string Banner => _banner;
        public string Theme => _theme;
        public IReadOnlyList<string> Badges => _badges;
        public IReadOnlyList<string> Trackers => _trackers;

        /// <summary>True when the draft differs from the picks last loaded or saved.</summary>
        public bool IsDirty =>
            _banner != _savedBanner || _theme != _savedTheme || !Same(_badges, _savedBadges) || !Same(_trackers, _savedTrackers);

        /// <summary>Starts from the saved picks (the profile's), which <see cref="Reset"/> returns to.</summary>
        public void Load(string banner, IEnumerable<string> badges, string theme, IEnumerable<string> trackers)
        {
            _savedBanner = banner ?? string.Empty;
            _savedTheme = theme ?? string.Empty;
            Fill(_savedBadges, badges, MaxBadges);
            Fill(_savedTrackers, trackers, MaxTrackers);
            Reset();
        }

        /// <summary>Puts the saved picks back.</summary>
        public void Reset()
        {
            _banner = _savedBanner;
            _theme = _savedTheme;
            Fill(_badges, _savedBadges, MaxBadges);
            Fill(_trackers, _savedTrackers, MaxTrackers);
        }

        /// <summary>The draft is now what is saved (after a successful SAVE).</summary>
        public void MarkSaved()
        {
            _savedBanner = _banner;
            _savedTheme = _theme;
            Fill(_savedBadges, _badges, MaxBadges);
            Fill(_savedTrackers, _trackers, MaxTrackers);
        }

        /// <summary>
        /// The player pressed the title <paramref name="key"/> while <paramref name="slot"/> was open. True when the
        /// draft changed. The pilot slot takes no title.
        /// </summary>
        public bool Pick(Slot slot, string key)
        {
            if (string.IsNullOrEmpty(key)) return false;
            switch (slot)
            {
                case Slot.Banner:
                    if (_banner == key) return false;
                    _banner = key;
                    return true;
                case Slot.Theme:
                    if (_theme == key) return false;
                    _theme = key;
                    return true;
                case Slot.Badges:
                    return Toggle(_badges, key, MaxBadges);
                case Slot.Trackers:
                    return Toggle(_trackers, key, MaxTrackers);
                default:
                    return false;
            }
        }

        /// <summary>Whether <paramref name="key"/> is on the card in <paramref name="slot"/> (the list marks it).</summary>
        public bool Uses(Slot slot, string key) => slot switch
        {
            Slot.Banner => !string.IsNullOrEmpty(key) && _banner == key,
            Slot.Theme => !string.IsNullOrEmpty(key) && _theme == key,
            Slot.Badges => _badges.Contains(key),
            Slot.Trackers => _trackers.Contains(key),
            _ => false,
        };

        /// <summary>Whether a slot takes its pick from the titles list (the pilot slot opens the pilot picker).</summary>
        public static bool PicksTitles(Slot slot) => slot != Slot.Pilot;

        static bool Toggle(List<string> list, string key, int max)
        {
            if (list.Remove(key)) return true;
            if (list.Count >= max) list.RemoveAt(0);
            list.Add(key);
            return true;
        }

        static void Fill(List<string> into, IEnumerable<string> from, int max)
        {
            var copy = from != null ? new List<string>(from) : new List<string>();
            into.Clear();
            foreach (var k in copy)
            {
                if (into.Count >= max) break;
                if (!string.IsNullOrEmpty(k) && !into.Contains(k)) into.Add(k);
            }
        }

        static bool Same(List<string> a, List<string> b)
        {
            if (a.Count != b.Count) return false;
            for (int i = 0; i < a.Count; i++)
                if (!string.Equals(a[i], b[i], StringComparison.Ordinal)) return false;
            return true;
        }
    }
}
