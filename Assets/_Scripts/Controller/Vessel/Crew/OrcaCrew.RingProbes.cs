using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Orca's flown missiles thread race rings for the hull (Garrett, 2026-12-09: "the guided missiles fired by the
    /// weapon seats could go through the rings so the orca doesn't have to slowly fly through them itself"). Every gunner
    /// seat is one slot of an <see cref="IRingThreadProbeSet"/>: while its missile flies, the race's ring systems
    /// (<see cref="GateRaceController"/>, <see cref="CrystalRaceRing"/>, <see cref="ModePreviewGateCourse"/>) test the
    /// missile's path with the same mouth test as the hull's, so a missile through the next ring is that ring threaded,
    /// for this hull, once. The missile flies on: steered on, it can take the ring after too.
    ///
    /// <para><b>Nothing about the missile changes.</b> It is the shipped missile, magazine and fuse: a ring does not
    /// stop, burst or refill it, and a hostile prism (a Breach wall) still bursts it. The magazine is the limit: two
    /// missiles a seat at the start, four at most, one more for every seat from an omni crystal.</para>
    ///
    /// <para><b>Where it counts.</b> On the machine that flies the missile, which is the machine that tests the hull
    /// (the local pilot's hull, every AI hull on the authority), so a missile threads by the same owner-detects /
    /// server-records path as the hull. A rider's missile (a person manning a gunner seat from another machine) flies on
    /// their machine, where the rings do not test this hull, so it threads nothing yet: the Wrasse kite's path replay
    /// (<see cref="RingProbeReplay"/>) is the shape a follow-up would take.</para>
    /// </summary>
    public sealed partial class OrcaCrew : IRingThreadProbeSet
    {
        // one count a seat, moved on at every launch: a new missile is a body placed, not flown (IRingThreadProbe's epoch)
        readonly int[] _missileEpoch = new int[Seats];
        IRingThreadProbe[] _ringProbes;

        /// <summary>One slot a gunner seat (1-3), live while that seat's missile flies.</summary>
        public IReadOnlyList<IRingThreadProbe> RingProbes
        {
            get
            {
                if (_ringProbes != null) return _ringProbes;
                _ringProbes = new IRingThreadProbe[Seats - 1];
                for (int s = Helm + 1; s < Seats; s++) _ringProbes[s - 1] = new MissileRingProbe(this, s);
                return _ringProbes;
            }
        }

        void MissileLaunched(int seat) => _missileEpoch[seat]++;

        sealed class MissileRingProbe : IRingThreadProbe
        {
            readonly OrcaCrew _crew;
            readonly int _seat;

            public MissileRingProbe(OrcaCrew crew, int seat) { _crew = crew; _seat = seat; }

            public bool TryGetRingProbe(out Vector3 position, out int epoch)
            {
                epoch = _crew ? _crew._missileEpoch[_seat] : 0;
                var m = _crew ? _crew._missiles[_seat] : null;
                position = m != null ? U(m.Position) : default;
                return m != null;
            }
        }
    }
}
