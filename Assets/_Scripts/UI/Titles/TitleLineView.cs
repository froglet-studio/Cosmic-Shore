using CosmicShore.Titles;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// A title on one line, in its family's type and colour, fitted to the rect (a Friends row's banner title, the
    /// Home strip, a scoreboard row). Add it to any RectTransform and call <see cref="Show"/>.
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class TitleLineView : MonoBehaviour
    {
        [Tooltip("Optional: another style. Empty uses Resources/Titles/TitleCardStyle.")]
        [SerializeField] TitleCardStyleSO style;
        [Tooltip("Where the line sits in the rect.")]
        [SerializeField] TextAlignmentOptions alignment = TextAlignmentOptions.Left;

        TextMeshProUGUI _text;

        TitleCardStyleSO Style => style ? style : style = TitleCardStyleSO.Load();

        /// <summary>The text, for a caller that wants to set its own size limits.</summary>
        public TextMeshProUGUI Text
        {
            get
            {
                Build();
                return _text;
            }
        }

        public void Show(TitleRef title)
        {
            Build();
            var catalog = TitleCatalogSO.Load();
            if (!catalog || !catalog.TryDescribe(title, out var words))
            {
                _text.text = string.Empty;
                return;
            }
            var s = Style;
            _text.text = words.Name;
            _text.color = TitleCardColors.Glow(TitleCardKit.ColorSet(s), words.Family);
            TitleCardKit.ApplyFamilyType(_text, s, words.Family);
            _text.fontSizeMax = Mathf.Max(8f, ((RectTransform)transform).rect.height * 0.8f);
        }

        public void Clear()
        {
            if (_text) _text.text = string.Empty;
        }

        void Build()
        {
            if (_text) return;
            var s = Style;
            _text = TitleCardKit.Text("Line", transform, s ? s.NameFont : null);
            TitleCardKit.Stretch(_text.rectTransform, 0f);
            _text.alignment = alignment;
            _text.enableAutoSizing = true;
            _text.fontSizeMin = 6f;
        }
    }
}
