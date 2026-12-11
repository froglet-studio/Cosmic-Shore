#if UNITY_EDITOR
using System.Linq;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Heist and Lure the Leviathan (Docs/Voyages/HEIST_AND_LEVIATHAN.md; Shombith, 2026-11-29, in place of the Crystal
    /// Run): what each asks at each difficulty, the heart that is taken, dropped, flies home and is banked, her clock that
    /// stops while her heart is out of her, the Leviathan that grows each cell, is cornered at the destination and escapes
    /// on its clock, the lure shares, the wingmates' duties, and the named voyages on the board. Pure rules, so the headless
    /// voyage harness runs them too.
    /// </summary>
    public class VoyageHeistTests
    {
        public const string HeistType = "job.heist.heart";
        public const string LeviathanType = "job.hunt.kaiju";

        static readonly VoyageHeistPlan Plan = new() { Seconds = 30f, ReturnSeconds = 5f, Hold = 20 };

        [Test]
        public void TheHeistHardensWithDifficulty()
        {
            var one = VoyageHeistPlan.At(null, 1);
            var nine = VoyageHeistPlan.At(null, 9);
            Assert.Greater(one.Seconds, nine.Seconds, "a harder crew wakes sooner");
            Assert.Greater(one.ReturnSeconds, nine.ReturnSeconds, "and a dropped heart flies home faster");
            Assert.Greater(nine.Hold, one.Hold, "and her hold is richer");
            Assert.AreEqual(nine.Seconds, VoyageHeistPlan.At(null, 40).Seconds, "clamped to 9");
        }

        [Test]
        public void HerClockRunsOnlyWhileHerHeartIsInHer()
        {
            var h = new VoyageHeist(Plan);
            h.Tick(10f);
            Assert.AreEqual(20f, h.Left, 1e-4f);
            Assert.IsTrue(h.Grab("you"));
            h.Tick(100f);
            Assert.AreEqual(VoyageHeist.Phase.Carried, h.State, "she cannot run without her heart");
            Assert.AreEqual(20f, h.Left, 1e-4f, "her clock stood still while it was out of her");
        }

        [Test]
        public void ADroppedHeartFloats_ThenFliesHome_AndHerClockRunsAgain()
        {
            var h = new VoyageHeist(Plan);
            Assert.IsTrue(h.Grab("you"));
            Assert.IsTrue(h.Drop());
            Assert.AreEqual(VoyageHeist.Phase.Loose, h.State);
            Assert.IsFalse(h.Tick(4f));
            Assert.AreEqual(1f, h.ReturnLeft, 1e-4f);
            Assert.IsTrue(h.Tick(1f), "left five seconds, it flies home");
            Assert.IsTrue(h.Returned);
            Assert.AreEqual(VoyageHeist.Phase.Guarded, h.State);
            Assert.AreEqual(1, h.Returns);
            Assert.IsTrue(h.Tick(30f), "her clock runs again, and runs out");
            Assert.IsFalse(h.Returned);
            Assert.AreEqual(VoyageHeist.Phase.Escaped, h.State);
            Assert.IsFalse(h.Grab("you"), "a decided heist cannot be taken");
        }

        [Test]
        public void ALooseHeartIsAnyonesToTake_AndOnlyItsCarrierBanksIt()
        {
            var h = new VoyageHeist(Plan);
            Assert.IsFalse(h.Drop(), "nobody carries it yet");
            Assert.IsFalse(h.Bank("you"), "it is still in her");
            h.Grab("you");
            Assert.IsFalse(h.Grab("wingmate"), "a carried heart cannot be taken");
            h.Tick(2f);
            h.Drop();
            Assert.IsTrue(h.Grab("wingmate"), "a loose heart is anyone's");
            h.Tick(6f);
            Assert.IsFalse(h.Bank("you"), "only its carrier banks it");
            Assert.IsTrue(h.Bank("wingmate"));
            Assert.AreEqual(VoyageHeist.Phase.Banked, h.State);
            Assert.AreEqual(2, h.Grabs);
            Assert.AreEqual(1, h.Drops);
            Assert.AreEqual(0.25f, h.CarryShare("you"), 1e-4f);
            Assert.AreEqual(0.75f, h.CarryShare("wingmate"), 1e-4f);
        }

        [Test]
        public void TheLeviathanGrowsEachCell_IsCornered_AndEscapesOnItsClock()
        {
            var plan = new VoyageLeviathanPlan { GrowPerCell = 1.1f, StandSeconds = 20f };
            var l = new VoyageLeviathan(plan);
            Assert.AreEqual(1.1f, l.EnterCell(), 1e-4f);
            Assert.AreEqual(1, l.Grown);
            Assert.IsFalse(l.Tick(100f, string.Empty), "on the way it never escapes");
            l.Corner();
            Assert.AreEqual(1f, l.EnterCell(), "cornered, it grows no more");
            Assert.IsFalse(l.Tick(19f, "you"));
            Assert.IsTrue(l.Tick(1f, "you"));
            Assert.AreEqual(VoyageLeviathan.Phase.Escaped, l.State);
            Assert.IsFalse(l.Fell(), "decided once");
        }

        [Test]
        public void TheLeviathanFelledAnywhere_AndTheLureSharesItsHunt()
        {
            var l = new VoyageLeviathan(VoyageLeviathanPlan.At(null, 3));
            Assert.AreEqual(1f, l.LuredShare, "before it hunts, nothing is lost");
            l.Tick(3f, "you");
            l.Tick(1f, "wingmate");
            l.Tick(4f, string.Empty);
            l.Tick(5f, null);
            Assert.AreEqual(0.5f, l.LuredShare, 1e-4f, "four seconds on trails, four on her hull, five hunting nothing");
            Assert.AreEqual(0.75f, l.LureShare("you"), 1e-4f);
            Assert.IsTrue(l.Fell());
            Assert.AreEqual(VoyageLeviathan.Phase.Felled, l.State);
        }

        [Test]
        public void TheLeviathanHardensWithDifficulty()
        {
            var one = VoyageLeviathanPlan.At(null, 1);
            var nine = VoyageLeviathanPlan.At(null, 9);
            Assert.Greater(nine.GrowPerCell, one.GrowPerCell, "it grows faster");
            Assert.Greater(one.StandSeconds, nine.StandSeconds, "and stands for less time");
        }

        [Test]
        public void WingmateDuties_StealCarryHuntAndLure()
        {
            Assert.AreEqual(VoyageDuty.Carry, VoyageWingmateDuties.Heist(2, carrier: true, heartLoose: false, rivalHulls: 3));
            Assert.AreEqual(VoyageDuty.Steal, VoyageWingmateDuties.Heist(0, false, heartLoose: true, rivalHulls: 3));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Heist(2, false, heartLoose: true, rivalHulls: 3));
            Assert.AreEqual(VoyageDuty.Steal, VoyageWingmateDuties.Heist(2, false, heartLoose: true, rivalHulls: 0));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Heist(0, false, heartLoose: false, rivalHulls: 1),
                "while it is in her or carried, the AI seats hunt her crew");
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Heist(0, false, heartLoose: false, rivalHulls: 0),
                "the AI never goes for the heart in her well: it is the pilot's to take");
            Assert.IsFalse(VoyageWingmateDuties.MayTakeHeart(heartLoose: false, human: false), "an AI seat cannot lift it out of her");
            Assert.IsTrue(VoyageWingmateDuties.MayTakeHeart(heartLoose: false, human: true));
            Assert.IsTrue(VoyageWingmateDuties.MayTakeHeart(heartLoose: true, human: false), "a loose heart is anyone's");
            Assert.AreEqual(VoyageDuty.Lure, VoyageWingmateDuties.Leviathan(1, cornered: false, false, true));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Leviathan(1, cornered: true, false, true));
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Leviathan(0, false, threatsNearArk: true, guardSeat: true));
        }

        [Test]
        public void HeistsStealFromCrewsThatSailAnArk_LeviathansAreTheKaijuJob()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var heists = c.Voyages.Where(v => v.Type == HeistType).ToList();
            Assert.AreEqual(2, heists.Count);
            foreach (var v in heists)
                Assert.IsTrue(c.Rival(v.Rival) is { SailsArk: true }, $"{v.Name} steals from a crew with an Ark");
            Assert.AreEqual(2, c.Voyages.Count(v => v.Type == LeviathanType));
            foreach (var v in c.Voyages.Where(v => v.Type is HeistType or LeviathanType))
                Assert.That(v.Difficulty, Is.InRange(1, 9), "voyages use difficulty 1-9 only");
            Assert.IsTrue(c.VoyageType(HeistType) is { OnBoard: true });
            Assert.IsTrue(c.VoyageType(LeviathanType) is { OnBoard: true });
        }

        [Test]
        public void HeistAndLeviathanVoyagesSailFromTheBoard()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var s = VoyageRules.NewGalaxy(c, Domains.Jade);
            var jobs = VoyageRules.Board(s, c, c.Crew.Select(p => p.PilotId).Take(3).ToArray());
            var heist = jobs.SingleOrDefault(j => j.TemplateId == HeistType && j.IsNamed);
            Assert.IsNotNull(heist, "one Heist a port, by its name");
            Assert.AreEqual(c.Voyage(heist.VoyageId).Rival, heist.RivalId, "the job steals from the voyage's crew");
            Assert.AreEqual(JobKind.Raid, heist.Kind);
            Assert.AreEqual(WorkVerb.Meet, heist.Verb);
            var leviathan = jobs.SingleOrDefault(j => j.TemplateId == LeviathanType && j.IsNamed);
            Assert.IsNotNull(leviathan, "one Leviathan a port, by its name");
            Assert.AreEqual(c.Voyage(leviathan.VoyageId).Name, leviathan.Title);
        }

        [Test]
        public void AfterAHeistIsDecided_FinishSailsHome()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            foreach (var outcome in new[] { JobOutcome.Failed, JobOutcome.Succeeded })
            {
                var s = VoyageRules.NewGalaxy(c, Domains.Jade);
                var jobs = VoyageRules.Board(s, c, c.Crew.Select(p => p.PilotId).Take(3).ToArray());
                var heist = jobs.Single(j => j.TemplateId == HeistType && j.IsNamed);
                Assert.IsTrue(VoyageRules.Take(s, c, heist));
                Assert.IsNotNull(VoyageRules.Arrive(s, c));
                VoyageRules.Resolve(s, c, outcome);
                Assert.IsFalse(s.AtSea, "decided at the stop");
                var home = VoyageRules.ReturnJob(s, c);
                Assert.IsNotNull(home, "there is a way home");
                Assert.IsTrue(VoyageRules.Take(s, c, home), $"Finish sails home after a {outcome} heist (at {s.At}, current {s.Current?.Title})");
            }
        }
    }
}
#endif
