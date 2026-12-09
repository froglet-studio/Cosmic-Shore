using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Caleb's fleet fly test after the distance lay (2026-11-18; <c>Docs/Manta/POLISH.md</c>, round "fleet fly test"):
    /// the Dolphin's drift line, the Urchin's ride over odd prisms, and the Thresher's Mass Mode trail.
    /// </summary>
    public class TrailFlyTestFixesTests
    {
        const float Tol = 1e-4f;

        // ---- Dolphin: drift prisms keep the nose's angle and the drift trail's length (the trail tells the story),
        // but are slid back so none of them lies ahead of the nose, where the hull flies when the drift ends.

        [Test]
        public void Dolphin_DriftKeepsNoseClear()
        {
            string yaml = File.ReadAllText("Assets/_Prefabs/Spacevessels/Dolphin.prefab");
            StringAssert.Contains("\n  driftKeepsNoseClear: 1\n", yaml);
            StringAssert.Contains("\n  driftNoseClearance: 2\n", yaml);
        }

        [Test]
        public void DriftNoseClear_SidewaysDrift_PutsTheWholePrismBehindTheNose()
        {
            // A 48 u drift prism along the nose (+z) while the hull travels sideways (+x).
            Vector3 shift = VesselPrismController.DriftNoseClearShift(Vector3.forward, Vector3.right, 48f, 2f);
            Assert.AreEqual(-26f, shift.z, Tol);
            Assert.AreEqual(0f, shift.x, Tol, "only along the prism's own axis: its angle and length are untouched");
            float frontEnd = shift.z + 24f;
            Assert.LessOrEqual(frontEnd, -2f + Tol, "the front end sits the clearance behind the nose");
        }

        [Test]
        public void DriftNoseClear_IsFullUntilTheNoseTurnsBackward_ThenFadesOut()
        {
            Vector3 aligned = VesselPrismController.DriftNoseClearShift(Vector3.forward, Vector3.forward, 8f, 2f);
            Assert.AreEqual(-6f, aligned.z, Tol);
            Vector3 broadside = VesselPrismController.DriftNoseClearShift(Vector3.forward, Vector3.right, 8f, 2f);
            Assert.AreEqual(-6f, broadside.z, Tol);
            Vector3 backward = VesselPrismController.DriftNoseClearShift(Vector3.forward, -Vector3.forward, 8f, 2f);
            Assert.AreEqual(0f, backward.magnitude, Tol, "flying backwards it would be slid into the path ahead");
        }

        // ---- Urchin: the ride's surface offset is capped, whatever the prism.

        [Test]
        public void RideSurface_SquarePrism_IsItsHalfHeightPlusClearance()
        {
            float d = GunVesselTransformer.RideSurfaceDistance(new Vector3(1f, 1.25f, 2f), Vector3.up,
                Vector3.right, Vector3.up, Vector3.forward, 1.5f, 8f);
            Assert.AreEqual(2.75f, d, Tol);
        }

        [Test]
        public void RideSurface_LongPrismYawedOffTheRibbon_IsCapped()
        {
            // A 48 u drift block lying across the ribbon: its support along the radial is half its length.
            Vector3 radial = Vector3.right;
            float d = GunVesselTransformer.RideSurfaceDistance(new Vector3(0.5f, 0.75f, 24f), radial,
                Vector3.forward, Vector3.up, Vector3.right, 1.5f, 8f);
            Assert.AreEqual(8f, d, Tol, "was 25.5 u, which threw the hull and camera off the trail");
        }

        [Test]
        public void RideSurface_NeverBelowTheClearance()
        {
            float d = GunVesselTransformer.RideSurfaceDistance(Vector3.one * 50f, Vector3.up,
                Vector3.right, Vector3.up, Vector3.forward, 1.5f, 0f);
            Assert.AreEqual(1.5f, d, Tol);
        }

        // ---- Thresher: the ball trail's tiles keep one roll, and the hull stops laying in Mass Mode.

        [Test]
        public void BallTrailUp_SeedsTowardTheShip()
        {
            Vector3 up = ThresherBallTrail.Up(Vector3.zero, Vector3.forward, new Vector3(0f, 5f, -3f));
            Assert.AreEqual(1f, Vector3.Dot(up, Vector3.up), Tol);
        }

        [Test]
        public void BallTrailUp_IsCarriedSmoothly_WhileTheShipSwingsAround()
        {
            // The ball's path bends gently while the ship circles it fast: the old rule (up = toward the ship)
            // spun each tile with the ship; the carried up turns no more than the path does.
            Vector3 up = Vector3.zero;
            Vector3 lastDir = Vector3.forward;
            for (int i = 0; i < 200; i++)
            {
                Vector3 dir = Quaternion.AngleAxis(i * 0.5f, Vector3.up) * Vector3.forward;
                Vector3 towardShip = Quaternion.AngleAxis(i * 23f, dir) * Vector3.up;
                Vector3 next = ThresherBallTrail.Up(up, dir, towardShip);
                Assert.AreEqual(0f, Vector3.Dot(next, dir), 1e-3f, "up stays across the path");
                Assert.AreEqual(1f, next.magnitude, 1e-3f);
                if (i > 0)
                    Assert.LessOrEqual(Vector3.Angle(up, next), Vector3.Angle(lastDir, dir) + 0.01f, $"lay {i}");
                up = next;
                lastDir = dir;
            }
        }

        [Test]
        public void BallTrailUp_ADeliberateRollStillTwistsTheRibbon()
        {
            // The hull rolls 30 degrees about the path between two lays: the carried up turns with it.
            Vector3 dir = Vector3.forward;
            Vector3 up = Vector3.up;
            Quaternion roll = Quaternion.AngleAxis(30f, dir);
            Vector3 next = ThresherBallTrail.Up(roll * up, dir, Vector3.up);
            Assert.AreEqual(30f, Vector3.Angle(up, next), 1e-2f);
        }

        [Test]
        public void Thresher_LaysNothingWithBothTriggersHeld_AndTheHullNothingInMassMode()
        {
            string src = File.ReadAllText("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/ThresherExecutor.cs");
            StringAssert.Contains("bool TrailPenWanted(bool launchView) => launchView || _massMode || BothTriggersHeld;", src);
            StringAssert.Contains("HoldTrailPen(TrailPenWanted(up));", src);
            StringAssert.Contains("HoldTrailPen(TrailPenWanted(LaunchViewUp));", src);
            Assert.AreEqual(2, Regex.Matches(src, @"if \(_massMode && !BothTriggersHeld\) LayBallTrail\(").Count,
                "both ball-trail lays are gated");
        }

        // ---- Thresher (2026-12-09): the ball trail's tiles line up along the ribbon in a slingshot boost, and a quick
        // plant does not armour the tiles the ball just laid.

        static List<(Vector3 pos, Vector3 facing, Vector3 up)> PlanSegments(ThresherBallTrail path, float spacing, params Vector3[] points)
        {
            var tiles = new List<(Vector3 pos, Vector3 facing, Vector3 up)>();
            for (int i = 0; i + 1 < points.Length; i++)
                path.Plan(points[i], points[i + 1], spacing, 64, Quaternion.identity, points[i + 1] + Vector3.up * 10f, tiles);
            return tiles;
        }

        [Test]
        public void BallTrail_TilesAreSpacedByDistance_AcrossSegments()
        {
            // A straight 100 u path cut into uneven segments: one tile every 8 u, wherever the cuts fall.
            var tiles = PlanSegments(new ThresherBallTrail(), 8f,
                Vector3.zero, new Vector3(0, 0, 3), new Vector3(0, 0, 21), new Vector3(0, 0, 22), new Vector3(0, 0, 100));
            Assert.AreEqual(12, tiles.Count);
            for (int i = 0; i < tiles.Count; i++) Assert.AreEqual(8f * (i + 1), tiles[i].pos.z, Tol, $"tile {i}");
        }

        [Test]
        public void BallTrail_EachTileFacesFromTheOneBefore_WhenABoostedFrameHasTwoSegments()
        {
            // A boosted frame moves the ball twice at different angles: its swing (+x), then the carry (+z). The old
            // facing took each segment's own direction, so neighbours alternated 90 degrees apart.
            var points = new List<Vector3> { Vector3.zero };
            for (int f = 0; f < 20; f++)
            {
                Vector3 p = points[points.Count - 1];
                points.Add(p + new Vector3(5f, 0f, 0f));
                points.Add(p + new Vector3(5f, 0f, 5f));
            }
            var tiles = PlanSegments(new ThresherBallTrail(), 8f, points.ToArray());
            Assert.Greater(tiles.Count, 10);
            for (int i = 1; i < tiles.Count; i++)
            {
                Vector3 chord = (tiles[i].pos - tiles[i - 1].pos).normalized;
                Assert.AreEqual(1f, Vector3.Dot(tiles[i].facing, chord), 1e-3f, $"tile {i} faces from tile {i - 1}");
                Assert.AreEqual(0f, Vector3.Dot(tiles[i].up, tiles[i].facing), 1e-3f, $"tile {i} up is across it");
            }
        }

        [Test]
        public void BallTrail_ABreakInThePath_StartsANewRibbon()
        {
            // The pen was up (both triggers held): the next segment starts 50 u away. Its first tile faces its own
            // segment, not back across the gap.
            var path = new ThresherBallTrail();
            var tiles = PlanSegments(path, 8f, Vector3.zero, new Vector3(0, 0, 20));
            int before = tiles.Count;
            path.Plan(new Vector3(50, 0, 20), new Vector3(50, 20, 20), 8f, 64, Quaternion.identity, Vector3.zero, tiles);
            Assert.Greater(tiles.Count, before);
            Assert.AreEqual(1f, Vector3.Dot(tiles[before].facing, Vector3.up), 1e-3f);
            Assert.AreEqual(8f, tiles[before].pos.y, Tol, "a new ribbon owes a full spacing");
        }

        [Test]
        public void BallTrail_TheCapDropsTheExcess_NotOwesIt()
        {
            var tiles = new List<(Vector3 pos, Vector3 facing, Vector3 up)>();
            var path = new ThresherBallTrail();
            path.Plan(Vector3.zero, new Vector3(0, 0, 100), 8f, 3, Quaternion.identity, Vector3.up, tiles);
            Assert.AreEqual(3, tiles.Count);
            path.Plan(new Vector3(0, 0, 100), new Vector3(0, 0, 101), 8f, 3, Quaternion.identity, Vector3.up, tiles);
            Assert.LessOrEqual(tiles.Count, 4, "a hitch never dumps a burst on the next frame: at most one spacing is owed");
        }

        [Test]
        public void FreshAtPlant_HoldsMassLaidJustBeforeThePlant_ForTheSpin()
        {
            const float grace = 1f, plant = 10f, until = 15f;
            Assert.IsTrue(ThresherBallTrail.FreshAtPlant(9.5f, plant, until, grace, 14f), "laid 0.5 s before the plant");
            Assert.IsFalse(ThresherBallTrail.FreshAtPlant(8.5f, plant, until, grace, 14f), "laid 1.5 s before: old mass");
            Assert.IsFalse(ThresherBallTrail.FreshAtPlant(9.5f, plant, until, grace, 15.5f), "the spin and its grace are over");
            Assert.IsFalse(ThresherBallTrail.FreshAtPlant(9.5f, -1f, until, grace, 14f), "no plant");
            Assert.IsFalse(ThresherBallTrail.FreshAtPlant(11f, plant, until, grace, 14f), "laid after the plant: the normal rule");
        }

        [Test]
        public void Thresher_BallAndChainUseTheHeldOwnTrailRule()
        {
            string src = File.ReadAllText("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/ThresherExecutor.cs");
            Assert.AreEqual(2, Regex.Matches(src, @"if \(OwnFresh\(prism\)\) continue;").Count, "the ball sweep and the chain cut");
            StringAssert.DoesNotContain("if (SelfTrailContactConfigSO.SuppressesSkimContact(prism, _status)) continue;", src);
        }
    }
}
