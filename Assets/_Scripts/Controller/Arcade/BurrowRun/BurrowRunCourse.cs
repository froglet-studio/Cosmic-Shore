using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One rung of Burrow Run's hop-chain course (<see cref="BurrowRunCourse.ForIntensity"/>).</summary>
    public struct BurrowRunCourseSettings
    {
        /// <summary>Rings in each chain of a lap, in order; a lap's ring count is their sum.</summary>
        public int[] Chains;
        /// <summary>The wasp's cold hop reach at this rung's starting Time level (u): the course is laid in it.</summary>
        public float HopReach;
        /// <summary>A chained link is this share of the reach it is hopped at, from the last ring's exit.</summary>
        public float LinkFill;
        /// <summary>Links are laid in the CHAIN's reach (x1.25, x1.5 ...); false lays every link inside the cold reach.</summary>
        public bool LinksNeedTheChain;
        /// <summary>The whole turn at each chained ring (degrees): the lap's arc over the cell (each link dives by its
        /// length over the sphere's radius) plus the side-to-side zig-zag that makes up the rest.</summary>
        public float BendDegrees;
        /// <summary>How far each gap is FLOWN past the longest chained reach before its first ring can be hopped (u).</summary>
        public float GapFlown;
        /// <summary>The ring's mouth (u): only a flown pass needs it, a hop goes through the centre.</summary>
        public float RingRadius;
    }

    /// <summary>
    /// Burrow Run's course: HOP CHAINS (Garrett, 2026-12-09: "jumping through rings should be the fun part";
    /// <c>Arcade/BURROWRUN.md</c> section 1). A lap is runs of rings laid inside the Jewel Wasp's chained hop reach
    /// (<see cref="JewelWaspRingHop"/>), so a pilot who lets go in rhythm hops a whole run, separated by gaps longer than
    /// any chain reaches, which are flown and lined up. The rungs climb by what a chain asks:
    ///
    /// <list type="bullet">
    /// <item><b>I1 Skips</b>: two runs of four, every link inside the cold reach, barely bending. Learn the hop.</item>
    /// <item><b>I2 Strides</b>: two runs of four, the second and third links past the cold reach: miss the window and
    /// the next ring is out of reach.</item>
    /// <item><b>I3 Switchbacks</b>: runs of five and three, links at 0.88 of the chain's reach, each ring turned past
    /// the hop's cone: a turn of the nose inside the window on most links.</item>
    /// <item><b>I4 Long Jumps</b>: a run of six at 0.92 of the chain's reach, the hardest bends, and one long pair.</item>
    /// </list>
    ///
    /// <para>The geometry: the rings sit on a small circle of a sphere at mid-shell (every ring the same distance from the
    /// cell centre, so the shell is kept by construction; the arc over the cell is part of each turn), zig-zagged across
    /// it for the rest of the bend; ring 0 is
    /// turned onto the spawn formation's pole (the fairness rule every circuit keeps). Each chained ring faces the hop
    /// that arrives at it; a run's first ring faces so its first hop asks the run's bend. Pure (no Unity state,
    /// <see cref="RaceCourseGeometry.Rng"/> only), so <c>BurrowRunCourseTests</c> prove it against the hop rule offline.</para>
    /// </summary>
    public static class BurrowRunCourse
    {
        // The Jewel Wasp's hop numbers (JewelWaspConfig.asset). Copied, not read, because a course is laid on every peer
        // before any hull exists; Tools/Build/author_burrowrun_assets.py fails when the two disagree.
        public const float ColdReachAtRest = 140f;        // ringHopReach at rest (I1)
        public const float ColdReachAtLevelFive = 210f;   // ringHopReach at Time 5 (I2-I4, the element ladder)
        public const float ChainBonus = 0.25f;            // ringChainBonus
        public const int ChainMaxLinks = 2;               // ringChainMaxLinks
        public const float FunnelDegrees = 50f;           // ringHopFunnelDegrees
        public const float AimDegrees = 30f;              // ringHopAimDegrees
        public const float ExitDistance = 30f;            // ringHopExitDistance

        /// <summary>No gap is hoppable: its first ring stands at least this share past the longest chained reach.</summary>
        public const float GapClearShare = 1.12f;

        /// <summary>Clearance between a ring's mouth and the shell (u).</summary>
        public const float ShellMargin = 40f;

        public static BurrowRunCourseSettings ForIntensity(int intensity)
        {
            int i = Mathf.Clamp(intensity, 1, 4) - 1;
            return new BurrowRunCourseSettings
            {
                Chains = new[] { new[] { 4, 4 }, new[] { 4, 4 }, new[] { 5, 3 }, new[] { 6, 2 } }[i],
                HopReach = i == 0 ? ColdReachAtRest : ColdReachAtLevelFive,
                LinkFill = new[] { 0.75f, 0.85f, 0.88f, 0.92f }[i],
                LinksNeedTheChain = i > 0,
                BendDegrees = new[] { 10f, 17f, 34f, 42f }[i],
                GapFlown = new[] { 150f, 200f, 220f, 240f }[i],
                RingRadius = new[] { 48f, 40f, 32f, 26f }[i],
            };
        }

        /// <summary>Spread <paramref name="rings"/> over the rung's chain pattern (the end-condition target may change
        /// a lap's ring count): each chain keeps at least two rings, the longest grows or shrinks first.</summary>
        public static int[] ChainsFor(int rings, int[] pattern)
        {
            int n = Mathf.Max(1, pattern.Length);
            rings = Mathf.Max(2 * n, rings);
            var chains = new int[n];
            int total = 0;
            for (int k = 0; k < n; k++) { chains[k] = Mathf.Max(2, pattern[k]); total += chains[k]; }
            int guard = 0;
            while (total != rings && guard++ < 1000)
            {
                int pick = 0;
                for (int k = 1; k < n; k++)
                    if (total < rings ? chains[k] < chains[pick] : chains[k] > chains[pick]) pick = k;
                if (total > rings && chains[pick] <= 2) break;
                chains[pick] += total < rings ? 1 : -1;
                total += total < rings ? 1 : -1;
            }
            return chains;
        }

        /// <summary>The reach a link is hopped at: after <paramref name="link"/> + 1 hops in a row (the run's first ring
        /// is taken cold, which starts the chain).</summary>
        public static float LinkReach(in BurrowRunCourseSettings s, int link) =>
            s.LinksNeedTheChain ? JewelWaspRingHop.Reach(s.HopReach, link + 1, ChainBonus, ChainMaxLinks) : s.HopReach;

        /// <summary>The longest any hop reaches on this rung.</summary>
        public static float LongestReach(in BurrowRunCourseSettings s) =>
            JewelWaspRingHop.Reach(s.HopReach, ChainMaxLinks, ChainBonus, ChainMaxLinks);

        /// <summary>Is ring <paramref name="ring"/> the first of its run (a cold hop: flown to)?</summary>
        public static bool StartsAChain(int[] chains, int ring)
        {
            int at = 0;
            for (int k = 0; k < chains.Length; k++)
            {
                if (ring == at) return true;
                at += chains[k];
            }
            return false;
        }

        /// <summary>
        /// One lap: <paramref name="rings"/> gates, cell-local, ring 0 on <paramref name="pole"/>. Deterministic in
        /// <paramref name="seed"/>. Fills <paramref name="into"/> (cleared first).
        /// </summary>
        public static void Generate(int seed, in BurrowRunCourseSettings s, int rings, float inner, float outer,
                                    Vector3 pole, List<RaceGate> into)
        {
            into.Clear();
            var rng = new RaceCourseGeometry.Rng(seed);
            int[] chains = ChainsFor(rings, s.Chains);
            if (rng.Unit() < 0.5f) System.Array.Reverse(chains);   // which run comes first is the seed's
            int n = 0;
            foreach (int c in chains) n += c;

            // THE PLAN, flat: a stadium. Run k is a straight line of links (zig-zagged for its bends), the runs laid
            // in turn along +x and -x, a lane apart; the two gaps are the U-turns between them, closing the lap.
            float lane = MinGap(s) * rng.Range(1f, 1.12f);
            float rs = 0.5f * (inner + outer);
            var plan = new Vector2[n];
            var dir = new Vector2[n];      // each ring's run direction in the plan
            var runLink = new float[n];    // the mean link of the ring's run
            var zig = new float[n];        // -1 / +1 alternating along a run
            int at = 0;
            var runLength = new float[chains.Length];
            for (int k = 0; k < chains.Length; k++)
                for (int j = 0; j < chains[k] - 1; j++) runLength[k] += PlanLink(s, j, rs);
            // closure: sum of runs (+x, -x, +x ...) plus gaps; with two runs the gaps share the difference
            float half = 0.5f * runLength[0];
            float x = -half;
            for (int k = 0; k < chains.Length; k++)
            {
                float sign = k % 2 == 0 ? 1f : -1f;
                float y = (k % 2 == 0 ? -0.5f : 0.5f) * lane;
                if (k > 0)
                {
                    // the run starts where the U-turn lands: the runs' difference split over the lap's gaps
                    float prevEnd = x;
                    float drift = chains.Length == 2 ? 0.5f * (runLength[1] - runLength[0]) : 0f;
                    x = prevEnd + drift * (k % 2 == 1 ? 1f : -1f);
                }
                float mean = chains[k] > 1 ? runLength[k] / (chains[k] - 1) : 0f;
                for (int j = 0; j < chains[k]; j++)
                {
                    plan[at + j] = new Vector2(x, y);
                    dir[at + j] = new Vector2(sign, 0f);
                    runLink[at + j] = mean;
                    zig[at + j] = j % 2 == 0 ? -1f : 1f;
                    if (j < chains[k] - 1) x += sign * PlanLink(s, j, rs);
                }
                at += chains[k];
            }

            // THE SPHERE: the plan wrapped round a sphere at mid-shell about its middle (azimuthal equidistant, which
            // never lengthens a chord), the zig-zag laid across and out of it. Every ring sits rs +- lift from the
            // cell centre, so the shell is kept by construction.
            float sideSign = rng.Unit() < 0.5f ? 1f : -1f;
            Vector2 middle = Vector2.zero;
            for (int i = 0; i < n; i++) middle += plan[i];
            middle /= n;

            var pos = new Vector3[n];
            var flow = new Vector3[n];   // the run's direction at each ring, on the sphere
            for (int i = 0; i < n; i++)
            {
                Vector2 across = new Vector2(-dir[i].y, dir[i].x);
                // the arc already turns each link by its length over the radius (a dive, out of the surface); the zig-zag
                // adds the side-to-side part of the rung's whole turn, at right angles to it
                float lateralShare = 0.5f * Mathf.Tan(0.5f * SideDegrees(s, runLink[i], rs) * Mathf.Deg2Rad);
                Vector2 p = plan[i] + across * (sideSign * zig[i] * lateralShare * runLink[i]) - middle;
                pos[i] = Wrap(p, rs);
                Vector3 onSphere = pos[i];
                flow[i] = RaceCourseGeometry.SafeNormalize(Wrap(p + dir[i] * 5f, rs) - onSphere, Vector3.right);
            }

            // Axes: a chained ring faces the hop that arrives at it; a run's first ring faces its first hop turned back
            // by the run's bend (that hop asks the bend; the U-turn arrives along the run).
            var axis = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                if (!StartsAChain(chains, i))
                {
                    axis[i] = RaceCourseGeometry.SafeNormalize(pos[i] - pos[(i - 1 + n) % n], flow[i]);
                    continue;
                }
                Vector3 first = RaceCourseGeometry.SafeNormalize(pos[(i + 1) % n] - pos[i], flow[i]);
                Vector3 turn = Vector3.Cross(first, flow[i]);
                axis[i] = turn.sqrMagnitude < 1e-8f
                    ? first
                    : Quaternion.AngleAxis(s.BendDegrees, turn.normalized) * first;
            }

            // Ring 0 onto the pole, then a seeded spin about it: rigid, so every length and angle is kept.
            Vector3 up = RaceCourseGeometry.SafeNormalize(pole, Vector3.up);
            Quaternion align = Quaternion.AngleAxis(rng.Range(0f, 360f), up) *
                               Quaternion.FromToRotation(RaceCourseGeometry.SafeNormalize(pos[0], up), up);
            for (int i = 0; i < n; i++)
                into.Add(new RaceGate(align * pos[i], RaceCourseGeometry.SafeNormalize(align * axis[i], up), s.RingRadius));
        }

        /// <summary>A link's ring-to-ring length: its share of the reach it is hopped at, measured from the last exit.</summary>
        public static float LinkChord(in BurrowRunCourseSettings s, int link) => s.LinkFill * LinkReach(s, link) + ExitDistance;

        /// <summary>The side-to-side share of the rung's turn on a link of <paramref name="link"/> u: what the arc over a
        /// sphere of <paramref name="rs"/> does not already turn.</summary>
        static float SideDegrees(in BurrowRunCourseSettings s, float link, float rs)
        {
            float dive = link / rs * Mathf.Rad2Deg;
            return Mathf.Sqrt(Mathf.Max(0f, s.BendDegrees * s.BendDegrees - dive * dive));
        }

        /// <summary>A link's length along its run in the flat plan: the zig-zag lengthens it back to
        /// <see cref="LinkChord"/> (a chord across offsets +-l is the plan's length over cos(side / 2)).</summary>
        static float PlanLink(in BurrowRunCourseSettings s, int link, float rs)
        {
            float chord = LinkChord(s, link);
            return chord * Mathf.Cos(0.5f * SideDegrees(s, chord, rs) * Mathf.Deg2Rad);
        }

        /// <summary>The narrowest U-turn: the next run's first ring past the longest chained reach, plus the flown part.</summary>
        public static float MinGap(in BurrowRunCourseSettings s) => LongestReach(s) * GapClearShare + ExitDistance + s.GapFlown;

        /// <summary>The plan point <paramref name="p"/> (centred) on the sphere of radius <paramref name="rs"/> round +z:
        /// azimuthal equidistant, so a distance from the middle is kept and a sideways one only shrinks.</summary>
        static Vector3 Wrap(Vector2 p, float rs)
        {
            float rho = Mathf.Sqrt(p.x * p.x + p.y * p.y);
            if (rho < 1e-4f) return new Vector3(0f, 0f, rs);
            float ang = Mathf.Min(rho / rs, Mathf.PI * 0.9f);
            float sinA = Mathf.Sin(ang);
            return new Vector3(rs * sinA * p.x / rho, rs * sinA * p.y / rho, rs * Mathf.Cos(ang));
        }
    }
}
