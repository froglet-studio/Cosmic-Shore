using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The reworked Urchin's omni crystal ability (rework rw-urchin-1xe8jv; Garrett 2026-12-11: it fires
    /// "on impact with the omnicrystal"): spend the energy its spikes earned on a long-range volley in every
    /// direction (<see cref="UrchinSnipeActionExecutor.FireEnergyVolley"/>). Wired only into
    /// <c>UrchinImpactorDataContainer.vesselCrystalEffects</c>, which runs for an omni crystal on every peer;
    /// every peer holds the same meter (the steals that fill it run everywhere), so every peer fires the
    /// same volley.
    /// </summary>
    [CreateAssetMenu(fileName = "UrchinEnergyVolleyByCrystalEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Crystal/UrchinEnergyVolleyByCrystalEffectSO")]
    public sealed class UrchinEnergyVolleyByCrystalEffectSO : VesselCrystalEffectSO
    {
        public override void Execute(VesselImpactor vesselImpactor, CrystalImpactData data)
        {
            var status = vesselImpactor ? vesselImpactor.Vessel?.VesselStatus : null;
            var meter = UrchinSnipeActionExecutor.For(status);
            if (meter) meter.FireEnergyVolley();
        }
    }
}
