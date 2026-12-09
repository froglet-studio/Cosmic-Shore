using System.IO;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's placed hole (Yash, 2026-12-10, <c>Docs/Stoat/CONTROLS_PLAN.md</c>): the right stick moves a reticle at a
    /// RATE and it stays where it was left; RT places the hole there; the left stick alone flies. The pure arithmetic of
    /// the aim (<see cref="StoatSlingMath.AimStep"/>, <see cref="StoatSlingMath.AimOffset"/>,
    /// <see cref="StoatSlingMath.AiAim"/>) and the wiring read as text. The swing itself is unchanged by where its hole is
    /// laid: <c>StoatSlingTests</c> still covers it.
    /// </summary>
    [TestFixture]
    public class StoatAimTests
    {
        const string Exec = "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs";
        const float Ahead = 100f, SideMax = 60f, MinSide = 20f;

        static string Read(string path)
        {
            Assert.IsTrue(File.Exists(path), $"{path} is missing.");
            return File.ReadAllText(path).Replace("\r\n", "\n");
        }

        static Vector3 Offset(Vector2 aim, Vector2 side, float reach = 1f) =>
            StoatSlingMath.AimOffset(aim, side, Vector3.right, Vector3.up, Ahead, SideMax, MinSide, reach);

        // ------------------------------------------------------------------ the reticle moves at a rate and stays

        [Test]
        public void AimStep_TheStickMovesTheReticleAtARate_AndItStaysWhereItWasLeft()
        {
            var aim = new Vector2(0.3f, -0.2f);
            Assert.AreEqual(aim, StoatSlingMath.AimStep(aim, Vector2.zero, 0.15f, 1.6f, 0.02f), "a stick at rest: the reticle stays");
            Assert.AreEqual(aim, StoatSlingMath.AimStep(aim, new Vector2(0.1f, 0.1f), 0.15f, 1.6f, 0.02f), "inside the dead zone: it stays");
            // Full right for 0.25 s at 1.6 a second: 0.4 across.
            var moved = StoatSlingMath.AimStep(Vector2.zero, Vector2.right, 0.15f, 1.6f, 0.25f);
            Assert.AreEqual(0.4f, moved.x, 1e-5f);
            Assert.AreEqual(0f, moved.y, 1e-6f);
            // Half way past the dead zone moves at half the rate.
            var slow = StoatSlingMath.AimStep(Vector2.zero, new Vector2(0.575f, 0f), 0.15f, 1.6f, 0.25f);
            Assert.AreEqual(0.2f, slow.x, 1e-5f);
            // The same in any frame split: a rate, not a position.
            var split = Vector2.zero;
            for (int i = 0; i < 25; i++) split = StoatSlingMath.AimStep(split, Vector2.right, 0.15f, 1.6f, 0.01f);
            Assert.AreEqual(moved.x, split.x, 1e-4f);
        }

        [Test]
        public void AimStep_NeverLeavesTheUnitDisc()
        {
            var aim = Vector2.zero;
            for (int i = 0; i < 400; i++) aim = StoatSlingMath.AimStep(aim, new Vector2(1f, 1f), 0.15f, 1.6f, 0.02f);
            Assert.AreEqual(1f, aim.magnitude, 1e-4f, "a held diagonal stops on the rim");
            Assert.AreEqual(aim.x, aim.y, 1e-4f);
            Assert.LessOrEqual(StoatSlingMath.AimStep(new Vector2(3f, 0f), Vector2.zero, 0.15f, 1.6f, 0.02f).magnitude, 1f + 1e-5f);
        }

        // ------------------------------------------------------------------ where the hole would be laid

        [Test]
        public void AimOffset_AtRestIsTheLastSideAtTheLeast_FullRightIsTheMost()
        {
            var rest = Offset(Vector2.zero, Vector2.right);
            Assert.AreEqual(new Vector3(MinSide, 0f, Ahead), rest, "at rest: the lone hole's old place, 20 aside, 100 ahead");
            Assert.AreEqual(new Vector3(-MinSide, 0f, Ahead), Offset(Vector2.zero, Vector2.left), "the side it was last pushed to");
            Assert.AreEqual(new Vector3(SideMax, 0f, Ahead), Offset(Vector2.right, Vector2.left), "full right");
            Assert.AreEqual(new Vector3(0f, SideMax, Ahead), Offset(Vector2.up, Vector2.right), "full up: a hole above");
            // Past the rim is the rim.
            Assert.AreEqual(Offset(new Vector2(1f, 1f).normalized, Vector2.right), Offset(new Vector2(4f, 4f), Vector2.right));
        }

        [Test]
        public void AimOffset_IsNeverOnTheNose_ForAnyAim()
        {
            for (float x = -1f; x <= 1f; x += 0.125f)
            for (float y = -1f; y <= 1f; y += 0.125f)
            {
                var p = Offset(new Vector2(x, y), Vector2.right);
                float lateral = new Vector2(p.x, p.y).magnitude;
                Assert.GreaterOrEqual(lateral, MinSide - 1e-3f, $"aim ({x}, {y}) lays {lateral} from the nose line");
                Assert.LessOrEqual(lateral, SideMax + 1e-3f);
                Assert.AreEqual(Ahead, p.z, 1e-4f);
            }
            // A small push keeps its own direction: it is pushed out along itself, not snapped to the last side.
            var up = Offset(new Vector2(0f, 0.05f), Vector2.right);
            Assert.AreEqual(0f, up.x, 1e-4f);
            Assert.AreEqual(MinSide, up.y, 1e-4f);
        }

        [Test]
        public void AimOffset_ReadsTheCamerasFrame_UpOnTheStickIsUpOnTheScreen()
        {
            // The camera rolled 30 degrees about the nose: its right and up, in the hull's frame.
            float c = Mathf.Cos(30f * Mathf.Deg2Rad), s = Mathf.Sin(30f * Mathf.Deg2Rad);
            Vector3 camRight = new Vector3(c, s, 0f), camUp = new Vector3(-s, c, 0f);
            var p = StoatSlingMath.AimOffset(Vector2.up, Vector2.right, camRight, camUp, Ahead, SideMax, MinSide, 1f);
            Assert.AreEqual(camUp.x * SideMax, p.x, 1e-4f);
            Assert.AreEqual(camUp.y * SideMax, p.y, 1e-4f);
            Assert.AreEqual(Ahead, p.z, 1e-4f, "the plane's depth is the hull's nose");
            // At the centre the rest side is read in the same frame.
            var rest = StoatSlingMath.AimOffset(Vector2.zero, Vector2.right, camRight, camUp, Ahead, SideMax, MinSide, 1f);
            Assert.AreEqual(camRight.x * MinSide, rest.x, 1e-4f);
            Assert.AreEqual(camRight.y * MinSide, rest.y, 1e-4f);
        }

        [Test]
        public void AimOffset_SpaceScalesEveryDistance()
        {
            foreach (var aim in new[] { Vector2.zero, Vector2.right, new Vector2(-0.5f, 0.5f) })
            {
                var one = Offset(aim, Vector2.right);
                var big = Offset(aim, Vector2.right, 1.4f);
                Assert.AreEqual(one.x * 1.4f, big.x, 1e-3f);
                Assert.AreEqual(one.y * 1.4f, big.y, 1e-3f);
                Assert.AreEqual(one.z * 1.4f, big.z, 1e-3f);
            }
        }

        [Test]
        public void AimSide_KeepsTheLastPush_AndStartsOnTheRight()
        {
            Assert.AreEqual(Vector2.left, StoatSlingMath.AimSide(new Vector2(-0.4f, 0f), Vector2.right), "the aim's own direction");
            Assert.AreEqual(Vector2.up, StoatSlingMath.AimSide(Vector2.zero, Vector2.up), "back at the centre: the side it had");
            Assert.AreEqual(Vector2.right, StoatSlingMath.AimSide(Vector2.zero, Vector2.zero), "before any push: the right");
        }

        // ------------------------------------------------------------------ every peer lays the same hole

        [Test]
        public void TheOffsetTravels_TheSamePoseLaysTheSameWorldPoint()
        {
            // A hull at (10, 20, 30) yawed 90 degrees to the right (its nose along +x), the quaternion written by hand.
            float h = Mathf.Sqrt(0.5f);
            var rot = new Quaternion(0f, h, 0f, h);
            var pos = new Vector3(10f, 20f, 30f);
            var offset = Offset(new Vector2(0.5f, 0.25f), Vector2.right);
            var world = StoatSlingMath.AimWorld(pos, rot, offset);
            // Hull right (+x local) is world -z, hull forward (+z local) is world +x.
            Assert.AreEqual(pos.x + offset.z, world.x, 1e-3f);
            Assert.AreEqual(pos.y + offset.y, world.y, 1e-3f);
            Assert.AreEqual(pos.z - offset.x, world.z, 1e-3f);
            // Another peer, the same pose and the published offset: the same point.
            Assert.AreEqual(0f, Vector3.Distance(world, StoatSlingMath.AimWorld(pos, rot, offset)), 1e-6f);
            string exec = Read(Exec);
            StringAssert.Contains("var sent = handler.NetStoatDipoleSink.Value;", exec, "a peer that does not own the hull reads the published aim");
            StringAssert.Contains("var now = new Vector4(_aimLocal.x, _aimLocal.y, _aimLocal.z, _placesOnLift ? 1f : 0f);", exec,
                "the offset is in the hull's frame, with the touch place-on-lift flag");
        }

        // ------------------------------------------------------------------ the AI aims; it has no stick

        [Test]
        public void AiAim_IsOnTheTurnsSide_AndTighterForASharperTurn()
        {
            // The shipped rule, sharpDegrees 0: always the least, the place the trained rows flew (20 aside, 100 ahead).
            Assert.AreEqual(new Vector3(MinSide, 0f, Ahead), StoatSlingMath.AiAim(new Vector3(50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1f));
            Assert.AreEqual(new Vector3(-MinSide, 0f, Ahead), StoatSlingMath.AiAim(new Vector3(-50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1f));
            var above = StoatSlingMath.AiAim(new Vector3(0f, 80f, 10f), Ahead, SideMax, MinSide, 0f, 1f);
            Assert.AreEqual(0f, above.x, 1e-4f);
            Assert.AreEqual(MinSide, above.y, 1e-4f, "a target above gets a hole above");
            Assert.AreEqual(new Vector3(MinSide, 0f, Ahead), StoatSlingMath.AiAim(Vector3.forward * 90f, Ahead, SideMax, MinSide, 0f, 1f),
                "dead ahead takes the right");
            // With a sharp angle set: a gentle turn lays wide, a sharp one tight, never outside the plane.
            float gentle = StoatSlingMath.AiAim(new Vector3(Mathf.Tan(30f * Mathf.Deg2Rad), 0f, 1f), Ahead, SideMax, MinSide, 90f, 1f).x;
            float sharp = StoatSlingMath.AiAim(new Vector3(1f, 0f, -0.5f), Ahead, SideMax, MinSide, 90f, 1f).x;
            Assert.Greater(gentle, sharp);
            Assert.AreEqual(MinSide, sharp, 1e-3f, "at or past the sharp angle: the least");
            Assert.AreEqual(Mathf.Lerp(SideMax, MinSide, 30f / 90f), gentle, 1e-2f);
            // Space scales it like a person's.
            Assert.AreEqual(MinSide * 1.4f, StoatSlingMath.AiAim(new Vector3(50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1.4f).x, 1e-3f);
        }

        [Test]
        public void TheAutopilot_AimsThenTaps_ThroughTheReplicatedPath()
        {
            string exec = Read(Exec);
            StringAssert.Contains("_aimLocal = StoatSlingMath.AiAim(local, config.AimAhead, config.AimSideMax, config.AimMinSide,", exec);
            StringAssert.Contains("handler.PerformShipControllerActionsReplicated(ie);", exec, "the press goes the way a person's does");
            StringAssert.Contains("handler.StopShipControllerActionsReplicated(ie);", exec, "and so does the let-go");
            StringAssert.DoesNotContain("RightNormalizedJoystickPosition = ", exec, "the AI writes no stick: it sets the aim it publishes");
        }

        // ------------------------------------------------------------------ one trigger, one thumb

        [Test]
        public void OneTrigger_ThePressPlaces_TheLetGoFlingsOnlyASwingItCaught()
        {
            string exec = Read(Exec);
            StringAssert.Contains("public void BeginHold()", exec);
            StringAssert.Contains("public void Release()", exec);
            StringAssert.DoesNotContain("BeginHold(Side", exec, "the sling has one trigger: no side on the press");
            StringAssert.Contains("if (!_hold.OnLift) LaySwing(autopilot ? _hold.Peak : config.PlacedSqueeze);", exec,
                "a pad or a key places on the press; an AI's hole keeps its trained squeeze");
            StringAssert.Contains("LaySwing(Mathf.Max(config.PlacedSqueeze, ended.Peak));", exec, "a touch hold places on its lift");
            string action = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Data Containers/StoatSlingActionSO.cs");
            StringAssert.Contains("exec.BeginHold();", action);
            StringAssert.Contains("exec.Release();", action);
        }

        [Test]
        public void OneThumb_TheLeftStickFlies_OnTheStoatsOwnClock_AndTheRightStickNeverTurnsTheHull()
        {
            string transformer = Read("Assets/_Scripts/Controller/Vessel/StoatVesselTransformer.cs");
            StringAssert.Contains("class StoatVesselTransformer : VesselTransformer", transformer,
                "the vector flight model and the warp clock stay: not the scalar SingleStickVesselTransformer");
            StringAssert.Contains("IsSingleStickControls = true", transformer);
            StringAssert.DoesNotContain("RightNormalizedJoystickPosition", transformer, "the right stick aims; it steers nothing");
            StringAssert.Contains("FlightDeltaTime", transformer, "the stick's turn runs on the flight clock, as the base's does");
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("IsSingleStickControls", path, "the forecast reads the same one-thumb mix the transformer flies");
        }

        [Test]
        public void FlickTurn_ReadsTheLeftStickAlone()
        {
            // Aiming (the right stick alone) is no flick: the travel is 0 and the turn keeps its plain rate.
            float travel = StoatSlingMath.StickTravel(Vector2.zero, Vector2.zero, Vector2.zero, Vector2.zero, 0.02f);
            Assert.AreEqual(0f, travel, 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.AimGain(travel, 2f, 5f, false, 2f), 1e-5f);
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.DoesNotContain("StickTravel(input.LeftNormalizedJoystickPosition, input.RightNormalizedJoystickPosition", path,
                "the right stick is back in the flick");
        }

        [Test]
        public void TheMouse_AimsTheReticle_WhileTheKeysFly()
        {
            string status = Read("Assets/_Scripts/Controller/Vessel/IVesselStatus.cs");
            StringAssert.Contains("bool AimsWithRightStick", status);
            string input = Read("Assets/_Scripts/Controller/IO/InputController.cs");
            StringAssert.Contains("singleStickMouseStrategy.MouseAims = status != null && status.AimsWithRightStick;", input);
            string exec = Read(Exec);
            StringAssert.Contains("_status.AimsWithRightStick = true;", exec);
            StringAssert.Contains("if (_status != null) _status.AimsWithRightStick = false;", exec, "handed back when the hull is swapped");
        }

        [Test]
        public void Touch_TheRTDiscAimsWhileHeld_AndThereIsNoSecondSlingDisc()
        {
            string profiles = Read("Assets/Resources/TouchControlProfiles.asset");
            var stoat = System.Text.RegularExpressions.Regex.Match(profiles, @"  - vessel: 15\n(?:    .*\n)*").Value;
            Assert.IsNotEmpty(stoat, "the Stoat's touch profile");
            StringAssert.Contains("    - input: 1\n      behaviour: 0\n      aimsWhileHeld: 1\n", stoat, "hold the RT disc and drag to aim");
            Assert.AreEqual(1, System.Text.RegularExpressions.Regex.Matches(stoat, @"    - input: \d+\n").Count,
                "one sling disc: the left one went with the left trigger");
        }
    }
}
