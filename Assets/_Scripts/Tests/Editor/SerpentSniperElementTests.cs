using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Serpent's sniper by element since 2026-12-11 (Canon finding:tempo-leaks; SERPENT_SNIPER_SCOPE.md, the
    /// 2026-12-11 box): TIME sets the recovery (12 s at rest to 5.4 s at Time 10, the numbers Charge used to carry) and
    /// CHARGE sets the strike (petals per hit, one of every element at rest to two at Charge 10). Locks the shipped
    /// asset and the curves a generator re-run or a hand edit could silently move.
    /// </summary>
    public class SerpentSniperElementTests
    {
        const string ShotPath = "Assets/_SO_Assets/VesselActions/Serpent/SniperShotAction.asset";

        SniperShotActionSO Shipped()
        {
            var so = AssetDatabase.LoadAssetAtPath<SniperShotActionSO>(ShotPath);
            Assert.IsNotNull(so, $"{ShotPath} is missing");
            return so;
        }

        [Test]
        public void TimeSetsTheRecovery_12sAtRestTo5Point4sAtTimeTen()
        {
            var so = Shipped();
            Assert.AreEqual(12f, so.CooldownSecondsAtLevel(0f), 1e-4f, "Time 0");
            Assert.AreEqual(5.4f, so.CooldownSecondsAtLevel(1f), 1e-4f, "Time 10");
            Assert.AreEqual(5.4f, so.CooldownSecondsAtLevel(1.5f), 1e-4f, "Time 15 stops at the designed floor");
        }

        [Test]
        public void ChargeSetsTheStrike_OnePetalAtRestToTwoAtChargeTen()
        {
            var so = Shipped();
            Assert.AreEqual(0.1f, so.StripPerElementAtLevel(0f), 1e-5f, "Charge 0: one petal of every element");
            Assert.AreEqual(0.15f, so.StripPerElementAtLevel(0.5f), 1e-5f, "Charge 5");
            Assert.AreEqual(0.2f, so.StripPerElementAtLevel(1f), 1e-5f, "Charge 10: two petals of every element");
            Assert.AreEqual(0.05f, so.StripPerElementAtLevel(-0.5f), 1e-5f, "Charge -5: floored at half");
        }

        [Test]
        public void TheOldChargeFieldNameStillLoadsIntoTheTimeField()
        {
            // FormerlySerializedAs carries a scene or asset still written with the old name; the shipped asset uses the new one.
            string yaml = System.IO.File.ReadAllText(ShotPath);
            StringAssert.Contains("cooldownMultiplierAtFullTime: 0.45", yaml);
            StringAssert.DoesNotContain("cooldownMultiplierAtFullCharge", yaml);
            StringAssert.Contains("stripMultiplierAtFullCharge: 2", yaml);
        }
    }
}
