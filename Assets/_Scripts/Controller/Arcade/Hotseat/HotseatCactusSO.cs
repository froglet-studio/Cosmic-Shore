using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The shape of one Cacti (CactiFlora) as it stood in a Breach match, about its middle: where every block and stalk is.
    /// Hotseat draws it, in white, at the centre of the nucleus. Recorded, not generated: nothing rewrites it.
    /// </summary>
    public class HotseatCactusSO : ScriptableObject
    {
        public SpawnPoint[] blocks;
        public SpawnPoint[] stalks;
    }
}
