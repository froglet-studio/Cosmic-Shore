using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Switchback course contract. Every gate is randomly placed and randomly oriented, and
    /// the whole design rests on four things being true anyway - the course fits the cell, no
    /// corner is sharper than a Dolphin can fly, no gate stands edge-on to the line you arrive
    /// on, and no two mouths are close enough to be confused. Those are asserted here across a
    /// 400-seed sweep of every shipped intensity rather than eyeballed in the editor, because a
    /// generated course is exactly the kind of thing that is fine on the seed you looked at.
    /// </summary>
    public class SwitchbackCourseTests
    {
        // The Skim Race cell, measured: Nucleus.prefab at scale 400 is 391.9u, and
        // CapsuleMembrane authors radius 1200. The controller derives the same shell.
        const float Inner = 480f;
        const float Outer = 1080f;
        const int Gates = 26;   // EndConditionOverridesSO.DefaultSwitchbackGateTarget (20 until 2026-10-26)
        const int Seeds = 400;

        // Dolphin at BOOST: 347 u/s over a speed-independent 110 deg/s. The state in which a
        // racer is least able to correct, so the one a course has to be flyable in.
        const float BoostTurnRadius = 180.7f;

        static SwitchbackCourseSettings Settings(int intensity)
        {
            var s = SwitchbackCourseSettings.ForIntensity(intensity);
            s.GateCount = Gates;
            s.InnerRadius = Inner;
            s.OuterRadius = Outer;
            s.FirstGateDirection = Vector3.up;
            s.FirstGateDistance = 620f;
            return s;
        }

        static List<RaceGate> Course(int intensity, int seed) =>
            SwitchbackCourse.Generate(seed, Settings(intensity));

        // ── The walk always terminates ───────────────────────────────────

        [Test]
        public void EverySeedProducesAFullCourse([Values(1, 2, 3, 4)] int intensity)
        {
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var course = Course(intensity, seed);
                Assert.IsNotNull(course, $"intensity {intensity} seed {seed} produced no course.");
                Assert.AreEqual(Gates, course.Count,
                    $"intensity {intensity} seed {seed} produced {course.Count} gates.");
            }
        }

        // ── It fits the cell ─────────────────────────────────────────────

        [Test]
        public void EveryGateSitsInsideTheCourseShell([Values(1, 2, 3, 4)] int intensity)
        {
            for (int seed = 1; seed <= Seeds; seed++)
                foreach (var gate in Course(intensity, seed))
                {
                    float r = gate.Position.magnitude;
                    Assert.GreaterOrEqual(r, Inner - 0.01f,
                        $"intensity {intensity} seed {seed}: a gate at {r:F1} is inside the nucleus.");
                    Assert.LessOrEqual(r, Outer + 0.01f,
                        $"intensity {intensity} seed {seed}: a gate at {r:F1} is outside the membrane.");
                }
        }

        [Test]
        public void GateOneSitsOnTheSpawnFormationPole([Values(1, 2, 3, 4)] int intensity)
        {
            // The fairness rule: pilots spawn on an EQUATORIAL ring, so a first gate on that
            // ring's axis is exactly equidistant from all of them. Anywhere else and whoever
            // spawned nearest starts the race ahead.
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var first = Course(intensity, seed)[0].Position;
                Assert.AreEqual(0f, first.x, 0.01f, $"seed {seed}: gate 1 is off the pole in x.");
                Assert.AreEqual(0f, first.z, 0.01f, $"seed {seed}: gate 1 is off the pole in z.");
                Assert.Greater(first.y, 0f, $"seed {seed}: gate 1 is on the wrong pole.");
            }
        }

        // ── It is flyable ────────────────────────────────────────────────

        [Test]
        public void NoCornerExceedsTheTurnCap([Values(1, 2, 3, 4)] int intensity)
        {
            // An ordinary corner stays under the cap; a hairpin (every Nth corner from I2) turns inside its own band.
            var s = Settings(intensity);
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 1; i < c.Count - 1; i++)
                {
                    Vector3 inbound = (c[i].Position - c[i - 1].Position).normalized;
                    Vector3 outbound = (c[i + 1].Position - c[i].Position).normalized;
                    float turn = SwitchbackCourse.Angle(inbound, outbound);
                    if (SwitchbackCourse.IsHairpinCorner(i, s))
                    {
                        Assert.That(turn, Is.InRange(s.HairpinMinDegrees - 0.05f, s.HairpinMaxDegrees + 0.05f),
                            $"intensity {intensity} seed {seed} gate {i}: a {turn:F1} deg hairpin is outside its band.");
                        continue;
                    }
                    Assert.LessOrEqual(turn, s.MaxTurnDegrees + 0.05f,
                        $"intensity {intensity} seed {seed} gate {i}: {turn:F1} deg corner exceeds the {s.MaxTurnDegrees} cap.");
                }
            }
        }

        [Test]
        public void HairpinsStartAtIntensityTwo([Values(1, 2, 3, 4)] int intensity)
        {
            // I1 teaches flying through gates; from I2 every second corner is a hairpin only a drift makes (I3 too since 2026-12-27, elemental loop step 2).
            var s = Settings(intensity);
            int hairpins = 0;
            for (int i = 1; i < Gates - 1; i++)
                if (SwitchbackCourse.IsHairpinCorner(i, s)) hairpins++;
            if (intensity == 1) Assert.AreEqual(0, hairpins, "intensity 1 has a hairpin.");
            else Assert.GreaterOrEqual(hairpins, 5, $"intensity {intensity} has only {hairpins} hairpins.");
        }

        [Test]
        public void AHairpinGateFacesTheLegYouArriveOn([Values(2, 3, 4)] int intensity)
        {
            // Thread it straight, then carve: facing the corner's bisector would stand it 45-75 deg off the arrival.
            var s = Settings(intensity);
            for (int seed = 1; seed <= 50; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 1; i < c.Count - 1; i++)
                {
                    if (!SwitchbackCourse.IsHairpinCorner(i, s)) continue;
                    Vector3 arrive = (c[i].Position - c[i - 1].Position).normalized;
                    float present = SwitchbackCourse.Angle(arrive, c[i].Axis);
                    if (present > 90f) present = 180f - present;
                    Assert.LessOrEqual(present, s.AxisJitterDegrees + 0.05f,
                        $"intensity {intensity} seed {seed} hairpin gate {i} presents {present:F1} deg off the arrival.");
                }
            }
        }

        [Test]
        public void TheRingAfterAHairpinFacesTheSling([Values(2, 3, 4)] int intensity)
        {
            var s = Settings(intensity);
            for (int seed = 1; seed <= 50; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 2; i < c.Count; i++)
                {
                    if (!SwitchbackCourse.IsHairpinCorner(i - 1, s)) continue;
                    float present = SwitchbackCourse.Angle((c[i].Position - c[i - 1].Position).normalized, c[i].Axis);
                    Assert.LessOrEqual(present, SwitchbackCourseSettings.SlingJitterDegrees + 0.05f,
                        $"intensity {intensity} seed {seed} gate {i} presents {present:F1} deg off the sling.");
                }
            }
        }

        [Test]
        public void FacingTheSlingMovesNoGateAndTurnsNoOtherRing([Values(1, 2, 3, 4)] int intensity)
        {
            var s = Settings(intensity);
            var off = s;
            off.SlingRingFacesArrival = false;
            for (int seed = 1; seed <= 50; seed++)
            {
                var a = SwitchbackCourse.Generate(seed, s);
                var b = SwitchbackCourse.Generate(seed, off);
                Assert.AreEqual(b.Count, a.Count);
                for (int i = 0; i < a.Count; i++)
                {
                    Assert.AreEqual(b[i].Position, a[i].Position, $"seed {seed} gate {i} moved.");
                    if (!SwitchbackCourse.IsHairpinCorner(i - 1, s))
                        Assert.AreEqual(b[i].Axis, a[i].Axis, $"seed {seed} gate {i} turned.");
                }
            }
        }

        [Test]
        public void TeamCrystalsStandOnTheSlingLine([Values(3, 4)] int intensity)
        {
            const int perTeam = 4;
            var s = Settings(intensity);
            for (int seed = 1; seed <= 20; seed++)
            {
                var c = Course(intensity, seed);
                var layout = SwitchbackBlastRun.Layout(c, intensity);
                var all = new List<Vector3>();
                foreach (var team in new[] { Domains.Jade, Domains.Ruby, Domains.Gold })
                    Assert.IsTrue(SwitchbackSling.CrystalPoints(c, s, layout.Stations, team, perTeam, all));
                Assert.AreEqual(3 * perTeam, all.Count);

                for (int k = 0; k < all.Count; k++)
                {
                    float off = float.MaxValue;
                    for (int g = 1; g < c.Count - 1; g++)
                        if (SwitchbackCourse.IsHairpinCorner(g, s))
                            off = Mathf.Min(off, SwitchbackFeatures.DistanceToSegment(all[k], c[g].Position,
                                SwitchbackSling.TargetAfter(c, layout.Stations, g)));
                    Assert.Less(off, 0.1f, $"intensity {intensity} seed {seed}: crystal {k} is {off:F1} u off every sling line.");
                    for (int j = 0; j < k; j++)
                        Assert.Greater((all[k] - all[j]).magnitude, 10f,
                            $"intensity {intensity} seed {seed}: crystals {j} and {k} stand together.");
                }
            }
        }

        [Test]
        public void NoGateStandsEdgeOnToTheLineYouArriveOn([Values(1, 2, 3, 4)] int intensity)
        {
            // A gate whose axis is perpendicular to the flight line is a slot, not a gate. The
            // jitter budget is what makes this hold: a corner spends half its turn on the
            // presentation, and the jitter can only spend what is left.
            float cap = SwitchbackCourseSettings.ForIntensity(intensity).MaxPresentDegrees;
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 1; i < c.Count; i++)
                {
                    Vector3 arrive = (c[i].Position - c[i - 1].Position).normalized;
                    float present = SwitchbackCourse.Angle(arrive, c[i].Axis);
                    if (present > 90f) present = 180f - present;     // a ring is threadable both ways
                    Assert.LessOrEqual(present, cap + 0.05f,
                        $"intensity {intensity} seed {seed} gate {i}: presents {present:F1} deg off the arriving line.");
                }
            }
        }

        [Test]
        public void EveryCornerClearsTheDolphinsTurningCircleAtBoost([Values(1, 2, 3, 4)] int intensity)
        {
            // Dubins: pure pursuit cannot reach a target inside a circle of radius R tangent to
            // its velocity, so a leg shorter than 2R*sin(turn) is a corner nobody can make -
            // human or AI - and no amount of turning harder fixes it.
            // A hairpin is not flown on the turning circle: it is a DRIFT corner (thread the gate, carve after it),
            // which is the verb intensities 2-4 teach. Every ordinary corner still clears the boosted circle.
            var s = Settings(intensity);
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 1; i < c.Count - 1; i++)
                {
                    if (SwitchbackCourse.IsHairpinCorner(i, s)) continue;
                    Vector3 inbound = (c[i].Position - c[i - 1].Position).normalized;
                    Vector3 outbound = (c[i + 1].Position - c[i].Position).normalized;
                    float turn = SwitchbackCourse.Angle(inbound, outbound) * Mathf.Deg2Rad;
                    float leg = (c[i + 1].Position - c[i].Position).magnitude;
                    float needed = 2f * BoostTurnRadius * Mathf.Sin(turn);
                    Assert.Greater(leg, needed,
                        $"intensity {intensity} seed {seed} gate {i}: leg {leg:F0} is inside the " +
                        $"boosted turning circle ({needed:F0} needed).");
                }
            }
        }

        // ── The gates cannot be confused ─────────────────────────────────

        [Test]
        public void NoTwoMouthsComeWithinARingDiameter([Values(1, 2, 3, 4)] int intensity)
        {
            float ring = SwitchbackCourseSettings.ForIntensity(intensity).RingRadius;
            float floor = 2f * ring;
            for (int seed = 1; seed <= Seeds; seed++)
            {
                var c = Course(intensity, seed);
                for (int i = 0; i < c.Count; i++)
                    for (int j = i + 1; j < c.Count; j++)
                    {
                        float d = (c[i].Position - c[j].Position).magnitude;
                        Assert.Greater(d, floor,
                            $"intensity {intensity} seed {seed}: gates {i} and {j} are {d:F0} apart, " +
                            $"closer than the {floor:F0} their mouths span.");
                    }
            }
        }

        // ── It is reproducible ───────────────────────────────────────────

        [Test]
        public void TheSameSeedAlwaysProducesTheSameCourse()
        {
            var a = Course(3, 987654);
            var b = Course(3, 987654);
            Assert.AreEqual(a.Count, b.Count);
            for (int i = 0; i < a.Count; i++)
            {
                Assert.AreEqual(a[i].Position, b[i].Position, $"gate {i} position drifted between runs.");
                Assert.AreEqual(a[i].Axis, b[i].Axis, $"gate {i} axis drifted between runs.");
            }
        }

        [Test]
        public void DifferentSeedsProduceDifferentCourses()
        {
            var a = Course(3, 11);
            var b = Course(3, 12);
            Assert.AreNotEqual(a[1].Position, b[1].Position, "two seeds produced the same course.");
        }

        // ── The shipped ladder is a ladder ───────────────────────────────

        [Test]
        public void IntensityTightensTheCourseMonotonically()
        {
            // Intensity is the COURSE, not the arena: mouths narrow, corners sharpen, gates
            // twist further off the line. If any of these ever stops moving in one direction,
            // the ladder has stopped meaning anything. Leg length is NOT monotone on purpose
            // (2026-10-26): intensity 3's legs are the longest, the straights a banked charge is spent down.
            for (int i = 1; i < 4; i++)
            {
                var lo = SwitchbackCourseSettings.ForIntensity(i);
                var hi = SwitchbackCourseSettings.ForIntensity(i + 1);
                Assert.Less(hi.RingRadius, lo.RingRadius, $"ring radius did not tighten from {i} to {i + 1}.");
                Assert.Greater(hi.MaxTurnDegrees, lo.MaxTurnDegrees, $"corners did not sharpen from {i} to {i + 1}.");
                Assert.Greater(hi.AxisJitterDegrees, lo.AxisJitterDegrees, $"gates did not twist further from {i} to {i + 1}.");
            }
        }

        [Test]
        public void EveryLegClearsTheAiApproachRun()
        {
            // AIPilot breaks off and re-attacks when it cannot turn onto its objective, and its
            // escape leg is sized off the approach run. A leg shorter than the run at cruise
            // (68 u/s x 2.5s = 170u, floored by the 2R-c reachability distance of ~360u at boost)
            // would have an AI peeling away between consecutive gates for the whole race.
            const float AiApproachRunFloor = 360f;
            for (int i = 1; i <= 4; i++)
                Assert.GreaterOrEqual(SwitchbackCourseSettings.ForIntensity(i).MinStep, AiApproachRunFloor,
                    $"intensity {i}'s shortest leg is inside the AI's approach run.");
        }
        // ── The mouth ladder ─────────────────────────────────────────────

        /// <summary>
        /// The tightest mouth leaves room to come through it in a DRIFT (2026-10-26): the old intensity 4 was 1.5
        /// ship radii, which only precision could thread, so the ladder ended in precision instead of mastery of the
        /// Dolphin's verbs. Still tight - under ten ship radii - so intensity 4 stays the hardest.
        /// </summary>
        [Test]
        public void TightestMouthLeavesRoomToDrift()
        {
            float r4 = SwitchbackCourseSettings.ForIntensity(4).RingRadius;
            float hull = SwitchbackCourseSettings.DolphinHullRadius;

            Assert.GreaterOrEqual(r4, hull * 5f, $"intensity 4's mouth is {r4 / hull:F2} ship radii: no room to drift.");
            Assert.Less(r4, hull * 10f, $"intensity 4's mouth is {r4 / hull:F2} ship radii: no longer tight.");
        }

        [Test]
        public void WidestMouthIsUnchanged()
        {
            // Play-tested and explicitly kept - only the tightening below it was asked for.
            Assert.AreEqual(72f, SwitchbackCourseSettings.ForIntensity(1).RingRadius, 0.001f);
        }

        [Test]
        public void MouthLadderHasNoCliff()
        {
            // Each level at least 60% of the last: the old geometric ladder dropped I1 -> I2 from 72 to 28 (39%),
            // a cliff on the very level that now teaches the drift.
            for (int i = 1; i < 4; i++)
            {
                float lo = SwitchbackCourseSettings.ForIntensity(i).RingRadius;
                float hi = SwitchbackCourseSettings.ForIntensity(i + 1).RingRadius;
                Assert.GreaterOrEqual(hi / lo, 0.6f, $"the mouth drops from {lo} to {hi} between {i} and {i + 1}.");
            }
        }

        [Test]
        public void EveryMouthStillClearsTheShip([Values(1, 2, 3, 4)] int intensity)
        {
            Assert.Greater(SwitchbackCourseSettings.ForIntensity(intensity).RingRadius,
                           SwitchbackCourseSettings.DolphinHullRadius,
                           $"intensity {intensity} cannot be flown through.");
        }

    }
}
