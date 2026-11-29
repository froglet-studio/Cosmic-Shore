#if UNITY_EDITOR
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Ark's Squads tab picks the squad that sails by pressing its tab (Rev 156 C, Docs/MENU_REDESIGN_B.md section 249).
    /// Setting active moves <see cref="SquadBook.ActiveIndex"/>; everything the screen does to DRAW the squads (read the
    /// active one, look one up, read the rows) leaves it alone; there is no way to have none; and the active tab is the one
    /// solid cyan tab with dark words.
    /// </summary>
    [TestFixture]
    public class ArkSquadActiveTabTests
    {
        static SavedSquad Squad(string name) => new SavedSquad(name,
            new SquadSlot(VesselClassType.Swordfish, Element.Charge),
            new SquadSlot(VesselClassType.Dolphin, Element.Mass),
            new SquadSlot(VesselClassType.Sparrow, Element.Time));

        static SquadBook ThreeSquads()
        {
            var book = new SquadBook();
            book.Add(Squad("Squad 1"));
            book.Add(Squad("Strike Wing"));
            book.Add(Squad("Night Shift"));
            return book;
        }

        [Test]
        public void PressingASquadsTab_MakesItActive()
        {
            var book = ThreeSquads();
            Assert.AreEqual(0, book.ActiveIndex);
            Assert.IsTrue(book.TrySetActive(1));
            Assert.AreEqual(1, book.ActiveIndex);
            Assert.AreEqual("Strike Wing", book.GetActive().Name);
        }

        [Test]
        public void BrowsingTheSquads_DoesNotChangeTheActiveOne()
        {
            var book = ThreeSquads();
            book.TrySetActive(2);
            // What drawing the list and the tabs does: read every row, the active one, look one up by id, repair on load.
            foreach (var squad in book.Squads) Assert.IsNotNull(squad.GetSlot(0));
            Assert.IsNotNull(book.GetActive());
            book.IndexOfId(book.Squads[0].Id);
            book.Normalize();
            Assert.AreEqual(2, book.ActiveIndex);
        }

        [Test]
        public void TheActiveSquadCannotBeUnset_OnlyMoved()
        {
            var book = ThreeSquads();
            book.TrySetActive(1);
            Assert.IsFalse(book.TrySetActive(-1));
            Assert.IsFalse(book.TrySetActive(3));
            Assert.AreEqual(1, book.ActiveIndex);
            Assert.IsTrue(book.TrySetActive(1), "pressing the active tab again keeps it");
            Assert.AreEqual(1, book.ActiveIndex);
        }

        [Test]
        public void RemovingTheActiveSquad_HandsActiveToANeighbour()
        {
            var book = ThreeSquads();
            book.TrySetActive(2);
            Assert.IsTrue(book.RemoveAt(2));
            Assert.AreEqual(1, book.ActiveIndex);
            Assert.IsNotNull(book.GetActive());
        }

        [Test]
        public void TheActiveTab_IsSolidCyanWithDarkWords_AndIdleTabsKeepTheirPlate()
        {
            var plate = new Color(0f, 0f, 0.04f, 0.78f);
            var sub = new Color(0.45f, 0.48f, 0.68f, 1f);
            var cyan = new Color(0f, 0.83f, 1f, 1f);
            var dark = new Color(0f, 0.016f, 0.12f, 1f);
            var outline = new Color(0.26f, 0.3f, 0.54f, 1f);
            var jade = cyan;   // a Jade squad's dot is the same cyan: the dark ring keeps it visible

            var on = ArkSquadTabLook.For(true, plate, sub, cyan, dark, outline, jade, false);
            Assert.AreEqual(cyan, on.Plate);
            Assert.AreEqual(cyan, on.Edge);
            Assert.AreEqual(dark, on.Words);
            Assert.AreEqual(dark, on.DotLine, "the domain dot is ringed dark on the cyan");
            Assert.AreEqual(jade, on.DotFill);

            var off = ArkSquadTabLook.For(false, plate, sub, cyan, dark, outline, jade, false);
            Assert.AreEqual(plate, off.Plate);
            Assert.AreEqual(outline, off.Edge);
            Assert.AreEqual(sub, off.Words);
            Assert.AreEqual(0f, off.DotFill.a, "an idle tab's dot is a ring");
            Assert.AreEqual(jade, ArkSquadTabLook.For(false, plate, sub, cyan, dark, outline, jade, true).DotFill,
                "an idle list row's dot is filled");
        }
    }
}
#endif
