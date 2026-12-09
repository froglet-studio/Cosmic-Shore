using System;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// How the title card draws (Docs/MENU_REDESIGN_B.md 268.7-268.11, card A on the Depth ground): its material, fonts,
    /// art lists, each family's type style and the card's words. Loaded from Resources/Titles/TitleCardStyle. Colours
    /// are not here: they come from the worn colour set (<see cref="TitleCardColors"/>) and the UI theme.
    /// </summary>
    [CreateAssetMenu(fileName = "TitleCardStyle", menuName = "ScriptableObjects/Titles/Title Card Style")]
    public class TitleCardStyleSO : ScriptableObject
    {
        public const string ResourcePath = "Titles/TitleCardStyle";

        [Serializable]
        public class FamilyType
        {
            public TitleFamily Family;
            [Tooltip("The family's title type (Victory Plate, Flight Slant, Combat Stamp, Builder Outline, Collector " +
                     "Spaced, Spirit Soft).")]
            public FontStyles Style = FontStyles.Normal;
            [Tooltip("Letter spacing, in TMP units.")]
            public float CharacterSpacing;
        }

        [Header("Drawing")]
        [Tooltip("The frame and ground (CosmicShore/UI/TitleCard). Every card draws with its own copy.")]
        [SerializeField] Material cardMaterial;
        [Tooltip("The colour set when no colour set is worn yet (the menu before the theme manager wakes).")]
        [SerializeField] SO_ColorSet fallbackColorSet;
        [Tooltip("The UI theme when the theme manager has none (text colours).")]
        [SerializeField] UIThemeSO fallbackTheme;

        [Header("Type")]
        [SerializeField] TMP_FontAsset nameFont;
        [SerializeField] TMP_FontAsset labelFont;
        [SerializeField] FamilyType[] familyTypes = Array.Empty<FamilyType>();

        [Header("Art")]
        [SerializeField] SO_VesselList vessels;
        [SerializeField] SO_ProfileIconList avatars;

        [Header("Layout")]
        [Tooltip("Below this width the card is small: no badges, trackers or kind words (as the boards draw it).")]
        [SerializeField] float smallWidth = 170f;
        [Tooltip("The halo's margin outside the card, as a fraction of the card's width.")]
        [SerializeField] float haloMargin = 0.06f;
        [Tooltip("Motion of the ground and effects (0 still .. 1). Lists of many cards may want them still.")]
        [Range(0f, 1f)] [SerializeField] float motion = 1f;

        [Serializable]
        public class DomainWord
        {
            public Domains Domain;
            public string Name = "";
        }

        [Header("Words")]
        [Tooltip("Each team's name beside its dot.")]
        [SerializeField] DomainWord[] domainWords = Array.Empty<DomainWord>();
        [SerializeField] string youWord = "";
        [SerializeField] string aiWord = "";
        [Tooltip("The line beside the pips, filled with {rarity} and {kind} (\"{rarity} · {kind}\").")]
        [SerializeField] string rarityLine = "";
        [Tooltip("{kind} for a match title.")]
        [SerializeField] string matchKind = "";
        [Tooltip("{kind} for a lifetime title.")]
        [SerializeField] string ladderKind = "";

        public Material CardMaterial => cardMaterial;
        public SO_ColorSet FallbackColorSet => fallbackColorSet;
        public UIThemeSO FallbackTheme => fallbackTheme;
        public TMP_FontAsset NameFont => nameFont;
        public TMP_FontAsset LabelFont => labelFont;
        public SO_VesselList Vessels => vessels;
        public SO_ProfileIconList Avatars => avatars;
        public float SmallWidth => smallWidth;
        public float HaloMargin => haloMargin;
        public float Motion => motion;
        public string YouWord => youWord;
        public string AiWord => aiWord;
        public string RarityLine => rarityLine;
        public string MatchKind => matchKind;
        public string LadderKind => ladderKind;

        static TitleCardStyleSO s_loaded;

        public static TitleCardStyleSO Load()
        {
            if (!s_loaded) s_loaded = Resources.Load<TitleCardStyleSO>(ResourcePath);
            return s_loaded;
        }

        public string DomainName(Domains domain)
        {
            foreach (var w in domainWords)
                if (w != null && w.Domain == domain) return w.Name ?? string.Empty;
            return string.Empty;
        }

        public FamilyType TypeFor(TitleFamily family)
        {
            foreach (var t in familyTypes)
                if (t != null && t.Family == family) return t;
            return null;
        }

        public Sprite AvatarSprite(int avatarId)
        {
            if (!avatars || avatars.ProfileIcons == null) return null;
            foreach (var icon in avatars.ProfileIcons)
                if (icon.Id == avatarId) return icon.IconSprite;
            return null;
        }

        public Sprite HullSprite(VesselClassType vessel)
        {
            if (!vessels || !vessels.TryGetVesselByClass(vessel, out var so, reportMissing: false) || !so) return null;
            return so.PreviewImage ? so.PreviewImage : so.IconActive;
        }
    }
}
