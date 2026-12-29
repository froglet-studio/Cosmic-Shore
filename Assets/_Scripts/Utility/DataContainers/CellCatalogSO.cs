using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// What a listed cell config says about itself WITHOUT being loaded: enough to draw its row in the Cell Selector
    /// and to plan a corridor of cells. For a config named by reference the same facts are read off the config.
    /// </summary>
    public readonly struct CellListing
    {
        /// <summary>The config asset's file name.</summary>
        public readonly string AssetName;

        /// <summary>The authored <c>CellName</c>, or "" when the config authors none.</summary>
        public readonly string CellName;

        public readonly CellCatalogSO.Traits Traits;

        /// <summary>The membrane's authored radius (a capsule membrane's radius, any other membrane's scale); 0 with none.</summary>
        public readonly float MembraneRadius;

        public CellListing(string assetName, string cellName, CellCatalogSO.Traits traits, float membraneRadius)
        {
            AssetName = assetName ?? "";
            CellName = cellName ?? "";
            Traits = traits;
            MembraneRadius = membraneRadius;
        }

        /// <summary>The name a player reads: the authored cell name, else the asset's.</summary>
        public string DisplayName => string.IsNullOrWhiteSpace(CellName) ? AssetName : CellName;

        public bool HasEnvironment => (Traits & CellCatalogSO.Traits.Environment) != 0;
        public bool IsBareCanvas => (Traits & CellCatalogSO.Traits.BareCanvas) != 0;
        public bool IsBootDefault => (Traits & CellCatalogSO.Traits.BootDefault) != 0;
        public bool IsCrystalWormhole => (Traits & CellCatalogSO.Traits.CrystalWormhole) != 0;
    }

    /// <summary>
    /// The cell configs a freestyle scene's <c>Cell</c> can be, named by KEY so none loads until it is chosen
    /// (<see cref="OnDemandList"/>, Docs/ON_DEMAND_ASSETS.md). The scene Cell's <c>cellCatalog</c> field points here,
    /// in place of a <c>CellConfigs</c> list of references.
    ///
    /// <para>Why: a reference to a cell config loads its environment, its layout, its cell parts, its sky, its spawn
    /// profile and every creature that profile names. Menu_Main's Cell listed 573 worlds by reference, so entering
    /// the menu loaded all of them. Here a world costs four short strings until a player picks it.</para>
    ///
    /// <para>Beside each key sits what a list needs to show or to plan with (<see cref="CellListing"/>), copied from
    /// the config when the catalog is written. An index is the config's id on the wire (<c>CellNetworkSync</c>), as
    /// its place in <c>CellConfigs</c> was, so the order is never changed: new worlds are appended.</para>
    ///
    /// <para>GENERATED, never hand-edited: <c>python3 Tools/Build/author_cell_catalog.py</c>. Its <c>--check</c> fails when
    /// a listing has drifted from its config, and <c>CellCatalogTests</c> holds the same against the loaded configs.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "CellCatalog", menuName = "ScriptableObjects/Cells/Cell Catalog")]
    public class CellCatalogSO : ScriptableObject
    {
        /// <summary>What a config is, as far as a list needs to know. Written by the generator from the config.</summary>
        [Flags]
        public enum Traits
        {
            None = 0,
            /// <summary>Authors an <c>EnvironmentPrefab</c>: a world that is laid.</summary>
            Environment = 1 << 0,
            /// <summary>Grows nothing: no environment, and a spawn profile with no flora and no fauna (<c>Cell.IsBareCanvas</c>).</summary>
            BareCanvas = 1 << 1,
            /// <summary>Declares itself the world a freestyle scene boots into (<c>CellConfigDataSO.BootDefault</c>).</summary>
            BootDefault = 1 << 2,
            /// <summary>Its environment is the crystal wormhole, which a corridor of cells leaves out.</summary>
            CrystalWormhole = 1 << 3,
        }

        /// <summary>What the catalog records of one config beside its key, copied from the config by the generator.</summary>
        [Serializable]
        struct Row
        {
            [Tooltip("The config's authored CellName.")]
            public string cellName;
            [Tooltip("The config's Traits flags, as a number.")]
            public int traits;
            [Tooltip("The config's authored membrane radius.")]
            public float membraneRadius;
        }

        [Tooltip("Every cell config this catalog offers, at its stable index, named by key. Append-only.")]
        [SerializeField] OnDemandList cells = new();

        [Tooltip("What each config says about itself, slot for slot with the keys.")]
        [SerializeField] List<Row> listings = new();

        public int Count => cells.Count;

        /// <summary>The config at <paramref name="index"/>, loaded now if it was not already, or null.</summary>
        public CellConfigDataSO ConfigAt(int index) => cells.At<CellConfigDataSO>(index);

        /// <summary>The index of <paramref name="config"/>, or -1 when the catalog does not list it. Quiet.</summary>
        public int IndexOf(CellConfigDataSO config) => cells.IndexOf(config);

        /// <summary>The index of the config whose asset is named <paramref name="assetName"/>, or -1. Loads nothing.</summary>
        public int IndexOfName(string assetName) => cells.IndexOfName(assetName);

        /// <summary>True when the config at <paramref name="index"/> is already in memory.</summary>
        public bool IsLoaded(int index) => cells.IsLoaded(index);

        /// <summary>True when <paramref name="index"/> names a config (in range, and not a retired slot).</summary>
        public bool Lists(int index) => cells.Lists(index);

        /// <summary>The traits of the config at <paramref name="index"/>. Loads nothing.</summary>
        public Traits TraitsAt(int index) =>
            index >= 0 && index < listings.Count ? (Traits)listings[index].traits : Traits.None;

        /// <summary>What the config at <paramref name="index"/> says about itself. Loads nothing.</summary>
        public CellListing ListingAt(int index)
        {
            if (index < 0 || index >= cells.Count) return default;
            var row = index < listings.Count ? listings[index] : default;
            return new CellListing(cells.NameAt(index), row.cellName, (Traits)row.traits, row.membraneRadius);
        }

        void OnValidate() => cells.Invalidate();
    }
}
