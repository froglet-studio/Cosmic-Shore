using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// An OMNI crystal collected by a Serpent re-shields its seed walls (the effect sits in the
    /// omni list of the Serpent's container only; Garrett, 2026-12-09: "only the omnicrystal should
    /// shield the walls"; from 2026-10-10 it had sat in all five lists): the crystal morphs into
    /// beams, one to the seed of every active wall the Serpent owns (a super-shielded cloak wall,
    /// or the stance's wall while the Serpent stays stopped), and a shield ripples through each
    /// wall from the seed outward (<see cref="SerpentWallAssembler"/>, SERPENT_SEED_WALL.md). Lockdown's danger
    /// panels no longer wait for a crystal: they seal holes as they close.
    ///
    /// Crystal effects are broadcast, so this runs on every peer against each peer's own copy of
    /// the walls, the same way the walls themselves are built.
    /// </summary>
    [CreateAssetMenu(
        fileName = "SerpentWallShieldByCrystalEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Crystal/SerpentWallShieldByCrystalEffectSO")]
    public class SerpentWallShieldByCrystalEffectSO : VesselCrystalEffectSO
    {
        [Tooltip("Runtime GameData: its shared ColorSet tints the beams in the Serpent's domain " +
                 "colour, the same source the sniper tracer reads.")]
        [SerializeField] private GameDataSO gameData;

        public override void Execute(VesselImpactor vesselImpactor, CrystalImpactData data)
        {
            var status = vesselImpactor?.Vessel?.VesselStatus;
            if (status == null) return;

            Vector3 from = data.Origin.Valid
                ? data.Origin.Position
                : (status.ShipTransform ? status.ShipTransform.position : Vector3.zero);

            var colorSet = gameData != null ? gameData.ThemeManagerData?.ColorSet : null;
            Color colour = colorSet != null ? colorSet.GetDomainSignalColor(status.Domain) : Color.white;

            SerpentWallAssembler.ReshieldWallsOf(status, from, colour);
        }
    }
}
