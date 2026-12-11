#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Charge standard (Garrett, 2026-12-09): every Charge arcade game pays a small share for its wildlife, N kills
    /// for one hit on a pilot, and spawns a varied standard roster instead of its arena's own creatures. These pin the
    /// arithmetic (<see cref="ScoringRuleSO.PointsForCreatureKill"/>, <see cref="CombatHitScoring.CreditCreatureKill"/>)
    /// and the roster rule (<see cref="ChargeWildlifeSO.RosterFor"/>); the shipped table's own checks are
    /// <c>Tools/Build/author_charge_wildlife.py --check</c> and <c>--self-test</c>.
    /// </summary>
    [TestFixture]
    public class ChargeWildlifeStandardTests
    {
        const BindingFlags Field = BindingFlags.Instance | BindingFlags.NonPublic;

        readonly List<Object> _owned = new();
        T Track<T>(T o) where T : Object { _owned.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _owned) if (o) Object.DestroyImmediate(o);
            _owned.Clear();
        }

        JackstrawScoringRuleSO MakeRule(ScoringMetric metric, int perPayout, int payout)
        {
            var rule = Track(ScriptableObject.CreateInstance<JackstrawScoringRuleSO>());
            typeof(ScoringRuleSO).GetField("metric", Field).SetValue(rule, metric);
            typeof(ScoringRuleSO).GetField("creaturesPerPayout", Field).SetValue(rule, perPayout);
            typeof(ScoringRuleSO).GetField("creaturePayoutPoints", Field).SetValue(rule, payout);
            return rule;
        }

        [Test]
        public void EveryFifthKill_PaysOneHit_AndNothingBetween()
        {
            var rule = MakeRule(ScoringMetric.CombatPoints, 5, 3);
            var stats = new ScoringRuleFieldedDomainTests.FakeStats { Name = "A", Domain = Domains.Ruby };
            for (int kill = 1; kill <= 11; kill++)
            {
                stats.LifeformsKilled = kill;
                CombatHitScoring.CreditCreatureKill(stats, rule);
            }
            Assert.AreEqual(6, stats.CombatPoints, "kills 5 and 10 pay a 3-point hit each; 11 kills pay 6");
        }

        [Test]
        public void ARuleWithoutTheStandard_PaysNothing()
        {
            var off = MakeRule(ScoringMetric.CombatPoints, 0, 3);
            var otherMetric = MakeRule(ScoringMetric.Jousts, 5, 3);
            var stats = new ScoringRuleFieldedDomainTests.FakeStats { Name = "A", LifeformsKilled = 5 };
            CombatHitScoring.CreditCreatureKill(stats, off);
            CombatHitScoring.CreditCreatureKill(stats, otherMetric);
            CombatHitScoring.CreditCreatureKill(stats, null);
            Assert.AreEqual(0, stats.CombatPoints);
            Assert.IsFalse(off.PaysForCreatures);
            Assert.IsFalse(otherMetric.PaysForCreatures, "only a CombatPoints rule pays wildlife into CombatPoints");
        }

        [Test]
        public void RosterFor_ReplacesTheArena_KeepsAMechanic_LeavesOtherGamesAlone()
        {
            var tadpole = Track(ScriptableObject.CreateInstance<FaunaConfigurationSO>());
            var ray = Track(ScriptableObject.CreateInstance<FaunaConfigurationSO>());
            var plume = Track(ScriptableObject.CreateInstance<FaunaConfigurationSO>());
            var wildlife = Track(ScriptableObject.CreateInstance<ChargeWildlifeSO>());
            wildlife.Modes = new List<GameModes> { GameModes.Undertow, GameModes.Kelpwood };
            wildlife.KeepArenaFaunaModes = new List<GameModes> { GameModes.Kelpwood };
            wildlife.Species = new List<FaunaConfigurationSO> { ray, plume };
            var arena = new List<FaunaConfigurationSO> { tadpole };

            CollectionAssert.AreEqual(new[] { ray, plume }, wildlife.RosterFor(GameModes.Undertow, arena));
            CollectionAssert.AreEqual(new[] { tadpole, ray, plume }, wildlife.RosterFor(GameModes.Kelpwood, arena),
                "the arena's creatures come first so the herds keep their places in the sync index");
            Assert.AreSame(arena, wildlife.RosterFor(GameModes.Regatta, arena));
        }

        [Test]
        public void TheShippedRoster_IsVaried_AndLightOnQuadFish()
        {
            var wildlife = Resources.Load<ChargeWildlifeSO>(ChargeWildlifeSO.ResourcePath);
            Assert.IsNotNull(wildlife, "Assets/Resources/ChargeWildlife.asset is missing");
            Assert.IsTrue(wildlife.AppliesTo(GameModes.Undertow), "the Scarab's Charge game is the one Garrett named");
            int caps = 0, quad = 0;
            var kinds = new HashSet<GameObject>();
            foreach (var species in wildlife.Species)
            {
                Assert.IsNotNull(species, "a null species slot");
                Assert.IsNotNull(species.FaunaPrefab, $"{species.name} has no prefab");
                caps += species.MaxLivePopulation;
                if (species.FaunaPrefab.name.StartsWith("QuadFish")) quad += species.MaxLivePopulation;
                kinds.Add(species.FaunaPrefab.gameObject);
            }
            Assert.GreaterOrEqual(kinds.Count, 6, "Garrett asked for variety");
            Assert.LessOrEqual(caps, 30, "the wildlife must not crowd out the pilots");
            Assert.LessOrEqual(quad * 5, caps, "QuadFish toned way down");
        }
    }
}
#endif
