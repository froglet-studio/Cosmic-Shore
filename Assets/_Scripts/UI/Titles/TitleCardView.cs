using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The title card, card A on the Depth ground (Docs/MENU_REDESIGN_B.md 268.7-268.11): the family halo outside, the
    /// rarity's band and face inside, the pilot and their vessel in the hero zone, the domain and name top left, badges
    /// top right, the banner title with its pips under the hero zone, and three trackers along the bottom. Add it to any
    /// RectTransform: it builds its own layers and lays them out at the rect's size (under the style's small width it
    /// drops the badges, trackers and kind words, as the boards do). Call <see cref="Show"/>; colours follow the worn
    /// colour set live.
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class TitleCardView : MonoBehaviour
    {
        [Tooltip("Optional: another style. Empty uses Resources/Titles/TitleCardStyle.")]
        [SerializeField] TitleCardStyleSO style;

        TitleCardData _data;
        bool _hasData, _built;

        RectTransform _root;
        TitleCardFrame _frame;
        Image _hull, _avatar, _divider, _domainDot, _trackRule;
        TextMeshProUGUI _domain, _name, _tag, _rarityLine, _title;
        readonly Image[] _pips = new Image[4];
        readonly TitleBadgeView[] _badges = new TitleBadgeView[TitleCardData.MaxBadges];
        readonly TextMeshProUGUI[] _trackLabel = new TextMeshProUGUI[TitleCardData.MaxTrackers];
        readonly TextMeshProUGUI[] _trackValue = new TextMeshProUGUI[TitleCardData.MaxTrackers];

        TitleCardStyleSO Style => style ? style : style = TitleCardStyleSO.Load();

        public TitleCardData Data => _data;

        public void Show(in TitleCardData data)
        {
            _data = data;
            _hasData = true;
            Build();
            _root.gameObject.SetActive(true);
            Apply();
            Layout();
        }

        public void Clear()
        {
            _hasData = false;
            if (_root) _root.gameObject.SetActive(false);
        }

        void OnEnable() => ThemeManager.ColorSetApplied += HandleColorSet;
        void OnDisable() => ThemeManager.ColorSetApplied -= HandleColorSet;

        void HandleColorSet(SO_ColorSet _)
        {
            if (_hasData) Apply();
        }

        void OnRectTransformDimensionsChange()
        {
            if (_built && _hasData) Layout();
        }

        void Build()
        {
            if (_built) return;
            _built = true;
            var s = Style;

            _root = TitleCardKit.Make<RectTransform>("TitleCard", transform);
            TitleCardKit.Stretch(_root, 0f);

            _frame = TitleCardKit.Make<TitleCardFrame>("Frame", _root);
            TitleCardKit.Stretch((RectTransform)_frame.transform, 0f);

            _hull = TitleCardKit.Make<Image>("Hull", _root);
            _hull.preserveAspect = true;
            _avatar = TitleCardKit.Make<Image>("Pilot", _root);
            _avatar.preserveAspect = true;
            _divider = TitleCardKit.Make<Image>("Divider", _root);

            _domainDot = TitleCardKit.Make<Image>("DomainDot", _root);
            _domainDot.rectTransform.localRotation = Quaternion.Euler(0f, 0f, 45f);
            _domain = TitleCardKit.Text("Domain", _root, s ? s.LabelFont : null);
            _name = TitleCardKit.Text("Name", _root, s ? s.NameFont : null);
            _tag = TitleCardKit.Text("Tag", _root, s ? s.LabelFont : null);

            for (int i = 0; i < _badges.Length; i++)
                _badges[i] = TitleCardKit.Make<TitleBadgeView>("Badge" + i, _root);

            for (int i = 0; i < _pips.Length; i++)
            {
                _pips[i] = TitleCardKit.Make<Image>("Pip" + i, _root);
                _pips[i].rectTransform.localRotation = Quaternion.Euler(0f, 0f, 45f);
            }
            _rarityLine = TitleCardKit.Text("RarityLine", _root, s ? s.LabelFont : null);
            _title = TitleCardKit.Text("Title", _root, s ? s.NameFont : null);
            _title.textWrappingMode = TextWrappingModes.Normal;
            _title.enableAutoSizing = true;
            _title.fontSizeMin = 6f;
            _title.maxVisibleLines = 2;

            _trackRule = TitleCardKit.Make<Image>("TrackRule", _root);
            for (int i = 0; i < _trackLabel.Length; i++)
            {
                _trackLabel[i] = TitleCardKit.Text("TrackLabel" + i, _root, s ? s.LabelFont : null);
                _trackValue[i] = TitleCardKit.Text("TrackValue" + i, _root, s ? s.NameFont : null);
            }
        }

        // Words, art and colours. Layout() places them.
        void Apply()
        {
            var s = Style;
            var catalog = TitleCatalogSO.Load();
            var set = TitleCardKit.ColorSet(s);
            var theme = TitleCardKit.Theme(s);
            Color text = theme ? theme.textLight : Color.white;
            Color label = theme ? theme.neutralLightest : text;
            Color rule = theme ? theme.surfaceLight : text;

            TitleWords words = default;
            bool hasTitle = catalog && catalog.TryDescribe(_data.Banner, out words);
            var rarity = hasTitle ? _data.Banner.Rarity : TitleRarity.Common;
            var halo = _data.HaloFamily(catalog);
            var glow = TitleCardColors.Glow(set, halo);
            var rim = TitleCardColors.Rim(set, rarity);

            _frame.Show(rarity, halo);

            _hull.sprite = _data.Hull ? _data.Hull : s ? s.HullSprite(_data.Vessel) : null;
            _hull.enabled = _hull.sprite;
            _hull.color = new Color(1f, 1f, 1f, 0.55f);
            _avatar.sprite = _data.Avatar ? _data.Avatar : s ? s.AvatarSprite(_data.AvatarId) : null;
            _avatar.enabled = _avatar.sprite;
            _divider.color = glow;

            _domainDot.color = TitleCardColors.DomainDot(set, _data.Domain);
            _domain.text = s ? s.DomainName(_data.Domain) : string.Empty;
            _domain.color = text;
            _name.text = _data.Callsign ?? string.Empty;
            _name.color = text;
            _tag.text = !s ? string.Empty : _data.IsYou ? s.YouWord : _data.IsAI ? s.AiWord : string.Empty;
            _tag.color = rim;

            for (int i = 0; i < _pips.Length; i++)
            {
                _pips[i].enabled = hasTitle;
                _pips[i].color = i <= (int)rarity ? rim : new Color(rule.r, rule.g, rule.b, 0.6f);
            }
            _rarityLine.text = hasTitle && s
                ? TemplateText.Fill(s.RarityLine, "rarity", words.RarityName, "kind", words.IsLadder ? s.LadderKind : s.MatchKind)
                : string.Empty;
            _rarityLine.color = label;
            _title.text = hasTitle ? words.Name : string.Empty;
            _title.color = glow;
            TitleCardKit.ApplyFamilyType(_title, s, words.Family);

            for (int i = 0; i < _badges.Length; i++)
            {
                bool has = _data.Badges != null && i < _data.Badges.Length && !_data.Badges[i].IsEmpty;
                if (has) _badges[i].Show(_data.Badges[i]);
                else _badges[i].Clear();
            }

            _trackRule.color = rule;
            for (int i = 0; i < _trackLabel.Length; i++)
            {
                bool has = _data.Trackers != null && i < _data.Trackers.Length;
                _trackLabel[i].text = has ? _data.Trackers[i].Label : string.Empty;
                _trackValue[i].text = has ? _data.Trackers[i].Value : string.Empty;
                _trackLabel[i].color = label;
                _trackValue[i].color = text;
            }
        }

        void Layout()
        {
            var s = Style;
            var size = ((RectTransform)transform).rect.size;
            float w = size.x, h = size.y;
            if (w <= 1f || h <= 1f) return;

            bool small = w < (s ? s.SmallWidth : 170f);
            float pad = Mathf.Max(8f, w * 0.055f);
            float hz = h * (small ? 0.62f : 0.6f);
            // The frame measures from the rect's shorter side (the width, for a portrait card).
            _frame.SetShape(s ? s.HaloMargin : 0.06f, 0.045f, Mathf.Max(2f, w * 0.015f) / w, 1f - hz / h);

            TitleCardKit.Place(_hull.rectTransform, w * 0.44f, h * 0.12f, w * 0.62f, hz - h * 0.12f);
            TitleCardKit.Place(_avatar.rectTransform, 0f, h * 0.1f, w, hz - h * 0.1f);
            TitleCardKit.Place(_divider.rectTransform, 0f, hz - 1f, w, 2f);

            float labelSize = Mathf.Max(8f, w * 0.03f);
            float dot = Mathf.Max(5f, w * 0.018f);
            float badge = Mathf.Max(16f, w * 0.11f);
            float badgeColumn = small ? 0f : badge + pad * 0.5f;
            TitleCardKit.Place(_domainDot.rectTransform, pad + dot * 0.2f, pad + labelSize * 0.35f, dot, dot);
            Label(_domain, labelSize, pad + dot + 6f, pad, w - 2f * pad - dot - 6f - badgeColumn);
            float nameSize = Mathf.Max(12f, w * 0.08f);
            float nameWidth = w - 2f * pad - badgeColumn;
            Label(_name, nameSize, pad, pad + labelSize * 1.3f, nameWidth);
            float nameUsed = Mathf.Min(_name.GetPreferredValues(_name.text).x, nameWidth);
            _tag.gameObject.SetActive(!small && !string.IsNullOrEmpty(_tag.text));
            Label(_tag, labelSize, pad + nameUsed + 8f, pad + labelSize * 1.3f + (nameSize - labelSize) * 0.5f,
                Mathf.Max(0f, nameWidth - nameUsed - 8f));

            for (int i = 0; i < _badges.Length; i++)
            {
                _badges[i].gameObject.SetActive(!small && _badges[i].HasTitle);
                TitleCardKit.Place((RectTransform)_badges[i].transform, w - pad - badge,
                    pad + i * (badge + Mathf.Max(3f, w * 0.015f)), badge, badge);
            }

            float rowY = hz + h * 0.035f;
            float rowSize = Mathf.Max(8f, w * 0.028f);
            float pip = Mathf.Max(5f, w * 0.018f);
            float x = pad + pip * 0.2f;
            for (int i = 0; i < _pips.Length; i++)
            {
                TitleCardKit.Place(_pips[i].rectTransform, x, rowY + (rowSize - pip) * 0.5f, pip, pip);
                x += pip * 1.7f;
            }
            _rarityLine.gameObject.SetActive(!small);
            Label(_rarityLine, rowSize, x + 4f, rowY, w - pad - x - 4f);

            float titleY = rowY + rowSize * 1.4f + Mathf.Max(4f, h * 0.015f);
            float titleMax = w * 0.11f;
            _title.fontSizeMax = titleMax;
            _title.fontSize = titleMax;
            TitleCardKit.Place(_title.rectTransform, pad, titleY, w - 2f * pad, titleMax * 2.4f);

            float trackLabel = Mathf.Max(8f, w * 0.028f);
            float trackValue = Mathf.Max(11f, w * 0.06f);
            float trackTop = h - pad - trackLabel * 1.3f - trackValue * 1.25f - Mathf.Max(5f, h * 0.014f);
            bool showTrackers = !small && _data.Trackers is { Length: > 0 };
            _trackRule.gameObject.SetActive(showTrackers);
            TitleCardKit.Place(_trackRule.rectTransform, pad, trackTop, w - 2f * pad, 1f);
            float gap = Mathf.Max(6f, w * 0.03f);
            float col = (w - 2f * pad - gap * (TitleCardData.MaxTrackers - 1)) / TitleCardData.MaxTrackers;
            float ty = trackTop + Mathf.Max(5f, h * 0.014f);
            for (int i = 0; i < _trackLabel.Length; i++)
            {
                float cx = pad + i * (col + gap);
                _trackLabel[i].gameObject.SetActive(showTrackers);
                _trackValue[i].gameObject.SetActive(showTrackers);
                Label(_trackLabel[i], trackLabel, cx, ty, col);
                Label(_trackValue[i], trackValue, cx, ty + trackLabel * 1.3f, col);
            }
        }

        static void Label(TextMeshProUGUI t, float size, float x, float y, float width)
        {
            t.fontSize = size;
            TitleCardKit.Place(t.rectTransform, x, y, width, size * 1.3f);
        }
    }
}
