using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Episodes window (Shombith, 2026-12-22; spec <c>Docs/UI/specs/episodes-window.md</c>): says that episodes are
    /// coming, what an episode brings, what an Episode Token does and how many the player holds. It sells nothing and
    /// gives no price and no date. Opened from Home's Episodes card (<see cref="HomeEpisodesCard"/>).
    ///
    /// <para><b>Built in code</b> with the Voyage window's kit (<see cref="VoyageKit"/>), by <see cref="ScreenSwitcher"/>
    /// at start (EnsureEpisodesModal), as the What's new window is, and in its look. Every word is an
    /// <see cref="UpcomingEpisodesSO"/> field. The tokens held are the wallet's
    /// (<see cref="EpisodeTokenService.TokenBalance"/>), read here and never written.</para>
    ///
    /// <para><b>Two layouts</b>: the picture beside the words on a wide screen, over them on an upright phone.</para>
    /// </summary>
    public class EpisodesModal : ModalWindowManager
    {
        // Where the window, its picture and its words stand, in units of the canvas the layout is drawn on.
        readonly struct Pose
        {
            public readonly Vector2 Canvas;
            public readonly Rect Window, Picture, Words;
            // How much larger than drawn the words stand: an upright phone shows this canvas small.
            public readonly float WordsScale;

            public Pose(Vector2 canvas, Rect window, Rect picture, Rect words, float wordsScale)
            {
                Canvas = canvas;
                Window = window;
                Picture = picture;
                Words = words;
                WordsScale = wordsScale;
            }
        }

        static readonly Pose Wide = new(new Vector2(1920f, 1080f), new Rect(210f, 190f, 1500f, 700f),
            new Rect(1f, 1f, 698f, 698f), new Rect(748f, 48f, 704f, 604f), 1f);
        static readonly Pose Upright = new(new Vector2(1080f, 1920f), new Rect(40f, 180f, 1000f, 1560f),
            new Rect(1f, 1f, 998f, 600f), new Rect(56f, 648f, 888f, 864f), 1.4f);

        const float FootH = 56f, CloseW = 200f, PartTitleW = 170f, PartH = 46f;

        VoyageKit _kit;
        UpcomingEpisodesSO _data;
        bool _built;
        Pose _pose;

        RectTransform _frame, _window, _picture, _words;
        RawImage _sea;
        Image _art;
        TMP_Text _status, _title, _line, _next, _partsHeading, _tokensHeading, _tokensLine, _holding;
        readonly List<(GameObject root, TMP_Text title, TMP_Text line)> _parts = new();
        Button _close;

        /// <summary>The kit and the words the window is built with. Called by <see cref="ScreenSwitcher"/> before the
        /// window's first frame.</summary>
        public void Setup(VoyageKit kit, UpcomingEpisodesSO data)
        {
            _kit = kit;
            _data = data;
        }

        protected override void Start()
        {
            base.Start();
            Build();
            OnModalOpened += Opened;
            ColorTrace.Changed += Redraw;
            EpisodeTokenService.OnTokenBalanceChanged += TokensChanged;
        }

        void OnDestroy()
        {
            OnModalOpened -= Opened;
            ColorTrace.Changed -= Redraw;
            EpisodeTokenService.OnTokenBalanceChanged -= TokensChanged;
        }

        void OnRectTransformDimensionsChange() => Place();

        void TokensChanged(int balance) => Redraw();

        void Opened()
        {
            Build();
            Place();
            Redraw();
            if (_close && EventSystem.current) EventSystem.current.SetSelectedGameObject(_close.gameObject);
        }

        // ── Building ───────────────────────────────────────────────────────

        void Build()
        {
            if (_built || _kit == null || !_data) return;
            _built = true;
            var root = (RectTransform)transform;

            // The dim over the menu; it takes the presses meant for the screens behind.
            var dim = VoyageKit.Node("Dim", root);
            VoyageKit.Stretch(dim);
            VoyageKit.Block(dim, VoyageKit.Fade(_kit.Popup, 0.74f), hit: true);

            _frame = VoyageKit.Node("Frame", root);
            _window = VoyageKit.Node("Window", _frame);
            var plate = VoyageKit.Node("Plate", _window);
            VoyageKit.Stretch(plate);
            VoyageKit.Block(plate, VoyageKit.Fade(_kit.Popup, 0.96f), hit: true);

            BuildPicture();
            BuildWords();

            var edge = VoyageKit.Node("Edge", _window);
            VoyageKit.Stretch(edge);
            var outline = edge.gameObject.AddComponent<VoyageOutline>();
            outline.Solid(_kit.Outline);
            outline.raycastTarget = false;

            Place();
            Redraw();
        }

        void BuildPicture()
        {
            _picture = VoyageKit.Node("Picture", _window);
            _art = VoyageKit.CoverBox(_picture);
            var sea = VoyageKit.Node("Sea", _picture);
            VoyageKit.Stretch(sea);
            sea.SetAsFirstSibling();
            _sea = sea.gameObject.AddComponent<RawImage>();
            _sea.raycastTarget = false;
            var fit = sea.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            fit.aspectRatio = VoyageGalaxyArt.Aspect;
        }

        void BuildWords()
        {
            _words = VoyageKit.Node("Words", _window);
            var col = VoyageKit.Node("Column", _words);
            VoyageKit.Stretch(col);
            col.offsetMin = new Vector2(0f, FootH);
            VoyageKit.Column(col, 0f);

            _status = _kit.Label(col, 14f, _kit.Sub);
            Gap(col, 8f);
            _title = _kit.Text(col, 44f, _kit.Light, TextAlignmentOptions.Left);
            Gap(col, 10f);
            _line = Wrapped(col, 18f, _kit.Light);
            _next = Wrapped(col, 18f, _kit.Light);
            Gap(col, 30f);

            _partsHeading = _kit.Label(col, 14f, _kit.Sub);
            Gap(col, 10f);
            for (int i = 0; i < EpisodesRules.MostParts; i++) BuildPart(col, i);
            Gap(col, 30f);

            _tokensHeading = _kit.Label(col, 14f, _kit.Sub);
            Gap(col, 8f);
            _tokensLine = Wrapped(col, 18f, _kit.Light);
            Gap(col, 4f);
            _holding = Wrapped(col, 18f, _kit.Light);

            var close = VoyageKit.Node("Close", _words);
            close.anchorMin = close.anchorMax = close.pivot = new Vector2(1f, 0f);
            close.sizeDelta = new Vector2(CloseW, FootH);
            close.anchoredPosition = Vector2.zero;
            _close = _kit.Quiet(close, _data.CloseKey, _data.CloseLabel, ModalWindowOut);
            _close.navigation = new Navigation { mode = Navigation.Mode.None };
        }

        void BuildPart(RectTransform col, int index)
        {
            var row = VoyageKit.Node("Part" + (index + 1), col);
            VoyageKit.Le(row).preferredHeight = PartH;
            VoyageKit.Hairline(row, true, _kit.Outline, 0f);
            var title = _kit.Text(row, 20f, _kit.Light, TextAlignmentOptions.Left);
            VoyageKit.Stretch(title.rectTransform);
            title.rectTransform.anchorMax = new Vector2(0f, 1f);
            title.rectTransform.offsetMax = new Vector2(PartTitleW, 0f);
            var line = _kit.Text(row, 16f, _kit.Sub, TextAlignmentOptions.Left);
            VoyageKit.Stretch(line.rectTransform);
            line.rectTransform.offsetMin = new Vector2(PartTitleW, 0f);
            _parts.Add((row.gameObject, title, line));
        }

        TMP_Text Wrapped(RectTransform parent, float size, Color color)
        {
            var t = _kit.Text(parent, size, color, TextAlignmentOptions.TopLeft);
            t.textWrappingMode = TextWrappingModes.Normal;
            t.overflowMode = TextOverflowModes.Overflow;
            return t;
        }

        static void Gap(RectTransform parent, float height) =>
            VoyageKit.Le(VoyageKit.Node("Gap", parent)).preferredHeight = height;

        // ── Drawing ────────────────────────────────────────────────────────

        void Place()
        {
            if (!_frame) return;
            var room = ((RectTransform)transform).rect.size;
            _pose = room.y > room.x ? Upright : Wide;
            VoyageKit.Fit(_frame, _pose.Canvas);
            At(_window, _pose.Window);
            At(_picture, _pose.Picture);
            var words = _pose.Words;
            float k = _pose.WordsScale;
            VoyageKit.At(_words, words.x, words.y, words.width / k, words.height / k);
            _words.localScale = new Vector3(k, k, 1f);
            DrawArt();
        }

        static void At(RectTransform rt, Rect r) => VoyageKit.At(rt, r.x, r.y, r.width, r.height);

        void DrawArt()
        {
            VoyageKit.FillCover(_art, _data.Art, _pose.Picture.size, _data.ArtFocus);
            bool sea = !_data.Art;
            _sea.enabled = sea;
            // Painted only when it is needed: the HyperSea's picture is thousands of samples.
            if (sea && !_sea.texture) _sea.texture = VoyageGalaxyArt.Texture();
        }

        void Redraw()
        {
            if (!_built) return;
            Line(_status, _data.Status);
            Line(_title, _data.Title);
            Line(_line, _data.Line);
            Line(_next, _data.NextEpisode);

            int count = Mathf.Min(_data.Parts.Count, _parts.Count);
            Line(_partsHeading, count > 0 ? _data.PartsHeading : null);
            for (int i = 0; i < _parts.Count; i++)
            {
                var (root, title, line) = _parts[i];
                root.SetActive(i < count);
                if (i >= count) continue;
                VoyageKit.Set(title, _data.Parts[i].Title);
                VoyageKit.Set(line, _data.Parts[i].Line);
            }

            Line(_tokensHeading, _data.TokensHeading);
            Line(_tokensLine, _data.TokensLine);
            Line(_holding, EpisodesRules.Holding(EpisodeTokenService.TokenBalance, _data.HoldingOne, _data.HoldingMany));
        }

        // An empty line takes no room.
        static void Line(TMP_Text text, string words)
        {
            VoyageKit.Set(text, words);
            text.gameObject.SetActive(!string.IsNullOrEmpty(words));
        }
    }
}
