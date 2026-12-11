#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// Who held a stuck frame: the game's own loop, the editor's loop, or neither (Docs/DIAGNOSTICS.md § "The machine
    /// block"). A frame of 1.4 s with 30 ms of game loop in it is not a game problem, and before this a report could
    /// not say so: it kept each frame's length and nothing about what filled it.
    ///
    /// <para>The frame clock (<c>Time.unscaledDeltaTime</c>) and the marker recorders do not line up to the frame, so
    /// a loop's time for a stuck frame is the largest of the frame before, the frame itself and the frame after
    /// (<see cref="Largest"/>). That can credit a neighbour's work to a stuck frame; it cannot lose the stuck frame's
    /// own, which is the mistake that would send someone to the wrong place.</para>
    /// </summary>
    public static class FrameSplit
    {
        public const string Game = "game", Editor = "editor", Outside = "outside", Mixed = "mixed";

        /// <summary>The larger of two loop times, where a negative one means "not recorded".</summary>
        public static float Largest(float a, float b) => Math.Max(a, b);

        /// <summary>
        /// The part of <paramref name="frameMs"/> neither loop accounts for. A loop time that was not recorded
        /// (negative) counts as zero; the loops together are never credited with more than the frame.
        /// </summary>
        public static float UnaccountedMs(float frameMs, float playerLoopMs, float editorLoopMs) =>
            Math.Max(0f, frameMs - Math.Max(0f, playerLoopMs) - Math.Max(0f, editorLoopMs));

        /// <summary>Whichever holds half the frame or more; <see cref="Mixed"/> when none does.</summary>
        public static string Held(float frameMs, float playerLoopMs, float editorLoopMs)
        {
            if (frameMs <= 0f) return Mixed;
            float half = 0.5f * frameMs;
            if (playerLoopMs >= half) return Game;
            if (editorLoopMs >= half) return Editor;
            return UnaccountedMs(frameMs, playerLoopMs, editorLoopMs) >= half ? Outside : Mixed;
        }
    }
}
#endif
