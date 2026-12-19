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
    /// 0.6 screen heights a second past a 0.2 dead zone on a square curve, a 4 degree cone, 1,500 u, 1,000 u back at
    /// 35 degrees), and the calm aim of 2026-12-11: the dead zone, the curve, the eased speed and the aim help.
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
                Assert.AreEqual(Speed, config.ReticleSpeed, 1e-6f, "calm aim (Yash, 2026-12-11): half the first build's speed");
                Assert.AreEqual(DeadZone, config.AimDeadZone, 1e-6f);
                Assert.AreEqual(Curve, config.AimCurve, 1e-6f);
                Assert.AreEqual(0.08f, config.ReticleSmoothSeconds, 1e-6f);
                Assert.IsTrue(config.AimAssist);
                Assert.AreEqual(AssistRadius, config.AssistRadius, 1e-6f);
                Assert.AreEqual(0.45f, config.AssistSlow, 1e-6f);
                Assert.AreEqual(0.18f, config.AssistEaseSeconds, 1e-6f);
            }
            finally { Object.DestroyImmediate(config); }
        }

        const float Speed = 0.6f, DeadZone = 0.2f, Curve = 2f, AssistRadius = 0.09f;

        [Test]
        public void TheShippedAsset_CarriesTheCalmAimRows()
        {
            string asset = System.IO.File.ReadAllText("Assets/_SO_Assets/VesselActions/Stoat/StoatOmniHuntConfig.asset");
            foreach (var row in new[] { "reticleSpeed: 0.6", "aimDeadZone: 0.2", "aimCurve: 2", "reticleSmoothSeconds: 0.08",
                         "aimAssist: 1", "assistRadius: 0.09", "assistSlow: 0.45", "assistEaseSeconds: 0.18" })
                StringAssert.Contains("  " + row, asset);
        }

        [Test]
        public void TheStick_HasADeadZone_AndASmallTiltIsSlow()
        {
            Assert.AreEqual(Vector2.zero, StoatOmniHuntMath.ReticleVelocity(new Vector2(0.15f, 0.1f), DeadZone, Curve, Speed),
                "a resting thumb or a drifting stick does not move the reticle");
            Vector2 full = StoatOmniHuntMath.ReticleVelocity(Vector2.right, DeadZone, Curve, Speed);
            Assert.AreEqual(Speed, full.x, 1e-6f, "a full push is the top speed");
            Vector2 half = StoatOmniHuntMath.ReticleVelocity(new Vector2(0.5f, 0f), DeadZone, Curve, Speed);
            Assert.AreEqual(Speed * 0.375f * 0.375f, half.x, 1e-6f, "half tilt is about a seventh of the top speed");
            Assert.Less(half.x, 0.2f * 1.2f * 0.5f, "and far below what half tilt gave before (0.6 screen heights a second)");
            Vector2 over = StoatOmniHuntMath.ReticleVelocity(new Vector2(1f, 1f), DeadZone, Curve, Speed);
            Assert.AreEqual(Speed, over.magnitude, 1e-5f, "a diagonal push is no faster than a straight one");
            Vector2 up = StoatOmniHuntMath.ReticleVelocity(new Vector2(0f, -0.6f), DeadZone, Curve, Speed);
            Assert.AreEqual(0f, up.x, 1e-6f);
            Assert.Less(up.y, 0f, "the stick's direction is kept");
        }

        [Test]
        public void TheReticlesSpeed_EasesInAndOut_TheSameAtAnyFrameRate()
        {
            Vector2 wanted = new(Speed, 0f);
            Vector2 one = StoatOmniHuntMath.SmoothVelocity(Vector2.zero, wanted, 0.1f, 0.08f);
            Vector2 two = Vector2.zero;
            for (int i = 0; i < 10; i++) two = StoatOmniHuntMath.SmoothVelocity(two, wanted, 0.01f, 0.08f);
            Assert.AreEqual(one.x, two.x, 1e-4f, "one 100 ms frame is ten 10 ms frames");
            Assert.Less(StoatOmniHuntMath.SmoothVelocity(Vector2.zero, wanted, 1f / 60f, 0.08f).x, 0.25f * Speed,
                "the first frame of a push is a small share of it");
            Vector2 v = wanted;
            for (int i = 0; i < 30; i++) v = StoatOmniHuntMath.SmoothVelocity(v, Vector2.zero, 1f / 60f, 0.08f);
            Assert.Less(v.x, 0.01f * Speed, "half a second after letting go it has stopped");
            Assert.AreEqual(wanted, StoatOmniHuntMath.SmoothVelocity(Vector2.zero, wanted, 0.01f, 0f), "0 seconds follows the stick");
            Vector2 r = StoatOmniHuntMath.MoveReticle(Vector2.zero, new Vector2(10f, 10f), 1f, Aspect, Margin);
            Assert.AreEqual(0.5f * Aspect - Margin, r.x, 1e-5f, "held on the screen");
            Assert.AreEqual(0.5f - Margin, r.y, 1e-5f);
        }

        [Test]
        public void TheAimHelp_HoldsAtRestAndTowardThePrey_AndLetsGoAcrossOrAway()
        {
            Vector2 toPrey = new(0.05f, 0f);
            Assert.AreEqual(1f, StoatOmniHuntMath.AssistHold(toPrey, Vector2.zero, AssistRadius), 1e-6f, "the stick at rest: whole");
            Assert.AreEqual(1f, StoatOmniHuntMath.AssistHold(toPrey, new Vector2(0.3f, 0f), AssistRadius), 1e-6f, "pushed at the prey");
            Assert.AreEqual(0f, StoatOmniHuntMath.AssistHold(toPrey, new Vector2(-0.3f, 0f), AssistRadius), 1e-6f, "pushed away: let go");
            Assert.AreEqual(0f, StoatOmniHuntMath.AssistHold(toPrey, new Vector2(0f, 0.3f), AssistRadius), 1e-6f, "pushed across: let go");
            Assert.AreEqual(0f, StoatOmniHuntMath.AssistHold(new Vector2(0.1f, 0f), Vector2.zero, AssistRadius), 1e-6f, "too far: no help");
            Assert.AreEqual(0f, StoatOmniHuntMath.AssistHold(Vector2.zero, new Vector2(0.3f, 0f), AssistRadius), 1e-6f,
                "on the prey and pushing: let go");
            Assert.AreEqual(0f, StoatOmniHuntMath.AssistHold(toPrey, Vector2.zero, 0f), 1e-6f, "a radius of 0 is no help");
        }

        [Test]
        public void TheAimHelp_SlowsTheReticleNearAPrey_ButNotOnceLetGo()
        {
            Assert.AreEqual(0.45f, StoatOmniHuntMath.AssistSpeedShare(0f, AssistRadius, 0.45f, 1f), 1e-6f, "on the prey");
            Assert.AreEqual(1f, StoatOmniHuntMath.AssistSpeedShare(AssistRadius, AssistRadius, 0.45f, 1f), 1e-6f, "at the edge");
            float mid = StoatOmniHuntMath.AssistSpeedShare(0.5f * AssistRadius, AssistRadius, 0.45f, 1f);
            Assert.AreEqual(0.725f, mid, 1e-5f, "it rises evenly between");
            Assert.AreEqual(1f, StoatOmniHuntMath.AssistSpeedShare(0f, AssistRadius, 0.45f, 0f), 1e-6f, "let go: the whole speed");
        }

        [Test]
        public void TheAimHelp_SettlesTheReticleOntoThePrey_AndFollowsIt()
        {
            Vector2 prey = new(0.3f, 0.1f), r = prey - new Vector2(0.08f, 0f);
            Vector2 first = StoatOmniHuntMath.AssistPull(r, prey, 1f, 1f / 60f, 0.18f);
            Assert.Less((first - r).magnitude, 0.1f * 0.08f, "no jump on the first frame");
            for (int i = 0; i < 60; i++) r = StoatOmniHuntMath.AssistPull(r, prey, 1f, 1f / 60f, 0.18f);
            Assert.Less((r - prey).magnitude, 0.001f, "a second later it is on the prey");
            for (int i = 0; i < 60; i++)
            {
                prey += new Vector2(0.05f, 0f) / 60f;   // the prey drifts across the screen
                r = StoatOmniHuntMath.AssistPull(r, prey, 1f, 1f / 60f, 0.18f);
            }
            Assert.Less((r - prey).magnitude, 0.5f * 0.0667f, "and it stays inside the pick's cone as the prey moves");
            Assert.AreEqual(r, StoatOmniHuntMath.AssistPull(r, prey + Vector2.one, 0f, 1f / 60f, 0.18f), "let go: no pull");
        }

        [Test]
        public void APreysScreenPlace_IsWhereTheReticleWouldPointAtIt()
        {
            Quaternion look = Quaternion.Euler(20f, 40f, 0f);
            Vector3 eye = new(10f, 20f, 30f);
            Vector2 reticle = new(0.31f, -0.22f);
            Vector3 point = eye + StoatOmniHuntMath.ReticleDirection(reticle, look, TanHalf) * 800f;
            Assert.IsTrue(StoatOmniHuntMath.WorldToReticle(eye, look, TanHalf, point, out var back));
            Assert.AreEqual(reticle.x, back.x, 1e-4f);
            Assert.AreEqual(reticle.y, back.y, 1e-4f);
            Assert.IsFalse(StoatOmniHuntMath.WorldToReticle(eye, look, TanHalf, eye - look * Vector3.forward * 10f, out _),
                "behind the camera");
        }

        static bool Score(Vector3 eye, Vector3 aim, Vector3 hull, Vector3 prey, out float score) =>
            StoatLatchMath.Score(eye, aim, hull, prey, 0f, MaxRange, CosReticle, Weight, out score, out _, out _);
    }
}
