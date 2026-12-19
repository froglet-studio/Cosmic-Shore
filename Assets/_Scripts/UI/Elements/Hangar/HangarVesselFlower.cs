using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The vessel's flower on a Hangar card (Loop Atlas P8, loop <c>arc.flower</c>): three petals, one per element game of
    /// the hull - Time, Charge, Mass-Space - each lit once the player has won a game of that kind in this hull at
    /// Intensity 3 or above (<see cref="VesselFlowerRules"/>, saved by <see cref="VesselFlower"/>). The petal shape is the
    /// vessel HUD's own (the element petal sprites of the fleet's one <see cref="ElementalBarsConfigSO"/>, laid out by
    /// <see cref="ElementalBarsView.ConfigurePetal"/>'s rule), turned 120 degrees apart instead of 72, so the card teaches the
    /// same shape the HUD does.
    ///
    /// <para>Colours are chrome tokens (Docs/UI_STYLE_GUIDE.md section 1; elements carry no colour): a lit petal wears
    /// <see cref="litToken"/>, a dim one <see cref="dimToken"/>. Built in code under the card by <see cref="Ensure"/>, so the
    /// generated tile prefab needs no new child; it writes its colours when the card is configured, never per frame.</para>
    /// </summary>
    public sealed class HangarVesselFlower : MonoBehaviour
    {
        [Tooltip("A lit petal's colour role (the worn colour set's, else the authored theme's).")]
        [SerializeField] private UIColorToken litToken = UIColorToken.TextLight;
        [Tooltip("A petal not lit yet.")]
        [SerializeField] private UIColorToken dimToken = UIColorToken.InactiveLight;
        [Tooltip("The chrome theme. Unwired falls back to the authored section 11 values.")]
        [SerializeField] private UIThemeSO theme;

        /// <summary>The flower's side in the card's units, and its inset from the card's lower-right corner. The tile's
        /// name and status lines end 30 units short of its right edge (HangarVesselTile.prefab), which leaves this corner.</summary>
        const float Size = 26f;
        const float Inset = 6f;

        /// <summary>The HUD's petal turned 120 degrees apart: one petal per element game.</summary>
        const float PetalSpacing = 360f / 3f;

        Image[] _petals;

        /// <summary>The flower in <paramref name="card"/>'s lower-right corner, made once and reused.</summary>
        public static HangarVesselFlower Ensure(RectTransform card)
        {
            if (!card) return null;
            var existing = card.GetComponentInChildren<HangarVesselFlower>(true);
            if (existing) return existing;

            var go = new GameObject("VesselFlower", typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(card, false);
            rt.anchorMin = rt.anchorMax = new Vector2(1f, 0f);
            rt.pivot = new Vector2(1f, 0f);
            rt.anchoredPosition = new Vector2(-Inset, Inset);
            rt.sizeDelta = new Vector2(Size, Size);

            var flower = go.AddComponent<HangarVesselFlower>();
            flower.Build();
            return flower;
        }

        void Build()
        {
            var bars = Resources.Load<ElementalBarsConfigSO>(ElementalBarsConfigSO.ResourcePath);
            var petals = VesselFlowerRules.Petals;
            _petals = new Image[petals.Length];
            for (int i = 0; i < petals.Length; i++)
            {
                var go = new GameObject($"Petal{i}_{petals[i]}", typeof(RectTransform), typeof(Image));
                go.transform.SetParent(transform, false);
                var img = go.GetComponent<Image>();
                var sprite = bars ? bars.GetPetalSprite(SpriteElement(petals[i])) : null;
                ElementalBarsView.ConfigurePetal(img, sprite, 0);
                img.rectTransform.localRotation = Quaternion.Euler(0f, 0f, -PetalSpacing * i);
                img.enabled = sprite;
                _petals[i] = img;
            }
        }

        /// <summary>The HUD petal each petal borrows: its element's, and Mass's for the merged Mass-Space petal.</summary>
        static Element SpriteElement(ArcadeCategory petal) => petal switch
        {
            ArcadeCategory.Time => Element.Time,
            ArcadeCategory.Charge => Element.Charge,
            _ => Element.Mass,
        };

        /// <summary>Lights the petals <paramref name="hull"/> has earned on this account and dims the rest.</summary>
        public void Set(VesselClassType hull)
        {
            if (_petals == null) return;
            var stats = UGSStatsManager.Instance;
            var petals = VesselFlowerRules.Petals;
            for (int i = 0; i < _petals.Length; i++)
            {
                if (!_petals[i]) continue;
                bool lit = stats && stats.HasPetal(hull.ToString(), petals[i]);
                _petals[i].color = UITheme.Resolve(theme, lit ? litToken : dimToken);
            }
        }
    }
}
