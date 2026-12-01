using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The placement rules of Riposte's arena (<see cref="RiposteYard"/>, RIPOSTE.md section 4), one test a rule: a
    /// lane ends at a refuel, a rail runs beside its lane and never in it, a gate stands between the two clearings,
    /// thorns line the lane walls and ironwood fills the core.
    /// </summary>
    public class RiposteYardTests
    {
        [Test]
        public void ALane_RunsThroughItsOwnRefuelClearing()
        {
            // The ring clearings sit at Fibonacci(k, n) * distance (SpawnableJackstraw.CollectClearings).
            for (int n = 1; n <= 8; n++)
                for (int k = 0; k < n; k++)
                {
                    var clearing = SpawnableJackstraw.Fibonacci(k, n) * 330f;
                    var axis = RiposteYard.LaneAxis(k, n);
                    Assert.AreEqual(1f, axis.magnitude, 1e-4f);
                    Assert.Less(RiposteYard.PointSegmentSqr(clearing, Vector3.zero, axis * 600f), 1e-4f,
                                $"lane {k} of {n} misses its clearing");
                }
        }

        [Test]
        public void NoTwoLanes_ShareALine()
        {
            for (int n = 2; n <= 8; n++)
                for (int a = 0; a < n; a++)
                    for (int b = a + 1; b < n; b++)
                        Assert.Greater(Vector3.Angle(RiposteYard.LaneAxis(a, n), RiposteYard.LaneAxis(b, n)), 20f,
                                       $"lanes {a} and {b} of {n}");
        }

        [Test]
        public void ARail_RunsBesideItsLane_OutsideTheWall()
        {
            const float laneRadius = 40f;
            var axis = RiposteYard.LaneAxis(1, 4);
            for (int rails = 1; rails <= 4; rails++)
                for (int r = 0; r < rails; r++)
                {
                    var offset = RiposteYard.RailOffset(axis, 1, r, rails, laneRadius);
                    Assert.AreEqual(0f, Vector3.Dot(offset, axis), 1e-3f, "square to the lane");
                    Assert.AreEqual(laneRadius + RiposteYard.RailStandoff, offset.magnitude, 1e-3f);
                    Assert.Greater(offset.magnitude - SpawnableJackstraw.Section, laneRadius, "the lane stays empty");
                }
        }

        [Test]
        public void TheRailsOfALane_AreSpreadEvenlyRoundIt()
        {
            var axis = RiposteYard.LaneAxis(0, 4);
            var a = RiposteYard.RailOffset(axis, 0, 0, 4, 45f);
            var b = RiposteYard.RailOffset(axis, 0, 1, 4, 45f);
            var c = RiposteYard.RailOffset(axis, 0, 2, 4, 45f);
            Assert.AreEqual(90f, Vector3.Angle(a, b), 0.01f);
            Assert.AreEqual(180f, Vector3.Angle(a, c), 0.01f);
        }

        [Test]
        public void Pickets_StartPastTheCentreClearing_AndNeverTouch()
        {
            const float centre = 100f;
            float half = RiposteYard.PicketLength * 0.5f;
            Assert.AreEqual(centre + RiposteYard.RailStart, RiposteYard.PicketCentre(centre, 0) - half, 1e-3f);
            for (int j = 0; j < 6; j++)
            {
                float gap = RiposteYard.PicketCentre(centre, j + 1) - half - (RiposteYard.PicketCentre(centre, j) + half);
                Assert.AreEqual(RiposteYard.PicketGap, gap, 1e-3f, "a way into and out of the lane between pickets");
            }
        }

        [Test]
        public void Gates_StandBetweenTheTwoClearings_EvenlySpaced()
        {
            const float from = 100f, to = 400f;
            Assert.AreEqual(250f, RiposteYard.GateDistance(from, to, 0, 1), 1e-3f);
            Assert.AreEqual(200f, RiposteYard.GateDistance(from, to, 0, 2), 1e-3f);
            Assert.AreEqual(300f, RiposteYard.GateDistance(from, to, 1, 2), 1e-3f);
            for (int gates = 1; gates <= 4; gates++)
                for (int g = 0; g < gates; g++)
                {
                    Assert.Greater(RiposteYard.GateDistance(from, to, g, gates), from);
                    Assert.Less(RiposteYard.GateDistance(from, to, g, gates), to);
                }
        }

        [Test]
        public void GatedLanes_AreEveryNth_AndNoneAtZero()
        {
            for (int lane = 0; lane < 8; lane++) Assert.IsFalse(RiposteYard.GatedLane(lane, 0), "I1 has no gate");
            Assert.IsTrue(RiposteYard.GatedLane(0, 2));
            Assert.IsFalse(RiposteYard.GatedLane(1, 2), "every other lane stays a clean straight");
            Assert.IsTrue(RiposteYard.GatedLane(2, 2));
            for (int lane = 0; lane < 8; lane++) Assert.IsTrue(RiposteYard.GatedLane(lane, 1));
        }

        [Test]
        public void Thorns_LineTheLaneWall_AndNothingElse()
        {
            const float laneRadius = 34f, band = 70f;
            Assert.IsTrue(RiposteYard.Thorned(laneRadius + 5f, laneRadius, band), "beside the wall");
            Assert.IsFalse(RiposteYard.Thorned(laneRadius + band + 1f, laneRadius, band), "deep in the scatter");
            Assert.IsFalse(RiposteYard.Thorned(laneRadius + 5f, laneRadius, 0f), "no band, no thorns (I1, I2)");
        }

        [Test]
        public void Ironwood_FillsTheCore_AndNothingElse()
        {
            Assert.IsTrue(RiposteYard.Ironwood(new Vector3(100f, 200f, 100f), 300f));
            Assert.IsFalse(RiposteYard.Ironwood(new Vector3(300f, 200f, 100f), 300f));
            Assert.IsFalse(RiposteYard.Ironwood(Vector3.zero, 0f), "no core before I4");
        }

        [Test]
        public void Basis_IsSquareToTheAxis_ForEveryLane()
        {
            for (int k = 0; k < 8; k++)
            {
                var axis = RiposteYard.LaneAxis(k, 8);
                RiposteYard.Basis(axis, out var e1, out var e2);
                Assert.AreEqual(0f, Vector3.Dot(axis, e1), 1e-4f);
                Assert.AreEqual(0f, Vector3.Dot(axis, e2), 1e-4f);
                Assert.AreEqual(0f, Vector3.Dot(e1, e2), 1e-4f);
                Assert.AreEqual(1f, e1.magnitude, 1e-4f);
                Assert.AreEqual(1f, e2.magnitude, 1e-4f);
            }
        }

        // ── The I3 team crystals (RIPOSTE.md section 4a) ──

        [Test]
        public void ATeamsFirstCrystals_AreAtLaneMouths_OneAClearing()
        {
            // The lanes run to the first clearings (LaneAxis(k, n) is clearing k's direction), so crystal k of a team
            // sits in lane k's refuel clearing; with more crystals than clearings they wrap.
            for (int ring = 1; ring <= 8; ring++)
            {
                for (int i = 0; i < ring; i++)
                    Assert.AreEqual(i, RiposteYard.TeamCrystalClearing(i, ring), $"crystal {i} of a {ring}-clearing ring");
                Assert.AreEqual(0, RiposteYard.TeamCrystalClearing(ring, ring), "wraps to the first lane mouth");
            }
            Assert.AreEqual(-1, RiposteYard.TeamCrystalClearing(0, 0), "an arena with no ring clearing has no place");
        }

        [Test]
        public void ATeamCrystal_FloatsInTheClearingsOuterBand_NeverInTheSticksOrOnTheModesOwn()
        {
            // The mode's own crystals fill the inner half of a clearing (clearingFill 0.5); no stick enters a clearing.
            var centre = SpawnableJackstraw.Fibonacci(2, 6) * 525f;
            const float radius = 65f;
            for (int a = 0; a < 10; a++)
                for (int b = 0; b < 10; b++)
                    for (int c = 0; c < 10; c++)
                    {
                        var p = RiposteYard.TeamCrystalPoint(centre, radius, a / 10f, b / 10f, c / 10f);
                        float d = (p - centre).magnitude;
                        Assert.GreaterOrEqual(d, radius * RiposteYard.TeamCrystalInner - 1e-2f, "outside the mode's scatter");
                        Assert.LessOrEqual(d, radius * RiposteYard.TeamCrystalOuter + 1e-2f, "inside the clearing");
                    }
            Assert.Greater(RiposteYard.TeamCrystalInner, 0.5f, "clear of the mode's own crystals (clearingFill 0.5)");
            Assert.Less(RiposteYard.TeamCrystalOuter, 1f, "clear of the sticks");
        }

        [Test]
        public void TwoDraws_PutTwoTeamsCrystalsInDifferentPlaces()
        {
            var centre = new Vector3(0f, 0f, 525f);
            var a = RiposteYard.TeamCrystalPoint(centre, 65f, 0.2f, 0.1f, 0.5f);
            var b = RiposteYard.TeamCrystalPoint(centre, 65f, 0.7f, 0.6f, 0.5f);
            Assert.Greater((a - b).magnitude, 10f);
        }
    }
}
