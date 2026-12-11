using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Credits the reworked Urchin's energy meter (<see cref="UrchinSnipeActionExecutor"/>) when one of its
    /// spikes hits a rival vessel. Rework rw-urchin-1xe8jv, <c>URCHIN_REWORK.md</c> 4 (Omni crystal).
    /// </summary>
    [CreateAssetMenu(fileName = "UrchinEnergyByVesselHitEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Projectile/UrchinEnergyByVesselHitEffectSO")]
    public sealed class UrchinEnergyByVesselHitEffectSO : VesselProjectileEffectSO
    {
        public override void Execute(VesselImpactor impactor, ProjectileImpactor impactee)
        {
            var projectile = impactee ? impactee.Projectile : null;
            var victim = impactor ? impactor.Vessel?.VesselStatus : null;
            if (!projectile || victim == null || victim == projectile.VesselStatus) return;
            if (victim.Domain == projectile.OwnDomain) return; // a teammate is not a hit
            var meter = UrchinSnipeActionExecutor.For(projectile.VesselStatus);
            if (meter) meter.CreditVesselHit();
        }
    }
}
