using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Bends' AI numbers: whom an AI Dolphin points its blast at and how far ahead of them. The bend target lives in
    /// EndConditionOverridesSO and the hit value on BendsScoringRuleSO. Config separation - authored by
    /// <c>Tools/Build/author_bends_assets.py</c>, never by hand.
    ///
    /// <para>The <c>ai*</c> fields are the ones a Charge AI search may move (it reads them by that prefix); a human's
    /// extra pull (<see cref="aiHumanFocus"/>) is a design call and never searched. The two <c>blast*</c> fields mirror
    /// the weapon, so they carry no prefix: a search that moved them would teach the AI a blast the game does not have.</para>
    /// </summary>
    [CreateAssetMenu(
        fileName = "BendsSettings",
        menuName = "ScriptableObjects/Arcade/BendsSettings")]
    public class BendsSettingsSO : ScriptableObject
    {
        [Header("AI aim")]
        [Tooltip("Seconds between AI rival re-selections for the DRIFT AIM. Between samples the AI keeps aiming at the " +
                 "pilot it already picked - the aim point tracks a live position every frame; only the CHOICE is made on " +
                 "this cadence. Steering is untouched: the AI still seeks crystals.")]
        [Min(0.1f)] public float aiRetargetSeconds = 1.25f;

        [Tooltip("EXTRA seconds of lead on top of the blast wavefront's own travel time (see LeadSeconds): the beat " +
                 "between the aim being read and the crystal actually being collected.")]
        [Min(0f)] public float aiInterceptLeadSeconds = 0.35f;

        [Tooltip("Beyond this distance the AI does not aim at a rival: the blast cannot reach, and the platform default " +
                 "(aim at a mass cluster) resumes, which keeps its own energy topped up. It should track the blast's reach.")]
        [Min(1f)] public float aiMaxRange = 2400f;

        [Tooltip("How strongly the AI prefers a SILENCED rival (a bent pilot, whose own blast harms nothing until the " +
                 "silence ends): the rival reads as this many times closer than it is. 1 = no preference.")]
        [Min(1f)] public float aiSilencedFocus = 2f;

        [Tooltip("How strongly the AI prefers a HUMAN rival: a human reads as this many times closer than they are. " +
                 "1 = no preference. The range gate runs on TRUE distance, so it can never aim at a pilot out of reach.")]
        [Min(1f)] public float aiHumanFocus = 3f;

        [Header("The blast, mirrored from AOEConicExplosion.prefab")]
        [Tooltip("The prefab's authored axial reach (height). Retune it together with the prefab.")]
        [Min(1f)] public float blastReach = 2400f;

        [Tooltip("The prefab's authored ExplosionDuration in seconds. The cone grows sin-eased over it.")]
        [Min(0.1f)] public float blastDuration = 2.7f;

        /// <summary>
        /// Seconds of the rival's own travel to aim ahead by at <paramref name="distance"/>: the time the blast wavefront
        /// takes to get there, plus the authored extra. The cone's axial growth is <c>reach * sin(t / duration * PI/2)</c>
        /// (<see cref="AOEConicExplosion"/>), so the arrival time is the INVERSE of that ease. Beyond the reach it clamps
        /// to the full duration, which the range gate makes unreachable.
        /// </summary>
        public float LeadSeconds(float distance)
        {
            float f = Mathf.Clamp01(distance / blastReach);
            return (2f * blastDuration / Mathf.PI) * Mathf.Asin(f) + aiInterceptLeadSeconds;
        }

        /// <summary>How attractive a rival is to aim at, lowest first: the squared distance, with a human and a silenced
        /// rival each read as their focus times closer. The two multiply.</summary>
        public float AimScore(float sqrDistance, bool isHuman, bool isSilenced)
        {
            if (isHuman) sqrDistance /= aiHumanFocus * aiHumanFocus;
            if (isSilenced) sqrDistance /= aiSilencedFocus * aiSilencedFocus;
            return sqrDistance;
        }
    }
}
