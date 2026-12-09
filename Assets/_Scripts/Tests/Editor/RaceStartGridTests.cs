#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <b>Every Time game starts every pilot pointed through the first switch, at every player count</b> (Garrett,
    /// 2026-12-08), with the second switch beyond it. <see cref="RaceStartGrid"/> is the rule; these hold it for every
    /// gate race whose course is pure geometry, over intensities, seeds, nucleus sizes and counts 1 to 9.
    ///
    /// <para>Before it, fifteen of these games stood pilots on the cell's equator facing its centre: measured, 60 to 90
    /// degrees off the first switch and flying past it, at every count. The four line-abreast starts (Breach, Decoy Run,
    /// Perch Run, Slip Line) are held in their own course tests, Breakwater's pads below.</para>
    /// </summary>
    public class RaceStartGridTests
    {
        /// <summary>Gate races that start on the platform's line (<see cref="GateRaceController.TryBuildSpawnPoses"/>).
        /// Not here: Skein and Regatta (their course is their arena's), Thornline (its seats face the start thorn they
        /// sling from), Breakwater (its pads, below) and the four fixed starts (their own tests).</summary>
        static readonly GameModes[] PlatformStarts =
        {
            GameModes.Switchback, GameModes.Headlong, GameModes.Redline, GameModes.Waystation, GameModes.Spearline,
            GameModes.ThresherTime, GameModes.GrizzlyTime, GameModes.ScarabRally, GameModes.SerpentTime,
            GameModes.LanternRun, GameModes.WrasseRun, GameModes.Warpline, GameModes.Slingshot, GameModes.BurrowRun,
            GameModes.BrittleStarTime,
        };

        static readonly float[] Nuclei = { 0f, 250f };
        const int Seeds = 6;
        const int MaxPilots = 9;

        /// <summary>The membrane: the course shell's outer edge is 0.9 of it (<see cref="RaceCourseSource.DefaultOuterRadius"/>).</summary>
        static float Membrane(float outer) => outer / 0.9f;

        /// <summary>Flying straight on from <paramref name="seat"/>, the hull crosses the ring's plane forward through
        /// its mouth: the start threads the switch with no turn at all.</summary>
        public static bool FliesThrough(Pose seat, Vector3 ring, Vector3 axis, float radius)
        {
            Vector3 f = seat.rotation * Vector3.forward;
            Vector3 a = axis.normalized;
            float along = Vector3.Dot(f, a);
            if (along <= 1e-3f) return false;
            float t = Vector3.Dot(ring - seat.position, a) / along;
            if (t <= 0f) return false;
            return (seat.position + f * t - ring).magnitude < radius;
        }

        static IEnumerable<(GameModes mode, int intensity, int seed, float nucleus, RaceCourseSource source,
                            RaceCourseRequest request, List<RaceGate> course)> Courses(GameModes mode)
        {
            var source = RaceCourseSource.For(mode);
            Assert.IsNotNull(source, $"{mode}: no course source");
            foreach (float nucleus in Nuclei)
                for (int intensity = 1; intensity <= 4; intensity++)
                    for (int seed = 1; seed <= Seeds; seed++)
                    {
                        source.ResolveShell(nucleus, out float inner, out float outer);
                        var request = new RaceCourseRequest(seed * 7717 + 3, intensity, source.AuthoredGateTarget(intensity),
                                                            inner, outer, null);
                        var course = source.Build(request, out _);
                        if (course == null || course.Count < 2) continue;
                        yield return (mode, intensity, seed, nucleus, source, request, course);
                    }
        }

        [Test]
        public void Every_seat_flies_straight_through_the_first_switch([ValueSource(nameof(PlatformStarts))] GameModes mode)
        {
            int checkedCourses = 0;
            foreach (var c in Courses(mode))
            {
                checkedCourses++;
                for (int count = 1; count <= MaxPilots; count++)
                {
                    var seats = RaceStartGrid.ForCourse(count, c.course, Vector3.zero, c.source.StartLineStandoff, c.nucleus,
                                                        c.request.Outer);
                    Assert.AreEqual(count, seats.Length);
                    for (int k = 0; k < count; k++)
                        Assert.IsTrue(FliesThrough(seats[k], c.course[0].Position, c.course[0].Axis, c.course[0].Radius),
                            $"{mode} I{c.intensity} seed {c.seed} nucleus {c.nucleus}: {count} pilots, seat {k} misses the first switch");
                }
            }
            Assert.Greater(checkedCourses, 0, $"{mode}: no course built");
        }

        [Test]
        public void Every_seat_is_the_same_distance_from_the_first_switch_inside_the_arena(
            [ValueSource(nameof(PlatformStarts))] GameModes mode)
        {
            foreach (var c in Courses(mode))
                for (int count = 1; count <= MaxPilots; count++)
                {
                    var seats = RaceStartGrid.ForCourse(count, c.course, Vector3.zero, c.source.StartLineStandoff, c.nucleus,
                                                        c.request.Outer);
                    float d0 = (seats[0].position - c.course[0].Position).magnitude;
                    for (int k = 0; k < count; k++)
                    {
                        Vector3 p = seats[k].position;
                        string at = $"{mode} I{c.intensity} seed {c.seed} nucleus {c.nucleus}: {count} pilots, seat {k}";
                        Assert.AreEqual(d0, (p - c.course[0].Position).magnitude, 0.05f, $"{at} is nearer the first switch");
                        Assert.Less(p.magnitude, Membrane(c.request.Outer), $"{at} is outside the membrane");
                        Assert.Greater(p.magnitude, c.nucleus, $"{at} is inside the nucleus");
                        for (int j = 0; j < k; j++)
                            Assert.GreaterOrEqual((seats[j].position - p).magnitude, RaceStartGrid.SeatSpacing - 0.05f,
                                $"{at} crowds seat {j}");
                    }
                }
        }

        /// <summary>One pilot looks down the line: the first switch dead ahead and the second in front of it, never
        /// behind.</summary>
        [Test]
        public void A_lone_pilot_sees_both_switches_ahead([ValueSource(nameof(PlatformStarts))] GameModes mode)
        {
            foreach (var c in Courses(mode))
            {
                var seat = RaceStartGrid.ForCourse(1, c.course, Vector3.zero, c.source.StartLineStandoff, c.nucleus,
                                                   c.request.Outer)[0];
                Vector3 f = seat.rotation * Vector3.forward;
                string at = $"{mode} I{c.intensity} seed {c.seed} nucleus {c.nucleus}";
                Assert.Less(Vector3.Angle(f, c.course[0].Position - seat.position), 0.5f, $"{at}: the first switch is off the nose");
                Assert.Less(Vector3.Angle(f, c.course[1].Position - seat.position), 75f, $"{at}: the second switch is out of sight");
            }
        }

        /// <summary>Breakwater keeps the pads its course is generated clear of, and only turns its pilots: each one now
        /// flies straight through the start gate instead of at the cell's centre.</summary>
        [Test]
        public void Breakwater_pilots_keep_their_pads_and_face_through_the_start_gate()
        {
            foreach (var c in Courses(GameModes.Breakwater))
                for (int count = 1; count <= MaxPilots; count++)
                {
                    var pads = CellSpawnFormation.Build(count, Vector3.zero, BreakwaterCourseSettings.DefaultSpawnRingRadius,
                                                        CellSpawnFormation.Formation.EquatorialRing);
                    var seats = RaceStartGrid.AimThrough(pads, c.course[0], c.course[0].Radius * RaceStartGrid.MouthAimFraction);
                    for (int k = 0; k < count; k++)
                    {
                        string at = $"Breakwater I{c.intensity} seed {c.seed}: {count} pilots, pad {k}";
                        Assert.AreEqual(pads[k].position, seats[k].position, $"{at} moved");
                        Assert.IsTrue(FliesThrough(seats[k], c.course[0].Position, c.course[0].Axis, c.course[0].Radius),
                            $"{at} misses the start gate");
                    }
                }
        }

        /// <summary>The formation by count: one on the line, two side by side, an odd count with a point on top, and
        /// every seat the same distance from the centre of the first switch.</summary>
        [Test]
        public void The_formation_is_level_and_fair_at_every_count()
        {
            Vector3 target = new(0f, 600f, 0f);
            for (int count = 1; count <= MaxPilots; count++)
            {
                var seats = RaceStartGrid.Build(count, target, Vector3.forward, 220f, 20f);
                Vector3 centre = target - Vector3.forward * 220f;
                for (int k = 0; k < count; k++)
                {
                    Assert.AreEqual(220f, Vector3.Dot(target - seats[k].position, Vector3.forward), 0.01f, $"{count}: seat {k} standoff");
                    Assert.AreEqual(RaceStartGrid.RingRadius(count), (seats[k].position - centre).magnitude, 0.01f,
                        $"{count}: seat {k} is off the ring");
                    Assert.Less(Vector3.Angle(seats[k].rotation * Vector3.up, Vector3.up), 20f, $"{count}: seat {k} is not level");
                }
                if (count == 2)
                    Assert.AreEqual(seats[0].position.y, seats[1].position.y, 0.01f, "two pilots are not side by side");
                if (count % 2 == 1 && count > 1)
                    Assert.AreEqual(centre.y + RaceStartGrid.RingRadius(count), seats[0].position.y, 0.01f,
                        $"{count}: seat 0 is not the point on top");
            }
        }
    }
}
#endif
