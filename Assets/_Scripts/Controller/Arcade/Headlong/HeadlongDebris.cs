using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Headlong's starting DEBRIS (HEADLONG.md §0b; Garrett, 2026-12-09: "rhino time arcade game needs initial debris
    /// so the first lap is fun because your plow has stuff to hit").
    ///
    /// <para><b>Why.</b> Since #2233 the Rhino's ramp burns a tank that only ploughing fills (0.0018 a prism, from
    /// empty at the start), and an empty tank tops the ramp out at 2.5x cruise, 125 u/s
    /// (<c>RHINO_RAMP_BOOST.md</c> § "Fuel"). A hedge is a wall 4 u thick, so the hull's 14 u blade meets one or two of
    /// its slabs: about 0.003 of a tank. So lap 1 crawled at the fumes cap with nothing for the plough to do.</para>
    ///
    /// <para><b>What.</b> Loose rubble lying ON the line down the middle of every leg: clumps of tumbled plain blocks
    /// (6-12 u), a clump every ~45 u, each a short drift 20 u round the leg's flown line (the Hermite curve through the two rings along their axes,
    /// <see cref="SpearlineRuins.LinePoint"/>: the line a pilot and the AI actually fly). Holding the line ploughs
    /// through them clump after clump (thud, thud, thud) and fills the tank in the first lap; a pilot who strays off
    /// the line ploughs less and stays on fumes. Laid ONCE, when the course is raised, and never stood back up (the
    /// hedges are): lap 1 meets it whole, later laps meet what the plough threw aside. It never stands in a hedge, on a
    /// Time crystal, in a ring's approach, in another leg's lane, or in a ruin.</para>
    ///
    /// <para><b>The ladder</b> keeps the same rubble on every rung, a little thinner going up (I4 starts at Time 5 and
    /// winds up faster, so it fills sooner): debris is the first lap's fuel, never a rung's difficulty (a ladder steepens
    /// through the track, Docs/LoopAtlas/BOARD.md "ladder").</para>
    ///
    /// <para>Pure: a function of the lap, the rung, the hedges, the crystals and the ruins, so every peer lays the same
    /// pieces (<c>HeadlongDebrisTests</c>). Every piece is plain mass with the game's own prism rules; the mode reads and
    /// writes no vessel (LOCKED, Shombith 2026-10-31).</para>
    /// </summary>
    public static class HeadlongDebris
    {
        /// <summary>One block of rubble, in world space.</summary>
        public readonly struct Piece
        {
            public readonly Vector3 Position;
            public readonly Quaternion Rotation;
            public readonly Vector3 Scale;
            /// <summary>The leg it lies on: from gate <c>Leg</c> to gate <c>Leg + 1</c> (wrapping).</summary>
            public readonly int Leg;
            /// <summary>Its clump, counted from 0 round the lap (the AI aims at clumps).</summary>
            public readonly int Clump;
            /// <summary>Its clump's centre, on the flown line.</summary>
            public readonly Vector3 ClumpCentre;

            public Piece(Vector3 position, Quaternion rotation, Vector3 scale, int leg, int clump, Vector3 clumpCentre)
            {
                Position = position; Rotation = rotation; Scale = scale; Leg = leg; Clump = clump; ClumpCentre = clumpCentre;
            }

            /// <summary>Half its largest side: the ball every clearance takes it as.</summary>
            public float Half => 0.5f * Mathf.Max(Scale.x, Mathf.Max(Scale.y, Scale.z));
        }

        // ── The ladder ────────────────────────────────────────────────────────────────────────

        /// <summary>Blocks in one clump, I1-I4.</summary>
        public static readonly int[] PiecesPerClumpByIntensity = { 22, 20, 19, 18 };

        /// <summary>Clump spacing along a leg (u), centre to centre; each clump is jittered by a quarter of it.</summary>
        public const float ClumpSpacing = 45f;

        /// <summary>A clump's radius round the line (u): the blade is 14 u wide and the AI's line strays about 10 u.</summary>
        public const float DriftRadius = 20f;

        /// <summary>A clump's half-length along the leg (u): clumps overlap a little, with thin gaps between.</summary>
        public const float ClumpHalfLength = 18f;

        /// <summary>How far (u) a clump's centre may sit off the line, across it.</summary>
        public const float ClumpWander = 5f;

        /// <summary>A block's sides (u).</summary>
        public const float MinPiece = 6f, MaxPiece = 12f;

        /// <summary>No rubble nearer a ring than this along its leg (u): the mouth and its approach stay clear.</summary>
        public const float RingClearance = 120f;

        /// <summary>No rubble within this (u) of ANOTHER leg's line, so it lies only where its own leg is flown.</summary>
        public const float OtherLegLane = 40f;

        /// <summary>The gap (u) a block keeps from a ruin prism.</summary>
        public const float RuinGap = 6f;

        /// <summary>The most blocks a lap lays (the frame budget, on top of the hedges and the I4 ruins).</summary>
        public const int MaxPiecesPerLap = 1600;

        // ── What a lap of it is worth (the tests' and the harness's measure) ───────────────────

        /// <summary>Tank a ploughed prism adds: <c>RhinoPloughFuelByPrismEffect._resourceAmount</c> (the tank holds 1).
        /// <c>headlong_course_harness/run.sh --self-test</c> holds it to the asset.</summary>
        public const float FuelPerPrism = 0.0018f;

        /// <summary>The plough's face at rest (u): the Mass blade, 14 u wide and 10 u tall (<c>RhinoPloughBlade</c>).</summary>
        public const float BladeHalfWidth = 7f, BladeHalfHeight = 5f;

        /// <summary>
        /// Blocks a blade flying every leg's flown line (<see cref="SpearlineRuins.LinePoint"/>), <paramref name="offLine"/> u to one side of it, meets in
        /// one lap: a block is met when it reaches into the blade's face swept down the leg.
        /// </summary>
        public static int MetOnLine(IReadOnlyList<RaceGate> lap, IReadOnlyList<Piece> pieces, float offLine)
        {
            const int samples = 48;
            int n = lap?.Count ?? 0, met = 0;
            for (int i = 0; n >= 3 && i < pieces.Count; i++)
            {
                var piece = pieces[i];
                var ga = lap[piece.Leg];
                var gb = lap[(piece.Leg + 1) % n];
                // The nearest sample of the leg's flown line, and the blade's frame there.
                float bestT = 0f, best = float.MaxValue;
                for (int k = 0; k <= samples; k++)
                {
                    float d = (SpearlineRuins.LinePoint(ga, gb, k / (float)samples) - piece.Position).sqrMagnitude;
                    if (d < best) { best = d; bestT = k / (float)samples; }
                }
                Vector3 dir = SpearlineRuins.LineDirection(ga, gb, bestT);
                HeadlongHedges.Frame(dir, out var right, out var up);
                Vector3 d0 = piece.Position - SpearlineRuins.LinePoint(ga, gb, bestT);
                d0 -= dir * Vector3.Dot(d0, dir);
                float x = Vector3.Dot(d0, right) - offLine, y = Vector3.Dot(d0, up);
                if (Mathf.Abs(x) < BladeHalfWidth + piece.Half && Mathf.Abs(y) < BladeHalfHeight + piece.Half) met++;
            }
            return met;
        }

        public static int PiecesPerClump(int intensity) => PiecesPerClumpByIntensity[Mathf.Clamp(intensity, 1, 4) - 1];

        // ── Placement ─────────────────────────────────────────────────────────────────────────

        /// <summary>
        /// The rubble of one lap of <paramref name="lap"/> at <paramref name="intensity"/>, in leg order, kept clear of
        /// the hedges, the crystals and the laid ruin prisms (<paramref name="ruins"/> with <paramref name="ruinLaid"/>;
        /// either may be null). Clears <paramref name="into"/>. A pure function of its inputs.
        /// </summary>
        public static void Lay(IReadOnlyList<RaceGate> lap, int intensity, IReadOnlyList<HeadlongHedges.Hedge> hedges,
                               IReadOnlyList<Vector3> crystals, IReadOnlyList<SpearlineRuinPart> ruins,
                               IReadOnlyList<bool> ruinLaid, IReadOnlyList<SpearlineRuinWheel> wheels, List<Piece> into)
        {
            into.Clear();
            int n = lap?.Count ?? 0;
            if (n < 3) return;
            int perClump = PiecesPerClump(intensity);
            Vector3 origin = lap[0].Position;
            int salt = Mathf.FloorToInt(Mathf.Abs(origin.x) + Mathf.Abs(origin.y) + Mathf.Abs(origin.z)) * 31 + intensity;
            int clumpNo = -1;

            for (int leg = 0; leg < n && into.Count < MaxPiecesPerLap; leg++)
            {
                var ga = lap[leg];
                var gb = lap[(leg + 1) % n];
                float length = LegLength(ga, gb);
                float usable = length - 2f * RingClearance;
                if (usable < ClumpSpacing) continue;
                int clumps = Mathf.FloorToInt(usable / ClumpSpacing);
                float first = RingClearance + 0.5f * (usable - (clumps - 1) * ClumpSpacing);

                for (int c = 0; c < clumps && into.Count < MaxPiecesPerLap; c++)
                {
                    clumpNo++;
                    int clumpSalt = salt + leg * 7919 + c * 104729;
                    float jitter = (SpearlineSeals.Hash01(clumpSalt, 1, 0) - 0.5f) * 0.5f * ClumpSpacing;
                    float s = Mathf.Clamp(first + c * ClumpSpacing + jitter, RingClearance, length - RingClearance);
                    float t = s / length;
                    Vector3 dir = SpearlineRuins.LineDirection(ga, gb, t);
                    HeadlongHedges.Frame(dir, out var right, out var up);
                    float wanderAngle = SpearlineSeals.Hash01(clumpSalt, 2, 0) * 2f * Mathf.PI;
                    float wander = ClumpWander * SpearlineSeals.Hash01(clumpSalt, 3, 0);
                    Vector3 centre = SpearlineRuins.LinePoint(ga, gb, t)
                                     + (right * Mathf.Cos(wanderAngle) + up * Mathf.Sin(wanderAngle)) * wander;

                    for (int k = 0; k < perClump && into.Count < MaxPiecesPerLap; k++)
                    {
                        float h1 = SpearlineSeals.Hash01(clumpSalt, k, 11), h2 = SpearlineSeals.Hash01(clumpSalt, k, 12);
                        float h3 = SpearlineSeals.Hash01(clumpSalt, k, 13);
                        // Uniform over the disc across the line, uniform along the clump's length.
                        float r = DriftRadius * Mathf.Sqrt(h1);
                        float phi = h2 * 2f * Mathf.PI;
                        Vector3 p = centre + (right * Mathf.Cos(phi) + up * Mathf.Sin(phi)) * r
                                    + dir * ((h3 * 2f - 1f) * ClumpHalfLength);
                        if ((p - ga.Position).magnitude < RingClearance || (p - gb.Position).magnitude < RingClearance) continue;

                        float side = Mathf.Lerp(MinPiece, MaxPiece, SpearlineSeals.Hash01(clumpSalt, k, 14));
                        var scale = new Vector3(side,
                                                side * Mathf.Lerp(0.55f, 1f, SpearlineSeals.Hash01(clumpSalt, k, 15)),
                                                Mathf.Min(MaxPiece, side * Mathf.Lerp(0.7f, 1.3f, SpearlineSeals.Hash01(clumpSalt, k, 16))));
                        // Tumbled: a forward anywhere on the sphere, rolled by a third draw.
                        float z = SpearlineSeals.Hash01(clumpSalt, k, 17) * 2f - 1f;
                        float az = SpearlineSeals.Hash01(clumpSalt, k, 18) * 2f * Mathf.PI;
                        float rim = Mathf.Sqrt(Mathf.Max(0f, 1f - z * z));
                        var forward = new Vector3(rim * Mathf.Cos(az), rim * Mathf.Sin(az), z);
                        HeadlongHedges.Frame(forward, out var across, out var over);
                        float roll = SpearlineSeals.Hash01(clumpSalt, k, 19) * 2f * Mathf.PI;
                        var rotation = Quaternion.LookRotation(forward, across * Mathf.Cos(roll) + over * Mathf.Sin(roll));
                        var piece = new Piece(p, rotation, scale, leg, clumpNo, centre);
                        if (!Clear(piece, lap, hedges, crystals, ruins, ruinLaid, wheels)) continue;
                        into.Add(piece);
                    }
                }
            }
        }

        /// <summary>The flown line's length from <paramref name="a"/> to <paramref name="b"/> (u), summed over samples.</summary>
        public static float LegLength(in RaceGate a, in RaceGate b)
        {
            const int samples = 24;
            float length = 0f;
            Vector3 prev = a.Position;
            for (int k = 1; k <= samples; k++)
            {
                Vector3 cur = SpearlineRuins.LinePoint(a, b, k / (float)samples);
                length += (cur - prev).magnitude;
                prev = cur;
            }
            return length;
        }

        /// <summary>Is <paramref name="piece"/> clear of every hedge, crystal, ruin prism, turning wheel's sweep and other
        /// leg's lane?</summary>
        public static bool Clear(in Piece piece, IReadOnlyList<RaceGate> lap, IReadOnlyList<HeadlongHedges.Hedge> hedges,
                                 IReadOnlyList<Vector3> crystals, IReadOnlyList<SpearlineRuinPart> ruins,
                                 IReadOnlyList<bool> ruinLaid, IReadOnlyList<SpearlineRuinWheel> wheels)
        {
            float half = piece.Half;
            if (HeadlongRuins.PointClearance(piece.Position, half, hedges, crystals) < 0f) return false;
            int n = lap.Count;
            for (int other = 0; other < n; other++)
            {
                if (other == piece.Leg) continue;
                if (SpearlineRuins.LegDistance(lap, other, piece.Position) < OtherLegLane + half) return false;
            }
            for (int i = 0; ruins != null && i < ruins.Count; i++)
            {
                if (ruinLaid != null && i < ruinLaid.Count && !ruinLaid[i]) continue;
                var part = ruins[i];
                float reach = 0.5f * Mathf.Max(part.Scale.x, Mathf.Max(part.Scale.y, part.Scale.z));
                if ((piece.Position - part.Position).magnitude < reach + half + RuinGap) return false;
            }
            for (int w = 0; wheels != null && w < wheels.Count; w++)
            {
                // The whole disc the wheel turns through, hub to rim, as thick as its spoke stones.
                Vector3 d = piece.Position - wheels[w].Centre;
                float axial = Mathf.Abs(Vector3.Dot(d, wheels[w].Axis));
                float radial = (d - wheels[w].Axis * Vector3.Dot(d, wheels[w].Axis)).magnitude;
                if (axial < HeadlongRuins.WheelHalfDepth + half + RuinGap &&
                    radial < SpearlineRuins.WheelRadius + half + RuinGap) return false;
            }
            return true;
        }
    }
}
