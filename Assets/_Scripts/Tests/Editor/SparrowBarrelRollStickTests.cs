#if UNITY_EDITOR
using System.IO;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Pins the Sparrow's barrel roll to the RIGHT stick as a vessel dynamic (Shombith, 2026-11-24):
    /// any direction rolls, holding keeps it spinning, no boost press arms it and no element scales it.
    /// Source and asset reads for the trigger, because it lives in Update on a live vessel; the spin itself
    /// is run frame by frame through BarrelRollController.StepSpin (Shombith, 2026-11-28: one continuous roll).
    /// <para>Lives under an Editor/ folder per CLAUDE.md.</para>
    /// </summary>
    public class SparrowBarrelRollStickTests
    {
        const string Controller = "Assets/_Scripts/Controller/Vessel/BarrelRollController.cs";
        const string SparrowPrefab = "Assets/_Prefabs/Spacevessels/Sparrow.prefab";
        const string MouseStrategy = "Assets/_Scripts/Controller/IO/SingleStickMouseInputStrategy.cs";

        static string Read(string path)
        {
            Assert.IsTrue(File.Exists(path), $"missing: {path}");
            return File.ReadAllText(path);
        }

        static string Code(string src)
        {
            // Drop comment lines so a doc sentence never satisfies or fails a code check.
            var sb = new System.Text.StringBuilder();
            foreach (var line in src.Split('\n'))
            {
                var t = line.TrimStart();
                if (t.StartsWith("//") || t.StartsWith("///")) continue;
                sb.AppendLine(line);
            }
            return sb.ToString();
        }

        [Test]
        public void TheRollReadsTheRightStick_NotTheLeft()
        {
            string code = Code(Read(Controller));
            StringAssert.Contains("RightNormalizedJoystickPosition", code);
            StringAssert.DoesNotContain("LeftNormalizedJoystickPosition", code,
                "the left stick steers the Sparrow; a hard turn must never roll it");
        }

        [Test]
        public void NoBoostPressArmsIt_AndNoElementScalesIt()
        {
            string code = Code(Read(Controller));
            StringAssert.DoesNotContain("IsBoosting", code, "the roll left the boost button");
            StringAssert.DoesNotContain("ElementalFloat", code, "a vessel dynamic: no element changes it");
            StringAssert.DoesNotContain("rollTimeScale", Read(SparrowPrefab));
        }

        [Test]
        public void TheTriggerIsOwnerGated()
        {
            StringAssert.Contains("IsLocalPilot", Code(Read(Controller)),
                "the right stick is replicated to every peer; only the local pilot may roll from it");
        }

        [Test]
        public void TheMousePilotGetsTheRightStickFromKeys()
        {
            string code = Code(Read(MouseStrategy));
            StringAssert.Contains("RightNormalizedJoystickPosition = rightKeys", code,
                "P ; L ' are the one-thumb hull's right stick on the mouse scheme");
        }

        // One roll a 0.6 s, as the Sparrow prefab authors it, at 60 fps.
        const float RollSeconds = 0.6f, Dt = 1f / 60f;
        static float Cruise => 1f / RollSeconds;
        static float Accel => Cruise / (RollSeconds * CosmicShore.Gameplay.BarrelRollController.SpinUpFraction);

        /// <summary>Holds the stick for <paramref name="heldFrames"/> frames, then lets go; returns the frames until
        /// it lands, the turns it landed on, and the slowest spin seen once it had spun up while held.</summary>
        static (int frames, float turns, float slowestHeld) Run(int heldFrames)
        {
            float turns = 0f, spin = 0f, stopAt = float.NaN, slowest = float.MaxValue;
            for (int f = 0; f < 5000; f++)
            {
                bool held = f < heldFrames;
                bool landed = CosmicShore.Gameplay.BarrelRollController.StepSpin(
                    ref turns, ref spin, ref stopAt, held, Cruise, Accel, Dt);
                if (held && f * Dt > RollSeconds) slowest = System.Math.Min(slowest, spin);
                if (landed) return (f + 1, turns, slowest);
            }
            Assert.Fail("the roll never landed");
            return default;
        }

        [Test]
        public void HoldingSpinsContinuously_NeverSlowingBetweenTurns()
        {
            // Three seconds held is five turns: the old roll came to rest at the end of every one.
            var r = Run(180);
            Assert.AreEqual(Cruise, r.slowestHeld, 1e-4f, "held, the spin stays at full speed through every turn");
        }

        [Test]
        public void ReleasingLandsOnAWholeTurn()
        {
            foreach (int held in new[] { 40, 75, 110, 180 })
            {
                var r = Run(held);
                Assert.AreEqual(System.Math.Round(r.turns), r.turns, 1e-5, $"held {held} frames: lands upright");
                Assert.Less(r.frames - held, 2 * RollSeconds / Dt, $"held {held} frames: lands within two rolls' time");
            }
        }

        [Test]
        public void AFlickStillMakesOneBriskRoll()
        {
            var r = Run(2);
            Assert.AreEqual(1f, r.turns, 1e-5f, "a flick rolls once");
            Assert.Less(r.frames * Dt, 1.5f * RollSeconds, "and briskly, never a crawl");
        }

        // ---- The phone roll: a held Barrel Roll card stands in for the right stick (Shombith, 2026-11-28).

        static UnityEngine.Vector2 Roll(UnityEngine.Vector2 right, UnityEngine.Vector2 left, bool card) =>
            CosmicShore.Gameplay.BarrelRollController.RollStick(right, left, card, 0.6f);

        [Test]
        public void HeldCardWithACentredThumbRollsRight()
        {
            var s = Roll(UnityEngine.Vector2.zero, new UnityEngine.Vector2(0.05f, 0.1f), true);
            Assert.AreEqual(UnityEngine.Vector2.right, s);
        }

        [Test]
        public void HeldCardRollsTheWayTheSteeringThumbPoints()
        {
            var s = Roll(UnityEngine.Vector2.zero, new UnityEngine.Vector2(-0.4f, 0.3f), true);
            Assert.Less(s.x, 0f, "a thumb pushed left rolls left");
            Assert.AreEqual(1f, s.magnitude, 1e-4f, "at full length, so any steer engages the roll");
        }

        [Test]
        public void WithoutTheCardTheSteeringThumbNeverRolls()
        {
            var s = Roll(UnityEngine.Vector2.zero, new UnityEngine.Vector2(1f, 0f), false);
            Assert.AreEqual(UnityEngine.Vector2.zero, s);
        }

        [Test]
        public void APushedRightStickWinsOverTheCard()
        {
            var right = new UnityEngine.Vector2(0f, -0.9f);
            Assert.AreEqual(right, Roll(right, new UnityEngine.Vector2(1f, 0f), true));
        }
    }
}
#endif
