using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Every switch race's start line: each pilot behind the first switch, pointed through it, the second switch
    /// beyond (<see cref="RaceStartGrid"/>, Garrett, 2026-12-08). The platform answers for every gate race, so a new Time
    /// game starts this way without asking; a mode whose start is fixed geometry (Breach's lane, Skein's collar)
    /// overrides <see cref="TryBuildSpawnPoses"/>.
    ///
    /// <para><b>Why the platform builds the course early.</b> The spawn chain asks for seats before
    /// <see cref="BeginCourseGeneration"/> has run (<see cref="IPlayerSpawnLine"/>: vessels at 200 ms, AI at t=0), and the
    /// seats depend on where the first two switches are. Every gate race's course is a pure function of its seed, its
    /// intensity, its shell and its expected config, all of which are known by then, so it is built here from the seed
    /// the match will build it from: whichever asks first draws the seed (<see cref="LatchedCourseSeed"/>), the other
    /// reuses it. Serpent Time's start, which did this first, is now this.</para>
    /// </summary>
    partial class GateRaceController
    {
        int _latchedCourseSeed;
        bool _courseSeedLatched;

        /// <summary>This match's course seed: <see cref="PickCourseSeed"/> on first ask, the same number after, until
        /// the course is built (<see cref="ReleaseCourseSeed"/>).</summary>
        protected int LatchedCourseSeed()
        {
            if (!_courseSeedLatched)
            {
                _latchedCourseSeed = PickCourseSeed();
                _courseSeedLatched = true;
            }
            return _latchedCourseSeed;
        }

        /// <summary>The course is built: the next match draws a seed of its own.</summary>
        void ReleaseCourseSeed() => _courseSeedLatched = false;

        /// <summary>
        /// Seats for <paramref name="count"/> pilots: <see cref="RaceStartGrid.ForCourse"/> on this match's course,
        /// the built one if it exists, else the same course built now. Declines (the platform's cell ring) when the cell
        /// cannot answer yet, rather than guess a shell the course would not be built in.
        /// </summary>
        public virtual bool TryBuildSpawnPoses(int count, out Pose[] poses)
        {
            poses = null;
            if (!TryStartCourse(out var course, out float nucleus)) return false;
            CourseSource.ResolveShell(nucleus, out _, out float outer);
            poses = RaceStartGrid.ForCourse(count, course, ResolveCellCentre(), CourseSource.StartLineStandoff, nucleus,
                                            outer);
            return poses != null && poses.Length > 0;
        }

        /// <summary>
        /// This match's course in world space for the start line, and the cell's expected nucleus radius: the built
        /// course if it exists, else the same course built now from the latched seed. False when the cell cannot
        /// answer yet or the course cannot be built.
        /// </summary>
        protected bool TryStartCourse(out IReadOnlyList<RaceGate> course, out float nucleusRadius)
        {
            course = null;
            nucleusRadius = 0f;
            var cell = cellData != null ? Cell.FindByRuntimeData(cellData) : null;
            if (gameData == null || !cell) return false;
            nucleusRadius = cell.ExpectedNucleusWorldRadius;

            if (_course.Count > 0)
            {
                course = _course;
                return true;
            }

            ResolveShell(out float inner, out float outer);
            var request = new RaceCourseRequest(LatchedCourseSeed(), Intensity, AuthoredGateTarget(), inner, outer,
                                                ResolveCourseConfig());
            var built = CourseSource.Build(request, out _);
            if (built == null || built.Count == 0) return false;
            Vector3 centre = ResolveCellCentre();
            for (int i = 0; i < built.Count; i++)
                built[i] = new RaceGate(built[i].Position + centre, built[i].Axis, built[i].Radius);
            course = built;
            return true;
        }
    }
}
