using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One prism of the road: where it stands, how it is turned (forward and up, as
    /// <c>Quaternion.LookRotation</c> takes them), its size, colour, kind and which part of the road it is.</summary>
    public readonly struct ScarabRallyRoadPart
    {
        public readonly Vector3 Position, Forward, Up, Scale;
        public readonly Domains Domain;
        public readonly PrismKind Kind;
        /// <summary><see cref="ScarabRallyRoad.Kerb"/>, <see cref="ScarabRallyRoad.Chevron"/>,
        /// <see cref="ScarabRallyRoad.Berm"/> or <see cref="ScarabRallyRoad.Wall"/>.</summary>
        public readonly int Role;
        /// <summary>The lap sample it was laid at.</summary>
        public readonly int Sample;

        public ScarabRallyRoadPart(Vector3 position, Vector3 forward, Vector3 up, Vector3 scale, Domains domain,
                                   PrismKind kind, int role, int sample)
        {
            Position = position;
            Forward = forward;
            Up = up;
            Scale = scale;
            Domain = domain;
            Kind = kind;
            Role = role;
            Sample = sample;
        }
    }

    /// <summary>A juke wall: a slab across one half of the road and a little past its middle. The open half is on the
    /// other side of the centre line.</summary>
    public readonly struct ScarabRallyWall
    {
        /// <summary>The centre line where the wall stands, the direction of travel, the road's up, and the unit
        /// vector across the road TOWARD the wall's kerb.</summary>
        public readonly Vector3 Centre, Axis, Up, Side;
        /// <summary>The slab covers from <see cref="Overlap"/> past the centre line to <see cref="Outer"/> on
        /// <see cref="Side"/>, and <see cref="HalfHeight"/> above and below the centre line.</summary>
        public readonly float Overlap, Outer, HalfHeight;
        public readonly int Sample;

        public ScarabRallyWall(Vector3 centre, Vector3 axis, Vector3 up, Vector3 side, float overlap, float outer,
                               float halfHeight, int sample)
        {
            Centre = centre;
            Axis = axis;
            Up = up;
            Side = side;
            Overlap = overlap;
            Outer = outer;
            HalfHeight = halfHeight;
            Sample = sample;
        }

        /// <summary>Whether a hull of radius <paramref name="margin"/> at <paramref name="point"/> (in the wall's
        /// plane) meets the slab.</summary>
        public bool Blocks(Vector3 point, float margin)
        {
            Vector3 off = point - Centre;
            float across = Vector3.Dot(off, Side), up = Vector3.Dot(off, Up);
            return Mathf.Abs(up) < HalfHeight + margin && across > -Overlap - margin && across < Outer + margin;
        }
    }

    /// <summary>
    /// Scarab Rally's road (SCARABRALLY.md "The road", Yash 2026-12-29: "a fancy, readable track made with prisms", one
    /// that must not look like Skim Race's ribbon). Skim Race lays a plate to ride over; a Scarab does not skim, it
    /// carries momentum, slides and hops sideways. So this is a road to fly INSIDE, open above and below, and each
    /// part of it stands where one of the Scarab's own verbs is asked for:
    ///
    /// <list type="bullet">
    /// <item><b>Kerb studs</b> down both edges, a pair every 36 u: the width you have to slide in.</item>
    /// <item><b>Chevrons</b> on the floor, pointing the way: one every 96 u on a straight, twice as often in a bend.
    /// Their colour changes at every ring (Jade, Ruby, Gold in turn), so the road is read ring to ring.</item>
    /// <item><b>Berms</b>: a banked wall round the OUTSIDE of every corner, from under the floor to over the hull. It
    /// shows the corner from far off and is where a drift's wide line ends up (the throttle and the drift).</item>
    /// <item><b>Juke walls</b> (from I2): a slab across one half of the road, then one across the other half a short
    /// way on. The gap between them is one juke wide and closes too soon to steer round at I4, where the slabs are
    /// live. The juke is needed for these, not only for a ring (Yash's ask 3).</item>
    /// </list>
    ///
    /// <para><b>What every part keeps.</b> No wall within <see cref="RingKeep"/> of a ring or inside the start
    /// line's run; nothing but studs and chevrons inside the road's width; every size inside the prism's scale window.
    /// Pure: a function of the lap, so every peer lays the same road (<c>ScarabRallyRoadTests</c>). Plain prism mass
    /// with the game's own rules: a hull breaks it and nothing grows back. Nothing here reads or writes a vessel.</para>
    /// </summary>
    public static class ScarabRallyRoad
    {
        public const int Kerb = 0, Chevron = 1, Berm = 2, Wall = 3;

        /// <summary>A kerb pair every this many samples (36 u).</summary>
        public const int KerbEvery = 3;
        /// <summary>A chevron every this many samples on a straight (96 u), and in a bend.</summary>
        public const int ChevronEvery = 8, ChevronEveryInBend = 4;
        /// <summary>How far under the centre line the chevrons lie, as a share of the half width.</summary>
        public const float FloorDrop = 0.55f;
        /// <summary>A bend tighter than this (u) gets a berm.</summary>
        public const float BermBelow = 320f;
        /// <summary>u between two rows of a berm, and how far each row leans out past the one under it.</summary>
        public const float BermRowRise = 9f, BermRowLean = 1.5f;
        /// <summary>No chevron within this distance (u) of a ring, along the road.</summary>
        public const float MouthKeep = 30f;
        /// <summary>No juke wall within this distance (u) of a ring, along the road.</summary>
        public const float RingKeep = 90f;
        /// <summary>No juke wall in the run up to ring 0 (the start line stands in it) or just past it (u).</summary>
        public const float StartKeepBehind = 440f, StartKeepAhead = 150f;
        /// <summary>The road is straight for this far (u) before the first slab of a pair and after the second.</summary>
        public const float WallStraightMargin = 36f;

        /// <summary>The colours the chevrons take, one ring's leg after another.</summary>
        static readonly Domains[] LegColours = { Domains.Jade, Domains.Ruby, Domains.Gold };

        static int Rung(int intensity) => Mathf.Clamp(intensity, 1, 4) - 1;

        /// <summary>Rows in a berm: 0, 4, 5, 6.</summary>
        public static int BermRows(int intensity) => new[] { 0, 4, 5, 6 }[Rung(intensity)];

        /// <summary>Pairs of juke walls a lap: 0, 2, 4, 6.</summary>
        public static int WallPairs(int intensity) => new[] { 0, 2, 4, 6 }[Rung(intensity)];

        /// <summary>u between the two slabs of a pair: 264, 144, 120. At the Scarab's 216 u/s that is 1.2 s (room to
        /// steer), 0.67 s (a juke, or a hard correction) and 0.55 s (a juke).</summary>
        public static float WallGap(int intensity) => new[] { 0f, 264f, 144f, 120f }[Rung(intensity)];

        /// <summary>How far each slab reaches past the centre line (u): 0, 0, 6, 8. With it the open halves of a pair
        /// do not line up, so the middle of the road is not a way through.</summary>
        public static float WallOverlap(int intensity) => new[] { 0f, 0f, 6f, 8f }[Rung(intensity)];

        /// <summary>
        /// The road of <paramref name="lap"/> into <paramref name="parts"/> (appended, in lap order by role) and its
        /// juke walls into <paramref name="walls"/> (cleared first, in lap order).
        /// </summary>
        public static void Lay(ScarabRallyLap lap, List<ScarabRallyRoadPart> parts, List<ScarabRallyWall> walls)
        {
            walls.Clear();
            if (lap == null || lap.Count < 24) return;
            int n = lap.Count;
            float half = lap.HalfWidth;

            // Which ring's leg a sample is on, for the chevron colours.
            var leg = new int[n];
            for (int r = 0; r < lap.RingSamples.Length; r++)
            {
                int from = lap.RingSamples[r], to = lap.RingSamples[(r + 1) % lap.RingSamples.Length];
                int span = lap.Ahead(from, to);
                for (int k = 0; k < (span == 0 ? n : span); k++) leg[(from + k) % n] = r;
            }

            // Kerb studs.
            for (int i = 0; i < n; i += KerbEvery)
                for (int s = -1; s <= 1; s += 2)
                    parts.Add(new ScarabRallyRoadPart(lap.Points[i] + lap.Sides[i] * (s * half), lap.Tangents[i], lap.Ups[i],
                                                      new Vector3(1.4f, 1.4f, 5f), Domains.Blue, PrismKind.Shielded, Kerb, i));

            // Chevrons: two arms meeting at a point that leads down the road.
            float arm = 0.6f * half;
            const float Splay = 35f * Mathf.Deg2Rad;
            float cos = Mathf.Cos(Splay), sin = Mathf.Sin(Splay);
            int mouthKeep = Mathf.CeilToInt(MouthKeep / lap.Spacing);
            for (int i = 0; i < n; i++)
            {
                int every = lap.TurnSign[i] != 0 ? ChevronEveryInBend : ChevronEvery;
                if (i % every != 0) continue;
                // A ring's mouth reaches down to the floor: no chevron stands in it.
                int ring = lap.RingSamples[leg[i]], next = lap.RingSamples[(leg[i] + 1) % lap.RingSamples.Length];
                if (Mathf.Min(lap.Ahead(ring, i), lap.Ahead(i, next)) < mouthKeep) continue;
                Vector3 floor = lap.Points[i] - lap.Ups[i] * (FloorDrop * half);
                var colour = LegColours[leg[i] % LegColours.Length];
                for (int s = -1; s <= 1; s += 2)
                    parts.Add(new ScarabRallyRoadPart(floor + lap.Sides[i] * (s * 0.5f * arm * sin),
                                                      (lap.Tangents[i] * cos - lap.Sides[i] * (s * sin)).normalized, lap.Ups[i],
                                                      new Vector3(3f, 1.2f, arm), colour, PrismKind.Plain, Chevron, i));
            }

            // Berms round the outside of the corners.
            int rows = BermRows(lap.Intensity);
            for (int i = 0; rows > 0 && i < n; i++)
            {
                if (lap.TurnSign[i] == 0 || lap.Radius[i] > BermBelow) continue;
                Vector3 outward = lap.Sides[i] * -lap.TurnSign[i];
                // The outside of a bend is longer than its centre line: stretch each plate to close the gaps.
                float length = Mathf.Min(22f, 0.92f * lap.Spacing * (lap.Radius[i] + half) / lap.Radius[i]);
                for (int row = 0; row < rows; row++)
                    parts.Add(new ScarabRallyRoadPart(
                        lap.Points[i] + outward * (half + 4f + row * BermRowLean)
                                      + lap.Ups[i] * (-FloorDrop * half + (row + 0.5f) * BermRowRise),
                        lap.Tangents[i], lap.Ups[i], new Vector3(2f, BermRowRise - 1f, length),
                        Domains.Blue, PrismKind.Plain, Berm, i));
            }

            LayWalls(lap, parts, walls);
        }

        static void LayWalls(ScarabRallyLap lap, List<ScarabRallyRoadPart> parts, List<ScarabRallyWall> walls)
        {
            int pairs = WallPairs(lap.Intensity);
            if (pairs <= 0) return;
            int n = lap.Count;
            float half = lap.HalfWidth, spacing = lap.Spacing;
            int gap = Mathf.Max(2, Mathf.RoundToInt(WallGap(lap.Intensity) / spacing));
            int margin = Mathf.CeilToInt(WallStraightMargin / spacing);
            int ringKeep = Mathf.CeilToInt(RingKeep / spacing);
            int startBehind = Mathf.CeilToInt(StartKeepBehind / spacing), startAhead = Mathf.CeilToInt(StartKeepAhead / spacing);

            // Where a pair may START: straight from before its first slab to after its second, clear of every ring.
            var free = new bool[n];
            for (int i = 0; i < n; i++)
            {
                bool ok = true;
                for (int k = -margin; ok && k <= gap + margin; k++) ok = lap.TurnSign[lap.Wrap(i + k)] == 0;
                for (int r = 0; ok && r < lap.RingSamples.Length; r++)
                {
                    int ring = lap.RingSamples[r];
                    // The pair stands on samples i..i+gap: no ring from ringKeep before it to ringKeep after it,
                    // and the start line's ring further off still (its grid stands behind it).
                    if (lap.Ahead(i - ringKeep, ring) <= gap + 2 * ringKeep) ok = false;
                    if (r == 0 && lap.Ahead(i - startAhead, ring) <= gap + startAhead + startBehind) ok = false;
                }
                free[i] = ok;
            }

            // The pairs, spread round the lap: each takes the free start nearest its place.
            var chosen = new List<int>(pairs);
            int minApart = gap + Mathf.CeilToInt(240f / spacing);
            for (int k = 0; k < pairs; k++)
            {
                int place = Mathf.RoundToInt((k + 0.5f) * n / pairs);
                for (int step = 0; step < n / 2; step++)
                {
                    int pick = -1;
                    for (int sign = -1; sign <= 1 && pick < 0; sign += 2)
                    {
                        int at = lap.Wrap(place + sign * step);
                        if (!free[at]) continue;
                        bool apart = true;
                        foreach (int other in chosen)
                            if (Mathf.Min(lap.Ahead(other, at), lap.Ahead(at, other)) < minApart) apart = false;
                        if (apart) pick = at;
                    }
                    if (pick < 0) continue;
                    chosen.Add(pick);
                    break;
                }
            }
            chosen.Sort();

            float overlap = WallOverlap(lap.Intensity), halfHeight = 0.8f * half;
            int bars = Mathf.Max(3, Mathf.CeilToInt(2f * halfHeight / 10f));
            for (int c = 0; c < chosen.Count; c++)
            {
                for (int slab = 0; slab < 2; slab++)
                {
                    int at = lap.Wrap(chosen[c] + slab * gap);
                    // The first slab's side alternates pair to pair; the second slab is on the other side.
                    Vector3 side = lap.Sides[at] * ((c + slab) % 2 == 0 ? 1f : -1f);
                    float outer = half + 4f;
                    walls.Add(new ScarabRallyWall(lap.Points[at], lap.Tangents[at], lap.Ups[at], side, overlap, outer,
                                                  halfHeight, at));
                    for (int b = 0; b < bars; b++)
                    {
                        float height = -halfHeight + (b + 0.5f) * 2f * halfHeight / bars;
                        parts.Add(new ScarabRallyRoadPart(
                            lap.Points[at] + side * (0.5f * (outer - overlap)) + lap.Ups[at] * height,
                            side, lap.Ups[at], new Vector3(4f, 6f, outer + overlap), Domains.Blue, WallKind(lap.Intensity, b, bars),
                            Wall, at));
                    }
                }
            }
        }

        /// <summary>I2: plain. I3: plain, with every third bar live. I4: every bar live (a danger prism burns the
        /// petals of whoever touches it).</summary>
        static PrismKind WallKind(int intensity, int bar, int bars)
        {
            int rung = Rung(intensity);
            if (rung >= 3) return PrismKind.Danger;
            return rung == 2 && bar % 3 == 1 ? PrismKind.Danger : PrismKind.Plain;
        }

        /// <summary>
        /// The AI's juke for a wall (SCARABRALLY.md "AI"): flying on as it is, does the hull meet a slab between
        /// <paramref name="minSeconds"/> and <paramref name="maxSeconds"/> from now? Then juke across the road, away
        /// from the slab's kerb. Pure, so it is unit-tested; the race calls it for AI hulls only.
        /// </summary>
        public static bool DodgeShove(Vector3 position, Vector3 velocity, IReadOnlyList<ScarabRallyWall> walls,
                                      float minSeconds, float maxSeconds, float hullMargin, out Vector3 shove)
        {
            shove = default;
            if (walls == null) return false;
            for (int i = 0; i < walls.Count; i++)
            {
                var wall = walls[i];
                float closing = Vector3.Dot(velocity, wall.Axis);
                if (closing < 1f) continue;
                float t = Vector3.Dot(wall.Centre - position, wall.Axis) / closing;
                if (t < minSeconds || t > maxSeconds) continue;
                if (!wall.Blocks(position + velocity * t, hullMargin)) continue;
                shove = -wall.Side;
                return true;
            }
            return false;
        }
    }
}
