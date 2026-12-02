using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The arithmetic behind what a camera inside a Soliton Tunnel sees (<see cref="SolitonTunnelLensPass"/>, Yash,
    /// 2026-11-22: "players should not be able to see outer world that time, it's like gliding through the inner surface of
    /// the space-time hole, and exiting to the universe again"): where the wall's rings stand ahead of the eye, how a ring
    /// and a rider land on screen. The shader finds a pixel's place on the wall between two rings, so a ring out of order
    /// or a first ring that does not hold the whole view shows as a torn or missing wall.
    /// </summary>
    [TestFixture]
    public class SolitonTunnelThroatTests
    {
        const int N = SolitonTunnelLensPass.Rings;

        [Test]
        public void Rings_RunFromJustAheadToTheTubesEnd_EachFurtherThanTheLast()
        {
            const float d0 = 2f, remaining = 180f;
            Assert.AreEqual(d0, SolitonTunnelLensPass.RingAhead(d0, remaining, 0, N), 1e-4f, "the first ring is just ahead");
            Assert.AreEqual(remaining, SolitonTunnelLensPass.RingAhead(d0, remaining, N - 1, N), 1e-2f, "the last is the tube's end");
            float prev = 0f, prevStep = 0f;
            for (int k = 0; k < N; k++)
            {
                float d = SolitonTunnelLensPass.RingAhead(d0, remaining, k, N);
                Assert.Greater(d, prev, "ring " + k + " is further than the one before");
                if (k > 1) Assert.Greater(d - prev, prevStep, "the rings spread out with distance (most of them are near the eye)");
                prevStep = d - prev;
                prev = d;
            }
        }

        [Test]
        public void Rings_AtTheWayOut_AreAllTheEnd()
        {
            for (int k = 0; k < N; k++)
            {
                Assert.AreEqual(1.5f, SolitonTunnelLensPass.RingAhead(2f, 1.5f, k, N), 1e-5f, "less than the first step left");
                Assert.AreEqual(0f, SolitonTunnelLensPass.RingAhead(2f, -3f, k, N), 1e-5f, "past the end is the end, never behind");
            }
        }

        [Test]
        public void ARing_OnScreen_ShrinksWithDepthAndSlidesWithTheBend()
        {
            const float f = 0.866f;   // a 60 degree lens: 0.5 / tan(30)
            // camera space looks down -z
            var near = SolitonTunnelLensPass.RingOnScreen(f, new Vector3(0f, 0f, -10f), 8f);
            var far = SolitonTunnelLensPass.RingOnScreen(f, new Vector3(0f, 0f, -100f), 8f);
            Assert.AreEqual(f * 0.8f, near.z, 1e-4f);
            Assert.AreEqual(f * 0.08f, far.z, 1e-4f);
            Assert.AreEqual(0f, near.x, 1e-6f);
            var bent = SolitonTunnelLensPass.RingOnScreen(f, new Vector3(20f, -5f, -100f), 8f);
            Assert.AreEqual(f * 0.2f, bent.x, 1e-4f, "a bend to the right carries the ring right");
            Assert.AreEqual(-f * 0.05f, bent.y, 1e-4f);
        }

        [Test]
        public void ARing_AtTheEyeOrBehindIt_HoldsTheWholeView()
        {
            const float f = 0.866f;
            Assert.AreEqual(SolitonTunnelLensPass.WholeView, SolitonTunnelLensPass.RingOnScreen(f, new Vector3(3f, 0f, 0f), 8f).z);
            Assert.AreEqual(SolitonTunnelLensPass.WholeView, SolitonTunnelLensPass.RingOnScreen(f, new Vector3(0f, 0f, 4f), 8f).z, "behind the eye");
            Assert.AreEqual(SolitonTunnelLensPass.WholeView, SolitonTunnelLensPass.RingOnScreen(f, new Vector3(0f, 0f, -0.2f), 8f).z,
                "a ring this close is wider than the screen: capped, not infinite");
            // the first ring of a ride (0.3 x the radius ahead, on the centreline) must cover a 16:9 screen's corner (1.02)
            Assert.Greater(SolitonTunnelLensPass.RingOnScreen(f, new Vector3(0f, 0f, -0.3f * 8f), 8f).z, 1.1f);
        }

        [Test]
        public void ARider_OnScreen_IsADiscAtItsDepth_AndNothingBehindTheEye()
        {
            const float f = 0.866f;
            var hull = SolitonTunnelLensPass.HullOnScreen(f, new Vector3(2f, -1f, -21f), 8f);
            Assert.AreEqual(f * 2f / 21f, hull.x, 1e-5f);
            Assert.AreEqual(-f / 21f, hull.y, 1e-5f);
            Assert.AreEqual(f * 8f / 21f, hull.z, 1e-5f, "the disc's radius on screen");
            Assert.AreEqual(21f, hull.w, 1e-5f, "its depth, which the shader holds the scene's depth against");
            // the shader recovers the sphere's radius as disc x depth / f
            Assert.AreEqual(8f, hull.z * hull.w / f, 1e-4f);
            Assert.AreEqual(Vector4.zero, SolitonTunnelLensPass.HullOnScreen(f, new Vector3(0f, 0f, 5f), 8f), "behind the eye: not drawn");
            Assert.AreEqual(Vector4.zero, SolitonTunnelLensPass.HullOnScreen(f, new Vector3(0f, 0f, -21f), 0f), "no radius: not drawn");
        }

        // ---- 2026-12-03: the tube's view takes the screen on the dive, and holds it for as long as the eye is inside ----

        [Test]
        public void DivingAtAMouth_TheTubesViewIsAllThereWhenTheEyeCrosses()
        {
            const float mouth = 22f;
            Assert.AreEqual(1f, SolitonTunnelLensPass.MouthApproach(0f, 0f, mouth, 1f), 1e-5f, "at the mouth, on its line, looking in");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(SolitonTunnelLensPass.ApproachLead * mouth, 0f, mouth, 1f), 1e-5f,
                "the dive starts this far out");
            float prev = 0f;
            for (float beyond = SolitonTunnelLensPass.ApproachLead * mouth; beyond >= 0f; beyond -= 1f)
            {
                float a = SolitonTunnelLensPass.MouthApproach(beyond, 0f, mouth, 1f);
                Assert.GreaterOrEqual(a, prev, "it only grows as the eye closes on the mouth");
                Assert.LessOrEqual(a, 1f);
                prev = a;
            }
        }

        [Test]
        public void PassingAMouth_OffItsLineOrLookingAway_IsNoDive()
        {
            const float mouth = 22f;
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(5f, mouth, mouth, 1f), 1e-5f, "level with the rim: beside the mouth");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(5f, 3f * mouth, mouth, 1f), 1e-5f, "well to the side");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(5f, 0f, mouth, 0f), "looking across the mouth");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(5f, 0f, mouth, -1f), "looking away: just out of the way out");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(-4f, 0f, mouth, 1f), "inside the tube is not an approach");
            Assert.AreEqual(0f, SolitonTunnelLensPass.MouthApproach(5f, 0f, 0f, 1f), "a mouth with no width");
            Assert.Greater(SolitonTunnelLensPass.MouthApproach(5f, 0.5f * mouth, mouth, 1f), 0.5f, "inside the rim's line it is a dive");
        }

        [Test]
        public void InsideATube_TheViewIsWhole_NeverAShareOfThePlainWorld()
        {
            // a tunnel: the dive has brought it to 1 at the mouth, and it stays 1 every frame inside
            float amount = SolitonTunnelLensPass.RideAmount(0.6f, false, 1f, 1f / 60f);
            Assert.AreEqual(1f, amount, 1e-6f, "the dive reached the mouth");
            for (int k = 0; k < 600; k++)
            {
                amount = SolitonTunnelLensPass.RideAmount(amount, true, 0f, 1f / 60f);
                Assert.AreEqual(1f, amount, 1e-6f, "inside: frame " + k);
            }
            // out: it eases away, it does not cut
            float after = SolitonTunnelLensPass.RideAmount(amount, false, 0f, 1f / 60f);
            Assert.Less(after, 1f);
            Assert.Greater(after, 0.9f);
            for (int k = 0; k < 60; k++) after = SolitonTunnelLensPass.RideAmount(after, false, 0f, 1f / 60f);
            Assert.AreEqual(0f, after, 1e-6f, "gone well inside a second");
        }

        [Test]
        public void ATubeEnteredWithNoDive_EasesIn_AndADiveNeverLosesGround()
        {
            // a network's channel: no approach, the view eases in over RideEaseSeconds
            float amount = 0f;
            int frames = 0;
            while (amount < 1f && frames < 1000) { amount = SolitonTunnelLensPass.RideAmount(amount, true, 0f, 1f / 60f); frames++; }
            Assert.AreEqual(SolitonTunnelLensPass.RideEaseSeconds * 60f, frames, 1.01f);
            // the dive sets a floor: a frame's ease toward 0 cannot pull the view below what the dive has reached
            Assert.AreEqual(0.7f, SolitonTunnelLensPass.RideAmount(0.2f, false, 0.7f, 1f / 60f), 1e-6f);
            Assert.AreEqual(0f, SolitonTunnelLensPass.RideAmount(0f, false, 0f, 0f), "nothing near: nothing drawn");
            Assert.AreEqual(1f, SolitonTunnelLensPass.RideAmount(0.5f, false, 4f, 1f / 60f), "never past 1");
        }

        [Test]
        public void AnEyeOnTheCentreline_IsFullyInside_AndOneAtTheWallIsNot()
        {
            Assert.AreEqual(1f, SolitonTunnelLensPass.InsideAmount(0f, 3.55f), 1e-6f, "the ride camera's place, at the throat");
            Assert.AreEqual(1f, SolitonTunnelLensPass.InsideAmount(MeerkatSolitonMath.CameraWallShare * 3.55f, 3.55f), 1e-6f,
                "the furthest a tube camera is ever held from the centreline still reads as fully inside");
            Assert.AreEqual(0f, SolitonTunnelLensPass.InsideAmount(3.55f, 3.55f), 1e-6f);
            Assert.AreEqual(0f, SolitonTunnelLensPass.InsideAmount(1f, 0f), "no tube");
        }
    }
}
