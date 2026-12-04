using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Utility;
using System;

namespace CosmicShore.Gameplay
{
    public enum ProjectileType
    {
        Normal = 0,
        Energized = 1,
        SuperEnergized = 2
    }
    
    public class ProjectileFactory : MonoBehaviour
    {
        [System.Serializable]
        private struct PoolEntry
        {
            public ProjectileType type;
            public ProjectilePoolManager poolManager;
        }

        [Header("Projectile Pools")]
        [SerializeField] private List<PoolEntry> poolEntries = new();

        private Dictionary<ProjectileType, ProjectilePoolManager> _pools;

        private void Awake()
        {
            _pools = new Dictionary<ProjectileType, ProjectilePoolManager>();

            foreach (var entry in poolEntries)
            {
                if (entry.poolManager == null) continue;
                if (_pools.ContainsKey(entry.type))
                {
                    CSDebug.LogWarning($"Duplicate pool entry for type {entry.type} ignored.");
                    continue;
                }

                _pools[entry.type] = entry.poolManager;
            }
        }

        public Projectile GetProjectile(
            int energy,
            Vector3 position,
            Quaternion rotation,
            Transform parent = null)
        {
            var type = GetProjectileType(energy);
            
            if (!_pools.TryGetValue(type, out var pool))
            {
                CSDebug.LogError($"No pool registered for ProjectileType: {type}");
                return null;
            }

            var projectile = pool.Get(position, rotation, parent, true);
            if (!projectile) return null;
            projectile.SetType(type);
            return projectile;
        }

        /// <summary>
        /// The QUESTION form of <see cref="GetProjectile"/>: is the pool a round of this energy
        /// comes from still there? A round in flight outlives its shooter's pools when a scene
        /// unloads, and a caller that fires FROM a round (the Urchin spike's chain volley) asks
        /// this first rather than throw on a destroyed pool. Reports nothing.
        /// </summary>
        public bool CanSupply(int energy) =>
            _pools != null && _pools.TryGetValue(GetProjectileType(energy), out var pool) && pool;

        public void ReturnProjectile(Projectile projectile)
        {
            if (!_pools.TryGetValue(projectile.Type, out var pool))
            {
                CSDebug.LogError($"No pool registered for ProjectileType: {projectile.Type}");
                return;
            }

            pool.Release(projectile);
        }
        
        private ProjectileType GetProjectileType(int energy)
        {
            if (energy > 1) return ProjectileType.SuperEnergized;
            if (energy > 0) return ProjectileType.Energized;
            return ProjectileType.Normal;
        }
    }
}