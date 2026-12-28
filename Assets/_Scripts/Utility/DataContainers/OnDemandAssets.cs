using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Loads an asset by KEY (its guid) the first time it is asked for, through its <see cref="OnDemandAssetSO"/>
    /// handle in <c>Resources/OnDemand</c>. The one way a list that names assets by key turns a key into the asset.
    ///
    /// <para>What is loaded is remembered until the next scene is unloaded, then let go, so a world or a creature
    /// that nothing uses any more can leave memory with the scene that used it. <see cref="Generation"/> counts those
    /// releases: a caller that keeps its own table of loaded assets compares it and starts the table again.</para>
    /// </summary>
    public static class OnDemandAssets
    {
        /// <summary>The Resources-relative folder the handles sit in.</summary>
        public const string ResourcesFolder = "OnDemand";

        static readonly Dictionary<string, Object> s_loaded = new();

        /// <summary>Counts <see cref="Release"/>. A table of loaded assets built at another count is stale.</summary>
        public static int Generation { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            Release();
            SceneManager.sceneUnloaded -= OnSceneUnloaded;
            SceneManager.sceneUnloaded += OnSceneUnloaded;
        }

        // Before Unity sweeps the unloaded scene's assets: a table that still named them would keep them in memory.
        static void OnSceneUnloaded(Scene _) => Release();

        /// <summary>Forget what was loaded. The assets themselves stay for as long as anything else uses them.</summary>
        public static void Release()
        {
            s_loaded.Clear();
            Generation++;
        }

        /// <summary>The Resources-relative path of the handle for <paramref name="key"/>.</summary>
        public static string ResourcePathOf(string key) => ResourcesFolder + "/" + key;

        /// <summary>
        /// The asset <paramref name="key"/> names, loaded now if it was not already. Null when the key is empty, has
        /// no handle, or names an asset of another type. <paramref name="reportMissing"/> false asks quietly: a key
        /// that may have no handle (a probe) is not an error.
        /// </summary>
        public static T Load<T>(string key, bool reportMissing = true) where T : Object
        {
            if (string.IsNullOrEmpty(key)) return null;
            if (s_loaded.TryGetValue(key, out var held) && held) return held as T;

            var handle = Resources.Load<OnDemandAssetSO>(ResourcePathOf(key));
            var asset = handle ? handle.Asset : null;
            if (!asset)
            {
                if (reportMissing)
                    CSDebug.LogError($"[OnDemand] No asset for key '{key}': its handle is missing from Resources/" +
                                     $"{ResourcesFolder} or names nothing. Run `python3 Tools/Build/on_demand.py`.");
                return null;
            }

            s_loaded[key] = asset;
            return asset as T;
        }

        /// <summary>True when <paramref name="key"/> names an asset this class has already loaded.</summary>
        public static bool IsLoaded(string key) =>
            !string.IsNullOrEmpty(key) && s_loaded.TryGetValue(key, out var held) && held;
    }
}
