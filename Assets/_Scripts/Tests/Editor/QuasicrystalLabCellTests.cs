#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Quasicrystal Lab cell (Docs/ECOSYSTEM.md 37.14): eight quasicrystal colonies and nothing
    /// else, each element once with the star shields and the phason drift switched on by its own
    /// config and once as it shipped, the pair one above the other. Opening the cell is the whole
    /// of its setup, so everything that would make that untrue is asserted from the shipped assets:
    /// the roster, who is switched on, where each founder roots, that nothing grazes the specimens,
    /// and that the Cell Selector lists the cell without it ever being a boot world.
    /// </summary>
    public class QuasicrystalLabCellTests
    {
        const string ConfigPath = "Assets/_SO_Assets/Cell Configs/Quasicrystal Lab Cell/Quasicrystal Lab Cell Config.asset";
        const string MenuScenePath = "Assets/_Scenes/Menu_Main.unity";

        static CellConfigDataSO Config()
        {
            var config = AssetDatabase.LoadAssetAtPath<CellConfigDataSO>(ConfigPath);
            Assert.IsNotNull(config, $"{ConfigPath} is missing - run Tools/Build/author_quasicrystal_lab_assets.py.");
            return config;
        }

        [Test]
        public void TheCell_IsOptIn_HoldsNoFauna_AndTheSelectorListsIt()
        {
            var config = Config();
            Assert.AreEqual("Quasicrystal Lab", config.CellName);
            Assert.IsFalse(config.BootDefault, "the lab must stay opt-in, never a scene's boot world.");
            Assert.IsNull(config.EnvironmentPrefab, "the lab's whole environment is its eight colonies.");
            Assert.IsNotNull(config.SpawnProfile);
            Assert.IsEmpty(config.SpawnProfile.SupportedFaunas, "a grazer would change the specimens.");

            string guid = AssetDatabase.AssetPathToGUID(ConfigPath);
            StringAssert.Contains($"guid: {guid}", File.ReadAllText(MenuScenePath),
                "Menu_Main's Cell.CellConfigs does not list the lab, so the Cell Selector never offers it.");
        }

        [Test]
        public void EveryElement_HasOneAnimatedColony_AndOneAsShipped_DirectlyBelowIt()
        {
            var floras = Config().SpawnProfile.SupportedFloras;
            Assert.AreEqual(8, floras.Count);

            var animated = new Dictionary<Element, FloraConfigurationSO>();
            var shipped = new Dictionary<Element, FloraConfigurationSO>();
            foreach (var flora in floras)
            {
                Assert.IsNotNull(flora);
                Assert.IsTrue(flora.Variant.Enabled, $"{flora.name}: the element identity is not applied.");
                Assert.AreEqual(flora.Variant.QuasicrystalCageBreath, flora.Variant.QuasicrystalPackedBirths,
                    $"{flora.name}: a specimen is the breathing colony whole or the shipped one whole.");
                // The upper ring wore the star shields and the phason drift until 2026-12-12; the cage breath
                // replaced them here, and a colony cannot wear both (the cages own its struts' states).
                Assert.IsFalse(flora.Variant.QuasicrystalStarShields, $"{flora.name} switches the star shields on.");
                Assert.IsFalse(flora.Variant.QuasicrystalPhasonDrift, $"{flora.name} switches the phason drift on.");
                var book = flora.Variant.QuasicrystalCageBreath ? animated : shipped;
                Assert.IsFalse(book.ContainsKey(flora.Element), $"{flora.name}: a second colony of one kind and element.");
                book[flora.Element] = flora;
            }

            foreach (var element in new[] { Element.Charge, Element.Mass, Element.Space, Element.Time })
            {
                Assert.IsTrue(animated.ContainsKey(element), $"no animated {element} colony.");
                Assert.IsTrue(shipped.ContainsKey(element), $"no as-shipped {element} colony.");
                var up = OnlyPen(animated[element]);
                var down = OnlyPen(shipped[element]);
                Assert.Greater(up.Axis.y, 0f, $"{element}: the animated colony belongs to the upper ring.");
                Assert.AreEqual(up.Axis.x, down.Axis.x, 1e-5f, $"{element}: the pair is not one above the other.");
                Assert.AreEqual(up.Axis.z, down.Axis.z, 1e-5f, $"{element}: the pair is not one above the other.");
                Assert.AreEqual(up.Axis.y, -down.Axis.y, 1e-5f, $"{element}: the pair is not mirrored about the cell's equator.");
                Assert.AreEqual(up.OuterFraction, down.OuterFraction, 1e-6f, $"{element}: the pair is not on one shell.");

                // Apart from the switch and the place, the two specimens are one plant.
                Assert.AreEqual(animated[element].FloraPrefab, shipped[element].FloraPrefab);
                Assert.AreEqual(animated[element].Variant.LeafSize, shipped[element].Variant.LeafSize);
                Assert.AreEqual(animated[element].Variant.LatticeScale, shipped[element].Variant.LatticeScale);
                // A breathing Charge or Time colony is larger: its cage cannot close in a specimen-sized crystal.
                Assert.GreaterOrEqual(animated[element].MaxLivePopulation, shipped[element].MaxLivePopulation);
            }
        }

        /// <summary>A specimen's founder roots at one point: a single pen with no width and no depth.</summary>
        static FloraPlantingPen OnlyPen(FloraConfigurationSO flora)
        {
            Assert.AreEqual(1, flora.PlantingPens.Count, $"{flora.name}: one founder, one place.");
            var pen = flora.PlantingPens[0];
            Assert.Greater(pen.Axis.sqrMagnitude, 0.5f, $"{flora.name}: the pen names no direction.");
            Assert.AreEqual(0f, pen.HalfAngle, $"{flora.name}: the pen is a cone, so the founder's place is a roll.");
            Assert.AreEqual(pen.InnerFraction, pen.OuterFraction, $"{flora.name}: the pen is a shell, so the founder's place is a roll.");
            Assert.AreEqual(1, flora.InitialSpawnCount, $"{flora.name}: a colony is one founder's lattice.");
            return pen;
        }

        [Test]
        public void NoOtherShippedConfig_SwitchesTheAnimationOnByItself()
        {
            // The two switches are how THIS cell shows the new lattice without touching the global configs,
            // which ship off. A config elsewhere that set one would switch a shipped biome's flora on.
            foreach (var guid in AssetDatabase.FindAssets("t:FloraConfigurationSO", new[] { "Assets/_SO_Assets" }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (path.Contains("/Quasicrystal Lab Cell/")) continue;
                var flora = AssetDatabase.LoadAssetAtPath<FloraConfigurationSO>(path);
                if (!flora) continue;
                Assert.IsFalse(flora.Variant.QuasicrystalStarShields, $"{path} switches the star shields on.");
                Assert.IsFalse(flora.Variant.QuasicrystalPhasonDrift, $"{path} switches the phason drift on.");
                Assert.IsFalse(flora.Variant.QuasicrystalCageBreath, $"{path} switches the cage breath on.");
                Assert.IsFalse(flora.Variant.QuasicrystalPackedBirths, $"{path} switches packed births on.");
            }
        }
    }
}
#endif
