using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The match intro's line-up (Frogma Rev 186 "Match intro", Docs/MENU_REDESIGN_B.md section 268.11): every pilot's
    /// title card, team by team, Jade first, each rising in turn and the line holding, over a darkened frame with the
    /// match's context line, the heading and each team's name over its cards. Built at runtime under the intro
    /// overlay's canvas (the same way <see cref="IntroCameraOverlay"/> is), drawn by
    /// <see cref="PreGameCinematicController"/> each frame through <see cref="Draw"/>.
    ///
    /// <para>The cards are the shared <see cref="TitleCardView"/> (the titles thread's card A on the Depth ground);
    /// this class only places them and moves them. Every word comes from <see cref="MatchIntroLineupSO"/>.</para>
    /// </summary>
    public sealed class MatchIntroLineup : MonoBehaviour
    {
        // As authored (Photic); every use reads the worn colour set's value (ColorTrace.Retrace). The intro overlay's
        // bar colour, so the backdrop is the letterbox's own dark.
        static readonly Color BackdropColour = new(0f, 0.008f, 0.059f, 1f);
        static readonly Color LabelColour = new(0.863f, 0.878f, 0.98f, 1f);

        const float ReferenceWidth = 1920f;
        const float ContextTop = 54f, HeadingTop = 76f, TeamLabelTop = 168f, TeamRuleOffset = 26f;

        MatchIntroLineupSO _style;
        CanvasGroup _group;
        Image _backdrop;
        TextMeshProUGUI _context, _heading;
        readonly List<Card> _cards = new();
        readonly List<TeamMark> _teams = new();

        sealed class Card
        {
            public RectTransform Rect;
            public CanvasGroup Group;
            public TitleCardView View;
            public float Y;
        }

        sealed class TeamMark
        {
            public RectTransform Root;
            public TextMeshProUGUI Label;
            public Image Rule;
            public CanvasGroup Group;
            public int FirstCard;
        }

        /// <summary>The number of cards the last <see cref="Show"/> laid out.</summary>
        public int CardCount { get; private set; }

        public static MatchIntroLineup Create(Transform parent, int siblingIndex, MatchIntroLineupSO style,
                                              TMP_FontAsset captionFont, TMP_FontAsset detailFont)
        {
            var go = new GameObject("MatchIntroLineup", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            if (siblingIndex >= 0) go.transform.SetSiblingIndex(siblingIndex);
            Stretch((RectTransform)go.transform);
            var lineup = go.AddComponent<MatchIntroLineup>();
            lineup.Build(style, captionFont, detailFont);
            return lineup;
        }

        void Build(MatchIntroLineupSO style, TMP_FontAsset captionFont, TMP_FontAsset detailFont)
        {
            _style = style;
            _group = gameObject.AddComponent<CanvasGroup>();
            _group.interactable = false;
            _group.blocksRaycasts = false;

            var heading = style.HeadingFont ? style.HeadingFont : captionFont ? captionFont : TMP_Settings.defaultFontAsset;
            var label = style.LabelFont ? style.LabelFont : detailFont ? detailFont : heading;

            _backdrop = MakeImage(transform, "Backdrop", Color.clear);
            Stretch(_backdrop.rectTransform);

            _context = MakeText(transform, "Context", label, style.LabelFontSize, FontStyles.UpperCase,
                                ColorTrace.Retrace(ColorTrace.Ui, LabelColour));
            _context.characterSpacing = 14f;
            PlaceTopLeft(_context.rectTransform, style.Margin, ContextTop, ReferenceWidth - 2f * style.Margin, 20f);

            _heading = MakeText(transform, "Heading", heading, style.HeadingFontSize, FontStyles.Normal, Color.white);
            PlaceTopLeft(_heading.rectTransform, style.Margin, HeadingTop, ReferenceWidth - 2f * style.Margin, style.HeadingFontSize + 8f);
        }

        /// <summary>
        /// Lays out one card per pilot, team by team (<see cref="MatchIntroLineupLayout.Order"/>), and fills the words.
        /// <paramref name="teamColour"/> gives each team's name and rule its domain colour from the worn colour set.
        /// Nothing shows until <see cref="Draw"/>.
        /// </summary>
        public void Show(IReadOnlyList<TitleCardData> pilots, string gameTitle, Func<Domains, Color> teamColour)
        {
            Clear();
            int n = pilots?.Count ?? 0;
            CardCount = n;
            if (n == 0) return;

            var teams = new List<Domains>(n);
            int local = -1;
            for (int i = 0; i < n; i++)
            {
                teams.Add(pilots[i].Domain);
                if (pilots[i].IsYou && local < 0) local = i;
            }
            var seats = MatchIntroLineupLayout.Order(teams, local);
            var size = _style.CardSize;
            var row = MatchIntroLineupLayout.Fit(seats, ReferenceWidth - 2f * _style.Margin, size.x, size.y,
                                                 _style.CardGap, _style.TeamGap);
            // the row is centred on the frame, whatever its aspect: x from the frame's centre line
            float left = -row.Width * 0.5f;

            for (int i = 0; i < seats.Count; i++)
            {
                var card = CardAt(i);
                card.Rect.gameObject.SetActive(true);
                card.Y = _style.RowTop;
                PlaceTopCentre(card.Rect, left + row.CardX[i], card.Y, row.CardWidth, row.CardHeight);
                card.View.Show(pilots[seats[i].Index]);
            }

            for (int t = 0; t < row.Teams.Count; t++)
            {
                var run = row.Teams[t];
                var mark = TeamAt(t);
                mark.Root.gameObject.SetActive(true);
                mark.FirstCard = run.First;
                PlaceTopCentre(mark.Root, left + run.X, TeamLabelTop, run.Width, TeamRuleOffset + 2f);
                var colour = teamColour != null ? teamColour(run.Team) : Color.white;
                SetText(mark.Label, _style.TeamName(run.Team));
                mark.Label.color = colour;
                mark.Rule.color = colour;
            }

            SetText(_context, TemplateText.Fill(_style.ContextTemplate,
                                                "game", gameTitle ?? string.Empty,
                                                "teams", Join(row, r => _style.TeamName(r.Team)),
                                                "sizes", Join(row, r => r.Count.ToString())));
            SetText(_heading, _style.Heading);
        }

        string Join(MatchIntroLineupLayout.Row row, Func<MatchIntroLineupLayout.TeamRun, string> word)
        {
            var parts = new string[row.Teams.Count];
            for (int i = 0; i < parts.Length; i++) parts[i] = word(row.Teams[i]);
            return string.Join(_style.VersusSeparator ?? string.Empty, parts);
        }

        /// <summary>
        /// The line-up at time <paramref name="t"/> since it began, faded by <paramref name="alpha"/> (the hand-off to
        /// the vessel fades it out). Cards rise one beat apart; a team's name arrives with its first card.
        /// </summary>
        public void Draw(float t, float alpha)
        {
            _group.alpha = Mathf.Clamp01(alpha);
            var dark = ColorTrace.Retrace(ColorTrace.Ui, BackdropColour);
            dark.a = _style.Backdrop;
            _backdrop.color = dark;

            for (int i = 0; i < CardCount; i++)
            {
                var card = _cards[i];
                float u = MatchIntroLineupLayout.Rise(i, t, _style.Stagger, _style.Rise);
                card.Group.alpha = u;
                // rises INTO place: starts RiseDistance below its seat
                card.Rect.anchoredPosition = new Vector2(card.Rect.anchoredPosition.x, -(card.Y + (1f - u) * _style.RiseDistance));
            }
            foreach (var mark in _teams)
                if (mark.Root.gameObject.activeSelf)
                    mark.Group.alpha = MatchIntroLineupLayout.Rise(mark.FirstCard, t, _style.Stagger, _style.Rise);
        }

        /// <summary>Hides every card and word; the objects are kept for the next match.</summary>
        public void Clear()
        {
            CardCount = 0;
            foreach (var c in _cards)
            {
                c.View.Clear();
                c.Rect.gameObject.SetActive(false);
            }
            foreach (var m in _teams) m.Root.gameObject.SetActive(false);
            if (_context) SetText(_context, null);
            if (_heading) SetText(_heading, null);
            if (_group) _group.alpha = 0f;
        }

        Card CardAt(int i)
        {
            while (_cards.Count <= i)
            {
                var rect = Node(transform, "Card" + _cards.Count);
                var group = rect.gameObject.AddComponent<CanvasGroup>();
                group.interactable = false;
                group.blocksRaycasts = false;
                var view = rect.gameObject.AddComponent<TitleCardView>();
                _cards.Add(new Card { Rect = rect, Group = group, View = view });
            }
            return _cards[i];
        }

        TeamMark TeamAt(int i)
        {
            while (_teams.Count <= i)
            {
                var root = Node(transform, "Team" + _teams.Count);
                var group = root.gameObject.AddComponent<CanvasGroup>();
                var label = MakeText(root, "Name", _context.font, _style.LabelFontSize, FontStyles.UpperCase, Color.white);
                label.characterSpacing = 14f;
                var lr = label.rectTransform;
                lr.anchorMin = new Vector2(0f, 1f);
                lr.anchorMax = Vector2.one;
                lr.pivot = new Vector2(0f, 1f);
                lr.offsetMin = new Vector2(0f, -22f);
                lr.offsetMax = Vector2.zero;
                var rule = MakeImage(root, "Rule", Color.white);
                var rr = rule.rectTransform;
                rr.anchorMin = new Vector2(0f, 1f);
                rr.anchorMax = Vector2.one;
                rr.pivot = new Vector2(0f, 1f);
                rr.offsetMin = new Vector2(0f, -TeamRuleOffset - 2f);
                rr.offsetMax = new Vector2(0f, -TeamRuleOffset);
                _teams.Add(new TeamMark { Root = root, Label = label, Rule = rule, Group = group });
            }
            return _teams[i];
        }

        static void SetText(TextMeshProUGUI label, string text)
        {
            bool on = !string.IsNullOrEmpty(text);
            label.enabled = on;
            if (on && label.text != text) label.text = text;
        }

        static RectTransform Node(Transform parent, string name)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        static Image MakeImage(Transform parent, string name, Color color)
        {
            var img = Node(parent, name).gameObject.AddComponent<Image>();
            img.color = color;
            img.raycastTarget = false;
            return img;
        }

        static TextMeshProUGUI MakeText(Transform parent, string name, TMP_FontAsset font, float size, FontStyles style, Color color)
        {
            var t = Node(parent, name).gameObject.AddComponent<TextMeshProUGUI>();
            if (font) t.font = font;
            t.fontSize = size;
            t.fontStyle = style;
            t.alignment = TextAlignmentOptions.TopLeft;
            t.color = color;
            t.raycastTarget = false;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            return t;
        }

        // A rect placed by its top-left corner, x from the frame's left and y down from its top, in reference units.
        static void PlaceTopLeft(RectTransform r, float x, float y, float w, float h)
        {
            r.anchorMin = r.anchorMax = new Vector2(0f, 1f);
            r.pivot = new Vector2(0f, 1f);
            r.anchoredPosition = new Vector2(x, -y);
            r.sizeDelta = new Vector2(w, h);
        }

        // The same, x measured from the frame's centre line (the card row is centred at any aspect).
        static void PlaceTopCentre(RectTransform r, float x, float y, float w, float h)
        {
            r.anchorMin = r.anchorMax = new Vector2(0.5f, 1f);
            r.pivot = new Vector2(0f, 1f);
            r.anchoredPosition = new Vector2(x, -y);
            r.sizeDelta = new Vector2(w, h);
        }

        static void Stretch(RectTransform r)
        {
            r.anchorMin = Vector2.zero;
            r.anchorMax = Vector2.one;
            r.offsetMin = r.offsetMax = Vector2.zero;
        }
    }
}
