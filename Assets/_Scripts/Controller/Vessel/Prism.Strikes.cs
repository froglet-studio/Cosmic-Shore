using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A prism that is a plate of a hull showing its strikes (the Ark Race's Arks, <see cref="ArkStrikes"/>).
    /// </summary>
    public partial class Prism
    {
        /// <summary>
        /// The hull this prism is a plate of, when that hull shows its strikes: told of every hit a pilot lands on it in
        /// <see cref="Damage"/>. Null (the default, and after every pool reuse) for any other prism.
        /// </summary>
        public IPrismStrikeListener StrikeListener { get; set; }

        /// <summary>
        /// A pilot's hit on a plate of a hull that shows its strikes (read in <see cref="Damage"/> after the silence gate):
        /// the hull hears it, and when the hull opts its super shields into cracking under fire, a super-shielded plate
        /// steps down to a one-hit shield, shedding the super shield as debris, instead of shrugging the shot off. So a
        /// plate wears down super-shielded, shielded, plain, broken. Creature bites keep their own armour rule
        /// (GnawArmour). True when the hit was spent on the crack.
        /// </summary>
        bool StruckOnHull(Vector3 impactVector, string playerName, bool byCreature, bool devastate, float debrisSpeedLimit)
        {
            var strikes = StrikeListener;
            if (strikes == null || byCreature) return false;
            strikes.OnStruck(this, impactVector, playerName);
            if (!strikes.CracksSuperShields || devastate || prismProperties is not { IsSuperShielded: true }) return false;
            DeactivateShields(impactVector, debrisSpeedLimit);   // the super shield sheds as debris
            ActivateShield();                                     // and a one-hit shield is left
            return true;
        }
    }
}
