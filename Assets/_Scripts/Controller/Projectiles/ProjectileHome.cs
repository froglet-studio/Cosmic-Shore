namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where a round goes when its flight is over, read from its factory reference.
    ///
    /// <para>A detached round outlives its shooter: the vessel, and the projectile factory and
    /// pools on it, are destroyed at a scene change, a leave or a host drop, and every round still
    /// in the air then finishes its flight with no pool to go back to. That is how such a flight
    /// ends, not a fault. A round that was never GIVEN a factory is a wiring fault. Unity's own
    /// null test cannot tell the two apart (a destroyed object compares equal to null), so the C#
    /// reference is read as well: it is still set on a round whose factory was destroyed.</para>
    /// </summary>
    internal static class ProjectileHome
    {
        internal enum State
        {
            /// <summary>The factory is alive: back to the pool.</summary>
            Pool = 0,
            /// <summary>The round had a factory, and it has been destroyed since.</summary>
            ShooterGone = 1,
            /// <summary>The round was never given a factory.</summary>
            NeverGiven = 2,
        }

        internal static State Read(ProjectileFactory factory) =>
            factory ? State.Pool
            : factory is null ? State.NeverGiven
            : State.ShooterGone;
    }
}
