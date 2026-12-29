#if UNITY_EDITOR
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Missions cell rules (Garrett, 2026-12-01; <see cref="CellRuleSetSO"/>, applied by the voyage harbour):
    /// no Ark heals during a Frenzy, over every path; the fauna interval moves to 120 s with the amount per
    /// tick scaled to keep the rate, released over a window. Uses the Default thresholds: Frenzy 240000 / 224000.
    /// </summary>
    [TestFixture]
    public class MissionFrenzyRulesTests
    {
                [TearDown]
        public void TearDown() => Cell.SetModeRules(null);

        // ---- Healing ----

        [Test]
        public void NoArkHeals_DuringAFrenzy_OverEveryPath()
        {
            Assert.IsFalse(ArkReactor.MayHeal(CellPhase.Frenzy, null, true), "the fleet rule: its own held nucleus");
            Assert.IsFalse(ArkReactor.MayHeal(CellPhase.Frenzy, true, true), "a run's reading (the escort's held world)");
            Assert.IsFalse(ArkReactor.MayHeal(CellPhase.Frenzy, true, false), "a run's reading alone");
        }

        [Test]
        public void OutsideAFrenzy_HealingIsAsBefore()
        {
            Assert.IsTrue(ArkReactor.MayHeal(CellPhase.Restless, null, true), "the fleet rule heals in its own nucleus");
            Assert.IsFalse(ArkReactor.MayHeal(CellPhase.Calm, null, false), "nor outside it");
            Assert.IsTrue(ArkReactor.MayHeal(CellPhase.Calm, true, false), "a run's reading wins outside a Frenzy");
            Assert.IsFalse(ArkReactor.MayHeal(CellPhase.Restless, false, true), "a run's stricter reading still holds");
        }

        // ---- Fauna cadence ----

        [Test]
        public void TheAmountScales_SoTheSpawnRateHolds()
        {
            Assert.AreEqual(4f, CellRuleSetSO.KeepRateScale(120f, 30f), 1e-5f);
            Assert.AreEqual(8f, CellRuleSetSO.KeepRateScale(120f, 15f), 1e-5f);
            Assert.AreEqual(24f, CellRuleSetSO.KeepRateScale(120f, 5f), 1e-5f);
            Assert.AreEqual(72, CellRuleSetSO.ScaleAmount(9, 8f), "9 every 15 s is 72 every 120 s");
            Assert.AreEqual(0, CellRuleSetSO.ScaleAmount(0, 8f), "nothing scales to nothing");
            Assert.AreEqual(1, CellRuleSetSO.ScaleAmount(1, 0.2f), "a living species never rounds to zero");
        }

        [Test]
        public void TheRuleSet_ResolvesItsIntervalAndAmount()
        {
            var rules = ScriptableObject.CreateInstance<CellRuleSetSO>();
            try
            {
                Assert.AreEqual(120f, rules.ResolveSpawnPeriod(15f), 1e-5f);
                Assert.AreEqual(8f, rules.ResolveAmountScale(15f), 1e-5f, "0 authored = keep the rate");
            }
            finally { Object.DestroyImmediate(rules); }
        }

        [Test]
        public void AWave_IsReleasedAcrossItsWindow()
        {
            Assert.AreEqual(1, CellRuleSetSO.DueBy(40, 0f, 0.75f), "the first at once");
            Assert.AreEqual(20, CellRuleSetSO.DueBy(40, 0.375f, 0.75f), "about half by the middle");
            Assert.AreEqual(40, CellRuleSetSO.DueBy(40, 0.75f, 0.75f), "all by the end");
            Assert.AreEqual(40, CellRuleSetSO.DueBy(40, 0f, 0f), "no window: all at once (the per-frame batches still apply)");
            for (float t = 0f; t < 0.75f; t += 0.01f)
                Assert.LessOrEqual(CellRuleSetSO.DueBy(40, t, 0.75f), CellRuleSetSO.DueBy(40, t + 0.01f, 0.75f));
        }

        [Test]
        public void TheFrenzyPulse_StaysBetweenItsDepthAndFull()
        {
            for (float t = 0f; t < 2f; t += 0.05f)
            {
                float p = CellRuleSetSO.Pulse(t, 1.5f, 0.5f);
                Assert.GreaterOrEqual(p, 0.5f - 1e-5f);
                Assert.LessOrEqual(p, 1f + 1e-5f);
            }
            Assert.AreEqual(1f, CellRuleSetSO.Pulse(0.3f, 0f, 0.5f), "no pulse authored");
        }

        // ---- The shipped asset ----

        [Test]
        public void TheVoyageCarriesTheMissionRules()
        {
            var voyage = AssetDatabase.LoadAssetAtPath<VoyageToyDefinitionSO>("Assets/Resources/Voyages/Voyage.asset");
            Assert.IsNotNull(voyage, "the voyage settings asset");
            var rules = voyage.CellRules;
            Assert.IsNotNull(rules, "Voyage.asset's cellRules is MissionCellRules");
            Assert.AreEqual(120f, rules.FaunaSpawnIntervalSeconds, 1e-5f);
            Assert.AreEqual(0f, rules.FaunaAmountScale, 1e-5f, "0 = keep each world's spawn rate");
            Assert.IsTrue(rules.ShowControlAndFrenzy);
        }
    }
}
#endif
