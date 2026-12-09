using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Profile's Record tab as Rev 186 Profile draws it (Docs/UI/specs/titles-rev186-seen.md, 4a; Shombith,
    /// 2026-12-09: the old record panels move to a Stats tab): the player's own title card on the left - the same card
    /// Friends, the faction and the match intro see - and beside it the record (six numbers), the title streak, the three
    /// ladders closest to their next step and how many titles are held at each rarity. CUSTOMIZE THE CARD opens the
    /// Customize tab.
    ///
    /// <para>Shown and hidden by <see cref="ProfileColorSetsPanel"/>; it repaints on <see cref="TitleDataService.Changed"/>
    /// while shown. Every word is an authored field or the title catalog's; an empty field shows nothing.</para>
    /// </summary>
    public class ProfileTitlesPanel : MonoBehaviour
    {
        [Serializable]
        public struct LadderRow
        {
            public CanvasGroup group;
            public TitleBadgeView badge;
            [Tooltip("The next step: nextTemplate filled with {title} and {at}.")]
            public TMP_Text next;
            [Tooltip("The bar's fill: its anchorMax.x is the share of the next step reached.")]
            public RectTransform fill;
            [Tooltip("The count now.")]
            public TMP_Text current;
        }

        [Header("Page")]
        [SerializeField] CanvasGroup group;
        [SerializeField] TitleCardView card;
        [Tooltip("CUSTOMIZE THE CARD: opens the Customize tab.")]
        [SerializeField] Button customiseButton;
        [SerializeField] ProfileColorSetsPanel tabs;

        [Header("Record: Matches, Hours flown, Sessions, Titles earned, Titles held, Best rarity")]
        [SerializeField] TMP_Text matchesValue;
        [SerializeField] TMP_Text hoursValue;
        [SerializeField] TMP_Text sessionsValue;
        [SerializeField] TMP_Text earnedValue;
        [SerializeField] TMP_Text heldValue;
        [SerializeField] TMP_Text bestValue;
        [Tooltip("Hours flown. {h} and {m} are filled in.")]
        [SerializeField] string hoursTemplate = "{h} h {m} m";

        [Header("Streak")]
        [SerializeField] TMP_Text streakText;
        [Tooltip("The same match title in a row. {title}, {count} and {need} (the run that pays) are filled in.")]
        [SerializeField] string streakTemplate = "{title} streak: {count} of {need}";
        [Tooltip("Shown while no run is going.")]
        [SerializeField] string noStreakLine = "No title streak yet. Earn the same title in matches running.";
        [Tooltip("The run that pays the streak reward (the foundation's Unbroken rule).")]
        [SerializeField, Min(1)] int streakNeed = 10;

        [Header("Ladders closest to their next step")]
        [SerializeField] LadderRow[] ladders = new LadderRow[3];
        [SerializeField] string nextTemplate = "{title} at {at}";
        [Tooltip("Shown while no ladder has a step left.")]
        [SerializeField] TMP_Text laddersEmpty;

        [Header("Titles by rarity: Common, Rare, Epic, Legendary")]
        [SerializeField] TMP_Text[] rarityCounts = new TMP_Text[4];

        bool _shown;

        void Awake()
        {
            if (customiseButton) customiseButton.onClick.AddListener(() => { if (tabs) tabs.ShowCustomise(); });
            SetShown(false);
        }

        void OnEnable() => TitleDataService.Changed += OnChanged;
        void OnDisable() => TitleDataService.Changed -= OnChanged;

        void OnChanged()
        {
            if (_shown) Refresh();
        }

        public void SetShown(bool shown)
        {
            _shown = shown;
            KitVisibility.SetShown(group, shown);
            if (shown) Refresh();
        }

        public void Refresh()
        {
            var catalog = TitleCatalogSO.Load();
            var profile = PlayerDataService.Instance ? PlayerDataService.Instance.CurrentProfile : null;
            var hangar = UGSDataService.Instance != null && UGSDataService.Instance.Hangar.IsLoaded
                ? UGSDataService.Instance.Hangar.Data : null;
            var titles = TitleDataService.Current;
            var earned = TitleDataService.Earned;

            if (card) card.Show(TitleCardData.ForLocalPlayer());

            var life = profile?.Lifecycle;
            Set(matchesValue, (life?.GamesCompleted ?? 0).ToString("N0"));
            Set(sessionsValue, (life?.SessionCount ?? 0).ToString("N0"));
            float seconds = life?.TotalFlightTimeSeconds ?? 0f;
            int minutes = Mathf.FloorToInt(seconds / 60f);
            Set(hoursValue, TemplateText.Fill(hoursTemplate, "h", (minutes / 60).ToString("N0"), "m", (minutes % 60).ToString()));
            Set(earnedValue, TimesEarned(titles).ToString("N0"));
            var counts = RarityCounts(earned);
            Set(heldValue, (counts[0] + counts[1] + counts[2] + counts[3]).ToString("N0"));
            int best = BestRarity(counts);
            Set(bestValue, best < 0 || !catalog ? string.Empty : catalog.RarityName((TitleRarity)best));
            for (int i = 0; i < rarityCounts.Length && i < counts.Length; i++) Set(rarityCounts[i], counts[i].ToString("N0"));

            if (streakText)
            {
                bool run = titles != null && !string.IsNullOrEmpty(titles.runKey) && titles.runLength > 0 && catalog;
                streakText.text = run
                    ? TemplateText.Fill(streakTemplate, "title", catalog.Describe(new TitleRef(titles.runKey, TitleRarity.Common)).Name,
                                        "count", titles.runLength.ToString(), "need", streakNeed.ToString())
                    : noStreakLine;
            }

            var closest = catalog ? Closest(catalog.Ladders, l => TitleProgress.LadderValue(l, null, hangar, profile, titles), ladders.Length)
                                  : new List<LadderStep>();
            for (int i = 0; i < ladders.Length; i++)
            {
                var row = ladders[i];
                bool has = i < closest.Count;
                KitVisibility.SetShown(row.group, has);
                if (!has) continue;
                var step = closest[i];
                if (row.badge) row.badge.Show(new TitleRef(TitleCatalogSO.LadderKey(step.Ladder), step.Step.Rarity));
                Set(row.next, TemplateText.Fill(nextTemplate, "title", step.Step.Name, "at", step.Step.At.ToString("N0")));
                Set(row.current, step.Value.ToString("N0"));
                if (row.fill)
                {
                    var max = row.fill.anchorMax;
                    max.x = step.Share;
                    row.fill.anchorMax = max;
                }
            }
            if (laddersEmpty) laddersEmpty.gameObject.SetActive(closest.Count == 0);
        }

        static void Set(TMP_Text text, string value)
        {
            if (text) text.text = value ?? string.Empty;
        }

        // ---------------- pure, tested ----------------

        /// <summary>A ladder's next step and how far toward it the player is.</summary>
        public readonly struct LadderStep
        {
            public readonly LadderDef Ladder;
            public readonly LadderStepDef Step;
            public readonly long Value;
            /// <summary>0..1 of the next step reached.</summary>
            public readonly float Share;

            public LadderStep(LadderDef ladder, LadderStepDef step, long value)
            {
                Ladder = ladder;
                Step = step;
                Value = value;
                Share = step == null || step.At <= 0 ? 0f : Mathf.Clamp01((float)value / step.At);
            }
        }

        /// <summary>The next step of each whole-account ladder (per-vessel ladders left out), the nearest first, at most
        /// <paramref name="count"/>; a ladder with every step reached is left out.</summary>
        public static List<LadderStep> Closest(IReadOnlyList<LadderDef> ladders, Func<LadderDef, long> value, int count)
        {
            var steps = new List<LadderStep>();
            if (ladders == null) return steps;
            foreach (var ladder in ladders)
            {
                if (ladder == null || ladder.PerVessel || ladder.Steps == null) continue;
                long v = value(ladder);
                LadderStepDef next = null;
                foreach (var step in ladder.Steps)
                    if (step != null && step.At > v && (next == null || step.At < next.At)) next = step;
                if (next != null) steps.Add(new LadderStep(ladder, next, v));
            }
            steps.Sort((a, b) => b.Share.CompareTo(a.Share));
            if (steps.Count > count) steps.RemoveRange(count, steps.Count - count);
            return steps;
        }

        /// <summary>Titles held at each rarity, Common to Legendary.</summary>
        public static int[] RarityCounts(IReadOnlyList<TitleRef> earned)
        {
            var counts = new int[4];
            if (earned == null) return counts;
            foreach (var t in earned)
                if (!t.IsEmpty) counts[Mathf.Clamp((int)t.Rarity, 0, 3)]++;
            return counts;
        }

        /// <summary>The highest rarity held, or -1 for none.</summary>
        public static int BestRarity(int[] counts)
        {
            for (int i = counts.Length - 1; i >= 0; i--)
                if (counts[i] > 0) return i;
            return -1;
        }

        /// <summary>Every match title earned, counted each time (TITLE_DATA's counts).</summary>
        public static int TimesEarned(TitleData titles)
        {
            int sum = 0;
            if (titles?.titles == null) return sum;
            foreach (var t in titles.titles)
                if (t != null) sum += Math.Max(0, t.count);
            return sum;
        }
    }
}
