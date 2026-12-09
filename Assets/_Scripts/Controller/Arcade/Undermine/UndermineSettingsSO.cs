using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Undermine's tunables other than the round length (<c>EndConditionOverridesSO.undermineRoundSeconds</c>): how often
    /// the server posts the volume books, the lead feedback and the AI's steering (UNDERMINE.md). The arena is the cell
    /// config's (a bare nucleus cell at I1, Shatterplane's plates from I2), the omni crystals the scene's
    /// CrystalManager's, the starting elements the card's. Authored by <c>Tools/Build/author_undermine_assets.py</c>,
    /// never by hand.
    ///
    /// <para><b>Difficulty is the seat's AI level</b> (Easy, Medium, Hard, Legendary - index = level - 1), never the
    /// intensity. Every ladder is monotone toward harder; the generator asserts it and that each C# initializer below
    /// matches the authored asset.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "UndermineSettings", menuName = "ScriptableObjects/Arcade/UndermineSettings")]
    public class UndermineSettingsSO : ScriptableObject
    {
        [Header("Volume books")]
        [Tooltip("Seconds between the server posting every pilot's volume books (VC + VD) as their live score.")]
        [Min(0.1f)] public float booksSampleSeconds = 0.5f;

        [Header("Lead feedback")]
        [Tooltip("No lead-change toast before this many seconds into the round (the opening is noise).")]
        [Min(0f)] public float leadAnnounceAfterSeconds = 20f;

        [Tooltip("At least this many seconds between two lead-change toasts.")]
        [Min(1f)] public float leadAnnounceMinGapSeconds = 10f;

        [Header("AI - per AI difficulty (index = Easy 1, Medium 2, Hard 3, Legendary 4)")]
        [Tooltip("Seconds between the AI's choices of where to go (a raid, a crystal, a plate or open space to build in).")]
        public float[] aiRetargetSeconds = { 3.5f, 2.8f, 2.1f, 1.5f };

        [Tooltip("Chance the AI goes RAIDING when a rival is in range: just behind them, where their freshest trail is, " +
                 "so its next soliton swallows it (volume taken from another team, VD).")]
        public float[] aiRaidChance = { 0.15f, 0.25f, 0.35f, 0.45f };

        [Tooltip("The farthest rival (u) the AI raids.")]
        public float[] aiRaidRange = { 300f, 450f, 600f, 800f };

        [Tooltip("How many seconds of a rival's course BEHIND them the AI steers for: their trail, just laid.")]
        public float[] aiRaidBehindSeconds = { 0.5f, 1f, 1.5f, 2f };

        [Tooltip("Chance the AI MINES a plate (where the arena has plates) rather than building in open space: with Steal " +
                 "the swallowed plate is its own volume, and fired out toward a rival it breaks their mass.")]
        public float[] aiMineChance = { 0.3f, 0.45f, 0.6f, 0.7f };

        [Tooltip("How many choices the AI spends mining one plate before it moves on.")]
        public float[] aiChoicesPerPlate = { 2f, 3f, 4f, 5f };

        [Tooltip("Chance the AI's next plate is the one lying between it and the nearest rival, so what its soliton " +
                 "fires out of the far side flies on into the rival's mass, rather than simply the nearest plate.")]
        public float[] aiAimAtRivalChance = { 0.1f, 0.3f, 0.5f, 0.7f };

        [Tooltip("How far (u) off its chosen point the AI steers, re-rolled each choice.")]
        public float[] aiAimError = { 100f, 65f, 35f, 15f };

        [Header("AI - shared")]
        [Tooltip("The farthest omni crystal (u) the AI turns aside for.")]
        [Min(0f)] public float aiCrystalReach = 400f;

        [Tooltip("How far out across a plate's face (as a share of its radius) the AI's mining points reach.")]
        [Range(0f, 1f)] public float aiFaceSpread = 0.8f;

        [Tooltip("The farthest plate (u) the AI counts as lying toward a rival; past it, it takes the nearest plate.")]
        [Min(0f)] public float aiPlateRange = 900f;

        [Tooltip("How far (u) outside the nucleus the AI's building points start.")]
        [Min(0f)] public float aiLayClearance = 120f;

        [Tooltip("How far out the AI's building points reach, as a share of the membrane's radius.")]
        [Range(0.1f, 1f)] public float aiLayOuterFraction = 0.75f;
    }
}
