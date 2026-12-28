// ─────────────────────────────────────────────────────────────────────────────
// PartyStayAwake.cs
// Keeps the PC and its display awake while this player is in a party with other pilots.
//
// WHY (B66, Docs/PartySystem/BUGS.md): a PC that goes to sleep freezes the game. Relay drops a player
// it has not heard from for about 10 s, and the lobby service removes them a little later, so a host
// that sleeps ends the party for everybody in it. A pad does not reset Windows' idle timer either, so
// a pilot flying on a controller can lose the display mid-match.
//
// WHAT: once a second, "in a party with others" is read from Netcode (a host with a second client, or
// a client of somebody else's host) and, on Windows, the thread's execution state is set or cleared.
// A pilot alone in the menu is not kept awake. Phones are covered by BootstrapConfigSO.PreventScreenSleep.
//
// THREAD SAFETY: main thread only. SetThreadExecutionState belongs to the thread that called it.
// ─────────────────────────────────────────────────────────────────────────────
using System.Runtime.InteropServices;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Utility
{
    public static class PartyStayAwake
    {
        const int CHECK_INTERVAL_MS = 1000;

        static int s_generation;
        static bool s_awake;

        /// <summary>Whether the PC is being kept awake right now.</summary>
        public static bool IsKeepingAwake => s_awake;

        /// <summary>
        /// Whether other pilots depend on this machine staying up: it hosts a session somebody else has
        /// joined, or it is a client of somebody else's host. A solo host (every online pilot hosts their
        /// own party session) is not. Pure, so it is tested without a NetworkManager.
        /// </summary>
        public static bool InPartyWithOthers(bool listening, bool isHost, int connectedClients) =>
            listening && (!isHost || connectedClients > 1);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install() => WatchAsync(++s_generation).Forget();

        // Ends when Play stops, or when a later Play's Install starts its own loop (no domain reload).
        static async UniTaskVoid WatchAsync(int generation)
        {
            while (generation == s_generation && Application.isPlaying)
            {
                Apply(ReadInPartyWithOthers());
                await UniTask.Delay(CHECK_INTERVAL_MS, DelayType.UnscaledDeltaTime);
            }
            // The editor outlives Play: never leave it holding the PC awake.
            if (generation == s_generation) Apply(false);
        }

        static bool ReadInPartyWithOthers()
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsListening) return false;
            return InPartyWithOthers(true, nm.IsHost, nm.IsHost ? nm.ConnectedClientsIds.Count : 0);
        }

        static void Apply(bool awake)
        {
            if (awake == s_awake) return;
            s_awake = awake;
#if UNITY_EDITOR_WIN || UNITY_STANDALONE_WIN
            SetThreadExecutionState(awake
                ? ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
                : ES_CONTINUOUS);
#endif
        }

#if UNITY_EDITOR_WIN || UNITY_STANDALONE_WIN
        const uint ES_SYSTEM_REQUIRED = 0x00000001;
        const uint ES_DISPLAY_REQUIRED = 0x00000002;
        const uint ES_CONTINUOUS = 0x80000000;

        [DllImport("kernel32.dll")]
        static extern uint SetThreadExecutionState(uint esFlags);
#endif
    }
}
