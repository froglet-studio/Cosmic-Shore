#if UNITY_EDITOR
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Ark Race (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30): the route rotation that gives every Ark every route
    /// once and never two Arks one route, the Ready and the count, the Gullfold stop, the Gullbone window from the first
    /// arrival, speed from the hull, the out line, and the winner. Pure rules, so the headless voyage harness runs them too.
    /// </summary>
    public class VoyageArkRaceTests
    {
        public const string RaceType = "job.race.ark";

        static readonly Domains[] Three = { Domains.Jade, Domains.Ruby, Domains.Gold };

        static VoyageArkRacePlan Plan() => new()
        {
            CountdownSeconds = 5f, StopSeconds = 60f, BankSeconds = 60f, OutLine = 0.25f,
            PaceAtOutLine = 0.85f, PaceAtFull = 1.15f,
        };

        static VoyageArkRace Started(int seed = 7)
        {
            var r = new VoyageArkRace(Plan(), Three, 0, seed);
            r.NeedReady(1);
            r.Ready("you");
            r.Tick(5f);
            Assert.AreEqual(VoyageArkRace.Phase.Racing, r.State);
            return r;
        }

        [Test]
        public void EveryArkSailsEveryRouteOnceAndNoTwoShareALeg([Range(0, 40)] int seed)
        {
            var r = new VoyageArkRace(Plan(), Three, 0, seed);
            for (int ark = 0; ark < 3; ark++)
            {
                var seen = new HashSet<ArkRaceRoute>();
                for (int leg = 0; leg < 3; leg++) seen.Add(r.RouteOf(ark, leg));
                Assert.AreEqual(3, seen.Count, $"ark {ark} sails all three routes (seed {seed})");
            }
            for (int leg = 0; leg < 3; leg++)
            {
                var onLeg = new HashSet<ArkRaceRoute>();
                for (int ark = 0; ark < 3; ark++) onLeg.Add(r.RouteOf(ark, leg));
                Assert.AreEqual(3, onLeg.Count, $"leg {leg} gives each Ark its own route (seed {seed})");
            }
        }

        [Test]
        public void EveryArkSailsLeftStraightAndRightOnceAndNoTwoShareALane([Range(0, 20)] int seed)
        {
            var r = new VoyageArkRace(Plan(), Three, 0, seed);
            for (int ark = 0; ark < 3; ark++)
            {
                var sides = new HashSet<int>();
                for (int leg = 0; leg < 3; leg++) sides.Add(r.SideOf(ark, leg));
                Assert.AreEqual(3, sides.Count, $"ark {ark} sails the left, straight and right way once (seed {seed})");
            }
            for (int leg = 0; leg < 3; leg++)
            {
                var onLeg = new HashSet<int>();
                for (int ark = 0; ark < 3; ark++) onLeg.Add(r.LaneOf(ark, leg));
                Assert.AreEqual(3, onLeg.Count, $"leg {leg} gives each Ark its own lane (seed {seed})");
                var lanes = ArkRaceRoutes.Lanes(ArkRaceRoutes.Sides(seed));
                for (int ark = 0; ark < 3; ark++)
                    Assert.AreEqual(r.RouteOf(ark, leg), lanes[r.LaneOf(ark, leg)], "a lane carries its route every leg");
            }
        }

        [Test]
        public void TheSquadDoesNotAlwaysSailStraightFirst()
        {
            var firstSides = new HashSet<int>();
            for (int seed = 0; seed < 40; seed++) firstSides.Add(new VoyageArkRace(Plan(), Three, 0, seed).SideOf(0, 0));
            Assert.AreEqual(3, firstSides.Count, "the squad's first lane is dealt, not always the centre");
        }

        [Test]
        public void TheDealIsTheSameForTheSameSeed()
        {
            Assert.AreEqual(ArkRaceRoutes.Offsets(11), ArkRaceRoutes.Offsets(11));
            Assert.AreEqual(ArkRaceRoutes.Sides(11), ArkRaceRoutes.Sides(11));
        }

        [Test]
        public void NobodyMovesUntilEveryoneIsReadyAndTheCountRuns()
        {
            var r = new VoyageArkRace(Plan(), Three, 0, 1);
            r.NeedReady(2);
            Assert.AreEqual(0f, r.Pace(0), "held at Tollmoor");
            Assert.IsTrue(r.Ready("you"));
            Assert.IsFalse(r.Ready("you"), "a second press does nothing");
            Assert.AreEqual(VoyageArkRace.Phase.Held, r.State, "the count waits for the last player");
            Assert.IsTrue(r.Ready("friend"));
            Assert.AreEqual(VoyageArkRace.Phase.Countdown, r.State);
            r.Tick(4f);
            Assert.AreEqual(0f, r.Pace(0), "still held during the count");
            Assert.IsTrue(r.Tick(1f));
            Assert.AreEqual(VoyageArkRace.Phase.Racing, r.State);
            Assert.Greater(r.Pace(0), 0f, "go");
        }

        [Test]
        public void SpeedFollowsTheHull()
        {
            var r = Started();
            Assert.AreEqual(1.15f, r.PaceFor(1f), 1e-4f);
            Assert.AreEqual(0.85f, r.PaceFor(0.25f), 1e-4f);
            Assert.AreEqual(1.0f, r.PaceFor(0.625f), 1e-4f);
            r.SetHull(1, 0.5f);
            Assert.Less(r.Pace(1), r.Pace(0), "a broken Ark sails slower");
        }

        [Test]
        public void GullfoldStopsEachArkForAMinuteAndItCannotBeHit()
        {
            var r = Started();
            r.Arrive(0, VoyageArkRace.StopCell);
            Assert.IsTrue(r.Safe(0));
            Assert.AreEqual(0f, r.Pace(0), "stopped over the nucleus");
            Assert.IsFalse(r.SetHull(0, 0.1f), "a safe Ark is never knocked out");
            r.SetHull(0, 0.8f);
            r.Tick(59f);
            Assert.IsTrue(r.Safe(0));
            r.Tick(1f);
            Assert.IsFalse(r.Safe(0), "out of the nucleus, hittable again");
            Assert.Greater(r.Pace(0), 0f);
            r.Arrive(0, VoyageArkRace.ChoiceCell);
            Assert.IsFalse(r.Safe(0), "Hookwater is no safe stop");
            Assert.Greater(r.Pace(0), 0f, "and the Ark sails through unless ordered");
        }

        [Test]
        public void HookwaterStopsOnlyWhenTheSquadOrdersIt()
        {
            var r = Started();
            Assert.IsFalse(r.Anchor(0, true), "no stop outside Hookwater");
            r.Arrive(0, VoyageArkRace.StopCell);
            r.Tick(60f);
            r.Arrive(0, VoyageArkRace.ChoiceCell);
            Assert.IsTrue(r.Anchor(0, true));
            Assert.AreEqual(0f, r.Pace(0), "stopped by order");
            r.Tick(300f);
            Assert.AreEqual(0f, r.Pace(0), "for as long as the squad wants");
            Assert.IsTrue(r.Anchor(0, false));
            Assert.Greater(r.Pace(0), 0f, "sail on");
            r.Anchor(0, true);
            r.Arrive(0, VoyageArkRace.FinishCell);
            Assert.IsFalse(r.Arks[0].Anchored, "reaching the next cell lifts the order");
        }

        [Test]
        public void EveryLegHasThreeEvenHoopsAndTheThicketIsTheLongestWay()
        {
            Assert.AreEqual(3, ArkRaceRoutes.HoopsPerLeg);
            Assert.AreEqual(0.25f, ArkRaceRoutes.HoopAlong(0), 1e-5f);
            Assert.AreEqual(0.5f, ArkRaceRoutes.HoopAlong(1), 1e-5f);
            Assert.AreEqual(0.75f, ArkRaceRoutes.HoopAlong(2), 1e-5f);
            for (int k = 0; k < 3; k++) Assert.AreEqual(0f, ArkRaceRoutes.HoopSide(ArkRaceRoute.KaijuWater, k), "kaiju water runs straight");
            Assert.Less(ArkRaceRoutes.HoopSide(ArkRaceRoute.Thicket, 0) * ArkRaceRoutes.HoopSide(ArkRaceRoute.Thicket, 1), 0f,
                "the thicket zigzags");
            Assert.Greater(ArkRaceRoutes.HoopSide(ArkRaceRoute.Badlands, 1), ArkRaceRoutes.HoopSide(ArkRaceRoute.Badlands, 0),
                "the badlands bend in one arc");

            // The same bend on every route: at one speed the thicket takes longest and kaiju water least.
            float thicket = Way(ArkRaceRoute.Thicket), badlands = Way(ArkRaceRoute.Badlands), kaiju = Way(ArkRaceRoute.KaijuWater);
            Assert.Greater(thicket, badlands);
            Assert.Greater(badlands, kaiju);
            Assert.AreEqual(1000f, kaiju, 1e-3f);
        }

        static float Way(ArkRaceRoute route)
        {
            const float length = 1000f, bend = 200f;
            float x = 0f, y = 0f, d = 0f;
            for (int k = 0; k <= ArkRaceRoutes.HoopsPerLeg; k++)
            {
                float nx = k < ArkRaceRoutes.HoopsPerLeg ? ArkRaceRoutes.HoopAlong(k) * length : length;
                float ny = k < ArkRaceRoutes.HoopsPerLeg ? ArkRaceRoutes.HoopSide(route, k) * bend : 0f;
                d += (float)System.Math.Sqrt((nx - x) * (nx - x) + (ny - y) * (ny - y));
                x = nx;
                y = ny;
            }
            return d;
        }

        [Test]
        public void BelowTheLineAnArkIsOutAndScoresNothing()
        {
            var r = Started();
            r.SetHold(2, 30);
            Assert.IsFalse(r.SetHull(2, 0.25f), "on the line is still in");
            Assert.IsTrue(r.SetHull(2, 0.24f));
            Assert.IsTrue(r.Arks[2].Out);
            Assert.AreEqual(0, r.Arks[2].Score);
            Assert.AreEqual(0f, r.Pace(2), "it stops dead");
            Assert.IsFalse(r.SetHull(2, 1f) && r.Arks[2].Out == false, "out for good");
            Assert.IsTrue(r.Arks[2].Out);
            Assert.IsFalse(r.Arrive(2, VoyageArkRace.FinishCell), "an Ark that is out never finishes");
        }

        [Test]
        public void TheBankWindowOpensAtTheFirstArrivalAndClosesForEveryone()
        {
            var r = Started();
            Assert.IsTrue(r.Arrive(0, VoyageArkRace.FinishCell), "the first Ark in opens the window");
            Assert.AreEqual(VoyageArkRace.Phase.Banking, r.State);
            Assert.IsTrue(r.Safe(0), "safe in Gullbone");
            r.Tick(20f);
            Assert.IsFalse(r.Arrive(1, VoyageArkRace.FinishCell), "a later arrival opens nothing");
            Assert.AreEqual(40f, r.BankLeft, 1e-4f, "and gets what is left of the minute");
            r.Tick(39f);
            Assert.AreEqual(VoyageArkRace.Phase.Banking, r.State);
            Assert.IsTrue(r.Tick(1f));
            Assert.AreEqual(VoyageArkRace.Phase.Done, r.State);
        }

        [Test]
        public void TheMostCrystalsWinAndATieGoesToTheFirstIn()
        {
            var r = Started();
            r.SetHold(0, 40);
            r.SetHold(1, 40);
            r.SetHold(2, 90);
            r.SetHull(2, 0.1f);
            Assert.AreNotEqual(2, r.Winner(), "an Ark that is out cannot win, whatever it holds");
            r.Tick(10f);
            r.Arrive(1, VoyageArkRace.FinishCell);
            r.Tick(5f);
            r.Arrive(0, VoyageArkRace.FinishCell);
            Assert.AreEqual(1, r.Winner(), "level on crystals: the first into Gullbone");
            r.SetHold(0, 41);
            Assert.AreEqual(0, r.Winner());
            var order = r.Standings();
            Assert.AreEqual(0, order[0].Index);
            Assert.AreEqual(2, order[2].Index, "the Ark that is out comes last");
        }

        [Test]
        public void TheGullboneCupIsTheRaceAndTheFirstType()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var v = c.Voyages.FirstOrDefault(x => x.Id == "voyage.race.tollmoor");
            Assert.IsNotNull(v, "the race is in the Codex");
            Assert.AreEqual("The Gullbone Cup", v.Name, "Shombith, 2026-11-30: not The Tollmoor Crossing");
            Assert.AreEqual(RaceType, c.VoyageTypes[0].Type, "the race is the quay's first card");
            Assert.AreEqual(RaceType, v.Type);
            Assert.AreEqual(4, v.Cells, "Tollmoor, Gullfold, Hookwater, Gullbone");
            Assert.IsNotNull(c.VoyageType(RaceType), "the race has a giver");
            Assert.IsFalse(c.Voyages.Any(x => x.Id == "voyage.escort.tollmoor"), "the escort it replaced is gone");
        }

        [Test]
        public void TheRaceEndsWhenEveryArkIsOut()
        {
            var r = Started();
            r.SetHull(0, 0f);
            r.SetHull(1, 0f);
            Assert.AreEqual(VoyageArkRace.Phase.Racing, r.State);
            r.SetHull(2, 0f);
            Assert.AreEqual(VoyageArkRace.Phase.Done, r.State);
            Assert.AreEqual(-1, r.Winner());
        }
        // ── Three squads racing their own Arks (Shombith, 2026-12-08) ──

        [Test]
        public void EveryMachineOrdersTheArksJadeRubyGold()
        {
            CollectionAssert.AreEqual(Three, ArkRaceRoutes.Order);
            for (int i = 0; i < Three.Length; i++) Assert.AreEqual(i, ArkRaceRoutes.IndexOf(Three[i]));
        }

        [Test]
        public void SquadsOnDifferentMachinesAgreeOnEveryLane([Range(0, 20)] int seed)
        {
            // Each machine races as its own Ark's index, from the same order and seed: the lanes must match.
            var jade = new VoyageArkRace(Plan(), ArkRaceRoutes.Order, 0, seed);
            var gold = new VoyageArkRace(Plan(), ArkRaceRoutes.Order, 2, seed);
            for (int ark = 0; ark < ArkRaceRoutes.Arks; ark++)
                for (int leg = 0; leg < ArkRaceRoutes.Legs; leg++)
                {
                    Assert.AreEqual(jade.RouteOf(ark, leg), gold.RouteOf(ark, leg));
                    Assert.AreEqual(jade.SideOf(ark, leg), gold.SideOf(ark, leg));
                }
            Assert.IsTrue(gold.Arks[2].You);
            Assert.IsFalse(gold.Arks[0].You);
        }

        [Test]
        public void TheHostsStartStartsAFriendStillHolding()
        {
            var r = new VoyageArkRace(Plan(), Three, 1, 3);
            r.NeedReady(int.MaxValue);
            Assert.IsTrue(r.Ready("friend"));
            Assert.IsTrue(r.IsReady("friend"));
            Assert.AreEqual(VoyageArkRace.Phase.Held, r.State, "a friend's own Ready never starts the race");
            Assert.IsTrue(r.StartNow());
            Assert.AreEqual(VoyageArkRace.Phase.Countdown, r.State);
            Assert.IsFalse(r.StartNow(), "only a holding race starts");
        }
    }
}
#endif
