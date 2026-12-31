using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// How many trail prisms may leave in one frame of a scene exit, shared by every trail pool.
    ///
    /// <para>COVERED (the splash is opaque and a load is waiting): the slice is resized every frame so that a frame
    /// lasts about <see cref="CoveredFrameTargetMs"/>. The cost has to be read from the length of the finished frame:
    /// <c>Object.Destroy</c> does its work at the end of the frame, where a stopwatch round the loop cannot see it.
    /// Every one of those frames still answers the network; Relay drops a player silent for about 10 s
    /// (Docs/PartySystem/BUGS.md B45).</para>
    ///
    /// <para>NOT COVERED (the next scene is up and something is still left): a small fixed slice, because a player is
    /// about to fly in those frames.</para>
    /// </summary>
    public sealed class SceneExitReleasePacer
    {
        /// <summary>The length a covered frame is steered to: 40 times under Relay's limit, and long enough that
        /// most of the frame is release work rather than the fixed cost of a frame.</summary>
        public const float CoveredFrameTargetMs = 250f;

        public const int CoveredStart = 1000;
        public const int CoveredMin = 500;
        public const int CoveredMax = 20000;
        public const int UncoveredPerFrame = 64;

        int _frame = -1;
        int _perFrame = CoveredStart;
        int _left;

        /// <summary>True from <see cref="BeginCovered"/> to <see cref="EndCovered"/>.</summary>
        public bool Covered { get; private set; }

        /// <summary>A scene exit began behind the splash. Every pool calls it; only the first call counts.</summary>
        public void BeginCovered()
        {
            if (Covered) return;
            Covered = true;
            _perFrame = CoveredStart;
            _frame = -1;
        }

        /// <summary>The next scene is active: what is left goes at the small slice.</summary>
        public void EndCovered()
        {
            Covered = false;
            _frame = -1;
        }

        /// <summary>Takes up to <paramref name="want"/> releases from this frame's allowance.</summary>
        /// <param name="frame">The frame number; the allowance is renewed when it changes.</param>
        /// <param name="lastFrameMs">How long the frame before this one lasted.</param>
        public int Take(int frame, float lastFrameMs, int want)
        {
            if (frame != _frame)
            {
                bool first = _frame < 0;
                bool spent = _left == 0;
                _frame = frame;
                if (!Covered) _perFrame = UncoveredPerFrame;
                else if (!first) _perFrame = Resize(_perFrame, lastFrameMs, spent);
                _left = _perFrame;
            }

            int taken = Mathf.Clamp(want, 0, _left);
            _left -= taken;
            return taken;
        }

        // At most double or halve a step, so one odd frame (a collect, a hiccup) cannot swing it far. A slice that
        // was not used up says nothing about a bigger one, so it never grows from that.
        static int Resize(int perFrame, float lastFrameMs, bool spent)
        {
            float scale = lastFrameMs > 1f ? Mathf.Clamp(CoveredFrameTargetMs / lastFrameMs, 0.5f, 2f) : 2f;
            if (!spent && scale > 1f) scale = 1f;
            return Mathf.Clamp(Mathf.RoundToInt(perFrame * scale), CoveredMin, CoveredMax);
        }
    }
}
