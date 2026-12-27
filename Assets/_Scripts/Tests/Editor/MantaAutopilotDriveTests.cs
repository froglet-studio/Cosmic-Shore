using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Manta autopilot drive (<see cref="MantaAnalogTurnBoostExecutor.AutopilotTriggers"/>):
    /// an AIPilot has no triggers, so the executor derives both from the stick it last wrote.
    /// Two promises are under test. First, below the Yawstery band the drive is EXACTLY the
    /// band-only drive that shipped with Redline (both triggers at the boost intent, no net), so
    /// straights and ordinary corners fly as before. Second, a full yaw deflection is one trigger
    /// flat and the other released - the 82 u pivot the Redline course model assumes
    /// (<see cref="RedlineCourse.CornerRadiusAtBoost"/> at boost 0).
    /// </summary>
    [TestFixture]
    public class MantaAutopilotDriveTests
    {
        const float BoostBand = 0.35f;    // MantaAnalogTurnBoostExecutor.aiBoostStickBand default
        const float YawsteryBand = 0.75f;   // MantaAnalogTurnBoostExecutor.aiYawsteryStickBand default
        const float Eps = 1e-5f;

        /// <summary>The drive as it shipped before the pivot, verbatim: both triggers equal.</summary>
        static float BandOnlyIntent(float x, float y, float band)
        {
            if (band <= 0f) return 0f;
            float stick = Mathf.Max(Mathf.Abs(x), Mathf.Abs(y));
            if (stick <= band) return 1f;
            return Mathf.Clamp01(1f - (stick - band) / Mathf.Max(1e-4f, 1f - band));
        }

        static void Drive(float x, float y, float yawsteryBand, out float lt, out float rt) =>
            MantaAnalogTurnBoostExecutor.AutopilotTriggers(
                x, Mathf.Max(Mathf.Abs(x), Mathf.Abs(y)), BoostBand, yawsteryBand, out lt, out rt);

        [Test]
        public void InsideYawsteryBand_MatchesBandOnlyDrive()
        {
            for (int i = -75; i <= 75; i++)
            for (int j = -20; j <= 20; j++)
            {
                float x = i / 100f, y = j / 20f;
                Drive(x, y, YawsteryBand, out float lt, out float rt);
                float expected = BandOnlyIntent(x, y, BoostBand);
                Assert.AreEqual(expected, lt, Eps, $"lt at x={x} y={y}");
                Assert.AreEqual(expected, rt, Eps, $"rt at x={x} y={y}");
            }
        }

        [Test]
        public void Straight_IsFullSoarNoTurn()
        {
            Drive(0f, 0f, YawsteryBand, out float lt, out float rt);
            Assert.AreEqual(1f, lt, Eps);
            Assert.AreEqual(1f, rt, Eps);
        }

        [Test]
        public void PastYawsteryBand_BoostIsUnchanged_AndNetFollowsTheStick()
        {
            for (int i = -100; i <= 100; i++)
            for (int j = -10; j <= 10; j++)
            {
                float x = i / 100f, y = j / 10f;
                Drive(x, y, YawsteryBand, out float lt, out float rt);
                Assert.AreEqual(BandOnlyIntent(x, y, BoostBand), Mathf.Min(lt, rt), Eps,
                    $"the overlap (boost) moved at x={x} y={y}");
                Assert.That(lt, Is.InRange(0f, 1f));
                Assert.That(rt, Is.InRange(0f, 1f));

                float net = rt - lt;
                if (Mathf.Abs(x) <= YawsteryBand) Assert.AreEqual(0f, net, Eps, $"net inside band, x={x}");
                else if (x > 0f) Assert.That(net, Is.GreaterThan(0f), $"right stick, x={x}");
                else Assert.That(net, Is.LessThan(0f), $"left stick, x={x}");
            }
        }

        [Test]
        public void FullYaw_IsTheOneTriggerPivot()
        {
            Drive(1f, 0f, YawsteryBand, out float lt, out float rt);
            Assert.AreEqual(0f, lt, Eps);
            Assert.AreEqual(1f, rt, Eps);

            Drive(-1f, 0f, YawsteryBand, out lt, out rt);
            Assert.AreEqual(1f, lt, Eps);
            Assert.AreEqual(0f, rt, Eps);

            // The course model's "one trigger flat, the other at b": boost b = min, net = 1 - b.
            float boost = Mathf.Min(lt, rt);
            Assert.AreEqual(1f - boost, Mathf.Abs(rt - lt), Eps);
            Assert.AreEqual(82f, RedlineCourse.CornerRadiusAtBoost(boost), 1f);
        }

        [Test]
        public void PitchOnlyDeflection_NeverPivots()
        {
            Drive(0f, 1f, YawsteryBand, out float lt, out float rt);
            Assert.AreEqual(0f, lt, Eps);
            Assert.AreEqual(0f, rt, Eps);
        }

        [Test]
        public void NetIsContinuousAtTheBandEdge()
        {
            Drive(YawsteryBand + 1e-4f, 0f, YawsteryBand, out float lt, out float rt);
            Assert.AreEqual(0f, rt - lt, 1e-3f);
        }

        [Test]
        public void YawsteryBandOfOne_DisablesThePivot()
        {
            for (int i = -100; i <= 100; i++)
            {
                float x = i / 100f;
                Drive(x, 0f, 1f, out float lt, out float rt);
                Assert.AreEqual(BandOnlyIntent(x, 0f, BoostBand), lt, Eps, $"x={x}");
                Assert.AreEqual(lt, rt, Eps, $"x={x}");
            }
        }

        // ── Time's turn dial on the trigger turn (2026-12-27). Until then only the touch turn
        //    (YawsteryActionExecutor) read YawsteryActionSO.turnRateMultiplier, so on a pad, a keyboard
        //    or a mouse the Time card's "whips the flat turns round faster" did nothing.

        const string MantaPrefabPath = "Assets/_Prefabs/Spacevessels/Manta.prefab";
        const string YawsteryRightMetaPath = "Assets/_SO_Assets/VesselActions/Manta/YawsteryAction-Right.asset.meta";

        [Test]
        public void TriggerYaw_AtRest_IsTheAuthoredRate()
        {
            Assert.AreEqual(1f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(1f, 60f, 1f, 1f / 60f), Eps);
            Assert.AreEqual(-1f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(-1f, 60f, 1f, 1f / 60f), Eps);
            Assert.AreEqual(0f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(0f, 60f, 1.5f, 1f / 60f), Eps);
        }

        [Test]
        public void TriggerYaw_FollowsTheTimeDial_AndNeverReverses()
        {
            // x1.5 at Time 10: 60 -> 90 degrees a second, either way.
            Assert.AreEqual(1.5f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(1f, 60f, 1.5f, 1f / 60f), Eps);
            Assert.AreEqual(-0.75f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(-0.5f, 60f, 1.5f, 1f / 60f), Eps);
            // The floor on the asset (x0.5) is the slowest the dial reads; a broken negative read stops the turn, never flips it.
            Assert.AreEqual(0.5f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(1f, 60f, 0.5f, 1f / 60f), Eps);
            Assert.AreEqual(0f, MantaAnalogTurnBoostExecutor.TriggerYawDegrees(1f, 60f, -2f, 1f / 60f), Eps);
        }

        [Test]
        public void MantaPrefab_WiresTheTriggerTurnToTheYawsteryDial()
        {
            // Text read, so the check needs no component lookup: the executor's block names the Yawstery asset's guid.
            string meta = System.IO.File.ReadAllText(YawsteryRightMetaPath);
            var guid = System.Text.RegularExpressions.Regex.Match(meta, @"guid: ([0-9a-f]{32})").Groups[1].Value;
            Assert.IsNotEmpty(guid, "YawsteryAction-Right.asset.meta carries a guid");

            string yaml = System.IO.File.ReadAllText(MantaPrefabPath);
            StringAssert.Contains("yawsteryTuning: {fileID: 11400000, guid: " + guid + ", type: 2}", yaml,
                "Manta.prefab's MantaAnalogTurnBoostExecutor follows the Yawstery asset's Time turn dial; " +
                "unwired, Time stops speeding the flat turn on every device but touch.");
        }

        [Test]
        public void EveryTriggerDevice_ReachesTheTriggerTurn()
        {
            // The pad, the keyboard and both mouse schemes resolve their trigger presses against the gamepad
            // overrides, where the Manta binds only the analog turn-boost action: the per-frame executor is their
            // whole turn and Soar. Until 2026-12-27 it named the pad and the keyboard alone.
            string source = System.IO.File.ReadAllText(
                "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/MantaAnalogTurnBoostExecutor.cs");
            StringAssert.Contains("ActiveInputDevice == InputDeviceType.Touch) return;", source);
            StringAssert.DoesNotContain("device != InputDeviceType.Gamepad", source);
        }

        [Test]
        public void BoostBandOfZero_StillDisablesTheSoar()
        {
            MantaAnalogTurnBoostExecutor.AutopilotTriggers(0f, 0f, 0f, YawsteryBand, out float lt, out float rt);
            Assert.AreEqual(0f, lt, Eps);
            Assert.AreEqual(0f, rt, Eps);
        }
    }
}
