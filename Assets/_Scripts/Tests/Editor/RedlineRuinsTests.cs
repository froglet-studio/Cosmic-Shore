using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Redline's garden ruins (REDLINE.md section 4b): Spearline's ruin kinds on Redline's own lap. Every rung has its own
    /// garden (2026-12-09: I1 the three kinds that wrap the line, I2 the first doorway, I3 the maze, I4 the wheel), the
    /// rung's lane down every leg (never narrower than its mouth), the straight chord between mouths and the space round
    /// every gate stay clear of every standing ruin, nothing stands on a Time crystal or in the nucleus, a wheel sweeps no
    /// crystal, and there is enough ruin left to read.
    /// Runs headless through <c>Tools/Build/redline_course_harness</c>.
    /// </summary>
    public class RedlineRuinsTests
    {
        const float Inner = 480f;
        const float Outer = 1080f;
        const int Seeds = 60;

        sealed class Laid
        {
            public List<RaceGate> Lap;
            public readonly List<Vector3> Crystals = new();
            public readonly List<SpearlineRuinPart> Parts = new();
            public readonly List<SpearlineRuinWheel> Wheels = new();
            public readonly List<bool> Hidden = new();

            public bool Turns(int part)
            {
                foreach (var wheel in Wheels)
                    if (part >= wheel.First && part < wheel.First + wheel.Count) return true;
                return false;
            }

            public int Standing()
            {
                int n = 0;
                foreach (bool hidden in Hidden) if (!hidden) n++;
                return n;
            }
        }

        static Laid Ruins(int intensity, int seed)
        {
            var s = RedlineCourse.ForIntensity(intensity);
            s.InnerRadius = Inner;
            s.OuterRadius = Outer;
            s.FirstGateDirection = Vector3.up;
            var laid = new Laid { Lap = HeadlongCircuit.Generate(seed, s) };
            RedlineTimeCrystals.Place(laid.Lap, intensity, laid.Crystals);
            RedlineRuins.Lay(laid.Lap, intensity, laid.Crystals, laid.Parts, laid.Wheels, laid.Hidden);
            return laid;
        }

        /// <summary>The legs that carry a standing ruin.</summary>
        static HashSet<int> Legs(Laid laid)
        {
            var legs = new HashSet<int>();
            for (int i = 0; i < laid.Parts.Count; i++)
                if (!laid.Hidden[i]) legs.Add(laid.Parts[i].Leg);
            return legs;
        }

        [Test]
        public void Every_rung_has_its_own_garden_and_each_adds_to_the_last()
        {
            for (int seed = 1; seed <= Seeds; seed++)
            {
                int last = 0;
                for (int i = 1; i <= 4; i++)
                {
                    var laid = Ruins(i, seed);
                    Assert.Greater(laid.Standing(), 0, $"I{i} seed {seed}: no ruins");
                    int legs = Legs(laid).Count;
                    Assert.GreaterOrEqual(legs, last, $"I{i} seed {seed}: fewer ruined legs than the rung below");
                    last = legs;
                    for (int p = 0; p < laid.Parts.Count; p++)
                        if (!laid.Hidden[p])
                            Assert.IsTrue(RedlineRuins.RungHas(i, SpearlineRuins.KindOf(laid.Parts[p].Leg, laid.Lap[0].Position)),
                                          $"I{i} seed {seed}: a ruin of a kind this rung does not stand");
                }
            }
        }

        [Test]
        public void Each_rung_brings_one_new_kind_and_only_I4_turns()
        {
            Assert.IsFalse(RedlineRuins.RungHas(1, SpearlineRuins.Wall), "I1 has nothing that crosses the line");
            Assert.IsFalse(RedlineRuins.RungHas(1, SpearlineRuins.Maze), "I1 has nothing that crosses the line");
            Assert.IsTrue(RedlineRuins.RungHas(2, SpearlineRuins.Wall), "I2 brings the doorway");
            Assert.IsFalse(RedlineRuins.RungHas(2, SpearlineRuins.Maze), "the maze waits for I3");
            Assert.IsTrue(RedlineRuins.RungHas(3, SpearlineRuins.Maze), "I3 brings the maze");
            for (int i = 1; i <= 3; i++)
                Assert.IsFalse(RedlineRuins.RungHas(i, SpearlineRuins.Wheel), $"I{i}: only I4 turns");
            for (int k = 0; k < SpearlineRuins.KindCount; k++)
                Assert.IsTrue(RedlineRuins.RungHas(4, k), $"I4 stands kind {k}");
            for (int seed = 1; seed <= Seeds; seed++)
                for (int i = 1; i <= 3; i++)
                    foreach (var wheel in Ruins(i, seed).Wheels)
                        Assert.IsTrue(Ruins(i, seed).Hidden[wheel.First], $"I{i} seed {seed}: a wheel stands");
        }

        [Test]
        public void Every_part_has_its_flag()
        {
            for (int seed = 1; seed <= Seeds; seed++)
                for (int r = 1; r <= 4; r++)
                {
                    var laid = Ruins(r, seed);
                    Assert.AreEqual(laid.Parts.Count, laid.Hidden.Count, $"I{r} seed {seed}");
                }
        }

        [Test]
        public void The_lane_down_every_leg_is_clear_of_every_standing_ruin()
        {
            for (int seed = 1; seed <= Seeds; seed++)
                for (int r = 1; r <= 4; r++)
                {
                    var laid = Ruins(r, seed);
                    for (int i = 0; i < laid.Parts.Count; i++)
                    {
                        if (laid.Hidden[i] || laid.Turns(i)) continue;
                        Assert.GreaterOrEqual(SpearlineRuins.PartLaneDistance(laid.Lap, laid.Parts[i]),
                            RedlineRuins.LaneRadius(r) - 0.01f, $"I{r} seed {seed}: a ruin prism reaches into a lane");
                    }
                }
        }

        [Test]
        public void The_straight_line_between_two_mouths_is_clear_of_every_standing_ruin()
        {
            // The rivals' race line aims straight at the next mouth, and a pilot may cut a leg the same way: since a hit
            // bleeds the Manta's Soar (2026-12-09), a ruin on that line would be a trap rather than a hazard to read.
            for (int seed = 1; seed <= Seeds; seed++)
                for (int r = 1; r <= 4; r++)
                {
                    var laid = Ruins(r, seed);
                    for (int i = 0; i < laid.Parts.Count; i++)
                    {
                        if (laid.Hidden[i] || laid.Turns(i)) continue;
                        Assert.GreaterOrEqual(RedlineRuins.ChordDistance(laid.Lap, laid.Parts[i].Position),
                            RedlineRuins.ChordClearance + RedlineRuins.Reach(laid.Parts[i]) - 0.01f,
                            $"I{r} seed {seed}: a ruin prism stands on a chord");
                    }
                }
        }

        [Test]
        public void The_lane_is_wider_than_the_mouth()
        {
            // A pilot who threads a rung's mouth must not be asked for a narrower pass between its gates.
            for (int r = 1; r <= 4; r++)
                Assert.GreaterOrEqual(RedlineRuins.LaneRadius(r), RedlineCourse.ForIntensity(r).RingRadius, $"I{r}");
        }

        [Test]
        public void No_ruin_stands_near_a_gate()
        {
            for (int seed = 1; seed <= Seeds; seed++)
                for (int r = 1; r <= 4; r++)
                {
                    var laid = Ruins(r, seed);
                    for (int i = 0; i < laid.Parts.Count; i++)
                    {
                        if (laid.Hidden[i]) continue;
                        Assert.GreaterOrEqual(SpearlineRuins.RingClearance(laid.Lap, laid.Parts[i].Position),
                            SpearlineRuins.RingMargin - 0.01f, $"I{r} seed {seed}: a ruin prism stands at a gate");
                    }
                }
        }

        [Test]
        public void No_ruin_stands_on_a_time_crystal_or_in_the_nucleus()
        {
            for (int seed = 1; seed <= Seeds; seed++)
            for (int r = 1; r <= 4; r++)
            {
                var laid = Ruins(r, seed);
                if (r > 1) Assert.Greater(laid.Crystals.Count, 0, $"I{r} seed {seed}: has Time crystals");
                for (int i = 0; i < laid.Parts.Count; i++)
                {
                    if (laid.Hidden[i]) continue;
                    var part = laid.Parts[i];
                    if (laid.Turns(i)) continue;   // judged by its wheel's sweep, below
                    Assert.GreaterOrEqual(RedlineRuins.CrystalDistance(laid.Crystals, part.Position),
                        RedlineRuins.CrystalClearance, $"I{r} seed {seed}: a ruin prism stands on a Time crystal");
                    Assert.GreaterOrEqual(part.Position.magnitude, RedlineRuins.NucleusClearance,
                        $"I{r} seed {seed}: a ruin prism stands in the nucleus");
                }
            }
        }

        [Test]
        public void A_standing_wheel_sweeps_no_time_crystal_and_stands_whole()
        {
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var laid = Ruins(4, seed);
                foreach (var wheel in laid.Wheels)
                {
                    bool hidden = laid.Hidden[wheel.First];
                    for (int i = wheel.First; i < wheel.First + wheel.Count; i++)
                        Assert.AreEqual(hidden, laid.Hidden[i], $"seed {seed}: a wheel is laid in part");
                    if (hidden) continue;
                    Assert.GreaterOrEqual(RedlineRuins.CrystalDistance(laid.Crystals, wheel.Centre),
                        SpearlineRuins.WheelRadius + RedlineRuins.CrystalClearance, $"seed {seed}: a wheel sweeps a Time crystal");
                }
            }
        }

        [Test]
        public void A_lap_carries_enough_ruin_to_read_and_stays_in_budget()
        {
            // Measured over 400 seeds on 2026-12-09 (redline_course_harness --ruins 400): mean standing prisms
            // 531 / 656 / 694 / 738 and ruined legs 3 / 5 / 6 / 6.83 at I1-I4.
            int[] fewestLegs = { 3, 4, 5, 4 };
            float[] meanLegs = { 2.9f, 4.9f, 5.9f, 6.5f };
            int[] fewestPrisms = { 300, 400, 450, 550 };
            float[] meanPrisms = { 450f, 580f, 620f, 680f };
            for (int r = 1; r <= 4; r++)
            {
                int total = 0, legsTotal = 0;
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var laid = Ruins(r, seed);
                    int count = laid.Standing();
                    int legs = Legs(laid).Count;
                    total += count;
                    legsTotal += legs;
                    Assert.GreaterOrEqual(legs, fewestLegs[r - 1], $"I{r} seed {seed}: too few legs carry a ruin");
                    Assert.GreaterOrEqual(count, fewestPrisms[r - 1], $"I{r} seed {seed}: too little to read as ruins");
                    Assert.LessOrEqual(count, 1000, $"I{r} seed {seed}: over the prism budget");
                }
                Assert.GreaterOrEqual(total / (float)Seeds, meanPrisms[r - 1], $"I{r}: mean prisms a lap");
                Assert.GreaterOrEqual(legsTotal / (float)Seeds, meanLegs[r - 1], $"I{r}: mean legs with a ruin");
            }
        }

        [Test]
        public void The_lay_is_a_pure_function_of_the_lap()
        {
            for (int seed = 1; seed <= 10; seed++)
            for (int r = 1; r <= 4; r++)
            {
                var first = Ruins(r, seed);
                var second = Ruins(r, seed);
                Assert.AreEqual(first.Parts.Count, second.Parts.Count);
                for (int i = 0; i < first.Parts.Count; i++)
                {
                    Assert.AreEqual(first.Parts[i].Position, second.Parts[i].Position);
                    Assert.AreEqual(first.Hidden[i], second.Hidden[i]);
                }
            }
        }
    }
}
