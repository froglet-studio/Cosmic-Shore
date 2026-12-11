using UnityEngine;

namespace CosmicShore.Gameplay
{
    [CreateAssetMenu(fileName = "ProjectileImpactorDataContainer",
        menuName = "ScriptableObjects/Impact Effects/Mine - Container/ProjectileImpactorDataContainerSO")]
    public class ProjectileImpactorDataContainerSO : ScriptableObject
    {
        public VesselProjectileEffectSO[] ProjectileShipEffects => projectileShipEffects;

        public ProjectilePrismEffectSO[] ProjectilePrismEffects => projectilePrismEffects;

        public ProjectileMineEffectSO[] ProjectileMineEffect => projectileMineEffects;
        public ProjectileEndEffectSO[] ProjectileEndEffects => projectileEndEffects;
        public ProjectileCrystalEffectSO[] ProjectileCrystalEffects => projectileCrystalEffects;
        
        [SerializeField]
        VesselProjectileEffectSO[] projectileShipEffects;
        [SerializeField]
        ProjectilePrismEffectSO[]  projectilePrismEffects; 
        [SerializeField]
        ProjectileMineEffectSO[] projectileMineEffects;
        [SerializeField]
        ProjectileEndEffectSO[]  projectileEndEffects;
        [SerializeField, Tooltip("What a round does to an omni crystal it touches (collection stays a vessel's).")]
        ProjectileCrystalEffectSO[] projectileCrystalEffects;
    }
}