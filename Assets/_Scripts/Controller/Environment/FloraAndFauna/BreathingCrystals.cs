using System.Collections.Generic;
using System.Diagnostics;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The one clock every BREATHING CRYSTAL in the game is played from (Docs/ECOSYSTEM.md 37.15), and the budget
    /// that keeps them cheap together.
    ///
    /// <para>Each crystal holds a cursor into the shared baked timeline (<see cref="BreathingCrystalTable"/>). Once
    /// a frame this driver carries each forward by the frame's time, in turn, until the frame's budget
    /// (<see cref="BreathingCrystalConfigSO.FrameBudgetMs"/>) is spent. A crystal that was not reached keeps its
    /// place in the timeline and is served first next frame, so under load every crystal breathes the same
    /// breathing more slowly; none skips, and none is starved.</para>
    ///
    /// <para>No crystal: one branch a frame. Nothing is allocated per frame.</para>
    /// </summary>
    public static class BreathingCrystals
    {
        public const string ConfigResourcePath = "BreathingCrystalConfig";

        static readonly List<BreathingCrystalFlora> s_crystals = new(16);
        static readonly System.Func<bool> s_outOfTime = OutOfTime;
        static readonly System.Func<bool> s_outOfTimeOrStruts = OutOfTimeOrStruts;
        static int s_first;
        static long s_deadline;
        static int s_eventsLeft;
        static float s_strutsLeft;

        static BreathingCrystalConfigSO _config;
        static bool _configResolved;

        /// <summary>Session switch for the breathing (the `breathe` console command). Null follows the config.</summary>
        public static bool? BreathingOverride { get; set; }

        /// <summary>Session pace, in timeline seconds per second. Null follows the config.</summary>
        public static float? PaceOverride { get; set; }

        /// <summary>Gameplay's dial on the pace, 0 to 1: 0 holds every crystal still.</summary>
        public static float RuntimeWeight { get; set; } = 1f;

        public static bool IsBreathing => BreathingOverride ?? Config.Breathing;

        public static float Pace => Mathf.Clamp(PaceOverride ?? Config.Pace, 0f, 8f) * Mathf.Clamp01(RuntimeWeight);

        public static int CrystalCount => s_crystals.Count;

        /// <summary>Events played last frame, across every crystal.</summary>
        public static int EventsLastFrame { get; private set; }

        /// <summary>Frames in which the budget ran out before every crystal had caught up with the clock.</summary>
        public static int FramesOverBudget { get; private set; }

        public static BreathingCrystalConfigSO Config
        {
            get
            {
                if (!_configResolved)
                {
                    _config = Resources.Load<BreathingCrystalConfigSO>(ConfigResourcePath);
                    if (_config == null)
                        _config = ScriptableObject.CreateInstance<BreathingCrystalConfigSO>();
                    _configResolved = true;
                }
                return _config;
            }
        }

        public static void InvalidateConfig() => _configResolved = false;

        internal static void Register(BreathingCrystalFlora crystal)
        {
            if (crystal && !s_crystals.Contains(crystal)) s_crystals.Add(crystal);
        }

        /// <summary>True when a crystal of this radius centred here would keep the gap from every breathing
        /// crystal standing now. A bud asks before it is planted.</summary>
        public static bool IsClear(Vector3 at, float radius, float gap)
        {
            for (int i = 0; i < s_crystals.Count; i++)
            {
                var other = s_crystals[i];
                if (!other) continue;
                float need = radius + other.WorldRadius + gap;
                if ((other.transform.position - at).sqrMagnitude < need * need - 0.01f) return false;
            }
            return true;
        }

        /// <summary>Every grown crystal tries to bud once, now. Returns how many did. For the console.</summary>
        public static int BudAll()
        {
            int born = 0;
            // A bud registers itself as it is planted, so only the crystals standing at the start are asked.
            for (int i = 0, count = s_crystals.Count; i < count; i++)
                if (s_crystals[i] && s_crystals[i].TryBud()) born++;
            return born;
        }

        internal static void Unregister(BreathingCrystalFlora crystal)
        {
            int index = s_crystals.IndexOf(crystal);
            if (index < 0) return;
            s_crystals.RemoveAt(index);
            if (s_first > index) s_first--;
        }

        static bool OutOfTime() => Stopwatch.GetTimestamp() >= s_deadline;

        // A growing crystal waits for the ration of new prisms; a grown one only draws on it (a strut out of a
        // heart now and then), so a neighbour's growth can never hold its breathing up.
        static bool OutOfTimeOrStruts() => s_strutsLeft < 1f || Stopwatch.GetTimestamp() >= s_deadline;

        /// <summary>A crystal has asked the pool for a prism: growth, a strut out of a heart, or a regrown one.</summary>
        internal static void NoteStrutLaid() => s_strutsLeft -= 1f;

        /// <summary>One frame for every crystal. Public so a test can drive it without a scene.</summary>
        public static void Tick(float deltaTime)
        {
            int count = s_crystals.Count;
            if (count == 0) { EventsLastFrame = 0; return; }

            var config = Config;
            bool breathing = IsBreathing;
            float step = Mathf.Min(deltaTime, config.MaxStepSeconds);
            float loopPace = breathing ? Pace : 0f;

            s_deadline = Stopwatch.GetTimestamp() + (long)(config.FrameBudgetMs * 0.001 * Stopwatch.Frequency);
            int allowance = config.MaxEventsPerFrame;
            s_eventsLeft = allowance;

            // New prisms are rationed apart from everything else: the game finishes creating only a few prisms
            // a frame (Prism.MaxCreationCompletionsPerFrame), and a crystal that asked for more would only queue
            // them. The ration banks a quarter of a second, and never less than one symmetric set.
            float rate = config.NewStrutsPerSecond;
            float bank = Mathf.Max(5f, 0.25f * rate);
            s_strutsLeft = Mathf.Clamp(s_strutsLeft + step * rate, -bank, bank);

            // Crystals grow one at a time, oldest first, so the first is whole and breathing in seconds
            // instead of all of them filling in together over minutes.
            BreathingCrystalFlora growing = null;
            for (int i = 0; i < count && !growing; i++)
                if (s_crystals[i] && !s_crystals[i].IsGrown) growing = s_crystals[i];

            if (s_first >= count) s_first = 0;
            int served = 0;
            bool starved = false;
            for (; served < count; served++)
            {
                var crystal = s_crystals[(s_first + served) % count];
                if (!crystal || (!crystal.IsGrown && crystal != growing)) continue;
                // The first crystal of a frame always plays something, so a budget too small for one event
                // cannot stop the game's crystals for good.
                if (served > 0 && (s_eventsLeft <= 0 || Stopwatch.GetTimestamp() >= s_deadline))
                {
                    starved = true;
                    break;
                }
                s_eventsLeft -= crystal.Play(step, loopPace, config.GrowthPace, config, Mathf.Max(1, s_eventsLeft),
                                             crystal.IsGrown ? s_outOfTime : s_outOfTimeOrStruts);
            }

            // Whoever was cut short, or not reached, goes first next frame.
            s_first = (s_first + Mathf.Max(1, served)) % count;
            EventsLastFrame = allowance - s_eventsLeft;
            if (starved) FramesOverBudget++;

            for (int i = s_crystals.Count - 1; i >= 0; i--)
                if (!s_crystals[i]) s_crystals.RemoveAt(i);
        }

        /// <summary>One line for the console and the HUD.</summary>
        public static string Describe()
        {
            int struts = 0, grown = 0, laps = 0, waiting = 0;
            for (int i = 0; i < s_crystals.Count; i++)
            {
                var crystal = s_crystals[i];
                if (!crystal) continue;
                struts += crystal.LiveStrutCount;
                waiting += crystal.UnsettledCount;
                if (crystal.IsGrown) grown++;
                laps = Mathf.Max(laps, crystal.Laps);
            }
            return $"breathe: {(IsBreathing ? "on" : "off")}, pace {Pace:0.##}, {s_crystals.Count} crystal(s) " +
                   $"({grown} grown, most laps {laps}), {struts} struts, {waiting} waiting to settle, " +
                   $"{EventsLastFrame} events last frame, {FramesOverBudget} frame(s) over budget";
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_crystals.Clear();
            s_first = 0;
            s_strutsLeft = 0f;
            _configResolved = false;
            BreathingOverride = null;
            PaceOverride = null;
            RuntimeWeight = 1f;
            EventsLastFrame = 0;
            FramesOverBudget = 0;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            var go = new GameObject(nameof(BreathingCrystals)) { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Driver>();
        }

        sealed class Driver : MonoBehaviour
        {
            // Named so the Profiler and `diag`'s marker budget can tell this driver from the other nested ones.
            static readonly Unity.Profiling.ProfilerMarker s_play = new("BreathingCrystals.Play");

            void Update()
            {
                if (s_crystals.Count == 0) return;
                using (s_play.Auto()) Tick(Time.deltaTime);
            }
        }
    }
}
