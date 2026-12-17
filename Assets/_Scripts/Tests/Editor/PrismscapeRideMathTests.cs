using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="PrismscapeRideMath"/>: the Urchin's three ride formulas, against the values the Urchin Controls Lab
    /// (<c>Docs/Studios/UrchinControlsLab.html</c>) measured them at.
    /// </summary>
    [TestFixture]
    public class PrismscapeRideMathTests
    {
        const float Tol = 1e-4f;

        // ---- rail carve ----

        static Vector3 Heading(float degreesOffRail) =>
            Quaternion.AngleAxis(degreesOffRail, Vector3.up) * Vector3.forward;

        [Test]
        public void Carve_LookingAlongTheRail_DoesNotRoll()
        {
            float phi = PrismscapeRideMath.CarveRollRadians(Vector3.forward, Vector3.forward, Vector3.up, 1f, 120f, 0.1f);
            Assert.AreEqual(0f, phi, Tol);
        }

        [Test]
        public void Carve_IsStrongest22AndAHalfDegreesOff_AndNothingPast45()
        {
            float peak = PrismscapeRideMath.CarveRollRadians(Heading(22.5f), Vector3.forward, Vector3.up, 1f, 120f, 0.1f);
            Assert.AreEqual(120f * Mathf.Deg2Rad * 0.1f, Mathf.Abs(peak), 1e-3f, "full rate at 22.5 degrees");

            float wide = PrismscapeRideMath.CarveRollRadians(Heading(50f), Vector3.forward, Vector3.up, 1f, 120f, 0.1f);
            Assert.AreEqual(0f, wide, Tol, "aiming wide to look or shoot never carves");
        }

        [Test]
        public void Carve_RollsTowardTheSideTheNosePoints_AndScalesWithTheGrind()
        {
            float right = PrismscapeRideMath.CarveRollRadians(Heading(20f), Vector3.forward, Vector3.up, 1f, 120f, 0.1f);
            float left = PrismscapeRideMath.CarveRollRadians(Heading(-20f), Vector3.forward, Vector3.up, 1f, 120f, 0.1f);
            Assert.AreEqual(-left, right, Tol);
            Assert.AreNotEqual(0f, right);

            // A positive roll about the rail moves the hull's up toward Cross(axis, up): the side the nose leans to.
            Vector3 circ = Vector3.Cross(Vector3.forward, Vector3.up);
            Vector3 upAfter = Quaternion.AngleAxis(right * Mathf.Rad2Deg, Vector3.forward) * Vector3.up;
            Assert.Greater(Vector3.Dot(upAfter, circ) * Vector3.Dot(Heading(20f), circ), 0f);

            float parked = PrismscapeRideMath.CarveRollRadians(Heading(20f), Vector3.forward, Vector3.up, 0f, 120f, 0.1f);
            Assert.AreEqual(0f, parked, Tol, "a parked rider carves nothing");
        }

        // ---- rail corners ----

        [Test]
        public void RoundedSupport_AtZero_IsTheExactBox()
        {
            var half = new Vector3(1.5f, 1.5f, 3f);
            Vector3 diag = new Vector3(1f, 1f, 0f).normalized;
            float box = 1.5f * Mathf.Abs(diag.x) + 1.5f * Mathf.Abs(diag.y);
            Assert.AreEqual(box, PrismscapeRideMath.RoundedBoxSupport(half, diag, 0f), Tol);
            Assert.AreEqual(2.1213f, box, 1e-3f, "a 3 x 3 rail holds you 2.12 u out over its edge");
        }

        [Test]
        public void RoundedSupport_AtOne_IsAPipe()
        {
            var half = new Vector3(1.5f, 1.5f, 3f);
            Assert.AreEqual(1.5f, PrismscapeRideMath.RoundedBoxSupport(half, new Vector3(0f, 1f, 0f), 1f), Tol, "on a face");
            Assert.AreEqual(1.5f, PrismscapeRideMath.RoundedBoxSupport(half, new Vector3(1f, 1f, 0f).normalized, 1f), Tol,
                            "over the edge: the same height, so rolling round never bumps");
        }

        // ---- half-pipe ----

        [Test]
        public void HalfPipeForceScale_IsTheSquareOfTheTopOverTheReference_NeverBelowOne()
        {
            Assert.AreEqual(4f, PrismscapeRideMath.HalfPipeForceScale(180f, 90f), Tol, "your own scape at 180");
            Assert.AreEqual(1f, PrismscapeRideMath.HalfPipeForceScale(20f, 90f), Tol, "a rival scape at 20");
        }

        [Test]
        public void FloorWeight_DropsPlatesSquareOn_SheetsAbove_AndAnythingOutOfReach()
        {
            Assert.AreEqual(1f, PrismscapeRideMath.FloorWeight(0f, 10f, 1f, 3f, 3f), Tol, "dead under you, flat, at ride height");
            Assert.AreEqual(0f, PrismscapeRideMath.FloorWeight(10f, 10f, 1f, 3f, 3f), Tol, "at the reach");
            Assert.AreEqual(0f, PrismscapeRideMath.FloorWeight(1f, 10f, 0.2f, 3f, 3f), Tol, "a plate crossing the floor square-on");
            Assert.AreEqual(0f, PrismscapeRideMath.FloorWeight(1f, 10f, 1f, -4f, 3f), Tol, "a sheet above you");
            Assert.AreEqual(0f, PrismscapeRideMath.FloorWeight(1f, 10f, 1f, 3f + 7.5f, 3f), Tol, "a sheet far below you");
        }

        // ---- guided flight ----

        [Test]
        public void GuidedSpeedFactor_IsFlightWithNoGuidance_AndTheTerrainsAtFull()
        {
            Assert.AreEqual(1f, PrismscapeRideMath.GuidedSpeedFactor(112f, 65f, 0f), Tol);
            Assert.AreEqual(112f / 65f, PrismscapeRideMath.GuidedSpeedFactor(112f, 65f, 1f), Tol);
            Assert.AreEqual(20f / 65f, PrismscapeRideMath.GuidedSpeedFactor(20f, 65f, 1f), Tol, "a rival network slows you");
        }

        [Test]
        public void ClassifyGuide_ReadsStrutsPlatesAndBlobs()
        {
            Assert.AreEqual(PrismscapeRideMath.GuideShape.Line, PrismscapeRideMath.ClassifyGuide(new Vector3(1f, 1f, 6f), out int a1));
            Assert.AreEqual(2, a1, "a strut is flown along its long axis");

            Assert.AreEqual(PrismscapeRideMath.GuideShape.Plane, PrismscapeRideMath.ClassifyGuide(new Vector3(4f, 0.5f, 4f), out int a2));
            Assert.AreEqual(1, a2, "a plate's thin axis is its normal");

            Assert.AreEqual(PrismscapeRideMath.GuideShape.Blob, PrismscapeRideMath.ClassifyGuide(new Vector3(2f, 2f, 2f), out int a3));
            Assert.AreEqual(-1, a3);
        }

        [Test]
        public void GuideWeight_IsZeroOutsideTheCone_AndFullDeadOnAtTheCentre()
        {
            float cone = Mathf.Cos(30f * Mathf.Deg2Rad);
            Assert.AreEqual(1f, PrismscapeRideMath.GuideWeight(0f, 10f, 1f, cone), Tol);
            Assert.AreEqual(0f, PrismscapeRideMath.GuideWeight(0f, 10f, Mathf.Cos(40f * Mathf.Deg2Rad), cone), Tol);
            Assert.AreEqual(0f, PrismscapeRideMath.GuideWeight(12f, 10f, 1f, cone), Tol);
        }

        [Test]
        public void SmoothStep01_IsClamped()
        {
            Assert.AreEqual(0f, PrismscapeRideMath.SmoothStep01(0.3f, 0.6f, 0f), Tol);
            Assert.AreEqual(1f, PrismscapeRideMath.SmoothStep01(0.3f, 0.6f, 0.9f), Tol);
            Assert.AreEqual(0.5f, PrismscapeRideMath.SmoothStep01(0.3f, 0.6f, 0.45f), Tol);
        }
    }
}
