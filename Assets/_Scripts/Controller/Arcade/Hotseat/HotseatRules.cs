using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat's rules, pure (HOTSEAT.md): one nucleus for everyone, and only a pilot ALONE inside it scores. A contested
    /// seat pays nobody.
    /// </summary>
    public static class HotseatRules
    {
        /// <summary>Who has the seat, given how many pilots are inside and the one counted last.</summary>
        public static Domains Holder(int pilotsInside, Domains lastInside) =>
            pilotsInside == 1 ? lastInside : Domains.Blue;

        public static bool IsContested(int pilotsInside) => pilotsInside > 1;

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
