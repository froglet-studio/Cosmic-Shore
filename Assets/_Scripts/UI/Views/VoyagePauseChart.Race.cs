using System.Text;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The pause during an Ark Race (the plan page's race map, confirmed by Shombith 2026-12-01: "A" for the map; the pause
    /// otherwise as Rev 157 drew it, "Everything else including pause menu is good"): the race map across the chart
    /// (<see cref="VoyageRaceChartGraphic"/>, Tollmoor at the left), every Ark in standing order over the left column, and
    /// a legend for the hoops. The race's order is the pause's own action button, as before.
    /// </summary>
    public sealed partial class VoyagePauseChart
    {
        const float RaceRowsY = 96f, RaceRowH = 54f, RaceRowGap = 4f, RaceMarkScale = 1.6f;

        RectTransform _raceRoot, _raceRows, _raceLabels, _raceLegend;
        VoyageRaceChartGraphic _raceMap;
        string _raceRowsKey;
        int _raceLabelsAt = -1;
        readonly StringBuilder _raceKey = new(160);

        void BuildRace()
        {
            _raceRoot = VoyageKit.Node("Race", _frame);
            VoyageKit.At(_raceRoot, 0f, 0f, 1920f, 1080f);
            var lime = _kit.CtaFill;   // Lime, the call to action: the hoop to fly next

            var area = VoyageKit.Node("RaceMap", _raceRoot);
            VoyageKit.At(area, ChartX, ChartY, ChartW, ChartH);
            var edge = VoyageKit.Node("Edge", area);
            VoyageKit.Stretch(edge);
            var outline = edge.gameObject.AddComponent<VoyageOutline>();
            outline.raycastTarget = false;
            outline.Solid(VoyageKit.Fade(_kit.Light, 0.25f));
            var chartRt = VoyageKit.Node("Chart", area);
            VoyageKit.At(chartRt, 24f, 24f, ChartW - 48f, ChartH - 48f);
            _raceMap = chartRt.gameObject.AddComponent<VoyageRaceChartGraphic>();
            _raceMap.raycastTarget = false;
            _raceMap.Vertical = false;
            _raceMap.MarkScale = RaceMarkScale;
            _raceMap.Ink = _kit.Light;
            _raceMap.Mute = VoyageHudColors.Second;
            _raceMap.Ground = _kit.Popup;
            _raceMap.Lime = lime;
            _raceMap.Flora = lime;
            _raceMap.Threat = VoyageHudColors.Threat;
            _raceLabels = VoyageKit.Node("Labels", chartRt);
            _raceLabels.anchorMin = _raceLabels.anchorMax = _raceLabels.pivot = new Vector2(0f, 1f);
            _raceLabels.anchoredPosition = Vector2.zero;
            _raceLabels.sizeDelta = Vector2.zero;

            _raceRows = VoyageKit.Node("Standings", _raceRoot);
            VoyageKit.At(_raceRows, SideX, RaceRowsY, SideW + 40f, RaceRowH * 3f + RaceRowGap * 2f);

            _raceLegend = VoyageKit.Node("RaceLegend", _raceRoot);
            VoyageKit.At(_raceLegend, 960f, LegendY, 900f, 24f);
            VoyageKit.Row(_raceLegend, 10f, TextAnchor.MiddleRight, expandWidth: false);
            RaceLegendItem(lime, 3f, _lines.RaceLegendNext);
            RaceLegendItem(_kit.Light, 1.5f, _lines.RaceLegendHoops);
            RaceLegendItem(Color.clear, 0f, _lines.RaceLegendPassed);
            _raceRoot.gameObject.SetActive(false);
        }

        void RaceLegendItem(Color ring, float width, string words)
        {
            if (string.IsNullOrEmpty(words)) return;
            if (width > 0f)
            {
                var dot = VoyageKit.Node("Hoop", _raceLegend);
                var r = dot.gameObject.AddComponent<VoyageRing>();
                r.Width = width;
                r.raycastTarget = false;
                r.Set(ring, VoyageKit.Clear);
                var le = VoyageKit.Le(dot);
                le.minWidth = le.preferredWidth = le.minHeight = le.preferredHeight = 14f;
            }
            var t = _kit.Text(_raceLegend, 15, VoyageHudColors.Second, TextAlignmentOptions.Left);
            t.text = words;
            t.margin = new Vector4(0f, 0f, 18f, 0f);
            VoyageKit.Le(t).preferredWidth = t.GetPreferredValues(words).x + 18f;
        }

        /// <summary>Shows the race map and standings in place of the HyperSea chart, or puts them away.</summary>
        void ShowRace(bool race, in VoyageObjective o)
        {
            if (_raceRoot.gameObject.activeSelf != race) _raceRoot.gameObject.SetActive(race);
            if (_legend && _legend.gameObject.activeSelf == race) _legend.gameObject.SetActive(!race);
            if (!race)
            {
                _raceRowsKey = null;
                _raceLabelsAt = -1;
                return;
            }
            _raceMap.Chart = o.RaceChart;
            _raceMap.Refresh();
            RaceLabels(o.RaceChart);
            RaceRows(o.RaceStandings);
        }

        /// <summary>The cells' names under them and "You" beside the squad's Ark.</summary>
        void RaceLabels(VoyageRaceChart chart)
        {
            if (chart.Version == _raceLabelsAt) return;
            _raceLabelsAt = chart.Version;
            for (int i = _raceLabels.childCount - 1; i >= 0; i--) Destroy(_raceLabels.GetChild(i).gameObject);
            float r = _raceMap.CellRadius;
            for (int k = 0; k < VoyageRaceChart.Cells; k++)
                RaceLabel(_raceMap.ToLocal(chart.CellAt[k]) + new Vector2(-90f, -r - 6f), 180f, chart.CellName[k],
                    VoyageHudColors.Second, TextAlignmentOptions.Center, false);
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
                if (chart.ArkYou[i])
                    RaceLabel(_raceMap.ToLocal(chart.ArkAt[i]) + new Vector2(-40f, 46f), 80f, _lines.RaceMapYou, _kit.Light,
                        TextAlignmentOptions.Center, true);
        }

        void RaceLabel(Vector2 topLeft, float w, string words, Color color, TextAlignmentOptions align, bool bold)
        {
            if (string.IsNullOrEmpty(words)) return;
            var t = _kit.Text(_raceLabels, 15, color, align);
            if (bold) t.fontStyle = FontStyles.Bold;
            var rt = t.rectTransform;
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
            rt.anchoredPosition = topLeft;
            rt.sizeDelta = new Vector2(w, 22f);
            t.text = words;
        }

        /// <summary>Every Ark in standing order: her colour, place, name, route, hull and the crystals she has banked.</summary>
        void RaceRows(VoyageRaceArkFix[] arks)
        {
            if (arks == null) return;
            _raceKey.Clear();
            foreach (var a in arks)
                _raceKey.Append(a.Name).Append('|').Append(a.Hold).Append('|').Append(Mathf.RoundToInt(a.Hull * 100f)).Append('|')
                    .Append(a.Route).Append('|').Append(a.Out).Append(';');
            string key = _raceKey.ToString();
            if (key == _raceRowsKey) return;
            _raceRowsKey = key;
            for (int i = _raceRows.childCount - 1; i >= 0; i--) Destroy(_raceRows.GetChild(i).gameObject);
            var def = VoyageToyDefinitionSO.Load();
            float outLine = def ? def.ArkRace.OutLine : 0.25f;
            float w = SideW + 40f, y = 0f;
            for (int k = 0; k < arks.Length; k++)
            {
                var a = arks[k];
                var ink = a.Out ? VoyageKit.Fade(_kit.Sub, 0.7f) : _kit.Light;
                var row = VoyageKit.Node("Row", _raceRows);
                VoyageKit.At(row, 0f, y, w, RaceRowH);
                VoyageKit.Block(row, a.You ? VoyageKit.Fade(_kit.Outline, 0.45f) : VoyageKit.Fade(_kit.Light, 0.04f));
                var stripe = VoyageKit.Node("Colour", row);
                VoyageKit.At(stripe, 0f, 0f, 3f, RaceRowH);
                VoyageKit.Block(stripe, a.Out ? VoyageKit.Fade(a.Color, 0.35f) : a.Color);

                var place = Place(_kit.Text(row, 22, ink, TextAlignmentOptions.Left), 16f, 12f, 24f, 30f);
                place.fontStyle = FontStyles.Bold;
                place.text = a.Out ? string.Empty : (k + 1).ToString();
                var name = Place(_kit.Text(row, 15, ink, TextAlignmentOptions.Left), 46f, 7f, 170f, 20f);
                name.overflowMode = TextOverflowModes.Ellipsis;
                name.text = a.Name ?? string.Empty;
                if (a.You) name.fontStyle = FontStyles.Bold;
                var route = Place(_kit.Text(row, 14, a.Out ? ink : VoyageHudColors.Second, TextAlignmentOptions.Left), 46f, 28f, 170f, 18f);
                route.overflowMode = TextOverflowModes.Ellipsis;
                route.text = a.Route ?? string.Empty;

                float hull = Mathf.Clamp01(a.Hull);
                var track = VoyageKit.Node("Hull", row);
                VoyageKit.At(track, 222f, 15f, 90f, 6f);
                VoyageKit.Block(track, VoyageKit.Fade(_kit.Outline, 0.6f));
                var fill = VoyageKit.Node("Fill", track);
                VoyageKit.At(fill, 0f, 0f, 90f * hull, 6f);
                VoyageKit.Block(fill, a.Out ? ink : hull < outLine + 0.1f ? VoyageHudColors.Threat : a.Color);
                var mark = VoyageKit.Node("OutLine", track);
                VoyageKit.At(mark, 90f * outLine - 1f, -4f, 2f, 14f);
                VoyageKit.Block(mark, VoyageHudColors.Threat);
                Place(_kit.Text(row, 14, VoyageHudColors.Second, TextAlignmentOptions.Left), 222f, 27f, 90f, 18f).text =
                    TemplateText.Fill(_lines.RaceBoardHull, "hull", Mathf.RoundToInt(hull * 100f).ToString());

                var gem = Glyph(row, VoyageGlyph.Shape.Gem, ink);
                VoyageKit.At(gem.rectTransform, 328f, 19f, 12f, 16f);
                var hold = Place(_kit.Text(row, 15, ink, TextAlignmentOptions.Left), 346f, 16f, 50f, 22f);
                hold.fontStyle = FontStyles.Bold;
                hold.text = TemplateText.Fill(_lines.RaceBoardHold, "hold", a.Hold.ToString());
                y += RaceRowH + RaceRowGap;
            }
        }
    }
}
