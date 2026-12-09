using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// One pilot on the title scoreboard (Rev 186 "Score", Docs/MENU_REDESIGN_B.md 268.11): the place and the score
    /// above, the pilot's title card in the middle (turned to this match's title), and what earned it and how often
    /// under it. <see cref="ScoreboardTitleCards"/> spawns one per pilot, sizes it and starts its flip.
    /// </summary>
    public class ScoreboardTitleColumn : MonoBehaviour
    {
        [Header("Parts")]
        [Tooltip("The place (1st, 2nd ...), in the pilot's team colour.")]
        [SerializeField] private TMP_Text placeText;
        [Tooltip("The pilot's score as the mode's rule wrote it.")]
        [SerializeField] private TMP_Text scoreText;
        [Tooltip("Where the title card is drawn; it flips in about its centre.")]
        [SerializeField] private RectTransform cardHost;
        [Tooltip("What earned the title (\"Longest drift, 6.9 s\").")]
        [SerializeField] private TMP_Text reasonText;
        [Tooltip("How often this pilot has earned it, and its rarity (\"12th time: Rare\").")]
        [SerializeField] private TMP_Text countText;

        [Header("Layout")]
        [Tooltip("Units above the card for the place and the score.")]
        [SerializeField, Min(0f)] private float headHeight = 44f;
        [Tooltip("Units under the card for the reason and the count.")]
        [SerializeField, Min(0f)] private float footHeight = 60f;
        [Tooltip("Units between the card and the lines above and under it.")]
        [SerializeField, Min(0f)] private float gap = 10f;
        [Tooltip("The winner's place and score, in units; everyone else's are scaled by their card width.")]
        [SerializeField, Min(1f)] private float winnerPlaceSize = 30f;
        [SerializeField, Min(1f)] private float placeSize = 24f;

        [Header("Flip")]
        [Tooltip("Seconds the card takes to turn from edge-on to face-on (the board's .7 s).")]
        [SerializeField, Min(0f)] private float flipDuration = 0.7f;
        [SerializeField] private KitEase flipEase = KitEase.OutQuint;

        float _clock = -1f, _delay;

        public RectTransform CardHost => cardHost;
        public float HeadHeight => headHeight;
        public float FootHeight => footHeight;
        public float Gap => gap;

        /// <summary>The words of the column. Empty strings show nothing.</summary>
        public void Bind(string place, Color placeColor, string score, bool winner, string reason, string count)
        {
            Set(placeText, place);
            if (placeText)
            {
                placeText.color = placeColor;
                placeText.fontSize = winner ? winnerPlaceSize : placeSize;
            }
            Set(scoreText, score);
            if (scoreText) scoreText.fontSize = winner ? winnerPlaceSize : placeSize;
            Set(reasonText, reason);
            Set(countText, count);
        }

        static void Set(TMP_Text text, string value)
        {
            if (!text) return;
            text.text = value ?? string.Empty;
            text.gameObject.SetActive(!string.IsNullOrEmpty(value));
        }

        /// <summary>Sizes the column round a card of <paramref name="cardWidth"/> x <paramref name="cardHeight"/>, its
        /// card's foot on <paramref name="baseline"/> (units down from the top of the row) so the cards share a floor.</summary>
        public void Place(float x, float baseline, float cardWidth, float cardHeight)
        {
            var rt = (RectTransform)transform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
            float top = baseline - cardHeight - gap - headHeight;
            rt.anchoredPosition = new Vector2(x, -top);
            rt.sizeDelta = new Vector2(cardWidth, headHeight + gap + cardHeight + gap + footHeight);
            if (!cardHost) return;
            cardHost.anchorMin = cardHost.anchorMax = new Vector2(0.5f, 1f);
            cardHost.pivot = new Vector2(0.5f, 0.5f);
            cardHost.sizeDelta = new Vector2(cardWidth, cardHeight);
            cardHost.anchoredPosition = new Vector2(0f, -(headHeight + gap + cardHeight * 0.5f));
        }

        /// <summary>Holds the card edge-on, then turns it face-on after <paramref name="delay"/> seconds.</summary>
        public void Flip(float delay)
        {
            _delay = delay;
            _clock = 0f;
            Apply(0f);
        }

        /// <summary>Ends the flip with the card face-on.</summary>
        public void FinishFlip()
        {
            _clock = -1f;
            Apply(1f);
        }

        void OnDisable() => FinishFlip();

        void Update()
        {
            if (_clock < 0f) return;
            _clock += Time.unscaledDeltaTime;
            float t = flipDuration <= 0f ? 1f : (_clock - _delay) / flipDuration;
            if (t >= 1f) { FinishFlip(); return; }
            Apply(Mathf.Max(0f, t));
        }

        void Apply(float t)
        {
            if (!cardHost) return;
            cardHost.localRotation = Quaternion.Euler(0f, FlipAngle(KitMotion.Ease(flipEase, t)), 0f);
        }

        /// <summary>The card's turn, in degrees about y, at eased progress <paramref name="e"/>: 90 (edge-on) to 0.</summary>
        public static float FlipAngle(float e) => 90f * (1f - Mathf.Clamp01(e));
    }
}
