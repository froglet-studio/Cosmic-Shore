using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One lap of a Scarab Rally circuit, sampled every <see cref="ScarabRallyCircuit.Step"/> u along its centre
    /// line, cell-local. Everything the rings, the road (<see cref="ScarabRallyRoad"/>) and the scenery
    /// (<see cref="ScarabRallyScenery"/>) are built from.</summary>
    public sealed class ScarabRallyLap
    {
        public int Intensity;
        /// <summary>The lap's length (u) and the spacing between two samples (u, close to 12).</summary>
        public float Length, Spacing;
        /// <summary>Half the road's width (u): the kerbs stand this far either side of the centre line.</summary>
        public float HalfWidth;
        /// <summary>Per sample: the centre line, the direction of travel, the road's up and its right
        /// (<c>Cross(Up, Tangent)</c>).</summary>
        public Vector3[] Points, Tangents, Ups, Sides;
        /// <summary>Per sample: the radius of the bend (u; <see cref="ScarabRallyCircuit.Straight"/> on a straight) and
        /// which way it turns (+1 toward <see cref="Sides"/>, -1 away, 0 on a straight).</summary>
        public float[] Radius;
        public int[] TurnSign;
        /// <summary>The sample each ring stands on, in race order. Ring 0 is the start line's.</summary>
        public int[] RingSamples;
        /// <summary>True for a lap authored in Track Forge (<see cref="ScarabRallyTrackForge"/>), false for a circuit.</summary>
        public bool TrackForge;

        public int Count => Points.Length;
        public int Wrap(int i) => ((i % Count) + Count) % Count;
        /// <summary>Samples from <paramref name="from"/> forward to <paramref name="to"/> round the lap.</summary>
        public int Ahead(int from, int to) => Wrap(to - from);
    }

    /// <summary>
    /// Scarab Rally's circuits (SCARABRALLY.md "The circuits", Yash 2026-12-29): one closed lap per intensity, built
    /// like Skim Race's ladder (a simple circle, an undulating tilted loop, a three-lobed circuit, a five-lobed knot of
    /// hairpins) and raced the same number of rings (24 / 30 / 28 / 26: rings a lap x laps), but cut for the Scarab:
    /// every corner is an arc whose radius is stated against the hull's full-throttle circle
    /// (<see cref="ScarabRallyCourse.FullThrottleRadius"/>, ~87 u), so a corner is a lift, a drift or a perfect line.
    ///
    /// <para>The lap is a polygon with filleted corners, lifted and tilted out of its plane, then sampled evenly. It
    /// reads nothing but the intensity and the shell, so every peer, the card's preview and the tests build the same
    /// lap with no seed and nothing to retry.</para>
    /// </summary>
    public static class ScarabRallyCircuit
    {
        /// <summary>The sample spacing asked for (u). The lap is cut into a whole number of samples near it.</summary>
        public const float Step = 12f;

        /// <summary>The bend radius reported on a straight.</summary>
        public const float Straight = 1e6f;

        /// <summary>A sample is "straight" when its bend is wider than this (u).</summary>
        public const float StraightAbove = 1500f;

        static int Rung(int intensity) => Mathf.Clamp(intensity, 1, 4) - 1;

        /// <summary>Rings a lap: 8, 10, 14, 13.</summary>
        public static int RingsPerLap(int intensity) => new[] { 8, 10, 14, 13 }[Rung(intensity)];

        /// <summary>Laps a race: 3, 3, 2, 2. With <see cref="RingsPerLap"/>: 24, 30, 28, 26 rings, Skim Race's own
        /// four targets (SKIMRACE.md "The ladder as it stands").</summary>
        public static int Laps(int intensity) => new[] { 3, 3, 2, 2 }[Rung(intensity)];

        /// <summary>Half the road's width: 84, 64, 50, 40 u. Never under the mouth + 18 u, and at I4 exactly one juke
        /// (<see cref="ScarabRallyCourse.JukeOffset"/>), so the two halves of the road are one juke apart.</summary>
        public static float HalfWidth(int intensity) => new[] { 84f, 64f, 50f, 40f }[Rung(intensity)];

        /// <summary>The radius of the tight corners: none (I1 is a circle), 170, 95, 64 u. I2's is wider than the
        /// full-throttle circle (hold the throttle and steer); I3's is at it; I4's is inside it.</summary>
        public static float CornerRadius(int intensity) => new[] { 0f, 170f, 95f, 64f }[Rung(intensity)];

        /// <summary>The lap at <paramref name="intensity"/> inside the shell <paramref name="inner"/>..<paramref name="outer"/>
        /// (cell-local radii, <see cref="RaceCourseSource.ResolveShell"/>).</summary>
        public static ScarabRallyLap Build(int intensity, float inner, float outer)
        {
            int rung = Rung(intensity);
            float half = HalfWidth(intensity);
            // The road, kerbs and berms included, stays inside the shell.
            float lo = inner + half + 20f, hi = Mathf.Max(lo + 120f, outer - half - 20f);

            var corners = new List<Vector3>();
            var radii = new List<float>();
            float tilt;
            switch (rung)
            {
                case 0:   // a flat circle, 60% of the way out
                {
                    float r = Mathf.Lerp(lo, hi, 0.6f);
                    const int sides = 720;   // chords far shorter than a sample, so the circle reads as one bend
                    for (int k = 0; k < sides; k++)
                    {
                        float a = k * Mathf.PI * 2f / sides;
                        corners.Add(new Vector3(r * Mathf.Cos(a), 0f, r * Mathf.Sin(a)));
                        radii.Add(0f);
                    }
                    tilt = 0f;
                    break;
                }
                case 1:   // an undulating five-cornered loop, tilted
                {
                    float r = Mathf.Lerp(lo, hi, 0.85f);
                    for (int k = 0; k < 5; k++)
                    {
                        float a = k * Mathf.PI * 2f / 5f;
                        corners.Add(new Vector3(r * Mathf.Cos(a), 110f * Mathf.Sin(2f * a), r * Mathf.Sin(a)));
                        radii.Add(CornerRadius(intensity));
                    }
                    tilt = 15f;
                    break;
                }
                case 2:   // three lobes: a hairpin at each tip, a long sweep past the nucleus between them
                {
                    for (int k = 0; k < 6; k++)
                    {
                        float a = k * Mathf.PI / 3f;
                        bool tip = k % 2 == 0;
                        float r = tip ? hi : lo + 10f;
                        corners.Add(new Vector3(r * Mathf.Cos(a), tip ? 90f : -90f, r * Mathf.Sin(a)));
                        radii.Add(tip ? CornerRadius(intensity) : 300f);
                    }
                    tilt = 10f;
                    break;
                }
                default:  // five lobes: a hairpin at each tip, a kink the other way at each root, rising and falling
                {
                    for (int k = 0; k < 10; k++)
                    {
                        float a = k * Mathf.PI / 5f;
                        bool tip = k % 2 == 0;
                        float r = tip ? hi : lo + 40f;
                        float lift = 150f * Mathf.Sin(2f * a);
                        corners.Add(new Vector3(r * Mathf.Cos(a), tip ? lift : -0.5f * lift, r * Mathf.Sin(a)));
                        radii.Add(tip ? CornerRadius(intensity) : 110f);
                    }
                    tilt = 0f;
                    break;
                }
            }

            // Tilt the whole lap about the cell's x axis.
            float ct = Mathf.Cos(tilt * Mathf.Deg2Rad), st = Mathf.Sin(tilt * Mathf.Deg2Rad);
            var planeUp = new Vector3(0f, ct, st);
            for (int k = 0; k < corners.Count; k++)
            {
                var c = corners[k];
                corners[k] = new Vector3(c.x, c.y * ct - c.z * st, c.y * st + c.z * ct);
            }

            var line = Fillet(corners, radii);
            return Sample(line, planeUp, intensity, half);
        }

        /// <summary>The lap's rings, in race order, cell-local: each on the centre line, facing down the road.</summary>
        public static List<RaceGate> Rings(ScarabRallyLap lap)
        {
            float radius = ScarabRallyCourse.RingRadiusForIntensity(lap.Intensity);
            var rings = new List<RaceGate>(lap.RingSamples.Length);
            foreach (int s in lap.RingSamples) rings.Add(new RaceGate(lap.Points[s], lap.Tangents[s], radius));
            return rings;
        }

        /// <summary>The nearest distance (u) from <paramref name="p"/> to the lap's centre line.</summary>
        public static float DistanceToCentreLine(ScarabRallyLap lap, Vector3 p)
        {
            float best = float.MaxValue;
            int n = lap.Count;
            for (int i = 0; i < n; i++)
            {
                Vector3 a = lap.Points[i], ab = lap.Points[(i + 1) % n] - a;
                float t = Mathf.Clamp01(Vector3.Dot(p - a, ab) / Mathf.Max(1e-6f, ab.sqrMagnitude));
                float d = (a + ab * t - p).sqrMagnitude;
                if (d < best) best = d;
            }
            return Mathf.Sqrt(best);
        }

        /// <summary>Fills <see cref="ScarabRallyLap.Radius"/> and <see cref="ScarabRallyLap.TurnSign"/> from the lap's
        /// points, tangents and sides: the bend, measured over two samples either side so a fillet's first sample is
        /// not read as a spike. One definition for the circuits and the Track Forge laps (<see cref="ScarabRallyTrackForge"/>).</summary>
        public static void MeasureBends(ScarabRallyLap lap)
        {
            int n = lap.Count;
            for (int i = 0; i < n; i++)
            {
                Vector3 bend = (lap.Tangents[(i + 2) % n] - lap.Tangents[(i + n - 2) % n]) / (4f * lap.Spacing);
                float k = bend.magnitude;
                lap.Radius[i] = k < 1f / Straight ? Straight : 1f / k;
                float side = Vector3.Dot(bend, lap.Sides[i]);
                lap.TurnSign[i] = lap.Radius[i] > StraightAbove ? 0 : (side >= 0f ? 1 : -1);
            }
        }

        // ── Construction ─────────────────────────────────────────────────────

        /// <summary>The closed polygon with each corner replaced by an arc of its radius (0 = keep the corner).</summary>
        static List<Vector3> Fillet(List<Vector3> corners, List<float> radii)
        {
            int n = corners.Count;
            var line = new List<Vector3>(n * 12);
            for (int k = 0; k < n; k++)
            {
                Vector3 a = corners[(k + n - 1) % n], b = corners[k], c = corners[(k + 1) % n];
                Vector3 u = (a - b).normalized, v = (c - b).normalized;
                float inside = Mathf.Acos(Mathf.Clamp(Vector3.Dot(u, v), -1f, 1f));   // the corner's inside angle
                float turn = Mathf.PI - inside;
                if (radii[k] <= 0f || turn < 0.02f) { line.Add(b); continue; }

                float tanHalf = Mathf.Tan(inside * 0.5f);
                float reach = Mathf.Min(radii[k] / tanHalf, 0.45f * Mathf.Min((a - b).magnitude, (c - b).magnitude));
                float radius = reach * tanHalf;
                Vector3 centre = b + (u + v).normalized * (radius / Mathf.Sin(inside * 0.5f));
                Vector3 from = b + u * reach - centre, to = b + v * reach - centre;
                int steps = Mathf.Max(2, Mathf.CeilToInt(radius * turn / 6f));
                for (int s = 0; s <= steps; s++)
                {
                    // from and to are the same length and under 180 degrees apart: turn one into the other.
                    float f = s / (float)steps;
                    float w0 = Mathf.Sin((1f - f) * turn) / Mathf.Sin(turn), w1 = Mathf.Sin(f * turn) / Mathf.Sin(turn);
                    line.Add(centre + from * w0 + to * w1);
                }
            }
            return line;
        }

        /// <summary>The closed line cut into even samples, with its frame, its bends and its rings.</summary>
        static ScarabRallyLap Sample(List<Vector3> line, Vector3 planeUp, int intensity, float half)
        {
            int m = line.Count;
            var along = new float[m + 1];
            for (int i = 0; i < m; i++) along[i + 1] = along[i] + (line[(i + 1) % m] - line[i]).magnitude;
            float length = along[m];
            int n = Mathf.Max(24, Mathf.RoundToInt(length / Step));
            float spacing = length / n;

            var lap = new ScarabRallyLap
            {
                Intensity = Mathf.Clamp(intensity, 1, 4), Length = length, Spacing = spacing, HalfWidth = half,
                Points = new Vector3[n], Tangents = new Vector3[n], Ups = new Vector3[n], Sides = new Vector3[n],
                Radius = new float[n], TurnSign = new int[n],
            };
            int seg = 0;
            for (int i = 0; i < n; i++)
            {
                float s = i * spacing;
                while (seg < m - 1 && along[seg + 1] < s) seg++;
                float f = (s - along[seg]) / Mathf.Max(1e-6f, along[seg + 1] - along[seg]);
                lap.Points[i] = Vector3.Lerp(line[seg], line[(seg + 1) % m], f);
            }
            for (int i = 0; i < n; i++)
            {
                Vector3 t = (lap.Points[(i + 1) % n] - lap.Points[(i + n - 1) % n]).normalized;
                Vector3 up = (planeUp - t * Vector3.Dot(planeUp, t)).normalized;
                lap.Tangents[i] = t;
                lap.Ups[i] = up;
                lap.Sides[i] = Vector3.Cross(up, t);
            }
            MeasureBends(lap);

            // Ring 0 where the road has run straight for a start line's length behind it; the rest evenly round the lap.
            int start = 0, behind = Mathf.CeilToInt(280f / spacing), run = 0;
            for (int i = 0; i < 2 * n; i++)
            {
                run = lap.Radius[i % n] > StraightAbove ? run + 1 : 0;
                if (run >= behind) { start = i % n; break; }
            }
            int rings = RingsPerLap(intensity);
            lap.RingSamples = new int[rings];
            for (int r = 0; r < rings; r++) lap.RingSamples[r] = (start + Mathf.RoundToInt(r * (float)n / rings)) % n;
            return lap;
        }
    }
}
