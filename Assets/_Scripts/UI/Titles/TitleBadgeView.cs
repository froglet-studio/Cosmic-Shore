using CosmicShore.Titles;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// One title as a badge: a small frame in its rarity's band and face with its family's halo, and the title's
    /// monogram in its family's type (until each title has its own glyph). Add it to any RectTransform and call
    /// <see cref="Show"/>; the card's badge column and the Customize lists use it.
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class TitleBadgeView : MonoBehaviour
    {
        [Tooltip("Optional: another style. Empty uses Resources/Titles/TitleCardStyle.")]
        [SerializeField] TitleCardStyleSO style;

        TitleCardFrame _frame;
        TextMeshProUGUI _mark;
        TitleRef _title;

        TitleCardStyleSO Style => style ? style : style = TitleCardStyleSO.Load();

        public bool HasTitle => !_title.IsEmpty;
        public TitleRef Title => _title;

        public void Show(TitleRef title)
        {
            _title = title;
            Build();
            var catalog = TitleCatalogSO.Load();
            if (!catalog || !catalog.TryDescribe(title, out var words))
            {
                Clear();
                return;
            }
            var s = Style;
            var set = TitleCardKit.ColorSet(s);
            _frame.Show(title.Rarity, words.Family);
            _mark.text = string.IsNullOrEmpty(words.Name) ? string.Empty : words.Name.Substring(0, 1);
            _mark.color = TitleCardColors.Glow(set, words.Family);
            TitleCardKit.ApplyFamilyType(_mark, s, words.Family);
            _mark.enabled = true;
            Layout();
        }

        public void Clear()
        {
            _title = default;
            if (_frame) _frame.Clear();
            if (_mark) _mark.enabled = false;
        }

        void OnRectTransformDimensionsChange()
        {
            if (_frame && HasTitle) Layout();
        }

        void Build()
        {
            if (_frame) return;
            var s = Style;
            _frame = TitleCardKit.Make<TitleCardFrame>("Frame", transform);
            TitleCardKit.Stretch((RectTransform)_frame.transform, 0f);
            _frame.SetShape(0.15f, 0.18f, 0.06f, 0f);
            _mark = TitleCardKit.Text("Mark", transform, s ? s.NameFont : null);
            _mark.alignment = TextAlignmentOptions.Center;
            TitleCardKit.Stretch(_mark.rectTransform, 0f);
        }

        void Layout()
        {
            var size = ((RectTransform)transform).rect.size;
            float side = Mathf.Min(size.x, size.y);
            if (side <= 1f) return;
            _mark.fontSize = side * 0.55f;
        }
    }
}
