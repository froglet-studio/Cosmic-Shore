using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Maelstrom's backstop for a one-team field (<see cref="MaelstromController.SpreadOneTeamField"/>):
    /// a field with no opponent can never clear a versus round such as Corona, so the tournament
    /// would never end (2026-11-28).
    /// </summary>
    public class MaelstromOneTeamFieldTests
    {
        static List<MaelstromAISeat> Seats(params Domains[] domains)
        {
            var seats = new List<MaelstromAISeat>();
            for (int i = 0; i < domains.Length; i++)
                seats.Add(new MaelstromAISeat { Name = $"AI {i + 1}", Domain = domains[i] });
            return seats;
        }

        [Test]
        public void EveryoneOnJade_LastNewSeatMovesToAnotherTeam()
        {
            var seats = Seats(Domains.Jade, Domains.Jade);

            bool moved = MaelstromController.SpreadOneTeamField(new[] { Domains.Jade }, seats, 0);

            Assert.IsTrue(moved);
            Assert.AreEqual(Domains.Jade, seats[0].Domain, "Only the last seat dealt moves.");
            Assert.AreNotEqual(Domains.Jade, seats[1].Domain, "The field now has an opponent.");
        }

        [Test]
        public void TwoTeamsAlready_NothingMoves()
        {
            var seats = Seats(Domains.Jade, Domains.Jade);

            bool moved = MaelstromController.SpreadOneTeamField(new[] { Domains.Ruby }, seats, 0);

            Assert.IsFalse(moved);
            Assert.AreEqual(Domains.Jade, seats[1].Domain);
        }

        [Test]
        public void SeatsFromAnEarlierDeal_NeverMove()
        {
            // Both seats were dealt before this deal (firstNew == Count): a bot that changed team
            // mid-tournament would turn an opponent into a team-mate.
            var seats = Seats(Domains.Gold, Domains.Gold);

            bool moved = MaelstromController.SpreadOneTeamField(new[] { Domains.Gold }, seats, seats.Count);

            Assert.IsFalse(moved);
            Assert.AreEqual(Domains.Gold, seats[1].Domain);
        }
    }
}
