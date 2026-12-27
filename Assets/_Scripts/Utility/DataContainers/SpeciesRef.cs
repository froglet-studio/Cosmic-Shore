using System;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// A species config named rather than referenced, so the list that holds it does not load the species. Asking for
    /// <see cref="Fauna"/> or <see cref="Flora"/> reads the config's <see cref="SpeciesShelf"/> the first time.
    /// </summary>
    [Serializable]
    public sealed class SpeciesRef
    {
        [Tooltip("The shelf the config stands on: Resources/Species/<shelf>.asset.")]
        [SerializeField] string shelf;
        [Tooltip("The config's asset name.")]
        [SerializeField] string config;
        [Tooltip("The config's guid, as plain text. The generators read it, the game does not.")]
        [SerializeField] string id;

        [NonSerialized] ScriptableObject _loaded;

        public SpeciesRef() { }

        /// <summary>A ref to a config that is already in memory and stands on no shelf (a test's, or a runtime one).</summary>
        public SpeciesRef(ScriptableObject loaded)
        {
            _loaded = loaded;
            config = loaded ? loaded.name : "";
        }

        /// <summary>The config's asset name, or "" for a retired slot. Loads nothing.</summary>
        public string ConfigName => config ?? "";

        /// <summary>True when this names a config. Loads nothing.</summary>
        public bool IsSet => !string.IsNullOrEmpty(config);

        /// <summary>The fauna config, loaded with its species if it is not in memory yet; null when this names none.</summary>
        public FaunaConfigurationSO Fauna => Resolve<FaunaConfigurationSO>();

        /// <summary>The flora config, loaded with its species if it is not in memory yet; null when this names none.</summary>
        public FloraConfigurationSO Flora => Resolve<FloraConfigurationSO>();

        /// <summary>Start reading the species in the background, for a caller that will want it in a moment.</summary>
        public void Warm()
        {
            if (!_loaded && IsSet) SpeciesShelf.Warm(shelf);
        }

        T Resolve<T>() where T : ScriptableObject
        {
            if (_loaded) return _loaded as T;
            if (!IsSet) return null;
            var from = SpeciesShelf.Load(shelf);
            var found = from ? from.Find<T>(config) : null;
            if (!found)
                CSDebug.LogError($"[SpeciesRef] '{config}' is not on the shelf Resources/{SpeciesShelf.ResourceFolder}{shelf}: run python3 Tools/Build/author_species_shelves.py");
            _loaded = found;
            return found;
        }
    }
}
