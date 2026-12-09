#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Titles;
using CosmicShore.UI;
using NUnit.Framework;
using Page = CosmicShore.UI.ProfileColorSetsPanel.Page;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Profile's Record tab as Rev 186 Profile draws it (Docs/UI/specs/titles-rev186-seen.md, 4a): the ladders
    /// closest to their next step, the titles held by rarity, and the tab row with Stats second.
    /// </summary>
    public class ProfileTitlesPanelTests
    {
        static LadderDef Ladder(string key, bool perVessel, params long[] steps)
        {
            var l = new LadderDef { Key = key, PerVessel = perVessel, Steps = new LadderStepDef[steps.Length] };
            for (int i = 0; i < steps.Length; i++)
                l.Steps[i] = new LadderStepDef { Name = key + i, At = steps[i], Rarity = (TitleRarity)i };
            return l;
        }

        [Test]
        public void TheNearestNextStepsComeFirst_AndClimbedOrPerVesselLaddersAreLeftOut()
        {
            var ladders = new List<LadderDef>
            {
                Ladder("joust", false, 50, 500, 1000),      // 40 of 50: 0.8
                Ladder("mvp", false, 10, 100),              // 99 of 100: 0.99
                Ladder("done", false, 1, 2),                // every step reached
                Ladder("hull", true, 10),                   // per vessel: not on the account page
                Ladder("hours", false, 100),                // 10 of 100: 0.1
            };
            var values = new Dictionary<string, long> { ["joust"] = 40, ["mvp"] = 99, ["done"] = 5, ["hull"] = 1, ["hours"] = 10 };
            var closest = ProfileTitlesPanel.Closest(ladders, l => values[l.Key], 2);
            Assert.AreEqual(2, closest.Count);
            Assert.AreEqual("mvp", closest[0].Ladder.Key);
            Assert.AreEqual(100, closest[0].Step.At);
            Assert.AreEqual("joust", closest[1].Ladder.Key);
            Assert.AreEqual(50, closest[1].Step.At);
            Assert.AreEqual(0.8f, closest[1].Share, 1e-4f);
        }

        [Test]
        public void RaritiesAreCountedAndTheBestIsNamed()
        {
            var earned = new List<TitleRef>
            {
                new("mvp", TitleRarity.Epic), new("jouster", TitleRarity.Common), new("drifter", TitleRarity.Common),
                new(null, TitleRarity.Legendary),
            };
            var counts = ProfileTitlesPanel.RarityCounts(earned);
            CollectionAssert.AreEqual(new[] { 2, 0, 1, 0 }, counts);
            Assert.AreEqual(2, ProfileTitlesPanel.BestRarity(counts));
            Assert.AreEqual(-1, ProfileTitlesPanel.BestRarity(new int[4]));
        }

        [Test]
        public void TimesEarnedAddsEveryCount()
        {
            var data = new TitleData();
            data.titles.Add(new TitleCount { key = "mvp", count = 88 });
            data.titles.Add(new TitleCount { key = "jouster", count = 31 });
            Assert.AreEqual(119, ProfileTitlesPanel.TimesEarned(data));
            Assert.AreEqual(0, ProfileTitlesPanel.TimesEarned(null));
        }

        [Test]
        public void TheShouldersStepRecordStatsColourSetsCustomize()
        {
            Assert.AreEqual(Page.Stats, ProfileColorSetsPanel.Neighbour(Page.Record, +1, true, true));
            Assert.AreEqual(Page.ColourSets, ProfileColorSetsPanel.Neighbour(Page.Stats, +1, true, true));
            Assert.AreEqual(Page.Customise, ProfileColorSetsPanel.Neighbour(Page.ColourSets, +1, true, true));
            Assert.AreEqual(Page.Customise, ProfileColorSetsPanel.Neighbour(Page.Customise, +1, true, true));
            Assert.AreEqual(Page.Record, ProfileColorSetsPanel.Neighbour(Page.Stats, -1, true, true));
            Assert.AreEqual(Page.ColourSets, ProfileColorSetsPanel.Neighbour(Page.Record, +1, false, false),
                            "without the title page there is no Stats tab");
            Assert.AreEqual(Page.ColourSets, ProfileColorSetsPanel.Neighbour(Page.ColourSets, +1, false, false));
        }
    }
}
#endif
