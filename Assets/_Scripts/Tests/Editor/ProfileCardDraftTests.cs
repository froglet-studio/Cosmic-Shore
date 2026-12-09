#if UNITY_EDITOR
using CosmicShore.UI;
using NUnit.Framework;
using Slot = CosmicShore.UI.ProfileCardDraft.Slot;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Profile's Customize tab edits a draft of the card picks (Rev 186 Custom, Docs/MENU_REDESIGN_B.md §268.11): one
    /// list sets the banner or theme, or adds and takes off badges and trackers, three at most; RESET returns to the
    /// saved picks and SAVE makes the draft the saved picks.
    /// </summary>
    public class ProfileCardDraftTests
    {
        static ProfileCardDraft Saved()
        {
            var d = new ProfileCardDraft();
            d.Load("ladder.joust", new[] { "mvp", "ladder.drift" }, "ladder.joust", new[] { "ladder.joust", "mvp", "streak" });
            return d;
        }

        [Test]
        public void Load_IsClean()
        {
            var d = Saved();
            Assert.IsFalse(d.IsDirty);
            Assert.AreEqual("ladder.joust", d.Banner);
            CollectionAssert.AreEqual(new[] { "mvp", "ladder.drift" }, d.Badges);
        }

        [Test]
        public void Banner_PickSetsIt_AndAgainChangesNothing()
        {
            var d = Saved();
            Assert.IsTrue(d.Pick(Slot.Banner, "mvp"));
            Assert.AreEqual("mvp", d.Banner);
            Assert.IsTrue(d.IsDirty);
            Assert.IsFalse(d.Pick(Slot.Banner, "mvp"));
        }

        [Test]
        public void Badges_PressAgainTakesOff_FullRowDropsOldest()
        {
            var d = Saved();
            Assert.IsTrue(d.Pick(Slot.Badges, "mvp"));
            CollectionAssert.AreEqual(new[] { "ladder.drift" }, d.Badges);
            d.Pick(Slot.Badges, "a");
            d.Pick(Slot.Badges, "b");
            Assert.AreEqual(ProfileCardDraft.MaxBadges, d.Badges.Count);
            d.Pick(Slot.Badges, "c");
            CollectionAssert.AreEqual(new[] { "a", "b", "c" }, d.Badges);
        }

        [Test]
        public void Trackers_NeverMoreThanThree()
        {
            var d = Saved();
            d.Pick(Slot.Trackers, "hours");
            Assert.AreEqual(ProfileCardDraft.MaxTrackers, d.Trackers.Count);
            CollectionAssert.AreEqual(new[] { "mvp", "streak", "hours" }, d.Trackers);
        }

        [Test]
        public void Reset_ReturnsToSaved_Save_KeepsTheDraft()
        {
            var d = Saved();
            d.Pick(Slot.Theme, "mvp");
            d.Reset();
            Assert.AreEqual("ladder.joust", d.Theme);
            Assert.IsFalse(d.IsDirty);
            d.Pick(Slot.Theme, "mvp");
            d.MarkSaved();
            Assert.IsFalse(d.IsDirty);
            d.Reset();
            Assert.AreEqual("mvp", d.Theme);
        }

        [Test]
        public void Pilot_TakesNoTitle_AndEmptyKeysAreIgnored()
        {
            var d = Saved();
            Assert.IsFalse(d.Pick(Slot.Pilot, "mvp"));
            Assert.IsFalse(d.Pick(Slot.Banner, ""));
            Assert.IsFalse(ProfileCardDraft.PicksTitles(Slot.Pilot));
            Assert.IsFalse(d.IsDirty);
        }

        [Test]
        public void Load_DropsDuplicatesAndBlanks_AndCaps()
        {
            var d = new ProfileCardDraft();
            d.Load(null, new[] { "a", "a", "", null, "b", "c", "d" }, null, null);
            CollectionAssert.AreEqual(new[] { "a", "b", "c" }, d.Badges);
            Assert.AreEqual(string.Empty, d.Banner);
            Assert.IsEmpty(d.Trackers);
        }

        [Test]
        public void Uses_MarksWhatIsOnTheCard()
        {
            var d = Saved();
            Assert.IsTrue(d.Uses(Slot.Banner, "ladder.joust"));
            Assert.IsTrue(d.Uses(Slot.Badges, "ladder.drift"));
            Assert.IsFalse(d.Uses(Slot.Badges, "ladder.joust"));
            Assert.IsFalse(d.Uses(Slot.Banner, ""));
        }
    }
}
#endif
