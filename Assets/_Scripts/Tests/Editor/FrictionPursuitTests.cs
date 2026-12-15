using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Friction hunters' plan (<see cref="FrictionPursuit"/>, FRICTION_HUNTER_AI.md): a chase leads its prey and
    /// runs on past, a miss is followed by a run-out, and the pack spreads and flanks instead of following in a line.
    /// </summary>
    public class FrictionPursuitTests
    {
        const FrictionPursuit.Leg Chase = FrictionPursuit.Leg.Chase;
        const FrictionPursuit.Leg Extend = FrictionPursuit.Leg.Extend;

        [Test]
        public void AChase_GoesOn_UntilItPassesItsPrey_OrRunsOutOfTime()
        {
            Assert.AreEqual(Chase, FrictionPursuit.Next(Chase, true, false, false, false));
            Assert.AreEqual(Extend, FrictionPursuit.Next(Chase, true, true, false, false));
            Assert.AreEqual(Extend, FrictionPursuit.Next(Chase, true, false, false, true));
        }

        [Test]
        public void WithNoPrey_TheHunterStaysOnChase_AndALoneRunOutEnds()
        {
            Assert.AreEqual(Chase, FrictionPursuit.Next(Chase, false, true, false, true));
            Assert.AreEqual(Chase, FrictionPursuit.Next(Extend, false, false, false, false));
        }

        [Test]
        public void ARunOut_GoesOn_UntilItArrivesOrTimesOut_ThenChasesAgain()
        {
            Assert.AreEqual(Extend, FrictionPursuit.Next(Extend, true, false, false, false));
            Assert.AreEqual(Chase, FrictionPursuit.Next(Extend, true, false, true, false));
            Assert.AreEqual(Chase, FrictionPursuit.Next(Extend, true, false, false, true));
        }

        [Test]
        public void AHunter_IgnoresTheLaunchPanelsPlacement_AndStaysBlue()
        {
            // The launch panel places one AI per seat over the humans, on the human's own domain when the match has one.
            var placements = new[] { Domains.Jade, Domains.Jade };
            Assert.AreEqual(Domains.Jade, ServerPlayerVesselInitializerWithAI.PlacedAIDomain(true, placements, 0),
                "a mode that honours placements seats the AI where the host put it");
            Assert.AreEqual(Domains.Blue, ServerPlayerVesselInitializerWithAI.PlacedAIDomain(false, placements, 0),
                "Friction reads none, so its ResolveAIDomain (Blue) seats every hunter");
            Assert.AreEqual(Domains.Blue, ServerPlayerVesselInitializerWithAI.PlacedAIDomain(true, placements, 2),
                "a seat past the placements has none");
            Assert.AreEqual(Domains.Blue, ServerPlayerVesselInitializerWithAI.PlacedAIDomain(true, null, 0));
        }

        [Test]
        public void ThePackHuntsPeople_AndTurnsOnRacersOnlyWhenNoPersonIsLeft()
        {
            Assert.IsTrue(FrictionPursuit.InPreyPool(true, true, false), "a person is always prey");
            Assert.IsFalse(FrictionPursuit.InPreyPool(false, true, false),
                "an AI racer is not, while a person is alive: it pulled most of the pack off the player");
            Assert.IsTrue(FrictionPursuit.InPreyPool(false, false, false), "with no person left, racers are hunted");
            Assert.IsTrue(FrictionPursuit.InPreyPool(false, true, true), "chaseRacers puts them back in the pool");
        }

        [Test]
        public void AFarChase_IsNotAMiss_AClosePassThatRanOutOfTimeIs()
        {
            Assert.IsFalse(FrictionPursuit.MissedChase(true, 900f, 400f), "900 u out: not there yet, the chase goes on");
            Assert.IsTrue(FrictionPursuit.MissedChase(true, 200f, 400f), "200 u out with the clock spent: a miss");
            Assert.IsFalse(FrictionPursuit.MissedChase(false, 200f, 400f), "the clock has not run out");
        }

        [Test]
        public void ARunOut_FollowsThePrey_NotBackToTheWorldOrigin()
        {
            // A hunter 100 u past a Squirrel at z = 3000 runs on to z = 3280, not back to a ball round the origin
            // (the old clamp put it 1000 u from the origin, 2000 u behind its prey).
            var prey = new Vector3(0, 0, 3000);
            var self = new Vector3(0, 0, 3100);
            var end = FrictionPursuit.RunOutPoint(self, Vector3.forward, 180f, prey, 1000f);
            Assert.AreEqual(3280f, end.z, 1e-2f);

            var farOrigin = RiposteDuel.ExtendPoint(self, Vector3.forward, 180f, Vector3.zero, 1000f);
            Assert.AreEqual(1000f, farOrigin.z, 1e-2f, "the origin ball it replaces dragged the hunter back");

            // A hunter lost far from its prey (the point 3180 u out) is pulled onto the ball round the PREY: 1000 u from it.
            var lost = FrictionPursuit.RunOutPoint(Vector3.zero, Vector3.back, 180f, prey, 1000f);
            Assert.AreEqual(1000f, (lost - prey).magnitude, 1e-2f);
        }

        [Test]
        public void Passed_NeedsThePreyBehindTheNose_InsideTheRadius()
        {
            var self = Vector3.zero;
            var fwd = Vector3.forward;
            Assert.IsTrue(FrictionPursuit.Passed(self, fwd, new Vector3(0, 0, -50), 90f));
            Assert.IsFalse(FrictionPursuit.Passed(self, fwd, new Vector3(0, 0, 50), 90f), "ahead is not passed");
            Assert.IsFalse(FrictionPursuit.Passed(self, fwd, new Vector3(0, 0, -500), 90f), "far behind is a lost prey, not a pass");
        }

        [Test]
        public void Intercept_AimsAheadOfAMovingPrey_AndAtAStillOne()
        {
            var self = Vector3.zero;
            var prey = new Vector3(0, 0, 300);
            var still = FrictionPursuit.InterceptPoint(self, 100f, prey, Vector3.zero, 2f, 90f);
            Assert.AreEqual(prey, still);

            var moving = FrictionPursuit.InterceptPoint(self, 100f, prey, new Vector3(60, 0, 0), 2f, 90f);
            Assert.Greater(moving.x, 60f, "it leads a prey crossing its line");
            Assert.AreEqual(prey.z, moving.z, 1e-3f);
        }

        [Test]
        public void Intercept_LeadIsCapped_AndASlowHunterIsJudgedAtTheMinimumSpeed()
        {
            var self = Vector3.zero;
            var prey = new Vector3(0, 0, 3000);
            var vel = new Vector3(60, 0, 0);
            var capped = FrictionPursuit.InterceptPoint(self, 100f, prey, vel, 0.5f, 90f);
            Assert.AreEqual(30f, capped.x, 1e-2f, "0.5 s of lead at 60 u/s");

            // Winding up from rest: judged at 90 u/s, not 1 u/s, so the lead is the distance over 90 (about 1.2 s,
            // 72 u at 60 u/s), not the 10 s cap (600 u).
            var rest = FrictionPursuit.InterceptPoint(self, 0f, new Vector3(0, 0, 90), vel, 10f, 90f);
            Assert.Less(rest.x, 80f);
        }

        [Test]
        public void Intercept_AFlankerLeadsFurtherThanATrailer()
        {
            var self = Vector3.zero;
            var prey = new Vector3(0, 0, 200);
            var vel = new Vector3(60, 0, 0);
            var trailer = FrictionPursuit.InterceptPoint(self, 100f, prey, vel, 2f, 90f, FrictionPursuit.LeadScale(0, 0.5f));
            var flanker = FrictionPursuit.InterceptPoint(self, 100f, prey, vel, 2f, 90f, FrictionPursuit.LeadScale(2, 0.5f));
            Assert.Greater(flanker.x, trailer.x);
        }

        [Test]
        public void ThroughPoint_RunsOnPastTheAim_InTheSameDirection()
        {
            var p = FrictionPursuit.ThroughPoint(Vector3.zero, new Vector3(0, 0, 100), 150f);
            Assert.AreEqual(250f, p.z, 1e-3f);
            Assert.AreEqual(0f, p.x, 1e-3f);
            Assert.AreEqual(new Vector3(5, 0, 0), FrictionPursuit.ThroughPoint(new Vector3(5, 0, 0), new Vector3(5, 0, 0), 150f),
                "an aim on top of the hunter has no direction to run on in");
        }

        [Test]
        public void Flank_TheTrailerHasNone_ThenSidesAlternate_AndWidenEveryOtherSlot()
        {
            var course = Vector3.forward;
            Assert.AreEqual(Vector3.zero, FrictionPursuit.FlankOffset(course, 0, 45f));
            var s1 = FrictionPursuit.FlankOffset(course, 1, 45f);
            var s2 = FrictionPursuit.FlankOffset(course, 2, 45f);
            var s3 = FrictionPursuit.FlankOffset(course, 3, 45f);
            Assert.AreEqual(45f, s1.magnitude, 1e-3f);
            Assert.Less(Vector3.Dot(s1, s2), 0f, "the second flanker takes the other side");
            Assert.AreEqual(45f, s2.magnitude, 1e-3f);
            Assert.AreEqual(90f, s3.magnitude, 1e-3f);
            Assert.AreEqual(0f, Vector3.Dot(s1, course), 1e-3f, "sideways, never along the course");
            Assert.AreEqual(Vector3.zero, FrictionPursuit.FlankOffset(Vector3.zero, 1, 45f), "a still prey has no side");
        }

        [Test]
        public void PreyCost_NearAndAheadIsCheap_RecoveringAndCrowdedCostMore()
        {
            float near = FrictionPursuit.PreyCost(100f, 0f, false, 0, 3f, 0.6f);
            float far = FrictionPursuit.PreyCost(400f, 0f, false, 0, 3f, 0.6f);
            float behind = FrictionPursuit.PreyCost(100f, 180f, false, 0, 3f, 0.6f);
            Assert.Less(near, far);
            Assert.Less(near, behind);

            float recovering = FrictionPursuit.PreyCost(100f, 0f, true, 0, 3f, 0.6f);
            Assert.AreEqual(near * 3f, recovering, 1e-3f);

            float crowded = FrictionPursuit.PreyCost(100f, 0f, false, 2, 3f, 0.6f);
            Assert.AreEqual(near * 2.2f, crowded, 1e-3f);
        }

        [Test]
        public void ThePackSpreads_AHunterTakesTheFartherPreyWhenTheNearOneIsCrowdedOrJustCaught()
        {
            float nearCrowded = FrictionPursuit.PreyCost(100f, 0f, false, 2, 3f, 0.6f);   // 220
            float farFree = FrictionPursuit.PreyCost(180f, 0f, false, 0, 3f, 0.6f);       // 180
            Assert.Less(farFree, nearCrowded);

            float nearJustCaught = FrictionPursuit.PreyCost(100f, 0f, true, 0, 3f, 0.6f); // 300
            Assert.Less(farFree, nearJustCaught);
        }

        [Test]
        public void Rung_IsOneBased_AndClampedToTheTable()
        {
            var table = new[] { 1f, 2f, 3f, 4f };
            Assert.AreEqual(1f, FrictionPursuit.Rung(table, 1));
            Assert.AreEqual(4f, FrictionPursuit.Rung(table, 4));
            Assert.AreEqual(4f, FrictionPursuit.Rung(table, 9));
            Assert.AreEqual(1f, FrictionPursuit.Rung(table, 0));
            Assert.AreEqual(0f, FrictionPursuit.Rung(null, 2));
        }

        [Test]
        public void TheDefaultTuning_KeepsEveryHunterFasterThanACruisingSquirrel()
        {
            // The measured failure: skill 0 held a 50 u/s Rhino at 30 u/s. Every rung must ask for more than the
            // platform's skill-0 throttle (0.6), and the tables must cover I1-I4.
            var t = new FrictionHunterTuning();
            foreach (var table in new[] { t.throttleFloor, t.maxLeadSeconds, t.overshoot, t.runOutDistance, t.missRadius })
                Assert.AreEqual(4, table.Length);
            for (int rung = 1; rung <= 4; rung++)
                Assert.Greater(FrictionPursuit.Rung(t.throttleFloor, rung), 0.6f);
        }
    }
}
