using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The team set-ups above <see cref="ConfigureSeatLineup"/> (Docs/MENU_REDESIGN_B.md section 259, the Rev 164 E
    /// board): each card deals the AI pilots into teams in one press, and draws the teams it would make as rows
    /// of dots in the teams' colours.
    ///
    /// <para>It is a VIEW. The modal works out what each set-up deals and which one the lobby matches now
    /// (<see cref="Show"/>), and answers <see cref="OnPreset"/>.</para>
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI Kit/Configure Team Presets")]
    public class ConfigureTeamPresets : MonoBehaviour
    {
        /// <summary>One set-up's card. Its words are authored on the label.</summary>
        [Serializable]
        public struct Card
        {
            public Button Button;
            [Tooltip("The picked plate: shown while the lobby's teams are this set-up's.")]
            public Image Picked;
            public TMP_Text Label;
            [Tooltip("The dots, left to right: one per pilot, grouped by team.")]
            public Image[] Dots;
        }

        [Tooltip("The set-ups, in the order the modal deals them (even teams, friends against the AI, you and the AI " +
                 "against your friends).")]
        [SerializeField] private Card[] cards = { };
        [Tooltip("The whole row: dimmed and not pressable for a guest, or with no AI to deal.")]
        [SerializeField] private CanvasGroup group;
        [Tooltip("The row's opacity while it cannot be pressed.")]
        [SerializeField, Range(0f, 1f)] private float lockedAlpha = 0.45f;

        [Header("Dots")]
        [Tooltip("A dot's size, the gap between two dots of one team, and the gap between teams (canvas units).")]
        [SerializeField] private float dotSize = 12f;
        [SerializeField] private float dotGap = 3f;
        [SerializeField] private float teamGap = 8f;

        [Header("Colour")]
        [SerializeField] private SO_ColorSet colorSet;
        [SerializeField] private UIThemeSO theme;

        /// <summary>A set-up was pressed: (its index in the cards).</summary>
        public event Action<int> OnPreset;

        public int Count => cards.Length;

        void Awake()
        {
            for (int i = 0; i < cards.Length; i++)
            {
                if (!cards[i].Button) continue;
                int index = i;
                cards[i].Button.onClick.AddListener(() => OnPreset?.Invoke(index));
            }
        }

        /// <summary>
        /// Draw the set-ups. <paramref name="teams"/>[i] is every pilot's team under set-up i, already grouped by
        /// team; <paramref name="lit"/> is the set-up the lobby matches now (-1: none).
        /// </summary>
        public void Show(IReadOnlyList<IReadOnlyList<Domains>> teams, int lit, bool pressable)
        {
            if (group)
            {
                group.alpha = pressable ? 1f : lockedAlpha;
                group.interactable = pressable;
            }
            var palette = CosmicShore.Gameplay.ThemeManager.LiveOr(colorSet);
            var bright = UITheme.Resolve(theme, UIColorToken.TextLight);
            var quiet = UITheme.Resolve(theme, UIColorToken.NeutralLightest);

            for (int i = 0; i < cards.Length; i++)
            {
                var card = cards[i];
                bool picked = i == lit;
                if (card.Picked) card.Picked.enabled = picked;
                if (card.Label) card.Label.color = picked ? bright : quiet;
                if (card.Button) card.Button.interactable = pressable;

                var deal = teams != null && i < teams.Count ? teams[i] : null;
                float x = 0f;
                for (int d = 0; d < card.Dots.Length; d++)
                {
                    var dot = card.Dots[d];
                    if (!dot) continue;
                    bool shown = deal != null && d < deal.Count;
                    dot.enabled = shown;
                    if (!shown) continue;
                    if (d > 0) x += deal[d] == deal[d - 1] ? dotGap : teamGap;
                    dot.color = palette ? palette.GetDomainSignalColor(deal[d]) : bright;
                    dot.rectTransform.SetInsetAndSizeFromParentEdge(RectTransform.Edge.Left, x, dotSize);
                    x += dotSize;
                }
            }
        }
    }
}
