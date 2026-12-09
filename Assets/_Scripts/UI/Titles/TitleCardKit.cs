using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>What the title card views share: the live colours and theme, the material's properties, and building
    /// a child in code (the views build their own layers, so any RectTransform can hold a card).</summary>
    static class TitleCardKit
    {
        public static readonly int RimId = Shader.PropertyToID("_Rim");
        public static readonly int FaceId = Shader.PropertyToID("_Face");
        public static readonly int TipId = Shader.PropertyToID("_Tip");
        public static readonly int GlowId = Shader.PropertyToID("_Glow");
        public static readonly int RarityId = Shader.PropertyToID("_Rarity");
        public static readonly int SizeId = Shader.PropertyToID("_Size");
        public static readonly int BandId = Shader.PropertyToID("_Band");
        public static readonly int TextTopId = Shader.PropertyToID("_TextTop");
        public static readonly int MotionId = Shader.PropertyToID("_Motion");
        public static readonly int SeedId = Shader.PropertyToID("_Seed");

        public static SO_ColorSet ColorSet(TitleCardStyleSO style) =>
            ThemeManager.LiveOr(style ? style.FallbackColorSet : null);

        public static UIThemeSO Theme(TitleCardStyleSO style) =>
            ThemeManager.Data && ThemeManager.Data.UITheme ? ThemeManager.Data.UITheme : style ? style.FallbackTheme : null;

        /// <summary>Fills a card material's colours for a rarity and a halo family, from the worn colour set.</summary>
        public static void Paint(Material m, SO_ColorSet set, TitleRarity rarity, TitleFamily halo)
        {
            if (!m) return;
            m.SetColor(RimId, TitleCardColors.Rim(set, rarity));
            m.SetColor(FaceId, TitleCardColors.Face(set, rarity));
            m.SetColor(TipId, TitleCardColors.Tip(set));
            m.SetColor(GlowId, TitleCardColors.Glow(set, halo));
            m.SetFloat(RarityId, (int)rarity);
        }

        public static T Make<T>(string name, Transform parent) where T : Component
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            // A RectTransform (or anything the new object already carries) is fetched, not added: AddComponent
            // returns null for a second transform, which left the card's root null (TitleCardView.Show threw).
            var c = go.TryGetComponent(out T existing) ? existing : go.AddComponent<T>();
            if (c is Graphic g) g.raycastTarget = false;
            return c;
        }

        public static TextMeshProUGUI Text(string name, Transform parent, TMP_FontAsset font)
        {
            var t = Make<TextMeshProUGUI>(name, parent);
            if (font) t.font = font;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Ellipsis;
            t.richText = false;
            return t;
        }

        /// <summary>Places a child by its top-left corner, in the parent's units, measured from the parent's top-left.</summary>
        public static void Place(RectTransform rt, float x, float y, float w, float h)
        {
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0f, 1f);
            rt.anchoredPosition = new Vector2(x, -y);
            rt.sizeDelta = new Vector2(Mathf.Max(0f, w), Mathf.Max(0f, h));
        }

        public static void Stretch(RectTransform rt, float outset)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(-outset, -outset);
            rt.offsetMax = new Vector2(outset, outset);
        }

        /// <summary>The family's title type on a text (style and letter spacing).</summary>
        public static void ApplyFamilyType(TextMeshProUGUI text, TitleCardStyleSO style, TitleFamily family)
        {
            var type = style ? style.TypeFor(family) : null;
            text.fontStyle = type?.Style ?? FontStyles.Normal;
            text.characterSpacing = type?.CharacterSpacing ?? 0f;
        }
    }
}
