using System;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Runs a party session create and says whether its result may be used: false when Play stopped
    /// while it ran (Docs/PartySystem/BUGS.md B61).
    /// <para>
    /// A create takes seconds (Relay allocation, lobby, events subscription, NetworkManager start). When
    /// the editor's Play stops in that time, UniTask's editor loop still resumes the flow: Wire has
    /// disposed the events connection and the NetworkManager is gone, so the SDK throws
    /// ("Cannot start when Singleton is not set", "There is no allocation", "Subscription to lobby events
    /// was lost"), and nothing awaited the create, so the exception reached the console in edit mode and
    /// the Bug Ledger filed it. Stopping Play is not a fault: a failure after it is dropped, and a
    /// success after it is not claimed (the next Play's start resets a session that outlived Play, B33).
    /// A failure while Play runs is thrown to the caller as before.
    /// </para>
    /// </summary>
    public static class PartySessionCreateGuard
    {
        /// <param name="create">The create to run.</param>
        /// <param name="isPlaying">False once Play has stopped (<c>PartyInviteController.IsPlaying</c>).</param>
        /// <returns>True when the session was created and Play is still on.</returns>
        public static async UniTask<bool> RunAsync(Func<UniTask> create, Func<bool> isPlaying)
        {
            if (!isPlaying())
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartySessionCreateGuard] Play ended before the party session create - not creating one.");
                return false;
            }

            try
            {
                await create();
            }
            catch (Exception e) when (!isPlaying())
            {
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[PartySessionCreateGuard] Play ended while the party session was being created ({e.GetType().Name}: {e.Message}) - nothing to recover.");
                return false;
            }

            if (isPlaying()) return true;
            CSDebug.LogVerbose(CSLogChannel.Party, "[PartySessionCreateGuard] Play ended while the party session was being created - not claiming it.");
            return false;
        }
    }
}
