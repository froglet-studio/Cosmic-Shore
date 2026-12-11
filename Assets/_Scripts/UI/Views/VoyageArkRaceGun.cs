using System;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using DG.Tweening;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's start, drawn as the arcade and arena games draw theirs (Shombith, 2026-11-30: "the ready button UI
    /// should be the same as arena or arcade games"; Docs/MENU_REDESIGN_B.md 22.2, <see cref="CountdownTimer"/>):
    /// <list type="bullet">
    /// <item>Ready: the Commit button (the style guide's Ruby: no way back), the A keycap and READY, 300 x 76, just under
    /// the middle of the screen, with one Body-small line under it; once pressed, that line says how many pilots are still
    /// to press.</item>
    /// <item>The count: 3, 2, 1 in Light and GO in the call-to-action green, in Aldrich, in a hex that fills through each
    /// beat. Each beat rises from 0.7 to a 1.08 overshoot, settles, holds and leaves at 1.3 as it fades; at GO the hex
    /// bursts and a ring leaves it.</item>
    /// </list>
    /// Every word is an authored <see cref="VoyageLines"/> Race* line. The run owns the rules and the clock
    /// (<c>VoyageArkRace</c>); this only draws each beat it is handed and reports the press.
    /// </summary>
    public sealed class VoyageArkRaceGun : MonoBehaviour
    {
        const int SortingOrder = 20003;      // over the voyage HUD, under the pause chart (24000)
        const float ButtonW = 300f, ButtonH = 76f, ButtonY = 540f + 120f - ButtonH / 2f, HintGap = 14f;
        const float NumberSize = 168f, GoSize = 132f, HexSize = 300f, Beat = 1f;
        const float HexFillAlpha = 0.26f;

        VoyageKit _kit;
        RectTransform _frame, _button, _beatRt;
        TMP_Text _hint, _held, _beat;
        Button _ready;
        LoadCrystalGraphic _hex, _ring;
        CanvasGroup _hexGroup;
        Action _onReady;
        bool _pressed;
        Sequence _seq;

        /// <summary>Raise the Ready button under <paramref name="parent"/>; <paramref name="onReady"/> runs on the press.</summary>
        public static VoyageArkRaceGun Open(Transform parent, VoyageLines lines, Action onReady)
        {
            var go = new GameObject("VoyageArkRaceGun", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var gun = go.AddComponent<VoyageArkRaceGun>();
            gun.Build(lines ?? new VoyageLines(), onReady);
            return gun;
        }

        void Build(VoyageLines lines, Action onReady)
        {
            _onReady = onReady;
            var style = VoyageBoardStyleSO.Load();
            _kit = new VoyageKit(style, lines, null);
            var root = VoyageHudColors.Overlay(gameObject, SortingOrder, hits: true);
            var safe = VoyageKit.Node("Safe", root);
            VoyageKit.Stretch(safe);
            safe.gameObject.AddComponent<SafeAreaFitter>().Apply();
            _frame = VoyageKit.Node("Frame", safe);
            VoyageKit.Fit(_frame, new Vector2(1920f, 1080f));

            // Ready, as the arcade's (a Commit KitButton): a flat Ruby plate, the on-commit white keycap and words.
            _button = VoyageKit.Node("Ready", _frame);
            VoyageKit.At(_button, 960f - ButtonW / 2f, ButtonY, ButtonW, ButtonH);
            _ready = _kit.Plated(_button, _kit.CommitFill, false, out _, out _);
            var colors = _ready.colors;
            colors.disabledColor = VoyageKit.Fade(Color.white, 0.5f);
            _ready.colors = colors;
            var words = _kit.KeyedLabel(_button, lines.RaceReadyKey, lines.RaceReady, _kit.CommitText);
            words.fontSize = 22f;
            _ready.onClick.AddListener(Press);

            _hint = _kit.Text(_frame, 16, VoyageHudColors.Second, TextAlignmentOptions.Center);
            VoyageKit.At(_hint.rectTransform, 560f, ButtonY + ButtonH + HintGap, 800f, 24f);
            _hint.text = lines.RaceReadyHint ?? string.Empty;
            // The start (Rev 157 A): every vessel is held at the line until GO.
            _held = _kit.Text(_frame, 14, VoyageHudColors.Second, TextAlignmentOptions.Center);
            VoyageKit.At(_held.rectTransform, 560f, ButtonY + ButtonH + HintGap + 26f, 800f, 22f);
            _held.text = lines.RaceHeldLine ?? string.Empty;

            // The count, centred: the hex it sits in, the ring GO sends out, the beat itself.
            var hexRt = VoyageKit.Node("Hex", _frame);
            VoyageKit.At(hexRt, 960f - HexSize / 2f, 540f - HexSize / 2f, HexSize, HexSize);
            _hexGroup = hexRt.gameObject.AddComponent<CanvasGroup>();
            _hexGroup.alpha = 0f;
            _hex = hexRt.gameObject.AddComponent<LoadCrystalGraphic>();
            _hex.raycastTarget = false;
            var fill = UITheme.Resolve(null, UIColorToken.TextLight);
            fill.a *= HexFillAlpha;
            _hex.SetFill(fill);
            _hex.Outline = VoyageKit.Fade(_kit.Light, 0.8f);
            _hex.Level = 0f;

            var ringRt = VoyageKit.Node("GoRing", _frame);
            VoyageKit.At(ringRt, 960f - HexSize / 2f, 540f - HexSize / 2f, HexSize, HexSize);
            _ring = ringRt.gameObject.AddComponent<LoadCrystalGraphic>();
            _ring.raycastTarget = false;
            _ring.SetFill(Color.clear);
            _ring.Spokes = false;
            _ring.Outline = UITheme.Resolve(null, UIColorToken.Cta);
            _ring.color = new Color(1f, 1f, 1f, 0f);

            _beatRt = VoyageKit.Node("Beat", _frame);
            VoyageKit.At(_beatRt, 960f - 400f, 540f - 120f, 800f, 240f);
            _beat = _kit.Text(_beatRt, NumberSize, _kit.Light, TextAlignmentOptions.Center);
            VoyageKit.Stretch(_beat.rectTransform);
            if (style && style.DisplayFont)
            {
                _beat.font = style.DisplayFont;
                _beat.fontSharedMaterial = style.DisplayFont.material;
            }
            _beat.enableAutoSizing = false;
            _beat.overflowMode = TextOverflowModes.Overflow;
            _beat.text = string.Empty;

            if (UnityEngine.EventSystems.EventSystem.current)
                UnityEngine.EventSystems.EventSystem.current.SetSelectedGameObject(_ready.gameObject);
        }

        void Press()
        {
            if (_pressed) return;
            _pressed = true;
            _ready.interactable = false;
            _onReady?.Invoke();
        }

        /// <summary>After the press: the line under the button says how many pilots are still to press (empty shows
        /// nothing), as the arcade's waiting state.</summary>
        public void Waiting(string line)
        {
            if (_button) _button.gameObject.SetActive(false);
            if (_hint) _hint.text = line ?? string.Empty;
        }

        /// <summary>One beat of the count (3, 2, 1), or GO when <paramref name="go"/>: the button and its line give way to
        /// the beat in its hex.</summary>
        public void Count(string figure, bool go)
        {
            if (!_beat) return;
            if (_button) _button.gameObject.SetActive(false);
            if (_hint) _hint.gameObject.SetActive(false);
            if (_held) _held.gameObject.SetActive(false);
            _seq?.Kill();
            _seq = DOTween.Sequence().SetUpdate(true);

            _beat.text = figure ?? string.Empty;
            _beat.fontSize = go ? GoSize : NumberSize;
            var c = UITheme.Resolve(null, go ? UIColorToken.Cta : UIColorToken.TextLight);
            c.a = 0f;
            _beat.color = c;
            var t = _beatRt;
            t.localScale = Vector3.one * 0.7f;
            float rise = Beat * 0.25f, settle = Beat * 0.2f, leave = Beat * 0.15f;
            float hold = Mathf.Max(0f, Beat - rise - settle - leave);
            _seq.Append(_beat.DOFade(1f, rise));
            _seq.Join(t.DOScale(1.08f, rise).SetEase(Ease.OutCubic));
            _seq.Append(t.DOScale(1f, settle).SetEase(Ease.OutQuad));
            _seq.AppendInterval(hold);
            _seq.Append(_beat.DOFade(0f, leave));
            _seq.Join(t.DOScale(1.3f, leave).SetEase(Ease.InQuad));

            var hexT = _hex.rectTransform;
            if (go)
            {
                // GO: the hex bursts outward and the ring leaves it, so GO stands free.
                float burst = Beat * 0.42f;
                hexT.DOKill();
                _hexGroup.DOKill();
                hexT.DOScale(1.45f, burst).SetEase(Ease.InCubic).SetUpdate(true);
                _hexGroup.DOFade(0f, burst).SetUpdate(true);
                var rc = _ring.color;
                rc.a = 1f;
                _ring.color = rc;
                _ring.rectTransform.localScale = Vector3.one;
                _ring.rectTransform.DOScale(3.4f, Beat * 0.9f).SetEase(Ease.OutCubic).SetUpdate(true);
                _ring.DOFade(0f, Beat * 0.9f).SetUpdate(true);
                return;
            }
            // A number: the hex opens in with the first beat and fills through each one.
            if (_hexGroup.alpha < 0.99f)
            {
                hexT.localScale = Vector3.one * 0.7f;
                hexT.DOScale(1f, Beat * 0.4f).SetEase(Ease.OutCubic).SetUpdate(true);
                _hexGroup.DOFade(1f, Beat * 0.4f).SetUpdate(true);
            }
            _hex.Level = 0f;
            _seq.Insert(0f, DOVirtual.Float(0f, 1f, Beat * 0.97f, v => { if (_hex) _hex.Level = v; }).SetEase(Ease.Linear));
        }

        public void Close()
        {
            if (this) Destroy(gameObject);
        }

        void OnDestroy()
        {
            _seq?.Kill();
            if (_hex) _hex.rectTransform.DOKill();
            if (_hexGroup) _hexGroup.DOKill();
            if (_ring)
            {
                _ring.DOKill();
                _ring.rectTransform.DOKill();
            }
        }
    }
}
