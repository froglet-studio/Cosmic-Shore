using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Sirocco's tunables other than the prism target (EndConditionOverridesSO): lead feedback and
    /// the AI's erosion runs. Config separation - authored by
    /// <c>Tools/Build/author_sirocco_assets.py</c>, never by hand.
    /// </summary>
    [CreateAssetMenu(
        fileName = "SiroccoSettings",
        menuName = "ScriptableObjects/Arcade/SiroccoSettings")]
    public class SiroccoSettingsSO : ScriptableObject
    {
        [Header("Arena - the flues")]
        [Tooltip("The prism the flues are laid with (SiroccoArena; the environment prism the other mode-laid " +
                 "structures use). Empty lays no flues, and the match is the forest alone.")]
        public Prism arenaPrism;

        [Header("Lead feedback")]
        [Tooltip("Fraction of the prism target the leading domain must reach before a lead change " +
                 "is announced - the opening lead flips on every prism. A FRACTION, so moving the " +
                 "target moves it with it.")]
        [Range(0.05f, 0.9f)] public float leadAnnounceFraction = 0.2f;

        [Tooltip("Seconds between server-side progress samples.")]
        [Min(0.1f)] public float progressSampleSeconds = 0.5f;

        [Header("AI - erosion runs")]
        [Tooltip("Seconds between an AI's re-reads of the densest hostile mass. Between reads it " +
                 "keeps flying the same run, so it finishes a pass rather than turning away " +
                 "halfway through a stand on a 45 deg/s hull.")]
        [Min(0.5f)] public float aiRetargetSeconds = 4f;

        [Tooltip("How far ABOVE the hostile mass (along its OWN up axis) an AI aims its hull, so the " +
                 "forest passes through the dust capsule hanging below it rather than into the " +
                 "hull. Half the resting 60-unit capsule.")]
        [Min(0f)] public float aiDustHover = 30f;

        [Header("AI - flue runs")]
        [Tooltip("An AI skips a flue with fewer slabs than this left for its team (neutral, or a rival's), and " +
                 "flies the forest once every flue is under it.")]
        [Min(1)] public int aiFlueMinStanding = 20;

        [Tooltip("How close an AI comes to its line-up point (300 u outside a flue's mouth, on the axis) before it " +
                 "turns down the axis.")]
        [Min(10f)] public float aiTubeArriveDistance = 60f;

        [Tooltip("Seconds an AI gives each leg of a flue run (to the line-up point, then down the axis and through) " +
                 "before it gives the run up. 0 = the AI never flies a flue.")]
        [Min(0f)] public float aiTubeLegSeconds = 22f;

        [Tooltip("Seconds an AI waits for a mode-switch press to round-trip before asking again.")]
        [Min(0.1f)] public float aiModeRetrySeconds = 1f;
    }
}
