using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Soap;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The stone a Stoat's dead hole leaves (Yash, 2026-12-10, <c>Docs/Stoat/MASS_PLAN.md</c>): ONE prism of the Stoat's
    /// domain, laid where the hole was, shielded, at a stated size. The spawn follows the fleet's own path for a prism laid
    /// off the trail (<c>StarlingSwarmExecutor.LayPrism</c>): the hull's prism spawn channel, its team and owner,
    /// <see cref="Prism.Initialize"/>, then the size admitted past the scale clamp. Every number comes from
    /// <see cref="StoatSlingConfigSO"/>; the shield tier is the caller's (<see cref="StoatSlingConfigSO.StoneShield"/>),
    /// so Mass 5 changes one method and no spawn code.
    /// </summary>
    public static class StoatStone
    {
        /// <summary>
        /// Lays one stone at <paramref name="at"/>, <paramref name="scaleFactor"/> × <paramref name="baseScale"/>, with
        /// <paramref name="shield"/>. Returns it, or null when the hull has no prism spawn channel or the spawn was refused.
        /// </summary>
        public static Prism Lay(IVesselStatus status, Vector3 at, Quaternion rotation, Vector3 baseScale, float scaleFactor,
            SeedWallActionSO.ShieldMode shield)
        {
            var prisms = status?.VesselPrismController;
            var channel = prisms ? prisms.PrismSpawnChannel : null;
            if (!channel) return null;
            Vector3 scale = baseScale * Mathf.Max(0.01f, scaleFactor);
            var spawned = channel.RaiseEvent(new PrismEventData
            {
                ownDomain = status.Domain,
                Rotation = rotation,
                SpawnPosition = at,
                Scale = scale,
                PrismType = prisms.SpawnPrismType,
            });
            if (!spawned.SpawnedObject || !spawned.SpawnedObject.TryGetComponent(out Prism prism)) return null;
            prism.ownerID = status.PlayerName;
            prism.ChangeTeam(status.Domain);
            prism.Initialize(status.PlayerName);
            // The stated size, past the trail's own scale clamp (a pooled prism restores its window when it is reused).
            prism.AdmitTargetScale(scale);
            prism.TargetScale = scale;
            switch (shield)
            {
                case SeedWallActionSO.ShieldMode.Shield:
                    prism.ActivateShield();
                    break;
                case SeedWallActionSO.ShieldMode.SuperShield:
                    prism.ActivateSuperShield();
                    break;
            }
            return prism;
        }
    }
}
