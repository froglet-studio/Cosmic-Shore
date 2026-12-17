namespace CosmicShore.Utility
{
    /// <summary>
    /// What the current play test is for, as the tester answered the Play-time picker (the editor's
    /// <c>TestPurposePicker</c>): "multiplayer", "performance", "gamemodes", "vessels", "ai", "play", or empty when
    /// nobody was asked (a player build, an automated run). Runtime code stamps it on what it records
    /// (<see cref="PerformanceBenchmark.RunEnvironment"/>, the fun card), and <see cref="Begin"/> marks it first on the
    /// multiplayer test log, so a run is read for what it was meant to test.
    /// </summary>
    public static class TestPurposeRun
    {
        /// <summary>The purpose of the current (or last) run; kept after Play stops for the records written then.</summary>
        public static string Current { get; private set; } = string.Empty;

        /// <summary>Called by the editor when Play has started, after the test log was reset for it.</summary>
        public static void Begin(string purpose)
        {
            Current = purpose ?? string.Empty;
            if (Current.Length > 0) NetSessionRecorder.Mark("testPurpose", Current);
        }
    }
}
