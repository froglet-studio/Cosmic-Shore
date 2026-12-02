using System.Collections.Generic;
using CosmicShore.UI;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The lobby's team set-ups deal the AI seats as their cards say (Docs/MENU_REDESIGN_B.md section 259).</summary>
    public class TeamPresetDealTests
    {
        static List<int> Deal(TeamPreset preset, int[] humans, int mine, int ais)
        {
            var deal = new List<int>();
            TeamPresetDeal.Deal(preset, humans, mine, ais, deal);
            return deal;
        }

        [Test]
        public void EvenTeams_FillsTheSmallestTeamFirst()
        {
            // You and a friend on Jade, three AI: Ruby, Gold, then the first of the equals.
            Assert.AreEqual(new[] { 1, 2, 1 }, Deal(TeamPreset.EvenTeams, new[] { 2, 0, 0 }, 0, 3).ToArray());
        }

        [Test]
        public void FriendsVsAi_PutsEveryAiOnTheFirstTeamWithNoHuman()
        {
            Assert.AreEqual(new[] { 2, 2 }, Deal(TeamPreset.FriendsVsAi, new[] { 1, 1, 0 }, 0, 2).ToArray());
        }

        [Test]
        public void FriendsVsAi_WithAHumanOnEveryTeam_TakesTheSmallest()
        {
            Assert.AreEqual(new[] { 1, 1 }, Deal(TeamPreset.FriendsVsAi, new[] { 2, 1 }, 0, 2).ToArray());
        }

        [Test]
        public void MeAndAiVsFriends_PutsEveryAiOnYourTeam()
        {
            Assert.AreEqual(new[] { 1, 1, 1 }, Deal(TeamPreset.MeAndAiVsFriends, new[] { 1, 1, 0 }, 1, 3).ToArray());
        }

        [Test]
        public void NoAi_DealsNothing()
        {
            Assert.IsEmpty(Deal(TeamPreset.EvenTeams, new[] { 1, 0 }, 0, 0));
        }
    }
}
