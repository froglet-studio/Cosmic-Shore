using System;
using UnityEngine;

namespace CosmicShore.Core
{
    public static class PauseSystem
    {
        public static bool Paused { get; private set; }

        /// <summary>
        /// A match is loading behind an opaque screen, so nothing may pause the game. A pause there freezes
        /// Time.timeScale, a laid prism's creation waits on scaled time, and the arena-ready gate then waits for prisms
        /// that can never appear: the loading bar stood at 60% for the gate's whole 180 s and the match began frozen
        /// (Bug Ledger E-9d9bb848ee, 2026-12-29). Two routes lead there: Escape as the race scene arrives, and the menu,
        /// which is still alive behind the splash and pauses on every screen but Home.
        /// </summary>
        public static bool HeldForLoad { get; private set; }

        public static event Action OnGamePaused;
        public static event Action OnGameResumed;

        // Exiting play while paused must not make the next session's first pause a no-op.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            Paused = false;
            HeldForLoad = false;
            OnGamePaused = null;
            OnGameResumed = null;
        }
        
        /// <summary>
        /// Start the clock and refuse every pause until <see cref="EndMatchLoad"/>. Two owners, one after the other:
        /// <c>SceneLoader.LaunchGame</c> until the scene arrives, then <c>MiniGameHUD</c> until its connecting screen
        /// is done. Calling it twice is harmless.
        /// </summary>
        public static void BeginMatchLoad()
        {
            TogglePauseGame(false);
            // A clock stopped by something other than TogglePauseGame. Any other speed is its owner's (a soak at 4x).
            if (Time.timeScale == 0f) Time.timeScale = 1f;
            HeldForLoad = true;
        }

        /// <summary>Pausing works again. Harmless when nothing is held.</summary>
        public static void EndMatchLoad() => HeldForLoad = false;

        /// <summary>Pause or resume. A pause is refused while a match loads (<see cref="HeldForLoad"/>).</summary>
        public static void TogglePauseGame(bool pause)
        {
            if (pause && HeldForLoad) return;

            if (Paused && !pause)
            {
                Time.timeScale = 1f;
                Paused = false;
                OnGameResumed?.Invoke();
            }
            else if (!Paused && pause)
            {
                Time.timeScale = 0f;
                Paused = true;
                OnGamePaused?.Invoke();
            }
        }
    }
}