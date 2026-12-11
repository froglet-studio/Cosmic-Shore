using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Dustup's tunables other than the point target (EndConditionOverridesSO) and the point
    /// value (DustupScoringRuleSO): progress feedback and the AI hunters. Config separation -
    /// authored by <c>Tools/Build/author_dustup_assets.py</c>, never by hand.
    /// </summary>
    [CreateAssetMenu(
        fileName = "DustupSettings",
        menuName = "ScriptableObjects/Arcade/DustupSettings")]
    public class DustupSettingsSO : ScriptableObject
    {
        [Header("The petal bank (elemental crystal pickups)")]
        [Tooltip("Elemental crystals standing in the Boneyard, by intensity (index = intensity - 1). The dust " +
                 "takes only petals a rival HOLDS, and at I1 every hull starts with none, so these are what there " +
                 "is to shred. Many at I1 (everyone is soon worth dusting), few at I4 (a petal is rare, and the " +
                 "pilot holding it is the target).")]
        public int[] elementalCrystalCountByIntensity = { 18, 12, 8, 6 };

        /// <summary>The bank's size for <paramref name="intensity"/> (1-based, clamped).</summary>
        public int CrystalCountFor(int intensity)
        {
            if (elementalCrystalCountByIntensity == null || elementalCrystalCountByIntensity.Length == 0) return 0;
            int i = Mathf.Clamp(intensity, 1, elementalCrystalCountByIntensity.Length) - 1;
            return Mathf.Max(0, elementalCrystalCountByIntensity[i]);
        }

        [Tooltip("Radius of the shell the crystals scatter through (equal-volume draw). Dog Fight scatters its own " +
                 "through 400 in the same Boneyard.")]
        [Min(1f)] public float crystalScatterRadius = 420f;

        [Tooltip("Scatter seed: every peer lays the same crystals in the same places.")]
        public int crystalScatterSeed = 59;

        [Tooltip("Seconds after a crystal is taken before its slot grows a new one. 0 = the bank never refills.")]
        [Min(0f)] public float crystalRegrowSeconds = 10f;

        [Header("Progress feedback")]
        [Tooltip("Fraction of the point target at which the LEADING DOMAIN crosses the first " +
                 "milestone (toast + alert haptic). A FRACTION, so moving the target moves the " +
                 "milestones with it. Feedback only.")]
        [Range(0.05f, 0.9f)] public float firstMilestoneFraction = 0.25f;

        [Tooltip("Fraction of the point target at which the leading domain crosses the second " +
                 "milestone. Feedback only.")]
        [Range(0.1f, 0.95f)] public float secondMilestoneFraction = 0.5f;

        [Tooltip("Seconds between server-side progress samples.")]
        [Min(0.1f)] public float progressSampleSeconds = 0.5f;

        [Header("AI hunters")]
        [Tooltip("Seconds between AI rival re-selections. The chase point tracks a live position " +
                 "every frame; only the CHOICE of rival is made on this cadence.")]
        [Min(0.25f)] public float aiRetargetSeconds = 1.5f;

        [Tooltip("Seconds of the rival's own velocity the AI leads its chase point by. Short: " +
                 "both hulls are slow, and a long lead on a 45 deg/s turner overshoots.")]
        [Range(0f, 3f)] public float aiInterceptLeadSeconds = 0.5f;

        [Tooltip("How strongly the AI prefers HUMAN rivals over AI rivals: an AI rival must be " +
                 "this many times closer than a human to steal the chase. 1 = pure nearest.")]
        [Min(1f)] public float aiHumanFocus = 3f;

        [Tooltip("How far ABOVE its rival (along its OWN up axis) the AI aims its hull. The dust " +
                 "is a capsule hanging BELOW the Butterfly - 60 units long at rest (Space " +
                 "lengthens it to 150) and 24 across - so a hull that flies AT a rival hits them " +
                 "with its body and misses with its dust. Half the resting capsule puts the " +
                 "rival in the middle of it.")]
        [Min(0f)] public float aiDustHover = 30f;

        [Tooltip("An AI with no rival worth dusting flies for a bank crystal within this many units.")]
        [Min(0f)] public float aiCrystalReach = 600f;

        [Tooltip("A rival who holds NO petals must be this many times closer than one who does before an AI " +
                 "hunts it: dust over an empty rival takes nothing and scores nothing. 1 = petals are ignored.")]
        [Min(1f)] public float aiEmptyRivalPenalty = 4f;

        [Tooltip("Seconds an AI waits for a mode-switch press to round-trip through the server " +
                 "before it asks again. The switch is a TOGGLE, so a second press inside the round " +
                 "trip would undo the first.")]
        [Min(0.1f)] public float aiModeRetrySeconds = 1f;
    }
}
