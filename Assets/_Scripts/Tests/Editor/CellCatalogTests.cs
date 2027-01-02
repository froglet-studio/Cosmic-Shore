using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The cell catalogs (<see cref="CellCatalogSO"/>): the worlds a freestyle scene's Cell can be, named by key so
    /// none loads until it is chosen (Docs/ON_DEMAND_ASSETS.md). A catalog COPIES what a list shows of each config,
    /// and Tools/Build/author_cell_catalog.py writes that copy from the YAML; these hold the copy equal to what the
    /// game reads off the loaded config, and every key loadable.
    /// </summary>
    public class CellCatalogTests
    {
        /// <summary>Every STRIDE-th plain world is loaded and compared; every world that is not plain (no
        /// environment, bare, the boot world, the wormhole) always is. Loading all 573 takes minutes.</summary>
        const int Stride = 16;

        static IEnumerable<CellCatalogSO> Catalogs()
        {
            foreach (var guid in AssetDatabase.FindAssets($"t:{nameof(CellCatalogSO)}"))
            {
                var catalog = AssetDatabase.LoadAssetAtPath<CellCatalogSO>(AssetDatabase.GUIDToAssetPath(guid));
                if (catalog) yield return catalog;
            }
        }

        // Each test starts and ends with nothing loaded through a key, whatever ran before it in this editor.
        [SetUp]
        [TearDown]
        public void Release() => OnDemandAssets.Release();

        [Test]
        public void TheShippedCatalogs_Exist_AndEveryListedSlotHasAHandle()
        {
            int catalogs = 0;
            foreach (var catalog in Catalogs())
            {
                catalogs++;
                Assert.Greater(catalog.Count, 0, catalog.name);
                var names = new HashSet<string>();
                for (int i = 0; i < catalog.Count; i++)
                {
                    if (!catalog.Lists(i)) continue;
                    var listing = catalog.ListingAt(i);
                    Assert.IsTrue(names.Add(listing.AssetName), $"{catalog.name}: '{listing.AssetName}' is listed twice");
                    Assert.AreEqual(i, catalog.IndexOfName(listing.AssetName), $"{catalog.name} slot {i}");
                    Assert.IsFalse(catalog.IsLoaded(i), $"{catalog.name} slot {i} is loaded before anything asked for it");
                }
            }
            Assert.GreaterOrEqual(catalogs, 2, "the menu's and the voyage's catalogs");
        }

        [Test]
        public void AListing_IsWhatTheLoadedConfigSays()
        {
            foreach (var catalog in Catalogs())
            {
                int compared = 0;
                for (int i = 0; i < catalog.Count; i++)
                {
                    if (!catalog.Lists(i))
                    {
                        Assert.IsNull(catalog.ConfigAt(i), $"{catalog.name} slot {i}: a retired slot is no world");
                        continue;
                    }

                    var listing = catalog.ListingAt(i);
                    bool plain = listing.Traits == CellCatalogSO.Traits.Environment;
                    if (plain && i % Stride != 0) continue;

                    var config = catalog.ConfigAt(i);
                    Assert.IsTrue(config, $"{catalog.name} slot {i} ('{listing.AssetName}') does not load: run python3 Tools/Build/on_demand.py");
                    var loaded = Cell.ListingOf(config);
                    string where = $"{catalog.name} slot {i} ('{config.name}'): run python3 Tools/Build/author_cell_catalog.py";
                    Assert.AreEqual(loaded.AssetName, listing.AssetName, where);
                    Assert.AreEqual(loaded.CellName, listing.CellName, where);
                    Assert.AreEqual(loaded.Traits, listing.Traits, where);
                    Assert.AreEqual(loaded.MembraneRadius, listing.MembraneRadius, 0.001f, where);
                    Assert.AreEqual(i, catalog.IndexOf(config), where);
                    Assert.IsTrue(catalog.IsLoaded(i), where);
                    compared++;
                }
                Assert.Greater(compared, 0, catalog.name);
            }
        }

        [Test]
        public void TheMenuCatalog_HasOneBootWorld_AndABareOne()
        {
            foreach (var catalog in Catalogs())
            {
                int boot = 0, bare = 0, free = 0;
                for (int i = 0; i < catalog.Count; i++)
                {
                    if (!catalog.Lists(i)) continue;
                    var listing = catalog.ListingAt(i);
                    if (listing.IsBootDefault) boot++;
                    if (listing.IsBareCanvas) bare++;
                    if (!listing.HasEnvironment) free++;
                }
                Assert.LessOrEqual(boot, 1, $"{catalog.name}: more than one world sets BootDefault");
                Assert.Greater(bare, 0, $"{catalog.name}: no bare canvas for the Toy Box and the voyage harbour");
                Assert.Greater(free, 0, $"{catalog.name}: no environment-free world to fall back to");
            }
        }

        [Test]
        public void AKeyList_FindsALoadedObjectsSlot_AndForgetsNothingAcrossARelease()
        {
            var a = ScriptableObject.CreateInstance<CellConfigDataSO>();
            var b = ScriptableObject.CreateInstance<CellConfigDataSO>();
            var stranger = ScriptableObject.CreateInstance<CellConfigDataSO>();
            a.name = "Twin";
            b.name = "Twin";            // two objects of one name: the slot is found by reference, not by name
            stranger.name = "Twin";
            try
            {
                var list = new OnDemandList();
                list.SetLoaded(new List<Object> { a, null, b });
                Assert.AreEqual(3, list.Count);
                Assert.AreSame(a, list.At<CellConfigDataSO>(0));
                Assert.IsNull(list.At<CellConfigDataSO>(1));
                Assert.AreEqual(0, list.IndexOf(a));
                Assert.AreEqual(2, list.IndexOf(b));
                Assert.AreEqual(-1, list.IndexOf(stranger));
                Assert.AreEqual(-1, list.IndexOf(null));

                OnDemandAssets.Release();   // a scene unloaded: handed-in objects are still the list's
                Assert.AreSame(b, list.At<CellConfigDataSO>(2));
                Assert.AreEqual(2, list.IndexOf(b));
            }
            finally
            {
                Object.DestroyImmediate(a);
                Object.DestroyImmediate(b);
                Object.DestroyImmediate(stranger);
            }
        }
    }
}
