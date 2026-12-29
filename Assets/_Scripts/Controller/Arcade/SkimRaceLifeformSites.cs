using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// WHERE Skim Race's lifeforms may live, by intensity, round the ribbon as it is laid today (SKIMRACE.md §5c).
    /// The cell owns the ecology (Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md): these are prepared planting sites
    /// handed to the cell's ordinary flora spawner through <see cref="SpawnableSkimRaceLifeformSites"/>, the way
    /// Regatta's are (<see cref="RegattaLifeformSites"/>). WHICH species and HOW MANY are each intensity's spawn
    /// profile; every plant grows, is grazed, withers to its heart and is re-seeded by the same law as in any cell.
    ///
    /// <para><b>The ladder</b> (Bidipta, 2026-12-26: keep the tracks, add the cell's own flora and fauna, inspired by
    /// Slingshot's environment): a clear lane round the ribbon that narrows from 250 u at I1 to 35 u at I4 (Yash,
    /// 2026-12-27: "in intensity 2, 3, 4 things need to be more closer to the track"; it was 250, 140, 85, 50. I1 went
    /// to 200 that day and back to 250 on 2026-12-29: Bidipta, "less crowded with flora and fauna at distances"). I1
    /// sows only far beds out in the cell. From I2 a WREATH of beds stands round some crystal markers, in the marker's own
    /// plane, so the lane through its middle stays open (Slingshot's belts round a corner, grown instead of laid).
    /// From I3 hanging baskets sit above the lane's edge, so what roots there trails down beside the lane.</para>
    ///
    /// <para><b>Rules every site keeps</b>: no site within the rung's clear lane of ANY part of the ribbon (another
    /// pass included), none within <see cref="CoreRadius"/> of the cell's centre (the nucleus the I4 track threads,
    /// and the control zone pilots lay prisms in), none past <see cref="MaxSiteRadius"/> (the cell's sensing reach).
    /// Each site's up points away from the lane, so a plant grows away from the racing line.</para>
    ///
    /// <para>Pure: a function of the ribbon, the rung and a seed, with no Unity randomness, no <c>System.Random</c>
    /// and no scene access, so every peer sows the same sites and an EditMode test holds the contract
    /// (<c>SkimRaceLifeformSitesTests</c>).</para>
    /// </summary>
    public static class SkimRaceLifeformSites
    {
        /// <summary>No site within this distance (u) of the cell's centre: the radius inside which the I4 track's
        /// generator counts a pass as threading the nucleus (<see cref="SkimRaceRuins.CoreRadius"/>).</summary>
        public const float CoreRadius = SkimRaceRuins.CoreRadius;

        /// <summary>No site farther than this (u) from the cell's centre: inside the Skim Race cell's 3,000 u sensing
        /// reach (its config's SenseRadiusOverride), so every plant is food and volume the cell can see.</summary>
        public const float MaxSiteRadius = 2900f;

        /// <summary>How far past the clear lane a wreath's bed sits (u), so the plant's own spread round its root stays
        /// outside the lane. The Skim Race plants seed no children (their configs' GrowthPerOffspring is 0); the cell's
        /// seeder replants a grazed plant at a site.</summary>
        public const float WreathMargin = 30f;

        /// <summary>A basket sits this far past the clear lane to one side (u), and this far above the ribbon's
        /// face, so a plant trailing down from it hangs beside the lane, not in it.</summary>
        public const float BasketSide = 35f, BasketLift = 60f;

        /// <summary>Attempts per far bed before the sowing gives up on the rest (deterministic).</summary>
        const int FarAttemptsPerBed = 12;

        /// <summary>Ribbon blocks between two samples of the fauna corridor's path.</summary>
        public const int CorridorStride = 4;

        /// <summary>One intensity's ground. Counts are SITES, not plants: the spawn profile says how many plants
        /// take them, and spare sites are ground a grazed plant's replacement can root in.</summary>
        public struct Rung
        {
            /// <summary>The clear lane round the ribbon (u): no site nearer than this to any ribbon block.</summary>
            public float Clear;
            /// <summary>Far beds out in the cell, and how far past the lane they sit (u): [FarMin, FarMin + FarSpan].</summary>
            public int FarBeds;
            public float FarMin, FarSpan;
            /// <summary>Crystal markers that carry a wreath, and beds in each wreath.</summary>
            public int Wreaths, BedsPerWreath;
            /// <summary>Hanging baskets above the lane's edge.</summary>
            public int Baskets;
            /// <summary>Radius of the tube round the ribbon the cell's fauna keep out of (u); 0 = fauna may cross.</summary>
            public float FaunaCorridor;

            public int SiteCount => FarBeds + Wreaths * BedsPerWreath + Baskets;
        }

        /// <summary>The ladder, I1-I4 (clamped). Plants per rung, in the spawn profiles: 5, 20, 28, 40. Some candidates
        /// are skipped where another pass of the ribbon runs near (the I3 dumbbell's two lanes are 120 u apart) or past
        /// the cell's reach (its west circle), so the counts leave room. Far beds sit nearer the ribbon on each rung
        /// too, so the plants stand round the race and not out in the cell.</summary>
        public static Rung ForIntensity(int intensity)
        {
            switch (Mathf.Clamp(intensity, 1, 4))
            {
                case 1: return new Rung { Clear = 250f, FarBeds = 8, FarMin = 250f, FarSpan = 300f, FaunaCorridor = 250f };
                case 2: return new Rung { Clear = 90f, FarBeds = 10, FarMin = 100f, FarSpan = 220f,
                                          Wreaths = 4, BedsPerWreath = 3, FaunaCorridor = 90f };
                case 3: return new Rung { Clear = 55f, FarBeds = 16, FarMin = 70f, FarSpan = 180f,
                                          Wreaths = 8, BedsPerWreath = 3, Baskets = 12 };
                default: return new Rung { Clear = 35f, FarBeds = 14, FarMin = 50f, FarSpan = 150f,
                                           Wreaths = 7, BedsPerWreath = 4, Baskets = 12 };
            }
        }

        /// <summary>
        /// Sow one lap's sites, cell-local, into <paramref name="into"/> (appended). <paramref name="ribbon"/> is the
        /// ribbon's blocks in lay order (closed), <paramref name="normals"/> each block's face normal and
        /// <paramref name="markers"/> which blocks mark a crystal; <paramref name="core"/> is the cell's centre in
        /// the same space. Returns how many were sown. A candidate that breaks a rule is skipped, the same one on
        /// every peer.
        /// </summary>
        public static int Sow(IReadOnlyList<Vector3> ribbon, IReadOnlyList<Vector3> normals, IReadOnlyList<bool> markers,
                              Vector3 core, int intensity, int seed, List<FloraPlantingSite> into)
        {
            int n = ribbon?.Count ?? 0;
            if (into == null || n < 3 || normals == null || normals.Count != n || markers == null || markers.Count != n)
                return 0;
            var rung = ForIntensity(intensity);
            int before = into.Count;

            // Wreaths first: they are the composition; far beds fill round them.
            if (rung.Wreaths > 0 && rung.BedsPerWreath > 0)
            {
                var marked = new List<int>();
                for (int i = 0; i < n; i++) if (markers[i]) marked.Add(i);
                int wreaths = Mathf.Min(rung.Wreaths, marked.Count);
                for (int w = 0; w < wreaths; w++)
                {
                    int i = marked[Mathf.Min(marked.Count - 1, (int)((w + 0.5f) * marked.Count / wreaths))];
                    Frame(ribbon, normals, i, out var tangent, out var up, out var side);
                    float turn = Hash01(Key(seed, 1, w, 0), 1) * Mathf.PI * 2f;
                    for (int k = 0; k < rung.BedsPerWreath; k++)
                    {
                        float a = turn + k * Mathf.PI * 2f / rung.BedsPerWreath;
                        Vector3 dir = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                        Vector3 site = ribbon[i] + dir * (rung.Clear + WreathMargin);
                        if (Admissible(site, ribbon, core, rung.Clear))
                            into.Add(new FloraPlantingSite(site, dir, FloraSiteKind.Bed));
                    }
                }
            }

            // Baskets: spread evenly round the lap, alternating sides, trailing down beside the lane.
            for (int b = 0; b < rung.Baskets; b++)
            {
                int i = Mathf.Min(n - 1, (int)((b + Hash01(Key(seed, 2, b, 0), 1)) * n / rung.Baskets));
                Frame(ribbon, normals, i, out _, out var up, out var side);
                float sign = (b & 1) == 0 ? 1f : -1f;
                Vector3 site = ribbon[i] + side * (sign * (rung.Clear + BasketSide)) + up * BasketLift;
                if (Admissible(site, ribbon, core, rung.Clear))
                    into.Add(new FloraPlantingSite(site, -up, FloraSiteKind.Basket));
            }

            // Far beds: out in the cell, at least FarMin past the ribbon.
            int sownFar = 0;
            for (int attempt = 0; sownFar < rung.FarBeds && attempt < rung.FarBeds * FarAttemptsPerBed; attempt++)
            {
                int key = Key(seed, 3, attempt, 0);
                int i = Mathf.Min(n - 1, (int)(Hash01(key, 1) * n));
                Frame(ribbon, normals, i, out _, out var up, out var side);
                float a = Hash01(key, 2) * Mathf.PI * 2f;
                Vector3 dir = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                float far = rung.FarMin + Hash01(key, 3) * rung.FarSpan;
                Vector3 site = ribbon[i] + dir * far;
                if (!Admissible(site, ribbon, core, Mathf.Max(rung.Clear, rung.FarMin * 0.8f))) continue;
                if (TooNear(site, into, before, 80f)) continue;
                into.Add(new FloraPlantingSite(site, dir, FloraSiteKind.Bed));
                sownFar++;
            }
            return into.Count - before;
        }

        /// <summary>True when a site keeps <paramref name="lane"/> off every ribbon block, stays out of the nucleus and
        /// inside the cell's reach.</summary>
        public static bool Admissible(Vector3 site, IReadOnlyList<Vector3> ribbon, Vector3 core, float lane)
        {
            float r = (site - core).magnitude;
            if (r < CoreRadius || r > MaxSiteRadius) return false;
            return DistanceToRibbon(site, ribbon) >= lane;
        }

        /// <summary>The nearest distance (u) from <paramref name="p"/> to the closed ribbon, segment by segment.</summary>
        public static float DistanceToRibbon(Vector3 p, IReadOnlyList<Vector3> ribbon)
        {
            float best = float.MaxValue;
            int n = ribbon.Count;
            for (int j = 0; j < n; j++)
            {
                Vector3 a = ribbon[j], ab = ribbon[(j + 1) % n] - a;
                float len = ab.sqrMagnitude;
                float t = len < 1e-8f ? 0f : Mathf.Clamp01(Vector3.Dot(p - a, ab) / len);
                float d = (p - (a + ab * t)).sqrMagnitude;
                if (d < best) best = d;
            }
            return Mathf.Sqrt(best);
        }

        /// <summary>The fauna corridor's path: every <see cref="CorridorStride"/>th ribbon block (closed).</summary>
        public static void CorridorPath(IReadOnlyList<Vector3> ribbon, List<Vector3> into)
        {
            into.Clear();
            if (ribbon == null) return;
            for (int i = 0; i < ribbon.Count; i += CorridorStride) into.Add(ribbon[i]);
        }

        /// <summary>The ribbon's frame at block <paramref name="i"/>: along it, its face normal, and across it.</summary>
        static void Frame(IReadOnlyList<Vector3> ribbon, IReadOnlyList<Vector3> normals, int i,
                          out Vector3 tangent, out Vector3 up, out Vector3 side)
        {
            int n = ribbon.Count;
            tangent = ribbon[(i + 1) % n] - ribbon[(i - 1 + n) % n];
            tangent = tangent.sqrMagnitude > 1e-8f ? tangent.normalized : Vector3.forward;
            up = Vector3.ProjectOnPlane(normals[i], tangent);
            if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.up, tangent);
            if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.right, tangent);
            up.Normalize();
            side = Vector3.Cross(tangent, up).normalized;
        }

        static bool TooNear(Vector3 site, List<FloraPlantingSite> sites, int from, float gap)
        {
            float g2 = gap * gap;
            for (int s = from; s < sites.Count; s++)
                if ((sites[s].Position - site).sqrMagnitude < g2) return true;
            return false;
        }

        static int Key(int seed, int family, int index, int sub) =>
            unchecked(seed * 92821 + family * 1000003 + index * 1031 + sub * 7);

        /// <summary>Order-independent hash in [0,1) of a key and a channel (<see cref="RegattaLifeformSites"/>'s).</summary>
        static float Hash01(int key, int channel)
        {
            unchecked
            {
                uint h = (uint)key * 0x9E3779B1u ^ (uint)channel * 0x85EBCA77u;
                h ^= h >> 16;
                h *= 0x7FEB352Du;
                h ^= h >> 15;
                h *= 0x846CA68Bu;
                h ^= h >> 16;
                return (h & 0xffffffu) / (float)0x1000000;
            }
        }
    }
}
