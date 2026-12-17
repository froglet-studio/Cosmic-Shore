#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Maelstrom hub's "Waiting on: names" line. There is no timer between rounds (Shombith, 2026-12-02), so a
    /// pilot who never readies holds the party; this line names them. It shows only while the party is actually held:
    /// at least one pilot ready and at least one not. Pure function, no scene.
    /// </summary>
    [TestFixture]
    public class MaelstromWaitingOnTests
    {
        const string Template = "Waiting on: {names}";

        static string Line(params (string, bool)[] pilots) =>
            MaelstromSceneView.WaitingOnLine(Template, ", ", new List<(string name, bool ready)>(pilots));

        [Test]
        public void NamesThePilotsNotReady_OnceSomeoneHasReadied()
        {
            Assert.AreEqual("Waiting on: Bo", Line(("Ana", true), ("Bo", false)));
            Assert.AreEqual("Waiting on: Bo, Cy", Line(("Ana", true), ("Bo", false), ("Cy", false)));
        }

        [Test]
        public void ShowsNothing_WhenNobodyHasReadied()
        {
            Assert.AreEqual(string.Empty, Line(("Ana", false), ("Bo", false)));
        }

        [Test]
        public void ShowsNothing_WhenEveryoneIsReady()
        {
            Assert.AreEqual(string.Empty, Line(("Ana", true), ("Bo", true)));
        }

        [Test]
        public void ShowsNothing_ForASoloHub()
        {
            Assert.AreEqual(string.Empty, Line(("Ana", false)));
            Assert.AreEqual(string.Empty, Line(("Ana", true)));
        }

        [Test]
        public void EmptyTemplate_DeletesTheLine()
        {
            var pilots = new List<(string name, bool ready)> { ("Ana", true), ("Bo", false) };
            Assert.AreEqual(string.Empty, MaelstromSceneView.WaitingOnLine("", ", ", pilots));
        }

        [Test]
        public void UsesTheAuthoredSeparator()
        {
            var pilots = new List<(string name, bool ready)> { ("Ana", true), ("Bo", false), ("Cy", false) };
            Assert.AreEqual("Bo and Cy", MaelstromSceneView.WaitingOnLine("{names}", " and ", pilots));
        }
    }
}
#endif
