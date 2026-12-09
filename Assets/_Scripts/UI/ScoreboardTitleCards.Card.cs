using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Titles;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.UI
{
    // The card, the reason and the count of one column, from the titles foundation (Docs/Titles/UNITY_API.md): the
    // pilot's own card (their published banner, badges and theme, or a plain one), its banner turned to this match's
    // title, its trackers this match's numbers.
    public partial class ScoreboardTitleCards
    {
        [Header("Trackers")]
        [Tooltip("The label over the score tracker (the score as the mode's rule wrote it).")]
        [SerializeField] private string scoreTrackerLabel = "Score";

        void BindCard(RectTransform host, in MatchTitleAward award, ScoreResult r, bool isYou)
        {
            if (!host) return;
            if (!host.TryGetComponent(out TitleCardView view)) view = host.gameObject.AddComponent<TitleCardView>();

            var player = FindPlayer(r.Name);
            var card = player != null && player.TryGetTitleCard(out var published)
                ? published
                : TitleCardData.Plain(r.Name, r.Domain, FlownHull(player), award.IsAI, isYou);
            card.Banner = award.Title;
            card.Trackers = Trackers(r, scoreTrackerLabel);
            card.IsYou = isYou;
            card.IsAI = award.IsAI;
            view.Show(card);
        }

        Player FindPlayer(string pilotName)
        {
            if (_players == null) return null;
            foreach (var ip in _players)
                if (ip is Player p && p && p.Name == pilotName) return p;
            return null;
        }

        static VesselClassType FlownHull(Player player)
        {
            if (!player || !player.Vessel.IsAlive() || !player.Vessel.VesselStatus.IsAlive()) return VesselClassType.Any;
            return player.Vessel.VesselStatus.VesselType;
        }

        /// <summary>
        /// This match's numbers as the card's trackers: the score as the rule wrote it, then the rule's secondary line
        /// split into its number and its words ("14 Crystals" is 14 under "Crystals"). At most
        /// <see cref="TitleCardData.MaxTrackers"/>; a line with no number is left off.
        /// </summary>
        public static TitleTracker[] Trackers(ScoreResult r, string scoreLabel)
        {
            var list = new List<TitleTracker>(TitleCardData.MaxTrackers);
            if (!string.IsNullOrEmpty(r.ScoreText)) list.Add(new TitleTracker(scoreLabel, r.ScoreText));
            if (!string.IsNullOrEmpty(r.Secondary))
                foreach (var line in r.Secondary.Split('\n'))
                {
                    if (list.Count >= TitleCardData.MaxTrackers) break;
                    if (TrySplitCount(line, out var value, out var label)) list.Add(new TitleTracker(label, value));
                }
            return list.ToArray();
        }

        /// <summary>"14 Crystals" is "14" and "Crystals"; false when the line does not start with a number.</summary>
        public static bool TrySplitCount(string line, out string value, out string label)
        {
            value = label = null;
            if (string.IsNullOrWhiteSpace(line)) return false;
            line = line.Trim();
            int space = line.IndexOf(' ');
            if (space <= 0) return false;
            string head = line.Substring(0, space);
            if (!double.TryParse(head.Replace(",", ""), NumberStyles.Float, CultureInfo.InvariantCulture, out _)) return false;
            value = head;
            label = line.Substring(space + 1).Trim();
            return label.Length > 0;
        }

        string ReasonLine(in MatchTitleAward award)
        {
            var catalog = TitleCatalogSO.Load();
            if (!catalog || !catalog.TryGetMatchTitle(award.Title.Key, out var def) || string.IsNullOrEmpty(def.Reason))
                return string.Empty;
            return TemplateText.Fill(def.Reason, "value", FormatValue(def.Stat, award.Value));
        }

        /// <summary>A title's measured value in full: seconds to one place, counts as whole numbers with separators.</summary>
        public static string FormatValue(TitleStat stat, float value) => stat switch
        {
            TitleStat.LongestDrift or TitleStat.LongestBoost or TitleStat.AbilityTime =>
                value.ToString("0.#", CultureInfo.InvariantCulture),
            _ => Mathf.RoundToInt(value).ToString("N0", CultureInfo.InvariantCulture),
        };

        /// <summary>The local pilot's count ("12th time: Rare", "First time"); empty for anyone whose count is unknown.</summary>
        string CountLine(in MatchTitleAward award)
        {
            if (award.TimesEarned <= 0) return string.Empty;
            if (award.TimesEarned == 1) return firstTimeLine;
            return TemplateText.Fill(countLine, "ordinal", Ordinal(award.TimesEarned, ordinalEndings),
                                     "rarity", RarityName(award.Title.Rarity));
        }
    }
}
