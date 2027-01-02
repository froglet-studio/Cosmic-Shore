using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Scarab Rally's I1-I3 obstacles (SCARABRALLY.md "The obstacles"): the ring-to-ring line is always open and the next
    /// ring always in sight, a wide line is what meets them, each rung asks more than the last, I4 lays none, and the lay
    /// is a pure function of the course. Also run headless by <c>Tools/Build/scarab_rally_ruins_harness</c>.
    /// </summary>
    public class ScarabRallyObstaclesTests
    {
        const float Inner = 480f, Outer = 1080f, NucleusClear = 350f;
        const int Gates = 24;   // EndConditionOverridesSO.DefaultScarabRallyGateTarget
        const int Seeds = 40;
        const float HullReach = 8f;   // u: a line this close to a stone's middle line, past its half thickness, is a hit

        static List<RaceGate> Course(int intensity, int seed)
        {
            var s = ScarabRallyCourse.ForIntensity(intensity);
            s.GateCount = Gates;
            s.InnerRadius = Inner;
            s.OuterRadius = Outer;
            s.FirstGateDirection = Vector3.up;
            s.FirstGateDistance = 620f;
            return SwitchbackCourse.Generate(seed, s);
        }

        static List<ScarabRallyObstacle> Lay(IReadOnlyList<RaceGate> course, int intensity)
        {
            var into = new List<ScarabRallyObstacle>();
            ScarabRallyObstacles.Lay(course, intensity, Vector3.zero, NucleusClear, into);
            return into;
        }

        static (Vector3 a, Vector3 b) Spine(in SwitchbackFeaturePrism p)
        {
            Vector3 h = p.Rotation * Vector3.forward * (0.5f * p.Scale.z);
            return (p.Position - h, p.Position + h);
        }

        /// <summary>Does the segment p0-p1 pass through the prism's box? (slab test in the prism's own frame)</summary>
        static bool Hits(in SwitchbackFeaturePrism prism, Vector3 p0, Vector3 p1)
        {
            var inv = Quaternion.Inverse(prism.Rotation);
            Vector3 a = inv * (p0 - prism.Position), d = inv * (p1 - p0), h = prism.Scale * 0.5f;
            float t0 = 0f, t1 = 1f;
            for (int i = 0; i < 3; i++)
            {
                if (Mathf.Abs(d[i]) < 1e-6f)
                {
                    if (Mathf.Abs(a[i]) > h[i]) return false;
                    continue;
                }
                float u = (-h[i] - a[i]) / d[i], v = (h[i] - a[i]) / d[i];
                t0 = Mathf.Max(t0, Mathf.Min(u, v));
                t1 = Mathf.Min(t1, Mathf.Max(u, v));
                if (t0 > t1) return false;
            }
            return true;
        }

        [Test]
        public void Only_the_bare_rungs_carry_obstacles()
        {
            for (int i = 1; i <= 3; i++)
                for (int seed = 1; seed <= Seeds; seed++)
                    Assert.Greater(Lay(Course(i, seed), i).Count, 0, $"i{i} seed {seed}");
            Assert.AreEqual(0, Lay(Course(4, 1), 4).Count, "I4 keeps Switchback's field and the ruins, nothing more");
        }

        [Test]
        public void The_next_ring_is_in_sight_from_the_ring_you_leave()
        {
            for (int i = 1; i <= 3; i++)
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Course(i, seed);
                    var stones = Lay(c, i);
                    for (int g = 0; g + 1 < c.Count; g++)
                    {
                        Vector3 dir = (c[g + 1].Position - c[g].Position).normalized;
                        Vector3 u = Vector3.Cross(dir, Mathf.Abs(dir.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                        Vector3 v = Vector3.Cross(dir, u);
                        for (int k = 0; k < 8; k++)
                        {
                            float at = k * Mathf.PI / 4f;
                            Vector3 rim = (u * Mathf.Cos(at) + v * Mathf.Sin(at)) * c[g + 1].Radius;
                            for (int e = 0; e < stones.Count; e++)
                            {
                                Assert.IsFalse(Hits(stones[e].Prism, c[g].Position, c[g + 1].Position + rim),
                                    $"i{i} seed {seed} leg {g}: a stone hides the next ring");
                                Assert.IsFalse(Hits(stones[e].Prism, c[g].Position - rim, c[g + 1].Position + rim),
                                    $"i{i} seed {seed} leg {g}: a stone hides the next ring from the mouth's edge");
                            }
                        }
                    }
                }
        }

        [Test]
        public void No_stone_stands_at_a_mouth_at_the_start_line_or_in_the_nucleus()
        {
            for (int i = 1; i <= 3; i++)
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Course(i, seed);
                    var seats = RaceSeats(c);
                    foreach (var stone in Lay(c, i))
                    {
                        var (a, b) = Spine(stone.Prism);
                        for (int g = 0; g < c.Count; g++)
                            Assert.Greater(SwitchbackFeatures.DistanceToSegment(c[g].Position, a, b),
                                c[g].Radius + SwitchbackFeatures.MouthClearance - 1f, $"i{i} seed {seed}: a stone at ring {g}");
                        foreach (var seat in seats)
                            Assert.Greater(SwitchbackFeatures.DistanceToSegment(seat, a, b), 25f, $"i{i} seed {seed}: a stone on a seat");
                        Assert.Greater(SwitchbackFeatures.DistanceToSegment(Vector3.zero, a, b), NucleusClear - 1f, $"i{i} seed {seed}: in the nucleus");
                    }
                }
        }

        /// <summary>Nine seats behind the first ring at the platform's standoff (RaceStartGrid: 220 u back, 50 u apart).</summary>
        static List<Vector3> RaceSeats(IReadOnlyList<RaceGate> c)
        {
            Vector3 axis = c[0].Axis.normalized;
            Vector3 side = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            var seats = new List<Vector3>();
            for (int k = -4; k <= 4; k++)
            {
                seats.Add(c[0].Position - axis * 220f + side * (50f * k));
                seats.Add(c[0].Position - axis * 220f + Vector3.Cross(axis, side) * (50f * k));
            }
            return seats;
        }

        /// <summary>The share of legs on which the wide line - out of one ring along its axis, into the next along its own,
        /// with no drift - meets a stone.</summary>
        static float WideLineShare(int intensity)
        {
            int met = 0, legs = 0;
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var c = Course(intensity, seed);
                var stones = Lay(c, intensity);
                for (int g = 0; g + 1 < c.Count; g++)
                {
                    legs++;
                    bool hit = false;
                    for (int e = 0; e < stones.Count && !hit; e++)
                    {
                        var (a, b) = Spine(stones[e].Prism);
                        for (int k = 0; k <= 60 && !hit; k++)
                            hit = SwitchbackFeatures.DistanceToSegment(SpearlineRuins.LinePoint(c[g], c[g + 1], k / 60f), a, b)
                                  < 0.5f * ScarabRallyObstacles.Thickness + HullReach;
                    }
                    if (hit) met++;
                }
            }
            return met / (float)legs;
        }

        [Test]
        public void A_wide_line_meets_more_stones_on_every_rung()
        {
            float one = WideLineShare(1), two = WideLineShare(2), three = WideLineShare(3);
            string all = $"I1 {one:P0}, I2 {two:P0}, I3 {three:P0}";
            Assert.Less(one, 0.2f, "I1 teaches the throttle: " + all);
            Assert.Greater(two, one + 0.1f, all);
            Assert.Greater(three, two + 0.1f, all);
        }

        [Test]
        public void The_prism_count_climbs_and_stays_well_under_the_I4_field()
        {
            float previous = 0f;
            for (int i = 1; i <= 3; i++)
            {
                int total = 0, most = 0, danger = 0;
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var stones = Lay(Course(i, seed), i);
                    total += stones.Count;
                    most = Mathf.Max(most, stones.Count);
                    foreach (var e in stones)
                    {
                        if (e.Prism.Kind == PrismKind.Danger) danger++;
                        Assert.LessOrEqual(e.Prism.Scale.z, 100f, "past the prism's own size window");
                        Assert.GreaterOrEqual(e.Prism.Scale.z, 8f, "a sliver");
                    }
                }
                float mean = total / (float)Seeds;
                Assert.Greater(mean, previous * 1.3f, $"i{i}: {mean:F0} prisms a course, the rung below {previous:F0}");
                Assert.Less(most, 700, $"i{i}: {most} prisms on one course");
                if (i < 3) Assert.AreEqual(0, danger, $"i{i} has no danger prism");
                else Assert.Greater(danger, 0, "I3's wide side is live");
                previous = mean;
            }
        }

        [Test]
        public void Every_kind_stands_and_the_lay_is_a_pure_function_of_the_course()
        {
            for (int i = 1; i <= 3; i++)
            {
                var c = Course(i, 7);
                var a = Lay(c, i);
                var b = Lay(c, i);
                Assert.AreEqual(a.Count, b.Count);
                var kinds = new HashSet<int>();
                int every = ScarabRallyObstacles.ForIntensity(i).LegEvery;
                for (int e = 0; e < a.Count; e++)
                {
                    Assert.AreEqual(a[e].Leg, b[e].Leg);
                    Assert.AreEqual(0f, (a[e].Prism.Position - b[e].Prism.Position).magnitude, 0f);
                    kinds.Add(ScarabRallyObstacles.KindOf(a[e].Leg / every));
                }
                Assert.AreEqual(ScarabRallyObstacles.KindCount, kinds.Count, $"i{i}: a kind never stands");
            }
        }
    }
}
