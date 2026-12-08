using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Lamplighter at Lastlight (Docs/Voyages/LAMPLIGHTER.md, <see cref="VoyageLamplighter"/>; Shombith 2026-12-08, Frogma
    /// Rev 180 A): a mend banks every element up to the ask and relights her, a strip breaks her at her line and banks her
    /// Lamp, the Dark takes her when the clock runs out, and what each path does to the crew's mood by house.
    /// </summary>
    public class VoyageLamplighterTests
    {
        static VoyageLamplighterPlan Plan(int ask = 2, float breakAt = 0.4f, float seconds = 100f) => new()
        {
            AskPerElement = ask, Spill = 40, BrokenShare = 0.6f, BreakAt = breakAt, Hold = 20, Seconds = seconds,
        };

        [Test]
        public void Plan_Defaults_Ask_Six_Of_Each_At_Three_And_Spill_Enough()
        {
            var at3 = VoyageLamplighterPlan.At(VoyageLamplighterPlan.Defaults(), 3);
            Assert.AreEqual(6, at3.AskPerElement, "Frogma Rev 180: a mend at difficulty 3 asks six of each element");
            for (int d = 1; d <= 9; d++)
            {
                var p = VoyageLamplighterPlan.At(VoyageLamplighterPlan.Defaults(), d);
                Assert.GreaterOrEqual(p.Spill, p.AskPerElement * 4, $"difficulty {d}: her spill holds the whole ask");
            }
            var odd = VoyageLamplighterPlan.At(new[] { new VoyageLamplighterPlan { AskPerElement = 5, Spill = 1, BreakAt = 2f } }, 9);
            Assert.AreEqual(20, odd.Spill, "a short spill is raised to the ask");
            Assert.LessOrEqual(odd.BreakAt, 0.95f);
        }

        [Test]
        public void Mend_Carries_Banks_Up_To_The_Ask_And_Relights()
        {
            var lamp = new VoyageLamplighter(LampPath.Mend, Plan(ask: 2));
            Assert.IsFalse(lamp.Carry("you", Element.Omni), "an omni crystal is none of her four");
            Assert.IsTrue(lamp.Carry("you", Element.Space));
            Assert.IsTrue(lamp.Carry("you", Element.Space));
            Assert.IsTrue(lamp.Carry("you", Element.Space));
            Assert.AreEqual(3, lamp.CarriedBy("you"));
            Assert.AreEqual(0, lamp.BankedTotal, "carried is not banked");

            var filled = new List<Element>();
            Assert.AreEqual(3, lamp.Bank("you", filled));
            Assert.AreEqual(2, lamp.Banked(Element.Space), "an element counts up to the ask");
            Assert.AreEqual(1, lamp.Surplus);
            CollectionAssert.AreEqual(new[] { Element.Space }, filled);
            Assert.AreEqual(3, lamp.Short);
            Assert.AreEqual(VoyageLamplighter.Phase.Waiting, lamp.State);

            foreach (var e in new[] { Element.Time, Element.Charge, Element.Mass })
            {
                lamp.Carry("wing", e);
                lamp.Carry("wing", e);
            }
            lamp.Bank("wing", filled);
            Assert.AreEqual(3, filled.Count);
            Assert.AreEqual(VoyageLamplighter.Phase.Relit, lamp.State);
            Assert.IsTrue(lamp.Won);
            Assert.AreEqual(1f, lamp.MendShare);
            Assert.IsFalse(lamp.Carry("you", Element.Time), "a decided mend counts nothing more");
        }

        [Test]
        public void Mend_Spill_Loses_What_A_Silenced_Seat_Carried()
        {
            var lamp = new VoyageLamplighter(LampPath.Mend, Plan());
            lamp.Carry("you", Element.Mass);
            lamp.Carry("you", Element.Time);
            Assert.AreEqual(2, lamp.Spill("you"));
            Assert.AreEqual(0, lamp.CarriedBy("you"));
            Assert.AreEqual(0, lamp.Bank("you"));
        }

        [Test]
        public void Strip_Breaks_At_Her_Line_And_Banks_The_Lamp()
        {
            var lamp = new VoyageLamplighter(LampPath.Strip, Plan(breakAt: 0.4f));
            Assert.IsFalse(lamp.Carry("you", Element.Mass), "a strip banks nothing in her");
            Assert.IsFalse(lamp.Grab("you"), "her Lamp is in her until she breaks");
            Assert.IsFalse(lamp.Hull(0.5f));
            Assert.IsTrue(lamp.Hull(0.39f));
            Assert.AreEqual(VoyageLamplighter.Phase.Broken, lamp.State);
            Assert.IsFalse(lamp.Hull(0.1f), "she breaks once");

            Assert.IsTrue(lamp.Grab("you"));
            Assert.IsFalse(lamp.BankLamp("wing"), "only the carrier banks it");
            Assert.IsTrue(lamp.Drop());
            Assert.AreEqual(VoyageLamplighter.Phase.Broken, lamp.State, "a dropped Lamp floats loose");
            Assert.IsTrue(lamp.Grab("wing"));
            Assert.IsTrue(lamp.BankLamp("wing"));
            Assert.AreEqual(VoyageLamplighter.Phase.Banked, lamp.State);
            Assert.AreEqual(2, lamp.Grabs);
            Assert.AreEqual(1, lamp.Drops);
        }

        [Test]
        public void The_Dark_Takes_Her_When_The_Clock_Runs_Out()
        {
            var lamp = new VoyageLamplighter(LampPath.Strip, Plan(seconds: 30f));
            Assert.IsFalse(lamp.Tick(29f));
            Assert.AreEqual(1f, lamp.Left, 1e-4f);
            Assert.IsTrue(lamp.Tick(2f));
            Assert.AreEqual(VoyageLamplighter.Phase.Lost, lamp.State);
            Assert.IsFalse(lamp.Won);
            Assert.IsFalse(lamp.Tick(5f), "decided once");
        }

        [Test]
        public void Strip_Costs_Every_House_But_Pirates_And_Mend_Costs_Little()
        {
            Assert.AreEqual(2, VoyageLamplighter.MoraleShift(LampPath.Strip, FactionType.Pirate));
            Assert.AreEqual(-4, VoyageLamplighter.MoraleShift(LampPath.Strip, FactionType.Merchant));
            Assert.AreEqual(0, VoyageLamplighter.MoraleShift(LampPath.Strip, FactionType.None));
            Assert.AreEqual(-1, VoyageLamplighter.MoraleShift(LampPath.Mend, FactionType.Pirate));
            Assert.AreEqual(1, VoyageLamplighter.MoraleShift(LampPath.Mend, FactionType.Merchant));
            foreach (FactionType f in System.Enum.GetValues(typeof(FactionType)))
            {
                if (f is FactionType.None or FactionType.Pirate or FactionType.Thief) continue;
                Assert.Less(VoyageLamplighter.MoraleShift(LampPath.Strip, f), 0, $"{f} takes a strip hard");
                Assert.GreaterOrEqual(VoyageLamplighter.MoraleShift(LampPath.Mend, f), 0, $"{f} loses nothing on a mend");
            }
        }

        [Test]
        public void A_Won_Strip_Moves_The_Bench_And_A_Merchant_At_Three_Leaves()
        {
            var crew = new List<PilotRecord>();
            for (int i = 0; i < 6; i++)
                crew.Add(new PilotRecord { Id = "p" + i, GivenName = "P" + i, FactionType = i == 0 ? FactionType.Merchant : FactionType.Pirate });
            var state = new CrewMoraleState();
            foreach (var p in crew) state.Pilots.Add(new PilotMorale { Id = p.Id, Morale = p.Id == "p0" ? 3 : 6 });
            var strip = new CrewVoyage { Name = "The Lamplighter at Lastlight", To = "Lastlight", Difficulty = 5, Won = true, Work = CrewWork.LampStrip };
            var lines = CrewMorale.Settle(state, crew, new List<CrewMoraleSeat>(), strip, "p5", null);

            var merchant = lines.Find(l => l.PilotId == "p0");
            Assert.IsTrue(merchant.Left, "a benched merchant at 3 leaves after a strip");
            Assert.IsTrue((merchant.Why & MoraleReason.Conscience) != 0);
            var pirate = lines.Find(l => l.PilotId == "p1");
            Assert.GreaterOrEqual(pirate.Delta, 1, "a benched pirate is glad of it");

            var lost = strip;
            lost.Won = false;
            Assert.AreEqual(0, CrewMorale.ConscienceShift(lost, FactionType.Merchant), "a lost Lamplighter moves nobody by it");
            var mend = new CrewVoyage { Won = true, Work = CrewWork.LampMend };
            Assert.AreEqual(1, CrewMorale.ConscienceShift(mend, FactionType.Merchant));
            Assert.AreEqual(0, CrewMorale.ConscienceShift(new CrewVoyage { Won = true, Work = CrewWork.Heist }, FactionType.Merchant));
        }

        [Test]
        public void A_Fork_Is_One_Card_And_Each_Path_Knows_The_Other()
        {
            var other = new CosmicShore.UI.VoyageBoard.Offer { VoyageId = "x" };
            var mend = new CosmicShore.UI.VoyageBoard.Offer { VoyageId = "voyage.lamplighter.mend" };
            var strip = new CosmicShore.UI.VoyageBoard.Offer { VoyageId = "voyage.lamplighter.strip" };
            var offers = new List<CosmicShore.UI.VoyageBoard.Offer> { other, mend, strip };
            CosmicShore.UI.VoyageBoard.Offer.LinkForks(offers, id => id switch
            {
                "voyage.lamplighter.mend" => "voyage.lamplighter.strip",
                "voyage.lamplighter.strip" => "voyage.lamplighter.mend",
                _ => null,
            });
            Assert.AreSame(strip, mend.Fork);
            Assert.AreSame(mend, strip.Fork);
            Assert.IsNull(other.Fork);
            Assert.IsFalse(CosmicShore.UI.VoyageBoard.Offer.IsForkSecond(offers, 1), "the first path is the card");
            Assert.IsTrue(CosmicShore.UI.VoyageBoard.Offer.IsForkSecond(offers, 2), "the second path takes no card of its own");
            Assert.IsFalse(CosmicShore.UI.VoyageBoard.Offer.IsForkSecond(offers, 0));
        }

        [Test]
        public void Both_Paths_Sail_Named_From_The_Content_And_Fork_To_Each_Other()
        {
            var settings = ScriptableObject.CreateInstance<VoyageToyDefinitionSO>();
            try
            {
                Assert.IsTrue(settings.IsJobOpen(new VoyageJob { TemplateId = VoyageLamplighter.MendJobId, VoyageId = "voyage.lamplighter.mend" }));
                Assert.IsTrue(settings.IsJobOpen(new VoyageJob { TemplateId = VoyageLamplighter.StripJobId, VoyageId = "voyage.lamplighter.strip" }));
            }
            finally
            {
                Object.DestroyImmediate(settings);
            }
            var content = VoyageContentSO.Load();
            Assert.IsNotNull(content, "Resources/Voyages/VoyageContent");
            var mend = content.Content.Voyage("voyage.lamplighter.mend");
            var strip = content.Content.Voyage("voyage.lamplighter.strip");
            Assert.IsNotNull(mend);
            Assert.IsNotNull(strip);
            Assert.AreEqual(strip.Id, mend.Fork);
            Assert.AreEqual(mend.Id, strip.Fork);
            Assert.AreEqual(LampPath.Mend, VoyageLamplighter.PathOf(mend.Type));
            Assert.AreEqual(LampPath.Strip, VoyageLamplighter.PathOf(strip.Type));
            Assert.IsNotEmpty(mend.Path);
            Assert.IsNotEmpty(strip.Path);
        }
    }
}
