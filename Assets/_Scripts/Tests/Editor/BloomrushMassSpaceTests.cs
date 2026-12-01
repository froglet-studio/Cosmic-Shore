using System.Collections.Generic;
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
    /// Bloomrush is Brood Rush's rule in four reefs of its own (Docs/ArcadeRestructure/PLAN.md). Locks what would
    /// break it silently: a reef that never raises the wave event scores nobody, a missing nucleus leaves nothing to
    /// claim, and a shared profile that turned the scored clock on would change another mode's creatures.
    /// </summary>
    public class BloomrushMassSpaceTests
    {
        const string Cells = "Assets/_SO_Assets/Cell Configs/Bloomrush Cell/";

        static T Load<T>(string path) where T : Object
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            Assert.IsNotNull(asset, path);
            return asset;
        }

        [TestCase(1, 1)]
        [TestCase(2, 1)]
        [TestCase(3, 1)]
        [TestCase(4, 2)]
        public void EachReef_HasANucleus_AndAScored30SecondWave(int intensity, int species)
        {
            var config = Load<CellConfigDataSO>($"{Cells}Bloomrush Cell Config {intensity}.asset");
            Assert.IsTrue(config.NucleusPrefab, "nothing to claim without a nucleus");

            var profile = config.SpawnProfile;
            Assert.IsTrue(profile.ScoredWaveClock, "an IntensityWise cell raises no wave event without it");
            Assert.AreEqual(30f, profile.BaseFaunaSpawnTime, 1e-4f);
            Assert.AreEqual(30f, profile.InitialFaunaSpawnWaitTime, 1e-4f);
            Assert.AreEqual(0, profile.FaunaFoodFloor, "the score clock never waits for food");
            Assert.AreEqual(species, profile.SupportedFaunas.Count);
            foreach (var fauna in profile.SupportedFaunas)
                Assert.AreEqual(0, fauna.FeedsPerOffspring, $"{fauna.name}: every birth is a wave");
        }

        [Test]
        public void IntensityFour_HatchesAMassHunter_AndASpaceGrazer()
        {
            var faunas = Load<SpawnProfileSO>($"{Cells}Bloomrush Spawn Profile 4.asset").SupportedFaunas;
            var diets = new Dictionary<Element, FaunaDiet>();
            foreach (var fauna in faunas)
            {
                Assert.IsFalse(fauna.SpreadElements, $"{fauna.name} must stay one element");
                diets[fauna.Element] = fauna.FaunaPrefab.Diet;
            }
            Assert.AreEqual(FaunaDiet.Predator, diets[Element.Mass]);
            Assert.AreEqual(FaunaDiet.Herbivore, diets[Element.Space]);
        }

        [Test]
        public void OnlyBloomrushsProfiles_UseTheScoredWaveClock()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:SpawnProfileSO"))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                if (path.StartsWith(Cells)) continue;
                Assert.IsFalse(AssetDatabase.LoadAssetAtPath<SpawnProfileSO>(path).ScoredWaveClock, path);
            }
        }

        [Test]
        public void TheRuleIsBroodRushs_ScoredOnBroods()
        {
            var rule = Load<ScoringRuleSO>("Assets/_SO_Assets/Scoring Rules/BloomrushScoringRule.asset");
            Assert.IsInstanceOf<BroodRushScoringRuleSO>(rule);
            Assert.AreEqual(ScoringMetric.Goals, rule.Metric);
        }

        [Test]
        public void ATeamsFourCrystals_AreTwoMassAndTwoSpace()
        {
            int mass = 0, space = 0;
            for (int i = 0; i < 4; i++)
            {
                if (BloomrushTeamCrystals.ElementAt(i) == Element.Mass) mass++;
                if (BloomrushTeamCrystals.ElementAt(i) == Element.Space) space++;
            }
            Assert.AreEqual(2, mass);
            Assert.AreEqual(2, space);
        }

        [Test]
        public void AnAIsLayingPoint_IsAlwaysInsideItsRadius()
        {
            var rng = new System.Random(52);
            for (int i = 0; i < 500; i++)
                Assert.LessOrEqual(BloomrushPilots.PointInBall(rng, 137f).magnitude, 137f + 1e-2f);
        }
    }
}
