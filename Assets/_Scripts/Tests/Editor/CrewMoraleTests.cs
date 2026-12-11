using System.Collections.Generic;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The crew morale rules (Docs/Voyages/CREW_MORALE.md, <see cref="CrewMorale"/>): the bands, a seat's and a bench's
    /// change with each temper, the +2 / -4 cap, who leaves at the dock and who never does, and the join requests.
    /// </summary>
    public class CrewMoraleTests
    {
        static readonly CrewVoyage Won = new() { Name = "Lanterns Home", To = "Glassmere", Difficulty = 5, Won = true, Work = CrewWork.Escort };
        static readonly CrewVoyage Failed = new() { Name = "The Verdigris Vigil", To = "Ironmouth", Difficulty = 5, Work = CrewWork.Hold };

        static List<PilotRecord> Crew(int n)
        {
            var crew = new List<PilotRecord>();
            for (int i = 0; i < n; i++) crew.Add(new PilotRecord { Id = "p" + i, GivenName = "P" + i, FactionType = FactionType.None });
            return crew;
        }

        static CrewMoraleState StateFor(List<PilotRecord> crew, int morale)
        {
            var state = new CrewMoraleState();
            foreach (var p in crew) state.Pilots.Add(new PilotMorale { Id = p.Id, Morale = morale });
            return state;
        }

        [Test]
        public void Bands_Follow_The_Design()
        {
            Assert.AreEqual(MoraleBand.Restless, CrewMorale.Band(1));
            Assert.AreEqual(MoraleBand.Restless, CrewMorale.Band(3));
            Assert.AreEqual(MoraleBand.Uneasy, CrewMorale.Band(4));
            Assert.AreEqual(MoraleBand.Uneasy, CrewMorale.Band(5));
            Assert.AreEqual(MoraleBand.Content, CrewMorale.Band(6));
            Assert.AreEqual(MoraleBand.Content, CrewMorale.Band(8));
            Assert.AreEqual(MoraleBand.Devoted, CrewMorale.Band(9));
            Assert.AreEqual(MoraleBand.Gone, CrewMorale.Band(0));
        }

        [Test]
        public void Personality_Is_Fixed_And_Named()
        {
            var a = new PilotRecord { Id = "x1", PaintedKey = "VOLT" };
            var b = new PilotRecord { Id = "x2", PaintedKey = "VOLT" };
            Assert.AreEqual(CrewMorale.DriveOf(a), CrewMorale.DriveOf(b), "the painted pilot, not the record, has the drive");
            Assert.AreNotEqual(PilotDrive.None, CrewMorale.DriveOf(a));
            Assert.AreNotEqual(PilotTemper.None, CrewMorale.TemperOf(a));
        }

        [Test]
        public void Seat_Change_Sums_Mood_Outcome_And_Drive()
        {
            Assert.AreEqual(2, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Proud, PilotMood.Keen, Won, false, out var why));
            Assert.AreEqual(MoraleReason.Keen | MoraleReason.Won, why);
            Assert.AreEqual(2, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Proud, PilotMood.Keen, Won, true, out _), "capped at +2");
            Assert.AreEqual(-3, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Proud, PilotMood.Reluctant, Failed, false, out _));
            Assert.AreEqual(-1, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Proud, PilotMood.Reluctant, Won, false, out _));
        }

        [Test]
        public void Tempers_Bend_The_Change()
        {
            var easy = Won;
            easy.Difficulty = 2;
            Assert.AreEqual(0, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Hothead, PilotMood.Steady, easy, false, out _));
            Assert.AreEqual(-2, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Cautious, PilotMood.Steady, Failed, false, out _));
            Assert.AreEqual(-2, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Fickle, PilotMood.Steady, Failed, false, out _));
            Assert.AreEqual(-4, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Fickle, PilotMood.Reluctant, Failed, false, out _), "capped at -4");
            Assert.AreEqual(-1, CrewMorale.SeatDelta(PilotDrive.Duty, PilotTemper.Steadfast, PilotMood.Reluctant, Failed, false, out _));
        }

        [Test]
        public void Bench_Rests_To_Six_And_Pride_Wears_To_Four()
        {
            Assert.AreEqual(0, CrewMorale.BenchDelta(PilotTemper.Steadfast, 4, 1, false, out _));
            Assert.AreEqual(1, CrewMorale.BenchDelta(PilotTemper.Steadfast, 4, 2, false, out _));
            Assert.AreEqual(1, CrewMorale.BenchDelta(PilotTemper.Easygoing, 4, 1, false, out _));
            Assert.AreEqual(1, CrewMorale.BenchDelta(PilotTemper.Steadfast, 2, 1, true, out _), "asked to rest");
            Assert.AreEqual(0, CrewMorale.BenchDelta(PilotTemper.Steadfast, 6, 2, true, out _));
            Assert.AreEqual(-1, CrewMorale.BenchDelta(PilotTemper.Proud, 7, 2, false, out _));
            Assert.GreaterOrEqual(CrewMorale.BenchDelta(PilotTemper.Proud, 4, 2, false, out _), 0, "pride never wears under 4");
        }

        [Test]
        public void A_Restless_Pilot_Sent_Reluctant_Leaves()
        {
            var crew = Crew(6);
            var state = StateFor(crew, 6);
            state.Of("p0").Morale = 3;
            var seats = new List<CrewMoraleSeat> { new() { PilotId = "p0", Mood = PilotMood.Reluctant }, new() { PilotId = "p1", Mood = PilotMood.Steady } };
            var lines = CrewMorale.Settle(state, crew, seats, Won, "p5", null);
            Assert.IsTrue(lines.Exists(l => l.PilotId == "p0" && l.Left));
            Assert.IsFalse(lines.Exists(l => l.PilotId == "p1" && l.Left));
            Assert.AreEqual(1, state.Voyages);
        }

        [Test]
        public void The_Captain_And_The_Last_Three_Never_Leave()
        {
            var crew = Crew(6);
            var state = StateFor(crew, 2);
            var seats = new List<CrewMoraleSeat> { new() { PilotId = "p0", Mood = PilotMood.Reluctant } };
            Assert.IsFalse(CrewMorale.Settle(state, crew, seats, Failed, "p0", null).Exists(l => l.Left), "the captain stays");
            Assert.GreaterOrEqual(state.Of("p0").Morale, 1);

            var three = Crew(3);
            var small = StateFor(three, 2);
            Assert.IsFalse(CrewMorale.Settle(small, three, seats, Failed, null, null).Exists(l => l.Left), "a crew of three stays");
        }

        [Test]
        public void A_Good_Win_Brings_A_Request_That_Waits_Three_Voyages()
        {
            var crew = Crew(6);
            var state = StateFor(crew, 6);
            var seats = new List<CrewMoraleSeat> { new() { PilotId = "p0", Mood = PilotMood.Steady } };
            var pool = new List<string> { "GALLEON", "FLUME" };
            CrewMorale.Settle(state, crew, seats, Won, null, pool);
            Assert.AreEqual(1, state.Requests.Count);
            Assert.IsFalse(state.Requests[0].Defector);
            var quiet = Failed;
            for (int i = 0; i < CrewMorale.RequestWaits; i++) CrewMorale.Settle(state, crew, seats, quiet, null, pool);
            Assert.AreEqual(0, state.Requests.Count, "an unanswered request goes after three voyages");

            var bounty = Won;
            bounty.Work = CrewWork.Bounty;
            bounty.Rival = "The Rusted Grin";
            CrewMorale.Settle(state, crew, seats, bounty, null, pool);
            Assert.IsTrue(state.Requests[0].Defector);
            Assert.AreEqual("The Rusted Grin", state.Requests[0].From);
        }

        [Test]
        public void History_Keeps_The_Last_Three()
        {
            var crew = Crew(6);
            var state = StateFor(crew, 6);
            var seats = new List<CrewMoraleSeat> { new() { PilotId = "p0", Mood = PilotMood.Steady } };
            for (int i = 0; i < 5; i++) CrewMorale.Settle(state, crew, seats, Failed, "p0", null);
            Assert.LessOrEqual(state.Of("p0").History.Count, CrewMorale.HistoryKept);
        }
    }
}
