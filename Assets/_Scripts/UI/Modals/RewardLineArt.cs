using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The reward cards' thin line drawings (Frogma Rev 173): a <see cref="Shape.Ring"/> (the rings behind an Epic's art,
    /// the bursts), <see cref="Shape.Rays"/> (a Legendary's rays) and <see cref="Shape.Trace"/> (a card's cut-corner edge
    /// drawn part way round, <see cref="Progress"/>). Drawn as a mesh, so no sprite is needed; the colour is
    /// <see cref="Graphic.color"/>. Never takes a press.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class RewardLineArt : MaskableGraphic
    {
        /// <summary>What is drawn. Explicit values.</summary>
        public enum Shape
        {
            Ring = 0,
            Rays = 1,
            Trace = 2,
        }

        public Shape Kind = Shape.Ring;
        /// <summary>The line's width in units.</summary>
        public float Width = 1f;
        /// <summary>Rays: how many; every other one is shorter.</summary>
        public int Count = 16;
        /// <summary>Rays: where they start, as a share of the radius.</summary>
        public float Inner = 0.45f;
        /// <summary>Trace: the share of the edge drawn (0-1); the corner cut in units.</summary>
        public float Progress = 1f, Cut = 14f;

        const int RingSteps = 96;

        protected override void Awake()
        {
            base.Awake();
            raycastTarget = false;
        }

        /// <summary>Sets <see cref="Progress"/> and redraws when it changed.</summary>
        public void SetProgress(float progress)
        {
            progress = Mathf.Clamp01(progress);
            if (Mathf.Approximately(progress, Progress)) return;
            Progress = progress;
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = GetPixelAdjustedRect();
            if (r.width < 2f || r.height < 2f) return;
            switch (Kind)
            {
                case Shape.Ring: Ring(vh, r); break;
                case Shape.Rays: Rays(vh, r); break;
                default: Trace(vh, r); break;
            }
        }

        void Ring(VertexHelper vh, Rect r)
        {
            var c = r.center;
            float ro = Mathf.Min(r.width, r.height) * 0.5f, ri = Mathf.Max(0f, ro - Mathf.Max(0.5f, Width));
            for (int i = 0; i < RingSteps; i++)
            {
                float a0 = i * Mathf.PI * 2f / RingSteps, a1 = (i + 1) * Mathf.PI * 2f / RingSteps;
                var d0 = new Vector2(Mathf.Cos(a0), Mathf.Sin(a0));
                var d1 = new Vector2(Mathf.Cos(a1), Mathf.Sin(a1));
                Quad(vh, c + d0 * ri, c + d0 * ro, c + d1 * ro, c + d1 * ri);
            }
        }

        void Rays(VertexHelper vh, Rect r)
        {
            var c = r.center;
            float rad = Mathf.Min(r.width, r.height) * 0.5f;
            int n = Mathf.Max(1, Count);
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                float outer = i % 2 == 0 ? rad : Mathf.Lerp(rad * Inner, rad, 0.7f);
                Segment(vh, c + d * rad * Inner, c + d * outer, i % 2 == 0 ? Width * 1.5f : Width);
            }
        }

        // The card's outline with its top-left and bottom-right corners cut (the style guide's sliver), from the top-left
        // cut clockwise, drawn to Progress of its length.
        void Trace(VertexHelper vh, Rect r)
        {
            float cut = Mathf.Min(Cut, Mathf.Min(r.width, r.height) * 0.25f);
            var pts = new[]
            {
                new Vector2(r.xMin + cut, r.yMax), new Vector2(r.xMax, r.yMax), new Vector2(r.xMax, r.yMin + cut),
                new Vector2(r.xMax - cut, r.yMin), new Vector2(r.xMin, r.yMin), new Vector2(r.xMin, r.yMax - cut),
                new Vector2(r.xMin + cut, r.yMax),
            };
            float total = 0f;
            for (int i = 1; i < pts.Length; i++) total += Vector2.Distance(pts[i - 1], pts[i]);
            float left = total * Mathf.Clamp01(Progress);
            for (int i = 1; i < pts.Length && left > 0f; i++)
            {
                float len = Vector2.Distance(pts[i - 1], pts[i]);
                var end = len <= left ? pts[i] : Vector2.Lerp(pts[i - 1], pts[i], left / len);
                Segment(vh, pts[i - 1], end, Width);
                left -= len;
            }
        }

        void Segment(VertexHelper vh, Vector2 a, Vector2 b, float width)
        {
            var d = b - a;
            if (d.sqrMagnitude < 0.0001f) return;
            var n = new Vector2(-d.y, d.x).normalized * (Mathf.Max(0.5f, width) * 0.5f);
            Quad(vh, a - n, a + n, b + n, b - n);
        }

        void Quad(VertexHelper vh, Vector2 a, Vector2 b, Vector2 c, Vector2 d)
        {
            int start = vh.currentVertCount;
            var col = (Color32)color;
            vh.AddVert(a, col, Vector4.zero);
            vh.AddVert(b, col, Vector4.zero);
            vh.AddVert(c, col, Vector4.zero);
            vh.AddVert(d, col, Vector4.zero);
            vh.AddTriangle(start, start + 1, start + 2);
            vh.AddTriangle(start, start + 2, start + 3);
        }
    }
}
