using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's omni-crystal effect, the LOOKOUT (<c>Docs/Stoat/OMNI_HUNT_PLAN.md</c>; as built:
    /// <c>R_VesselActions/STOAT_OMNI_HUNT.md</c>): a super-shielded prism where the crystal was, then a pulled-back view
    /// in which the pilot picks a prey for a Neck Bite. It replaced Fulmen on the Stoat (Yash, 2026-12-10).
    ///
    /// <para>Wired ONLY into <c>StoatImpactorDataContainer.vesselCrystalEffects</c>, the list
    /// <see cref="VesselImpactor.ExecuteOmniCrystalImpact"/> runs for an OMNI crystal on every peer. This asset only
    /// finds the hull's hunt (<see cref="StoatOmniHunt"/>, added beside the neck latch the first time) and hands it the
    /// crystal's pose; who lays, who sees the view and who bites is decided there.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "StoatOmniHuntByCrystalEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Crystal/StoatOmniHuntByCrystalEffectSO")]
    public sealed class StoatOmniHuntByCrystalEffectSO : VesselCrystalEffectSO
    {
        [Tooltip("Every number of the hunt: the prism, the view, the reticle, the rings, the bite, an AI Stoat's bite, the audio slots.")]
        [SerializeField] StoatOmniHuntConfigSO config;

        public StoatOmniHuntConfigSO Config => config;

        public override void Execute(VesselImpactor vesselImpactor, CrystalImpactData data)
        {
            if (!vesselImpactor) return;
            if (!config)
            {
                CSDebug.LogWarning($"[StoatOmniHunt] '{name}' has no StoatOmniHuntConfigSO.", this);
                return;
            }
            var status = vesselImpactor.Vessel?.VesselStatus;
            // The hunt bites with the neck latch, so the latch executor is what marks a Stoat. This effect is on no other
            // vessel's container: a miss here is a Stoat prefab without its latch.
            var latch = vesselImpactor.GetComponentInChildren<StoatLatchExecutor>(true);
            if (status == null || !latch)
            {
                CSDebug.LogWarning($"[StoatOmniHunt] '{vesselImpactor.name}' collected an omni crystal but has no " +
                                   "StoatLatchExecutor - is this effect wired into a non-Stoat container?", vesselImpactor);
                return;
            }
            if (!latch.TryGetComponent(out StoatOmniHunt hunt)) hunt = latch.gameObject.AddComponent<StoatOmniHunt>();
            Vector3 at = data.Origin.Valid ? data.Origin.Position : vesselImpactor.transform.position;
            hunt.OnOmniCrystal(config, status, latch, at);
        }
    }
}
