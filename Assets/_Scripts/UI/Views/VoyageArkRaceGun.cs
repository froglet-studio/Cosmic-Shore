using System;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's start (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30: "after the intro every vessel is held, all
    /// players press Ready, 5-4-3-2-1, then the Arks move"): a band across the middle of the screen with the voyage's name,
    /// what wins, the squad's three routes in order and the Ready button (the style guide's Ruby commit: no way back);
    /// once pressed, how many pilots are still to press; then the count, big, and GO. Every word is an authored
    /// <see cref="VoyageLines"/> Race* line, filled by the run. The run owns the rules (<c>VoyageArkRace</c>); this only
    /// draws them and reports the press.
    /// </summary>
    public sealed class VoyageArkRaceGun : MonoBehaviour
    {
        const int SortingOrder = 20003;      // over the voyage HUD, under the pause chart (24000)
        const float BandY = 330f, BandH = 380f, ButtonW = 360f, ButtonH = 64f;

        VoyageKit _kit;
        RectTransform _band;
        TMP_Text _kicker, _line, _routes, _waiting, _count;
        Button _ready;
        Action _onReady;
        bool _pressed;

        /// <summary>Raise the start band under <paramref name="parent"/>; <paramref name="onReady"/> runs on the press.</summary>
        public static VoyageArkRaceGun Open(Transform parent, VoyageLines lines, string kicker, string line, string routes,
            Action onReady)
        {
            var go = new GameObject("VoyageArkRaceGun", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var gun = go.AddComponent<VoyageArkRaceGun>();
            gun.Build(lines ?? new VoyageLines(), kicker, line, routes, onReady);
            return gun;
        }

        void Build(VoyageLines lines, string kicker, string line, string routes, Action onReady)
        {
            _onReady = onReady;
            _kit = new VoyageKit(VoyageBoardStyleSO.Load(), lines, null);
            var root = VoyageHudColors.Overlay(gameObject, SortingOrder, hits: true);
            var safe = VoyageKit.Node("Safe", root);
            VoyageKit.Stretch(safe);
            safe.gameObject.AddComponent<SafeAreaFitter>().Apply();
            var frame = VoyageKit.Node("Frame", safe);
            VoyageKit.Fit(frame, new Vector2(1920f, 1080f));

            _band = VoyageKit.Node("Band", frame);
            VoyageKit.At(_band, 0f, BandY, 1920f, BandH);
            VoyageKit.Band(_band, VoyageKit.Fade(_kit.Popup, 0.86f), 0.3f);

            _kicker = Place(_kit.Label(_band, 18, _kit.Sub, TextAlignmentOptions.Center), 40f, 34f);
            _kicker.text = kicker ?? string.Empty;
            _line = Place(_kit.Text(_band, 34, _kit.Light, TextAlignmentOptions.Center), 70f, 50f);
            _line.text = line ?? string.Empty;
            _routes = Place(_kit.Text(_band, 22, _kit.Sub, TextAlignmentOptions.Center), 132f, 34f);
            _routes.text = routes ?? string.Empty;

            var button = VoyageKit.Node("Ready", _band);
            VoyageKit.At(button, 960f - ButtonW / 2f, 206f, ButtonW, ButtonH);
            _ready = _kit.Commit(button, lines.RaceReadyKey, lines.RaceReady, Press).button;
            _waiting = Place(_kit.Text(_band, 20, _kit.Sub, TextAlignmentOptions.Center), 290f, 30f);
            _waiting.text = string.Empty;

            _count = Place(_kit.Text(_band, 200, _kit.Light, TextAlignmentOptions.Center), 40f, BandH - 80f);
            _count.text = string.Empty;
            _count.gameObject.SetActive(false);

            if (UnityEngine.EventSystems.EventSystem.current)
                UnityEngine.EventSystems.EventSystem.current.SetSelectedGameObject(_ready.gameObject);
        }

        TMP_Text Place(TMP_Text t, float y, float h)
        {
            VoyageKit.At(t.rectTransform, 80f, y, 1760f, h);
            t.enableWordWrapping = true;
            return t;
        }

        void Press()
        {
            if (_pressed) return;
            _pressed = true;
            _ready.interactable = false;
            _onReady?.Invoke();
        }

        /// <summary>After the press: the line saying how many pilots are still to press (empty shows nothing).</summary>
        public void Waiting(string line)
        {
            if (_waiting) _waiting.text = line ?? string.Empty;
        }

        /// <summary>The count (or GO): the band's words give way to one big figure.</summary>
        public void Count(string figure)
        {
            if (!_count) return;
            _kicker.gameObject.SetActive(false);
            _line.gameObject.SetActive(false);
            _routes.gameObject.SetActive(false);
            _waiting.gameObject.SetActive(false);
            _ready.gameObject.SetActive(false);
            _count.gameObject.SetActive(true);
            _count.text = figure ?? string.Empty;
        }

        public void Close()
        {
            if (this) Destroy(gameObject);
        }
    }
}
