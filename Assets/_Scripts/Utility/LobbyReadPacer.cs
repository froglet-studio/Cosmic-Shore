// ─────────────────────────────────────────────────────────────────────────────
// LobbyReadPacer.cs
// The one gate every lobby / session GET of ours passes: no two reads less than
// MIN_SPACING_SECONDS apart, whichever lobby they read.
//
// WHY (B31, Docs/PartySystem/BUGS.md):
//   UGS Lobby allows one GET per second PER PLAYER, across every lobby that player reads.
//   The first B31 fix kept the AVERAGE under it (0.83 GETs/s) but the refresh tick still read
//   the presence lobby and then the party session back to back, milliseconds apart. Every party
//   read landed in the same second as the presence read and was refused: Caleb's and Gradi's
//   logs (21-23 Oct) show 1,061 party-read 429s against 12 presence-read ones, one per party
//   poll. A rate cap is about spacing, not the mean - so every read waits its turn here.
//
// THE SDK'S OWN READS (B31, 2026-12-01):
//   The Sessions SDK reads a lobby itself inside every session create and join (its read after it
//   subscribes to the lobby's events) and after one whenever a change event skips a version. Those
//   never pass this gate, and their one second is the same one. So every create and join of ours runs
//   through DuringSdkSessionCallAsync: while one is in flight the refresh tick skips its two optional
//   polls (IsSdkSessionCallInFlight), and the call's end claims the read slot, so our next read goes
//   out no sooner than a second after the SDK's. Nothing WAITS on a call in flight - a join can stay
//   pending for good (B51) - and a call that never ends stops counting after MAX_SDK_CALL_SECONDS.
//
// THE SDK'S READS THE FIRST FIX MISSED (B54, 2026-12-03):
//   1. Two seconds after every create or join returns, the SDK reads that session once more by itself
//      (SessionManager.RegisterSession schedules session.RefreshAsync() 2 s out; Sessions 2.3.3). A read
//      of ours from 1.05 s to 3 s after the call shared its second. A call that returns a session now reserves the slot
//      for that read (SDK_REFRESH_AFTER_CALL_SECONDS), so ours goes no sooner than 3.05 s after it.
//   2. A pushed change that skips a version makes the SDK read the lobby before it applies the change
//      (LobbyChannel), at any time, for any session we hold. That read ends in the session's Changed event,
//      so every Changed of the presence lobby and the party session claims the slot
//      (NoteSdkSessionChanged): a read of ours waits a second after it. Changed is raised from the SDK's
//      continuation, so it only sets a flag; the main thread claims it the next time it asks for a turn.
//   The host's one 429 in belac+yskha-20261201_224501 (+2070.9 s, 10 s after the guest left) came while
//   the guest re-hosted and republished its presence, which reached the host as pushes (case 2).
//
// THREAD SAFETY: main-thread only. The clock is a settable delegate so tests drive it.
// ─────────────────────────────────────────────────────────────────────────────
using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace CosmicShore.Utility
{
    public static class LobbyReadPacer
    {
        /// <summary>Fewest seconds between two lobby GETs: UGS's one per second, plus a margin for clock skew.</summary>
        public const double MIN_SPACING_SECONDS = 1.05;

        /// <summary>Seconds source. Defaults to <see cref="Time.realtimeSinceStartupAsDouble"/>; tests substitute a manual clock.</summary>
        public static Func<double> Now { get; set; } = () => Time.realtimeSinceStartupAsDouble;

        /// <summary>
        /// Longest one session create or join of ours counts as in flight. A healthy one takes 2 to 6 s;
        /// one the SDK never answers (B51) must not keep the refresh tick from polling for good.
        /// </summary>
        public const double MAX_SDK_CALL_SECONDS = 8;

        /// <summary>
        /// Seconds after a session create or join returns that the SDK reads that session once more by itself
        /// (<c>SessionManager.RegisterSession</c>, Sessions 2.3.3). The call's end reserves the read slot for it.
        /// </summary>
        public const double SDK_REFRESH_AFTER_CALL_SECONDS = 2;

        static double s_lastReadAt = double.NegativeInfinity;

        // Set by NoteSdkSessionChanged on any thread; claimed on the main thread by the next turn asked for.
        static int s_sdkSessionChangedPending;
        static double s_lastSdkActivityAt = double.NegativeInfinity;

        // When each session create / join of ours still in flight began. A handful at most.
        static readonly List<double> s_sdkCallsBegunAt = new();

        /// <summary>
        /// True while a session create or join of ours is in flight (and began under
        /// <see cref="MAX_SDK_CALL_SECONDS"/> ago): the SDK is about to read that lobby itself, so an
        /// OPTIONAL read of ours (the refresh tick's polls) is skipped this once. A read something waits
        /// on (the read before a write, the reconcile after a leave) is not held by this.
        /// </summary>
        public static bool IsSdkSessionCallInFlight
        {
            get
            {
                if (s_sdkCallsBegunAt.Count == 0) return false;
                double now = Now();
                foreach (double begunAt in s_sdkCallsBegunAt)
                    if (now < begunAt + MAX_SDK_CALL_SECONDS) return true;
                return false;
            }
        }

        /// <summary>
        /// Runs one session create or join of the Sessions SDK and tells the pacer about it: in flight
        /// from now until it returns or throws, and its end counts as a lobby read (the SDK's own). Every
        /// <c>CreateSessionAsync</c> / <c>JoinSessionByIdAsync</c> of ours goes through here, inside the
        /// delegate handed to <see cref="UgsRequestPolicy.ExecuteAsync{T}"/> so each attempt is marked
        /// (<c>PartyRefreshRecoveryTests</c> fails on one that does not).
        /// <paramref name="sdkSessionCall"/> must resume on the main thread (<c>.AsMainThread()</c>).
        /// </summary>
        public static async UniTask<T> DuringSdkSessionCallAsync<T>(Func<UniTask<T>> sdkSessionCall)
        {
            if (sdkSessionCall == null) throw new ArgumentNullException(nameof(sdkSessionCall));
            double begunAt = BeginSdkSessionCall();
            T result;
            try { result = await sdkSessionCall(); }
            catch { EndSdkSessionCall(begunAt, succeeded: false); throw; }
            EndSdkSessionCall(begunAt, succeeded: true);
            return result;
        }

        internal static double BeginSdkSessionCall()
        {
            double begunAt = Now();
            s_sdkCallsBegunAt.Add(begunAt);
            return begunAt;
        }

        /// <param name="succeeded">True when the SDK returned a session: only then does it register it and
        /// read it again <see cref="SDK_REFRESH_AFTER_CALL_SECONDS"/> later.</param>
        internal static void EndSdkSessionCall(double begunAt, bool succeeded = true)
        {
            s_sdkCallsBegunAt.Remove(begunAt);
            // The SDK read the lobby inside the call and saved to it on the way out, and it reads it again
            // SDK_REFRESH_AFTER_CALL_SECONDS later (B54). Reserving the slot for that read keeps our next read
            // a second clear of both: no sooner than 3.05 s after the call.
            double now = Now();
            s_lastSdkActivityAt = Math.Max(s_lastSdkActivityAt, now);
            s_lastReadAt = Math.Max(s_lastReadAt, succeeded ? now + SDK_REFRESH_AFTER_CALL_SECONDS : now);
        }

        /// <summary>
        /// Any thread. A session we hold has changed (<c>ISession.Changed</c>): the SDK may have just read it,
        /// to fill a pushed change that skipped a version, or for its own refresh after a join (B54). The next
        /// read of ours waits a second from the moment the main thread sees this.
        /// </summary>
        public static void NoteSdkSessionChanged() => System.Threading.Interlocked.Exchange(ref s_sdkSessionChangedPending, 1);

        static void ClaimSdkSessionChange()
        {
            if (System.Threading.Interlocked.Exchange(ref s_sdkSessionChangedPending, 0) == 0) return;
            double now = Now();
            s_lastSdkActivityAt = Math.Max(s_lastSdkActivityAt, now);
            s_lastReadAt = Math.Max(s_lastReadAt, now);
        }

        /// <summary>
        /// For a refused read's warning: how long ago the SDK last did something that reads a lobby (a session
        /// change seen, or a create / join ended), so the next 429 in a test log names what it was next to.
        /// </summary>
        public static string DescribeLastSdkActivity()
        {
            ClaimSdkSessionChange();
            return double.IsNegativeInfinity(s_lastSdkActivityAt)
                ? "no SDK lobby activity seen this Play"
                : $"last SDK lobby activity {Now() - s_lastSdkActivityAt:0.0}s ago";
        }

        /// <summary>Seconds until a read may go out; 0 when it may go now.</summary>
        public static double SecondsUntilNextRead()
        {
            ClaimSdkSessionChange();
            double wait = s_lastReadAt + MIN_SPACING_SECONDS - Now();
            return wait > 0 ? wait : 0;
        }

        /// <summary>
        /// Claims the read slot if it is free and returns true; returns false (claiming nothing) while
        /// the last read is under <see cref="MIN_SPACING_SECONDS"/> old.
        /// </summary>
        public static bool TryTakeTurn()
        {
            if (SecondsUntilNextRead() > 0) return false;
            s_lastReadAt = Now();
            return true;
        }

        /// <summary>Waits (real time) until the read slot is free, then claims it.</summary>
        public static async UniTask WaitTurnAsync()
        {
            // Re-checked after every wait: another caller on the main thread may have claimed the slot
            // while this one slept.
            while (!TryTakeTurn())
                await UniTask.Delay(TimeSpan.FromSeconds(SecondsUntilNextRead()), DelayType.Realtime);
        }

        /// <summary>
        /// Reads <paramref name="session"/> from UGS once its turn comes, and counts the read. Every
        /// lobby GET of ours goes through here; the SDK's own reads, if any, are outside it.
        /// </summary>
        public static async UniTask RefreshAsync(ISession session)
        {
            await WaitTurnAsync();
            UgsRequestTelemetry.Count(UgsRequestCounter.LobbyReads);
            await session.RefreshAsync().AsMainThread();
        }

        /// <summary>A new Play starts with no read on the clock (the project enters Play without a domain reload).</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void Reset()
        {
            s_lastReadAt = double.NegativeInfinity;
            s_lastSdkActivityAt = double.NegativeInfinity;
            System.Threading.Interlocked.Exchange(ref s_sdkSessionChangedPending, 0);
            s_sdkCallsBegunAt.Clear();   // a call the last Play left pending is not in flight in this one
        }
    }
}
