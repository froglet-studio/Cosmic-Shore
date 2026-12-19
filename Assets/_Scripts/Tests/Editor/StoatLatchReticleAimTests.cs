using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The neck latch aims where the black hole reticle aims (Garrett via Yash, 2026-12-19;
    /// <see cref="StoatLatchMath.ReticleAxis"/>): with the right stick pushed, the fauna along the reticle's line is
    /// bitten, not the one straight ahead; with the stick at rest the pick is the middle of the screen, as before; and the
    /// same stick picks the same fauna, in the hull's own frame, after a 180 degree turn and a roll. The reticle's offset
    /// is built the way the swing builds it (<see cref="StoatSlingMath.AimPlaneAxes"/> in the Hull frame,
    /// <see cref="StoatSlingMath.AimOffset"/>) from the shipped numbers: 85 ahead, 35 out (22 degrees off the nose at full
    /// tilt), a 12 degree cone, 300 u, weight 4000.
    /// </summary>
    public class StoatLatchReticleAimTests
    {
        const float Range = 300f, Weight = 4000f, Ahead = 85f, SideMax = 35f, Distance = 200f;
        static readonly float CosCone = Mathf.Cos(12f * Mathf.Deg2Rad);

        /// <summary>The reticle's hull-frame offset for a stick, as the swing builds it for a person.</summary>
        static Vector3 AimLocal(Vector2 stick)
        {
            StoatSlingMath.AimPlaneAxes(StoatSlingMath.AimFrame.Hull, Quaternion.identity, false, Quaternion.identity,
                out var right, out var up);
            return StoatSlingMath.AimOffset(stick, right, up, Ahead, SideMax, 1f);
        }

        /// <summary>
        /// The chase camera behind and above the hull, looking along its nose; two fauna 200 u out, one on the nose line
        /// and one along the reticle's line for <paramref name="stick"/>. Returns which the latch picks: 0 the one ahead,
        /// 1 the one along the reticle, -1 neither.
        /// </summary>
        static int Pick(Quaternion hull, Vector2 stick, Vector2 reticleStick, float share = 1f, float cameraLagYaw = 0f)
        {
            var at = new Vector3(40f, -20f, 900f);
            var camera = at - hull * Vector3.forward * 30f + hull * Vector3.up * 8f;
            // A camera still easing behind the hull after a swing looks off the nose by cameraLagYaw.
            var view = hull * (Turn(Vector3.up, cameraLagYaw) * Vector3.forward);
            var aimLocal = AimLocal(stick);
            var axis = StoatLatchMath.ReticleAxis(camera, view, at + hull * aimLocal, Tilt(aimLocal), share);

            var ahead = at + hull * Vector3.forward * Distance;
            var alongReticle = at + hull * AimLocal(reticleStick).normalized * Distance;
            var candidates = new[] { ahead, alongReticle };
            int best = -1;
            float bestScore = float.PositiveInfinity;
            for (int i = 0; i < candidates.Length; i++)
            {
                if (!StoatLatchMath.Score(camera, axis, at, candidates[i], 0f, Range, CosCone, Weight, out float score, out _, out _))
                    continue;
                if (score < bestScore) { bestScore = score; best = i; }
            }
            return best;
        }

        /// <summary>How far the stick pushed the reticle off the nose line, 0..1, as the swing reports it.</summary>
        static float Tilt(Vector3 aimLocal) => Mathf.Clamp01(new Vector2(aimLocal.x, aimLocal.y).magnitude / SideMax);

        /// <summary>A hull pose, yaw then pitch then roll (Unity's Euler order), built in C# so the tests run outside the editor.</summary>
        static Quaternion Pose(float pitch, float yaw, float roll) =>
            Turn(Vector3.up, yaw) * Turn(Vector3.right, pitch) * Turn(Vector3.forward, roll);

        static Quaternion Turn(Vector3 axis, float degrees)
        {
            float h = degrees * Mathf.Deg2Rad * 0.5f, s = Mathf.Sin(h);
            return new Quaternion(axis.x * s, axis.y * s, axis.z * s, Mathf.Cos(h));
        }

        static readonly Vector2[] Pushes = { Vector2.left, Vector2.right, Vector2.up, Vector2.down };

        [Test]
        public void TheReticlePushedLeftRightUpOrDown_PicksTheFaunaAlongIt_NotTheOneAhead()
        {
            foreach (var push in Pushes)
                Assert.AreEqual(1, Pick(Quaternion.identity, push, push), $"stick {push}: the fauna along the reticle is bitten");
        }

        [Test]
        public void TheReticleAtRest_PicksTheFaunaAhead_AndLeavesTheAxisTheMiddleOfTheScreen()
        {
            foreach (var push in Pushes)
                Assert.AreEqual(0, Pick(Quaternion.identity, Vector2.zero, push), $"fauna off at {push}: the stick at rest bites ahead");

            var view = new Vector3(0.1f, -0.05f, 1f).normalized;
            var eye = new Vector3(5f, 2f, -30f);
            var reticle = new Vector3(35f, 0f, 85f);
            Assert.AreEqual(view, StoatLatchMath.ReticleAxis(eye, view, reticle, 0f, 1f), "at rest the axis is today's, exactly");
            Assert.AreEqual(view, StoatLatchMath.ReticleAxis(eye, view, reticle, 1f, 0f), "a zero share is today's axis too");
        }

        [Test]
        public void TheSameStick_PicksTheSameFauna_AfterAHalfTurnAndARoll()
        {
            var poses = new[]
            {
                ("half turn", Pose(0f, 180f, 0f)),
                ("roll 90", Pose(0f, 0f, 90f)),
                ("half turn, roll 135", Pose(0f, 180f, 135f)),
                ("pitched up 60, half turn, roll 45", Pose(-60f, 180f, 45f)),
            };
            foreach (var (name, hull) in poses)
            {
                foreach (var push in Pushes)
                {
                    Assert.AreEqual(1, Pick(hull, push, push), $"{name}, stick {push}: along the reticle");
                    Assert.AreEqual(0, Pick(hull, Vector2.zero, push), $"{name}, at rest: ahead");
                }
            }
        }

        [Test]
        public void ACameraStillTrailingASwing_StillBitesUnderTheReticle()
        {
            foreach (float lag in new[] { -15f, 15f })
                foreach (var push in Pushes)
                    Assert.AreEqual(1, Pick(Pose(0f, 180f, 45f), push, push, 1f, lag),
                        $"camera {lag} degrees off the nose, stick {push}: still the fauna along the reticle");
        }

        [Test]
        public void AtFullTilt_TheAxisIsTheLineFromTheEyeThroughTheReticle_AndHalfASharePartWay()
        {
            var hull = Pose(0f, 180f, 90f);
            var eye = new Vector3(3f, 9f, -12f);
            var view = hull * (Turn(Vector3.right, 10f) * Vector3.forward);
            var reticle = hull * AimLocal(Vector2.left) + new Vector3(3f, 1f, 0f);
            var line = (reticle - eye).normalized;
            var axis = StoatLatchMath.ReticleAxis(eye, view, reticle, 1f, 1f);
            Assert.Less(Vector3.Angle(axis, line), 0.01f, "full tilt: the axis passes through the reticle, wherever the view looked");

            var half = StoatLatchMath.ReticleAxis(eye, view, reticle, 1f, 0.5f);
            Assert.AreEqual(0.5f * Vector3.Angle(view, line), Vector3.Angle(half, view), 0.01f, "half the share turns half way");
            Assert.AreEqual(0.5f * Vector3.Angle(view, line), Vector3.Angle(half, line), 0.01f, "on the way to the reticle");
        }
    }
}
