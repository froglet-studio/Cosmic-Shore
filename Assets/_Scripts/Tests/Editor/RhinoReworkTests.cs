using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Rhino's 2026-12-14 rework (rw-rhino-ubcxqh, R_VesselActions/RHINO_REWORK.md): the cone and the horn, the
    /// Energize wave and its Recharge caps, the gore with no speed floor, Braker Maker, and the shipped assets that carry
    /// each element's scaling and level-5 gate. A Stampede is still a window that opens and closes.
    /// </summary>
    public class RhinoReworkTests
    {
        const float Eps = 1e-4f;

        // ------------------------------------------------------------ prices and windows kept from the 2026-11-12 kit

        [Test]
        public void TheGoreBaseTakeIsTheStrikePrice()
        {
            float perElement = CombatHitDrain.PointsFor(CombatHitClass.Strike) / CombatHitDrain.PointsPerLevel
                               * CombatHitDrain.NormalizedPerLevel;
            Assert.AreEqual(0.08f, perElement, 1e-5f);
        }

        [Test]
        public void TheEnergizeWaveTakesTheDebuffPrice() =>
            Assert.AreEqual(0.12f, RhinoEnergizeMath.DebuffPerElement, 1e-5f);

        [Test]
        public void TheStampedeIsBoughtByPloughingAndCapped()
        {
            Assert.AreEqual(0f, RhinoStampedeByCrystalEffectSO.SecondsFor(0, 0.1f, 12f), 1e-5f);
            Assert.AreEqual(4f, RhinoStampedeByCrystalEffectSO.SecondsFor(40, 0.1f, 12f), 1e-4f);
            Assert.AreEqual(12f, RhinoStampedeByCrystalEffectSO.SecondsFor(500, 0.1f, 12f), 1e-4f);
        }

        [Test]
        public void ANullRhinoNeverStampedes()
        {
            RhinoStampede.Begin(null, 8f);
            Assert.IsFalse(RhinoStampede.IsActive(null));
        }

        // ------------------------------------------------------------ Space: the cone and the horn

        [Test]
        public void TheConeHasItsApexAtTheHornTipAndItsBaseRingBehind()
        {
            var v = RhinoConeGeometry.Vertices(7f, 12f, 6f, 8, Vector3.one);
            Assert.AreEqual(9, v.Length);
            Assert.AreEqual(new Vector3(0f, 0f, 6f), v[0], "apex on the horn tip");
            for (int i = 1; i < v.Length; i++)
            {
                Assert.AreEqual(-6f, v[i].z, Eps, "base 12 u behind the tip");
                Assert.AreEqual(7f, new Vector2(v[i].x, v[i].y).magnitude, Eps, "base radius");
            }
        }

        [Test]
        public void TheConeVerticesAreInLocalUnitsUnderAScaledParent()
        {
            var v = RhinoConeGeometry.Vertices(7f, 12f, 6f, 8, new Vector3(2f, 2f, 2f));
            Assert.AreEqual(3f, v[0].z, Eps);
            Assert.AreEqual(3.5f, new Vector2(v[1].x, v[1].y).magnitude, Eps);
        }

        [Test]
        public void TheConeMeshIsAFanAndACap()
        {
            var t = RhinoConeGeometry.Triangles(8);
            Assert.AreEqual(8 * 6 - 6, t.Length);
            foreach (int i in t) Assert.That(i, Is.InRange(0, 8));
        }

        [Test]
        public void TheHornTipTouchesOnlyWhatComesWithinItsReach()
        {
            Assert.IsTrue(RhinoConeGeometry.TouchesTip(Vector3.zero, 1.5f, new Vector3(0f, 0f, 3f), 2f));
            Assert.IsFalse(RhinoConeGeometry.TouchesTip(Vector3.zero, 1.5f, new Vector3(0f, 0f, 4f), 2f));
        }

        [Test]
        public void ThePlowThrowsStraightOutFromItsAxis_OnTheSideThePrismSat()
        {
            Vector3 fwd = Vector3.forward, right = Vector3.right;
            Assert.AreEqual(Vector3.up, RhinoConeGeometry.RadialOut(new Vector3(0f, 2f, -5f), fwd, right), "above the nose goes up");
            Assert.AreEqual(Vector3.left, RhinoConeGeometry.RadialOut(new Vector3(-3f, 0f, 1f), fwd, right));
            Assert.AreEqual(right, RhinoConeGeometry.RadialOut(new Vector3(0f, 0f, -4f), fwd, right), "dead on the axis: right");
        }

        [Test]
        public void SpaceScalesTheConeRadius_AndItsLengthStaysLow()
        {
            var radius = ElementalFloat.Multiplier(7f, 20f, Element.Space, 3.5f);
            Assert.AreEqual(Element.Space, radius.ScaledElement);
            Assert.AreEqual(7f, radius.EvaluateAtNormalizedLevel(0f), Eps);
            Assert.AreEqual(20f, radius.EvaluateAtNormalizedLevel(1f), Eps);
            Assert.AreEqual(3.5f, radius.EvaluateAtNormalizedLevel(-0.5f), Eps, "half its rest at the deficit floor");
        }

        // ------------------------------------------------------------ Charge: the horn gore and the wave

        [Test]
        public void TheGoreCountsOnlyAtTheHorn_AtAnySpeed()
        {
            Vector3 hull = Vector3.zero, fwd = Vector3.forward, tip = new(0f, 0f, 13f);
            Assert.IsTrue(RhinoHorn.Gores(hull, fwd, tip, new Vector3(0f, 0f, 20f), 20f), "ahead, at the horn");
            Assert.IsFalse(RhinoHorn.Gores(hull, fwd, tip, new Vector3(0f, 0f, -5f), 20f), "behind the hull");
            Assert.IsFalse(RhinoHorn.Gores(hull, fwd, tip, new Vector3(40f, 0f, 5f), 20f), "beside it, out of the horn's reach");
        }

        [Test]
        public void TheWaveFrontEasesOutToItsFullRadius()
        {
            Assert.AreEqual(0f, RhinoEnergizeMath.Front(0f, 0.15f, 12f), Eps);
            Assert.AreEqual(0f, RhinoEnergizeMath.Front(-0.1f, 0.15f, 12f), Eps, "a wave waiting its generation has no front");
            Assert.AreEqual(12f, RhinoEnergizeMath.Front(0.15f, 0.15f, 12f), Eps);
            Assert.AreEqual(12f, RhinoEnergizeMath.Front(1f, 0.15f, 12f), Eps);
            Assert.Greater(RhinoEnergizeMath.Front(0.075f, 0.15f, 12f), 6f, "eased out: past half way at half time");
        }

        [Test]
        public void RechargeStopsAtThePerWaveAndPerChainCaps()
        {
            Assert.IsTrue(RhinoEnergizeMath.MayBreak(0, 32, 0, 160));
            Assert.IsFalse(RhinoEnergizeMath.MayBreak(32, 32, 40, 160), "a full wave breaks no more");
            Assert.IsFalse(RhinoEnergizeMath.MayBreak(3, 32, 160, 160), "a full chain breaks no more");
        }

        // ------------------------------------------------------------ Mass: Braker Maker

        [Test]
        public void BrakerMakerGrowsThePrismWithTheBrake()
        {
            Assert.AreEqual(1f, BrakerMaker.Scale(3f, 0f), Eps, "holding speed lays the normal trail");
            Assert.AreEqual(3f, BrakerMaker.Scale(3f, 1f), Eps);
            Assert.AreEqual(1.25f, BrakerMaker.Scale(1.5f, 0.5f), Eps);
            Assert.AreEqual(1f, BrakerMaker.Scale(0.5f, 1f), Eps, "a growth under 1 never shrinks the trail");
        }

        // ------------------------------------------------------------ the shipped assets

        [Test]
        public void TheShippedWaveIsChargeAndRechargeIsItsLevelFive()
        {
            var config = AssetDatabase.LoadAssetAtPath<RhinoEnergizeConfigSO>(
                "Assets/_SO_Assets/VesselActions/Rhino/RhinoEnergizeConfig.asset");
            Assert.IsNotNull(config, "RhinoEnergizeConfig.asset is missing");
            Assert.AreEqual(Element.Charge, config.Radius.ScaledElement);
            Assert.AreEqual(12f, config.Radius.EvaluateAtNormalizedLevel(0f), Eps);
            Assert.AreEqual(40f, config.Radius.EvaluateAtNormalizedLevel(1f), Eps);
            Assert.AreEqual(5, config.MaxGenerations);
            Assert.AreEqual(Element.Charge, (Element)new SerializedObject(config).FindProperty("rechargeUpgradeElement").intValue);
            Assert.IsNotNull(config.Look, "the wave draws a ring");
        }

        [Test]
        public void TheShippedRushIsTimeAndInvulnerableIsItsLevelFive()
        {
            var rush = AssetDatabase.LoadAssetAtPath<RhinoRushActionSO>("Assets/_SO_Assets/VesselActions/Rhino/RhinoRushAction.asset");
            Assert.IsNotNull(rush);
            var so = new SerializedObject(rush);
            Assert.AreEqual(Element.Time, (Element)so.FindProperty("invulnerableUpgradeElement").intValue);
            Assert.AreEqual(1f, rush.InvulnerableTailSeconds, Eps, "the rush plus 1 s (Garrett, 2026-12-14)");
            Assert.IsFalse(so.FindProperty("ignoreOnGamepad").boolValue, "pad A rushes");
            var mouse = AssetDatabase.LoadAssetAtPath<RhinoRushActionSO>(
                "Assets/_SO_Assets/VesselActions/Rhino/RhinoRushMouseAction.asset");
            Assert.IsNotNull(mouse);
            Assert.IsTrue(new SerializedObject(mouse).FindProperty("ignoreOnGamepad").boolValue, "RT is the throttle, not a rush");
        }

        [Test]
        public void TheGoreHasNoSpeedFloorAndNoSteal()
        {
            var gore = AssetDatabase.LoadAssetAtPath<RhinoGoreBySkimmerEffectSO>(
                "Assets/_SO_Assets/Effects/Vessel Skimmer Effects/RhinoGoreBySkimmerEffect.asset");
            Assert.IsNotNull(gore);
            var so = new SerializedObject(gore);
            Assert.IsNull(so.FindProperty("goreSpeed"), "RhinoGoreSpeed retired");
            Assert.IsNull(so.FindProperty("stealUpgradeElement"), "Gore Steal retired (Charge 5 is Recharge)");
            Assert.Greater(so.FindProperty("hornReach").floatValue, 0f);
        }
    }
}
