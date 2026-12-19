#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The roster marks (2026-12-04): the test log says what the Online list and the party tree showed, and when, so
    /// "the UI updates late" is read in seconds from the merged timeline.
    /// </summary>
    [TestFixture]
    public class RosterMarksTests
    {
        readonly List<string> _marks = new();
        string _ours = "party-caleb";

        RosterMarks Make(string prefix)
        {
            _marks.Clear();
            return new RosterMarks(prefix, () => _ours, () => "me", (e, d) => _marks.Add(d == null ? e : $"{e} {d}"));
        }

        static PartyPlayerData Row(string id, string name, int count, string session = null, string match = null) =>
            new(id, name, 0, count, 4, match, session);

        [Test]
        public void ARowUpdate_IsOneRowMark_NotARemoveAndAnAdd()
        {
            var m = Make("online");
            m.Added(Row("p-dragun", "Dragun", 1, "party-dragun"));
            // HostConnectionService updates a row by RemoveAt + Insert.
            m.Removed(Row("p-dragun", "Dragun", 1, "party-dragun"));
            m.Added(Row("p-dragun", "Dragun", 4, "party-caleb"));
            m.Flush();
            CollectionAssert.AreEqual(new[] { "onlineAdd Dragun 1/4", "onlineRow Dragun 4/4 ours" }, _marks);
        }

        [Test]
        public void ARowThatDidNotChange_IsNotMarked()
        {
            var m = Make("online");
            m.Added(Row("p-gradi", "Gradi", 3, "party-caleb"));
            m.Removed(Row("p-gradi", "Gradi", 3, "party-caleb"));
            m.Added(Row("p-gradi", "Gradi", 3, "party-caleb"));
            m.Flush();
            Assert.AreEqual(1, _marks.Count);
        }

        [Test]
        public void ARealRemoval_IsMarkedWhenFlushed()
        {
            var m = Make("party");
            m.Added(Row("me", "Lion", 1));
            m.Added(Row("p-dragun", "Dragun", 1));
            m.Removed(Row("p-dragun", "Dragun", 1));
            Assert.AreEqual(2, _marks.Count, "held until the frame ends");
            m.Flush();
            CollectionAssert.AreEqual(new[] { "partyAdd Lion (you)", "partyAdd Dragun", "partyRemove Dragun" }, _marks);

            m.Added(Row("p-dragun", "Dragun", 1));
            Assert.AreEqual("partyAdd Dragun", _marks[^1], "a pilot who comes back is added again");
        }

        [Test]
        public void Cleared_IsMarkedOnce_AndForgetsTheRows()
        {
            var m = Make("party");
            m.Added(Row("p-caleb", "Caleb", 1));
            m.Cleared();
            m.Cleared();
            m.Added(Row("p-caleb", "Caleb", 1));
            CollectionAssert.AreEqual(new[] { "partyAdd Caleb", "partyCleared", "partyAdd Caleb" }, _marks);
        }

        [Test]
        public void DescribeOnline_SaysWhatTheRowShows()
        {
            Assert.AreEqual("Dragun 4/4 no join", RosterMarks.DescribeOnline(Row("p", "Dragun", 4), "party-caleb"));
            Assert.AreEqual("Caleb 3/4 ours", RosterMarks.DescribeOnline(Row("p", "Caleb", 3, "party-caleb"), "party-caleb"));
            Assert.AreEqual("Will 2/4 in match", RosterMarks.DescribeOnline(Row("p", "Will", 2, "party-will", "Regatta"), "party-caleb"));
            Assert.AreEqual("Pilot 1/4", RosterMarks.DescribeOnline(Row("p", "", 1, "party-x"), ""), "no session of ours: nothing is ours");
        }
    }
}
#endif
