using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A mode's say over WHERE round an authored anchor a crystal stands. <see cref="CrystalManager"/> asks the one on
    /// its own GameObject before it falls back to its random shell (<c>anchorJitterRadius</c>). It is asked only where
    /// positions are decided (the server), and the position then replicates like any other. A scene with none is
    /// exactly as it was; Skim Race is the only one today (<see cref="SkimRaceHoops"/>).
    /// </summary>
    public interface ICrystalAnchorPlacement
    {
        /// <summary>Where a crystal spawned against <paramref name="anchor"/> stands. <paramref name="intensity"/> is
        /// the manager's own, the one a <see cref="CrystalRaceRing"/> sizes its mouth by; <paramref name="crystalPrefab"/>
        /// is the crystal it spawns. False = use the random shell.</summary>
        bool TryPlaceAroundAnchor(Vector3 anchor, int intensity, Crystal crystalPrefab, out Vector3 position);
    }
}
