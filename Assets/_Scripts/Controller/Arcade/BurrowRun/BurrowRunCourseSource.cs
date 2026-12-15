using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Burrow Run's course: the Jewel Wasp's HOP CHAINS (<see cref="BurrowRunCourse"/>, 2026-12-09), flown in laps. It
    /// was Slingshot's eight-ring circle until then, a course cut for the Stoat's sling that asked nothing of the wasp.
    /// </summary>
    public sealed class BurrowRunCourseSource : RaceCourseSource
    {
        /// <summary>Laps of the ring set that make one race.</summary>
        public int Laps = DefaultLaps;

        public const int DefaultLaps = 2;

        public override GameModes Mode => GameModes.BurrowRun;

        /// <summary>The scene's laps, or the Time Race Prototyper's when its course for this race is on.</summary>
        public override int LapsPerRace(int intensity) => TimeRaceCourseConfigSO.LapsFor(Mode, Laps);

        public override int AuthoredGateTarget(int intensity)
        {
            var overrides = EndConditionOverridesSO.Instance;
            int shipped = overrides != null
                ? overrides.GetBurrowRunGateTarget()
                : EndConditionOverridesSO.DefaultBurrowRunGateTarget;
            return TimeRaceCourseConfigSO.GateTargetFor(Mode, shipped);
        }

        public override List<RaceGate> Build(in RaceCourseRequest request, out string failure)
        {
            failure = null;
            int laps = LapsPerRace(request.Intensity);
            int rings = Mathf.Max(4, Mathf.CeilToInt(request.GateCount / (float)Mathf.Max(1, laps)));
            var course = new List<RaceGate>(rings);
            // Vector3.up: the equatorial spawn ring's pole (HeadlongCourseSource.BuildCircuit's rule): ring 0 sits on it
            BurrowRunCourse.Generate(request.Seed, BurrowRunCourse.ForIntensity(request.Intensity), rings,
                                     request.Inner, request.Outer, Vector3.up, course);
            return course;
        }
    }
}
