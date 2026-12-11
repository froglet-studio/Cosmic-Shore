using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Credits the reworked Urchin's energy meter (<see cref="UrchinSnipeActionExecutor"/>) when one of its
    /// spikes takes a rival prism. Listed AFTER the steal in the spike's container, so it reads the prism's
    /// new owner: only a prism that is now the shooter's counts (a shield that was only shed does not).
    /// Rework rw-urchin-1xe8jv, <c>URCHIN_REWORK.md</c> 4 (Omni crystal).
    /// </summary>
    [CreateAssetMenu(fileName = "UrchinEnergyByStealPrismEffect",
        menuName = "ScriptableObjects/Impact Effects/Projectile - Prism/UrchinEnergyByStealPrismEffectSO")]
    public sealed class UrchinEnergyByStealPrismEffectSO : ProjectilePrismEffectSO
    {
        public override void Execute(ProjectileImpactor impactor, PrismImpactor prismImpactee)
        {
            var projectile = impactor ? impactor.Projectile : null;
            var prism = prismImpactee ? prismImpactee.Prism : null;
            if (!projectile || !prism || prism.Domain != projectile.OwnDomain) return;
            var meter = UrchinSnipeActionExecutor.For(projectile.VesselStatus);
            if (meter) meter.CreditSteal();
        }
    }
}
