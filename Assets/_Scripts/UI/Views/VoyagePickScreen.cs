using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The frame Frogma v2 Rev 149's three pick screens share (Vessels, Pilots, Archetypes: Rev 148 B "Cards and detail",
    /// picked by Shombith 2026-11-29; Docs/MENU_REDESIGN_B.md section 241). In the page's units (x 40-1880, y 176-1046 of
    /// the 1920 x 1080 board, as Your Ark):
    /// <list type="bullet">
    /// <item>the seat and the voyage (caps 14, Sub) over the heading (26) at the top left; a line or a tag at the top right;</item>
    /// <item>a row of tabs between LB and RB (15; the open one Light over a 2 unit cyan line), the shoulders stepping them;</item>
    /// <item>a grid of cards at the left that scrolls past what fits, and under it how many of how many show;</item>
    /// <item>the focused one in full in a panel at the right, in the same place on all three screens;</item>
    /// <item>the bar: a line at the left, Back (B) and the one Lime call to action (A) at the right.</item>
    /// </list>
    /// One layout for every device, at the game's own text sizes (Shombith, 2026-11-20).
    /// </summary>
    public sealed class VoyagePickScreen
    {
        public static readonly Vector2 Screen = new(1840f, 870f);
        public const float HeadingY = 22f, TabsY = 70f, TabsHeight = 40f, GridY = 124f, GridWidth = 1182f, GridHeight = 636f,
            HintY = 768f, PanelX = 1222f, PanelY = 60f, PanelWidth = 618f, PanelHeight = 730f, BarY = 814f, BarHeight = 56f,
            BackWidth = 180f, CtaWidth = 380f;

        readonly VoyageKit _kit;
        public readonly RectTransform Root, Frame, Right, Panel, Grid;
        public readonly ScrollRect Scroll;
        public readonly TMP_Text Kicker, Heading, Hint, BarLeft;
        public readonly Button Cta;
        readonly TMP_Text _ctaWords;
        readonly RectTransform _tabsRow;
        readonly List<(TMP_Text words, Image bar)> _tabs = new();
        Vector2 _fitFor = new(-1f, -1f);

        /// <summary>A tab was pressed, or a shoulder stepped to it.</summary>
        public Action<int> TabPicked;

        public bool IsOpen => Root.gameObject.activeSelf;

        // The card ground (rgba(67,76,137,.16)) and its line (.6) from the worn set's Outline.
        public Color Ground => VoyageKit.Fade(_kit.Outline, 0.16f);
        public Color Line => VoyageKit.Fade(_kit.Outline, 0.6f);
        public Color Muted => VoyageKit.Fade(_kit.Sub, 0.6f);

        public VoyagePickScreen(VoyageKit kit, RectTransform parent, string name, string backKey, string back, Action onBack,
            string ctaKey, Action onCta)
        {
            _kit = kit;
            Root = VoyageKit.Node(name, parent);
            VoyageKit.Stretch(Root);
            // No plate of its own: the screen stands on the menu window's own ground, as Your Ark and the quay do, and the
            // page it opened from is hidden while it is open (Show). An opaque plate here read as a different, boxed-in
            // background (Shombith, 2026-11-29). A clear block still takes every press.
            VoyageKit.Block(Root, VoyageKit.Clear, hit: true);
            Frame = VoyageKit.Node("Frame", Root);
            VoyageKit.Fit(Frame, Screen);

            Kicker = kit.Label(At("Kicker", Frame, 0f, 0f, 1100f, 20f), 14, kit.Sub);
            VoyageKit.Stretch(Kicker.rectTransform);
            Heading = Text(Frame, "Heading", 0f, HeadingY, 1100f, 34f, 26f, kit.Light);
            Right = At("Right", Frame, 900f, 4f, Screen.x - 900f, 30f);

            _tabsRow = At("Tabs", Frame, 0f, TabsY, GridWidth, TabsHeight);
            VoyageKit.Row(_tabsRow, 6f, TextAnchor.MiddleLeft).childForceExpandHeight = true;

            var view = At("Grid", Frame, 0f, GridY, GridWidth, GridHeight);
            view.gameObject.AddComponent<KitRectMask2D>();
            VoyageKit.Block(view, VoyageKit.Clear, hit: true);
            Grid = At("Cards", view, 0f, 0f, GridWidth, GridHeight);
            Scroll = view.gameObject.AddComponent<ScrollRect>();
            Scroll.content = Grid;
            Scroll.viewport = view;
            Scroll.horizontal = false;
            Scroll.movementType = ScrollRect.MovementType.Clamped;
            Scroll.scrollSensitivity = 24f;
            Hint = Text(Frame, "Hint", 0f, HintY, GridWidth, 22f, 14f, Muted);

            Panel = At("Focused", Frame, PanelX, PanelY, PanelWidth, PanelHeight);
            kit.Box(Panel, Ground, Line);
            Panel.gameObject.AddComponent<KitRectMask2D>();

            BarLeft = Text(Frame, "BarLeft", 0f, BarY, 1000f, BarHeight, 15f, kit.Sub);
            float ctaX = Screen.x - CtaWidth;
            kit.Quiet(At("Back", Frame, ctaX - 24f - BackWidth, BarY, BackWidth, BarHeight), backKey, back, onBack);
            (Cta, _ctaWords) = kit.Cta(At("Cta", Frame, ctaX, BarY, CtaWidth, BarHeight), ctaKey, null, onCta);

            Root.gameObject.SetActive(false);
        }

        public static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h)
        {
            var rt = VoyageKit.Node(name, parent);
            VoyageKit.At(rt, x, y, w, h);
            return rt;
        }

        /// <summary>A line of text in a box of its own at (x, y), cut with an ellipsis.</summary>
        public TMP_Text Text(RectTransform parent, string name, float x, float y, float w, float h, float size, Color color,
            TextAlignmentOptions align = TextAlignmentOptions.Left)
        {
            var t = _kit.Text(At(name, parent, x, y, w, h), size, color, align);
            VoyageKit.Stretch(t.rectTransform);
            t.overflowMode = TextOverflowModes.Ellipsis;
            return t;
        }

        /// <summary>Words that wrap, from the top of their box.</summary>
        public TMP_Text Wrap(RectTransform parent, string name, float x, float y, float w, float h, float size, Color color)
        {
            var t = Text(parent, name, x, y, w, h, size, color, TextAlignmentOptions.TopLeft);
            t.textWrappingMode = TextWrappingModes.Normal;
            t.overflowMode = TextOverflowModes.Truncate;
            return t;
        }

        /// <summary>Put a wrapping line at <paramref name="y"/>, as tall as its words (hidden when empty); returns the next
        /// line's y, <paramref name="gap"/> after it.</summary>
        public static float Place(TMP_Text t, float y, string words, float gap, float minHeight = 0f)
        {
            VoyageKit.Set(t, words);
            var box = (RectTransform)t.rectTransform.parent;
            if (string.IsNullOrEmpty(words))
            {
                box.gameObject.SetActive(false);
                return y;
            }
            box.gameObject.SetActive(true);
            float h = Mathf.Max(minHeight, Mathf.Ceil(t.GetPreferredValues(words, box.sizeDelta.x, 0f).y) + 2f);
            VoyageKit.At(box, box.anchoredPosition.x, y, box.sizeDelta.x, h);
            return y + h + gap;
        }

        public static VoyageGlyph Glyph(RectTransform parent, float x, float y, float size)
        {
            var g = At("Glyph", parent, x, y, size, size).gameObject.AddComponent<VoyageGlyph>();
            g.raycastTarget = false;
            return g;
        }

        public static VoyageMetMark Met(RectTransform parent, float x, float y, float size)
        {
            var m = At("Met", parent, x, y, size, size).gameObject.AddComponent<VoyageMetMark>();
            m.raycastTarget = false;
            return m;
        }

        /// <summary>A keycap (an outlined box, the style guide's <c>.kc</c>) in a layout row.</summary>
        RectTransform Keycap(RectTransform row, string key)
        {
            var cap = VoyageKit.Node("Key" + key, row);
            var le = VoyageKit.Le(cap);
            le.minWidth = le.preferredWidth = 30f;
            le.minHeight = le.preferredHeight = 24f;
            var box = VoyageKit.Node("Box", cap);
            box.anchorMin = box.anchorMax = box.pivot = new Vector2(0.5f, 0.5f);
            box.sizeDelta = new Vector2(30f, 24f);
            _kit.Box(box, VoyageKit.Clear, _kit.Sub);
            var k = _kit.Label(box, 13, _kit.Sub, TextAlignmentOptions.Center);
            VoyageKit.Stretch(k.rectTransform);
            k.characterSpacing = 0f;
            k.overflowMode = TextOverflowModes.Overflow;
            VoyageKit.Set(k, key);
            return cap;
        }

        /// <summary>Lay out the tabs (each a press), between the two keycaps.</summary>
        public void BuildTabs(string prevKey, string nextKey, int count)
        {
            Keycap(_tabsRow, prevKey);
            for (int i = 0; i < count; i++)
            {
                int index = i;
                var tab = VoyageKit.Node("Tab" + i, _tabsRow);
                var hit = VoyageKit.Block(tab, VoyageKit.Clear, hit: true);
                var b = tab.gameObject.AddComponent<Button>();
                b.targetGraphic = hit;
                b.transition = Selectable.Transition.None;
                b.onClick.AddListener(() => TabPicked?.Invoke(index));
                var inner = VoyageKit.Row(tab, 0f, TextAnchor.MiddleCenter);
                inner.padding = new RectOffset(16, 16, 0, 0);
                var words = _kit.Text(tab, 15, _kit.Sub, TextAlignmentOptions.Center);
                words.overflowMode = TextOverflowModes.Overflow;
                var bar = VoyageKit.Node("Bar", tab);
                VoyageKit.Le(bar).ignoreLayout = true;
                VoyageKit.Foot(bar, 0f, 2f);
                _tabs.Add((words, VoyageKit.Block(bar, _kit.Cyan)));
            }
            Keycap(_tabsRow, nextKey);
        }

        public int TabCount => _tabs.Count;

        /// <summary>Name the tabs and light the open one.</summary>
        public void DrawTab(int index, string words, bool on)
        {
            if (index < 0 || index >= _tabs.Count) return;
            var (text, bar) = _tabs[index];
            VoyageKit.Set(text, words);
            text.color = on ? _kit.Light : _kit.Sub;
            bar.enabled = on;
        }

        public void SetCta(string words, bool can)
        {
            VoyageKit.Set(_ctaWords, words);
            Cta.interactable = can;
        }

        readonly List<GameObject> _hidden = new();

        /// <summary>Open in place of the page it came from: the other pages in the slot are switched off (they keep their
        /// state) until this one closes, so the screen stands on the window's own ground with nothing under it.</summary>
        public void Show()
        {
            if (!IsOpen)
            {
                _hidden.Clear();
                var parent = Root.parent;
                for (int i = 0; i < parent.childCount; i++)
                {
                    var page = parent.GetChild(i).gameObject;
                    if (page == Root.gameObject || !page.activeSelf) continue;
                    page.SetActive(false);
                    _hidden.Add(page);
                }
            }
            Root.gameObject.SetActive(true);
            Root.SetAsLastSibling();
            _fitFor = new Vector2(-1f, -1f);
            Scroll.verticalNormalizedPosition = 1f;
        }

        public void Close()
        {
            if (!IsOpen) return;
            Root.gameObject.SetActive(false);
            foreach (var page in _hidden)
                if (page) page.SetActive(true);
            _hidden.Clear();
        }

        float _viewHeight = GridHeight;

        /// <summary>How tall the grid shows before it scrolls (Pilots' three rows of taller cards reach lower).</summary>
        public void ViewHeight(float h)
        {
            _viewHeight = h;
            VoyageKit.At((RectTransform)Scroll.transform, 0f, GridY, GridWidth, h);
        }

        /// <summary>The grid's height for <paramref name="rows"/> rows <paramref name="step"/> apart.</summary>
        public void SizeGrid(int rows, float step) =>
            Grid.sizeDelta = new Vector2(GridWidth, Mathf.Max(_viewHeight, rows * step));

        /// <summary>Re-fit the board's screen to the room; the shoulders step the tabs, Y presses <paramref name="onY"/>.</summary>
        public void Tick(int tab, Action onY = null)
        {
            if (!IsOpen) return;
            var pad = Gamepad.current;
            if (pad != null && _tabs.Count > 0)
            {
                if (pad.rightShoulder.wasPressedThisFrame) TabPicked?.Invoke((tab + 1) % _tabs.Count);
                else if (pad.leftShoulder.wasPressedThisFrame) TabPicked?.Invoke((tab - 1 + _tabs.Count) % _tabs.Count);
                else if (onY != null && pad.buttonNorth.wasPressedThisFrame) onY();
            }
            var room = Root.rect.size;
            if (room == _fitFor) return;
            _fitFor = room;
            VoyageKit.Fit(Frame, Screen);
        }

        // ── A card ──────────────────────────────────────────────────────────

        /// <summary>
        /// A card in the grid (Rev 149): the picture over the top, a note top left ("In this seat", cyan; or a lock), the
        /// name and one line under the picture. The focused card has a 2 unit cyan line along its foot; the card of what
        /// is in the seat now a 1 unit cyan outline; one that cannot be taken shows its picture and name dimmed.
        /// </summary>
        public sealed class Card
        {
            public RectTransform Root, Picture;
            public Button Button;
            public VoyageOutline Edge;
            public Image Foot, Lock;
            public CanvasGroup PictureGroup;
            public TMP_Text Corner, Name, Line;
        }

        public Card NewCard(RectTransform parent, string name, float w, float h, float picture, float nameSize, Sprite lockSprite)
        {
            var c = new Card { Root = At(name, parent, 0f, 0f, w, h) };
            var (fill, edge) = _kit.Box(c.Root, Ground, Line, hit: true);
            c.Edge = edge;
            c.Button = c.Root.gameObject.AddComponent<Button>();
            c.Button.targetGraphic = fill;
            c.Button.transition = Selectable.Transition.None;
            c.Picture = At("Picture", c.Root, 0f, 0f, w, picture);
            c.Picture.gameObject.AddComponent<KitRectMask2D>();
            c.PictureGroup = c.Picture.gameObject.AddComponent<CanvasGroup>();
            c.Corner = Text(c.Root, "Corner", 10f, 8f, w - 50f, 18f, 13f, _kit.Cyan);
            c.Lock = At("Lock", c.Root, 10f, 10f, 18f, 18f).gameObject.AddComponent<Image>();
            c.Lock.raycastTarget = false;
            c.Lock.preserveAspect = true;
            c.Lock.sprite = lockSprite;
            c.Lock.color = Muted;
            c.Lock.enabled = false;
            c.Name = Text(c.Root, "Name", 12f, picture + 8f, w - 24f, nameSize + 6f, nameSize, _kit.Light);
            c.Line = Text(c.Root, "Line", 12f, picture + nameSize + 14f, w - 24f, 20f, 13f, _kit.Sub);
            var foot = At("Foot", c.Root, 0f, h - 2f, w, 2f);
            c.Foot = VoyageKit.Block(foot, _kit.Cyan);
            return c;
        }

        /// <summary>Mark a card: focused (cyan foot), in the seat now (cyan outline), takeable or dimmed.</summary>
        public void Mark(Card c, bool focused, bool now, bool can, bool locked)
        {
            c.Foot.enabled = focused;
            c.Edge.Solid(now ? _kit.Cyan : Line);
            c.PictureGroup.alpha = can ? 1f : 0.35f;
            c.Name.color = can ? _kit.Light : Muted;
            c.Lock.enabled = locked && c.Lock.sprite;
        }
    }
}
