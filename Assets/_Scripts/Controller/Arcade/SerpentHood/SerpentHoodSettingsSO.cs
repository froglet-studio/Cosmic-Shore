using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hood's tunables other than the snipe target (EndConditionOverridesSO), the snipe value
    /// (SerpentHoodScoringRuleSO) and the arena's geometry (SerpentHoodLayout, closed form): progress feedback,
    /// the crystal heart, how a hood falls and grows back, and the AI marksmen. Config separation - authored by
    /// <c>Tools/Build/author_serpent_hood_assets.py</c>, never by hand.
    ///
    /// <para><b>Difficulty is the seat's AI level</b> (Easy, Medium, Hard, Legendary - index = level - 1), never the
    /// intensity: intensity is the MAP, difficulty the OPPONENT (<c>AIDifficulty.cs</c>). Every strength is a
    /// four-rung ladder, the shape Garrett's Serpent Charge marksman uses (SERPENTCHARGE.md on
    /// <c>cece/vibrant-archimedes-n3xn3x</c>). The skill ladders are monotone toward harder (the generator asserts
    /// it, and that Legendary's aim error is inside the rifle's 1.5 deg cone while Easy's is outside it). The three
    /// STYLE ladders (preferred range, keep-away, hold) are monotone from Easy to Hard - the patient sniper - and
    /// Legendary breaks the pattern on purpose: it plays aggressively (closer, bolder, never parked for long).</para>
    /// </summary>
    [CreateAssetMenu(
        fileName = "SerpentHoodSettings",
        menuName = "ScriptableObjects/Arcade/SerpentHoodSettings")]
    public class SerpentHoodSettingsSO : ScriptableObject
    {
        [Header("Progress feedback")]
        [Tooltip("Seconds between the scope hint's idle checks and the server's other light samples.")]
        [Min(0.1f)] public float progressSampleSeconds = 0.5f;

        [Header("Crystal field (the middle of the arena, every intensity)")]
        [Tooltip("Elemental crystals in the field. Mixed elements; Time shortens the Sniper Shot's " +
                 "recovery (12 s at rest to 5.4 s at Time 10) and Charge makes each hit strip more, so the field " +
                 "is where a sniper reloads faster - in the open, in everyone's sights. 0 = no field.")]
        [Min(0)] public int fieldCrystalCount = 24;

        [Tooltip("Radius (u) of the sphere around the arena centre the field fills.")]
        [Min(1f)] public float fieldRadius = 380f;

        [Tooltip("Seconds before a collected crystal grows back in its place, so the field is never " +
                 "stripped bare for the rest of the match.")]
        [Min(0.5f)] public float fieldRegrowSeconds = 8f;

        [Tooltip("Seed for the field's layout and elements. Every peer lays the same field from it - " +
                 "no network message.")]
        public int fieldSeed = 77;

        [Header("The hoods (SerpentHoodLayout; Serpentine's core rule)")]
        [Tooltip("Prisms of a falling hood blown apart per frame, core outward, once a core block is broken.")]
        [Min(1)] public int hoodBurstPerFrame = 48;

        [Tooltip("Speed (u/s) the falling hood's prisms are thrown outward from its centre.")]
        [Min(0f)] public float hoodBurstSpeed = 40f;

        [Tooltip("Seconds before a fallen hood grows back (once no hull is inside its reach). 0 = never.")]
        [Min(0f)] public float hoodRegrowSeconds = 25f;

        [Tooltip("Prisms of a regrowing hood laid per frame.")]
        [Min(1)] public int hoodRegrowPerFrame = 40;

        [Header("AI marksmen - per AI difficulty (index = Easy 1, Medium 2, Hard 3, Legendary 4)")]
        [Tooltip("Seconds between re-choosing which rival to hunt (and re-rolling the aim error).")]
        public float[] aiRetargetSeconds = { 1.2f, 0.9f, 0.6f, 0.4f };

        [Tooltip("Aim error (deg) the AI carries for a plan's life. The rifle's cone is 1.5 deg, so an " +
                 "error above it misses unless the rival moves into the shot.")]
        public float[] aiAimErrorDegrees = { 3f, 2f, 1.2f, 0.5f };

        [Tooltip("Seconds the AI holds its scope before it may fire (its reaction).")]
        public float[] aiScopeSettleSeconds = { 1f, 0.6f, 0.3f, 0.15f };

        [Tooltip("The farthest rival (u) the AI hunts. Past it, it flies toward the field.")]
        public float[] aiHuntRange = { 1500f, 2000f, 2500f, 3000f };

        [Tooltip("The AI flies to the crystal field while its rifle has at least this many seconds of " +
                 "recovery left (it reloads faster on Time) - only when it is not dug in and no rival is inside " +
                 "its keep-away distance of the crystal. A large number = never.")]
        public float[] aiForageMinCooldownSeconds = { 999f, 7f, 5f, 3.5f };

        [Tooltip("The range (u) the AI keeps from the rival it hunts: it picks a post this far from them (behind a " +
                 "hood's cup when one is near that range) and digs in there. A sniper fights from distance, never at it.")]
        public float[] aiPreferredRange = { 1400f, 1700f, 2000f, 900f };

        [Tooltip("A rival closer than this (u) makes the AI give up its post and back off to its preferred range - " +
                 "it retreats, it does not turn to fight.")]
        public float[] aiKeepAwayDistance = { 700f, 900f, 1100f, 350f };

        [Tooltip("Seconds the AI stays dug in at a post (stopped, its stance wall growing) before it moves to another.")]
        public float[] aiHoldSeconds = { 8f, 12f, 16f, 5f };

        [Tooltip("Chance the AI cloaks right after a shot, to vanish from the pilot it just fired on.")]
        public float[] aiCloakAfterShotChance = { 0f, 0.25f, 0.5f, 0.75f };

        [Header("AI marksmen - shared")]
        [Tooltip("Within this distance (u) of its post the AI stops (B): the stopped Serpent's wall grows from the loose " +
                 "mass beside it, and it is immune to elemental debuffs while stopped (the shipped stance).")]
        [Min(1f)] public float aiPostArrivalRadius = 70f;

        [Tooltip("How far (u) back from a hood's mouth, on its axis, the AI's post in the cup is: the hood stands between " +
                 "it and the heart, and the hood's plates are in its stance wall's reach.")]
        [Min(0f)] public float aiCupDepth = 45f;

        [Tooltip("How far (u) to the side of a hood's rim the AI swings when it comes at a perch from the heart side, so " +
                 "it goes round the danger weave instead of through it.")]
        [Min(0f)] public float aiRimClearance = 80f;

        [Tooltip("A post must be at least this much nearer the preferred range (u) than staying put, or the AI digs in " +
                 "where it is.")]
        [Min(0f)] public float aiRangeBand = 350f;

        [Tooltip("Seconds the AI waits for a stop / go press to take before pressing again (the stance is a toggle, " +
                 "so a second press inside the round trip would undo the first).")]
        [Min(0.2f)] public float aiStanceRetrySeconds = 1f;

        [Tooltip("The AI raises its scope only when its rival is within this many degrees of its nose.")]
        [Range(1f, 60f)] public float aiScopeOpenAngle = 15f;

        [Tooltip("Seconds the AI tries to line up a shot before it lowers its scope.")]
        [Min(0.1f)] public float aiShotGiveUpSeconds = 3f;

        [Tooltip("Seconds of the rival's own velocity the AI leads its aim point by.")]
        [Range(0f, 2f)] public float aiLeadSeconds = 0.25f;

        [Tooltip("How strongly the AI prefers HUMAN rivals: an AI rival must be this many times cheaper " +
                 "to steal the hunt. 1 = no preference.")]
        [Min(1f)] public float aiHumanFocus = 2f;

        /// <summary>The rung for AI level <paramref name="level"/> (1 Easy - 4 Legendary, clamped) of a ladder.</summary>
        public static float Rung(float[] ladder, int level)
        {
            if (ladder == null || ladder.Length == 0) return 0f;
            return ladder[Mathf.Clamp(level - 1, 0, ladder.Length - 1)];
        }
    }
}
