using System.IO;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's three chase distances (Yash, 2026-12-12; <c>Docs/Stoat/CONTROLS_PLAN.md</c> decision 18): the default chase,
    /// pulled back by how far a turn goes, pushed in (mostly a wider view) on the straight slingshot, every change eased.
    /// </summary>
    public class StoatChaseCameraTests
    {
        const string ConfigPath = "Assets/_SO_Assets/VesselActions/Stoat/StoatChaseCameraConfig.asset";

        static StoatChaseCameraConfigSO Config()
        {
            var config = AssetDatabase.LoadAssetAtPath<StoatChaseCameraConfigSO>(ConfigPath);
            Assert.IsNotNull(config, ConfigPath);
            return config;
        }

        static float TurnScale(StoatChaseCameraConfigSO c, float degrees) =>
            StoatChaseCamera.DistanceScale(StoatChaseCamera.TurnPull01(degrees, c.TurnDeadZoneDegrees, c.TurnFullDegrees, c.TurnCurve), 0f, c);

        [Test]
        public void ATurn_PullsBackByHowFarItGoes_ASmallCorrectionBarelyMovesIt()
        {
            var c = Config();
            Assert.AreEqual(1f, TurnScale(c, 0f), 1e-6f, "flying straight: the default chase");
            Assert.AreEqual(1f, TurnScale(c, 5f), 1e-6f, "a correction inside the dead zone moves nothing");
            Assert.AreEqual(1.139f, TurnScale(c, 30f), 0.005f, "a 30 degree turn: about 14% back");
            Assert.AreEqual(1.520f, TurnScale(c, 90f), 0.005f, "a 90 degree swing: about half again as far back");
            Assert.AreEqual(1.9f, TurnScale(c, 150f), 1e-5f, "a 150 degree swing opens all the way");
            Assert.AreEqual(1.9f, TurnScale(c, 270f), 1e-5f, "and no further");
            float last = 0f;
            for (float d = 0f; d <= 180f; d += 5f)
            {
                float here = TurnScale(c, d);
                Assert.GreaterOrEqual(here, last, "a bigger turn never pulls back less");
                last = here;
            }
        }

        [Test]
        public void TheSwingsPlan_CountsBeforeTheHullHasTurned()
        {
            // The camera reads the swing's PLANNED turn, so it opens as the swing starts, not once the hull is already round.
            Assert.AreEqual(180f, StoatChaseCamera.FramedTurnDegrees(180f, 0f, 0.5f), 1e-6f);
            // Any other turn counts as its rate times the look-ahead: a 60 degree a second stick turn is a 30 degree turn.
            Assert.AreEqual(30f, StoatChaseCamera.FramedTurnDegrees(0f, 60f, 0.5f), 1e-5f);
            Assert.AreEqual(87f, StoatChaseCamera.FramedTurnDegrees(40f, 174f, 0.5f), 1e-4f, "the larger of the two");
        }

        [Test]
        public void TheStraightSlingshot_WidensTheView_WithASmallPullIn()
        {
            var c = Config();
            Assert.AreEqual(20f, StoatChaseCamera.FieldOfViewAdd(1f, c), 1e-6f);
            Assert.AreEqual(10f, StoatChaseCamera.FieldOfViewAdd(0.5f, c), 1e-6f);
            Assert.AreEqual(0f, StoatChaseCamera.FieldOfViewAdd(0f, c), 1e-6f);
            Assert.AreEqual(0.82f, StoatChaseCamera.DistanceScale(0f, 1f, c), 1e-6f, "the pull-in: 18%");
            Assert.AreEqual(1.9f * 0.82f, StoatChaseCamera.DistanceScale(1f, 1f, c), 1e-5f, "a half-straight swing has both");
        }

        [Test]
        public void EveryChange_IsEased_AndComingBackIsSlower()
        {
            var c = Config();
            const float dt = 1f / 60f;
            float open = 0f, settle = 1f;
            for (float t = 0f; t < c.OpenSeconds - 1e-4f; t += dt) open = StoatChaseCamera.Ease(open, 1f, dt, c.OpenSeconds, c.SettleSeconds);
            for (float t = 0f; t < c.OpenSeconds - 1e-4f; t += dt) settle = StoatChaseCamera.Ease(settle, 0f, dt, c.OpenSeconds, c.SettleSeconds);
            Assert.AreEqual(0.95f, open, 0.01f, "95% of the way out in openSeconds");
            Assert.Greater(settle, 0.2f, "coming back is slower: still well short of the default after openSeconds");
            Assert.Less(StoatChaseCamera.Ease(0f, 1f, dt, c.OpenSeconds, c.SettleSeconds), 0.2f, "one frame never snaps: under a fifth of the way");
            // Frame-rate independent: 30 fps and 120 fps land in the same place.
            float a = 0f, b = 0f;
            for (int i = 0; i < 12; i++) a = StoatChaseCamera.Ease(a, 1f, 1f / 30f, c.OpenSeconds, c.SettleSeconds);
            for (int i = 0; i < 48; i++) b = StoatChaseCamera.Ease(b, 1f, 1f / 120f, c.OpenSeconds, c.SettleSeconds);
            Assert.AreEqual(a, b, 1e-4f);
            Assert.Less(c.OpenSeconds, c.SettleSeconds);
        }

        [Test]
        public void TheLookout_Wins_TheWideningFadesUnderASpectateView()
        {
            Assert.AreEqual(72f, CustomCameraController.VesselFieldOfView(60f, 12f, 0f), 1e-5f);
            Assert.AreEqual(60f, CustomCameraController.VesselFieldOfView(60f, 12f, 1f), 1e-5f, "the Lookout's view: the player's own field of view");
            Assert.AreEqual(66f, CustomCameraController.VesselFieldOfView(60f, 12f, 0.5f), 1e-4f);
            Assert.AreEqual(60f, CustomCameraController.VesselFieldOfView(60f, 0f, 0f), 1e-6f, "every other vessel: unchanged");
        }

        [Test]
        public void OnlyTheStoat_IsWired()
        {
            string meta = File.ReadAllText(ConfigPath + ".meta");
            string guid = meta.Substring(meta.IndexOf("guid: ") + 6, 32);
            StringAssert.Contains("  chaseCamera: {fileID: 11400000, guid: " + guid + ", type: 2}\n",
                File.ReadAllText("Assets/_Prefabs/Spacevessels/Stoat.prefab").Replace("\r\n", "\n"));
            // The shared camera settings and prefabs are untouched: the hook is two point-of-use values on the controller.
            StringAssert.DoesNotContain("chaseCamera", File.ReadAllText("Assets/_Scripts/Controller/Camera/CameraSettingsSO.cs"));
        }
    }
}
