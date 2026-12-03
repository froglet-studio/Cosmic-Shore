using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Treeline's tuning (TREELINE.md): how often the server posts the volume books, the lead feedback and the AI's
    /// line through the avenues. The field is <see cref="TreelineGrove"/>; the round length lives in
    /// <c>EndConditionOverridesSO.treelineRoundSeconds</c>. Every AI ladder is indexed by the seat's AI level (Easy,
    /// Medium, Hard, Legendary), never by the intensity (<c>AIDifficulty.cs</c>).
    /// </summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Games/Treeline Settings", fileName = "TreelineSettings")]
    public class TreelineSettingsSO : ScriptableObject
    {
        [Header("Volume books")]
        [Tooltip("Seconds between the server posting every pilot's volume books (VC + VD) as their live score.")]
        [Min(0.1f)] public float booksSampleSeconds = 0.5f;

        [Header("Lead feedback")]
        [Tooltip("Seconds into the round before a lead change is announced at all (the opening is noise).")]
        [Min(0f)] public float leadAnnounceAfterSeconds = 20f;

        [Tooltip("The least gap, in seconds, between two lead-change toasts.")]
        [Min(1f)] public float leadAnnounceMinGapSeconds = 10f;

        [Header("AI - the line through an avenue (ladders: Easy, Medium, Hard, Legendary)")]
        [Tooltip("How far before an avenue's mouth an AI lines up, and how far past the far mouth it flies before " +
                 "turning for the next, in units.")]
        [Min(20f)] public float aiRunUp = 140f;

        [Tooltip("Points an AI flies down a bore. More points hold a curved avenue more closely.")]
        [Range(2, 12)] public int aiBoreSamples = 6;

        [Tooltip("An AI moves on to its next point when it is within this many units of the current one.")]
        [Min(5f)] public float aiArriveDistance = 30f;

        [Tooltip("An AI gives up on an avenue it has not finished after this many seconds and picks again.")]
        public float[] aiAvenueTimeoutSeconds = { 22f, 18f, 15f, 12f };

        [Tooltip("How much a prism in a RIVAL's colour is worth to an AI choosing its next avenue, against 1 for a " +
                 "neutral prism. A stolen rival prism counts in both books, so 2 is the true value; below 1 the AI " +
                 "leaves rivals' avenues alone.")]
        public float[] aiRivalPrismWeight = { 0.5f, 1f, 1.5f, 2f };

        [Tooltip("An avenue with fewer prisms than this left to take is not worth a pass.")]
        public float[] aiMinPrismsWorthAPass = { 30f, 20f, 12f, 6f };

        /// <summary>The rung for AI level <paramref name="level"/> (1 Easy - 4 Legendary, clamped) of a ladder; 0 for an
        /// empty one.</summary>
        public static float Rung(float[] ladder, int level)
        {
            if (ladder == null || ladder.Length == 0) return 0f;
            return ladder[Mathf.Clamp(level - 1, 0, ladder.Length - 1)];
        }
    }
}
