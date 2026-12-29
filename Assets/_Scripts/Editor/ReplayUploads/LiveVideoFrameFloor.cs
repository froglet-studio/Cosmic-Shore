namespace CosmicShore.Editor
{
    /// <summary>
    /// Decides when a live match video (<see cref="ReplayLiveRecorder"/>) must stand down because the game cannot
    /// afford it: the frame rate, measured over a few seconds while Unity Recorder films, stays under a floor.
    ///
    /// <para>Why (B45, <c>Docs/PartySystem/BUGS.md</c>, 2026-12-22): Unity Recorder reads a second picture back from
    /// the GPU on every frame. In Tollway on a tester's editor the GPU was already the limit (71-87 ms a frame, 47-56 ms
    /// of it waiting for the GPU), and 11 and 15 s after the film started the game froze for 82.5 s and 142.2 s inside
    /// <c>EarlyUpdate.UpdateAsyncReadbackManager</c>, the engine step that finishes GPU read-backs. Unity Relay drops a
    /// player it has not heard from for about 10 s, so both freezes ended the online session. A match that runs this
    /// slowly while filmed is rendered after Play instead.</para>
    ///
    /// <para>Pure: it is handed the clock and the frame count, so the tests drive it.</para>
    /// </summary>
    public sealed class LiveVideoFrameFloor
    {
        /// <summary>Not judged for this long after the film starts: a match's first frames carry its load.</summary>
        public const double GraceSeconds = 2.0;

        /// <summary>The frame rate is the average over this long, so one slow frame decides nothing.</summary>
        public const double WindowSeconds = 3.0;

        double _from;
        int _fromFrame = -1;

        /// <summary>The frame rate of the last full window (0 before the first one).</summary>
        public double LastFps { get; private set; }

        /// <summary>The film started (or the editor came back from a pause): measure afresh after the grace.</summary>
        public void Begin(double now)
        {
            _from = now + GraceSeconds;
            _fromFrame = -1;
            LastFps = 0;
        }

        /// <summary>
        /// Call once an editor tick while filming. True when the last full window ran under
        /// <paramref name="minFps"/>; a floor of 0 or less never stands down.
        /// </summary>
        public bool Observe(double now, int frame, float minFps)
        {
            if (minFps <= 0f || now < _from) return false;
            if (_fromFrame < 0)
            {
                _from = now;
                _fromFrame = frame;
                return false;
            }
            double seconds = now - _from;
            if (seconds < WindowSeconds) return false;

            LastFps = (frame - _fromFrame) / seconds;
            _from = now;
            _fromFrame = frame;
            return LastFps < minFps;
        }
    }
}
