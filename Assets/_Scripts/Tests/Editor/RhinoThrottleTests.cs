using CosmicShore.Gameplay;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Rhino's set-and-hold throttle and Rush arithmetic (rw-rhino-ubcxqh, R_VesselActions/RHINO_REWORK.md sections 2
    /// and 3), and the prefab that flies it: the reworked transformer, Rush on pad A / Space / the left mouse button, the
    /// throttle-down hold on the Mass card's input, and no Momentum ward.
    /// </summary>
    public class RhinoThrottleTests
    {
        const float Eps = 1e-4f;
        const string Prefab = "Assets/_Prefabs/Spacevessels/Rhino.prefab";

        [Test]
        public void AFullPullMovesTheThrottleAtItsRate_AndAHalfPullHalfAsFast()
        {
            Assert.AreEqual(0.58f, RhinoThrottleMath.Hold(0.5f, 1f, 0.8f, 0.1f), Eps);
            Assert.AreEqual(0.54f, RhinoThrottleMath.Hold(0.5f, 0.5f, 0.8f, 0.1f), Eps);
            Assert.AreEqual(0.42f, RhinoThrottleMath.Hold(0.5f, -1f, 0.8f, 0.1f), Eps);
        }

        [Test]
        public void AnAIThatSetsNoThrottleIsNotRead_AndASetOneNeverReadsAsUnset()
        {
            Assert.IsFalse(RhinoThrottleMath.AIHasSet(RhinoThrottleMath.AIThrottleUnset), "the channel at rest: flat out");
            Assert.IsTrue(RhinoThrottleMath.AIHasSet(RhinoThrottleMath.AISet(0f)), "a set stop is still a set throttle");
            Assert.AreEqual(RhinoThrottleMath.AIThrottleFloor, RhinoThrottleMath.AISet(0f), Eps);
            Assert.AreEqual(0.2f, RhinoThrottleMath.AISet(0.2f), Eps);
            Assert.AreEqual(1f, RhinoThrottleMath.AISet(3f), Eps);
        }

        [Test]
        public void TheThrottleStaysBetweenEmptyAndFull()
        {
            Assert.AreEqual(1f, RhinoThrottleMath.Hold(0.99f, 1f, 0.8f, 1f), Eps);
            Assert.AreEqual(0f, RhinoThrottleMath.Hold(0.01f, -1f, 0.8f, 1f), Eps);
        }

        [Test]
        public void RushKicksTheFloorAtLowSpeedAndAShareAtHighSpeed()
        {
            Assert.AreEqual(150f, RhinoThrottleMath.RushKick(100f, 150f, 0.35f), Eps);
            Assert.AreEqual(490f, RhinoThrottleMath.RushKick(1400f, 150f, 0.35f), Eps);
        }

        [Test]
        public void RushIsEasedOutAndEndsAtNothing()
        {
            Assert.AreEqual(300f, RhinoThrottleMath.RushBoost(300f, 0f, 0.4f), Eps, "full at the start");
            Assert.AreEqual(0f, RhinoThrottleMath.RushBoost(300f, 0.4f, 0.4f), Eps, "nothing at the end");
            Assert.AreEqual(0f, RhinoThrottleMath.RushBoost(300f, -1f, 0.4f), Eps, "nothing when no rush runs");
            float mid = RhinoThrottleMath.RushBoost(300f, 0.2f, 0.4f);
            Assert.That(mid, Is.InRange(1f, 299f));
        }

        [Test]
        public void TheBarMapsItsFootToEmptyAndItsTopToFull()
        {
            Assert.AreEqual(0f, RhinoThrottleBarMath.TargetAt(-120f, -120f, 240f), Eps);
            Assert.AreEqual(1f, RhinoThrottleBarMath.TargetAt(120f, -120f, 240f), Eps);
            Assert.AreEqual(0.5f, RhinoThrottleBarMath.TargetAt(0f, -120f, 240f), Eps);
            Assert.AreEqual(1f, RhinoThrottleBarMath.TargetAt(500f, -120f, 240f), Eps, "a drag past the top is full");
        }

        [Test]
        public void ThePrefabFliesTheRhinoTransformer_WithNoMomentumWard()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab);
            Assert.IsNotNull(prefab);
            var rhino = prefab.GetComponentInChildren<RhinoVesselTransformer>(true);
            Assert.IsNotNull(rhino, "the Rhino flies RhinoVesselTransformer");
            Assert.AreEqual(1400f, rhino.TopSpeed, Eps, "the freight train's top speed");
            Assert.IsNull(prefab.GetComponentInChildren<VesselElementalImmunity>(true), "the Momentum ward is dropped");
            Assert.IsNull(prefab.GetComponentInChildren<RampBoostActionExecutor>(true), "the ramp is the hull now");
            Assert.IsNotNull(prefab.GetComponentInChildren<RhinoRushExecutor>(true));
            Assert.IsNotNull(prefab.GetComponentInChildren<RhinoEnergizeExecutor>(true));
            Assert.IsNotNull(prefab.GetComponentInChildren<RhinoPloughCone>(true));
        }

        [Test]
        public void RushAndTheThrottleHoldAreBound()
        {
            string yaml = System.IO.File.ReadAllText(Prefab);
            string Guid(string asset) => AssetDatabase.AssetPathToGUID("Assets/_SO_Assets/VesselActions/Rhino/" + asset + ".asset");
            StringAssert.Contains("  - InputEvent: 6\n    ShipActions:\n    - {fileID: 11400000, guid: " + Guid("RhinoRushAction"), yaml,
                "pad A / Space rush");
            StringAssert.Contains("  - InputEvent: 1\n    ShipActions:\n    - {fileID: 11400000, guid: " + Guid("RhinoRushMouseAction"), yaml,
                "the left mouse button rushes");
            StringAssert.Contains("  - InputEvent: 2\n    ShipActions:\n    - {fileID: 11400000, guid: " + Guid("RhinoThrottleDownAction"), yaml,
                "the Mass card's input lowers the throttle");
        }
    }
}
