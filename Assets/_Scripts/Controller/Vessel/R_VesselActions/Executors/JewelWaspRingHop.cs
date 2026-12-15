using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Jewel Wasp's RING HOP rule (Garrett, 2026-12-09: "jumping through rings should be the fun part";
    /// <c>R_VesselActions/JEWEL_WASP.md</c> section 1a). In a gate race, a race ring is a host the wasp can jump to:
    /// with RT held, the pilot's NEXT ring lights when it is in reach, in front of the ring and ahead of the nose; let go
    /// and the wasp darts through its centre and out along its axis. A hop let go within the chain window of the last
    /// hop's exit is CHAINED and reaches further (one bonus per link, capped), so a run of rings laid within chained
    /// reach is hopped in rhythm, and a missed window drops the next ring out of reach.
    ///
    /// <para>Pure and allocation-free, so the course generator's tests (<c>BurrowRunCourseTests</c>) prove the course
    /// against the very rule the wasp hops by. Every number comes from <see cref="JewelWaspConfigSO"/>.</para>
    /// </summary>
    public static class JewelWaspRingHop
    {
        /// <summary>The reach of a hop launched after <paramref name="chained"/> hops in a row (0 = a cold hop).</summary>
        public static float Reach(float baseReach, int chained, float bonusPerLink, int maxLinks) =>
            baseReach * (1f + bonusPerLink * Mathf.Clamp(chained, 0, Mathf.Max(0, maxLinks)));

        /// <summary>
        /// Can a wasp at <paramref name="from"/>, its nose along <paramref name="nose"/>, hop the ring at
        /// <paramref name="ring"/> facing <paramref name="axis"/> (the course's flow through it)? In reach, in front of
        /// the ring (the direction to it within <paramref name="funnelDegrees"/> of its axis) and ahead of the nose
        /// (within <paramref name="aimDegrees"/>).
        /// </summary>
        public static bool CanHop(Vector3 from, Vector3 nose, Vector3 ring, Vector3 axis, float reach,
                                  float funnelDegrees, float aimDegrees)
        {
            Vector3 to = ring - from;
            float sqr = to.sqrMagnitude;
            if (sqr > reach * reach || sqr < 1e-4f) return false;
            Vector3 dir = to / Mathf.Sqrt(sqr);
            return Vector3.Angle(axis, dir) <= funnelDegrees && Vector3.Angle(nose, dir) <= aimDegrees;
        }

        /// <summary>Where a hop through a ring comes out: <paramref name="exitDistance"/> past its centre, along its axis.</summary>
        public static Vector3 ExitPoint(Vector3 ring, Vector3 axis, float exitDistance) =>
            ring + axis.normalized * exitDistance;
    }
}
