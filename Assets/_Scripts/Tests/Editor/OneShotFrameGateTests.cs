using CosmicShore.Gameplay.Audio;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>Not too many sounds start in one frame, and the player's own is never the one dropped for a far one.</summary>
    public class OneShotFrameGateTests
    {
        static readonly (int, int, int, int) Impact = (1, 0, 0, 0);

        [Test]
        public void OneEventStartsOnceAFrame_AndAgainTheNext()
        {
            var gate = new OneShotFrameGate();
            Assert.IsTrue(gate.TryStart(Impact, 10, 5f, 6));
            for (int i = 0; i < 40; i++) Assert.IsFalse(gate.TryStart(Impact, 10, 5f, 6), "same event, same frame, same place");
            Assert.IsTrue(gate.TryStart(Impact, 11, 5f, 6));
        }

        [Test]
        public void AFarSoundDoesNotTakeThePlaceOfThePlayersOwn()
        {
            var gate = new OneShotFrameGate();
            Assert.IsTrue(gate.TryStart(Impact, 1, 300f, 6));
            Assert.IsFalse(gate.TryStart(Impact, 1, 290f, 6), "about as far: the same sound twice");
            Assert.IsTrue(gate.TryStart(Impact, 1, 0f, 6), "the player's own hit is heard");
            Assert.IsFalse(gate.TryStart(Impact, 1, 0f, 6), "and only once");
        }

        [Test]
        public void AllEventsTogetherStayUnderTheCap()
        {
            var gate = new OneShotFrameGate();
            int started = 0;
            for (int i = 0; i < 50; i++) if (gate.TryStart((i, 0, 0, 0), 1, 0f, 6)) started++;
            Assert.AreEqual(6, started);
        }

        [Test]
        public void AskingTakesNoPlace()
        {
            var gate = new OneShotFrameGate();
            for (int i = 0; i < 10; i++) Assert.IsTrue(gate.CanStart(Impact, 1, 0f, 1));
            Assert.IsTrue(gate.TryStart(Impact, 1, 0f, 1));
            Assert.IsFalse(gate.CanStart((2, 0, 0, 0), 1, 0f, 1));
        }
    }
}
