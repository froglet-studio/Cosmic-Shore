using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Haul's tuning (HAUL.md): the lead feedback and the AI hauler (<see cref="HaulHauler"/>). The field is <see cref="HaulField"/>; the
    /// round length lives in <c>EndConditionOverridesSO.haulRoundSeconds</c>. Every AI ladder is indexed by the seat's
    /// AI level (Easy, Medium, Hard, Legendary), never by the intensity (<c>AIDifficulty.cs</c>).
    /// </summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Games/Haul Settings", fileName = "HaulSettings")]
    public class HaulSettingsSO : ScriptableObject
    {
        [Header("Lead feedback")]
        [Tooltip("Seconds into the round before a lead change is announced at all (the opening is noise).")]
        [Min(0f)] public float leadAnnounceAfterSeconds = 20f;

        [Tooltip("The least gap, in seconds, between two lead-change toasts.")]
        [Min(1f)] public float leadAnnounceMinGapSeconds = 10f;

        [Tooltip("Seconds between the server's lead samples.")]
        [Min(0.1f)] public float progressSampleSeconds = 1f;

        [Header("AI - haul or raid (ladders: Easy, Medium, Hard, Legendary)")]
        [Tooltip("Seconds between an AI's haul/raid decisions.")]
        [Min(0.5f)] public float aiDecisionSeconds = 5f;

        [Tooltip("An AI raids (laps a hoop a rival holds, stealing it back) while its domain trails the best rival by more " +
                 "than this fraction. 1 = never raids.")]
        public float[] aiRaidDeficitFraction = { 1f, 0.3f, 0.15f, 0.05f };

        [Tooltip("An AI raids in the last N seconds regardless of the score. 0 = never.")]
        public float[] aiLateRaidSeconds = { 0f, 15f, 25f, 35f };

        [Tooltip("Seconds before an AI re-picks the hoop it is flying toward (one it is lapping is kept until it is " +
                 "worked through).")]
        public float[] aiRetargetSeconds = { 12f, 9f, 7f, 5f };

        [Tooltip("How far (u) off the true lap an AI may hold a ring, re-rolled each ring. The ball takes a ring only " +
                 "within about 9 u of it; past that the chain cuts the ring instead, and nobody scores it.")]
        public float[] aiLapError = { 12f, 8f, 4f, 0f };

        [Header("AI - the lap (shared)")]
        [Tooltip("Laps an AI gives each ring before it moves out to the next (a ring that still mostly stands, a " +
                 "shielded rind or a rival's armour, gets the same again, once).")]
        [Min(1f)] public float aiRingLaps = 1.4f;

        [Tooltip("Degrees ahead round the lap the AI steers at: larger is a smoother lap.")]
        [Range(5f, 80f)] public float aiLapLeadDegrees = 40f;

        [Tooltip("How close (u) to a hoop's plane, inside its first ring, counts as in it: the lap starts.")]
        [Min(5f)] public float aiEnterPlaneBand = 50f;

        [Tooltip("Seconds between an AI's checks that its Winch is still held while it laps (the hull's own sling " +
                 "policy may let it go on a corner).")]
        [Min(0.1f)] public float aiWinchCheckSeconds = 0.5f;

        [Tooltip("Seconds between the server's counts of the field for the AI (who holds what, ring by ring).")]
        [Min(0.1f)] public float aiCensusSeconds = 0.5f;

        /// <summary>The rung for AI level <paramref name="level"/> (1 Easy - 4 Legendary, clamped) of a ladder; 0 for an
        /// empty one.</summary>
        public static float Rung(float[] ladder, int level)
        {
            if (ladder == null || ladder.Length == 0) return 0f;
            return ladder[Mathf.Clamp(level - 1, 0, ladder.Length - 1)];
        }
    }
}
