using CosmicShore.Utility;

﻿using UnityEngine;

namespace CosmicShore.Gameplay
{
    public static class PrismEffectHelper
    {
        /// Override if you want a different damage formula.
        public static void Damage(IVesselStatus status, PrismImpactor prismImpactor, float inertia, Vector3 course, float speed)
        {
            // Default: Course * Speed * inertia
            if (status.Player == null)
            {
                CSDebug.LogError("No player found to deal damage to prism!");
                return;
            }
            
            var damage= course * speed * inertia;
            prismImpactor.Prism.Damage(damage, status.Domain, status.PlayerName);
        }
        
        /// <param name="byGunfire">
        /// True when the striker is DIRECT GUNFIRE - a round that hit the prism itself. It only
        /// marks the destroyed-channel payload (<see cref="PrismStats.DestroyedByGunfire"/>) for
        /// the reload-by-destroying-mass weapon and changes nothing about the damage.
        /// </param>
        public static void Damage(IVesselStatus status, PrismImpactor prismImpactor, float inertia, Vector3 Velocity,
                                  bool byGunfire = false)
        {
            // Default: Course * Speed * inertia
            if (status.Player == null)
            {
                CSDebug.LogError("No player found to deal damage to prism!");
                return;
            }
            
            var damage= Velocity * inertia;
            prismImpactor.Prism.Damage(damage, status.Domain, status.PlayerName, byGunfire: byGunfire);
        }

        /// <summary>
        /// Damage a prism with a TRUE impact velocity, so the debris flies at the speed of the
        /// thing that hit it - the same speed for every prism size.
        ///
        /// The legacy <see cref="Damage(IVesselStatus, PrismImpactor, float, Vector3)"/> path
        /// hands over <c>velocity * inertia</c>, which the explosion clamp then flattens: the
        /// gain sits so far above real impact speeds that every hit saturates and the magnitude
        /// reads the same no matter what caused it.
        ///
        /// Here the vector IS the debris velocity. <see cref="Prism.Explode"/> passes it through
        /// untouched (the supplied <paramref name="debrisSpeedLimit"/> is what marks it), and
        /// that limit replaces the mismatched prefab clamp with a ceiling in the same units.
        ///
        /// Do NOT pre-multiply by the prism's volume. Explode applies no volume term at all
        /// (its old divide was pinned to 1 for its whole life and was deleted in 2026-09 when the
        /// death volume started being read correctly), so a pre-multiply survives as a straight
        /// volume multiplier - which damps small prisms (a Rhino trail prism is ~0.75) and slams
        /// large ones into the ceiling.
        /// </summary>
        /// <param name="restitution">Debris speed as a multiple of impact speed. 1 = the struck prism leaves at the speed of the striker.</param>
        /// <param name="debrisSpeedLimit">Ceiling in real speed units; 0 falls back to the explosion prefab's clamp (which will flatten it).</param>
        public static void DamageProportional(IVesselStatus status, PrismImpactor prismImpactor, Vector3 impactVelocity,
                                              float restitution, float debrisSpeedLimit)
        {
            if (status.Player == null)
            {
                CSDebug.LogError("No player found to deal damage to prism!");
                return;
            }

            prismImpactor.Prism.Damage(impactVelocity * restitution, status.Domain, status.PlayerName,
                                       debrisSpeedLimit: debrisSpeedLimit);
        }

        /// <summary>
        /// Take a prism into <paramref name="status"/>'s domain.
        ///
        /// <para><paramref name="superSteal"/> is the SHIELD clause, and it is the whole
        /// difference: an ordinary steal meeting a SHIELDED prism sheds the shield and leaves the
        /// prism where it was (<see cref="PrismTeamManager.Steal"/>), so armoured mass costs two
        /// passes and only changes hands on the second. A super steal goes through in one - the
        /// prism changes domain AND keeps its shield, because nothing in the flip clears
        /// <c>IsShielded</c>. SUPER-shielded mass is refused either way; breaking that is its own
        /// opt-in mechanic (the Rhino's energised blade, the Serpent's Pierce).</para>
        /// </summary>
        /// <para>In a Frenzy cell that turns steals into destruction the prism is destroyed instead
        /// (<see cref="FrenzyVesselRules.StealOrDestroy"/>); returns true then.</para>
        public static bool Steal(PrismImpactor impactee, IVesselStatus status, bool superSteal = false) =>
            FrenzyVesselRules.StealOrDestroy(impactee.Prism, status.PlayerName, status.Domain,
                                             status.Course * status.Speed, superSteal);

        /// <summary>
        /// The velocity a skimmer hands a prism it just destroyed: the vessel's own velocity
        /// plus the skimmer's velocity RELATIVE to the vessel at the point that actually made
        /// contact. On a swinging skimmer (the Rhino's sword) a hit near the hilt is barely
        /// more than the ship's course while a tip strike carries the full lever-arm speed of
        /// the swipe, along the swing tangent - see <see cref="SkimmerSwingKinematics"/>.
        ///
        /// Skimmers with no swing model (every rigidly-mounted sphere) have no relative
        /// motion to add, so this collapses to the vessel's own <c>Course * Speed</c>.
        /// </summary>
        /// <param name="swingScale">Designer dial on how much of the relative swing reaches the prism. 1 = the physical model.</param>
        /// <param name="maxSpeed">Ceiling on the resulting speed; 0 leaves it unclamped.</param>
        public static Vector3 ContactVelocity(SkimmerImpactor impactor, IVesselStatus status, Vector3 prismPosition,
                                              float swingScale, float maxSpeed)
        {
            var swing = impactor != null && impactor.Skimmer != null ? impactor.Skimmer.SwingKinematics : null;
            if (swing == null || !swing.IsReady)
                return status.Course * status.Speed;

            Vector3 contact = swing.ClosestBladePoint(prismPosition);
            Vector3 velocity = swing.VesselVelocity + swingScale * swing.RelativeVelocityAt(contact);
            return maxSpeed > 0f ? Vector3.ClampMagnitude(velocity, maxSpeed) : velocity;
        }
    }
}