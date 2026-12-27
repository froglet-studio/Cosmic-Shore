using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// One species' configs, loaded from Resources only when that species is wanted.
    ///
    /// Unity loads everything a scene references, and three lists that name EVERY species are reached from the menu
    /// (the Spawn Matrix, the <see cref="EcologySpeciesCatalog"/> and the shapeshifters' library). While they held the
    /// configs themselves, the menu held every creature's prefab and meshes in memory. They hold
    /// <see cref="SpeciesRef"/>s now: names. The configs stand on a shelf per species, and a shelf is loaded by name.
    ///
    /// GENERATED, never hand-edited: <c>python3 Tools/Build/author_species_shelves.py</c>, which the lists' own
    /// generators run. Nothing in a scene may reference a shelf: that would load it with the scene again.
    /// </summary>
    public class SpeciesShelf : ScriptableObject
    {
        /// <summary>Where the shelves stand under a Resources folder.</summary>
        public const string ResourceFolder = "Species/";

        [Tooltip("The species' fauna configs: its elements, and any cell's own copies of them.")]
        [SerializeField] List<FaunaConfigurationSO> faunas = new();
        [Tooltip("The species' flora configs: its elements, and any cell's own copies of them.")]
        [SerializeField] List<FloraConfigurationSO> floras = new();

        /// <summary>The config called <paramref name="configName"/> on this shelf, or null.</summary>
        public T Find<T>(string configName) where T : ScriptableObject
        {
            foreach (var c in faunas) if (c is T t && c.name == configName) return t;
            foreach (var c in floras) if (c is T t && c.name == configName) return t;
            return null;
        }

        /// <summary>Start reading the shelf called <paramref name="key"/> in the background.</summary>
        public static void Warm(string key)
        {
            if (!string.IsNullOrEmpty(key)) Resources.LoadAsync<SpeciesShelf>(ResourceFolder + key);
        }

        /// <summary>The shelf called <paramref name="key"/>, read from Resources if it is not in memory, or null.</summary>
        public static SpeciesShelf Load(string key) =>
            string.IsNullOrEmpty(key) ? null : Resources.Load<SpeciesShelf>(ResourceFolder + key);
    }
}
