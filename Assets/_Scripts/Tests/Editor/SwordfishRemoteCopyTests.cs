using System.Reflection;
using CosmicShore.Gameplay;
using CosmicShore.Data;
using NUnit.Framework;
using UnityEditor;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What a machine that does not own a Swordfish shows for it (2026-12-01): the blade's reach and swing recovery
    /// follow the OWNER's published element level, a level below zero included, and never this machine's own copy.
    /// </summary>
    public class SwordfishRemoteCopyTests
    {
        const string SwipeConfig = "Assets/_SO_Assets/VesselActions/Swordfish/SwordfishShieldSwipeConfig.asset";

        [Test]
        public void APublishedPetalCount_IsTheLevel_WhateverTheBaseSays()
        {
            // The count includes temporary effects and the comeback bonus; the base does not.
            Assert.AreEqual(0.7f, ElementHandover.RemoteLevel(7, 0.4f), 1e-5f);
            Assert.AreEqual(1.5f, ElementHandover.RemoteLevel(15, 1.5f), 1e-5f);
            Assert.AreEqual(0.1f, ElementHandover.RemoteLevel(1, -0.2f), 1e-5f);
        }

        [Test]
        public void BelowZero_TheBaseSuppliesTheDeficitTheCountCannotHold()
        {
            Assert.AreEqual(-0.5f, ElementHandover.RemoteLevel(0, -0.5f), 1e-5f);
            Assert.AreEqual(-0.2f, ElementHandover.RemoteLevel(0, -0.2f), 1e-5f);
        }

        [Test]
        public void AtZeroPetals_APositiveBaseIsNotShownAsALevel()
        {
            Assert.AreEqual(0f, ElementHandover.RemoteLevel(0, 0f), 1e-5f);
            Assert.AreEqual(0f, ElementHandover.RemoteLevel(0, 0.6f), 1e-5f);
        }

        [Test]
        public void ARobbedOwnersSlowerSwing_ReachesTheRemoteCopy()
        {
            var swipe = AssetDatabase.LoadAssetAtPath<SwordfishShieldSwipeConfigSO>(SwipeConfig);
            Assert.IsNotNull(swipe);
            var rate = (ElementalFloat)typeof(SwordfishShieldSwipeConfigSO)
                .GetField("timeSwipeRateMultiplier", BindingFlags.Instance | BindingFlags.NonPublic).GetValue(swipe);

            float robbed = rate.EvaluateAtNormalizedLevel(ElementHandover.RemoteLevel(0, -0.5f));
            float rest = rate.EvaluateAtNormalizedLevel(ElementHandover.RemoteLevel(0, 0f));
            Assert.Less(robbed, rest, "a clamped count alone would show a robbed pilot at level 0");
        }

        [Test]
        public void OffAVessel_EvaluateAsOwner_IsEvaluateLive()
        {
            var f = ElementalFloat.Multiplier(1f, 2.5f, Element.Time, 0.5f);
            Assert.AreEqual(f.EvaluateLive(null), f.EvaluateAsOwner(null), 1e-5f);
        }
    }
}
