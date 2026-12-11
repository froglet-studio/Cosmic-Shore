using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// An invite was pressed while this machine has no party session yet: one is being made or replaced
    /// (B63). Expected and short-lived, so it is warned, never logged as an error.
    /// </summary>
    public sealed class PartySessionNotReadyException : InvalidOperationException
    {
        public PartySessionNotReadyException() : base("Party session unavailable.") { }
    }
}
