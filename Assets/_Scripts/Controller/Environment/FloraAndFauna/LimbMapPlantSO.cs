using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One plant from the plant maker, as a table: every prism's place, turn and size, and the limb that carries it.
    /// Written by <c>Tools/Build/author_limb_map_flora_assets.py</c> and never by hand - the generator proves the rules
    /// <see cref="LimbMapFlora"/> relies on (a parent before its child, no prism through another, the crystal clear) from
    /// this table alone.
    /// </summary>
    [CreateAssetMenu(fileName = "Limb Map Plant", menuName = "ScriptableObjects/DataContainers/" + nameof(LimbMapPlantSO))]
    public class LimbMapPlantSO : ScriptableObject
    {
        [Serializable]
        public struct Site
        {
            [Tooltip("The prism this one's limb grows from, always earlier in the list. -1 = the crystal.")]
            public int Parent;

            [Tooltip("Where the limb leaves its parent's limb.")]
            public Vector3 Start;

            [Tooltip("Where the limb ends.")]
            public Vector3 End;

            [Tooltip("The prism's centre, on the limb.")]
            public Vector3 At;

            [Tooltip("The prism's turn; its forward runs along the limb.")]
            public Quaternion Turn;

            [Tooltip("The prism's full size, long side forward.")]
            public Vector3 Size;
        }

        [Tooltip("The Time plant, in units from its crystal with up along +y, in the order it grows. The other three " +
                 "elements are this table scaled (LimbMapFlora.SpreadOf, SizeOf).")]
        [SerializeField] Site[] sites = Array.Empty<Site>();

        public int Count => sites.Length;

        public ref readonly Site this[int i] => ref sites[i];
    }
}
