using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The voyage page's map, Frogma Rev 152 B "Stop by stop" (Docs/MENU_REDESIGN_B.md section 244; Shombith, 2026-11-29:
    /// "it should show the actual location where we are travelling and this is where we brief the player"):
    /// <list type="bullet">
    /// <item>the live HyperSea map itself, lent by the quay (<see cref="VoyageSeaPage.Lend"/>), first framed on the whole
    /// course while the route draws in (<see cref="VoyageQuayRoute"/>), then flown to each stop in turn, closer in;</item>
    /// <item>Previous / Next stop under it (LB / RB) with a bar per stop, the stop's count and name top left, and the pilot
    /// at the map's foot saying the stop's own line;</item>
    /// <item>what the sea holds at the picked difficulty, on the map (Shombith: "if they get a rival ark that shows up in
    /// the map and is informed by the pilot as well"): Rough (4-6) puts hunting packs at the stop before the destination,
    /// Deadly (7-9) a rival crew's Ark too, with its dotted course to the same place, and the pilot warns of it at every
    /// stop.</item>
    /// </list>
    /// Every word is <see cref="VoyageQuaySO"/>'s. The map takes no press here: the page steps it.
    /// </summary>
    public sealed class VoyageBriefChart
    {
        // Rev 152 B, in its own units: the map 880 x 560, the buttons 44 tall under it.
        public const float Width = 880f, Height = 560f;
        const float FlyAfter = 0.35f, SaysFade = 0.45f, ChipPad = 12f;
        const float FaceSize = 64f, SaysPad = 16f, SaysHeight = 122f;
        const float PackGlyph = 22f, RivalMark = 18f;
        const int MaxStops = 8;

        readonly VoyageBoard _board;
        readonly VoyageKit _kit;
        readonly RectTransform _root, _slot, _over;
        readonly VoyageQuayRoute _route;
        readonly CanvasGroup _says;
        readonly TMP_Text _chipCount, _chipName, _saysHead, _say, _warn, _packName, _rivalName;
        readonly Image _face;
        readonly VoyageRing _warnMark, _rivalArk;
        readonly VoyageGlyph _pack0, _pack1;
        readonly VoyageChartLine _rivalLine;
        readonly RectTransform _chip;
        readonly List<TMP_Text> _names = new();
        readonly List<Image> _dots = new();
        readonly Button _prev, _next;
        readonly RectTransform _dotRow;

        VoyageMapGraphic _map;
        VoyageBoard.Offer _offer;
        VoyageQuaySO _words;
        string _pilot, _rival, _packPlace;
        int _stop = -1, _section;
        float _shownAt, _saysAt = -1f, _stopLy;
        Vector2 _target;
        float _targetLy;
        readonly List<Vector2> _rivalSeen = new(2) { Vector2.zero, Vector2.zero };
        Vector2 _rivalFrom, _rivalTo;

        public VoyageBriefChart(VoyageBoard board, VoyageKit kit, RectTransform figure, RectTransform buttons)
        {
            _board = board;
            _kit = kit;
            _root = figure;
            _root.gameObject.AddComponent<KitRectMask2D>();
            // The lent map lies here, under everything else; it takes no press (the page steps it).
            _slot = VoyageKit.Node("Map", _root);
            VoyageKit.Stretch(_slot);
            var still = _slot.gameObject.AddComponent<CanvasGroup>();
            still.blocksRaycasts = false;
            still.interactable = false;
            _over = VoyageKit.Node("Over", _root);
            VoyageKit.Stretch(_over);

            // The rival's course and Ark, and the packs, under the route.
            var dangers = Node("Dangers", _over);
            VoyageKit.Stretch(dangers);
            var line = Node("RivalCourse", dangers);
            VoyageKit.Stretch(line);
            _rivalLine = line.gameObject.AddComponent<VoyageChartLine>();
            _rivalArk = Mark("RivalArk", dangers, true);
            _rivalName = Name(dangers, 14f);
            _pack0 = Glyph("Pack0", dangers);
            _pack1 = Glyph("Pack1", dangers);
            _packName = Name(dangers, 14f);

            _route = new VoyageQuayRoute(kit, _over) { Named = false };
            var names = Node("StopNames", _over);
            VoyageKit.Stretch(names);
            for (int i = 0; i < MaxStops; i++)
            {
                var t = Name(names, 14f);
                t.characterSpacing = 10f;
                _names.Add(t);
            }

            // Top left: Stop n of N and its name, on a quiet plate.
            _chip = Node("Stop", _over);
            VoyageKit.At(_chip, 12f, 10f, 360f, 32f);
            var ground = Node("Ground", _chip);
            VoyageKit.Le(ground).ignoreLayout = true;
            VoyageKit.Stretch(ground);
            VoyageKit.Block(ground, VoyageKit.Fade(_kit.Popup, 0.82f));
            var row = VoyageKit.Row(_chip, 10f);
            row.padding = new RectOffset((int)ChipPad, (int)ChipPad, 0, 0);
            row.childForceExpandHeight = true;
            // As wide as its words.
            _chip.gameObject.AddComponent<ContentSizeFitter>().horizontalFit = ContentSizeFitter.FitMode.PreferredSize;
            _chipCount = _kit.Label(_chip, 13f, _kit.Light);
            _chipName = _kit.Text(_chip, 13f, VoyageHudColors.Second, TextAlignmentOptions.Left);
            _chipCount.overflowMode = _chipName.overflowMode = TextOverflowModes.Overflow;

            // The pilot at the map's foot: their face, who and where, the stop's line, and the warning.
            var says = Node("Says", _over);
            says.anchorMin = Vector2.zero;
            says.anchorMax = new Vector2(1f, 0f);
            says.pivot = new Vector2(0.5f, 0f);
            says.sizeDelta = new Vector2(-2f * SaysPad, SaysHeight);
            says.anchoredPosition = new Vector2(0f, SaysPad);
            _says = says.gameObject.AddComponent<CanvasGroup>();
            _says.blocksRaycasts = false;
            VoyageKit.Block(says, VoyageKit.Fade(_kit.Popup, 0.86f));
            var inset = Node("Inset", says);
            inset.anchorMin = Vector2.zero;
            inset.anchorMax = new Vector2(0f, 1f);
            inset.pivot = new Vector2(0f, 0.5f);
            inset.sizeDelta = new Vector2(2f, 0f);
            VoyageKit.Block(inset, VoyageKit.Fade(_kit.Light, 0.7f));
            var face = Node("Face", says);
            face.anchorMin = face.anchorMax = face.pivot = new Vector2(0f, 0.5f);
            face.sizeDelta = new Vector2(FaceSize, FaceSize);
            face.anchoredPosition = new Vector2(18f, 0f);
            _face = VoyageKit.CoverBox(face);
            var words = Node("Words", says);
            VoyageKit.Stretch(words);
            words.offsetMin = new Vector2(18f + FaceSize + 16f, 12f);
            words.offsetMax = new Vector2(-18f, -12f);
            var col = VoyageKit.Column(words, 6f, TextAnchor.MiddleLeft);
            col.childForceExpandHeight = false;
            _saysHead = _kit.Label(words, 12f, _kit.Sub);
            _say = _kit.Text(words, 19f, _kit.Light, TextAlignmentOptions.Left);
            _say.textWrappingMode = TextWrappingModes.Normal;
            _say.overflowMode = TextOverflowModes.Ellipsis;
            VoyageKit.Le(_say).preferredHeight = 50f;
            var warnRow = Node("Warn", words);
            VoyageKit.Row(warnRow, 10f, TextAnchor.UpperLeft);
            var warnBox = Node("Mark", warnRow);
            var le = VoyageKit.Le(warnBox);
            le.preferredWidth = le.minWidth = 12f;
            le.preferredHeight = le.minHeight = 20f;
            var warnDot = Node("Diamond", warnBox);
            warnDot.anchorMin = warnDot.anchorMax = warnDot.pivot = new Vector2(0.5f, 0.5f);
            warnDot.sizeDelta = new Vector2(11f, 11f);
            _warnMark = warnDot.gameObject.AddComponent<VoyageRing>();
            _warnMark.Diamond = true;
            _warnMark.raycastTarget = false;
            _warn = _kit.Text(warnRow, 16f, VoyageHudColors.Gold, TextAlignmentOptions.Left);
            _warn.textWrappingMode = TextWrappingModes.Normal;
            VoyageKit.Le(_warn).flexibleWidth = 1f;

            // Under the map: Previous stop, a bar per stop, Next stop.
            var w = VoyageQuaySO.Load();
            var prev = Node("PreviousStop", buttons);
            VoyageKit.At(prev, 0f, 0f, 236f, 44f);
            _prev = _kit.Quiet(prev, w ? w.BriefPreviousKey : null, w ? w.BriefPrevious : null, () => Step(-1));
            var next = Node("NextStop", buttons);
            VoyageKit.At(next, Width - 200f, 0f, 200f, 44f);
            _next = _kit.Quiet(next, w ? w.BriefNextKey : null, w ? w.BriefNext : null, () => Step(+1));
            _dotRow = Node("Stops", buttons);
            VoyageKit.At(_dotRow, 236f, 0f, Width - 436f, 44f);
            VoyageKit.Row(_dotRow, 8f, TextAnchor.MiddleCenter);
            Show(null, null, null, 1, true);
        }

        static RectTransform Node(string name, RectTransform parent) => VoyageKit.Node(name, parent);

        TMP_Text Name(RectTransform parent, float size)
        {
            var t = _kit.Label(parent, size, _kit.Sub);
            var rt = t.rectTransform;
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.sizeDelta = new Vector2(360f, 20f);
            t.overflowMode = TextOverflowModes.Overflow;
            t.gameObject.SetActive(false);
            return t;
        }

        static VoyageRing Mark(string name, RectTransform parent, bool diamond)
        {
            var rt = Node(name, parent);
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            var ring = rt.gameObject.AddComponent<VoyageRing>();
            ring.Diamond = diamond;
            ring.Width = 2f;
            ring.raycastTarget = false;
            return ring;
        }

        static VoyageGlyph Glyph(string name, RectTransform parent)
        {
            var rt = Node(name, parent);
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.sizeDelta = new Vector2(PackGlyph, PackGlyph);
            var g = rt.gameObject.AddComponent<VoyageGlyph>();
            g.Form = VoyageGlyph.Shape.Pack;
            g.raycastTarget = false;
            return g;
        }

        // ── Showing ──────────────────────────────────────────────────────────

        /// <summary>
        /// Show <paramref name="offer"/>'s route on the live map, said by <paramref name="pilot"/> (with
        /// <paramref name="face"/>), with what the sea holds at <paramref name="difficulty"/>. <paramref name="fresh"/>
        /// (a new voyage, or the page just opened) frames the whole course, draws the route in and then flies to its first
        /// stop.
        /// </summary>
        public void Show(VoyageBoard.Offer offer, string pilot, Sprite face, int difficulty, bool fresh)
        {
            _words = VoyageQuaySO.Load();
            _offer = offer != null && offer.Course.Count >= 2 ? offer : null;
            _pilot = pilot;
            _section = VoyageQuaySO.Section(difficulty);
            _root.gameObject.SetActive(_offer != null);
            if (_offer == null)
            {
                _route.Hide();
                SetButtons();
                return;
            }
            VoyageKit.ShowCover(_face, face, new Vector2(FaceSize, FaceSize), new Vector2(0.5f, 0.08f));
            _map = _board.Sea.Lend(_slot);
            _route.Show(_offer, _offer.From, _map && _map.Style ? _map.Style.RouteColor : _kit.Light);
            if (fresh)
            {
                _shownAt = Time.unscaledTime;
                _stop = -1;
                _saysAt = -1f;
                _targetLy = 0f;
                Overview();
                for (int i = 0; i < _names.Count; i++) _names[i].gameObject.SetActive(false);
            }
            Dangers();
            SetButtons();
            Speak();
        }

        /// <summary>The rival Ark's crew at Deadly for the voyage shown, else null.</summary>
        public string Rival => _rival;

        /// <summary>The page left: nothing here holds the map any more.</summary>
        public void Hide()
        {
            _map = null;
            _targetLy = 0f;
            _route.Hide();
        }

        // The whole course, framed at once: the route draws in over it.
        void Overview()
        {
            if (!_map) return;
            var points = new List<Vector2>(_offer.Course);
            _map.FrameOn(points, 1.25f, VoyageSeaPage.CourseFrameLy);
            _target = _map.ViewCentre;
            _targetLy = _map.ViewLy;
            Vector2 lo = _offer.Course[0], hi = lo;
            foreach (var p in _offer.Course) { lo = Vector2.Min(lo, p); hi = Vector2.Max(hi, p); }
            float span = Mathf.Max(hi.x - lo.x, hi.y - lo.y);
            // Each stop at the cells' scale (Rev 152 B), the cells about it in view: HyperSeaSky's tier 4, narrower for a
            // short course so its stops stay apart.
            _stopLy = Mathf.Clamp(span * 0.45f, (float)HyperSeaSky.Tiers[4].min, (float)HyperSeaSky.Tiers[4].width);
        }

        void Step(int by)
        {
            if (_offer == null) return;
            int to = Mathf.Clamp((_stop < 0 ? -1 : _stop) + by, 0, _offer.Stops.Count - 1);
            if (_stop < 0 && by < 0) to = 0;
            Go(to);
        }

        void Go(int stop)
        {
            if (_offer == null || stop < 0 || stop >= _offer.Stops.Count) return;
            bool first = _stop < 0;
            _stop = stop;
            _route.Focus = stop;
            if (first) _saysAt = Time.unscaledTime;
            _target = _offer.Stops[stop].At;
            _targetLy = _stopLy;
            if (_map) _map.FlyOn(_target, _targetLy);
            SetButtons();
            Speak();
        }

        void SetButtons()
        {
            int count = _offer?.Stops.Count ?? 0;
            _prev.interactable = _offer != null && _stop > 0;
            _next.interactable = _offer != null && _stop < count - 1;
            while (_dots.Count < count)
            {
                var d = Node("Bar" + _dots.Count, _dotRow);
                var le = VoyageKit.Le(d);
                le.preferredWidth = le.minWidth = 36f;
                le.preferredHeight = le.minHeight = 3f;
                _dots.Add(VoyageKit.Block(d, _kit.Outline));
            }
            for (int i = 0; i < _dots.Count; i++)
            {
                _dots[i].gameObject.SetActive(i < count);
                _dots[i].color = i <= _stop ? _kit.Light : _kit.Outline;
            }
        }

        // The chip, the pilot's line at the stop and the warning the difficulty brings.
        void Speak()
        {
            if (_offer == null || !_words) return;
            var stops = _offer.Stops;
            bool on = _stop >= 0 && _stop < stops.Count;
            _chip.gameObject.SetActive(on);
            VoyageKit.Set(_chipCount, on ? TemplateText.Fill(_kit.Lines?.BriefStop,
                "n", (_stop + 1).ToString(CultureInfo.InvariantCulture),
                "count", stops.Count.ToString(CultureInfo.InvariantCulture)) : null);
            VoyageKit.Set(_chipName, on ? stops[_stop].Name : null);
            if (on) LayoutRebuilder.MarkLayoutForRebuild(_chip);
            VoyageKit.Set(_saysHead, on ? TemplateText.Fill(_words.BriefSays, "pilot", _pilot, "place", stops[_stop].Name) : null);
            VoyageKit.Set(_say, on && !string.IsNullOrEmpty(stops[_stop].Line) ? TemplateText.Fill(_words.BriefSay, "say", stops[_stop].Line) : null);
            string warn = _section switch
            {
                1 => TemplateText.Fill(_words.WarnRough, "place", _packPlace),
                2 when !string.IsNullOrEmpty(_rival) => TemplateText.Fill(_words.WarnDeadly, "rival", _rival, "place", _offer.Place),
                2 => TemplateText.Fill(_words.WarnRough, "place", _packPlace),
                _ => null,
            };
            VoyageKit.Set(_warn, warn);
            _warn.transform.parent.gameObject.SetActive(!string.IsNullOrEmpty(warn));
            var c = _section >= 2 && !string.IsNullOrEmpty(_rival) ? VoyageHudColors.Threat : VoyageHudColors.Gold;
            _warn.color = c;
            _warnMark.Set(c, c);
        }

        // What the sea holds at this difficulty, by its section: packs at Rough, a rival Ark as well at Deadly.
        void Dangers()
        {
            if (_offer == null) return;
            var stops = _offer.Stops;
            _packPlace = stops.Count >= 2 ? stops[^2].Name : _offer.Place;
            _rival = _section >= 2 ? RivalOf(_offer) : null;
            if (_words)
            {
                VoyageKit.Set(_packName, _words.MarkPacks);
                VoyageKit.Set(_rivalName, string.IsNullOrEmpty(_rival) ? null : TemplateText.Fill(_words.MarkRival, "rival", _rival));
            }
            // The rival comes at the destination from beyond it, off the course's last heading.
            var c = _offer.Course;
            _rivalTo = c[^1];
            var heading = (c[^1] - c[Mathf.Max(0, c.Count - 4)]).normalized;
            if (heading.sqrMagnitude < 0.5f) heading = Vector2.right;
            heading = Quaternion.Euler(0f, 0f, 35f) * heading;
            _rivalFrom = _rivalTo + heading * Mathf.Max(_stopLy * 0.42f, 8f);
        }

        /// <summary>The rival crew whose Ark this voyage meets at Deadly: one of the content's crews that sail an Ark,
        /// the same one for the same voyage. Null when the content has none.</summary>
        string RivalOf(VoyageBoard.Offer offer)
        {
            var content = _map ? _map.Content : null;
            if (content?.Rivals == null) return null;
            var arks = content.Rivals.FindAll(r => r != null && r.SailsArk);
            if (arks.Count == 0) return null;
            uint h = 2166136261u;
            foreach (char ch in offer.Key ?? offer.Title ?? string.Empty) h = (h ^ ch) * 16777619u;
            return arks[(int)(h % (uint)arks.Count)].ArkName;
        }

        // ── Each frame ───────────────────────────────────────────────────────

        public void Tick()
        {
            if (_offer == null) return;
            var pad = Gamepad.current;
            if (pad != null)
            {
                if (pad.rightShoulder.wasPressedThisFrame) Step(+1);
                else if (pad.leftShoulder.wasPressedThisFrame) Step(-1);
            }
            // Drawn: fly to the first stop.
            if (_stop < 0 && Time.unscaledTime - _shownAt > VoyageQuayRoute.DrawnBy + FlyAfter) Go(0);
            Hold();
            _route.Tick(Project, 1f);
            _says.alpha = _saysAt < 0f ? 0f : VoyageKit.Rise((Time.unscaledTime - _saysAt) / SaysFade);
            PlaceNames();
            PlaceDangers();
        }

        // The quay frames the map again on any refresh of the board; the page keeps it where it flew.
        void Hold()
        {
            if (!_map || _targetLy <= 0f || _map.Flying) return;
            float ly = _map.ViewLy;
            if (ly <= 0f) return;
            if (Mathf.Abs(ly - _targetLy) > _targetLy * 0.03f || (_map.ViewCentre - _target).magnitude > _targetLy * 0.03f)
                _map.ViewAt(_target, _targetLy);
        }

        bool Project(Vector2 mapPoint, out Vector2 at)
        {
            at = default;
            if (!_map) return false;
            var seen = _map.SeenAt(_map.RectPointOf(mapPoint), out _);
            Vector2 local = _over.InverseTransformPoint(_map.rectTransform.TransformPoint(seen));
            var r = _over.rect;
            at = new Vector2(local.x - r.xMin, r.yMax - local.y);
            return true;
        }

        // Each stop's name beside its ring once the route has reached it; the stop the page is on lit.
        void PlaceNames()
        {
            var stops = _offer.Stops;
            float drawn = Time.unscaledTime - _route.Started;
            for (int i = 0; i < _names.Count; i++)
            {
                var t = _names[i];
                bool on = i < stops.Count && drawn > VoyageQuayRoute.DrawnBy * ((i + 1f) / Mathf.Max(1, stops.Count)) &&
                    Project(stops[i].At, out _);
                t.gameObject.SetActive(on);
                if (!on) continue;
                Project(stops[i].At, out var p);
                VoyageKit.Set(t, stops[i].Name);
                t.color = i == _stop ? _kit.Light : VoyageHudColors.Second;
                t.fontSize = i == _stop ? 20f : 14f;
                // Beside the ring, on the side with room.
                bool left = p.x > Width * 0.62f;
                var rt = t.rectTransform;
                rt.pivot = new Vector2(left ? 1f : 0f, 0.5f);
                t.alignment = left ? TextAlignmentOptions.Right : TextAlignmentOptions.Left;
                rt.anchoredPosition = new Vector2(p.x + (left ? -24f : 24f), -p.y);
            }
        }

        void PlaceDangers()
        {
            bool packs = _section >= 1 && _offer.Stops.Count >= 1;
            Vector2 at = default;
            packs = packs && Project(_offer.Stops.Count >= 2 ? _offer.Stops[^2].At : _offer.Course[_offer.Course.Count / 2], out at);
            _pack0.gameObject.SetActive(packs);
            _pack1.gameObject.SetActive(packs);
            _packName.gameObject.SetActive(packs && !string.IsNullOrEmpty(_packName.text));
            if (packs)
            {
                var gold = VoyageHudColors.Gold;
                Put(_pack0.rectTransform, at + new Vector2(40f, 46f));
                Put(_pack1.rectTransform, at + new Vector2(-34f, 62f));
                _pack0.color = _pack1.color = gold;
                var rt = _packName.rectTransform;
                rt.pivot = new Vector2(0f, 0.5f);
                _packName.alignment = TextAlignmentOptions.Left;
                _packName.color = gold;
                Put(rt, at + new Vector2(58f, 46f));
            }

            Vector2 from = default, to = default;
            bool rival = _section >= 2 && !string.IsNullOrEmpty(_rival) && Project(_rivalFrom, out from) && Project(_rivalTo, out to);
            _rivalArk.gameObject.SetActive(rival);
            _rivalLine.gameObject.SetActive(rival);
            _rivalName.gameObject.SetActive(rival);
            if (!rival) return;
            var threat = VoyageHudColors.Threat;
            _rivalSeen[0] = from;
            _rivalSeen[1] = Vector2.Lerp(from, to, 0.82f);
            _rivalLine.Set(_rivalSeen, 3f, 3f, 7f, 0f);
            _rivalLine.color = threat;
            float breathe = 0.5f - 0.5f * Mathf.Cos(Time.unscaledTime * Mathf.PI);
            var rt2 = _rivalArk.rectTransform;
            Put(rt2, from);
            rt2.sizeDelta = new Vector2(RivalMark + 4f * breathe, RivalMark + 4f * breathe);
            _rivalArk.Set(threat, VoyageHudColors.Breach);
            bool left = from.x > Width * 0.5f;
            var nrt = _rivalName.rectTransform;
            nrt.pivot = new Vector2(left ? 1f : 0f, 0.5f);
            _rivalName.alignment = left ? TextAlignmentOptions.Right : TextAlignmentOptions.Left;
            _rivalName.color = threat;
            Put(nrt, from + new Vector2(left ? -20f : 20f, from.y < 40f ? 26f : -22f));
        }

        static void Put(RectTransform rt, Vector2 at) => rt.anchoredPosition = new Vector2(at.x, -at.y);
    }
}
