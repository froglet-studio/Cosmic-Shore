using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's map drawn as one mesh, at one scale both ways so every cell is round: the cells (a faint disc and a
    /// ring at their real size), each Ark's lane in her colour from berth to berth through her hoops, the hoops still to
    /// sail (the squad's next one lime and larger, the squad's own white, the other Arks' faint), every crew vessel a dot
    /// in its Ark's colour, and every Ark a ring in her colour with her heading (a ring spreading from her as she passes
    /// another). <see cref="Radar"/> draws it for the race HUD's round minimap (Shombith, 2026-12-01:
    /// "the map should be inside a circular thing lets say like GTA"): Gullbone up, Tollmoor's centre at this rect's pivot,
    /// <see cref="PixelsPerUnit"/> a race unit, for the owner to move and turn under a round mask; otherwise the whole
    /// course across its rect (the pause menu). Names are the owner's text (<see cref="ToLocal"/> places them). Every colour
    /// comes in from the owner, traced through the colour set.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class VoyageRaceChartGraphic : MaskableGraphic
    {
        const int Segments = 48;

        public VoyageRaceChart Chart;
        /// <summary>On: the minimap's drawing (fixed scale, centred on Tollmoor). Off: the whole course fitted across.</summary>
        public bool Radar;
        /// <summary>Drawing units a race unit on the minimap.</summary>
        public float PixelsPerUnit = 0.05f;
        /// <summary>The drawing's colours, every one set by the owner from the colour set (clear until it does).</summary>
        public Color Ink, Mute, Ground, Lime;
        /// <summary>The marks' size in this drawing's units (1: the race HUD's minimap; larger for the pause menu's).</summary>
        public float MarkScale = 1f;

        int _drawn = -1;

        /// <summary>Redraw when the chart changed since the last drawing.</summary>
        public void Refresh()
        {
            if (Chart == null || Chart.Version == _drawn) return;
            _drawn = Chart.Version;
            SetVerticesDirty();
        }

        /// <summary>A chart point in this graphic's local space (its pivot's own coordinates).</summary>
        public Vector2 ToLocal(Vector2 chartPoint)
        {
            if (Radar) return VoyageRaceChart.ToRadar(chartPoint, PixelsPerUnit);
            var r = rectTransform.rect;
            return r.min + Chart.ToFit(chartPoint, r.size);
        }

        /// <summary>Drawing units a race unit.</summary>
        public float Scale => Chart == null ? 0f : Radar ? PixelsPerUnit : Chart.FitScale(rectTransform.rect.size);

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var c = Chart;
            if (c == null) return;
            if (!Radar && (rectTransform.rect.width < 4f || rectTransform.rect.height < 4f)) return;
            float k = MarkScale, scale = Scale;

            // The cells, at their real size: the next stop brighter.
            for (int i = 0; i < VoyageRaceChart.Cells; i++)
            {
                var at = ToLocal(c.CellAt[i]);
                float r = Mathf.Max(6f * k, c.CellRadius[i] * scale);
                bool next = i == c.NextCell;
                Disc(vh, at, r, r, Fade(Ink, next ? 0.14f : 0.07f));
                Ring(vh, at, r, r, (next ? 2.5f : 1.5f) * k, Fade(Ink, next ? 0.85f : 0.45f));
            }

            // Each Ark's lane in her colour.
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var lane = c.Lanes[i];
                var col = Fade(c.ArkColor[i], c.ArkOut[i] ? 0.2f : c.ArkYou[i] ? 0.75f : 0.5f);
                float w = (c.ArkYou[i] ? 2.5f : 1.75f) * k;
                for (int p = 0; p + 1 < lane.Count; p++)
                    Dashed(vh, ToLocal(lane[p]), ToLocal(lane[p + 1]), w, 5f * k, 4f * k, col);
            }

            // The hoops still to sail: the squad's next one lime and larger, its own white, the others' faint.
            foreach (var h in c.Hoops)
            {
                var at = ToLocal(h.At);
                if (h.Next)
                {
                    Ring(vh, at, 8f * k, 8f * k, 3f * k, Lime);
                    continue;
                }
                bool mine = c.ArkYou[h.Ark];
                float r = (mine ? 5.5f : 4f) * k;
                Ring(vh, at, r, r, (mine ? 2f : 1.5f) * k, mine ? Fade(Ink, 0.9f) : Fade(c.ArkColor[h.Ark], 0.55f));
            }

            // Every crew vessel: a small dot in its Ark's colour.
            foreach (var cr in c.Crews)
                Disc(vh, ToLocal(cr.At), 3f * k, 3f * k, Fade(c.ArkColor[cr.Ark], c.ArkOut[cr.Ark] ? 0.3f : 0.9f));

            // An Ark that just passed another: a ring spreading from her and fading.
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                float p = c.ArkPulse[i];
                if (p <= 0f) continue;
                float r = (c.ArkYou[i] ? 10f : 8.5f) * k * (1f + 2.2f * (1f - p));
                Ring(vh, ToLocal(c.ArkAt[i]), r, r, 2.5f * k, Fade(c.ArkColor[i], p));
            }

            // Every Ark: a ring in her colour round the ground, an arrow the way she heads (the squad's a little larger).
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var at = ToLocal(c.ArkAt[i]);
                float r = (c.ArkYou[i] ? 10f : 8.5f) * k;
                var col = c.ArkOut[i] ? Fade(c.ArkColor[i], 0.4f) : c.ArkColor[i];
                Disc(vh, at, r, r, Ground);
                Ring(vh, at, r, r, 2.5f * k, col);
                var f = VoyageRaceChart.HeadingInDrawing(c.ArkHeading[i], Radar);
                var s = new Vector2(f.y, -f.x);
                float a = r * 0.55f;
                Tri(vh, at + f * a, at - f * a * 0.9f + s * a * 0.85f, at - f * a * 0.9f - s * a * 0.85f, col);
            }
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
