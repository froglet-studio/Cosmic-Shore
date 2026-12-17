using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where Switchback's I3-I4 team Time crystals stand: on the line a Dolphin slings down out of a hairpin, so the
    /// pilot who drifts the hairpin and releases on target takes one without steering (a drift cannot be steered).
    /// Pure, and the same on every peer. Docs/ElementalLoop/DOLPHIN_KIT_PLAN.md section 1.
    /// </summary>
    public static class SwitchbackSling
    {
        /// <summary>The share of the line from the hairpin ring to its target where the row of teams starts and ends.</summary>
        public const float RowStart = 0.4f, RowEnd = 0.8f;
        const int Teams = 3;

        /// <summary>
        /// Adds <paramref name="count"/> points for <paramref name="team"/>, one on each of <paramref name="count"/>
        /// hairpins spread along the course. Every team uses the same hairpins; the order of the row turns with each
        /// hairpin used, so no team's crystal is always the nearest. Adds nothing and returns false when the course has
        /// fewer hairpins than that (the caller then lays them its usual way).
        /// </summary>
        public static bool CrystalPoints(IReadOnlyList<RaceGate> course, in SwitchbackCourseSettings settings,
                                         IReadOnlyList<BlastRunStation> stations, Domains team, int count,
                                         List<Vector3> into)
        {
            if (course == null || into == null || count <= 0) return false;
            int slot = team switch { Domains.Jade => 0, Domains.Ruby => 1, Domains.Gold => 2, _ => -1 };
            if (slot < 0) return false;

            var hairpins = new List<int>();
            for (int g = 1; g < course.Count - 1; g++)
                if (SwitchbackCourse.IsHairpinCorner(g, settings)) hairpins.Add(g);
            if (hairpins.Count < count) return false;

            for (int i = 0; i < count; i++)
            {
                int g = hairpins[(2 * i + 1) * hairpins.Count / (2 * count)];
                float t = Mathf.Lerp(RowStart, RowEnd, (slot + i) % Teams / (float)(Teams - 1));
                into.Add(Vector3.Lerp(course[g].Position, TargetAfter(course, stations, g), t));
            }
            return true;
        }

        /// <summary>What a pilot leaving gate <paramref name="g"/> flies at: the next gate's first key, else its ring.</summary>
        public static Vector3 TargetAfter(IReadOnlyList<RaceGate> course, IReadOnlyList<BlastRunStation> stations, int g)
        {
            if (stations != null)
                for (int s = 0; s < stations.Count; s++)
                    if (stations[s].Gate == g + 1 && stations[s].Stage == 0) return stations[s].Key;
            return course[g + 1].Position;
        }
    }
}
