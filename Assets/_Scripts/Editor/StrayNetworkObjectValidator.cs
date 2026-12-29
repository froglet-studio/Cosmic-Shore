using System.Collections.Generic;
using System.Linq;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEditor;
using UnityEngine;
using CosmicShore.Editor.Froglet;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Finds prefabs that carry a <see cref="NetworkObject"/> but are instantiated in bulk
    /// WITHOUT being network-spawned - the authoring combination that breaks multiplayer joins.
    ///
    /// <para>Netcode adopts every un-spawned NetworkObject in a loaded scene as an IN-SCENE
    /// PLACED object the moment a server starts, and indexes in-scene objects by
    /// <c>(GlobalObjectIdHash, sceneHandle)</c>. Every instance of one prefab shares that hash,
    /// so two un-spawned instances of the same prefab in one scene make
    /// <c>PopulateScenePlacedObjects</c> throw - which leaves that NetworkManager's scene manager
    /// broken and stops EVERY later guest from completing synchronization. The runtime is guarded
    /// (<c>NetworkSceneObjectGuard</c>); this reports the authoring so the guard never has to
    /// fire. See Docs/PartySystem/BUGS.md B16.</para>
    ///
    /// Read-only. FrogletTools ▸ Utilities ▸ Audit Stray Network Objects.
    /// </summary>
    public static class StrayNetworkObjectValidator
    {
        [MenuItem("FrogletTools/Utilities/Audit Stray Network Objects", false, 222)]
        [FrogletTool(FrogletToolCategory.Utilities, Importance = 5,
            Description = "A NetworkObject on a prefab that is instantiated but never spawned breaks every multiplayer join.")]
        public static void Audit()
        {
            var networked = new List<GameObject>();
            foreach (var guid in AssetDatabase.FindAssets("t:Prefab"))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (go && go.GetComponent<NetworkObject>()) networked.Add(go);
            }

            // Group by PREFAB, never by config: a handful of fauna prefabs are referenced by hundreds of configs,
            // and a line per config reports one fact hundreds of times. The prefab is what an author would change.
            //
            // The rule since the fauna stream (Docs/ECOSYSTEM_NETWORK_SYNC.md §3, §5; 2026-12-12): a creature carries
            // NO network layer of its own - a networked species rides its cell's ONE stream (FaunaPopulationSync).
            //   - a fauna prefab with a NetworkObject is a stray: pure liability (B16), remove it;
            //   - an opt-in (NetworkSynced) is DEAD when the stream cannot fly it: its config is missing from the
            //     species catalog (the stream names a species by its catalog index), or its creature class is one the
            //     stream does not fly yet (FaunaNetworkSync.StreamFlies: today LightFauna and Boid and their subclasses).
            var strays = new Dictionary<GameObject, List<string>>();
            var deadOptIns = new Dictionary<GameObject, List<string>>();
            var flown = new Dictionary<GameObject, List<string>>();
            var catalog = AssetDatabase.LoadAssetAtPath<EcologySpeciesCatalog>(EcologySpeciesCatalogPath);

            foreach (var guid in AssetDatabase.FindAssets("t:FaunaConfigurationSO"))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var cfg = AssetDatabase.LoadAssetAtPath<FaunaConfigurationSO>(path);
                if (!cfg || !cfg.FaunaPrefab) continue;

                var prefabGo = cfg.FaunaPrefab.gameObject;
                if (prefabGo.GetComponentInChildren<NetworkObject>(true)) Add(strays, prefabGo, cfg.name);
                if (!cfg.NetworkSynced) continue;

                bool listed = catalog && catalog.IndexOf(cfg) != EcologySpeciesCatalog.None;
                if (!listed || !FaunaNetworkSync.StreamFlies(cfg.FaunaPrefab)) Add(deadOptIns, prefabGo, cfg.name);
                else Add(flown, prefabGo, cfg.name);
            }

            if (!catalog)
                Debug.LogError($"[StrayNetworkObjects] the species catalog is missing ({EcologySpeciesCatalogPath}): " +
                               "run python3 Tools/Build/author_ecology_species_catalog.py. Every opt-in is dead without it.");

            foreach (var pair in strays)
                Debug.LogWarning($"[StrayNetworkObjects] '{pair.Key.name}' carries a NetworkObject. No creature needs " +
                                 "one since the fauna stream (a networked species rides FaunaPopulationSync), so it is " +
                                 "pure liability: remove it from the prefab. Configs: " + string.Join(", ", pair.Value), pair.Key);

            foreach (var pair in deadOptIns)
                Debug.LogError($"[StrayNetworkObjects] '{pair.Key.name}' is opted IN (NetworkSynced) but the stream " +
                               "cannot fly it: its config is not in the species catalog (regenerate it) or its class " +
                               $"({(pair.Key.TryGetComponent(out Fauna f) ? f.GetType().Name : "no Fauna")}) is not one the stream flies yet " +
                               "(FaunaNetworkSync.StreamFlies). The opt-in would leave guests with no creature. Configs: " +
                               string.Join(", ", pair.Value), pair.Key);

            Debug.Log($"[StrayNetworkObjects] {networked.Count} prefab(s) carry a root NetworkObject: " +
                      string.Join(", ", networked.Select(g => g.name).OrderBy(n => n)));
            Debug.Log($"[StrayNetworkObjects] Fauna: {flown.Count} prefab(s) flown on the stream, {strays.Count} " +
                      $"stray NetworkObject(s), {deadOptIns.Count} dead opt-in(s).");
        }

        const string EcologySpeciesCatalogPath = "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset";

        static void Add(Dictionary<GameObject, List<string>> map, GameObject key, string value)
        {
            if (!map.TryGetValue(key, out var list)) map[key] = list = new List<string>();
            list.Add(value);
        }
    }
}
