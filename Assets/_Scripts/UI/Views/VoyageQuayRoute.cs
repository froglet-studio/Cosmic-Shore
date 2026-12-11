using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The picked job's route on the quay's chart while the live HyperSea map stands behind it (Shombith, 2026-11-29:
    /// "The hypersea map in the first screen of the voyages do not show the route details, it should animate the route
    /// details"). The map there is quiet (<see cref="VoyageMapGraphic.Quiet"/>), so the route is drawn here, over it, on the
    /// real course the Ark sails:
    /// <list type="bullet">
    /// <item>the whole course faint and dashed, then the route drawing itself in solid over it (0.3 s in, 1.6 s long), as the
    /// voyage page's route does (Frogma Rev 100 P2A);</item>
    /// <item>the port's diamond and its name at the start, each stop's ring popping in as the line reaches it (scale 0.3 to 1,
    /// 0.45 s), the destination's ring breathing (2.8 s, as the picked pin's glow) and its name;</item>
    /// <item>once drawn, the Ark, a small diamond, sailing the route from the port to the destination every
    /// <see cref="SailSeconds"/>, fading in and out at the ends.</item>
    /// </list>
    /// Every point is the map's own (<see cref="VoyageBoard.Offer.Course"/>, <see cref="VoyageBoard.Offer.Stops"/>), projected
    /// into the chart each frame through <see cref="Projector"/>, so the route stays on the map as it frames the course.
    /// A new job starts the drawing over. Nothing here takes a press.
    /// </summary>
    public sealed class VoyageQuayRoute
    {
        /// <summary>Where map point <paramref name="map"/> is seen in the chart, its units from its top left, y down; false
        /// when it cannot be placed.</summary>
        public delegate bool Projector(Vector2 map, out Vector2 at);

        const float DrawDelay = 0.3f, DrawSeconds = 1.6f, PopSeconds = 0.45f, BreatheSeconds = 2.8f;
        const float SailSeconds = 4.2f, SailRest = 1.1f, SailFade = 0.12f;
        const float LineWidth = 3f, GhostWidth = 1.5f, Dash = 6f, Gap = 7f;
        const float StopRing = 22f, EndRing = 26f, PortMark = 18f, ArkMark = 14f, NameWidth = 260f, NameHeight = 22f;
        const int MaxStops = 6;

        readonly VoyageKit _kit;
        readonly RectTransform _root;
        readonly VoyageChartLine _ghost, _line;
        readonly VoyageRing _port, _ark, _end;
        readonly List<VoyageRing> _stops = new();
        readonly TMP_Text _from, _to;
        readonly List<Vector2> _map = new(), _seen = new(), _drawn = new();
        readonly List<float> _stopShare = new();
        readonly List<Vector2> _stopAt = new();
        VoyageBoard.Offer _offer;
        string _key;
        float _t0, _length, _drawnShare = -1f;
        Vector2 _seenSum = new(1e9f, 1e9f);
        Color _route;

        /// <summary>False: the port's and the destination's names are left to the page (the voyage page names every stop
        /// itself).</summary>
        public bool Named = true;

        /// <summary>The stop the page is on (an index into the offer's stops, the destination last), drawn larger and filled
        /// in the route's colour; -1 for none.</summary>
        public int Focus = -1;

        /// <summary>The time (unscaled) the drawing started, for a page that times its own moves to it.</summary>
        public float Started => _t0;

        /// <summary>Seconds from <see cref="Started"/> until the route is fully drawn.</summary>
        public static float DrawnBy => DrawDelay + DrawSeconds;

        public VoyageQuayRoute(VoyageKit kit, RectTransform chart)
        {
            _kit = kit;
            _root = VoyageKit.Node("Route", chart);
            VoyageKit.Stretch(_root);
            _ghost = Line("Ahead");
            _line = Line("Sailed");
            for (int i = 0; i < MaxStops; i++) _stops.Add(Ring("Stop" + i, false));
            _end = Ring("Destination", false);
            _port = Ring("Port", true);
            _ark = Ring("Ark", true);
            _from = Name("PortName");
            _to = Name("DestinationName");
            Hide();
        }

        VoyageChartLine Line(string name)
        {
            var rt = VoyageKit.Node(name, _root);
            VoyageKit.Stretch(rt);
            return rt.gameObject.AddComponent<VoyageChartLine>();
        }

        VoyageRing Ring(string name, bool diamond)
        {
            var rt = VoyageKit.Node(name, _root);
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            var ring = rt.gameObject.AddComponent<VoyageRing>();
            ring.Diamond = diamond;
            ring.Width = 2f;
            ring.raycastTarget = false;
            return ring;
        }

        TMP_Text Name(string name)
        {
            var rt = VoyageKit.Node(name, _root);
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.sizeDelta = new Vector2(NameWidth, NameHeight);
            var t = _kit.Text(rt, 15f, _kit.Light, TextAlignmentOptions.Left);
            VoyageKit.Stretch(t.rectTransform);
            t.raycastTarget = false;
            return t;
        }

        /// <summary>Show <paramref name="offer"/>'s route (null hides it); a different job draws itself in again.</summary>
        public void Show(VoyageBoard.Offer offer, string from, Color route)
        {
            _offer = offer != null && offer.Course.Count >= 2 ? offer : null;
            _root.gameObject.SetActive(_offer != null);
            if (_offer == null) { _key = null; return; }
            _route = route;
            if (_offer.Key != _key)
            {
                _key = _offer.Key;
                _t0 = Time.unscaledTime;
                _drawnShare = -1f;
                _seenSum = new Vector2(1e9f, 1e9f);
            }
            VoyageKit.Set(_from, from);
            VoyageKit.Set(_to, _offer.Place);
            _map.Clear();
            _map.AddRange(_offer.Course);
            _stopShare.Clear();
            int stops = Mathf.Min(MaxStops, Mathf.Max(0, _offer.Stops.Count - 1));
            for (int i = 0; i < stops; i++) _stopShare.Add(VoyageCardRules.ShareAlong(_map, _offer.Stops[i].At));
            for (int i = stops; i < _stops.Count; i++) _stops[i].gameObject.SetActive(false);
        }

        public void Hide()
        {
            _offer = null;
            _key = null;
            _root.gameObject.SetActive(false);
        }

        /// <summary>Place and animate the route for this frame.</summary>
        public void Tick(Projector project, float alpha)
        {
            if (_offer == null || project == null) return;
            _seen.Clear();
            foreach (var p in _map)
                if (project(p, out var at)) _seen.Add(at);
            if (_seen.Count < 2) { _root.gameObject.SetActive(false); return; }
            _root.gameObject.SetActive(alpha > 0.01f);
            if (alpha <= 0.01f) return;

            _length = 0f;
            for (int i = 1; i < _seen.Count; i++) _length += Vector2.Distance(_seen[i - 1], _seen[i]);
            float t = Time.unscaledTime - _t0;
            float share = Ease(Mathf.Clamp01((t - DrawDelay) / DrawSeconds));

            _ghost.color = VoyageKit.Fade(_kit.Light, 0.35f * alpha);
            _line.color = VoyageKit.Fade(_route, alpha);
            // The lines are rebuilt only when the course moved on screen or the drawing went on.
            var sum = Vector2.zero;
            foreach (var p in _seen) sum += p;
            bool moved = (sum - _seenSum).sqrMagnitude > 0.25f;
            _seenSum = sum;
            if (moved) _ghost.Set(_seen, GhostWidth, Dash, Gap, 0f);
            if (moved || !Mathf.Approximately(share, _drawnShare))
            {
                _drawnShare = share;
                Cut(share);
                _line.Set(_drawn, LineWidth, 0f, 0f, 0f);
            }

            // The port: the course's start, the Ark's diamond filled.
            Place(_port.rectTransform, _seen[0], PortMark, 1f);
            _port.Set(VoyageKit.Fade(_kit.Light, alpha), VoyageKit.Fade(_kit.Light, alpha));
            Label(_from, _seen[0], Named ? alpha : 0f, 1f);

            // Each stop on the way pops in as the line reaches it.
            for (int i = 0; i < _stopShare.Count; i++)
            {
                float reached = DrawDelay + _stopShare[i] * DrawSeconds;
                float pop = Mathf.Clamp01((t - reached) / PopSeconds);
                var ring = _stops[i];
                ring.gameObject.SetActive(pop > 0f);
                if (pop <= 0f) continue;
                bool focus = i == Focus;
                Place(ring.rectTransform, At(_stopShare[i]), focus ? StopRing + 8f : StopRing, Overshoot(pop));
                ring.Set(VoyageKit.Fade(_kit.Light, alpha),
                    focus ? VoyageKit.Fade(_route, 0.55f * alpha) : VoyageKit.Fade(_kit.Popup, 0.75f * alpha));
            }

            // The destination: its ring once the line arrives, breathing, and its name.
            float arrive = Mathf.Clamp01((t - DrawDelay - DrawSeconds) / PopSeconds);
            _end.gameObject.SetActive(arrive > 0f);
            if (arrive > 0f)
            {
                float breathe = 0.5f - 0.5f * Mathf.Cos(t * (2f * Mathf.PI / BreatheSeconds));
                bool focus = Focus >= 0 && Focus >= _stopShare.Count;
                Place(_end.rectTransform, _seen[^1], EndRing + (focus ? 8f : 0f) + 10f * breathe, Overshoot(arrive));
                _end.Set(VoyageKit.Fade(focus ? _kit.Light : _route, alpha),
                    VoyageKit.Fade(focus ? _route : _kit.Popup, (focus ? 0.55f : 0.6f) * alpha));
            }
            Label(_to, _seen[^1], Named ? alpha * arrive : 0f, 1f);

            // The Ark sails it, over and over, once it is drawn.
            float sail = t - DrawDelay - DrawSeconds - PopSeconds;
            bool sailing = sail > 0f;
            _ark.gameObject.SetActive(sailing);
            if (sailing)
            {
                float u = Mathf.Repeat(sail, SailSeconds + SailRest) / SailSeconds;
                float fade = u >= 1f ? 0f : Mathf.Min(Mathf.Clamp01(u / SailFade), Mathf.Clamp01((1f - u) / SailFade));
                Place(_ark.rectTransform, At(Ease(Mathf.Clamp01(u))), ArkMark, 1f);
                var c = VoyageKit.Fade(_kit.Light, fade * alpha);
                _ark.Set(c, c);
            }
        }

        // The seen course cut at share (0-1) of its length.
        void Cut(float share)
        {
            _drawn.Clear();
            if (share <= 0f) return;
            float want = share * _length, along = 0f;
            _drawn.Add(_seen[0]);
            for (int i = 1; i < _seen.Count; i++)
            {
                float len = Vector2.Distance(_seen[i - 1], _seen[i]);
                if (along + len >= want)
                {
                    _drawn.Add(Vector2.Lerp(_seen[i - 1], _seen[i], len > 1e-4f ? (want - along) / len : 1f));
                    return;
                }
                along += len;
                _drawn.Add(_seen[i]);
            }
        }

        // The point share (0-1) of the way along the seen course.
        Vector2 At(float share)
        {
            float want = Mathf.Clamp01(share) * _length, along = 0f;
            for (int i = 1; i < _seen.Count; i++)
            {
                float len = Vector2.Distance(_seen[i - 1], _seen[i]);
                if (along + len >= want) return Vector2.Lerp(_seen[i - 1], _seen[i], len > 1e-4f ? (want - along) / len : 1f);
                along += len;
            }
            return _seen[^1];
        }

        static void Place(RectTransform rt, Vector2 at, float size, float scale)
        {
            rt.anchoredPosition = new Vector2(at.x, -at.y);
            rt.sizeDelta = new Vector2(size, size);
            rt.localScale = new Vector3(scale, scale, 1f);
        }

        void Label(TMP_Text t, Vector2 at, float alpha, float scale)
        {
            var rt = (RectTransform)t.rectTransform.parent;
            // Names stand just above their mark, clear of the line leaving it: starting at the mark, or ending at it in the
            // chart's right third so they stay inside.
            var chart = _root.rect;
            bool left = at.x > chart.width * 0.66f;
            t.alignment = left ? TextAlignmentOptions.Right : TextAlignmentOptions.Left;
            rt.pivot = new Vector2(left ? 1f : 0f, 0f);
            rt.anchoredPosition = new Vector2(at.x + (left ? 6f : -6f), -at.y + 14f);
            rt.localScale = new Vector3(scale, scale, 1f);
            t.alpha = alpha;
        }

        static float Ease(float x) => x < 0.5f ? 4f * x * x * x : 1f - Mathf.Pow(-2f * x + 2f, 3f) * 0.5f;

        // cubic-bezier(.3,1.4,.5,1)-like: a small overshoot past 1 before settling.
        static float Overshoot(float x)
        {
            const float c1 = 1.70158f, c3 = c1 + 1f;
            return 0.3f + 0.7f * (1f + c3 * Mathf.Pow(x - 1f, 3f) + c1 * Mathf.Pow(x - 1f, 2f));
        }
    }
}
