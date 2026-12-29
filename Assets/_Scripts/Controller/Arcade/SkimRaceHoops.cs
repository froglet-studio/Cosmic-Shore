using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where Skim Race's rings stand: on the SKIM LINE of the track, so the verb that builds the Squirrel's speed is the
    /// verb that takes the ring (Garrett, 2026-12-01: "squirrel can skim prisms and move faster, so we add tracks").
    /// Pure functions of the authored waypoint track and the random numbers the caller draws, so the edit-mode tests
    /// and the race simulator hold the shipped placement (SKIMRACE.md, "Rings on the skim line").
    ///
    /// <para><b>The ladder.</b> Every ring can be threaded while skimming, on every rung. What climbs is how much the
    /// pilot has to place themselves on the track to do it:</para>
    /// <code>
    ///   I1  the ring hangs round the track: skim either face, down the middle
    ///   I2  the ring stands on one face, which changes twice a lap: be on that face
    ///   I3  smaller, off the middle by up to 8 u, the face changes four times a lap
    ///   I4  smaller again, off the middle by up to 10 u, the face changes six times a lap
    /// </code>
    ///
    /// <para><b>The face is a function of the place on the lap</b>, never a draw: every team's ring at one anchor is on
    /// the same face, so no team gets the near side, and a lap can be learned. A ring's place along and across the
    /// track is drawn (the randomness the old 35 u shell had), only as far as it still threads.</para>
    ///
    /// <para>The geometry comes from Yash's unmerged hoops work (<c>claude/squirrel-time-upgrade-b02f6b</c>,
    /// 2026-11-11). That branch's Time crystals, live wires, toasts and Time-5 card row are not used. The vessel is
    /// untouched: the sizes below are the shipped Squirrel's, read and never written.</para>
    /// </summary>
    public static class SkimRaceHoops
    {
        // ── The ladder (index 0 is intensity 1) ──────────────────────────────

        static readonly bool[] StandsOnFaceByIntensity = { false, true, true, true };
        static readonly float[] LateralReachByIntensity = { 4f, 4f, 8f, 10f };
        // Even, so the face is the same on both sides of the lap's seam.
        static readonly int[] FaceChangesPerLapByIntensity = { 0, 2, 4, 6 };

        static int Index(int intensity) => Mathf.Clamp(intensity, 1, 4) - 1;

        /// <summary>False: the ring hangs round the track and either face threads it. True: it stands on one face.</summary>
        public static bool StandsOnFace(int intensity) => StandsOnFaceByIntensity[Index(intensity)];

        /// <summary>The farthest (u, either way) a ring's centre stands from the track's centre line.</summary>
        public static float LateralReach(int intensity) => LateralReachByIntensity[Index(intensity)];

        /// <summary>How many times a lap the rings change face.</summary>
        public static int FaceChangesPerLap(int intensity) => FaceChangesPerLapByIntensity[Index(intensity)];

        // ── The track and the hull (the shipped numbers, Docs/SKIM_RACE_AI.md §2) ──

        /// <summary>Half the plate's width as the hull meets it: the 10 u plate's super-shield shell.</summary>
        public const float PlateHalfWidth = 15f;

        /// <summary>Half the plate's thickness as the hull meets it (the same shell).</summary>
        public const float PlateShellHalfThickness = 1.5f;

        /// <summary>The plate's own surface: what the skimmer measures to and a standing ring's rim rests on.</summary>
        public const float PlateTop = 0.5f;

        /// <summary>The Squirrel's skimmer radius at Space 0.</summary>
        public const float SkimmerRadius = 7.5f;

        /// <summary>Half the Squirrel's hull box across.</summary>
        public const float HullHalfWidth = 2.06f;

        /// <summary>The hull-centre height over the plate's middle that a pilot skimming the track flies.</summary>
        public const float SkimLine = 6f;

        /// <summary>The skim band: the heights that clear the plate's shell with room and still skim the plate.</summary>
        public const float SkimBandLow = 4f;
        public const float SkimBandHigh = PlateTop + SkimmerRadius;

        /// <summary>How far inside the drawn rim the hull's centre stays to count as a comfortable pass: the hull's half
        /// diagonal plus the rim's own thickness. The game counts any crossing of the mouth; this is the margin the
        /// ladder is cut with.</summary>
        public const float RimMargin = 3.5f;

        /// <summary>How far along the track (u, either way) a ring may stand from its anchor's foot.</summary>
        public const float AlongReach = 30f;

        /// <summary>Spacing (u) of the sampled track the frames are read from: finer than the 12 u plates.</summary>
        public const float SampleSpacing = 6f;

        // ── The track, sampled ───────────────────────────────────────────────

        /// <summary>The track at one arc length: its centre, the way it runs, its floor's normal and across the plate.</summary>
        public readonly struct Frame
        {
            public readonly Vector3 Position, Tangent, Normal, Lateral;

            public Frame(Vector3 position, Vector3 tangent, Vector3 normal, Vector3 lateral)
            {
                Position = position;
                Tangent = tangent;
                Normal = normal;
                Lateral = lateral;
            }
        }

        /// <summary>The closed track as <c>SpawnableWaypointTrack</c> lays it: the waypoints, straight or uniform
        /// Catmull-Rom, with the authored ribbon normals (none = world up).</summary>
        public sealed class Ribbon
        {
            readonly List<Vector3> _points = new();
            readonly List<Vector3> _ups = new();
            readonly List<float> _arcs = new();

            public int Count => _points.Count;
            public float Length { get; private set; }

            public static Ribbon Build(IReadOnlyList<Vector3> waypoints, IReadOnlyList<Vector3> ups, bool spline)
            {
                var ribbon = new Ribbon();
                int count = waypoints?.Count ?? 0;
                if (count < 2) return ribbon;
                bool hasUps = ups != null && ups.Count == count;

                for (int segment = 0; segment < count; segment++)
                {
                    int next = (segment + 1) % count;
                    float chord = Vector3.Distance(waypoints[segment], waypoints[next]);
                    int steps = Mathf.Max(2, Mathf.CeilToInt(chord / SampleSpacing));
                    for (int k = 0; k < steps; k++)
                    {
                        float t = (float)k / steps;
                        ribbon._points.Add(Sample(waypoints, segment, t, spline));
                        ribbon._ups.Add(hasUps ? Sample(ups, segment, t, spline) : Vector3.up);
                    }
                }

                float arc = 0f;
                for (int i = 0; i < ribbon._points.Count; i++)
                {
                    ribbon._arcs.Add(arc);
                    arc += Vector3.Distance(ribbon._points[i], ribbon._points[(i + 1) % ribbon._points.Count]);
                }
                ribbon.Length = arc;
                return ribbon;
            }

            /// <summary>The arc length of the track point nearest <paramref name="point"/> (a scan: asked once a
            /// pickup, never per frame).</summary>
            public float ArcNearest(Vector3 point)
            {
                int best = 0;
                float bestSqr = float.MaxValue;
                for (int i = 0; i < _points.Count; i++)
                {
                    float sqr = (_points[i] - point).sqrMagnitude;
                    if (sqr >= bestSqr) continue;
                    bestSqr = sqr;
                    best = i;
                }
                return _arcs[best];
            }

            /// <summary><paramref name="arc"/> wrapped into one lap.</summary>
            public float Wrap(float arc)
            {
                if (Length <= 0f) return 0f;
                arc %= Length;
                return arc < 0f ? arc + Length : arc;
            }

            /// <summary>The track's frame at <paramref name="arc"/> (wrapped), between samples.</summary>
            public Frame At(float arc)
            {
                arc = Wrap(arc);
                int low = 0, high = _points.Count - 1;
                while (low < high)   // the last sample at or before this arc
                {
                    int middle = (low + high + 1) / 2;
                    if (_arcs[middle] <= arc) low = middle;
                    else high = middle - 1;
                }

                int next = (low + 1) % _points.Count;
                float span = (next == 0 ? Length : _arcs[next]) - _arcs[low];
                float t = span > 1e-5f ? (arc - _arcs[low]) / span : 0f;

                Vector3 tangent = (_points[next] - _points[low]).normalized;
                Vector3 up = Vector3.Lerp(_ups[low], _ups[next], t);
                Vector3 normal = (up - tangent * Vector3.Dot(up, tangent)).normalized;
                return new Frame(Vector3.Lerp(_points[low], _points[next], t), tangent, normal,
                    Vector3.Cross(normal, tangent).normalized);
            }

            static Vector3 Sample(IReadOnlyList<Vector3> p, int segment, float t, bool spline)
            {
                int n = p.Count;
                Vector3 p1 = p[segment], p2 = p[(segment + 1) % n];
                if (!spline) return Vector3.Lerp(p1, p2, t);
                Vector3 p0 = p[(segment - 1 + n) % n], p3 = p[(segment + 2) % n];
                float t2 = t * t, t3 = t2 * t;
                return 0.5f * (2f * p1 + (p2 - p0) * t + (2f * p0 - 5f * p1 + 4f * p2 - p3) * t2
                               + (3f * p1 - p0 - 3f * p2 + p3) * t3);
            }
        }

        // ── The rings ────────────────────────────────────────────────────────

        /// <summary>A placed ring: its centre, the track's frame at its foot, the face it belongs to (+1 the floor's
        /// normal side, -1 the underside), its centre's height on that face, its offset across the plate and its
        /// mouth radius.</summary>
        public readonly struct Hoop
        {
            public readonly Vector3 Centre;
            public readonly Frame Foot;
            public readonly float Face, Height, Lateral, Mouth;

            public Hoop(Vector3 centre, in Frame foot, float face, float height, float lateral, float mouth)
            {
                Centre = centre;
                Foot = foot;
                Face = face;
                Height = height;
                Lateral = lateral;
                Mouth = mouth;
            }
        }

        /// <summary>The face (+1 or -1) the rings at <paramref name="arc"/> are on.</summary>
        public static float FaceAt(float arc, float length, int intensity)
        {
            int changes = FaceChangesPerLap(intensity);
            if (changes <= 0 || length <= 0f) return 1f;
            int stretch = Mathf.Clamp(Mathf.FloorToInt(arc / length * changes), 0, changes - 1);
            return (stretch & 1) == 0 ? 1f : -1f;
        }

        /// <summary>
        /// The ring for a crystal spawned against <paramref name="anchor"/>, with a mouth of
        /// <paramref name="mouthRadius"/>. <paramref name="along01"/> and <paramref name="lateral01"/> are uniform
        /// draws in [0, 1]. The face is read at the anchor's own foot, so the draw along the track never flips it.
        /// </summary>
        public static Hoop Place(Ribbon ribbon, Vector3 anchor, int intensity, float mouthRadius,
                                 float along01, float lateral01)
        {
            float anchorArc = ribbon.ArcNearest(anchor);
            float face = FaceAt(anchorArc, ribbon.Length, intensity);
            Frame foot = ribbon.At(anchorArc + Mathf.Lerp(-AlongReach, AlongReach, along01));

            float reach = LateralReach(intensity);
            float lateral = Mathf.Lerp(-reach, reach, lateral01);
            // Standing: the rim rests on the plate, like a wheel on a road. Hanging: the centre is on the skim line and
            // the wide I1 mouth goes right round the track.
            float height = StandsOnFace(intensity) ? mouthRadius + PlateTop : SkimLine;
            Vector3 centre = foot.Position + foot.Normal * (face * height) + foot.Lateral * lateral;
            return new Hoop(centre, foot, face, height, lateral, mouthRadius);
        }

        /// <summary>
        /// Where across the plate (u) a hull at <paramref name="height"/> (signed: + is the ring's own face) passes the
        /// ring with <see cref="RimMargin"/> inside the rim while still over the plate. False when it cannot.
        /// </summary>
        public static bool TryGetThreadWindow(in Hoop hoop, float height, out float low, out float high)
        {
            low = high = 0f;
            float r = hoop.Mouth - RimMargin;
            float dh = height - hoop.Height;
            if (r <= 0f || Mathf.Abs(dh) >= r) return false;
            float half = Mathf.Sqrt(r * r - dh * dh);
            low = Mathf.Max(hoop.Lateral - half, HullHalfWidth - PlateHalfWidth);
            high = Mathf.Min(hoop.Lateral + half, PlateHalfWidth - HullHalfWidth);
            return high > low;
        }

        /// <summary>How far (u) inside a hanging ring's rim the farthest corner of the plate's shell stays. Negative
        /// means the rim cuts the plate.</summary>
        public static float HangingRimClearance(in Hoop hoop)
        {
            float across = PlateHalfWidth + Mathf.Abs(hoop.Lateral);
            float down = PlateShellHalfThickness + hoop.Height;
            return hoop.Mouth - Mathf.Sqrt(across * across + down * down);
        }
    }
}
