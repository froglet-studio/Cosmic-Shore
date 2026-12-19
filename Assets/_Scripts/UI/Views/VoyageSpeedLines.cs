using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Speed lines round the edge of the screen (the Ark Race's boost and surge, Shombith 2026-12-03: "visually or gameplay
    /// wise while playing I still dont find it appealing"): thin streaks on an ellipse past the middle of the screen, each
    /// flowing outward and fading, drawn as one mesh. <see cref="Strength"/> 0 draws nothing; the colour is the owner's,
    /// from the colour set.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class VoyageSpeedLines : MaskableGraphic
    {
        const int Count = 36;
        const float Flow = 1.6f;

        /// <summary>0-1: how strongly the lines show.</summary>
        public float Strength;
        float _phase;
        bool _drawn;

        /// <summary>Advance the flow; redraws while the lines show (and once more as they go).</summary>
        public void Tick(float dt)
        {
            _phase += dt * Flow;
            bool on = Strength > 0.001f;
            if (on || _drawn) SetVerticesDirty();
            _drawn = on;
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (Strength <= 0.001f) return;
            var r = rectTransform.rect;
            Vector2 c = r.center;
            float rx = r.width * 0.5f, ry = rx * 0.62f;
            for (int q = 0; q < Count; q++)
            {
                float a = q / (float)Count * Mathf.PI * 2f + 0.07f * (q % 3);
                var dir = new Vector2(Mathf.Cos(a) * rx, Mathf.Sin(a) * ry);
                float flow = Mathf.Repeat(_phase + q * 0.37f, 1f);
                float r1 = 0.72f + 0.04f * (q % 5) + flow * 0.16f;
                float len = (0.22f + 0.06f * (q % 4)) * (0.5f + 0.5f * Strength);
                float width = 2f + q % 2;
                float alpha = Strength * (0.18f + (q % 3) * 0.08f) * (1f - flow);
                Quad(vh, c + dir * r1, c + dir * (r1 + len), width, new Color(color.r, color.g, color.b, color.a * alpha));
            }
        }

        static void Quad(VertexHelper vh, Vector2 a, Vector2 b, float width, Color col)
        {
            var d = b - a;
            if (d.sqrMagnitude < 1e-4f) return;
            var n = new Vector2(-d.y, d.x).normalized * (width * 0.5f);
            int i = vh.currentVertCount;
            vh.AddVert(a - n, col, Vector2.zero);
            vh.AddVert(a + n, col, Vector2.zero);
            vh.AddVert(b + n, col, Vector2.zero);
            vh.AddVert(b - n, col, Vector2.zero);
            vh.AddTriangle(i, i + 1, i + 2);
            vh.AddTriangle(i, i + 2, i + 3);
        }
    }
}
