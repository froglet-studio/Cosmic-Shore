// Members the shared Unity shims lack, for the Scarab Rally road harness.

// The part of the race platform ScarabRallyCourseSource stands on (RaceCourseSource.cs names every race's source, so
// it cannot be compiled here): the members that source overrides, with the shipped signatures.
namespace CosmicShore.Gameplay
{
    using System.Collections.Generic;
    using CosmicShore.Data;

    public readonly struct RaceCourseRequest
    {
        public readonly int Seed, Intensity, GateCount;
        public readonly float Inner, Outer;
        public RaceCourseRequest(int seed, int intensity, int gateCount, float inner, float outer, object config)
        {
            Seed = seed;
            Intensity = intensity < 1 ? 1 : intensity > 4 ? 4 : intensity;
            GateCount = gateCount;
            Inner = inner;
            Outer = outer;
        }
    }

    public abstract class RaceCourseSource
    {
        public abstract GameModes Mode { get; }
        public virtual int LapsPerRace(int intensity) => 1;
        public abstract int AuthoredGateTarget(int intensity);
        public abstract List<RaceGate> Build(in RaceCourseRequest request, out string failure);
    }
}
