using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's omni crystal hunt, the Lookout (<c>R_VesselActions/STOAT_OMNI_HUNT.md</c>), as pure arithmetic
    /// (<see cref="StoatOmniHuntMath"/>): the view's clock, the reticle, its ray, the pulled-back camera, what is on
    /// screen, the rings' least size and the long lunge's give-up time; plus the pick itself, which is the neck latch's
    /// score (<see cref="StoatLatchMath.Score"/>) along the reticle's ray. The numbers are the shipped config's (5 s,
    /// 1.2 screen heights a second, a 4 degree cone, 1,500 u, 1,000 u back at 35 degrees).
    /// </summary>
    public class StoatOmniHuntTests
    {
        const float Aspect = 16f / 9f, Margin = 0.03f, MaxRange = 1500f, Weight = 4000f;
        static readonly float TanHalf = Mathf.Tan(30f * Mathf.Deg2Rad);
        static readonly float CosReticle = Mathf.Cos(4f * Mathf.Deg2Rad);

        [Test]
        public void TheView_EndsAtFiveSeconds_AndItsFillDrains()
        {
            Assert.IsFalse(StoatOmniHuntMath.ViewOver(4.99f, 5f));
            Assert.IsTrue(StoatOmniHuntMath.ViewOver(5f, 5f));
            Assert.AreEqual(1f, StoatOmniHuntMath.Left01(0f, 5f), 1e-6f);
            Assert.AreEqual(0.5f, StoatOmniHuntMath.Left01(2.5f, 5f), 1e-6f);
            Assert.AreEqual(0f, StoatOmniHuntMath.Left01(9f, 5f), 1e-6f);
        }

        [Test]
        public void ASecondCrystal_RestartsTheClock()
        {
            // The clock is "now minus the start"; a second crystal moves the start to now.
            float start = 10f, now = 14f;
            Assert.AreEqual(0.2f, StoatOmniHuntMath.Left01(now - start, 5f), 1e-5f);
            start = now;
            Assert.AreEqual(1f, StoatOmniHuntMath.Left01(now - start, 5f), 1e-6f);
            Assert.IsFalse(StoatOmniHuntMath.ViewOver(now + 4.9f - start, 5f));
        }

        [Test]
        public void TheReticle_StartsInTheMiddle_MovesWithTheStick_AndStaysOnScreen()
        {
            Vector2 r = Vector2.zero;
            r = StoatOmniHuntMath.StepReticle(r, Vector2.right, 1.2f, 0.5f, Aspect, Margin);
            Assert.AreEqual(0.6f, r.x, 1e-5f, "a full push for half a second is 0.6 of a screen height");
            Assert.AreEqual(0f, r.y, 1e-6f);
            for (int i = 0; i < 100; i++) r = StoatOmniHuntMath.StepReticle(r, new Vector2(1f, 1f), 1.2f, 0.1f, Aspect, Margin);
            Assert.AreEqual(0.5f * Aspect - Margin, r.x, 1e-5f, "held at the right edge");
            Assert.AreEqual(0.5f - Margin, r.y, 1e-5f, "held at the top edge");
            Vector2 diagonal = StoatOmniHuntMath.StepReticle(Vector2.zero, new Vector2(1f, 1f), 1f, 0.5f, Aspect, 0f);
            Assert.AreEqual(0.5f, diagonal.magnitude, 1e-4f, "a diagonal push is no faster than a straight one");
        }

        [Test]
        public void APointer_PlacesTheReticle_InScreenHeights()
        {
            Assert.AreEqual(Vector2.zero, StoatOmniHuntMath.PixelToReticle(new Vector2(960f, 540f), 1920f, 1080f));
            Vector2 corner = StoatOmniHuntMath.PixelToReticle(new Vector2(1920f, 1080f), 1920f, 1080f);
            Assert.AreEqual(0.5f * Aspect, corner.x, 1e-5f);
            Assert.AreEqual(0.5f, corner.y, 1e-5f);
        }

        [Test]
        public void TheReticlesRay_IsForwardInTheMiddle_AndReachesTheScreensEdges()
        {
            Vector3 middle = StoatOmniHuntMath.ReticleDirection(Vector2.zero, Quaternion.identity, TanHalf);
            Assert.AreEqual(1f, middle.z, 1e-6f);
            Vector3 top = StoatOmniHuntMath.ReticleDirection(new Vector2(0f, 0.5f), Quaternion.identity, TanHalf);
            Assert.AreEqual(30f, Vector3.Angle(Vector3.forward, top), 1e-3f, "the top edge is half the field of view up");
            Vector3 turned = StoatOmniHuntMath.ReticleDirection(Vector2.zero, Quaternion.Euler(0f, 90f, 0f), TanHalf);
            Assert.AreEqual(1f, turned.x, 1e-5f, "the ray turns with the camera");
        }

        [Test]
        public void OnScreen_IsInFrontAndInsideThePicture()
        {
            var eye = Vector3.zero;
            var look = Quaternion.identity;
            Assert.IsTrue(StoatOmniHuntMath.OnScreen(eye, look, TanHalf, Aspect, new Vector3(0f, 0f, 100f)));
            Assert.IsFalse(StoatOmniHuntMath.OnScreen(eye, look, TanHalf, Aspect, new Vector3(0f, 0f, -100f)), "behind the camera");
            Assert.IsFalse(StoatOmniHuntMath.OnScreen(eye, look, TanHalf, Aspect, new Vector3(0f, 60f, 100f)), "above the picture");
            Assert.IsTrue(StoatOmniHuntMath.OnScreen(eye, look, TanHalf, Aspect, new Vector3(100f, 0f, 100f)), "inside a wide picture");
            Assert.IsFalse(StoatOmniHuntMath.OnScreen(eye, look, TanHalf, Aspect, new Vector3(110f, 0f, 100f)), "past its side");
        }

        [Test]
        public void TheWholeScreenCone_HoldsEveryCorner()
        {
            float cos = StoatOmniHuntMath.CosScreenCorner(TanHalf, Aspect);
            Vector3 corner = StoatOmniHuntMath.ReticleDirection(new Vector2(0.5f * Aspect, 0.5f), Quaternion.identity, TanHalf);
            Assert.AreEqual(cos, Vector3.Dot(corner, Vector3.forward), 1e-5f);
        }

        [Test]
        public void TheCamera_SitsBehindAndAbove_AndLooksAtTheStoat()
        {
            var stoat = new Vector3(10f, 20f, 30f);
            StoatOmniHuntMath.CameraPose(stoat, Vector3.forward, Vector3.up, 1000f, 35f, out var position, out var lookAt);
            Assert.AreEqual(stoat, lookAt, "the Stoat is the middle of the screen");
            Assert.AreEqual(1000f, (position - stoat).magnitude, 1e-2f);
            Assert.Less(position.z, stoat.z, "behind");
            Assert.Greater(position.y, stoat.y, "above");
            Assert.AreEqual(35f, Vector3.Angle(-Vector3.forward, position - stoat), 1e-2f);
            // A held heading: the Stoat turning does not move the camera's side of it.
            StoatOmniHuntMath.CameraPose(stoat + Vector3.right * 50f, Vector3.forward, Vector3.up, 1000f, 35f, out var later, out _);
            Assert.AreEqual(position + Vector3.right * 50f, later, "the camera follows the position and keeps the heading");
        }

        [Test]
        public void ThePick_IsThePreyNearestTheReticlesRay()
        {
            Vector3 eye = new Vector3(0f, 600f, -800f), hull = Vector3.zero;
            Vector3 near = new Vector3(300f, 0f, 400f), far = new Vector3(-500f, 0f, 700f);
            Vector3 aim = (near - eye).normalized;
            Assert.IsTrue(Score(eye, aim, hull, near, out float onIt));
            Assert.IsFalse(Score(eye, aim, hull, far, out _), "outside the reticle's cone");
            // Two inside the cone: the smaller angle wins although it is further away.
            Vector3 beside = near + new Vector3(40f, 0f, 0f);
            Assert.IsTrue(Score(eye, aim, hull, beside, out float off));
            Assert.Less(onIt, off);
        }

        [Test]
        public void ThePick_StopsAtTheHuntsRange_MeasuredFromTheStoat()
        {
            Vector3 eye = new Vector3(0f, 0f, -1000f), hull = Vector3.zero;
            Assert.IsTrue(Score(eye, Vector3.forward, hull, new Vector3(0f, 0f, 1499f), out _));
            Assert.IsFalse(Score(eye, Vector3.forward, hull, new Vector3(0f, 0f, 1501f), out _));
        }

        [Test]
        public void ChargeFive_HuntsGiantsAndPassesOverSmallCreatures_RivalsAlways()
        {
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, bigGame: false, spareSmall: true));
            Assert.IsFalse(StoatLatchMath.Hunts(StoatLatchMath.Prey.Giant, bigGame: false, spareSmall: true));
            Assert.IsFalse(StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, bigGame: true, spareSmall: true));
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Giant, bigGame: true, spareSmall: true));
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Rival, bigGame: false, spareSmall: true));
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Rival, bigGame: true, spareSmall: true));
        }

        [Test]
        public void ARing_IsNeverSmallerThanItsLeastScreenSize()
        {
            float least = StoatOmniHuntMath.ScreenRadius(1000f, TanHalf, 0.018f);
            Assert.AreEqual(1000f * 2f * TanHalf * 0.018f, least, 1e-4f);
            Assert.AreEqual(least, StoatOmniHuntMath.SeenRadius(6f, 1000f, TanHalf, 0.018f), 1e-4f, "a small creature far off is lifted to it");
            Assert.AreEqual(95f, StoatOmniHuntMath.SeenRadius(95f, 1000f, TanHalf, 0.018f), 1e-4f, "a giant keeps its own size");
        }

        [Test]
        public void TheReticlesArc_DrainsWithTheTimeLeft()
        {
            Assert.AreEqual(48, StoatOmniHuntMath.ArcSegments(1f, 48));
            Assert.AreEqual(24, StoatOmniHuntMath.ArcSegments(0.5f, 48));
            Assert.AreEqual(1, StoatOmniHuntMath.ArcSegments(0.001f, 48), "something is drawn while any time is left");
            Assert.AreEqual(0, StoatOmniHuntMath.ArcSegments(0f, 48));
        }

        [Test]
        public void TheArcsMesh_IsTheRingsFirstSegments()
        {
            // The reticle draws the first N segments of the latch ring's build: 4 sides, 6 indices a face.
            var v = new List<Vector3>();
            var n = new List<Vector3>();
            var t = new List<int>();
            StoatLatchRing.Build(StoatOmniHuntReticle.Segments, 4, 0.07f, 0, v, n, t);
            Assert.AreEqual(StoatOmniHuntReticle.Segments * 4 * 6, t.Count);
            int half = StoatOmniHuntMath.ArcSegments(0.5f, StoatOmniHuntReticle.Segments) * 4 * 6;
            int highest = 0;
            for (int i = 0; i < half; i++) highest = Mathf.Max(highest, t[i]);
            Assert.Less(highest, v.Count / 2 + 1, "half the arc uses only the first half of the vertices");
        }

        [Test]
        public void TheLongLunge_ArrivesInsideItsTime_AndNeverPastTheCap()
        {
            // 1,500 u at the latch's 1,400 u/s is 1.07 s; with 0.4 s of slack that is under the 1.5 s cap.
            float farthest = StoatOmniHuntMath.LungeSeconds(1500f, 1400f, 0.4f, 1.5f);
            Assert.AreEqual(1500f / 1400f + 0.4f, farthest, 1e-4f);
            Assert.Greater(farthest, StoatLatchMath.LungeSeconds(1500f, 1400f, 8f), "the flight fits inside it");
            Assert.AreEqual(1.5f, StoatOmniHuntMath.LungeSeconds(5000f, 1400f, 0.4f, 1.5f), 1e-6f, "the cap");
            Assert.IsFalse(StoatLatchMath.GivesUp(false, 1.0f, farthest));
            Assert.IsTrue(StoatLatchMath.GivesUp(false, farthest + 0.01f, farthest));
            Assert.IsTrue(StoatLatchMath.GivesUp(true, 0.1f, farthest), "a prey that is gone ends it at once");
        }

        [Test]
        public void TheShippedConfig_CarriesThePlansNumbers()
        {
            var config = ScriptableObject.CreateInstance<StoatOmniHuntConfigSO>();
            try
            {
                Assert.AreEqual(5f, config.ViewSeconds, 1e-6f);
                Assert.AreEqual(0.35f, config.ZoomOutSeconds, 1e-6f);
                Assert.AreEqual(0.3f, config.ZoomInSeconds, 1e-6f);
                Assert.AreEqual(1000f, config.ViewDistance, 1e-6f);
                Assert.AreEqual(35f, config.ViewPitchDegrees, 1e-6f);
                Assert.IsTrue(config.HoldHeading);
                Assert.IsFalse(config.LeftStickAims, "the right stick aims");
                Assert.AreEqual(1500f, config.HuntMaxRange, 1e-6f);
                Assert.AreEqual(1.5f, config.HuntJumpMaxSeconds, 1e-6f);
                Assert.IsTrue(config.IgnoreLatchCooldown);
                Assert.IsTrue(config.RestartOnSecondCrystal);
                Assert.IsTrue(config.PrismUsesStoneScale);
                Assert.IsTrue(config.AiBites);
                Assert.AreEqual(Mathf.Cos(4f * Mathf.Deg2Rad), config.CosReticleCone, 1e-6f);
            }
            finally { Object.DestroyImmediate(config); }
        }

        static bool Score(Vector3 eye, Vector3 aim, Vector3 hull, Vector3 prey, out float score) =>
            StoatLatchMath.Score(eye, aim, hull, prey, 0f, MaxRange, CosReticle, Weight, out score, out _, out _);
    }
}
