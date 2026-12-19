namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A race's coach for an AI Orca (Breach, <c>Controller/Arcade/BREACH.md</c>): whether the helm holds its burn, and
    /// which rings are next, for the gunners' missiles.
    /// The shipped AI helm never burns the boost tank, which is the helm's Time card and the whole of a Time race. The burn
    /// itself is the shipped one: the coach only says when, through the same tank the helm's right trigger spends.
    /// </summary>
    public interface IOrcaRaceCoach
    {
        /// <summary>True: the AI helm holds the burn this frame (the tank decides whether it burns).</summary>
        bool HelmBurns(OrcaCrew crew);

        /// <summary>The <paramref name="ahead"/>-th ring this crew's hull has still to thread (0 the next), or false past
        /// the end or for a crew the race does not coach. The AI gunners send missiles through it: a flown missile threads
        /// a ring for its hull (<c>OrcaCrew.RingProbes.cs</c>, Garrett 2026-12-09).</summary>
        bool TryGetRingAhead(OrcaCrew crew, int ahead, out RaceGate ring);
    }
}
