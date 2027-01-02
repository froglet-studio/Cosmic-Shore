// The slice of RaceCourseSource.cs that ScarabRallyCourseSource needs. The shipped file also builds every other gate
// race's source, which would pull half the arcade into this harness.
using System.Collections.Generic;
using CosmicShore.Data;

namespace CosmicShore.Data
{
    public enum GameModes { ScarabRally = 72 }
}

namespace CosmicShore.Gameplay
{
    public readonly struct RaceCourseRequest
    {
        public readonly int Intensity;
        public readonly float Inner, Outer;
        public RaceCourseRequest(int seed, int intensity, int gateCount, float inner, float outer, object config)
        { Intensity = intensity; Inner = inner; Outer = outer; }
    }

    public abstract class RaceCourseSource
    {
        public abstract GameModes Mode { get; }
        public virtual int LapsPerRace(int intensity) => 1;
        public virtual int AuthoredGateTarget(int intensity) => 0;
        public abstract List<RaceGate> Build(in RaceCourseRequest request, out string failure);
    }
}
