using System.Globalization;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The one short form of a score number for a HUD or a board: whole units under ten
    /// thousand, then thousands with one decimal ("44.5k"), then millions ("12.3M").
    ///
    /// <para>Every count the game scores on stays far below ten thousand except volume, which is
    /// a sum of prism volumes in world units: a three-team volume match reads 35,000 to 51,000
    /// per team a few minutes in. Written out in full, five digits ran past the top bar's
    /// columns (2026-12-02). Brood Rush's books already used this form; it lives here now so
    /// the live HUD and the end boards say a number the same way.</para>
    /// </summary>
    public static class ScoreFormat
    {
        /// <summary>Under this, a score is written in whole units.</summary>
        public const float CompactFrom = 10000f;

        public static string Compact(float v)
        {
            float a = Mathf.Abs(v);
            if (a < CompactFrom) return Mathf.RoundToInt(v).ToString(CultureInfo.InvariantCulture);
            if (a < 10000000f) return (v / 1000f).ToString("0.#", CultureInfo.InvariantCulture) + "k";
            return (v / 1000000f).ToString("0.#", CultureInfo.InvariantCulture) + "M";
        }

        public static string Compact(int v) => Compact((float)v);
    }
}
