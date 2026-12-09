using System.Collections;
using CosmicShore.Data;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Diorama game card (Frogma Rev 132 M3, picked by Shombith 2026-11-29: "Lets build m3 + dioroma the screenshots
    /// in the card should be the og one of that level"; Docs/MENU_REDESIGN_B.md section 222.5). The card is three planes:
    /// the level's own picture at the back (the mode's <c>CardBackground</c>, rendered from its arena), the prop in the
    /// middle, the hull in front. When the card opens (<see cref="KitPosterReveal"/>: pointer or pad focus, never touch)
    /// the planes part, and the hull acts out the mode on a loop - bats the ball through the hoop, skims to the crystal,
    /// fires on a rival, ploughs the hedge - from <see cref="CardActLibrarySO"/>.
    ///
    /// <para>Costs nothing at rest: one short coroutine on unscaled time runs only while the card is open (menu screens
    /// other than HOME run at timeScale 0). Fades go through <c>CanvasRenderer.SetAlpha</c>, so the parts keep the
    /// colours their <see cref="KitThemedGraphic"/>s paint from the theme.</para>
    /// </summary>
    [DisallowMultipleComponent]
    public class KitDioramaAct : MonoBehaviour
    {
        [Header("Acts")]
        [Tooltip("Every mode's act and how each kind moves (Tools/Build/author_card_acts.py).")]
        [SerializeField] private CardActLibrarySO library;

        [Header("Planes")]
        [Tooltip("The back plane: the level's picture (the card's art).")]
        [SerializeField] private RectTransform back;
        [Tooltip("The middle plane: the prop, the shots, the panes and the bloom. Stretched over the card.")]
        [SerializeField] private RectTransform mid;
        [Tooltip("The front plane: the hull and the word. Stretched over the card.")]
        [SerializeField] private RectTransform front;

        [Header("Parts")]
        [Tooltip("The hull (GameCard draws the mode's vessel into it).")]
        [SerializeField] private Image hull;
        [Tooltip("The prop the hull acts on.")]
        [SerializeField] private Image target;
        [Tooltip("The ball or bolt slots.")]
        [SerializeField] private Image[] shots = new Image[0];
        [Tooltip("The pane slots of a hedge.")]
        [SerializeField] private Image[] pieces = new Image[0];
        [Tooltip("The soft light that opens where the act lands.")]
        [SerializeField] private Image bloom;
        [Tooltip("The word that rises when the act lands.")]
        [SerializeField] private TMP_Text word;

        [Header("Parting the planes (the board's hover, card units, y up)")]
        [Tooltip("How far the back plane moves when the card is open.")]
        [SerializeField] private Vector2 backShift = new(6f, 3f);
        [Tooltip("How much the back plane grows when the card is open.")]
        [SerializeField] private float backScale = 1.03f;
        [Tooltip("How far the middle plane moves.")]
        [SerializeField] private Vector2 midShift = new(-4f, -2f);
        [Tooltip("How far the front plane moves.")]
        [SerializeField] private Vector2 frontShift = new(-12f, -6f);
        [Tooltip("How much the front plane grows.")]
        [SerializeField] private float frontScale = 1.06f;

        [Header("Beat")]
        [Tooltip("When the hull starts and stops along its path, as fractions of the loop (the board's 8% and 62%).")]
        [SerializeField] private Vector2 hullWindow = new(0.08f, 0.62f);
        [Tooltip("How far the word rises, card units.")]
        [SerializeField] private float wordRise = 22f;
        [Tooltip("How long the bloom shows after the act lands, as a fraction of the loop.")]
        [SerializeField, Range(0.05f, 1f)] private float bloomLength = 0.3f;

        private CardActLibrarySO.Look _look;
        private Vector2 _backRest;
        private bool _backCaptured, _playing, _suppressed;
        private Coroutine _run;

        /// <summary>A locked card plays nothing: the planes still part, the hull stays at rest.</summary>
        public bool Suppressed
        {
            get => _suppressed;
            set
            {
                _suppressed = value;
                if (value) Play(false);
            }
        }

        /// <summary>Sets the card's act from its mode. Call after the hull's sprite is drawn (the rival is that hull).</summary>
        public void Draw(GameModes mode)
        {
            var act = library ? library.ActFor(mode) : null;
            var kind = act?.Kind ?? CardActKind.None;
            _look = library ? library.LookFor(kind) ?? library.LookFor(CardActKind.None) : null;
            if (word) word.text = act?.Word ?? string.Empty;

            var look = _look;
            if (target)
            {
                bool rival = look is { TargetIsRival: true } && hull && hull.sprite;
                target.sprite = rival ? hull.sprite : look?.TargetSprite;
                target.enabled = target.sprite;
                target.rectTransform.localScale = rival ? new Vector3(-1f, 1f, 1f) : Vector3.one;
            }
            for (int i = 0; i < shots.Length; i++)
                if (shots[i])
                {
                    shots[i].sprite = look?.ShotSprite;
                    shots[i].enabled = look != null && look.ShotSprite && i < look.ShotCount && look.ShotPath.Length > 1;
                }
            for (int i = 0; i < pieces.Length; i++)
                if (pieces[i])
                {
                    pieces[i].sprite = look?.PieceSprite;
                    pieces[i].enabled = look != null && look.PieceSprite && i < look.PieceHomes.Length;
                }
            if (!_playing) Pose(0f, false);
        }

        /// <summary>Parts the planes by <paramref name="open"/> (0 at rest, 1 open), eased by the caller.</summary>
        public void SetReveal(float open)
        {
            if (back)
            {
                if (!_backCaptured)
                {
                    _backRest = back.anchoredPosition;
                    _backCaptured = true;
                }
                back.anchoredPosition = _backRest + backShift * (open * UnitScale().x);
                back.localScale = Vector3.one * Mathf.Lerp(1f, backScale, open);
            }
            if (mid) mid.anchoredPosition = midShift * (open * UnitScale().x);
            if (front)
            {
                front.anchoredPosition = frontShift * (open * UnitScale().x);
                front.localScale = Vector3.one * Mathf.Lerp(1f, frontScale, open);
            }
        }

        /// <summary>Starts or stops the act's loop. A stopped act rests: the hull at the start of its path.</summary>
        public void Play(bool on)
        {
            on &= !_suppressed && isActiveAndEnabled && _look != null;
            if (on == _playing) return;
            _playing = on;
            if (on)
                _run ??= StartCoroutine(Run());
            else
            {
                if (_run != null) StopCoroutine(_run);
                _run = null;
                Pose(0f, false);
            }
        }

        private void OnDisable()
        {
            _playing = false;
            _run = null;
            Pose(0f, false);
            SetReveal(0f);
        }

        private IEnumerator Run()
        {
            float period = library ? library.Period : 2.6f;
            float t = 0f;
            while (_playing)
            {
                Pose(t / period % 1f, true);
                yield return null;
                t += Time.unscaledDeltaTime;
            }
            _run = null;
        }

        /// <summary>Card units (y down) per local unit of the planes, from their real size.</summary>
        private Vector2 UnitScale()
        {
            var size = mid ? mid.rect.size : Vector2.zero;
            var reference = library ? library.ReferenceSize : new Vector2(341f, 296f);
            if (size.x <= 0f || size.y <= 0f || reference.x <= 0f || reference.y <= 0f) return Vector2.one;
            return new Vector2(size.x / reference.x, size.y / reference.y);
        }

        private void Place(Graphic g, Vector2 cardPoint, Vector2 size, Vector2 s)
        {
            if (!g) return;
            var rt = g.rectTransform;
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.anchoredPosition = new Vector2(cardPoint.x * s.x, -cardPoint.y * s.y);
            if (size != Vector2.zero) rt.sizeDelta = new Vector2(size.x * s.x, size.y * s.y);
        }

        private static void Fade(Graphic g, float a)
        {
            if (g) g.canvasRenderer.SetAlpha(a);
        }

        /// <summary>Draws the act at <paramref name="u"/> of its loop (0..1). Not playing: the rest pose.</summary>
        private void Pose(float u, bool playing)
        {
            var look = _look;
            if (look == null) return;
            var s = UnitScale();

            // The hull flies its path inside the hull window and holds at the end.
            float hp = playing ? Smooth(Mathf.InverseLerp(hullWindow.x, hullWindow.y, u)) : 0f;
            if (hull) Place(hull, CardActLibrarySO.Sample(look.HullPath, hp), Vector2.zero, s);

            float after = playing ? u - look.Impact : -1f;           // < 0 before the act lands
            float rest = Mathf.Max(1f - look.Impact, 0.01f);
            float e = after < 0f ? 0f : Mathf.Clamp01(after / rest);

            // The prop: pulses when hit, or bursts, or is knocked away.
            if (target && target.enabled)
            {
                Place(target, look.Target + look.TargetFly * e, look.TargetSize, s);
                float scale = 1f, alpha = 1f;
                if (after >= 0f)
                {
                    if (look.TargetBursts)
                    {
                        scale = 1f + 0.6f * e;
                        alpha = 1f - Mathf.Clamp01(e * 3f);
                    }
                    else if (look.TargetFly != Vector2.zero)
                        alpha = 1f - e;
                    else
                        scale = 1f + 0.18f * Mathf.Sin(Mathf.Clamp01(e * 3f) * Mathf.PI);
                }
                var mirror = target.rectTransform.localScale.x < 0f ? -1f : 1f;
                target.rectTransform.localScale = new Vector3(mirror * scale, scale, 1f);
                target.rectTransform.localEulerAngles = new Vector3(0f, 0f, -look.TargetSpin * e);
                Fade(target, alpha);
            }

            // The ball or the volley.
            for (int i = 0; i < shots.Length; i++)
            {
                var shot = shots[i];
                if (!shot || !shot.enabled) continue;
                float start = look.ShotWindow.x + i * look.ShotStagger, end = look.ShotWindow.y + i * look.ShotStagger;
                bool flying = playing && u >= start && u <= end;
                float p = flying ? Mathf.InverseLerp(start, end, u) : 0f;
                Place(shot, CardActLibrarySO.Sample(look.ShotPath, p), look.ShotSize, s);
                Fade(shot, flying ? 1f : 0f);
            }

            // The hedge's panes fly apart.
            for (int i = 0; i < pieces.Length; i++)
            {
                var piece = pieces[i];
                if (!piece || !piece.enabled) continue;
                var fly = i < look.PieceFly.Length ? look.PieceFly[i] : Vector2.zero;
                Place(piece, look.PieceHomes[i] + fly * e, look.PieceSize, s);
                piece.rectTransform.localEulerAngles = new Vector3(0f, 0f, -180f * e * ((i & 1) == 0 ? 1f : -0.6f));
                Fade(piece, 1f - e);
            }

            // The light where it lands, and the word.
            float b = after < 0f ? -1f : after / bloomLength;
            if (bloom)
            {
                Place(bloom, look.Target, new Vector2(90f, 90f), s);
                bool on = b is >= 0f and <= 1f;
                bloom.rectTransform.localScale = Vector3.one * (on ? Mathf.Lerp(0.3f, 2f, b) : 0.3f);
                Fade(bloom, on ? Mathf.Sin(b * Mathf.PI) : 0f);
            }
            if (word)
            {
                Place(word, look.WordAt + Vector2.down * (wordRise * e), Vector2.zero, s);
                Fade(word, after < 0f ? 0f : Mathf.Clamp01(Mathf.Min(e * 6f, (1f - e) * 3f)));
            }
        }

        private static float Smooth(float t) => t * t * (3f - 2f * t);
    }
}
