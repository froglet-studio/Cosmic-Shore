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
