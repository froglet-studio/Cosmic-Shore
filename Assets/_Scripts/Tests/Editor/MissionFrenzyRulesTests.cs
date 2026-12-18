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
    /// a Frenzy trips when ANY one domain's volume reaches the trigger and ends below the exit threshold (the same
    /// buffer); no Ark heals during a Frenzy, over every path; the fauna interval moves to 120 s with the amount per
    /// tick scaled to keep the rate, released over a window. Uses the Default thresholds: Frenzy 240000 / 224000.
    /// </summary>
    [TestFixture]
    public class MissionFrenzyRulesTests
    {
        static CellPhaseThresholds T => CellPhaseThresholds.Default;

        [TearDown]
        public void TearDown() => Cell.SetModeRules(null);

        // Per-domain ladder probe: the whole cell is the three domains summed, the Frenzy rung the largest one.
        static CellPhase PerDomain(float jade, float ruby, float gold, CellPhase current) =>
            CellPhaseRules.Compute(jade + ruby + gold, Mathf.Max(jade, Mathf.Max(ruby, gold)), 0, current, T);

        // ---- Trigger ----

        [Test]
        public void OneDomainAtTheTrigger_StartsAFrenzy()
        {
            Assert.AreEqual(CellPhase.Frenzy, PerDomain(T.FrenzyEnterVolume, 0f, 0f, CellPhase.Calm));
            Assert.AreEqual(CellPhase.Frenzy, PerDomain(0f, T.FrenzyEnterVolume, 1000f, CellPhase.Restless));
        }

        [Test]
        public void TheWholeCellOverTheTrigger_WithNoDomainOverIt_IsNoFrenzy()
        {
            // Three domains each at 60% of the trigger: 180% summed, which the platform rule would call a Frenzy.
            float share = T.FrenzyEnterVolume * 0.6f;
            Assert.AreEqual(CellPhase.Restless, PerDomain(share, share, share, CellPhase.Calm));
            Assert.AreEqual(CellPhase.Frenzy, CellPhaseRules.Compute(share * 3f, 0, CellPhase.Calm, T),
                "the control: the platform (whole-cell) rule frenzies on the same mass");
        }

        [Test]
        public void TheControllingSquadsOwnVolume_CountsTowardTheTrigger()
        {
            // The measure is every domain's volume, the squad's own included: a squad alone over the line frenzies its cell.
            const Domains squad = Domains.Jade;
            float jade = squad == Domains.Jade ? T.FrenzyEnterVolume : 0f;
            Assert.AreEqual(CellPhase.Frenzy, PerDomain(jade, 0f, 0f, CellPhase.Restless));
        }

        [Test]
        public void JustBelowTheTrigger_IsNoFrenzy()
        {
            Assert.AreNotEqual(CellPhase.Frenzy, PerDomain(T.FrenzyEnterVolume - 1f, 0f, 0f, CellPhase.Restless));
        }

        // ---- Exit and its buffer ----

        [Test]
        public void TheExitThreshold_IsBelowTheTrigger()
        {
            Assert.Less(T.FrenzyExitVolume, T.FrenzyEnterVolume, "the buffer: a Frenzy ends below where it started");
        }

        [Test]
        public void InsideTheBuffer_TheFrenzyHolds()
        {
            float inBand = (T.FrenzyEnterVolume + T.FrenzyExitVolume) * 0.5f;
            Assert.AreEqual(CellPhase.Frenzy, PerDomain(inBand, 0f, 0f, CellPhase.Frenzy), "held: the squad has not reduced it enough");
            Assert.AreNotEqual(CellPhase.Frenzy, PerDomain(inBand, 0f, 0f, CellPhase.Restless), "not entered from below either");
        }

        [Test]
        public void BelowTheExit_TheFrenzyEnds()
        {
            Assert.AreEqual(CellPhase.Restless, PerDomain(T.FrenzyExitVolume - 1f, 1000f, 1000f, CellPhase.Frenzy));
        }

        [Test]
        public void ReducingTheFrenzyingDomain_EndsIt_EvenWhenTheVolumeMovesToAnother()
        {
            // A steal moves volume between domains: the frenzying domain drops under the exit, the thief stays under it.
            float before = T.FrenzyEnterVolume;
            float moved = before - T.FrenzyExitVolume + 1f;
            Assert.AreEqual(CellPhase.Restless, PerDomain(before - moved, moved, 0f, CellPhase.Frenzy));
        }

        [Test]
        public void TheWholeCellOverload_IsThePlatformRuleUnchanged()
        {
            foreach (var current in new[] { CellPhase.Calm, CellPhase.Restless, CellPhase.Frenzy })
            foreach (float v in new[] { 0f, T.RestlessEnterVolume, T.FrenzyExitVolume - 1f, T.FrenzyExitVolume, T.FrenzyEnterVolume })
                Assert.AreEqual(CellPhaseRules.Compute(v, 0, current, T), CellPhaseRules.Compute(v, v, 0, current, T),
                    $"{current} at {v}");
        }

        [Test]
        public void TheCountBackstop_StillForcesAFrenzy()
        {
            Assert.AreEqual(CellPhase.Frenzy, CellPhaseRules.Compute(0f, 0f, T.FrenzyEnter, CellPhase.Calm, T));
        }

        [Test]
        public void TheModeRules_DefaultToTheWholeCell()
        {
            Assert.IsFalse(Cell.FrenzyIsPerDomain, "no rule set: the platform rule");
            var rules = ScriptableObject.CreateInstance<CellRuleSetSO>();
            try
            {
                Cell.SetModeRules(rules);
                Assert.IsFalse(Cell.FrenzyIsPerDomain, "a rule set defaults to the whole cell: one Frenzy rule (2026-12-18)");
                using (var so = new SerializedObject(rules))
                {
                    so.FindProperty("frenzyMeasure").enumValueIndex = (int)CellFrenzyMeasure.LargestDomain;
                    so.ApplyModifiedPropertiesWithoutUndo();
                }
                Assert.IsTrue(Cell.FrenzyIsPerDomain, "the per-domain measure still works when a rule set asks for it");
                Cell.SetModeRules(null);
                Assert.IsFalse(Cell.FrenzyIsPerDomain);
            }
            finally { Object.DestroyImmediate(rules); }
        }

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
            Assert.AreEqual(CellFrenzyMeasure.WholeCell, rules.FrenzyMeasure, "one Frenzy rule for every cell (2026-12-18)");
            Assert.AreEqual(120f, rules.FaunaSpawnIntervalSeconds, 1e-5f);
            Assert.AreEqual(0f, rules.FaunaAmountScale, 1e-5f, "0 = keep each world's spawn rate");
            Assert.IsTrue(rules.ShowControlAndFrenzy);
        }
    }
}
#endif
