using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's <b>horn gore</b> (Garrett 2026-12-14, rw-rhino-ubcxqh: "hit a rival vessel with your horn tip and its
    /// petals come loose"): a rival the HORN TIP reaches is a scored Strike that knocks its petals loose. This is the TAKE;
    /// the score, the cooldown and the contact rule are the sibling <see cref="VesselCombatHitBySkimmerEffectSO"/> in the
    /// Rhino's skimmer container (VesselCombatHitByGore), which asks <see cref="AdmitsContact"/> and calls
    /// <see cref="TakeFrom"/> for the hit it has just admitted.
    ///
    /// <para>Since the 2026-12-14 rework the gore has <b>no ram-speed floor</b> (RhinoGoreSpeed retired: a horn is a weapon
    /// at any speed, and Charge scales the Energize wave instead) and <b>no Gore Steal</b> (Charge's level 5 is Recharge
    /// now). It counts only at the horn: the rival must sit ahead of the hull, within <see cref="hornReach"/> of the horn
    /// tip (<see cref="RhinoPloughCone.TipWorld"/>). The take is flat: the fleet price of a Strike (8 points, 0.08 a petal
    /// per element), knocked loose as free crystals; during an omni-crystal <b>Stampede</b> (<see cref="RhinoStampede"/>)
    /// they land on the Rhino instead.</para>
    ///
    /// <para>PvP stays petals only (LOCKED 2026-10-10): the gore moves nobody. Decided once, on the Rhino's owner
    /// (<see cref="ElementalTransfer.ApplyAllAuthoritative"/>), like every contact take. Design:
    /// <c>R_VesselActions/RHINO_REWORK.md</c> section 4.</para>
    /// </summary>
    [CreateAssetMenu(
        fileName = "RhinoGoreBySkimmerEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Skimmer/RhinoGoreBySkimmerEffectSO")]
    public sealed class RhinoGoreBySkimmerEffectSO : VesselSkimmerEffectsSO, IContactPetalTake, IContactAdmission
    {
        [Header("Horn")]
        [Tooltip("How far from the horn tip a rival's centre may be for the contact to count as a gore, world units. " +
                 "The rival must also sit ahead of the hull. 0 = any skimmer contact gores.")]
        [SerializeField, Min(0f)] float hornReach = 20f;

        /// <summary>The Strike's fleet price per element, in normalized level units (0.08).</summary>
        static float StrikePerElement =>
            CombatHitDrain.PointsFor(CombatHitClass.Strike) / CombatHitDrain.PointsPerLevel * CombatHitDrain.NormalizedPerLevel;

        // The take runs only through TakeFrom, for the hit the reporter admitted: a scored gore and its petals are one event.
        public override void Execute(VesselImpactor impactor, SkimmerImpactor impactee) { }

        public void TakeFrom(IVesselStatus victim, IVesselStatus attacker, VesselImpactor impactor, SkimmerImpactor impactee)
        {
            if (victim == null || attacker == null) return;

            float amount = StrikePerElement;
            var form = RhinoStampede.IsActive(attacker) ? ElementalTransferForm.Steal : ElementalTransferForm.Eject;
            ElementalTransfer.ApplyAllAuthoritative(form, victim, attacker, amount,
                form == ElementalTransferForm.Eject ? attacker.Course * attacker.Speed : Vector3.zero,
                ElementalDebuffSources.VesselContact);
        }

        /// <summary>The reporter's question (<see cref="IContactAdmission"/>): did the rival meet the HORN? It must sit
        /// ahead of the hull and within <see cref="hornReach"/> of the horn tip. No speed floor.</summary>
        public bool AdmitsContact(IVesselStatus attacker, IVesselStatus victim)
        {
            if (attacker == null || victim == null) return false;
            if (hornReach <= 0f) return true;
            var hull = attacker.ShipTransform;
            var target = victim.ShipTransform;
            if (!hull || !target) return true;
            var cone = hull.GetComponentInChildren<RhinoPloughCone>();
            Vector3 tip = cone ? cone.TipWorld : hull.position;
            return RhinoHorn.Gores(hull.position, hull.forward, tip, target.position, hornReach);
        }
    }

    /// <summary>The horn's contact rule, pure so <c>RhinoReworkTests</c> can hold it.</summary>
    public static class RhinoHorn
    {
        /// <summary>True when a rival at <paramref name="rival"/> is ahead of a hull at <paramref name="hull"/> facing
        /// <paramref name="forward"/>, and within <paramref name="reach"/> of the horn tip.</summary>
        public static bool Gores(Vector3 hull, Vector3 forward, Vector3 tip, Vector3 rival, float reach) =>
            Vector3.Dot(rival - hull, forward) > 0f && (rival - tip).sqrMagnitude <= reach * reach;
    }
}
