using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Thresher Time's course: CLUMPS of rings on opposite sides of the cell, closed into a lap
    /// (<see cref="ThresherTimeCourse.Build"/>, since 2026-12-09; Headlong's octagon before). It cannot fail: the
    /// clumps are a regular shape with a bounded wander, so there is nothing to solve or retry. The lap's ring count is
    /// a property of the rung (<see cref="ThresherTimeCourse.RingsPerLap"/>), so the authored target is laps x that.
    /// </summary>
    public sealed class ThresherTimeCourseSource : RaceCourseSource
    {
        /// <summary>Laps of the ring set that make one race.</summary>
        public int Laps = DefaultLaps;

        public const int DefaultLaps = 2;

        public override GameModes Mode => GameModes.ThresherTime;

        public override int LapsPerRace(int intensity) => Mathf.Max(1, Laps);

        /// <summary>
        /// Laps x the rung's rings a lap (18 / 18 / 24 / 24 at two laps). The race length is the laid course's either
        /// way (<c>RaceGateTurnMonitor</c> reads <c>GateRaceController.AuthoritativeGateCount</c>); answering the same
        /// number keeps the monitor from warning that the two disagree. <c>thresherTimeGateTarget</c> in the End Game
        /// Conditions sized Headlong's octagon (eight rings a lap) and no longer shapes this course.
        /// </summary>
        public override int AuthoredGateTarget(int intensity) =>
            ThresherTimeCourse.RingsPerLap(intensity) * LapsPerRace(intensity);

        public override List<RaceGate> Build(in RaceCourseRequest request, out string failure)
        {
            failure = null;
            return ThresherTimeCourse.Build(request.Seed, request.Intensity);
        }
    }
}
