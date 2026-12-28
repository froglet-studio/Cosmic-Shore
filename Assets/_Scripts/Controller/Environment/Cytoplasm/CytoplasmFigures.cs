using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The twelve <see cref="CytoplasmLayout"/>s that draw one whole thing across the cell. A place, in membrane radii, is
    /// either in the thing or not: a soft edge is lost among the few shards strewn everywhere else. Twin of
    /// <c>Tools/Build/cell_kit/parts/figures.py</c>, which draws them for the offline pictures: the same numbers in both.
    /// </summary>
    public static class CytoplasmFigures
    {
        // Comets: each path's axis, its radius in w, and beside it where on the path the head is.
        static readonly Vector4[] Paths =
        {
            new(0.4319f, 0.8639f, 0.2592f, 0.56f), new(-0.8536f, 0.2988f, 0.4268f, 0.72f), new(0.2261f, -0.3618f, 0.9044f, 0.88f),
            new(0f, 0.5f, -0.8660f, 0.42f), new(0.7198f, 0.5998f, 0.3499f, 0.62f), new(-0.5f, -0.3f, -0.8124f, 0.80f),
        };
        static readonly float[] Heads = { 0f, 1.1f, 2.3f, 3.4f, 4.4f, 5.4f };

        // Spikes: six directions, each with its opposite; the corners of an icosahedron.
        static readonly Vector3[] Points =
        {
            new(0f, 0.5257f, 0.8507f), new(0f, 0.5257f, -0.8507f), new(0.5257f, 0.8507f, 0f),
            new(0.5257f, -0.8507f, 0f), new(0.8507f, 0f, 0.5257f), new(-0.8507f, 0f, 0.5257f),
        };

        // Lotus: where each cup of petals starts, how steeply it rises, and how wide it opens.
        static readonly Vector3[] Cups = { new(-0.42f, 0.42f, 0.92f), new(-0.36f, 0.95f, 0.76f), new(-0.30f, 2.1f, 0.54f) };

        /// <summary>Is <paramref name="layout"/> one of the twelve?</summary>
        public static bool Draws(CytoplasmLayout layout) => layout >= CytoplasmLayout.Stairs;

        /// <summary>Is <paramref name="p"/> in the figure? The three directions are the ones the layouts turn round and lie across.</summary>
        public static bool Contains(CytoplasmLayout layout, Vector3 p, Vector3 axis, Vector3 acrossA, Vector3 acrossB)
        {
            float h = Vector3.Dot(axis, p), a = Vector3.Dot(acrossA, p), b = Vector3.Dot(acrossB, p);
            float r = Mathf.Sqrt(a * a + b * b), turn = Mathf.Atan2(b, a);
            return layout switch
            {
                CytoplasmLayout.Stairs => InStairs(h, r, turn),
                CytoplasmLayout.Lotus => InLotus(h, r, turn),
                CytoplasmLayout.Comets => InComets(p, axis),
                CytoplasmLayout.Spikes => InSpikes(p),
                CytoplasmLayout.Ladder => InLadder(h, a, b),
                CytoplasmLayout.Ripples => InRipples(h, r),
                CytoplasmLayout.Bell => InBell(h, r, turn),
                CytoplasmLayout.Shell => InShell(h, r, turn),
                CytoplasmLayout.Planet => InPlanet(h, r),
                CytoplasmLayout.Propeller => InPropeller(h, r, turn),
                CytoplasmLayout.Heart => InHeart(1f, h, a, b) && !InHeart(1.18f, h, a, b),
                CytoplasmLayout.Crown => InCrown(h, r, turn),
                _ => false,
            };
        }

        static bool InStairs(float h, float r, float turn)
        {
            float off = Near(h, 0.085f, out float step);
            float round = Near(turn - step * Mathf.PI / 7f, Mathf.PI, out _);
            bool post = r < 0.075f && Mathf.Abs(h) < 0.95f;
            return post || (Mathf.Abs(off) < 0.026f && Mathf.Abs(round) < 0.36f && r < 0.66f);
        }

        static bool InLotus(float h, float r, float turn)
        {
            for (int i = 0; i < Cups.Length; i++)
            {
                float low = Cups[i].x, rise = Cups[i].y, wide = Cups[i].z;
                float side = Near(turn - i * Mathf.PI / 6f, Mathf.PI / 3f, out _);
                float off = h - low - rise * r * r;
                if (off * off < 0.0009f * (1f + 4f * rise * rise * r * r) && r < wide * (1f - 2.26f * side * side)) return true;
            }
            return false;
        }

        static bool InComets(Vector3 p, Vector3 axis)
        {
            for (int i = 0; i < Paths.Length; i++)
            {
                Vector3 n = Paths[i], e = Vector3.Cross(n, axis).normalized, f = Vector3.Cross(n, e);
                float round = Paths[i].w, at = Heads[i];
                float h = Vector3.Dot(p, n), u = Vector3.Dot(p, e), v = Vector3.Dot(p, f);
                float x = u - round * Mathf.Cos(at), y = v - round * Mathf.Sin(at);
                if (x * x + y * y + h * h < 0.0169f) return true;
                float behind = Mathf.Repeat(Mathf.Atan2(v, u) - at, 2f * Mathf.PI) / 4.2f;
                float wide = 0.13f * (1f - Mathf.Min(behind, 1f)), off = Mathf.Sqrt(u * u + v * v) - round;
                if (off * off + h * h < wide * wide) return true;
            }
            return false;
        }

        static bool InSpikes(Vector3 p)
        {
            float along = 0f, far = p.sqrMagnitude;
            foreach (Vector3 point in Points) along = Mathf.Max(along, Mathf.Abs(Vector3.Dot(point, p)));
            float wide = 0.012f + 0.2067f * (1f - along);
            return far > 0.0484f && far - along * along < wide * wide;
        }

        static bool InLadder(float h, float a, float b)
        {
            float c = 0.40f * Mathf.Cos(3.4f * h), s = 0.40f * Mathf.Sin(3.4f * h);
            float one = (a - c) * (a - c) + (b - s) * (b - s), other = (a + c) * (a + c) + (b + s) * (b + s);
            if (Mathf.Min(one, other) < 0.0110f) return true;
            float off = Near(h, 0.15f, out float rung);
            c = Mathf.Cos(0.51f * rung);
            s = Mathf.Sin(0.51f * rung);
            float along = a * c + b * s, side = b * c - a * s;
            return side * side + off * off < 0.0018f && Mathf.Abs(along) < 0.40f;
        }

        static bool InRipples(float h, float r) =>
            Mathf.Abs(h - 0.13f * Mathf.Cos(19f * r) * Mathf.Exp(-1.2f * r)) < 0.042f && r < 0.97f;

        static bool InBell(float h, float r, float turn)
        {
            bool dome = Mathf.Abs(Mathf.Sqrt(r * r + (h - 0.22f) * (h - 0.22f)) - 0.60f) < 0.040f && h > 0.16f;
            bool rim = Mathf.Abs(r - 0.57f) < 0.05f && Mathf.Abs(h - 0.16f) < 0.05f;
            float side = r * Mathf.Sin(Near(turn - 0.5f * Mathf.Sin(4f * h), Mathf.PI / 4f, out _));
            float off = r - 0.40f - 0.06f * Mathf.Sin(7f * h);
            return dome || rim || (off * off + side * side < 0.0030f && h < 0.18f && h > -0.90f);
        }

        static bool InShell(float h, float r, float turn)
        {
            for (int lap = -1; lap <= 1; lap++)
            {
                float t = turn + 2f * Mathf.PI * lap + Mathf.PI;
                if (t <= -2f * Mathf.PI || t >= 6.6f) continue;
                float w = 0.13f * Mathf.Exp(0.165f * (t + 2f * Mathf.PI));
                if (Mathf.Abs(Mathf.Sqrt((r - w) * (r - w) + h * h) - 0.34f * w) < 0.030f) return true;
            }
            return false;
        }

        static bool InPlanet(float h, float r) =>
            Mathf.Abs(Mathf.Sqrt(r * r + h * h) - 0.34f) < 0.035f ||
            (Mathf.Abs(h) < 0.032f && r > 0.50f && r < 0.96f && Mathf.Abs(r - 0.74f) > 0.025f);

        static bool InPropeller(float h, float r, float turn)
        {
            if (r < 0.10f && Mathf.Abs(h) < 0.5f) return true;
            float side = Near(turn - 1.5f * h, 2f * Mathf.PI / 3f, out _);
            float across = r * Mathf.Sin(side), twist = 0.9f * (1f - r);
            float thick = h * Mathf.Cos(twist) - across * Mathf.Sin(twist), wide = h * Mathf.Sin(twist) + across * Mathf.Cos(twist);
            return r < 0.96f && Mathf.Cos(side) > 0f && Mathf.Abs(thick) < 0.052f &&
                   Mathf.Abs(wide) < 0.12f + 0.24f * Mathf.Sin(Mathf.PI * Mathf.Clamp01((r - 0.1f) / 0.88f));
        }

        static bool InHeart(float scale, float h, float a, float b)
        {
            float x = 1.45f * scale * a, y = scale * (1.45f * h + 0.12f), z = 1.45f * scale * b;
            float ball = x * x + 3.6f * z * z + y * y - 1f;
            return ball * ball * ball - (x * x + 0.18f * z * z) * y * y * y < 0f;
        }

        static bool InCrown(float h, float r, float turn)
        {
            float side = Near(turn, Mathf.PI / 4f, out _);
            bool wall = Mathf.Abs(r - 0.60f - 0.14f * h) < 0.035f && h > -0.42f && h < 0.60f - 1.2732f * Mathf.Abs(side);
            bool band = Mathf.Abs(r - 0.55f) < 0.07f && Mathf.Abs(h + 0.42f) < 0.07f;
            float outward = r * Mathf.Cos(side) - 0.69f, across = r * Mathf.Sin(side), up = h - 0.66f;
            return wall || band || outward * outward + across * across + up * up < 0.0100f;
        }

        /// <summary>How far <paramref name="t"/> is from the nearest whole number of steps, and how many that is.</summary>
        static float Near(float t, float step, out float count)
        {
            count = Mathf.Round(t / step);
            return t - count * step;
        }
    }
}
