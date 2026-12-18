using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>What decides whether a cell is in Frenzy.</summary>
    public enum CellFrenzyMeasure
    {
        /// <summary>The whole cell's live volume, every domain summed (the platform's rule).</summary>
        WholeCell = 0,

        /// <summary>
        /// The largest single domain's live volume (Jade, Ruby or Gold; every source counts: trail, flora, fauna
        /// bodies, the controlling squad's own mass included). On the volume indicator this is that domain's wedge
        /// reaching the centre.
        /// </summary>
        LargestDomain = 1,
    }

    /// <summary>
    /// Rules a mode lays over EVERY cell while it runs (<c>Cell.SetModeRules</c>): which volume trips a Frenzy, the
    /// fauna spawn cadence and wave size, and how a cell shows control and Frenzy on its nucleus and on the volume
    /// indicator's timer ring. The cell configs and spawn profiles stay as authored, so a world shared with freestyle
    /// keeps its freestyle numbers; the voyage harbour applies the Missions set (Garrett, 2026-12-01).
    /// </summary>
    [CreateAssetMenu(fileName = "CellRuleSet", menuName = "ScriptableObjects/Environment/Cell Rule Set")]
    public sealed class CellRuleSetSO : ScriptableObject
    {
        [Header("Frenzy")]
        [SerializeField, Tooltip("What trips a Frenzy. LargestDomain: any ONE domain's live volume (all of it, the " +
                                 "controlling squad's own included) reaching the cell's FrenzyEnterVolume; the cell " +
                                 "leaves Frenzy when every domain is back below FrenzyExitVolume (the same buffer). " +
                                 "WholeCell: the platform rule, every domain summed. Every cell plays WholeCell since " +
                                 "Garrett's 2026-12-18 one-rule decision (MissionCellRules included).")]
        CellFrenzyMeasure frenzyMeasure = CellFrenzyMeasure.WholeCell;

        [Header("Fauna spawning")]
        [SerializeField, Min(0f), Tooltip("Seconds between fauna spawn ticks in every cell. 0 = each spawn profile's " +
                                          "own BaseFaunaSpawnTime.")]
        float faunaSpawnIntervalSeconds = 120f;

        [SerializeField, Min(0f), Tooltip("Multiplier on the amount each tick spawns (a full wave's size, or the seed " +
                                          "floor a seeder tops up to). 0 = keep the spawn RATE: the interval above " +
                                          "divided by the profile's own BaseFaunaSpawnTime (new amount = old amount x " +
                                          "(interval / old interval)). Each species' MaxLivePopulation still caps it.")]
        float faunaAmountScale;

        [SerializeField, Min(0f), Tooltip("Seconds a spawn wave is released over instead of all in one burst of " +
                                          "frames. 0 = the spawner's own per-frame batches only.")]
        float waveReleaseSeconds = 0.75f;

        [Header("Nucleus and timer ring")]
        [SerializeField, Tooltip("The nucleus wears its claimant's domain colour (from the worn colour set) and turns " +
                                 "the danger colour during a Frenzy; the volume indicator's timer ring turns the " +
                                 "danger colour with it.")]
        bool showControlAndFrenzy = true;

        [SerializeField, Min(0.01f), Tooltip("Seconds the nucleus eases from one colour to the next.")]
        float nucleusEaseSeconds = 0.6f;

        [SerializeField, Min(0f), Tooltip("Pulses per second on the nucleus and the timer ring during a Frenzy, so the " +
                                          "Frenzy reads in every colour set (Fire and Ruby are close in some). 0 = no " +
                                          "pulse.")]
        float frenzyPulseHz = 1.5f;

        [SerializeField, Range(0f, 1f), Tooltip("How deep the Frenzy pulse dims: 0 = none, 1 = down to black at the " +
                                                "bottom of each pulse.")]
        float frenzyPulseDepth = 0.5f;

        public CellFrenzyMeasure FrenzyMeasure => frenzyMeasure;
        public float FaunaSpawnIntervalSeconds => faunaSpawnIntervalSeconds;
        public float FaunaAmountScale => faunaAmountScale;
        public float WaveReleaseSeconds => waveReleaseSeconds;
        public bool ShowControlAndFrenzy => showControlAndFrenzy;
        public float NucleusEaseSeconds => nucleusEaseSeconds;
        public float FrenzyPulseHz => frenzyPulseHz;
        public float FrenzyPulseDepth => frenzyPulseDepth;

        /// <summary>The fauna spawn period a cell whose profile authors <paramref name="profileSeconds"/> runs.</summary>
        public float ResolveSpawnPeriod(float profileSeconds) =>
            faunaSpawnIntervalSeconds > 0f ? faunaSpawnIntervalSeconds : profileSeconds;

        /// <summary>The multiplier on each tick's amount for a profile authored at <paramref name="profileSeconds"/>.</summary>
        public float ResolveAmountScale(float profileSeconds) =>
            faunaAmountScale > 0f ? faunaAmountScale : KeepRateScale(ResolveSpawnPeriod(profileSeconds), profileSeconds);

        /// <summary>
        /// The amount multiplier that keeps the spawn rate when the period moves from <paramref name="oldSeconds"/> to
        /// <paramref name="newSeconds"/>: new / old (amount per second is unchanged). 1 when either period is unset.
        /// </summary>
        public static float KeepRateScale(float newSeconds, float oldSeconds) =>
            newSeconds > 0f && oldSeconds > 0f ? newSeconds / oldSeconds : 1f;

        /// <summary><paramref name="amount"/> scaled and rounded to whole creatures; never below 1 for a non-zero amount.</summary>
        public static int ScaleAmount(int amount, float scale)
        {
            if (amount <= 0) return 0;
            if (scale <= 0f || Mathf.Approximately(scale, 1f)) return amount;
            return Mathf.Max(1, Mathf.RoundToInt(amount * scale));
        }

        /// <summary>
        /// How many of a <paramref name="count"/>-creature wave are due <paramref name="elapsed"/> seconds into a release
        /// spread evenly over <paramref name="window"/> seconds: the first at once, the last at the end of the window.
        /// </summary>
        public static int DueBy(int count, float elapsed, float window)
        {
            if (count <= 0) return 0;
            if (window <= 0f || elapsed >= window) return count;
            return Mathf.Clamp(1 + Mathf.FloorToInt(Mathf.Max(0f, elapsed) / window * (count - 1)), 1, count);
        }

        /// <summary>Brightness of the Frenzy pulse at <paramref name="time"/>: 1 at the top, 1 - depth at the bottom.</summary>
        public static float Pulse(float time, float hz, float depth)
        {
            if (hz <= 0f || depth <= 0f) return 1f;
            float wave = 0.5f + 0.5f * Mathf.Cos(2f * Mathf.PI * hz * time);
            return 1f - Mathf.Clamp01(depth) * (1f - wave);
        }
    }
}
