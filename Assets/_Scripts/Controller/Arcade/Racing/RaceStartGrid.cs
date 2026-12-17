using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where every pilot of a switch race starts, for every player count: behind the first switch, each one pointed
    /// through its mouth, with the second switch beyond it (Garrett, 2026-12-08: "all the time games should have
    /// thoughtful positions and orientations for every player count such that they are pointed at the first ring, and
    /// the second ring").
    ///
    /// <para><b>Why this exists.</b> Fifteen Time games started on the platform's cell ring: every pilot on the
    /// equator, facing the cell's centre, with the first switch hundreds of units up on the ring's pole. Measured over
    /// every count from 1 to 9: no pilot faced the first switch (60-90 degrees off), and most would have met it from
    /// behind. The line-abreast starts (Breach, Decoy Run, Perch Run, Slip Line) faced it, but from four or five pilots
    /// the outer seats flew straight past its rim.</para>
    ///
    /// <para><b>The rule, in one sentence a player could check.</b> Everyone stands the same distance behind the first
    /// switch, spread on a small ring round the line to it, each nose aimed at its own point inside the mouth; the line
    /// leans toward the second switch as far as the first can still be threaded cleanly.</para>
    ///
    /// <list type="bullet">
    /// <item><b>The line.</b> The first switch's own axis, turned toward the second switch by at most
    /// <see cref="MaxLeanDegrees"/>. Flying the line threads switch 1 and looks at switch 2; the lean is capped because
    /// a switch met too far off its axis shows a thin mouth.</item>
    /// <item><b>The formation, by count.</b> 1: on the line. 2: side by side. 3: a triangle, point up. 4: a square.
    /// 5: a pentagon, point up. 6: a hexagon, flat top. 7-9: a ring. Neighbours are <see cref="SeatSpacing"/> apart, so
    /// a bigger squad stands on a wider ring, never a tighter one.</item>
    /// <item><b>Fair.</b> Every seat is the same distance from the point it aims at, and every aim point is inside the
    /// first mouth, so no seat is closer to the first switch than another and every straight start threads it.</item>
    /// <item><b>No pile-up at the mouth.</b> Each seat aims at its own point, the formation shrunk into the mouth
    /// (<see cref="MouthAimFraction"/> of the radius), so the pilots cross the first switch spread out rather than all
    /// through its centre.</item>
    /// <item><b>Level.</b> "Up" is world up, as for every other spawn (<see cref="CosmicShore.Utility.CellSpawnFormation"/>),
    /// unless the line is nearly vertical, where the cell's outward direction stands in.</item>
    /// <item><b>Inside the arena.</b> <see cref="ForCourse"/> backs the lean off, then tips the line toward the cell,
    /// shortening the standoff at each step, until every seat is inside the membrane, outside the nucleus and clear of
    /// every other switch.</item>
    /// </list>
    ///
    /// <para>Pure and deterministic (no scene, no <c>Random</c>, no <c>Time</c>), like <see cref="RaceCourseGeometry"/>:
    /// the server asks for it during the spawn chain (<see cref="IPlayerSpawnLine"/>), and the tests ask for it
    /// offline.</para>
    /// </summary>
    public static class RaceStartGrid
    {
        /// <summary>Distance between neighbouring seats, units: about a hull and its trail apart.</summary>
        public const float SeatSpacing = 50f;

        /// <summary>The furthest the start line turns off the first switch's axis toward the second, degrees.</summary>
        public const float MaxLeanDegrees = 35f;

        /// <summary>How far into the first mouth the aim points spread, as a fraction of its radius.</summary>
        public const float MouthAimFraction = 0.45f;

        /// <summary>How far past the course shell's outer edge a seat may stand (the membrane is about 120 beyond it).</summary>
        public const float OuterMargin = 60f;

        /// <summary>The clearance a seat keeps from any switch but the first, beyond that switch's mouth.</summary>
        public const float SwitchClearance = 40f;

        /// <summary>The steepest a seat may meet the first switch, degrees off its axis: past this its mouth reads as a
        /// sliver, and <see cref="ForCourse"/> tries the next line.</summary>
        public const float MaxMeetDegrees = 65f;

        // What ForCourse tries, best first: the line leaning toward the second switch by all, half or none of the
        // lean, then (for a first switch hard against the membrane) the axis tipped toward the cell by 15, 30 or 45
        // degrees; at each, the full standoff, then three quarters, a half and a third.
        static readonly float[] LeanSteps = { 1f, 0.5f, 0f };
        static readonly float[] InwardSteps = { 15f, 30f, 45f };
        static readonly float[] StandoffSteps = { 1f, 0.75f, 0.5f, 0.35f };

        /// <summary>
        /// Seats for <paramref name="count"/> pilots on a course: behind <c>course[0]</c>, the line leaning toward
        /// <c>course[1]</c>. Positions are in the course's own frame (pass a world-space course and
        /// <paramref name="cellCentre"/> for world seats). Every seat is kept outside <paramref name="nucleusRadius"/>
        /// and within <paramref name="outer"/> (the course shell's outer edge) plus <see cref="OuterMargin"/> of
        /// <paramref name="cellCentre"/>; 0 skips that bound.
        /// </summary>
        public static Pose[] ForCourse(int count, IReadOnlyList<RaceGate> course, Vector3 cellCentre,
                                       float standoff, float nucleusRadius, float outer)
        {
            if (course == null || course.Count == 0) return null;
            var first = course[0];
            Vector3 axis = first.Axis.sqrMagnitude > 1e-6f ? first.Axis.normalized : Vector3.forward;
            Vector3 outward = first.Position - cellCentre;
            Vector3 lean = course.Count > 1 ? LeanToward(axis, course[1].Position - first.Position, MaxLeanDegrees) : axis;
            float aim = first.Radius * MouthAimFraction;

            var lines = new List<Vector3>(LeanSteps.Length + InwardSteps.Length);
            for (int l = 0; l < LeanSteps.Length; l++) lines.Add(Vector3.Slerp(axis, lean, LeanSteps[l]).normalized);
            for (int k = 0; k < InwardSteps.Length; k++) lines.Add(LeanToward(axis, -outward, InwardSteps[k]));

            Pose[] best = null;
            float bestOver = float.MaxValue;
            for (int l = 0; l < lines.Count; l++)
            {
                for (int s = 0; s < StandoffSteps.Length; s++)
                {
                    var seats = Build(count, first.Position, lines[l], standoff * StandoffSteps[s], aim, outward, axis);
                    float over = Overreach(seats, course, cellCentre, nucleusRadius, outer);
                    if (over <= 0f) return seats;
                    if (over < bestOver) { best = seats; bestOver = over; }
                }
            }

            // Nothing fits everywhere (a first switch boxed in on every side): the seats that reach least far past a
            // bound. The course's own validation is what keeps this rare.
            return best;
        }

        /// <summary>
        /// Seats for <paramref name="count"/> pilots lined up on <paramref name="target"/>: the formation's centre
        /// <paramref name="standoff"/> back along <paramref name="line"/>, each seat aimed at its own point within
        /// <paramref name="aimRadius"/> of the target, in the switch's own plane (square to <paramref name="mouthAxis"/>;
        /// zero means the line), so the straight flight crosses the switch exactly there. <paramref name="outward"/>
        /// stands in for world up when the line is nearly vertical (any direction off the line will do; zero picks one).
        /// </summary>
        public static Pose[] Build(int count, Vector3 target, Vector3 line, float standoff, float aimRadius,
                                   Vector3 outward = default, Vector3 mouthAxis = default)
        {
            count = Mathf.Max(1, count);
            Vector3 d = line.sqrMagnitude > 1e-6f ? line.normalized : Vector3.forward;
            Basis(d, outward, out Vector3 right, out Vector3 up);

            Vector3 centre = target - d * Mathf.Max(0f, standoff);
            float ring = RingRadius(count);
            float shrink = ring > 1e-3f ? Mathf.Min(1f, Mathf.Max(0f, aimRadius) / ring) : 0f;
            Vector3 mouth = mouthAxis.sqrMagnitude > 1e-6f ? mouthAxis.normalized : d;

            var poses = new Pose[count];
            for (int i = 0; i < count; i++)
            {
                Vector3 offset = SeatOffset(i, count, right, up) * ring;
                Vector3 seat = centre + offset;
                Vector3 inMouth = offset - mouth * Vector3.Dot(offset, mouth);
                Vector3 aimAt = target + (inMouth.sqrMagnitude > 1e-6f ? inMouth.normalized * (ring * shrink) : Vector3.zero);
                Vector3 forward = aimAt - seat;
                if (forward.sqrMagnitude < 1e-6f) forward = d;
                poses[i] = new Pose(seat, Quaternion.LookRotation(forward.normalized, up));
            }
            return poses;
        }

        /// <summary>
        /// Seats for <paramref name="count"/> pilots abreast on a row across <paramref name="line"/>, square to
        /// <paramref name="up"/>, <paramref name="spacing"/> apart and <paramref name="standoff"/> behind
        /// <paramref name="target"/>: for a mode whose pilots must start in one plane (Decoy Run's flat). Like
        /// <see cref="Build"/>, each seat is aimed at its own point within <paramref name="aimRadius"/> of the target, so
        /// the outer seats of a long row still thread the first switch instead of flying past its rim.
        /// </summary>
        public static Pose[] BuildRow(int count, Vector3 target, Vector3 line, Vector3 up, float standoff, float spacing,
                                      float aimRadius)
        {
            count = Mathf.Max(1, count);
            Vector3 d = line.sqrMagnitude > 1e-6f ? line.normalized : Vector3.forward;
            Vector3 across = Vector3.Cross(d, up).normalized;
            Vector3 centre = target - d * Mathf.Max(0f, standoff);
            float half = 0.5f * (count - 1) * spacing;
            float shrink = half > 1e-3f ? Mathf.Min(1f, Mathf.Max(0f, aimRadius) / half) : 0f;

            var poses = new Pose[count];
            for (int i = 0; i < count; i++)
            {
                Vector3 offset = across * ((i - 0.5f * (count - 1)) * spacing);
                Vector3 seat = centre + offset;
                Vector3 forward = target + offset * shrink - seat;
                poses[i] = new Pose(seat, Quaternion.LookRotation(forward.normalized, up));
            }
            return poses;
        }

        /// <summary>
        /// The same seats turned to face through <paramref name="first"/>: each aimed at its own point inside the mouth,
        /// <paramref name="aimRadius"/> out from its centre on the seat's side. For a mode whose seats are fixed
        /// geometry the course keeps clear of (Breakwater's pads), where only the facing may change.
        /// </summary>
        public static Pose[] AimThrough(Pose[] seats, RaceGate first, float aimRadius)
        {
            if (seats == null) return null;
            Vector3 axis = first.Axis.sqrMagnitude > 1e-6f ? first.Axis.normalized : Vector3.forward;
            var aimed = new Pose[seats.Length];
            for (int i = 0; i < seats.Length; i++)
            {
                Vector3 seat = seats[i].position;
                Vector3 lateral = seat - first.Position;
                lateral -= axis * Vector3.Dot(lateral, axis);
                Vector3 aimAt = first.Position +
                                (lateral.sqrMagnitude > 1e-6f ? lateral.normalized * Mathf.Max(0f, aimRadius) : Vector3.zero);
                Vector3 forward = aimAt - seat;
                if (forward.sqrMagnitude < 1e-6f) forward = axis;
                forward.Normalize();
                Vector3 up = Mathf.Abs(Vector3.Dot(forward, Vector3.up)) > 0.95f ? -axis : Vector3.up;
                aimed[i] = new Pose(seat, Quaternion.LookRotation(forward, up));
            }
            return aimed;
        }

        /// <summary>The radius of the ring <paramref name="count"/> seats stand on, so neighbours are
        /// <see cref="SeatSpacing"/> apart (0 for one pilot).</summary>
        public static float RingRadius(int count) =>
            count <= 1 ? 0f : SeatSpacing / (2f * Mathf.Sin(Mathf.PI / count));

        /// <summary>
        /// Seat <paramref name="index"/>'s unit direction from the formation's centre, in the plane across the line:
        /// angles measured from <paramref name="right"/> toward <paramref name="up"/>. Two stand side by side, an odd
        /// count puts a point on top, an even count from four up has a flat top and bottom.
        /// </summary>
        static Vector3 SeatOffset(int index, int count, Vector3 right, Vector3 up)
        {
            if (count <= 1) return Vector3.zero;
            float start = count == 2 ? 0f : (count % 2 == 1 ? 0.5f * Mathf.PI : Mathf.PI / count);
            // Clockwise as seen from behind, so slot 0 is the top (odd) or top-right (even) and slots run like a clock.
            float theta = start - 2f * Mathf.PI * index / count;
            return right * Mathf.Cos(theta) + up * Mathf.Sin(theta);
        }

        /// <summary><paramref name="from"/> turned toward <paramref name="toward"/> by at most
        /// <paramref name="maxDegrees"/>; <paramref name="from"/> itself when the two are parallel or opposed.</summary>
        public static Vector3 LeanToward(Vector3 from, Vector3 toward, float maxDegrees)
        {
            if (toward.sqrMagnitude < 1e-6f) return from;
            Vector3 t = toward.normalized;
            float angle = Vector3.Angle(from, t);
            if (angle < 1e-3f) return t;
            if (angle > 179f) return from;
            return Vector3.Slerp(from, t, Mathf.Min(1f, maxDegrees / angle)).normalized;
        }

        static void Basis(Vector3 d, Vector3 outward, out Vector3 right, out Vector3 up)
        {
            Vector3 reference = Vector3.up;
            if (Mathf.Abs(Vector3.Dot(d, reference)) > 0.95f)
            {
                reference = outward - d * Vector3.Dot(outward, d);
                if (reference.sqrMagnitude < 1e-6f)
                    reference = Mathf.Abs(Vector3.Dot(d, Vector3.forward)) > 0.95f ? Vector3.right : Vector3.forward;
            }
            right = Vector3.Cross(reference, d).normalized;
            up = Vector3.Cross(d, right).normalized;
        }

        /// <summary>How far the worst seat stands past a bound (the membrane side, the nucleus, another switch), units,
        /// with a seat that would meet the first switch more than <see cref="MaxMeetDegrees"/> off its axis counted as
        /// past one; 0 or less when every seat fits.</summary>
        static float Overreach(Pose[] seats, IReadOnlyList<RaceGate> course, Vector3 cellCentre, float nucleusRadius,
                               float outer)
        {
            float worst = 0f;
            Vector3 axis = course[0].Axis.sqrMagnitude > 1e-6f ? course[0].Axis.normalized : Vector3.forward;
            for (int i = 0; i < seats.Length; i++)
            {
                Vector3 p = seats[i].position;
                float meet = Vector3.Angle(seats[i].rotation * Vector3.forward, axis);
                if (meet > MaxMeetDegrees) worst = Mathf.Max(worst, 1000f + meet);
                float r = (p - cellCentre).magnitude;
                if (outer > 0f) worst = Mathf.Max(worst, r - (outer + OuterMargin));
                if (nucleusRadius > 0f) worst = Mathf.Max(worst, nucleusRadius + SwitchClearance - r);
                for (int k = 1; k < course.Count; k++)
                    worst = Mathf.Max(worst, course[k].Radius + SwitchClearance - (p - course[k].Position).magnitude);
            }
            return worst;
        }
    }
}
