using System.Text;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's plate (Shombith, 2026-11-30: "We should show the Opponent ark's UI as well somewhere"): top right,
    /// where a rival's plate stands in other voyages, while the race runs. One row per Ark in standing order: a bar in its
    /// domain's colour, its name (yours marked), the crystals it has banked, its hull, and under them where it is and what
    /// it is doing. An Ark that is out dims. It reads <see cref="VoyageObjective.RaceStandings"/> and never takes a press.
    /// Every word is the run's, from <see cref="VoyageLines"/>' RaceBoard* lines.
    /// </summary>
    public sealed class VoyageRacePlate : MonoBehaviour
    {
        const int SortingOrder = 20002;
        const float RefreshSeconds = 0.25f, FadeSeconds = 0.25f;
        // The rival plate's place (Frogma Rev 137 ArkMeet), on the 1920 x 1080 frame.
        const float PlateX = 1464f, PlateY = 96f, PlateW = 416f, PadX = 18f, RowH = 50f, HeadH = 34f;

        VoyageKit _kit;
        VoyageLines _lines;
        CanvasGroup _group;
        RectTransform _plate;
        float _nextRefresh, _alpha;
        bool _shown;
        string _drawn;
        readonly StringBuilder _key = new(128);

        public void Configure(VoyageHarbour harbour)
        {
            var content = harbour && harbour.Content ? harbour.Content : VoyageContentSO.Load();
            _lines = content ? content.Lines : new VoyageLines();
            _kit = new VoyageKit(VoyageBoardStyleSO.Load(), _lines, null);
            var go = new GameObject("VoyageRacePlate", typeof(RectTransform));
            go.transform.SetParent(transform, false);
            var root = VoyageHudColors.Overlay(go, SortingOrder, hits: false);
            _group = go.AddComponent<CanvasGroup>();
            _group.alpha = 0f;
            _group.blocksRaycasts = false;
            var safe = VoyageKit.Node("Safe", root);
            VoyageKit.Stretch(safe);
            safe.gameObject.AddComponent<SafeAreaFitter>().Apply();
            var frame = VoyageKit.Node("Frame", safe);
            VoyageKit.Fit(frame, new Vector2(1920f, 1080f));
            _plate = VoyageKit.Node("Plate", frame);
            VoyageKit.At(_plate, PlateX, PlateY, PlateW, HeadH + RowH * 3f);
        }

        void Update()
        {
            _alpha = Mathf.MoveTowards(_alpha, _shown ? 1f : 0f, Time.unscaledDeltaTime / FadeSeconds);
            _group.alpha = _alpha;
            if (Time.unscaledTime < _nextRefresh) return;
            _nextRefresh = Time.unscaledTime + RefreshSeconds;
            var source = VoyageObjective.Source;
            VoyageObjective o = default;
            bool race = source != null && source.TryGetObjective(out o) && o.Goal == VoyageObjective.Kind.ArkRace
                        && o.RaceStandings is { Length: > 0 };
            _shown = race && !VoyageScoreboard.IsOpen && !VoyageIntro.IsPlaying;
            if (!race) return;
            string key = Key(o.RaceStandings);
            if (key == _drawn) return;
            _drawn = key;
            Draw(o.RaceStandings);
        }

        /// <summary>What the plate shows, as text: it redraws only when that changes.</summary>
        string Key(VoyageRaceArkFix[] arks)
        {
            _key.Clear();
            foreach (var a in arks)
                _key.Append(a.Name).Append('|').Append(a.Hold).Append('|').Append(Mathf.RoundToInt(a.Hull * 100f)).Append('|')
                    .Append(a.Where).Append('|').Append(a.Out).Append(';');
            return _key.ToString();
        }

        void Draw(VoyageRaceArkFix[] arks)
        {
            for (int i = _plate.childCount - 1; i >= 0; i--) Destroy(_plate.GetChild(i).gameObject);
            var fill = VoyageKit.Node("Fill", _plate);
            var rule = VoyageKit.Node("Rule", _plate);
            VoyageKit.At(rule, 0f, 0f, PlateW, 2f);
            VoyageKit.Block(rule, VoyageKit.Fade(_kit.Light, 0.6f));
            Text(_kit.Label(_plate, 14, VoyageHudColors.Second), PadX, 8f, PlateW - 2f * PadX, 20f, _lines.RaceBoardKicker);

            float y = HeadH;
            foreach (var a in arks)
            {
                var ink = a.Out ? VoyageKit.Fade(_kit.Sub, 0.7f) : _kit.Light;
                var bar = VoyageKit.Node("Colour", _plate);
                VoyageKit.At(bar, PadX, y + 4f, 4f, RowH - 12f);
                VoyageKit.Block(bar, a.Out ? VoyageKit.Fade(a.Color, 0.35f) : a.Color);

                var name = Text(_kit.Text(_plate, 16, ink, TextAlignmentOptions.Left), PadX + 14f, y, 190f, 22f, a.Name);
                if (a.You) name.fontStyle = FontStyles.Bold;

                var gem = VoyageKit.Node("Gem", _plate);
                VoyageKit.At(gem, PlateW - PadX - 150f, y + 3f, 11f, 15f);
                var g = gem.gameObject.AddComponent<VoyageGlyph>();
                g.Form = VoyageGlyph.Shape.Gem;
                g.color = ink;
                g.raycastTarget = false;
                Text(_kit.Text(_plate, 16, ink, TextAlignmentOptions.Left), PlateW - PadX - 134f, y, 60f, 22f,
                    TemplateText.Fill(_lines.RaceBoardHold, "hold", a.Hold.ToString()));
                Text(_kit.Text(_plate, 14, a.Out ? ink : VoyageHudColors.Second, TextAlignmentOptions.Right), PlateW - PadX - 70f, y + 1f,
                    70f, 20f, TemplateText.Fill(_lines.RaceBoardHull, "hull", Mathf.RoundToInt(Mathf.Clamp01(a.Hull) * 100f).ToString()));
                Text(_kit.Text(_plate, 13, a.Out ? ink : VoyageHudColors.Second, TextAlignmentOptions.Left), PadX + 14f, y + 22f,
                    PlateW - 2f * PadX - 14f, 18f, a.Where);
                y += RowH;
            }
            VoyageKit.At(fill, 0f, 0f, PlateW, y + 4f);
            VoyageKit.Block(fill, VoyageKit.Fade(_kit.Popup, 0.78f));
            fill.SetAsFirstSibling();
        }

        static TMP_Text Text(TMP_Text t, float x, float y, float w, float h, string words)
        {
            VoyageKit.At(t.rectTransform, x, y, w, h);
            t.overflowMode = TextOverflowModes.Ellipsis;
            t.text = words ?? string.Empty;
            return t;
        }
    }
}
