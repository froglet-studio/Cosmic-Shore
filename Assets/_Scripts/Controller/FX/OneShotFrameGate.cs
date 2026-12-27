using System.Collections.Generic;

namespace CosmicShore.Gameplay.Audio
{
    /// <summary>
    /// Decides which one-shots may START this frame, so a frame that asks for a dozen sounds plays the few that can be
    /// told apart. Two starts of one event in one frame are the same waveform in phase: they are not heard as two sounds,
    /// only as one twice as loud, and eight of them clip the mix.
    /// <list type="bullet">
    /// <item>One start of an event a frame. A repeat gets in only from under <see cref="NearerShare"/> of the distance of
    /// the ones already in, so a far hit never takes the place of the pilot's own.</item>
    /// <item>At most a set number of starts a frame over all events.</item>
    /// </list>
    /// Pure (no FMOD, no clock): the caller passes the frame and the distance to the listener.
    /// </summary>
    public sealed class OneShotFrameGate
    {
        /// <summary>A repeat closer than this share of the nearest one already in is a different, louder sound.</summary>
        public const float NearerShare = 0.5f;

        /// <summary>Distances under this count as this: everything on the hull is equally near.</summary>
        const float MinDistance = 1f;

        readonly Dictionary<(int, int, int, int), float> _nearest = new();
        int _frame = int.MinValue;
        int _started;

        /// <summary>Would this start get in now? Changes nothing.</summary>
        public bool CanStart((int, int, int, int) key, int frame, float distance, int maxPerFrame)
        {
            if (frame != _frame) return maxPerFrame > 0;
            if (_started >= maxPerFrame) return false;
            return !_nearest.TryGetValue(key, out float nearest) || IsClearlyNearer(distance, nearest);
        }

        /// <summary>Takes the place if there is one. False: play nothing.</summary>
        public bool TryStart((int, int, int, int) key, int frame, float distance, int maxPerFrame)
        {
            if (!CanStart(key, frame, distance, maxPerFrame)) return false;
            if (frame != _frame)
            {
                _frame = frame;
                _started = 0;
                _nearest.Clear();
            }
            _started++;
            _nearest[key] = distance;   // first of its event, or nearer than the ones before it
            return true;
        }

        /// <summary>Is <paramref name="distance"/> so much nearer than <paramref name="nearest"/> that it must be heard?</summary>
        public static bool IsClearlyNearer(float distance, float nearest) =>
            System.Math.Max(distance, MinDistance) < nearest * NearerShare;
    }
}
