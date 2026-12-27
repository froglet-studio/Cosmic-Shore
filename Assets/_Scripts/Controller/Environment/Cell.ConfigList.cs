using System.Collections.Generic;
using CosmicShore.Game;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The cell's LIST of configs, read through one seam: every part of the Cell that asks "how many configs, which
    /// is number N, what number is this one" asks here.
    ///
    /// <para>A cell lists its configs one of two ways. An arcade cell holds a handful BY REFERENCE in
    /// <c>CellConfigs</c> (one per intensity, or one per course variant), and they load with its scene. A freestyle
    /// cell (Menu_Main, the voyage) offers every world there is, so it holds a <see cref="CellCatalogSO"/>: the
    /// worlds by KEY, each loaded when it is chosen (Docs/ON_DEMAND_ASSETS.md). As a list of references Menu_Main's
    /// 573 worlds loaded with the menu, and the loading bar stopped at "creating session" while they did.</para>
    ///
    /// <para>A catalog, when one is assigned, IS the list; <c>CellConfigs</c> is then not read. An index is the config
    /// id on the wire either way (<c>CellNetworkSync</c>): the host and the guest load the same scene, so the same
    /// list in the same order.</para>
    /// </summary>
    public partial class Cell
    {
        [Tooltip("A freestyle cell's worlds, named by key so none loads until it is chosen. When this is assigned it " +
                 "is the cell's list and CellConfigs is not read. Written by Tools/Build/author_cell_catalog.py.")]
        [SerializeField] CellCatalogSO cellCatalog;

        /// <summary>True when this cell's list is a catalog of keys: its worlds are loaded one at a time, as they are
        /// chosen. False for a cell that holds its configs by reference.</summary>
        public bool ListsByCatalog => cellCatalog;

        /// <summary>How many configs this cell can be.</summary>
        public int ConfigCount => ListsByCatalog ? cellCatalog.Count : CellConfigs?.Count ?? 0;

        /// <summary>The config at <paramref name="index"/> in this cell's list, or null when out of range. A cataloged
        /// config is loaded here, the first time it is asked for.</summary>
        public CellConfigDataSO ConfigAt(int index)
        {
            if (index < 0 || index >= ConfigCount) return null;
            return ListsByCatalog ? cellCatalog.ConfigAt(index) : CellConfigs[index];
        }

        /// <summary>The index of <paramref name="config"/> in this cell's list, or -1. The config id on the wire is this
        /// index (the host and the guest load the same scene, so the same list). Quiet: a miss is a fact.</summary>
        public int ConfigIndexOf(CellConfigDataSO config)
        {
            if (!config) return -1;
            if (ListsByCatalog) return cellCatalog.IndexOf(config);
            return CellConfigs != null ? CellConfigs.IndexOf(config) : -1;
        }

        /// <summary>A random place in this cell's list. In a catalog, only among the slots that still name a config: a
        /// retired slot (its asset was deleted) keeps its index and can never be drawn.</summary>
        int RandomListedIndex()
        {
            int count = ConfigCount;
            if (!ListsByCatalog) return Random.Range(0, count);

            int listed = 0;
            for (int i = 0; i < count; i++)
                if (cellCatalog.Lists(i)) listed++;
            if (listed == 0) return 0;

            int pick = Random.Range(0, listed);
            for (int i = 0; i < count; i++)
                if (cellCatalog.Lists(i) && pick-- == 0) return i;
            return 0;
        }

        /// <summary>True when the list names <paramref name="config"/> exactly once. (A catalog never names one twice.)</summary>
        bool ListsOnce(CellConfigDataSO config, out int index)
        {
            index = ConfigIndexOf(config);
            if (index < 0) return false;
            return ListsByCatalog || CellConfigs.LastIndexOf(config) == index;
        }

        /// <summary>What the config at <paramref name="index"/> says about itself: its names, whether it lays an
        /// environment, whether it is bare, its membrane's size. For a cataloged config this loads nothing.</summary>
        public CellListing ListingAt(int index)
        {
            if (index < 0 || index >= ConfigCount) return default;
            return ListsByCatalog ? cellCatalog.ListingAt(index) : ListingOf(CellConfigs[index]);
        }

        /// <summary>The same facts read off a config that is already in memory. The catalog's generator writes these
        /// for every cataloged config, and <c>CellCatalogTests</c> holds the two equal.</summary>
        public static CellListing ListingOf(CellConfigDataSO config)
        {
            if (!config) return default;

            return new CellListing(config.name, config.CellName, TraitsOf(config), AuthoredMembraneRadius(config));
        }

        /// <summary>What a config in memory is, as far as a list needs to know (<see cref="CellCatalogSO.Traits"/>).</summary>
        public static CellCatalogSO.Traits TraitsOf(CellConfigDataSO config)
        {
            var traits = CellCatalogSO.Traits.None;
            if (!config) return traits;
            if (config.EnvironmentPrefab) traits |= CellCatalogSO.Traits.Environment;
            if (config.EnvironmentPrefab is SpawnableCrystalWormhole) traits |= CellCatalogSO.Traits.CrystalWormhole;
            if (IsBareCanvas(config)) traits |= CellCatalogSO.Traits.BareCanvas;
            if (config.BootDefault) traits |= CellCatalogSO.Traits.BootDefault;
            return traits;
        }

        /// <summary>A world's membrane radius as authored: a capsule membrane's radius, any other membrane's scale.
        /// 0 with no membrane.</summary>
        public static float AuthoredMembraneRadius(CellConfigDataSO config)
        {
            var prefab = config ? config.MembranePrefab : null;
            if (!prefab) return 0f;
            return prefab.TryGetComponent<CapsuleMembrane>(out var membrane)
                ? membrane.Radius
                : prefab.transform.localScale.x;
        }

        /// <summary>The first index whose config has <paramref name="trait"/> (or, with <paramref name="has"/> off,
        /// lacks it), or -1. An empty slot is passed over. Loads nothing from a catalog.</summary>
        int FirstListed(CellCatalogSO.Traits trait, bool has = true)
        {
            int count = ConfigCount;
            for (int i = 0; i < count; i++)
            {
                CellCatalogSO.Traits traits;
                if (ListsByCatalog)
                {
                    if (!cellCatalog.Lists(i)) continue;
                    traits = cellCatalog.TraitsAt(i);
                }
                else
                {
                    var config = CellConfigs[i];
                    if (!config) continue;
                    traits = TraitsOf(config);
                }

                if (((traits & trait) != 0) == has) return i;
            }
            return -1;
        }
    }
}
