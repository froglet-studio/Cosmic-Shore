using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Names the omni pickup whose effects are running right now on this machine. Open for the length
    /// of <see cref="VesselImpactor.ExecuteOmniCrystalImpact"/>, so two sibling effects of one pickup
    /// (the ring a hit lays, and the animation that has to land on it) can recognise each other
    /// without comparing positions.
    ///
    /// Positions cannot do it: on a guest the pickup's effects run a round trip after the collect, so
    /// the ship, and the ring it lays, may be far from where the crystal was. Ids are local to this
    /// machine and never cross the wire. Main thread only.
    /// </summary>
    public static class CrystalPickupDispatch
    {
        /// <summary>No pickup is being dispatched.</summary>
        public const int None = 0;

        static int s_last;

        /// <summary>The pickup being dispatched, or <see cref="None"/>.</summary>
        public static int Current { get; private set; }

        // Fast enter-play-mode keeps statics.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_last = None;
            Current = None;
        }

        /// <summary>Starts a new pickup; dispose the scope when its effects have run. A pickup
        /// dispatched inside another's restores the outer one when it ends.</summary>
        public static Scope Open()
        {
            var scope = new Scope(Current);
            Current = ++s_last;
            return scope;
        }

        public readonly struct Scope : IDisposable
        {
            readonly int _outer;
            internal Scope(int outer) => _outer = outer;
            public void Dispose() => Current = _outer;
        }
    }
}
