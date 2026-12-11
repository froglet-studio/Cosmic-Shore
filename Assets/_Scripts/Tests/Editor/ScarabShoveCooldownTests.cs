using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Scarab's shove plate: its cooldown, 4.25 s at rest down to 2.125 s at level 10 (Garrett, 2026-11-11), reads
    /// TIME since canon finding:tempo-leaks (2026-12-11; a faster recharge is a rate), and CHARGE widens the plate
    /// instead (x1 -> x1.5, a strike). Before 2026-11-11 Charge was the petals the shove's debuff bit off (x1 -> x2.5),
    /// a dial in whole petals and too coarse to tune. Locks the shipped curves on Scarab.prefab, their floors, their
    /// elements, and that the bite is flat.
    /// </summary>
    public class ScarabShoveCooldownTests
    {
        const string ScarabPrefabPath = "Assets/_Prefabs/Spacevessels/Scarab.prefab";
        const string ShoveBitePath =
            "Assets/_SO_Assets/Effects/Vessel Explosion Effects/ScarabShoveDebuffByExplosionEffect.asset";

        static ScarabCavitationBlast ShippedBlast()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ScarabPrefabPath);
            Assert.IsNotNull(prefab, $"{ScarabPrefabPath} is missing");
            var blast = prefab.GetComponentInChildren<ScarabCavitationBlast>(true);
            Assert.IsNotNull(blast, "Scarab.prefab carries no ScarabCavitationBlast");
            return blast;
        }

        [Test]
        public void TheShoveWaits4Point25sAtRest_AndHalfThatAtTimeTen()
        {
            var blast = ShippedBlast();
            Assert.AreEqual(4.25f, blast.CooldownSecondsAtLevel(0f), 1e-4f, "Time 0");
            Assert.AreEqual(3.1875f, blast.CooldownSecondsAtLevel(0.5f), 1e-4f, "Time 5");
            Assert.AreEqual(2.125f, blast.CooldownSecondsAtLevel(1f), 1e-4f, "Time 10");
        }

        [Test]
        public void ADrainedTimeSlowsTheShove_AndTheFloorKeepsItFromFiringEveryFrame()
        {
            var blast = ShippedBlast();
            Assert.AreEqual(5.3125f, blast.CooldownSecondsAtLevel(-0.5f), 1e-4f, "Time -5");
            Assert.AreEqual(1.0625f, blast.CooldownSecondsAtLevel(1.5f), 1e-4f, "Time 15");
            Assert.AreEqual(1.0625f, blast.CooldownSecondsAtLevel(3f), 1e-4f,
                "past the band the floor (x0.25) holds the wait at a quarter of the resting one");
        }

        [Test]
        public void TheCooldownIsScaledByTime()
        {
            var element = new SerializedObject(ShippedBlast()).FindProperty("cooldownScale.element");
            Assert.IsNotNull(element, "ScarabCavitationBlast.cooldownScale was renamed");
            Assert.AreEqual((int)Element.Time, element.intValue,
                "a faster recharge is a rate, Time's verb (canon finding:tempo-leaks, 2026-12-11)");
        }

        [Test]
        public void ChargeWidensThePlate_HalfAgainAtChargeTen()
        {
            var blast = ShippedBlast();
            var element = new SerializedObject(blast).FindProperty("plateRadiusScale.element");
            Assert.IsNotNull(element, "ScarabCavitationBlast.plateRadiusScale was renamed");
            Assert.AreEqual((int)Element.Charge, element.intValue);
            Assert.AreEqual(1f, blast.PlateRadiusScaleAtLevel(0f), 1e-4f, "Charge 0");
            Assert.AreEqual(1.25f, blast.PlateRadiusScaleAtLevel(0.5f), 1e-4f, "Charge 5");
            Assert.AreEqual(1.5f, blast.PlateRadiusScaleAtLevel(1f), 1e-4f, "Charge 10");
            Assert.AreEqual(0.75f, blast.PlateRadiusScaleAtLevel(-0.5f), 1e-4f, "Charge -5");
        }

        [Test]
        public void TheShovesBiteNoLongerScalesWithCharge()
        {
            var bite = AssetDatabase.LoadAssetAtPath<VesselElementalDebuffByExplosionEffectSO>(ShoveBitePath);
            Assert.IsNotNull(bite, $"{ShoveBitePath} is missing");
            var atFullCharge = new SerializedObject(bite).FindProperty("magnitudeAtFullCharge");
            Assert.IsNotNull(atFullCharge, "VesselElementalDebuffByExplosionEffectSO.magnitudeAtFullCharge was renamed");
            Assert.AreEqual(1f, atFullCharge.floatValue, 1e-6f,
                "Charge moved from the shove's bite to its cooldown (2026-11-11): the bite must not scale with it");
        }
    }
}
