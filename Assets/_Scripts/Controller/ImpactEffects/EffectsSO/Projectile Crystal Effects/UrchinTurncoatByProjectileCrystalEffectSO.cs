using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The reworked Urchin's Space level-5 upgrade, Turncoat (rework rw-urchin-1xe8jv): an omni crystal
    /// struck by one of its spikes becomes the shooter's team crystal for <see cref="seconds"/> - only that
    /// team may collect it, and it wears that team's colour - then turns free again. Gated on the
    /// replicated unlock bit, so every peer that runs the spike turns the same crystal.
    /// </summary>
    [CreateAssetMenu(fileName = "UrchinTurncoatByProjectileCrystalEffect",
        menuName = "ScriptableObjects/Impact Effects/Projectile - Crystal/UrchinTurncoatByProjectileCrystalEffectSO")]
    public sealed class UrchinTurncoatByProjectileCrystalEffectSO : ProjectileCrystalEffectSO
    {
        [Tooltip("Seconds the struck omni crystal belongs to the shooter's team.")]
        [SerializeField] float seconds = 10f;

        public override void Execute(ProjectileImpactor impactor, OmniCrystalImpactor crystalImpactee)
        {
            var status = impactor && impactor.Projectile ? impactor.Projectile.VesselStatus : null;
            var abilities = status?.ElementalAbilityHandler;
            if (abilities == null || !abilities.IsUpgradeActive(Element.Space) || !crystalImpactee) return;
            crystalImpactee.TurnCoat(status.Domain, seconds);
        }
    }
}
