using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Corona's tunables other than the bloom target (EndConditionOverridesSO) and the bloom value
    /// (CoronaScoringRuleSO): the AI stingers. The arena is the cell's (SpawnableCorona) and the omni crystals are the
    /// scene's CrystalManager's. Config separation - authored by <c>Tools/Build/author_corona_assets.py</c>, never by
    /// hand.
    ///
    /// <para><b>Difficulty is the seat's AI level</b> (Easy, Medium, Hard, Legendary - index = level - 1), never the
    /// intensity: intensity is the MAP, difficulty the OPPONENT (<c>AIDifficulty.cs</c>). Every ladder is monotone
    /// toward harder; the generator asserts it and that each C# initializer below matches the authored asset.</para>
    /// </summary>
    [CreateAssetMenu(
        fileName = "CoronaSettings",
        menuName = "ScriptableObjects/Arcade/CoronaSettings")]
    public class CoronaSettingsSO : ScriptableObject
    {
        [Header("AI stingers - per AI difficulty (index = Easy 1, Medium 2, Hard 3, Legendary 4)")]
        [Tooltip("Seconds between re-choosing which rival to graze (and re-rolling the pass and gate offsets).")]
        public float[] aiRetargetSeconds = { 1.2f, 0.9f, 0.6f, 0.4f };

        [Tooltip("The farthest rival (u) the AI notices. Past it, it keeps running the heart.")]
        public float[] aiHuntRange = { 150f, 220f, 300f, 380f };

        [Tooltip("How much of the true lead the AI gives a rival it means to meet: 1 aims where the two really meet, 0 " +
                 "where the rival is now.")]
        public float[] aiLeadFraction = { 0.4f, 0.6f, 0.8f, 1f };

        [Tooltip("How far (u) to one side of the rival's hull the AI aims its pass. The skimmer reaches 10 u at Space " +
                 "0, so a wide pass misses the graze.")]
        public float[] aiGrazeOffset = { 9f, 7f, 5f, 4f };

        [Tooltip("How far (u) off a shell the AI flies while it skims for energy. The skimmer reaches 10 u; nearer is " +
                 "more skims, and more risk of the hull touching a tile (which sets off every bomb).")]
        public float[] aiSkimStandoff = { 10f, 9f, 8f, 7f };

        [Tooltip("How far off a gate's centre the AI aims, as a fraction of the gate's radius. Off centre means nearer " +
                 "the rim tiles.")]
        public float[] aiGateError = { 0.5f, 0.35f, 0.2f, 0.1f };

        [Tooltip("How far (u) from the omni crystal the AI believes it is, in a direction re-rolled for every crystal. A " +
                 "hull touches a crystal from about 18 u, so a rung above that misses most passes.")]
        public float[] aiCrystalError = { 24f, 14f, 6f, 0f };

        [Tooltip("The AI stops looking for passes and only cashes once this many bombs are planted (more bombs, bigger blooms). Never " +
                 "more than there are rivals to carry them.")]
        public float[] aiCashAtBombs = { 1f, 1f, 2f, 2f };

        [Tooltip("...or once the shared fuse has this few seconds left, whatever the count (a fuse that runs out " +
                 "blooms small).")]
        public float[] aiCashAtFuseSeconds = { 11f, 9f, 7f, 6f };

        [Tooltip("Chance the AI breaks off when it is SILENCED (its blooms score nothing until the silence ends): it " +
                 "takes no passes and times its next touch for when the silence is over.")]
        public float[] aiBreakOffWhenSilencedChance = { 0f, 0.5f, 1f, 1f };

        [Tooltip("How much a SILENCED rival is preferred (it cannot score back): its cost is divided by this. 1 = no " +
                 "preference.")]
        public float[] aiSilencedPreyFocus = { 1f, 1f, 1.5f, 2f };

        [Header("AI stingers - shared")]
        [Tooltip("How strongly the AI prefers HUMAN rivals: an AI rival must be this many times cheaper to steal the " +
                 "pass. 1 = no preference.")]
        [Min(1f)] public float aiHumanFocus = 2f;

        [Tooltip("The autopilot's nose lead (AIPilot.NoseLeadGain): how hard the pilot corrects for the hull's nose " +
                 "lagging its stick. The same at every level: skill is what the AI believes, not how it flies.")]
        [Min(0f)] public float aiNoseLeadGain = 2.5f;

        [Tooltip("How far (in turning radii) the AI runs out past a crystal before it turns back in. Two is the least " +
                 "that reaches a point from any heading.")]
        [Min(1f)] public float aiRunwayTurns = 1.9f;

        [Tooltip("The furthest (in turning radii) a silenced AI runs out while it waits for the silence to end.")]
        [Min(1f)] public float aiFurthestTurns = 2.8f;

        [Tooltip("How near (u) the hull must pass a crystal to touch it, when judging whether it can still be reached.")]
        [Min(1f)] public float aiTouchRadius = 18f;

        [Tooltip("The longest pass (s to the meeting point) the AI leaves the crystal for.")]
        [Min(0.1f)] public float aiPassSeconds = 1.5f;

        [Tooltip("How far (degrees) off its course a meeting point may lie for the AI to take the pass.")]
        [Range(1f, 90f)] public float aiPassConeDegrees = 30f;

        [Tooltip("The leash: how far (u) from the centre of the heart a pass may be.")]
        [Min(50f)] public float aiLeashRadius = 260f;

        [Tooltip("Coming in, how far (degrees of the shell) from its straight line a gate may lie for the AI to go " +
                 "through it.")]
        [Range(0f, 90f)] public float aiGateDetourDegrees = 12f;

        [Tooltip("How far (u) ahead along its heading the AI looks for the next stretch of shell to skim.")]
        [Min(10f)] public float aiSkimLookahead = 60f;

        /// <summary>The rung for AI level <paramref name="level"/> (1 Easy - 4 Legendary, clamped) of a ladder.</summary>
        public static float Rung(float[] ladder, int level)
        {
            if (ladder == null || ladder.Length == 0) return 0f;
            return ladder[Mathf.Clamp(level - 1, 0, ladder.Length - 1)];
        }
    }
}
