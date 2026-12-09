using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Titles;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The title scoreboard (Rev 186 "Score", Docs/MENU_REDESIGN_B.md 268.11; spec Docs/UI/specs/r186-title-scoreboard.md):
    /// every pilot's title card in finishing order, the winner's bigger, each turned to the title the pilot earned this
    /// match (<see cref="MatchTitles"/>), with the place and score above and what earned it under it. Shown in place of
    /// the ladder and the versus layout whenever the match decided titles (arcade and arena); every other match keeps
    /// them.
    ///
    /// <para><see cref="Scoreboard"/> calls <see cref="Show"/> once it has drawn its results. Titles decided after that
    /// (<see cref="MatchTitles.Decided"/> on a guest whose report lands late) redraw the row while the board is up.</para>
    /// </summary>
    public partial class ScoreboardTitleCards : MonoBehaviour
    {
        [Header("Parts")]
        [Tooltip("This layer; shown while titles are drawn.")]
        [SerializeField] private CanvasGroup group;
        [Tooltip("Hidden while the cards show: the ladder's list, the versus layout, the stats row.")]
        [SerializeField] private CanvasGroup[] hiddenWhileShown = Array.Empty<CanvasGroup>();
        [Tooltip("Moved down by lowerBy while the cards show (the buttons), so the cards get the board's height; put back on hide.")]
        [SerializeField] private RectTransform[] lowerWhileShown = Array.Empty<RectTransform>();
        [Tooltip("Units the lowerWhileShown objects move down while the cards show.")]
        [SerializeField, Min(0f)] private float lowerBy = 190f;
        [Tooltip("The row the columns are spawned into (no layout group: this view places them).")]
        [SerializeField] private RectTransform row;
        [Tooltip("One pilot's column.")]
        [SerializeField] private ScoreboardTitleColumn columnPrefab;

        [Header("Layout")]
        [Tooltip("The winner's card width over everyone else's (the board's 400 over 340).")]
        [SerializeField, Min(1f)] private float winnerScale = 1.18f;
        [Tooltip("Card height over width (the board's 1.62).")]
        [SerializeField, Min(0.5f)] private float cardAspect = 1.62f;
        [Tooltip("Units between two columns.")]
        [SerializeField, Min(0f)] private float columnGap = 36f;
        [Tooltip("The widest an ordinary card gets, in units (the board's 340), however few pilots there are.")]
        [SerializeField, Min(40f)] private float maxCardWidth = 340f;

        [Header("Flip")]
        [Tooltip("Seconds before the winner's card turns (the board's .8 s plus one step).")]
        [SerializeField, Min(0f)] private float firstFlipDelay = 1.05f;
        [Tooltip("Seconds between one card's turn and the next, in finishing order.")]
        [SerializeField, Min(0f)] private float flipStep = 0.25f;

        [Header("Words")]
        [Tooltip("The places, first to ninth. A place past the list shows its number with the last suffix rule.")]
        [SerializeField] private string[] places = { "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th" };
        [Tooltip("Ordinal endings for the count line: [0] th, [1] st, [2] nd, [3] rd (English rules: 11-13 take [0]).")]
        [SerializeField] private string[] ordinalEndings = { "th", "st", "nd", "rd" };
        [Tooltip("Under the reason, the first time a pilot earns the title.")]
        [SerializeField] private string firstTimeLine = "First time";
        [Tooltip("Under the reason after that; {ordinal} and {rarity} are filled in.")]
        [SerializeField] private string countLine = "{ordinal} time: {rarity}";
        [Tooltip("The rarity names, Common to Legendary, for {rarity}.")]
        [SerializeField] private string[] rarityNames = { "Common", "Rare", "Epic", "Legendary" };

        readonly List<ScoreboardTitleColumn> _columns = new();
        List<ScoreResult> _results;
        Func<Domains, Color> _teamColor;
        IReadOnlyList<IPlayer> _players;
        string _localName;
        bool _listening;

        /// <summary>True while the cards are drawn in place of the ladder.</summary>
        public bool IsShown { get; private set; }

        /// <summary>
        /// Draws the title cards for <paramref name="results"/> when this match decided titles for its pilots, and hides
        /// the ladder, the versus layout and the stats; otherwise hides itself and leaves them as they are. Keeps
        /// listening for titles decided later until <see cref="Hide"/>.
        /// </summary>
        public bool Show(List<ScoreResult> results, Func<Domains, Color> teamColor, IReadOnlyList<IPlayer> players, string localName)
        {
            _results = results;
            _teamColor = teamColor;
            _players = players;
            _localName = localName;
            if (!_listening)
            {
                MatchTitles.Decided += OnDecided;
                _listening = true;
            }
            return Draw(MatchTitles.Last);
        }

        /// <summary>Clears the cards, gives the screen back to the ladder and stops listening.</summary>
        public void Hide()
        {
            if (_listening)
            {
                MatchTitles.Decided -= OnDecided;
                _listening = false;
            }
            Clear();
            SetShown(false);
        }

        void OnDisable() => Hide();

        void OnDecided(IReadOnlyList<MatchTitleAward> awards) => Draw(awards);

        bool Draw(IReadOnlyList<MatchTitleAward> awards)
        {
            Clear();
            var matched = Match(_results, awards);
            bool shown = matched != null && row && columnPrefab;
            SetShown(shown);
            if (!shown) return false;

            float baseWidth = BaseCardWidth(_results.Count, row.rect.width, row.rect.height, winnerScale, cardAspect, columnGap,
                                            maxCardWidth, columnPrefab.HeadHeight + columnPrefab.FootHeight + 2f * columnPrefab.Gap);
            float total = RowWidth(_results.Count, baseWidth, winnerScale, columnGap);
            float x = (row.rect.width - total) * 0.5f;
            float baseline = row.rect.height - columnPrefab.FootHeight - columnPrefab.Gap;

            for (int i = 0; i < _results.Count; i++)
            {
                var r = _results[i];
                var award = matched[i];
                bool winner = i == 0;
                float w = winner ? baseWidth * winnerScale : baseWidth;

                var column = Instantiate(columnPrefab, row);
                column.Place(x, baseline, w, w * cardAspect);
                column.Bind(Place(r.Rank > 0 ? r.Rank : i + 1), _teamColor?.Invoke(r.Domain) ?? Color.white, r.ScoreText, winner,
                            ReasonLine(award), CountLine(award));
                BindCard(column.CardHost, award, r, r.Name == _localName);
                column.Flip(firstFlipDelay + i * flipStep);
                _columns.Add(column);
                x += w + columnGap;
            }
            return true;
        }

        void SetShown(bool shown)
        {
            if (shown != IsShown)
                foreach (var rt in lowerWhileShown)
                    if (rt) rt.anchoredPosition += new Vector2(0f, shown ? -lowerBy : lowerBy);
            IsShown = shown;
            KitVisibility.SetShown(group, shown);
            foreach (var other in hiddenWhileShown)
                if (other) KitVisibility.SetShown(other, !shown);
        }

        void Clear()
        {
            foreach (var c in _columns)
                if (c) Destroy(c.gameObject);
            _columns.Clear();
        }

        /// <summary>
        /// Each result's award, by pilot name, in the results' order; null when there are no results, no awards, or any
        /// pilot on the board has none (the awards are another match's, or this match decided none).
        /// </summary>
        public static MatchTitleAward[] Match(IReadOnlyList<ScoreResult> results, IReadOnlyList<MatchTitleAward> awards)
        {
            if (results is not { Count: > 0 } || awards is not { Count: > 0 }) return null;
            var matched = new MatchTitleAward[results.Count];
            for (int i = 0; i < results.Count; i++)
            {
                int found = -1;
                for (int a = 0; a < awards.Count; a++)
                    if (awards[a].PlayerName == results[i].Name) { found = a; break; }
                if (found < 0) return null;
                matched[i] = awards[found];
            }
            return matched;
        }

        /// <summary>
        /// The ordinary card's width so that <paramref name="count"/> cards (the first <paramref name="winnerScale"/>
        /// wider) and their gaps fit <paramref name="rowWidth"/>, the winner's card and its lines fit
        /// <paramref name="rowHeight"/>, and no card is wider than <paramref name="maxWidth"/>.
        /// </summary>
        public static float BaseCardWidth(int count, float rowWidth, float rowHeight, float winnerScale, float aspect,
                                          float gap, float maxWidth, float lines)
        {
            if (count <= 0) return 0f;
            float byWidth = (rowWidth - (count - 1) * gap) / (count - 1 + winnerScale);
            float byHeight = (rowHeight - lines) / (winnerScale * aspect);
            return Mathf.Max(0f, Mathf.Min(maxWidth, Mathf.Min(byWidth, byHeight)));
        }

        /// <summary>The width the whole row takes with <paramref name="count"/> cards.</summary>
        public static float RowWidth(int count, float baseWidth, float winnerScale, float gap) =>
            count <= 0 ? 0f : baseWidth * (count - 1 + winnerScale) + (count - 1) * gap;

        string Place(int rank) =>
            rank >= 1 && rank <= places.Length ? places[rank - 1] : Ordinal(rank, ordinalEndings);

        /// <summary><paramref name="n"/> with its English ordinal ending from <paramref name="endings"/> (th, st, nd, rd).</summary>
        public static string Ordinal(int n, string[] endings)
        {
            if (endings is not { Length: 4 }) return n.ToString();
            int tens = n % 100, ones = n % 10;
            int pick = tens is >= 11 and <= 13 ? 0 : ones is >= 1 and <= 3 ? ones : 0;
            return n + endings[pick];
        }

        string RarityName(TitleRarity rarity)
        {
            int i = (int)rarity;
            return rarityNames != null && i >= 0 && i < rarityNames.Length ? rarityNames[i] : string.Empty;
        }
    }
}
