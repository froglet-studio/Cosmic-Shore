using System;
using System.Collections.Generic;
using CosmicShore.Engine;

namespace Amoebius
{
    /// <summary>
    /// What a picture of a level needs to know before the film camera takes it (<c>FilmCamera</c>, the Froglet Atlas's
    /// New picture button): from which side and how far off the level fills the frame, and how big the vessel in it is.
    /// </summary>
    public static class LevelFrame
    {
        /// <summary>The scale that frames a hull followed from this far: 1 for the Squirrel's 17 units, and for a hull that does not say.</summary>
        public static float FitScale(float follow) => follow <= 0f ? 1f : Math.Clamp(follow / 17f, 0.4f, 80f);

        /// <summary>Fewer prisms than this do not say where a level is.</summary>
        public const int Enough = 60;

        /// <summary>
        /// The side a level shows most of itself from, as a turn round it: where its prisms cover the largest patch of the
        /// frame. A track that stands on its edge is a line from the wrong side. The usual side (35 round) stays unless
        /// another shows clearly more.
        /// </summary>
        public static float Broadside(List<Vector3> prisms, float above)
        {
            var middle = Vector3.zero;
            foreach (var p in prisms) middle += p;
            middle /= Math.Max(prisms.Count, 1);
            float round = 35f, best = Patch(prisms, middle, round, above) * 1.25f;
            for (int a = 0; a < 360; a += 15)
            {
                float seen = Patch(prisms, middle, a, above);
                if (seen <= best) continue;
                best = seen;
                round = a;
            }
            return round;
        }

        /// <summary>
        /// Where to look and how far to stand off, turned this way, so the level fills the frame: nine in ten of its prisms
        /// are in it, so a stray one far out does not make the rest a dot. False with too few to tell.
        /// </summary>
        /// <param name="wide">Half the frame's width at a distance of one (the tangent of half its view); <paramref name="high"/> the same up it.</param>
        public static bool Fill(List<Vector3> prisms, Quaternion turn, float wide, float high, out Vector3 look, out float away)
        {
            look = Vector3.zero;
            away = 0f;
            int n = prisms.Count;
            if (n < Enough) return false;
            Vector3 across = turn * Vector3.right, over = turn * Vector3.up, into = turn * Vector3.forward;
            float x = Middle(prisms, across), y = Middle(prisms, over), z = Middle(prisms, into);
            look = across * x + over * y + into * z;
            var need = new float[n];
            for (int i = 0; i < n; i++)
            {
                var p = prisms[i] - look;
                need[i] = Math.Max(Math.Abs(Vector3.Dot(p, across)) / wide, Math.Abs(Vector3.Dot(p, over)) / high) - Vector3.Dot(p, into);
            }
            Array.Sort(need);
            away = Math.Max(need[(int)(n * 0.9f)], 20f);
            return true;
        }

        /// <summary>
        /// Where the rising camera stands off the vessel (its nose along +z) and which way is up in the picture, at
        /// <paramref name="t"/> of the way: from just under the hull at <paramref name="at"/> degrees round it (180 is ahead
        /// of the nose), a third as far off as it ends, to straight above it with the nose at the top of the frame.
        /// </summary>
        public static (Vector3 off, Vector3 up) Rise(float t, float at, float away)
        {
            t = Math.Clamp(t, 0f, 1f);
            t = t * t * t * (t * (t * 6f - 15f) + 10f);   // starts and stops without a jerk
            float round = at * (1f - t) * Mathf.Deg2Rad, height = (-8f + 98f * t) * Mathf.Deg2Rad;
            // it ends 0 degrees round, behind the vessel, and tips over it from there: that puts the nose at the top
            var flat = new Vector3(MathF.Sin(round), 0f, -MathF.Cos(round));
            var from = flat * MathF.Cos(height) + Vector3.up * MathF.Sin(height);
            return (from * (away * (0.33f + 0.67f * t)), Vector3.up * MathF.Cos(height) - flat * MathF.Sin(height));
        }

        /// <summary>Halfway between the ends of the prisms along a line, the outermost twentieth at each end left out.</summary>
        static float Middle(List<Vector3> prisms, Vector3 along)
        {
            var at = new float[prisms.Count];
            for (int i = 0; i < at.Length; i++) at[i] = Vector3.Dot(prisms[i], along);
            Array.Sort(at);
            int cut = at.Length / 20;
            return (at[cut] + at[at.Length - 1 - cut]) * 0.5f;
        }

        /// <summary>How much of the frame the prisms cover from there: the area of their spread across and up it.</summary>
        static float Patch(List<Vector3> prisms, Vector3 centre, float at, float up)
        {
            var turn = Quaternion.Euler(up, at, 0f);
            Vector3 across = turn * Vector3.right, over = turn * Vector3.up;
            double xx = 0, yy = 0, xy = 0;
            foreach (var p in prisms)
            {
                double x = Vector3.Dot(p - centre, across), y = Vector3.Dot(p - centre, over);
                xx += x * x;
                yy += y * y;
                xy += x * y;
            }
            return (float)(Math.Sqrt(Math.Max(xx * yy - xy * xy, 0)) / prisms.Count);
        }
    }
}
