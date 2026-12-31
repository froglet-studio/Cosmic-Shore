using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Scarab Rally's Track Forge laps (Docs/Studios/TRACK_FORGE.md, SCARABRALLY.md "The Track Forge laps"): what
    /// Garrett and Yash asked of a Time-game track (2026-12-30), measured on the numbers the game loads
    /// (<see cref="ScarabRallyTrackForgeData"/>) as <see cref="ScarabRallyTrackForge"/> builds them. Every lap is closed,
    /// stands inside the cell with its road, holds its intensity's corner floor, carries the game's ring count, leaves
    /// its plane and does NOT map onto itself; the circuits of 2026-12-29 are kept and do. Runs without Unity through
    /// <c>bash Tools/Build/scarab_rally_road_harness/run.sh</c>.
    /// </summary>
    [TestFixture]
    public class ScarabRallyTrackForgeTests
    {
        const float Inner = 480f, Outer = 1080f;   // MinigameScarabRally's shell (courseInnerRadiusFallback, courseOuterRadius)

        /// <summary>The tool's bar: a track is unlike itself when the miss is 15% of its radius or more.</summary>
        const double MinAsymmetry = 0.15;
        /// <summary>The corner floors the tool cuts to: I1's is the tool's own (the circle had no corner), the others
        /// are <see cref="ScarabRallyCircuit.CornerRadius"/>.</summary>
        static readonly float[] Floors = { 260f, 170f, 95f, 64f };

        static ScarabRallyLap Lap(int intensity) => ScarabRallyTrackForge.Build(intensity);

        [Test]
        public void EveryIntensity_HasAnAuthoredLap([Values(1, 2, 3, 4)] int intensity)
        {
            Assert.IsTrue(ScarabRallyTrackForge.Has(intensity));
            var lap = Lap(intensity);
            Assert.IsNotNull(lap);
            Assert.IsTrue(lap.TrackForge);
            Assert.AreEqual(intensity, lap.Intensity);
            Assert.AreEqual(ScarabRallyCircuit.HalfWidth(intensity), lap.HalfWidth, 1e-4f, "the road keeps the game's width");
            Assert.AreEqual(ScarabRallyTrackForgeData.Length[intensity - 1], lap.Length, 0.002f * lap.Length, "the lap the generator stated");
        }

        [Test]
        public void EveryLap_IsAClosedEvenLine([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            Assert.AreEqual(ScarabRallyCircuit.Step, lap.Spacing, 0.2f, "cut at the game's sample spacing");
            // Every step, the one from the last sample back to the first included: that one is what makes it a closed lap.
            for (int i = 0; i < lap.Count; i++)
            {
                float step = (lap.Points[(i + 1) % lap.Count] - lap.Points[i]).magnitude;
                Assert.That(step, Is.InRange(0.9f * lap.Spacing, 1.02f * lap.Spacing), $"sample {i}'s step");
            }
        }

        [Test]
        public void EveryLap_StandsInsideTheShell_WithItsRoad([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            Assert.IsTrue(ScarabRallyTrackForge.Fits(lap, Inner, Outer));
            for (int i = 0; i < lap.Count; i++)
                for (int s = -1; s <= 1; s += 2)
                {
                    float r = (lap.Points[i] + lap.Sides[i] * (s * lap.HalfWidth)).magnitude;
                    Assert.That(r, Is.InRange(Inner, Outer), $"sample {i}'s kerb on side {s}");
                }
        }

        [Test]
        public void TheFrame_IsWhatTheRoadReads([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            for (int i = 0; i < lap.Count; i++)
            {
                Assert.AreEqual(1f, lap.Tangents[i].magnitude, 1e-3f, $"sample {i}'s tangent");
                Assert.AreEqual(1f, lap.Ups[i].magnitude, 1e-3f, $"sample {i}'s up");
                Assert.AreEqual(0f, Vector3.Dot(lap.Ups[i], lap.Tangents[i]), 1e-3f, $"sample {i}'s up is square to the road");
                Assert.Less((lap.Sides[i] - Vector3.Cross(lap.Ups[i], lap.Tangents[i])).magnitude, 1e-4f, $"sample {i}'s side");
                Assert.Greater(Vector3.Dot(lap.Tangents[i], lap.Points[(i + 1) % lap.Count] - lap.Points[i]), 0f, $"sample {i} runs forward");
                Assert.Greater(Vector3.Dot(lap.Ups[i], lap.Ups[(i + 1) % lap.Count]), 0.9f, $"the road's up jumps after sample {i}");
                Assert.Greater(lap.Radius[i], 0f);
                Assert.IsTrue(lap.TurnSign[i] is -1 or 0 or 1);
                Assert.AreEqual(lap.Radius[i] > ScarabRallyCircuit.StraightAbove, lap.TurnSign[i] == 0, $"sample {i}'s turn sign");
            }
        }

        [Test]
        public void EveryLap_HoldsItsCornerFloor([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            float floor = Floors[intensity - 1];
            Assert.AreEqual(floor, ScarabRallyTrackForgeData.CornerFloor[intensity - 1], 0.5f, "the floor the tool cut to");
            if (intensity > 1) Assert.AreEqual(ScarabRallyCircuit.CornerRadius(intensity), floor, 0.5f, "the circuit's own corner");
            // Measured as the tool measures it: the circle through three points 30% of the floor apart. The tool's own
            // check passes a track at 93% of its floor.
            float tight = TightestBend(lap, 0.3f * floor);
            Assert.GreaterOrEqual(tight, 0.93f * floor, $"tightest bend {tight:F0} u");
            Assert.AreEqual(ScarabRallyTrackForgeData.Tightest[intensity - 1], tight, 0.06f * floor, "the tightest bend the tool stated");
        }

        [Test]
        public void TheCorners_AskMoreOfTheScarab_RungByRung()
        {
            float last = float.MaxValue;
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                float tight = TightestBend(Lap(intensity), 0.3f * Floors[intensity - 1]);
                Assert.Less(tight, last, $"intensity {intensity} is no tighter than the one before");
                last = tight;
            }
            Assert.Greater(TightestBend(Lap(2), 0.3f * Floors[1]), ScarabRallyCourse.FullThrottleRadius, "I2: hold the throttle and steer");
            Assert.Less(TightestBend(Lap(4), 0.3f * Floors[3]), ScarabRallyCourse.FullThrottleRadius, "I4: inside the full-throttle circle");
        }

        [Test]
        public void TheRings_AreTheGamesCount_InRaceOrder([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            Assert.AreEqual(ScarabRallyCircuit.RingsPerLap(intensity), lap.RingSamples.Length);
            Assert.AreEqual(0, lap.RingSamples[0], "the start ring stands on the lap's first sample");
            for (int r = 1; r < lap.RingSamples.Length; r++)
            {
                Assert.Greater(lap.RingSamples[r], lap.RingSamples[r - 1], $"ring {r} is not ahead of ring {r - 1}");
                Assert.Less(lap.RingSamples[r], lap.Count);
            }
            var rings = ScarabRallyCircuit.Rings(lap);
            for (int r = 0; r < rings.Count; r++)
            {
                Assert.AreEqual(ScarabRallyCourse.RingRadiusForIntensity(intensity), rings[r].Radius, 1e-4f, "the game's mouth");
                Assert.Greater(lap.HalfWidth, rings[r].Radius, "a mouth wider than its road");
            }
        }

        [Test]
        public void TheRace_IsTheSameRingsAndLaps_OnTrackForgeLaps()
        {
            var source = new ScarabRallyCourseSource { TrackForgeLaps = true };
            int[] race = { 24, 30, 28, 26 };
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var rings = source.Build(new RaceCourseRequest(1, intensity, source.AuthoredGateTarget(intensity), Inner, Outer, null),
                                         out string failure);
                Assert.IsNull(failure);
                Assert.AreEqual(race[intensity - 1], rings.Count * source.LapsPerRace(intensity), $"I{intensity}: laps x the rings laid");
                var lap = Lap(intensity);
                for (int r = 0; r < rings.Count; r++)
                    Assert.Less((rings[r].Position - lap.Points[lap.RingSamples[r]]).magnitude, 1e-3f, $"I{intensity} ring {r} is on the lap");
            }
        }

        [Test]
        public void NoLap_MapsOntoItself([Values(1, 2, 3, 4)] int intensity)
        {
            double miss = Asymmetry(Lap(intensity).Points);
            Assert.GreaterOrEqual(miss, MinAsymmetry, $"the lap fits over itself turned, backward or mirrored to {miss:F3} of its radius");
            Assert.AreEqual(ScarabRallyTrackForgeData.Asymmetry[intensity - 1], miss, 0.03, "the asymmetry the tool stated");
        }

        [Test]
        public void TheCircuits_AreKept_AndDoMapOntoThemselves([Values(1, 2, 3, 4)] int intensity)
        {
            // The control for the measure above, and the reason for the new laps: each circuit of 2026-12-29 is a shape
            // turned or mirrored onto itself.
            var circuit = ScarabRallyCircuit.Build(intensity, Inner, Outer);
            Assert.IsFalse(circuit.TrackForge);
            Assert.Less(Asymmetry(circuit.Points), MinAsymmetry);
        }

        [Test]
        public void NoLap_LiesInOnePlane([Values(1, 2, 3, 4)] int intensity)
        {
            double depth = Depth(Lap(intensity).Points);
            Assert.GreaterOrEqual(depth, 0.15, "how deep the lap is against how wide (0 = flat)");
            Assert.AreEqual(ScarabRallyTrackForgeData.Depth[intensity - 1], depth, 0.03, "the depth the tool stated");
        }

        [Test]
        public void TheSameIntensity_IsTheSameLap_OnEveryPeer([Values(1, 2, 3, 4)] int intensity)
        {
            ScarabRallyLap a = Lap(intensity), b = Lap(intensity);
            Assert.AreEqual(a.Count, b.Count);
            for (int i = 0; i < a.Count; i++)
            {
                Assert.IsTrue(a.Points[i] == b.Points[i] && a.Ups[i] == b.Ups[i] && a.Tangents[i] == b.Tangents[i]);
                Assert.IsTrue(a.Radius[i] == b.Radius[i] && a.TurnSign[i] == b.TurnSign[i]);
            }
            for (int r = 0; r < a.RingSamples.Length; r++) Assert.AreEqual(a.RingSamples[r], b.RingSamples[r]);
        }

        // ── The switch ───────────────────────────────────────────────────────

        [Test]
        public void TheSwitch_PicksTheLap_AndALapThatDoesNotFitFallsBackToItsCircuit([Values(1, 2, 3, 4)] int intensity)
        {
            var off = ScarabRallyTrackForge.LapFor(intensity, Inner, Outer, false);
            var circuit = ScarabRallyCircuit.Build(intensity, Inner, Outer);
            Assert.IsFalse(off.TrackForge);
            Assert.AreEqual(circuit.Count, off.Count);
            for (int i = 0; i < off.Count; i++) Assert.IsTrue(off.Points[i] == circuit.Points[i], "off is today's circuit, untouched");

            Assert.IsTrue(ScarabRallyTrackForge.LapFor(intensity, Inner, Outer, true).TrackForge);
            // A cell whose nucleus reaches further out than the lap was authored for: the circuit, cut to that shell.
            Assert.IsFalse(ScarabRallyTrackForge.LapFor(intensity, 700f, Outer, true).TrackForge);
        }

        [Test]
        public void TheShippedDefault_IsWhetherTheRecipeWasConfirmed()
        {
            Assert.AreEqual(ScarabRallyTrackForgeData.Confirmed, ScarabRallyCourseSource.DefaultTrackForgeLaps);
            Assert.AreEqual(ScarabRallyTrackForgeData.Confirmed, new ScarabRallyCourseSource().TrackForgeLaps);
            Assert.IsTrue(ScarabRallyTrackForgeData.RecipeLine.StartsWith("scarab", StringComparison.Ordinal));
        }

        // ── The road and the scenery on a Track Forge lap ────────────────────

        [Test]
        public void TheRoad_LaysOnEveryLap_AndKeepsItsRules([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            var parts = new List<ScarabRallyRoadPart>();
            var walls = new List<ScarabRallyWall>();
            ScarabRallyRoad.Lay(lap, parts, walls);
            int kerbs = 0;
            float mouth = ScarabRallyCourse.RingRadiusForIntensity(intensity);
            foreach (var p in parts)
            {
                if (p.Role == ScarabRallyRoad.Kerb) kerbs++;
                if (p.Role == ScarabRallyRoad.Wall) continue;
                Vector3 off = p.Position - lap.Points[p.Sample];
                float across = Mathf.Abs(Vector3.Dot(off, lap.Sides[p.Sample])), up = Vector3.Dot(off, lap.Ups[p.Sample]);
                Assert.IsTrue(up < -0.5f * lap.HalfWidth || across > lap.HalfWidth - 2f, $"a role {p.Role} prism in the road");
                foreach (int ring in lap.RingSamples)
                {
                    Vector3 from = p.Position - lap.Points[ring];
                    if (Mathf.Abs(Vector3.Dot(from, lap.Tangents[ring])) > 12f) continue;
                    Assert.Greater(from.magnitude, mouth + 1f, $"a role {p.Role} prism in a ring's mouth");
                }
            }
            Assert.AreEqual(2 * ((lap.Count + ScarabRallyRoad.KerbEvery - 1) / ScarabRallyRoad.KerbEvery), kerbs, "a kerb pair every 36 u");
            foreach (var wall in walls)
            {
                Assert.AreEqual(0, lap.TurnSign[wall.Sample], "a wall in a bend");
                foreach (int ring in lap.RingSamples)
                    Assert.GreaterOrEqual(Mathf.Min(lap.Ahead(ring, wall.Sample), lap.Ahead(wall.Sample, ring)) * lap.Spacing,
                                          ScarabRallyRoad.RingKeep - lap.Spacing, "a wall at a ring");
            }
        }

        [Test]
        public void TheScenery_LaysOnEveryLap_AndKeepsOffTheRoad([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            var scenery = new List<SkimRaceSetPiecePart>();
            ScarabRallyScenery.Lay(lap, null, null, scenery);
            Assert.IsNotEmpty(scenery);
            float keep = lap.HalfWidth + ScarabRallyScenery.RoadGap(intensity);
            foreach (var p in scenery)
                Assert.GreaterOrEqual(ScarabRallyCircuit.DistanceToCentreLine(lap, p.Position) + 0.5f, keep, $"a {p.Shape} prism at {p.Position}");
        }

        // ── The measures (the tool's own, Docs/Studios/TrackForge/track.js, in a small form) ──

        /// <summary>The tightest bend (u): the circle through each sample and the two <paramref name="reach"/> u either
        /// side of it (track.js <c>curvatures</c>).</summary>
        static float TightestBend(ScarabRallyLap lap, float reach)
        {
            int n = lap.Count, m = Mathf.Max(1, Mathf.RoundToInt(reach / lap.Spacing));
            float tight = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                Vector3 a = lap.Points[lap.Wrap(i - m)], b = lap.Points[i], c = lap.Points[lap.Wrap(i + m)];
                float area2 = Vector3.Cross(b - a, c - a).magnitude;
                if (area2 < 1e-6f) continue;
                tight = Mathf.Min(tight, (b - a).magnitude * (c - b).magnitude * (a - c).magnitude / (2f * area2));
            }
            return tight;
        }

        /// <summary>The line cut into <paramref name="count"/> even points, as doubles, about their own centre.</summary>
        static double[][] Centred(Vector3[] line, int count)
        {
            int m = line.Length;
            var along = new double[m + 1];
            for (int i = 0; i < m; i++) along[i + 1] = along[i] + (line[(i + 1) % m] - line[i]).magnitude;
            var cut = new double[count][];
            double cx = 0, cy = 0, cz = 0;
            for (int i = 0, seg = 0; i < count; i++)
            {
                double s = along[m] * i / count;
                while (seg < m - 1 && along[seg + 1] <= s) seg++;
                double f = (s - along[seg]) / Math.Max(1e-9, along[seg + 1] - along[seg]);
                Vector3 a = line[seg], b = line[(seg + 1) % m];
                cut[i] = new[] { a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f, a.z + (b.z - a.z) * f };
                cx += cut[i][0]; cy += cut[i][1]; cz += cut[i][2];
            }
            foreach (var p in cut) { p[0] -= cx / count; p[1] -= cy / count; p[2] -= cz / count; }
            return cut;
        }

        /// <summary>The eigenvalues of a symmetric 3x3, largest first.</summary>
        static double[] Eigenvalues(double[,] m)
        {
            double p1 = m[0, 1] * m[0, 1] + m[0, 2] * m[0, 2] + m[1, 2] * m[1, 2];
            double q = (m[0, 0] + m[1, 1] + m[2, 2]) / 3;
            double p2 = Math.Pow(m[0, 0] - q, 2) + Math.Pow(m[1, 1] - q, 2) + Math.Pow(m[2, 2] - q, 2) + 2 * p1;
            double p = Math.Sqrt(p2 / 6);
            if (p < 1e-12) p = 1e-12;
            var b = new double[3, 3];
            for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) b[i, j] = (m[i, j] - (i == j ? q : 0)) / p;
            double phi = Math.Acos(Math.Max(-1, Math.Min(1, Det(b) / 2))) / 3;
            double e1 = q + 2 * p * Math.Cos(phi), e3 = q + 2 * p * Math.Cos(phi + 2 * Math.PI / 3);
            return new[] { e1, 3 * q - e1 - e3, e3 };
        }

        static double Det(double[,] m) =>
            m[0, 0] * (m[1, 1] * m[2, 2] - m[1, 2] * m[2, 1]) - m[0, 1] * (m[1, 0] * m[2, 2] - m[1, 2] * m[2, 0]) +
            m[0, 2] * (m[1, 0] * m[2, 1] - m[1, 1] * m[2, 0]);

        /// <summary>The rms miss between two centred point lists after the best turn (<paramref name="proper"/>) and after
        /// the best mirror (<paramref name="mirror"/>): track.js <c>bestFitMiss</c>.</summary>
        static void BestFitMiss(double[][] a, double[][] b, double energy, out double proper, out double mirror)
        {
            int n = a.Length;
            var m = new double[3, 3];
            for (int i = 0; i < n; i++) for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) m[x, y] += a[i][x] * b[i][y];
            var mtm = new double[3, 3];
            for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) for (int k = 0; k < 3; k++) mtm[x, y] += m[k, x] * m[k, y];
            var ev = Eigenvalues(mtm);
            for (int k = 0; k < 3; k++) ev[k] = Math.Sqrt(Math.Max(0, ev[k]));
            double sign = Det(m) >= 0 ? 1 : -1;
            proper = Math.Sqrt(Math.Max(0, energy - 2 * (ev[0] + ev[1] + sign * ev[2])) / n);
            mirror = Math.Sqrt(Math.Max(0, energy - 2 * (ev[0] + ev[1] - sign * ev[2])) / n);
        }

        /// <summary>How unlike itself a closed line is (track.js <c>symmetry</c>): lay it over itself started somewhere
        /// else along the lap, flown backward, or mirrored, each time turned to the best fit. The answer is the smallest
        /// rms miss, as a share of the line's own rms radius. 0 = it maps onto itself exactly.</summary>
        static double Asymmetry(Vector3[] line)
        {
            const int M = 120;
            var a = Centred(line, M);
            double e = 0;
            foreach (var p in a) e += p[0] * p[0] + p[1] * p[1] + p[2] * p[2];
            double rms = Math.Sqrt(e / M), turned = double.MaxValue, mirrored = double.MaxValue;
            var forward = new double[M][];
            var backward = new double[M][];
            for (int lag = 0; lag < M; lag++)
            {
                for (int i = 0; i < M; i++)
                {
                    forward[i] = a[(i + lag) % M];
                    backward[i] = a[((lag - i) % M + M) % M];
                }
                BestFitMiss(a, forward, 2 * e, out double fp, out double fm);
                BestFitMiss(a, backward, 2 * e, out double bp, out double bm);
                if (lag >= M * 0.06 && lag <= M * 0.94) turned = Math.Min(turned, fp);   // the same way round, turned
                turned = Math.Min(turned, bp);                                             // flown backward, turned
                mirrored = Math.Min(mirrored, Math.Min(fm, bm));                           // mirrored
            }
            return Math.Min(turned, mirrored) / rms;
        }

        /// <summary>How far a line is from lying in one plane (track.js <c>depth</c>): its thinnest spread over its
        /// widest. 0 = flat.</summary>
        static double Depth(Vector3[] line)
        {
            var a = Centred(line, 360);
            var cov = new double[3, 3];
            foreach (var p in a) for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) cov[x, y] += p[x] * p[y];
            var ev = Eigenvalues(cov);
            return Math.Sqrt(Math.Max(0, ev[2]) / Math.Max(1e-9, ev[0]));
        }
    }
}
