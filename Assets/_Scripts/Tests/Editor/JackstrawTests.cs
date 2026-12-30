#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Jackstraw's strike target by intensity (JACKSTRAW.md): I1 keeps the scalar; from I2 every hull starts at Charge 5,
    /// whose Magnet draws the ball onto a rival, so the rungs above ask for more strikes. And the hunter's run-out ladder.
    /// </summary>
    [TestFixture]
    public class JackstrawTests
    {
        readonly List<Object> _owned = new();
        T Track<T>(T o) where T : Object { _owned.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _owned) if (o) Object.DestroyImmediate(o);
            _owned.Clear();
        }

        [Test]
        public void TheHunterLeavesTheThrottleAlone_UnlessItsSettingsSaySo()
        {
            var settings = Track(ScriptableObject.CreateInstance<JackstrawSettingsSO>());
            Assert.IsFalse(settings.aiGovernsThrottle, "Jackstraw and Riposte only steer; Bullrush's asset switches it on");
        }

        [Test]
        public void AGoverningHunterOpensTheThrottleOnlyOnALinedUpCharge()
        {
            var settings = Track(ScriptableObject.CreateInstance<JackstrawSettingsSO>());
            settings.aiTurnThrottle = 0.2f;
            settings.aiChargeThrottle = 1f;
            settings.aiChargeAlignDegrees = 15f;
            Assert.AreEqual(1f, settings.ThrottleFor(true, 5f), "charging, nose on the run point");
            Assert.AreEqual(0.2f, settings.ThrottleFor(true, 40f), "charging but still turning in");
            Assert.AreEqual(0.2f, settings.ThrottleFor(false, 0f), "running out, refuelling or no rival: slow");
        }

        [Test]
        public void StrikeTarget_IsReadPerIntensity_AndNeverFallsUpTheLadder()
        {
            var eco = Track(ScriptableObject.CreateInstance<EndConditionOverridesSO>());
            Assert.AreEqual(eco.GetJackstrawStrikeTarget(), eco.GetJackstrawStrikeTarget(1), "I1 is the scalar's number");
            for (int i = 2; i <= 4; i++)
                Assert.GreaterOrEqual(eco.GetJackstrawStrikeTarget(i), eco.GetJackstrawStrikeTarget(i - 1), $"I{i}");
            Assert.Greater(eco.GetJackstrawStrikeTarget(2), eco.GetJackstrawStrikeTarget(1),
                "the Magnet arrives at I2: the target must rise with it");
            Assert.AreEqual(eco.GetJackstrawStrikeTarget(4), eco.GetJackstrawStrikeTarget(9), "past the ladder: the top rung");
        }

        [Test]
        public void StrikeTarget_FallsBackToTheScalar_ForAnEmptyListOrAZeroRung()
        {
            var eco = Track(ScriptableObject.CreateInstance<EndConditionOverridesSO>());
            eco.jackstrawStrikeTarget = 4;
            eco.jackstrawStrikeTargetByIntensity = new List<int> { 0, 11 };
            Assert.AreEqual(4, eco.GetJackstrawStrikeTarget(1), "a 0 rung reads the scalar");
            Assert.AreEqual(11, eco.GetJackstrawStrikeTarget(2));
            eco.jackstrawStrikeTargetByIntensity = new List<int>();
            Assert.AreEqual(4, eco.GetJackstrawStrikeTarget(3), "an empty list reads the scalar");
            eco.jackstrawStrikeTarget = 0;
            Assert.AreEqual(EndConditionOverridesSO.DefaultJackstrawStrikeTarget, eco.GetJackstrawStrikeTarget(3));
        }

        [Test]
        public void Hunter_RunsOutFartherAtTheLowerLevels_SoABetterPilotMakesMorePasses()
        {
            var settings = Track(ScriptableObject.CreateInstance<JackstrawSettingsSO>());
            for (int level = 2; level <= 4; level++)
                Assert.Less(JackstrawSettingsSO.Rung(settings.aiRunOutDistance, level),
                            JackstrawSettingsSO.Rung(settings.aiRunOutDistance, level - 1), $"level {level}");
            Assert.Greater(JackstrawSettingsSO.Rung(settings.aiRunOutDistance, 4), settings.aiPassRange,
                "a run-out shorter than the pass range would end before it began");
            Assert.Less(JackstrawSettingsSO.Rung(settings.aiRunOutDistance, 1), settings.aiRunOutArenaRadius);
        }
    }
}
#endif
