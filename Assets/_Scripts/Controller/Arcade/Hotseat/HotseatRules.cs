using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat's rules, pure (HOTSEAT.md): one nucleus for everyone, and of the pilots inside only the one nearest its
    /// centre scores.
    /// </summary>
    public static class HotseatRules
    {
        /// <summary>
        /// The part of a point a pilot gets for being <paramref name="place"/>th nearest the centre (0 the nearest) when the
        /// clock runs out. Under half a point, so it settles a tie and never shows in a rounded score.
        /// </summary>
        public static float Tiebreak(int place) => 0.4f / (1 + place);

        /// <summary>
        /// The nucleus's speed after travelling <paramref name="travelled"/>: a steady gain from start to top. A rule of the
        /// distance and not of a clock, so peers that agree on how far it went agree on how fast it goes.
        /// </summary>
        public static float SpeedAfter(float travelled, float start, float top, float secondsToTop)
        {
            if (top <= start) return start;
            float gain = (top - start) / secondsToTop;
            return Mathf.Min(top, Mathf.Sqrt(start * start + 2f * gain * travelled));
        }

        /// <summary>How far the nucleus gets in the next <paramref name="seconds"/>, from <paramref name="speed"/> and
        /// gaining as <see cref="SpeedAfter"/> has it.</summary>
        public static float DistanceIn(float seconds, float speed, float start, float top, float secondsToTop)
        {
            if (top <= start) return start * seconds;
            float gain = (top - start) / secondsToTop;
            float gaining = Mathf.Min(seconds, Mathf.Max(0f, top - speed) / gain);
            return speed * gaining + 0.5f * gain * gaining * gaining + top * (seconds - gaining);
        }

        /// <summary>Banks <paramref name="dt"/> seconds of holding and returns the whole points it completes.</summary>
        public static int Bank(ref float heldSeconds, float dt, float secondsPerPoint)
        {
            heldSeconds += dt;
            int points = Mathf.FloorToInt(heldSeconds / secondsPerPoint);
            heldSeconds -= points * secondsPerPoint;
            return points;
        }
    }
}
