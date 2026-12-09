using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Headlong's starting debris (<see cref="HeadlongDebris"/>, HEADLONG.md §0b) on the shipped circuit, 400 seeds a
    /// rung: every rung lays it, a blade holding the line ploughs enough in lap 1 to put real fuel in the tank and more
    /// than a blade off the line, it lies on its own leg's flown line and nowhere else (no ring approach, no hedge, crystal,
    /// ruin, wheel or other leg's lane), it stays in the frame budget, and it is a pure function of the lap. Runs offline
    /// in Tools/Build/headlong_course_harness.
    /// </summary>
    public class HeadlongDebrisTests
    {
        const int Seeds = 400;

        /// <summary>The least tank a blade on the line must plough out of lap 1, on every course of every rung: a third
        /// of a tank is over 3 s of the ramp's top and keeps a lap's climbing fuelled (RHINO_RAMP_BOOST.md § "Fuel").</summary>
        const float MinLapOneTank = 0.33f;

        sealed class Lap
        {
            public List<RaceGate> Gates;
            public readonly List<HeadlongHedges.Hedge> Hedges = new();
            public readonly List<Vector3> Crystals = new();
            public readonly List<SpearlineRuinPart> Ruins = new();
            public readonly List<SpearlineRuinWheel> Wheels = new();
            public readonly List<bool> Laid = new();
            public readonly List<HeadlongDebris.Piece> Debris = new();
        }

        static Lap Lay(int intensity, int seed)
        {
            var s = HeadlongCircuitSettings.ForIntensity(intensity);
            s.InnerRadius = 480f;
            s.OuterRadius = 1080f;
            s.FirstGateDirection = Vector3.up;
            var lap = new Lap { Gates = HeadlongCircuit.Generate(seed, s) };
            HeadlongHedges.Place(lap.Gates, intensity, lap.Hedges);
            HeadlongHedges.PlaceCrystals(lap.Gates, intensity, lap.Hedges, lap.Crystals);
            HeadlongRuins.Lay(lap.Gates, intensity, lap.Hedges, lap.Crystals, lap.Ruins, lap.Wheels, lap.Laid);
            HeadlongDebris.Lay(lap.Gates, intensity, lap.Hedges, lap.Crystals, lap.Ruins, lap.Laid, lap.Wheels, lap.Debris);
            return lap;
        }

        [Test]
        public void Holding_the_line_fills_the_tank_in_lap_one_on_every_rung()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                float tank = HeadlongDebris.MetOnLine(lap.Gates, lap.Debris, 0f) * HeadlongDebris.FuelPerPrism;
                Assert.GreaterOrEqual(tank, MinLapOneTank, $"I{i} seed {seed}: lap 1 on the line ploughs {tank:F2} of a tank");
            }
        }

        [Test]
        public void Straying_off_the_line_ploughs_less()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                int on = HeadlongDebris.MetOnLine(lap.Gates, lap.Debris, 0f);
                int off = HeadlongDebris.MetOnLine(lap.Gates, lap.Debris, 2f * HeadlongDebris.DriftRadius);
                Assert.Less(off * 4, on, $"I{i} seed {seed}: {off} blocks met 40 u off the line against {on} on it");
            }
        }

        [Test]
        public void The_debris_lies_on_its_own_legs_line()
        {
            float reach = HeadlongDebris.DriftRadius + HeadlongDebris.ClumpWander + HeadlongDebris.MaxPiece;
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                int n = lap.Gates.Count;
                foreach (var piece in lap.Debris)
                {
                    Assert.Less(SpearlineRuins.LegDistance(lap.Gates, piece.Leg, piece.Position), reach, $"I{i} seed {seed}");
                    for (int other = 0; other < n; other++)
                    {
                        if (other == piece.Leg) continue;
                        Assert.GreaterOrEqual(SpearlineRuins.LegDistance(lap.Gates, other, piece.Position),
                                              HeadlongDebris.OtherLegLane, $"I{i} seed {seed}: in leg {other}'s lane");
                    }
                }
            }
        }

        /// <summary>The run-up a pilot lines a mouth up on (u): no rubble this near a ring, on any leg.</summary>
        const float Approach = 100f;

        [Test]
        public void No_debris_lies_in_a_rings_approach()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                foreach (var piece in lap.Debris)
                foreach (var gate in lap.Gates)
                    Assert.GreaterOrEqual((piece.Position - gate.Position).magnitude, Approach,
                                          $"I{i} seed {seed}");
            }
        }

        [Test]
        public void No_debris_lies_in_a_hedge_on_a_crystal_or_in_a_ruin()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                foreach (var piece in lap.Debris)
                {
                    Assert.GreaterOrEqual(HeadlongRuins.PointClearance(piece.Position, piece.Half, lap.Hedges, lap.Crystals),
                                          0f, $"I{i} seed {seed}: in a hedge or on a crystal");
                    for (int r = 0; r < lap.Ruins.Count; r++)
                    {
                        if (!lap.Laid[r]) continue;
                        var part = lap.Ruins[r];
                        float reach = 0.5f * Mathf.Max(part.Scale.x, Mathf.Max(part.Scale.y, part.Scale.z));
                        Assert.GreaterOrEqual((piece.Position - part.Position).magnitude, reach + piece.Half,
                                              $"I{i} seed {seed}: in a ruin");
                    }
                    foreach (var wheel in lap.Wheels)
                    {
                        Vector3 d = piece.Position - wheel.Centre;
                        float axial = Mathf.Abs(Vector3.Dot(d, wheel.Axis));
                        float radial = (d - wheel.Axis * Vector3.Dot(d, wheel.Axis)).magnitude;
                        Assert.IsFalse(axial < HeadlongRuins.WheelHalfDepth + piece.Half &&
                                       radial < SpearlineRuins.WheelRadius + piece.Half, $"I{i} seed {seed}: in a wheel");
                    }
                }
            }
        }

        [Test]
        public void Every_rung_lays_debris_within_the_budget()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var lap = Lay(i, seed);
                Assert.Greater(lap.Debris.Count, 0, $"I{i} seed {seed}");
                Assert.LessOrEqual(lap.Debris.Count, HeadlongDebris.MaxPiecesPerLap, $"I{i} seed {seed}");
                foreach (var piece in lap.Debris)
                {
                    Assert.LessOrEqual(piece.Half, 0.5f * HeadlongDebris.MaxPiece + 1e-3f);
                    Assert.GreaterOrEqual(piece.Scale.x, HeadlongDebris.MinPiece - 1e-3f);
                }
            }
        }

        [Test]
        public void The_lay_is_a_pure_function_of_the_lap()
        {
            for (int i = 1; i <= 4; i++)
            for (int seed = 1; seed <= 40; seed++)
            {
                var a = Lay(i, seed);
                var b = Lay(i, seed);
                Assert.AreEqual(a.Debris.Count, b.Debris.Count);
                for (int k = 0; k < a.Debris.Count; k++)
                {
                    Assert.AreEqual(a.Debris[k].Position, b.Debris[k].Position);
                    Assert.AreEqual(a.Debris[k].Scale, b.Debris[k].Scale);
                }
            }
        }
    }
}
