using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A hull told of every hit a pilot lands on one of its prisms (<see cref="Prism.StrikeListener"/>, read in
    /// <see cref="Prism.Damage"/>). The Ark Race's Arks use it to show a strike in the world (<see cref="ArkStrikes"/>).
    /// </summary>
    public interface IPrismStrikeListener
    {
        /// <summary>True when a super-shielded plate of this hull steps down to a one-hit shield under a pilot's hit
        /// instead of shrugging it off.</summary>
        bool CracksSuperShields { get; }

        /// <summary>A pilot's hit reached <paramref name="prism"/> (silenced hits never do), before it is resolved.</summary>
        void OnStruck(Prism prism, Vector3 impactVector, string attackerName);
    }
}
