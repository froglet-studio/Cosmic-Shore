using System;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>What a failed party join logs. Moved out of HostConnectionService (file size), text unchanged.</summary>
    public static class PartyJoinFailureLog
    {
        /// <summary>
        /// The one log for a failed accept / direct join / spectate, before the caller rethrows. A full
        /// party is a designed outcome since B25 (the session's MaxPlayers refuses the fifth player) and
        /// PartyInviteController already toasts and warns it, so only a real fault is an error here.
        /// A party that ended before the join landed (Gone: "SessionNotFound - lobby not found", the
        /// host left or the invite was stale) is the same kind of outcome and is warned the same way.
        /// </summary>
        public static void Log(string what, Exception e)
        {
            if (e is ProtocolMismatchException)
            {
                // Not a fault: the other build speaks another Netcode protocol (NetProtocol, launch blocker 6). The player
                // is told to update by PartyInviteController's authored toast.
                CSDebug.LogWarning($"[HostConnectionService] {what}: {e.Message}");
                return;
            }
            var failure = UgsRequestPolicy.Classify(e);
            if (failure == UgsFailureClass.Full)
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] {what}: the party is full ({e.Message}).");
            else if (failure == UgsFailureClass.Gone)
                CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] {what}: the party has ended ({e.Message}).");
            else
                CSDebug.LogError(
                    $"[HostConnectionService] {what} error ({e.GetType().Name}): {e}" +
                    (e.InnerException != null
                        ? $" - inner ({e.InnerException.GetType().Name}): {e.InnerException}"
                        : string.Empty));
            CSDebug.LogVerbose(CSLogChannel.Party, $"[HostConnectionService] NetDiag: class={NetworkDiagnostics.ClassifyException(e)} | {NetworkDiagnostics.GetSnapshot()}");
        }
    }
}
