#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The rule that decides which way a roaming device store (favourites, colour pick, voyages, paintings) moves.</summary>
    public class RoamingRuleTests
    {
        [Test]
        public void NewerCloud_IsTaken() =>
            Assert.AreEqual(RoamingRule.Direction.TakeCloud, RoamingRule.Decide(200, 100, true));

        [Test]
        public void NewerLocal_IsPushed() =>
            Assert.AreEqual(RoamingRule.Direction.PushLocal, RoamingRule.Decide(100, 200, true));

        [Test]
        public void UnstampedDeviceWithValues_MeetingACloudCopy_IsAFirstMeeting() =>
            Assert.AreEqual(RoamingRule.Direction.FirstMeeting, RoamingRule.Decide(100, 0, true));

        [Test]
        public void UnstampedEmptyDevice_TakesTheCloud() =>
            Assert.AreEqual(RoamingRule.Direction.TakeCloud, RoamingRule.Decide(100, 0, false));

        [Test]
        public void DeviceFromBeforeRoaming_SendsItsValuesToAnEmptyCloud() =>
            Assert.AreEqual(RoamingRule.Direction.PushLocal, RoamingRule.Decide(0, 0, true));

        [Test]
        public void NothingAnywhere_MovesNothing() =>
            Assert.AreEqual(RoamingRule.Direction.None, RoamingRule.Decide(0, 0, false));

        [Test]
        public void SameStamp_MovesNothing() =>
            Assert.AreEqual(RoamingRule.Direction.None, RoamingRule.Decide(100, 100, true));

        [Test]
        public void FirstMeeting_UnionKeepsBothDevicesFavourites() =>
            CollectionAssert.AreEqual(new[] { 3, 7, 9 }, RoamingPreferences.Union(new[] { 3, 7 }, new[] { 7, 9 }));

        [Test]
        public void PaintingMerge_KeepsEachPaintingAtItsFurtherPoint()
        {
            var mine = new Dictionary<string, PaintingProgressStore.Entry>
            {
                ["wave"] = new() { strokesCompleted = 4, totalStrokes = 10, timesCompleted = 1 },
                ["moon"] = new() { strokesCompleted = 9, totalStrokes = 12 },
            };
            var other = new Dictionary<string, PaintingProgressStore.Entry>
            {
                ["wave"] = new() { strokesCompleted = 7, totalStrokes = 10, timesCompleted = 0 },
                ["moon"] = new() { strokesCompleted = 20, totalStrokes = 30 },   // another stroke list: not comparable
                ["reef"] = new() { strokesCompleted = 2, totalStrokes = 5 },
            };

            PaintingProgressStore.Merge(mine, other);

            Assert.AreEqual(7, mine["wave"].strokesCompleted);
            Assert.AreEqual(1, mine["wave"].timesCompleted);
            Assert.AreEqual(9, mine["moon"].strokesCompleted);
            Assert.AreEqual(2, mine["reef"].strokesCompleted);
            Assert.AreNotSame(other["reef"], mine["reef"], "merged entries are copies");
        }
    }
}
#endif
