using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The plant maker's species as Unity imports them: the table is whole, its order grows one connected plant, and what
    /// the game would lay keeps the crystal clear in every element. The crossing tests are offline
    /// (Tools/Build/author_limb_map_flora_assets.py).
    /// </summary>
    public class LimbMapFloraTests
    {
        static IEnumerable<string> PlantPaths() =>
            AssetDatabase.FindAssets("t:" + nameof(LimbMapPlantSO)).Select(AssetDatabase.GUIDToAssetPath);

        static IEnumerable<FloraConfigurationSO> Configs() =>
            AssetDatabase.FindAssets("t:" + nameof(FloraConfigurationSO), new[] { "Assets/_SO_Assets/Lifeforms" })
                .Select(AssetDatabase.GUIDToAssetPath)
                .Select(AssetDatabase.LoadAssetAtPath<FloraConfigurationSO>)
                .Where(c => c.FloraPrefab is LimbMapFlora);

        [Test]
        public void EveryTableGrowsOutwardFromItsCrystal()
        {
            Assert.IsNotEmpty(PlantPaths());
            foreach (string path in PlantPaths())
            {
                var plant = AssetDatabase.LoadAssetAtPath<LimbMapPlantSO>(path);
                Assert.Greater(plant.Count, 0, path);
                for (int i = 0; i < plant.Count; i++)
                {
                    Assert.Less(plant[i].Parent, i, $"{path}: site {i} grows before its parent");
                    Assert.Greater(plant[i].Size.z, 0f, $"{path}: site {i} has no length");
                    Assert.That(Quaternion.Dot(plant[i].Turn, plant[i].Turn), Is.EqualTo(1f).Within(1e-3f), $"{path}: site {i} turn");
                    Vector3 along = (plant[i].End - plant[i].Start).normalized;
                    Assert.Greater(Vector3.Dot(plant[i].Turn * Vector3.forward, along), 0.999f,
                        $"{path}: site {i} does not run along its limb");
                }
            }
        }

        [Test]
        public void EverySpeciesPreviewsWholeAndClearOfItsCrystal()
        {
            var configs = Configs().ToList();
            Assert.IsNotEmpty(configs);
            foreach (var config in configs)
            {
                var into = new List<SpawnPoint>();
                Assert.IsTrue(config.FloraPrefab.TryPreviewGrowth(5000, 1, into), config.name);
                Assert.AreEqual(config.Variant.MaxTotalSpawnedObjects, into.Count, config.name);

                // The prefab previews its Time plant; the element's own is that one scaled.
                float reach = ElementalArmour.PrismReach(config.Element);
                Vector3 scale = LimbMapFlora.SizeOf(config.Element);
                foreach (var p in into)
                {
                    Vector3 at = p.Position * LimbMapFlora.SpreadOf(config.Element);
                    Vector3 local = Quaternion.Inverse(p.Rotation) * -at;
                    Vector3 half = Vector3.Scale(p.Scale, scale) * reach;
                    var outside = new Vector3(Mathf.Max(0f, Mathf.Abs(local.x) - half.x),
                        Mathf.Max(0f, Mathf.Abs(local.y) - half.y), Mathf.Max(0f, Mathf.Abs(local.z) - half.z));
                    Assert.GreaterOrEqual(outside.magnitude, ElementalArmour.HeartClearance(config.Element) - 0.01f,
                        $"{config.name}: a prism crowds the crystal");
                }
            }
        }

        [Test]
        public void AReplicatedPlantStandsAsItsServersDoes()
        {
            var turn = Quaternion.Euler(12f, 250f, -40f);
            var go = new GameObject("replicated limb map plant");
            try
            {
                var flora = go.AddComponent<LimbMapFlora>();
                flora.SetPlantPositionOverride(new Vector3(5f, -6f, 7f), Vector3.right);
                flora.ApplyReplicatedPlanting(turn, offspring: false);
                flora.Plant();
                Assert.That(Quaternion.Angle(go.transform.rotation, turn), Is.LessThan(0.01f));
            }
            finally { Object.DestroyImmediate(go); }
        }

        [Test]
        public void APlantOnGroundGrowsAwayFromIt()
        {
            var go = new GameObject("limb map plant on a slope");
            try
            {
                var flora = go.AddComponent<LimbMapFlora>();
                var up = new Vector3(1f, 2f, -1f).normalized;
                flora.SetPlantPositionOverride(Vector3.one, up);
                flora.Plant();
                Assert.That(Vector3.Angle(go.transform.up, up), Is.LessThan(0.05f));
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
