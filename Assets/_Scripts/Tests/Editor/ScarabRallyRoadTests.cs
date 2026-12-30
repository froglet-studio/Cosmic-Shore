using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Scarab Rally's circuit, road and scenery (SCARABRALLY.md "The circuits", "The road", "The scenery"): pure, so every
    /// claim the doc makes about a rung is measured here on what the shipped code lays in a standard cell. Runs without
    /// Unity through <c>bash Tools/Build/scarab_rally_road_harness/run.sh</c> (with negative controls on --self-test).
    /// </summary>
    [TestFixture]
    public class ScarabRallyRoadTests
    {
        const float Inner = 480f, Outer = 1080f;   // MinigameScarabRally's shell (courseInnerRadiusFallback, courseOuterRadius)

        static ScarabRallyLap Lap(int intensity) => ScarabRallyCircuit.Build(intensity, Inner, Outer);

        static float TightestBend(ScarabRallyLap lap)
        {
            float tight = float.MaxValue;
            for (int i = 0; i < lap.Count; i++) tight = Mathf.Min(tight, lap.Radius[i]);
            return tight;
        }

        // ── The circuits ─────────────────────────────────────────────────────

        [Test]
        public void TheLadder_IsSkimRacesFourTargets()
        {
            int[] race = { 24, 30, 28, 26 };
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var lap = Lap(intensity);
                Assert.AreEqual(ScarabRallyCircuit.RingsPerLap(intensity), lap.RingSamples.Length);
                Assert.AreEqual(race[intensity - 1], lap.RingSamples.Length * ScarabRallyCircuit.Laps(intensity),
                                $"intensity {intensity}'s race length");
                Assert.AreEqual(lap.RingSamples.Length, ScarabRallyCircuit.Rings(lap).Count);
            }
        }

        [Test]
        public void EveryLap_IsAClosedEvenLine_InsideTheShell([Values(1, 2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            for (int i = 0; i < lap.Count; i++)
            {
                float step = (lap.Points[(i + 1) % lap.Count] - lap.Points[i]).magnitude;
                Assert.That(step, Is.InRange(0.8f * lap.Spacing, 1.05f * lap.Spacing), $"sample {i}'s step");
                float r = lap.Points[i].magnitude;
                Assert.GreaterOrEqual(r - lap.HalfWidth, Inner, $"sample {i}: the road reaches the nucleus");
                Assert.LessOrEqual(r + lap.HalfWidth, Outer, $"sample {i}: the road leaves the cell");
            }
        }

        [Test]
        public void TheSameRung_IsTheSameLap_OnEveryPeer([Values(1, 2, 3, 4)] int intensity)
        {
            ScarabRallyLap a = Lap(intensity), b = Lap(intensity);
            Assert.AreEqual(a.Count, b.Count);
            for (int i = 0; i < a.Count; i++) Assert.AreEqual(a.Points[i], b.Points[i]);
        }

        [Test]
        public void TheCorners_AskMoreOfTheScarab_RungByRung()
        {
            float turn = ScarabRallyCourse.FullThrottleRadius;
            Assert.Greater(TightestBend(Lap(1)), 5f * turn, "I1 is one gentle circle");
            Assert.Greater(TightestBend(Lap(2)), 1.4f * turn, "I2: hold the throttle and steer");
            Assert.That(TightestBend(Lap(3)), Is.InRange(0.85f * turn, 1.1f * turn), "I3: at the full-throttle circle");
            Assert.Less(TightestBend(Lap(4)), 0.8f * turn, "I4: inside it - lift or drift");
            Assert.Greater(TightestBend(Lap(4)), 60f, "I4: still a corner a drift can carry");
        }

        [Test]
        public void I1_IsFlat_AndTheOthersClimb()
        {
            float Climb(ScarabRallyLap lap)
            {
                float lo = float.MaxValue, hi = float.MinValue;
                foreach (var p in lap.Points) { lo = Mathf.Min(lo, p.y); hi = Mathf.Max(hi, p.y); }
                return hi - lo;
            }
            Assert.Less(Climb(Lap(1)), 1f);
            for (int intensity = 2; intensity <= 4; intensity++)
                Assert.Greater(Climb(Lap(intensity)), 100f, $"intensity {intensity} is flat");
        }

        [Test]
        public void TheStartLine_HasAStraightBehindIt([Values(2, 3, 4)] int intensity)
        {
            var lap = Lap(intensity);
            int back = Mathf.CeilToInt(240f / lap.Spacing);
            for (int k = 0; k <= back; k++)
                Assert.AreEqual(0, lap.TurnSign[lap.Wrap(lap.RingSamples[0] - k)], $"{k} samples behind ring 0");
        }

        [Test]
        public void EveryMouth_IsNarrowerThanItsRoad([Values(1, 2, 3, 4)] int intensity) =>
            Assert.GreaterOrEqual(ScarabRallyCircuit.HalfWidth(intensity),
                                  ScarabRallyCourse.RingRadiusForIntensity(intensity) + 18f);

        // ── The road ─────────────────────────────────────────────────────────

        static void Road(int intensity, out ScarabRallyLap lap, out List<ScarabRallyRoadPart> parts,
                         out List<ScarabRallyWall> walls)
        {
            lap = Lap(intensity);
            parts = new List<ScarabRallyRoadPart>();
            walls = new List<ScarabRallyWall>();
            ScarabRallyRoad.Lay(lap, parts, walls);
        }

        [Test]
        public void TheJukeWalls_GrowWithTheRung()
        {
            int[] slabs = { 0, 4, 8, 12 };
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                Road(intensity, out _, out _, out var walls);
                Assert.AreEqual(slabs[intensity - 1], walls.Count, $"intensity {intensity}'s slabs");
            }
        }

        [Test]
        public void EveryPair_ClosesOneHalfThenTheOther([Values(2, 3, 4)] int intensity)
        {
            Road(intensity, out var lap, out _, out var walls);
            float half = lap.HalfWidth;
            for (int w = 0; w < walls.Count; w += 2)
            {
                ScarabRallyWall first = walls[w], second = walls[w + 1];
                Assert.Less(Vector3.Dot(first.Side, second.Side), -0.9f, $"pair {w / 2}: both slabs on one side");
                Assert.AreEqual(ScarabRallyRoad.WallGap(intensity), lap.Ahead(first.Sample, second.Sample) * lap.Spacing,
                                lap.Spacing, $"pair {w / 2}'s gap");
                foreach (var wall in new[] { first, second })
                {
                    Assert.IsTrue(wall.Blocks(wall.Centre + wall.Side * (0.5f * half), 0f), "the closed half is open");
                    Assert.IsFalse(wall.Blocks(wall.Centre - wall.Side * (0.5f * half), 8f), "the open half is closed");
                }
            }
        }

        [Test]
        public void FromI3_TheCentreLineIsClosed_SoAStraightLineMeetsBothSlabs()
        {
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                Road(intensity, out _, out _, out var walls);
                foreach (var wall in walls)
                    Assert.AreEqual(intensity >= 3, wall.Blocks(wall.Centre, 0f), $"intensity {intensity}");
            }
        }

        [Test]
        public void NoWall_StandsNearARing_OrOnTheStartGrid_OrInABend([Values(2, 3, 4)] int intensity)
        {
            Road(intensity, out var lap, out _, out var walls);
            foreach (var wall in walls)
            {
                Assert.AreEqual(0, lap.TurnSign[wall.Sample], "a wall in a bend");
                foreach (int ring in lap.RingSamples)
                {
                    float apart = Mathf.Min(lap.Ahead(ring, wall.Sample), lap.Ahead(wall.Sample, ring)) * lap.Spacing;
                    Assert.GreaterOrEqual(apart, ScarabRallyRoad.RingKeep - lap.Spacing, "a wall at a ring");
                }
                float behindStart = lap.Ahead(wall.Sample, lap.RingSamples[0]) * lap.Spacing;
                Assert.Greater(behindStart, ScarabRallyRoad.StartKeepBehind - lap.Spacing, "a wall on the start grid");
            }
        }

        [Test]
        public void TheWalls_AreSafeAtI2_AndLiveAtI4()
        {
            int Danger(int intensity)
            {
                Road(intensity, out _, out var parts, out _);
                int n = 0;
                foreach (var p in parts) if (p.Role == ScarabRallyRoad.Wall && p.Kind == PrismKind.Danger) n++;
                return n;
            }
            int Bars(int intensity)
            {
                Road(intensity, out _, out var parts, out _);
                int n = 0;
                foreach (var p in parts) if (p.Role == ScarabRallyRoad.Wall) n++;
                return n;
            }
            Assert.AreEqual(0, Danger(2));
            Assert.That(Danger(3), Is.InRange(1, Bars(3) / 2));
            Assert.AreEqual(Bars(4), Danger(4));
        }

        [Test]
        public void TheRoad_IsBlue_AndOnlyItsChevronsCarryTheOtherColours([Values(1, 2, 3, 4)] int intensity)
        {
            Road(intensity, out _, out var parts, out _);
            var chevronColours = new HashSet<Domains>();
            foreach (var p in parts)
            {
                if (p.Role == ScarabRallyRoad.Chevron) chevronColours.Add(p.Domain);
                else Assert.AreEqual(Domains.Blue, p.Domain, $"a role {p.Role} prism");
            }
            Assert.IsFalse(chevronColours.Contains(Domains.Blue));
            Assert.AreEqual(3, chevronColours.Count, "Jade, Ruby and Gold, ring to ring");
        }

        [Test]
        public void NothingButAWall_StandsInTheFlownRoad([Values(1, 2, 3, 4)] int intensity)
        {
            Road(intensity, out var lap, out var parts, out _);
            float mouth = ScarabRallyCourse.RingRadiusForIntensity(intensity);
            foreach (var p in parts)
            {
                if (p.Role == ScarabRallyRoad.Wall) continue;
                Vector3 off = p.Position - lap.Points[p.Sample];
                float across = Mathf.Abs(Vector3.Dot(off, lap.Sides[p.Sample])), up = Vector3.Dot(off, lap.Ups[p.Sample]);
                // The flown tube: a hull's height above the floor chevrons, the kerbs either side.
                Assert.IsTrue(up < -0.5f * lap.HalfWidth || across > lap.HalfWidth - 2f, $"a role {p.Role} prism in the road");
                foreach (int ring in lap.RingSamples)
                {
                    Vector3 from = p.Position - lap.Points[ring];
                    if (Mathf.Abs(Vector3.Dot(from, lap.Tangents[ring])) > 12f) continue;
                    Assert.Greater(from.magnitude, mouth + 1f, $"a role {p.Role} prism in a ring's mouth");
                }
            }
        }

        [Test]
        public void TheBerms_StandOutsideTheCorners_FromI2()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                Road(intensity, out var lap, out var parts, out _);
                int berms = 0;
                foreach (var p in parts)
                {
                    if (p.Role != ScarabRallyRoad.Berm) continue;
                    berms++;
                    float outward = Vector3.Dot(p.Position - lap.Points[p.Sample], lap.Sides[p.Sample]) * -lap.TurnSign[p.Sample];
                    Assert.Greater(outward, lap.HalfWidth, "a berm on the inside of its corner");
                }
                if (intensity == 1) Assert.AreEqual(0, berms, "I1 is a circle: no corner to bank");
                else Assert.Greater(berms, 100, $"intensity {intensity}'s berms");
            }
        }

        // ── The AI's juke ────────────────────────────────────────────────────

        [Test]
        public void TheAI_JukesAcross_WhenItsLineMeetsASlab()
        {
            Road(4, out _, out _, out var walls);
            var wall = walls[0];
            Vector3 velocity = wall.Axis * ScarabRallyCourse.TopSpeed;
            Vector3 closedHalf = wall.Centre + wall.Side * 15f - velocity * 0.6f;
            Assert.IsTrue(ScarabRallyRoad.DodgeShove(closedHalf, velocity, walls, 0.3f, 0.9f, 8f, out var shove));
            Assert.Less(Vector3.Dot(shove, wall.Side), -0.9f, "the shove is toward the open half");
            // One juke from there clears the slab.
            Vector3 after = closedHalf + shove * ScarabRallyCourse.JukeOffset + velocity * 0.6f;
            Assert.IsFalse(wall.Blocks(after, 8f), "a juke does not clear the slab");

            Vector3 openHalf = wall.Centre - wall.Side * 24f - velocity * 0.6f;
            Assert.IsFalse(ScarabRallyRoad.DodgeShove(openHalf, velocity, walls, 0.3f, 0.9f, 8f, out _), "already clear");
            Assert.IsFalse(ScarabRallyRoad.DodgeShove(closedHalf - velocity * 2f, velocity, walls, 0.3f, 0.9f, 8f, out _), "too far off");
            Assert.IsFalse(ScarabRallyRoad.DodgeShove(closedHalf, -velocity, walls, 0.3f, 0.9f, 8f, out _), "flying away");
        }

        // ── The scenery ──────────────────────────────────────────────────────

        static List<SkimRaceSetPiecePart> Scenery(int intensity, out ScarabRallyLap lap)
        {
            lap = Lap(intensity);
            var into = new List<SkimRaceSetPiecePart>();
            ScarabRallyScenery.Lay(lap, null, null, into);
            return into;
        }

        [Test]
        public void TheScenery_KeepsOffTheRoad([Values(1, 2, 3, 4)] int intensity)
        {
            var scenery = Scenery(intensity, out var lap);
            Assert.IsNotEmpty(scenery);
            float keep = lap.HalfWidth + ScarabRallyScenery.RoadGap(intensity);
            foreach (var p in scenery)
                Assert.GreaterOrEqual(ScarabRallyCircuit.DistanceToCentreLine(lap, p.Position) + 0.5f, keep,
                                      $"a {p.Shape} prism at {p.Position}");
        }

        [Test]
        public void TheScenery_IsSculpturesOnly([Values(1, 2, 3, 4)] int intensity)
        {
            // Skim Race's track pieces (fence, jaws, cutoff included, numbered after the sculptures) stay on its track.
            foreach (var p in Scenery(intensity, out _))
                Assert.IsTrue(p.Shape >= SkimRaceSetPieces.Cluster && p.Shape <= SkimRaceSetPieces.Shell,
                              $"shape {p.Shape} is a track piece");
        }

        [Test]
        public void TheScenery_IsBlue_WithATint([Values(1, 2, 3, 4)] int intensity)
        {
            var scenery = Scenery(intensity, out _);
            int blue = 0;
            var tints = new HashSet<Domains>();
            foreach (var p in scenery)
            {
                if (p.Domain == Domains.Blue) blue++;
                else tints.Add(p.Domain);
            }
            Assert.That(blue / (float)scenery.Count, Is.InRange(0.6f, 0.9f), "the Blue share");
            Assert.AreEqual(3, tints.Count, "a tint of Jade, Ruby and Gold");
        }

        [Test]
        public void TheScenery_GrowsWithTheRung()
        {
            int i1 = Scenery(1, out _).Count, i2 = Scenery(2, out _).Count, i3 = Scenery(3, out _).Count, i4 = Scenery(4, out _).Count;
            Assert.Less(i1, i2 / 2, "I1 has a few objects, I2 more");
            Assert.Less(i2, i3);
            // I4 shares its ground with the garden ruins, which the scenery stands clear of.
            Assert.Greater(i4, i2);
        }

        [Test]
        public void TheScenery_IsTheSame_OnEveryPeer([Values(1, 4)] int intensity)
        {
            List<SkimRaceSetPiecePart> a = Scenery(intensity, out _), b = Scenery(intensity, out _);
            Assert.AreEqual(a.Count, b.Count);
            for (int i = 0; i < a.Count; i++) Assert.AreEqual(a[i].Position, b[i].Position);
        }

        [Test]
        public void TheGardenRuins_KeepOffTheRoad_AndNoScrapIsLeft()
        {
            var lap = Lap(4);
            var ruins = new List<SpearlineRuinPart>();
            var laid = new List<bool>();
            ScarabRallyRuins.Lay(ScarabRallyCircuit.Rings(lap), 4, null, ruins, new List<SpearlineRuinWheel>(), laid);
            int standing = ScarabRallyScenery.KeepRuinsOffTheRoad(lap, Vector3.zero, ruins, laid);
            Assert.Greater(standing, 200, "I4 keeps its garden ruins");
            float keep = lap.HalfWidth + ScarabRallyScenery.RoadGap(4);
            var perRuin = new Dictionary<int, int>();
            for (int i = 0; i < ruins.Count; i++)
            {
                if (!laid[i]) continue;
                Assert.GreaterOrEqual(ScarabRallyCircuit.DistanceToCentreLine(lap, ruins[i].Position), keep, "a ruin prism on the road");
                perRuin.TryGetValue(ruins[i].Leg, out int n);
                perRuin[ruins[i].Leg] = n + 1;
            }
            foreach (var pair in perRuin) Assert.GreaterOrEqual(pair.Value, ScarabRallyRuins.MinRuinPrisms, $"ruin {pair.Key} is a scrap");

            // The scenery stands clear of what is left.
            var scenery = new List<SkimRaceSetPiecePart>();
            ScarabRallyScenery.Lay(lap, ruins, laid, scenery);
            foreach (var p in scenery)
                for (int i = 0; i < ruins.Count; i++)
                    if (laid[i]) Assert.Greater((p.Position - ruins[i].Position).magnitude, 1f, "scenery inside a ruin");
        }

        [Test]
        public void NoRung_LaysTheBlastRun([Values(1, 2, 3, 4)] int intensity) =>
            Assert.IsFalse(ScarabRallyCourse.LaysBlastRun(intensity));
    }
}
