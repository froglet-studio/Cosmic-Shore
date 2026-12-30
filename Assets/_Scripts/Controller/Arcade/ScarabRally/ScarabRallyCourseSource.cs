using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Scarab Rally's course: the rings of the rung's lap, a closed lap raced <see cref="ScarabRallyCircuit.Laps"/>
    /// times. The lap is the rung's circuit (<see cref="ScarabRallyCircuit"/>) or, with <see cref="TrackForgeLaps"/>,
    /// the lap authored in Track Forge (<see cref="ScarabRallyTrackForge"/>). It cannot fail: either is a fixed shape
    /// with no seed, so there is nothing to solve or retry (until 2026-12-29 this was Switchback's open walk).
    /// </summary>
    public sealed class ScarabRallyCourseSource : RaceCourseSource
    {
        public override GameModes Mode => GameModes.ScarabRally;

        /// <summary>The shipped answer to <see cref="TrackForgeLaps"/>: whether the authored recipe was confirmed in the
        /// tool (<see cref="ScarabRallyTrackForgeData.Confirmed"/>, written by the generator). The controller's switch
        /// starts from the same constant, so the match and the card's preview race one course.</summary>
        public const bool DefaultTrackForgeLaps = ScarabRallyTrackForgeData.Confirmed;

        /// <summary>Race the Track Forge laps in place of the circuits of 2026-12-29.</summary>
        public bool TrackForgeLaps = DefaultTrackForgeLaps;

        public override int LapsPerRace(int intensity) => ScarabRallyCircuit.Laps(intensity);

        /// <summary>
        /// Rings a lap x laps: 24, 30, 28, 26 at I1-I4, one race length per intensity as Skim Race has them. The race
        /// length is the laid course's either way (<c>RaceGateTurnMonitor</c> reads
        /// <c>GateRaceController.AuthoritativeGateCount</c>); answering the same number keeps the monitor from warning
        /// that the two disagree. <c>scarabRallyGateTarget</c> in the End Game Conditions sized the open walk and no
        /// longer shapes this course.
        /// </summary>
        public override int AuthoredGateTarget(int intensity) =>
            ScarabRallyCircuit.RingsPerLap(intensity) * ScarabRallyCircuit.Laps(intensity);

        public override List<RaceGate> Build(in RaceCourseRequest request, out string failure)
        {
            failure = null;
            return ScarabRallyCircuit.Rings(
                ScarabRallyTrackForge.LapFor(request.Intensity, request.Inner, request.Outer, TrackForgeLaps));
        }
    }
}
