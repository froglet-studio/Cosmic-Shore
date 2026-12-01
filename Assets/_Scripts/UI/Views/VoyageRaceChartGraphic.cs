using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's map drawn as one mesh (the plan page's race chart, confirmed by Shombith 2026-12-01; "this in the game
    /// should be vertical ... showing the whole map ... showing where we are"): the routes' water tinted on each lane, the four
    /// cells as rings, each Ark's lane dashed in her colour, the hoops still to sail (the squad's next one lime, the other Arks'
    /// faint), and every Ark a ring in her colour with her heading. <see cref="Vertical"/> stands it on its side for the race
    /// HUD (Tollmoor at the bottom, Gullbone at the top); the pause menu draws it across. Names are the owner's text
    /// (<see cref="ToLocal"/> places them). Every colour comes in from the owner, traced through the colour set.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class VoyageRaceChartGraphic : MaskableGraphic
    {
        const int Segments = 40;

        public VoyageRaceChart Chart;
        public bool Vertical = true;
        /// <summary>The drawing's colours, every one set by the owner from the colour set (clear until it does).</summary>
        public Color Ink, Mute, Ground, Lime, Flora, Threat;
        /// <summary>The marks' size in this drawing's units (1: the race HUD's map; larger for the pause menu's).</summary>
        public float MarkScale = 1f;

        int _drawn = -1;

        /// <summary>Redraw when the chart changed since the last drawing.</summary>
        public void Refresh()
        {
            if (Chart == null || Chart.Version == _drawn) return;
            _drawn = Chart.Version;
            SetVerticesDirty();
        }

        /// <summary>A chart point in this graphic's local space (its rect's own coordinates).</summary>
        public Vector2 ToLocal(Vector2 chartPoint)
        {
            var r = rectTransform.rect;
            return r.min + Chart.ToDrawing(chartPoint, r.size, Vertical);
        }

        /// <summary>A cell's radius in this graphic's units.</summary>
        public float CellRadius => Chart == null ? 0f : Chart.CellRadius * Chart.Scale(rectTransform.rect.size, Vertical);

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var c = Chart;
            if (c == null) return;
            var size = rectTransform.rect.size;
            if (size.x < 4f || size.y < 4f) return;
            float k = MarkScale;
            float laneGap = LaneGap(size);

            // The routes' water: a soft wash on each lane's leg, lime for the thicket's flora, the threat colour for the rest.
            foreach (var z in c.Zones)
            {
                var at = ToLocal(z.At);
                float half = z.Length * 0.32f * c.Scale(size, Vertical);
                float cross = laneGap * 0.42f;
                var tint = Fade(z.Route == ArkRaceRoute.Thicket ? Flora : Threat, 0.1f);
                Disc(vh, at, Vertical ? cross : half, Vertical ? half : cross, tint);
            }

            // The cells.
            float rCell = CellRadius;
            for (int i = 0; i < VoyageRaceChart.Cells; i++)
            {
                var at = ToLocal(c.CellAt[i]);
                Disc(vh, at, rCell, rCell, Fade(Ink, 0.05f));
                Ring(vh, at, rCell, rCell, 1.5f * k, Fade(Ink, 0.45f));
            }

            // Each Ark's lane, dashed in her colour.
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var lane = c.Lanes[i];
                var col = Fade(c.ArkColor[i], c.ArkOut[i] ? 0.25f : 0.6f);
                for (int p = 0; p + 1 < lane.Count; p++)
                    Dashed(vh, ToLocal(lane[p]), ToLocal(lane[p + 1]), 2f * k, 3f * k, 6f * k, col);
            }

            // The hoops still to sail: across the lane, the squad's next one lime and larger.
            foreach (var h in c.Hoops)
            {
                var at = ToLocal(h.At);
                float rx = 9f * k, ry = 3.5f * k;
                if (!Vertical) (rx, ry) = (ry, rx);
                if (h.Next)
                {
                    Ring(vh, at, rx * 1.45f, ry * 1.45f, 3.5f * k, Lime);
                    continue;
                }
                bool mine = c.ArkYou[h.Ark];
                Ring(vh, at, rx, ry, (mine ? 2f : 1.5f) * k, mine ? Fade(Ink, 0.85f) : Fade(Mute, 0.7f));
            }

            // Every Ark: a ring in her colour round the ground, an arrow the way she heads (yours a little larger).
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var at = ToLocal(c.ArkAt[i]);
                float r = (c.ArkYou[i] ? 11f : 9f) * k;
                var col = c.ArkOut[i] ? Fade(c.ArkColor[i], 0.4f) : c.ArkColor[i];
                Disc(vh, at, r, r, Ground);
                Ring(vh, at, r, r, 3f * k, col);
                var f = VoyageRaceChart.HeadingInDrawing(c.ArkHeading[i], Vertical);
                var s = new Vector2(f.y, -f.x);
                float a = r * 0.55f;
                Tri(vh, at + f * a, at - f * a * 0.9f + s * a * 0.85f, at - f * a * 0.9f - s * a * 0.85f, col);
            }
        }

        /// <summary>Drawing units between two lanes, for the routes' wash.</summary>
        float LaneGap(Vector2 size)
        {
            var c = Chart;
            float reach = Mathf.Max(1f, c.SideReach);
            float spread = 0f;
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
                if (c.Lanes[i].Count > 0) spread = Mathf.Max(spread, Mathf.Abs(c.Lanes[i][0].y));
            float cross = Vertical ? size.x : size.y;
            return Mathf.Max(8f, spread / reach * cross * 0.5f);
        }

        static Color Fade(Color c, float a) => new(c.r, c.g, c.b, c.a * a);

        static void Disc(VertexHelper vh, Vector2 at, float rx, float ry, Color col)
        {
            int start = vh.currentVertCount;
            vh.AddVert(at, col, Vector2.zero);
            for (int i = 0; i <= Segments; i++)
            {
                float t = i / (float)Segments * Mathf.PI * 2f;
                vh.AddVert(at + new Vector2(Mathf.Cos(t) * rx, Mathf.Sin(t) * ry), col, Vector2.zero);
                if (i > 0) vh.AddTriangle(start, start + i, start + i + 1);
            }
        }

        static void Ring(VertexHelper vh, Vector2 at, float rx, float ry, float width, Color col)
        {
            int start = vh.currentVertCount;
            float h = width * 0.5f;
            for (int i = 0; i <= Segments; i++)
            {
                float t = i / (float)Segments * Mathf.PI * 2f;
                var dir = new Vector2(Mathf.Cos(t), Mathf.Sin(t));
                vh.AddVert(at + new Vector2(dir.x * (rx - h), dir.y * (ry - h)), col, Vector2.zero);
                vh.AddVert(at + new Vector2(dir.x * (rx + h), dir.y * (ry + h)), col, Vector2.zero);
                if (i == 0) continue;
                int v = start + i * 2;
                vh.AddTriangle(v - 2, v - 1, v + 1);
                vh.AddTriangle(v - 2, v + 1, v);
            }
        }

        static void Line(VertexHelper vh, Vector2 a, Vector2 b, float width, Color col)
        {
            var d = b - a;
            if (d.sqrMagnitude < 1e-4f) return;
            var n = new Vector2(-d.y, d.x).normalized * (width * 0.5f);
            int start = vh.currentVertCount;
            vh.AddVert(a - n, col, Vector2.zero);
            vh.AddVert(a + n, col, Vector2.zero);
            vh.AddVert(b + n, col, Vector2.zero);
            vh.AddVert(b - n, col, Vector2.zero);
            vh.AddTriangle(start, start + 1, start + 2);
            vh.AddTriangle(start, start + 2, start + 3);
        }

        static void Dashed(VertexHelper vh, Vector2 a, Vector2 b, float width, float dash, float gap, Color col)
        {
            float length = Vector2.Distance(a, b);
            if (length < 1e-3f) return;
            var dir = (b - a) / length;
            for (float s = 0f; s < length; s += dash + gap)
                Line(vh, a + dir * s, a + dir * Mathf.Min(length, s + dash), width, col);
        }

        static void Tri(VertexHelper vh, Vector2 a, Vector2 b, Vector2 c, Color col)
        {
            int start = vh.currentVertCount;
            vh.AddVert(a, col, Vector2.zero);
            vh.AddVert(b, col, Vector2.zero);
            vh.AddVert(c, col, Vector2.zero);
            vh.AddTriangle(start, start + 1, start + 2);
        }
    }
}
