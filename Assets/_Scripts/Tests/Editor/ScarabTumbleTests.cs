using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Scarab's Tumble (SCARAB.md §3.12) flies what the Vessel Studio's page flies: the goldens come from the page's
    /// own step (<see cref="ScarabTumbleGoldens"/>). Also run without Unity by
    /// <c>Tools/Build/scarab_tumble_harness/run.sh</c>.
    /// </summary>
    public class ScarabTumbleTests
    {
        const float Dt = ScarabTumble.StepSeconds;

        // scarab-sim.js SHIPPED; ScarabTumbleConfigTests holds the asset to the same numbers.
        static ScarabTumbleTuning Shipped() => new()
        {
            RollTime = 0.5f, Push = 60f, Glide = 35f, CoastDrag = 120f, Links = 5, LinkGain = 0.06f, Early = 0.14f,
            Late = 0.1f, Tighten = 0.5f, ChainHold = 0.6f, HeldRolls = 4, Brake = 90f, Store = 0.8f, WindCap = 150f,
            WindFade = 1.4f, BackNose = 7f, Reverse = 108f, Flip = true, FlipKeep = 0.7f, BallPower = 1.3f,
            LaunchTime = 0.15f, OverDrag = 60f, HardMax = 290f, FlipTime = 0.55f, FlipPress = 0.12f, LinkKick = 1.25f,
            JukeClean = 0.3f,
        };

        /// <summary>A hull with nobody on the stick: it turns only when a half roll turns it.</summary>
        sealed class Rig
        {
            public readonly ScarabTumble Tumble = new() { K = Shipped() };
            public Vector3 Velocity, Nose = Vector3.forward;
            public float Seconds;
            public float Top = ScarabTumbleGoldens.TopSpeed;
            public Rig(ScarabFlightStyle style = ScarabFlightStyle.TumbleFull) => Tumble.SetStyle(style);
            public float Along => Vector3.Dot(Velocity, Nose);

            public void Fly(float rt, float lt, float dt = Dt)
            {
                float yaw = Tumble.Step(ref Velocity, Nose, Vector3.up, rt, lt, ScarabTumbleGoldens.AccelScale, Top, 1f, dt);
                if (yaw != 0f) Nose = Quaternion.AngleAxis(yaw, Vector3.up) * Nose;
                Seconds += dt;
            }

            public void Fly(float rt, float lt, float seconds, bool _)
            {
                for (float end = Seconds + seconds; Seconds < end - 1e-4f;) Fly(rt, lt);
            }
        }

        static void Pull(float[] pulls, double t, out float rt, out float lt)
        {
            rt = lt = 0f;
            for (int i = 0; i < pulls.Length; i += 4)
                if (t >= System.Math.Round(pulls[i], 4) - 1e-6 && t < System.Math.Round(pulls[i + 1], 4) - 1e-6)
                {
                    rt = Mathf.Max(rt, pulls[i + 2]);
                    lt = Mathf.Max(lt, pulls[i + 3]);
                }
        }

        [Test]
        public void FliesWhatTheStudioPageFlies()
        {
            foreach (var c in ScarabTumbleGoldens.All)
            {
                var rig = new Rig(c.Style);
                Vector3 first = rig.Nose;
                int steps = Mathf.RoundToInt(c.Seconds * 120f), row = 0;
                for (int i = 0; i < steps; i++)
                {
                    Pull(c.Pulls, i / 120.0, out float rt, out float lt);
                    rig.Fly(rt, lt);
                    if (i % ScarabTumbleGoldens.StepsPerRow != ScarabTumbleGoldens.StepsPerRow - 1) continue;
                    int at = row++ * ScarabTumbleGoldens.Columns;
                    string where = $"{c.Name} at {(i + 1) / 120f:F2} s";
                    Assert.AreEqual(c.Rows[at] * -Mathf.Rad2Deg, rig.Tumble.SpinDegrees, 0.2f, where + ": spin");
                    Assert.AreEqual(c.Rows[at + 1], Vector3.Dot(rig.Velocity, first), 0.05f, where + ": speed");
                    Assert.AreEqual(c.Rows[at + 2], rig.Tumble.Wind, 0.05f, where + ": wind");
                    Assert.AreEqual((int)c.Rows[at + 3], rig.Tumble.Chain, where + ": chain");
                    Assert.AreEqual((int)c.Rows[at + 4], rig.Tumble.RollCount, where + ": rolls");
                    Assert.AreEqual(c.Rows[at + 5] > 0.5f, rig.Tumble.Reversing, where + ": reversing");
                    Assert.AreEqual(c.Rows[at + 6], Vector3.Dot(rig.Nose, first), 0.002f, where + ": nose");
                }
                Assert.AreEqual(c.Rows.Length / ScarabTumbleGoldens.Columns, row, c.Name + ": rows");
            }
        }

        [Test]
        public void HoldingRT_ReachesTodaysTopSpeed_AndNoMore()
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, 2.2f, true);
            Assert.AreEqual(rig.Top, rig.Along, 1f, "held for 2.2 s");
            Assert.AreEqual(0, rig.Tumble.Chain, "holding never builds a chain");
        }

        [Test]
        public void ASlowFrameRate_RollsTheSameBeat()
        {
            foreach (float fps in new[] { 30f, 60f, 144f })
            {
                var rig = new Rig();
                while (rig.Seconds < 3f - 1e-3f)
                {
                    bool down = rig.Seconds < 2f;
                    rig.Fly(down ? 1f : 0f, 0f, 1f / fps);
                }
                var fine = new Rig();
                while (fine.Seconds < 3f - 1e-3f) fine.Fly(fine.Seconds < 2f ? 1f : 0f, 0f);
                Assert.AreEqual(fine.Along, rig.Along, 4f, $"speed at {fps} fps");
                Assert.AreEqual(fine.Tumble.RollCount, rig.Tumble.RollCount, $"rolls at {fps} fps");
            }
        }

        [Test]
        public void ACommittedJuke_CountsAsALanding()
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, 0.1f, true);
            rig.Fly(0f, 0f, 1.2f, true);      // landed long ago: a tap now is late
            rig.Tumble.NoteCommittedJuke();
            rig.Fly(1f, 0f);
            Assert.AreEqual(1, rig.Tumble.Chain);
        }

        [Test]
        public void ADangerPrism_BreaksTheChain()
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, 0.1f, true);
            rig.Fly(0f, 0f, 1.2f, true);
            rig.Tumble.NoteCommittedJuke();
            rig.Fly(1f, 0f);
            rig.Tumble.BreakChain();
            Assert.AreEqual(0, rig.Tumble.Chain);
            Assert.AreEqual(1f, rig.Tumble.TopSpeedScale, 1e-4f);
        }

        [Test]
        public void AFullWind_AsksForTheSnapDash_AndASmallOneDoesNot()
        {
            Assert.IsTrue(DashAfterBraking(2f, 1.2f), "a long brake from top speed fills the wind");
            Assert.IsFalse(DashAfterBraking(2f, 0.5f), "one back roll does not");
        }

        static bool DashAfterBraking(float run, float brake)
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, run, true);
            rig.Fly(0f, 1f, brake, true);
            bool asked = false;
            for (int i = 0; i < 30; i++) { rig.Fly(1f, 0f); asked |= rig.Tumble.FullWindLaunch; }
            return asked;
        }

        [Test]
        public void ALaunch_NeverPassesTheHardTop()
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, 2.5f, true);
            rig.Fly(0f, 1f, 0.6f, true);
            for (int i = 0; i < 240; i++) { rig.Fly(1f, 0f); Assert.LessOrEqual(rig.Velocity.magnitude, 290.01f); }
        }

        [Test]
        public void AReplica_TurnsTheHullLikeTheFlownOne()
        {
            foreach (var c in ScarabTumbleGoldens.All)
            {
                var flown = new Rig(c.Style);
                var replica = new ScarabTumble { K = Shipped() };
                replica.SetStyle(c.Style);
                for (int i = 0; i < Mathf.RoundToInt(c.Seconds * 60f); i++)
                {
                    Pull(c.Pulls, i / 60.0, out float rt, out float lt);
                    flown.Fly(rt, lt, 1f / 60f);
                    replica.Replay(rt, lt, 1f / 60f);
                    Assert.AreEqual(flown.Tumble.RollDirection, replica.RollDirection, c.Name + ": direction");
                    Assert.AreEqual(flown.Tumble.SpinDegrees, replica.SpinDegrees, 0.01f, c.Name + ": spin");
                }
            }
        }

        [Test]
        public void SwitchingTheStyleOff_LeavesNothingBehind()
        {
            var rig = new Rig();
            rig.Fly(1f, 0f, 0.8f, true);
            rig.Fly(0f, 1f, 0.3f, true);
            rig.Tumble.SetStyle(ScarabFlightStyle.UnityToday);
            Assert.AreEqual(0, rig.Tumble.RollDirection);
            Assert.AreEqual(0f, rig.Tumble.SpinDegrees, 1e-4f);
            Assert.AreEqual(0f, rig.Tumble.Wind, 1e-4f);
        }

        // ---- the ball ----

        [Test]
        public void ABackRoll_KicksTheBallOverAndBehind()
        {
            Vector3 v = ScarabTumble.OverheadKick(Vector3.forward, Vector3.up, 100f, 2.5f, 1.3f);
            Assert.Less(v.z, 0f, "behind the hull");
            Assert.Greater(v.y, 0f, "over its head");
            Assert.AreEqual(100f * 2.5f * 0.8f * 1.3f, v.magnitude, 0.1f);
        }

        [Test]
        public void AForwardRoll_SendsAnOffCentreBallNearerTheNose()
        {
            Vector3 n = new Vector3(0.6f, 0f, 0.8f), velocity = Vector3.forward * 150f, bounced = n * 200f;
            Vector3 v = ScarabTumble.PowerShot(bounced, n, velocity, Vector3.forward, 2.5f, 1.3f);
            Assert.Less(Vector3.Angle(v, Vector3.forward), Vector3.Angle(bounced, Vector3.forward) * 0.5f);
            Assert.Greater(v.magnitude, bounced.magnitude);
        }

        // ---- the autopilot ----

        /// <summary>Links earned over ten seconds of open space by a pilot of this level.</summary>
        static float AverageChain(float noseFollow)
        {
            float sum = 0f; int n = 0;
            for (uint seed = 1; seed <= 8; seed++)
            {
                var rig = new Rig();
                var pilot = new ScarabTumblePilot();
                pilot.Reset(seed * 7919u);
                while (rig.Seconds < 10f)
                {
                    pilot.Decide(rig.Tumble, 0f, rig.Velocity.magnitude, ScarabTumblePilot.LandingSpread(noseFollow), 1f / 60f,
                                 out float rt, out float lt);
                    rig.Fly(rt, lt, 1f / 60f);
                    if (rig.Seconds > 4f) { sum += rig.Tumble.Chain; n++; }
                }
            }
            return sum / n;
        }

        [Test]
        public void ABetterPilot_KeepsALongerChain()
        {
            float easy = AverageChain(3.5f), medium = AverageChain(5f), hard = AverageChain(8f);
            Assert.Greater(hard, medium, $"easy {easy:F2}, medium {medium:F2}, hard {hard:F2}");
            Assert.Greater(medium, easy, $"easy {easy:F2}, medium {medium:F2}, hard {hard:F2}");
            Assert.Greater(hard, 3f, "a Hard pilot flies a real chain");
        }

        [Test]
        public void TheAutopilot_BrakesForACorner_AndLetsGo()
        {
            var tumble = new ScarabTumble { K = Shipped() };
            var pilot = new ScarabTumblePilot();
            pilot.Reset(3);
            pilot.Decide(tumble, 80f, 200f, 0.03f, 1f / 60f, out float rt, out float lt);
            Assert.AreEqual(1f, lt, 1e-4f, "80 degrees off at 200 u/s: brake");
            Assert.AreEqual(0f, rt, 1e-4f);
            Assert.IsTrue(pilot.Braking);
            pilot.Decide(tumble, 80f, 60f, 0.03f, 1f / 60f, out rt, out lt);
            Assert.AreEqual(0f, lt, 1e-4f, "slow enough: go");
            pilot.Decide(tumble, 80f, 90f, 0.03f, 1f / 60f, out rt, out lt);
            Assert.AreEqual(0f, lt, 1e-4f, "a slow hull does not brake");
        }

        [Test]
        public void ACirclingAutopilot_SlowsDown()
        {
            var tumble = new ScarabTumble { K = Shipped() };
            var pilot = new ScarabTumblePilot();
            pilot.Reset(3);
            float rt = 0f, lt = 0f;
            for (int k = 0; k < 3; k++)
            {
                pilot.Decide(tumble, 150f, 60f, 0.03f, 0.5f, out rt, out lt);
                pilot.Decide(tumble, 20f, 60f, 0.03f, 0.5f, out rt, out lt);
            }
            pilot.Decide(tumble, 20f, 200f, 0.03f, 0.1f, out rt, out lt);
            Assert.AreEqual(0f, rt, 1e-4f, "past three swings behind the hull it coasts down");
            pilot.Decide(tumble, 20f, 100f, 0.03f, 0.1f, out rt, out lt);
            Assert.AreEqual(1f, rt, 1e-4f, "and flies on slowly");
        }

        [Test]
        public void TheLandingSpread_FollowsTheLevel()
        {
            Assert.AreEqual(0.13f, ScarabTumblePilot.LandingSpread(3.5f), 1e-4f);
            Assert.AreEqual(0.08f, ScarabTumblePilot.LandingSpread(5f), 1e-4f);
            Assert.AreEqual(0.03f, ScarabTumblePilot.LandingSpread(8f), 1e-4f);
            Assert.AreEqual(0.03f, ScarabTumblePilot.LandingSpread(20f), 1e-4f);
            Assert.AreEqual(0.08f, ScarabTumblePilot.LandingSpread(0f), 1e-4f);
        }
    }
}
