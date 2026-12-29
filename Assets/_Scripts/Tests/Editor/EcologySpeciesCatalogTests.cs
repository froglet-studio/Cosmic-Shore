using System.Collections.Generic;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The species catalog is the name a species carries across the wire (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.3), so an
    /// index must name ONE species, every config must have one, and a lookup must round-trip. The append-only rule
    /// itself (indices stable across regenerations) is held by <c>author_ecology_species_catalog.py --self-test</c>
    /// and its <c>--check</c> against the committed catalog; these tests hold what the RUNTIME reads.
    /// </summary>
    public class EcologySpeciesCatalogTests
    {
        const string CatalogPath = "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset";

        static EcologySpeciesCatalog LoadShipped()
        {
            var catalog = AssetDatabase.LoadAssetAtPath<EcologySpeciesCatalog>(CatalogPath);
            Assert.IsNotNull(catalog, $"{CatalogPath} is missing: run python3 Tools/Build/author_ecology_species_catalog.py");
            return catalog;
        }

        [Test]
        public void EveryFaunaConfigHasOneIndexThatRoundTrips()
        {
            var catalog = LoadShipped();
            var seen = new HashSet<ushort>();
            foreach (var guid in AssetDatabase.FindAssets("t:" + nameof(FaunaConfigurationSO)))
            {
                var cfg = AssetDatabase.LoadAssetAtPath<FaunaConfigurationSO>(AssetDatabase.GUIDToAssetPath(guid));
                if (!cfg) continue;
                ushort index = catalog.IndexOf(cfg);
                Assert.AreNotEqual(EcologySpeciesCatalog.None, index, $"{cfg.name} is not in the catalog: regenerate it");
                Assert.AreSame(cfg, catalog.FaunaAt(index), $"{cfg.name}'s index does not name it");
                Assert.IsTrue(seen.Add(index), $"two fauna configs share index {index}");
            }
        }

        [Test]
        public void EveryFloraConfigHasOneIndexThatRoundTrips()
        {
            var catalog = LoadShipped();
            var seen = new HashSet<ushort>();
            foreach (var guid in AssetDatabase.FindAssets("t:" + nameof(FloraConfigurationSO)))
            {
                var cfg = AssetDatabase.LoadAssetAtPath<FloraConfigurationSO>(AssetDatabase.GUIDToAssetPath(guid));
                if (!cfg) continue;
                ushort index = catalog.IndexOf(cfg);
                Assert.AreNotEqual(EcologySpeciesCatalog.None, index, $"{cfg.name} is not in the catalog: regenerate it");
                Assert.AreSame(cfg, catalog.FloraAt(index), $"{cfg.name}'s index does not name it");
                Assert.IsTrue(seen.Add(index), $"two flora configs share index {index}");
            }
        }

        [Test]
        public void AnUnlistedConfigAndAnOutOfRangeIndexAreQuietMisses()
        {
            var catalog = LoadShipped();
            var stray = ScriptableObject.CreateInstance<FaunaConfigurationSO>();
            try
            {
                Assert.AreEqual(EcologySpeciesCatalog.None, catalog.IndexOf(stray));
                Assert.AreEqual(EcologySpeciesCatalog.None, catalog.IndexOf((FaunaConfigurationSO)null));
                Assert.IsNull(catalog.FaunaAt(EcologySpeciesCatalog.None));
                Assert.IsNull(catalog.FloraAt((ushort)catalog.FloraCount));
            }
            finally
            {
                Object.DestroyImmediate(stray);
            }
        }
    }
}
