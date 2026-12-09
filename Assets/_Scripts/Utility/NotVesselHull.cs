using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Marks a subtree under a vessel as NOT part of its hull, so
    /// <see cref="PrismOcclusionCorridor.MeasureCircumscribedRadius"/> skips every mesh below it.
    ///
    /// Put it on the root of anything a vessel parents to itself but does not carry rigidly: a swarm or flock
    /// whose members fly free in world space, a deployed drone, a detached part. Such a child is still found by
    /// <c>GetComponentsInChildren</c>, and its distance from the vessel's origin is however far it has flown, so
    /// counting it sizes the occlusion corridor (and every other reader of the hull radius) to the flight and
    /// not to the ship. The Starling's swarm measured 1,710 world units that way.
    ///
    /// It carries no data and changes nothing that is drawn. (A <see cref="CosmicShore.Gameplay.Skimmer"/> is
    /// skipped by the measurement on its own and needs no marker.)
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class NotVesselHull : MonoBehaviour
    {
    }
}
