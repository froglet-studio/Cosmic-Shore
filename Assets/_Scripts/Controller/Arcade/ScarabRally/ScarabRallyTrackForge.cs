using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Scarab Rally's Track Forge laps (Docs/Studios/TRACK_FORGE.md; Garrett and Yash, 2026-12-30: the Time-game tracks
    /// become three-dimensional, never planar and never symmetric, after real circuits, from one parametric curve that
    /// gets harder and faster with intensity). A track is confirmed in the tool as one line of text; the generator
    /// (<c>Tools/Build/author_scarab_rally_track_forge_assets.py</c>) runs the tool on that line and writes each
    /// intensity's centre line into <see cref="ScarabRallyTrackForgeData"/>. This class turns those numbers into the
    /// <see cref="ScarabRallyLap"/> the rings, the road, the scenery and the ruins already read.
    ///
    /// <para>No seed and nothing computed from one: the lap is authored numbers, so every peer, the card's preview and
    /// the tests build the same lap. The circuits of 2026-12-29 (<see cref="ScarabRallyCircuit"/>) are kept, and are
    /// what the mode races when the switch is off or a lap does not fit the cell (<see cref="LapFor"/>).</para>
    /// </summary>
    public static class ScarabRallyTrackForge
    {
        static int Rung(int intensity) => Mathf.Clamp(intensity, 1, 4) - 1;

        /// <summary>Whether <paramref name="intensity"/> has an authored lap.</summary>
        public static bool Has(int intensity)
        {
            int rung = Rung(intensity);
            var data = ScarabRallyTrackForgeData.Points;
            return rung < data.Length && data[rung].Length >= 3 * 24 && rung < ScarabRallyTrackForgeData.Ups.Length &&
                   ScarabRallyTrackForgeData.Ups[rung].Length == data[rung].Length && rung < ScarabRallyTrackForgeData.Rings.Length;
        }

        /// <summary>The authored lap at <paramref name="intensity"/>, cell-local, or null when there is none. The road's
        /// half width, the rings a lap and the mouths are the game's own (<see cref="ScarabRallyCircuit.HalfWidth"/>,
        /// <see cref="ScarabRallyCircuit.RingsPerLap"/>, <see cref="ScarabRallyCourse.RingRadiusForIntensity"/>).</summary>
        public static ScarabRallyLap Build(int intensity)
        {
            if (!Has(intensity)) return null;
            int rung = Rung(intensity);
            float[] points = ScarabRallyTrackForgeData.Points[rung], ups = ScarabRallyTrackForgeData.Ups[rung];
            int n = points.Length / 3;
            var lap = new ScarabRallyLap
            {
                Intensity = rung + 1, HalfWidth = ScarabRallyCircuit.HalfWidth(intensity), TrackForge = true,
                Points = new Vector3[n], Tangents = new Vector3[n], Ups = new Vector3[n], Sides = new Vector3[n],
                Radius = new float[n], TurnSign = new int[n],
                RingSamples = (int[])ScarabRallyTrackForgeData.Rings[rung].Clone(),
            };
            for (int i = 0; i < n; i++) lap.Points[i] = new Vector3(points[3 * i], points[3 * i + 1], points[3 * i + 2]);
            float length = 0f;
            for (int i = 0; i < n; i++) length += (lap.Points[(i + 1) % n] - lap.Points[i]).magnitude;
            lap.Length = length;
            lap.Spacing = length / n;
            for (int i = 0; i < n; i++)
            {
                // The same frame the circuits have: the direction of travel, the authored up squared to it, and the
                // road's right. The tool leans the up into each bend and twists it along the lap.
                Vector3 t = (lap.Points[(i + 1) % n] - lap.Points[(i + n - 1) % n]).normalized;
                var up = new Vector3(ups[3 * i], ups[3 * i + 1], ups[3 * i + 2]);
                up = (up - t * Vector3.Dot(up, t)).normalized;
                lap.Tangents[i] = t;
                lap.Ups[i] = up;
                lap.Sides[i] = Vector3.Cross(up, t);
            }
            ScarabRallyCircuit.MeasureBends(lap);
            return lap;
        }

        /// <summary>Whether <paramref name="lap"/>'s road stands inside the shell <paramref name="inner"/>..<paramref name="outer"/>:
        /// both kerbs, at every sample. An authored lap is a fixed size (the circuits are cut to the shell instead).</summary>
        public static bool Fits(ScarabRallyLap lap, float inner, float outer)
        {
            if (lap == null) return false;
            float lo = inner * inner, hi = outer * outer;
            for (int i = 0; i < lap.Count; i++)
                for (int s = -1; s <= 1; s += 2)
                {
                    float r = (lap.Points[i] + lap.Sides[i] * (s * lap.HalfWidth)).sqrMagnitude;
                    if (r < lo || r > hi) return false;
                }
            return true;
        }

        /// <summary>
        /// THE lap the mode races at <paramref name="intensity"/> in the shell <paramref name="inner"/>..<paramref name="outer"/>:
        /// the Track Forge lap when <paramref name="trackForgeLaps"/> asks for it, it exists and its road fits the shell,
        /// else the circuit. The course source (the rings) and the controller (the road under them) both ask here, so
        /// they cannot disagree; <see cref="ScarabRallyLap.TrackForge"/> says which one came back.
        /// </summary>
        public static ScarabRallyLap LapFor(int intensity, float inner, float outer, bool trackForgeLaps)
        {
            if (trackForgeLaps)
            {
                var lap = Build(intensity);
                if (Fits(lap, inner, outer)) return lap;
            }
            return ScarabRallyCircuit.Build(intensity, inner, outer);
        }
    }
}
