using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The title card's colours, every one read from the worn colour set (the LOCKED colour-set rule;
    /// Docs/MENU_REDESIGN_B.md 268.9, Rev 184: rarity is a colour-set domain). Rarity rim and face: Common steel (Blue's
    /// rim with its colour taken down) over Blue's face in shadow, Rare Blue over Blue's face, Epic Jade over Jade's
    /// face, Legendary Fire (the danger rim) with Gold's rim at the hot tips, over Blue's face in deeper shadow (Fire has
    /// no face field yet; colour_sets.json "open"). The family halo outside the card: Victory Gold, Flight Jade, Combat
    /// Fire, Builder Blue, Collector Blue lifted, Spirit Ruby (Lime is kept out: feedback queue #21). Pure.
    /// </summary>
    public static class TitleCardColors
    {
        // A face is a dark ground under white words: no channel above this (the Nocturne night line, about L 0.40).
        const float FaceCeiling = 0.32f;

        public static Color Rim(SO_ColorSet set, TitleRarity rarity)
        {
            if (!set) return default;
            switch (rarity)
            {
                case TitleRarity.Rare: return set.GetDomainSignalColor(Domains.Blue);
                case TitleRarity.Epic: return set.GetDomainSignalColor(Domains.Jade);
                case TitleRarity.Legendary: return Fire(set);
                default:
                {
                    var blue = set.GetDomainSignalColor(Domains.Blue);
                    float grey = blue.r * 0.2126f + blue.g * 0.7152f + blue.b * 0.0722f;
                    return Color.Lerp(new Color(grey, grey, grey, 1f), blue, 0.3f);
                }
            }
        }

        public static Color Face(SO_ColorSet set, TitleRarity rarity)
        {
            if (!set) return Color.black;
            var blue = Body(set, Domains.Blue);
            return rarity switch
            {
                TitleRarity.Common => Night(Color.Lerp(blue, Grey(blue), 0.5f), 0.75f),
                TitleRarity.Rare => Night(blue, 1f),
                TitleRarity.Epic => Night(Body(set, Domains.Jade), 1f),
                _ => Night(blue, 0.6f),
            };
        }

        /// <summary>Legendary's hot tips: Gold's rim.</summary>
        public static Color Tip(SO_ColorSet set) => set ? set.GetDomainSignalColor(Domains.Gold) : Color.white;

        public static Color Glow(SO_ColorSet set, TitleFamily family)
        {
            if (!set) return default;
            return family switch
            {
                TitleFamily.Victory => set.GetDomainSignalColor(Domains.Gold),
                TitleFamily.Flight => set.GetDomainSignalColor(Domains.Jade),
                TitleFamily.Combat => Fire(set),
                TitleFamily.Builder => set.GetDomainSignalColor(Domains.Blue),
                TitleFamily.Collector => Color.Lerp(set.GetDomainSignalColor(Domains.Blue), Color.white, 0.45f),
                _ => set.GetDomainSignalColor(Domains.Ruby),
            };
        }

        /// <summary>A domain's dot on the card (the pilot's team).</summary>
        public static Color DomainDot(SO_ColorSet set, Domains domain) => set ? set.GetDomainSignalColor(domain) : default;

        // Fire is the danger rim; a set that authors none falls back to Ruby, so the card never goes black.
        static Color Fire(SO_ColorSet set)
        {
            var c = set.GetDangerSignalColor();
            return c.a > 0f ? c : set.GetDomainSignalColor(Domains.Ruby);
        }

        static Color Body(SO_ColorSet set, Domains domain) =>
            set.TryGetColorSetByDomain(domain, out var colours) && colours != null ? colours.OutsideBlockColor : Color.black;

        static Color Grey(Color c)
        {
            float g = c.r * 0.2126f + c.g * 0.7152f + c.b * 0.0722f;
            return new Color(g, g, g, 1f);
        }

        // The colour taken into the night: its hue kept, its brightest channel at most FaceCeiling * k.
        static Color Night(Color c, float k)
        {
            float peak = Mathf.Max(c.r, Mathf.Max(c.g, c.b));
            float ceiling = FaceCeiling * k;
            float scale = peak > ceiling ? ceiling / peak : 1f;
            return new Color(c.r * scale, c.g * scale, c.b * scale, 1f);
        }
    }
}
