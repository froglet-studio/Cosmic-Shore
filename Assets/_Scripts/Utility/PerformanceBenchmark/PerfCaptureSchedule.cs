#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections.Generic;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// When a play test records itself, shared by the Editor's auto-capture (<c>PerfAutoCapture</c>) and a
    /// development build's (<see cref="PlayerPerfAutoCapture"/>), so the two take the same records at the same times.
    ///
    /// <para>A scene is recorded once per play session at its record time (<c>Docs/perf/status.json</c>'s scenarios
    /// in the Editor, <see cref="DefaultAfterSeconds"/> otherwise). A scene whose record waits longer than
    /// <see cref="EarlySeconds"/> (the lava lamp's S2 waits 8 minutes) is also recorded at <see cref="FirstSeconds"/>
    /// and <see cref="EarlySeconds"/> under their own labels (<c>S2-1min</c>, <c>S2-4min</c>), so a short test still
    /// leaves a record (Yash, 2026-12-03: "when I test ... you get recorded data"). The sweep keys baselines by scene
    /// and label, so an early record never stands in for the record's own.</para>
    /// </summary>
    public static class PerfCaptureSchedule
    {
        public const float DefaultAfterSeconds = 90f;
        public const int CaptureSeconds = 15;
        public const float FirstSeconds = 60f;
        public const string FirstSuffix = "-1min";
        public const float EarlySeconds = 240f;
        public const string EarlySuffix = "-4min";

        /// <summary>
        /// The next record <paramref name="scene"/> owes this session, given the ones already taken
        /// (<paramref name="taken"/>, keyed by <see cref="Key"/>): the 1-minute one, the 4-minute one, then the record's
        /// own. False once every stage is taken; <paramref name="label"/> is then the record's, for a status line.
        /// </summary>
        public static bool Next(ICollection<string> taken, string scene, string recordLabel, float recordAfter, string suffix,
                                out string label, out float after)
        {
            if (recordAfter > EarlySeconds)
            {
                if (Owed(taken, scene, recordLabel + FirstSuffix + suffix, FirstSeconds, out label, out after)) return true;
                if (Owed(taken, scene, recordLabel + EarlySuffix + suffix, EarlySeconds, out label, out after)) return true;
            }
            return Owed(taken, scene, recordLabel + suffix, recordAfter, out label, out after);
        }

        /// <summary>True when <paramref name="label"/> is one of the early stages, not the record's own.</summary>
        public static bool IsEarly(string label, string recordLabel, string suffix) => label != recordLabel + suffix;

        public static string Key(string scene, string label) => scene + "|" + label;

        static bool Owed(ICollection<string> taken, string scene, string stage, float stageAfter, out string label, out float after)
        {
            label = stage;
            after = stageAfter;
            return !taken.Contains(Key(scene, stage));
        }
    }
}
#endif
