using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// A HANDLE to one asset that must not load until it is asked for. It sits in a <c>Resources/OnDemand</c> folder
    /// under the guid of the asset it names, so <see cref="OnDemandAssets.Load{T}"/> can find that asset by key and a
    /// list can name the asset by key instead of by reference.
    ///
    /// <para>Why it exists (Docs/ON_DEMAND_ASSETS.md): a serialized reference loads its target, and everything the
    /// target references, as soon as the object holding it loads. Menu_Main held three lists that between them named
    /// every world and every creature, so entering the menu loaded all of them. A key is a string: it loads nothing.</para>
    ///
    /// <para>GENERATED, never hand-made: <c>python3 Tools/Build/on_demand.py</c> writes one handle per listed asset and
    /// <c>--check</c> fails when one is missing, stale or orphaned.</para>
    /// </summary>
    public sealed class OnDemandAssetSO : ScriptableObject
    {
        [Tooltip("The asset this handle names. Loading the handle loads it, and everything it references.")]
        [SerializeField] Object asset;

        public Object Asset => asset;
    }
}
