// ─────────────────────────────────────────────────────────────────────────────
// PartyStayAwake.cs
// Keeps the PC and its display awake for as long as the game is being played.
//
// WHY (B66, Docs/PartySystem/BUGS.md): a PC that goes to sleep freezes the game. Relay drops a player
// it has not heard from for about 10 s, and the lobby service removes them a little later, so a pilot
// whose PC sleeps disappears from everybody's list, and a host that sleeps ends the party for everybody
// in it. A pad does not reset Windows' idle timer either, so a pilot flying on a controller can lose
// the display mid-match.
//
// WHAT (Yash, 2026-12-28: "PC / laptop should always be awake when the game is played"): on Windows the
// thread's execution state is held from the first scene until Play ends, alone in the menu included.
// In a build Windows releases it when the game exits; in the editor it is released when Play stops.
// Phones are covered by BootstrapConfigSO.PreventScreenSleep.
//
// THREAD SAFETY: main thread only. SetThreadExecutionState belongs to the thread that called it.
// ─────────────────────────────────────────────────────────────────────────────
using System.Runtime.InteropServices;
using Cysharp.Threading.Tasks;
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

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install() => WatchAsync(++s_generation).Forget();

        // Ends when Play stops, or when a later Play's Install starts its own loop (no domain reload).
        static async UniTaskVoid WatchAsync(int generation)
        {
            Apply(true);
            while (generation == s_generation && Application.isPlaying)
                await UniTask.Delay(CHECK_INTERVAL_MS, DelayType.UnscaledDeltaTime);
            // The editor outlives Play: never leave it holding the PC awake.
            if (generation == s_generation) Apply(false);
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
