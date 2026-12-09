using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The card's frame alone: the family's halo outside, the rarity's band, and the Depth ground with the rarity's
    /// effect inside (CosmicShore/UI/TitleCard). No art, no words: put any content on top. <see cref="TitleCardView"/>
    /// and <see cref="TitleBadgeView"/> draw with it; a landscape plate (the Home chip) can too. Add it to any
    /// RectTransform and call <see cref="Show"/>; it fills the rect and draws its halo outside it. Colours follow the
    /// worn colour set live.
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class TitleCardFrame : MonoBehaviour
    {
        [Tooltip("Optional: another style. Empty uses Resources/Titles/TitleCardStyle.")]
        [SerializeField] TitleCardStyleSO style;

        [Header("Shape (fractions of the rect's shorter side unless noted)")]
        [Tooltip("The halo's margin outside the rect. 0: no halo.")]
        [SerializeField] float haloMargin = 0.1f;
        [Tooltip("The corner cut.")]
        [SerializeField] float cornerCut = 0.075f;
        [Tooltip("The band's width.")]
        [SerializeField] float band = 0.025f;
        [Tooltip("Where the words start, from the bottom (0) to the top (1): the effect is kept off them. 0: no scrim.")]
        [Range(0f, 1f)] [SerializeField] float textTop;

        RawImage _image;
        Material _material;
        TitleRarity _rarity;
        TitleFamily _family;
        bool _shown;

        TitleCardStyleSO Style => style ? style : style = TitleCardStyleSO.Load();

        public TitleRarity Rarity => _rarity;
        public TitleFamily Family => _family;

        /// <summary>Sets the shape (see the fields); the card view sets it from its own layout.</summary>
        public void SetShape(float haloFraction, float cutFraction, float bandFraction, float textTopFraction)
        {
            haloMargin = haloFraction;
            cornerCut = cutFraction;
            band = bandFraction;
            textTop = textTopFraction;
            if (_shown) Layout();
        }

        public void Show(TitleRarity rarity, TitleFamily haloFamily)
        {
            _rarity = rarity;
            _family = haloFamily;
            _shown = true;
            Build();
            _image.enabled = true;
            Paint();
            Layout();
        }

        public void Clear()
        {
            _shown = false;
            if (_image) _image.enabled = false;
        }

        void OnEnable() => ThemeManager.ColorSetApplied += HandleColorSet;
        void OnDisable() => ThemeManager.ColorSetApplied -= HandleColorSet;

        void OnDestroy()
        {
            if (_material) Destroy(_material);
        }

        void OnRectTransformDimensionsChange()
        {
            if (_shown) Layout();
        }

        void HandleColorSet(SO_ColorSet _)
        {
            if (_shown) Paint();
        }

        void Build()
        {
            if (_image) return;
            var s = Style;
            _image = TitleCardKit.Make<RawImage>("Frame", transform);
            _image.transform.SetAsFirstSibling();
            if (s && s.CardMaterial)
            {
                _material = new Material(s.CardMaterial) { name = s.CardMaterial.name + " (frame)" };
                _material.SetFloat(TitleCardKit.SeedId, Random.Range(0f, 100f));
                _material.SetFloat(TitleCardKit.MotionId, s.Motion);
                _image.material = _material;
            }
        }

        void Paint() => TitleCardKit.Paint(_material, TitleCardKit.ColorSet(Style), _rarity, _family);

        void Layout()
        {
            var size = ((RectTransform)transform).rect.size;
            float side = Mathf.Min(size.x, size.y);
            if (side <= 1f || !_image) return;
            float margin = side * haloMargin;
            TitleCardKit.Stretch(_image.rectTransform, margin);
            if (!_material) return;
            _material.SetVector(TitleCardKit.SizeId, new Vector4(size.x + 2f * margin, size.y + 2f * margin, margin, side * cornerCut));
            _material.SetFloat(TitleCardKit.BandId, Mathf.Max(1.5f, side * band));
            _material.SetFloat(TitleCardKit.TextTopId, textTop);
        }
    }
}
