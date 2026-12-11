#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// When the Maelstrom host is offered "Start without them" (atlas hole round.party 1): a pilot has been ready for
    /// the authored wait while somebody still is not. Nothing starts by itself (no timer between rounds, Shombith
    /// 2026-12-02); this only decides whether the host's button shows. Pure function, no scene.
    /// </summary>
    [TestFixture]
    public class MaelstromStartWithoutTests
    {
        [Test]
        public void Offered_AfterTheWait_WhileSomeoneIsNotReady()
        {
            Assert.IsTrue(MaelstromLobby.OffersStartWithoutThem(1, 2, 60f, 60f));
            Assert.IsTrue(MaelstromLobby.OffersStartWithoutThem(2, 3, 90f, 60f));
        }

        [Test]
        public void NotOffered_BeforeTheWait()
        {
            Assert.IsFalse(MaelstromLobby.OffersStartWithoutThem(1, 2, 59.9f, 60f));
        }

        [Test]
        public void NotOffered_WhenNobodyOrEverybodyIsReady()
        {
            Assert.IsFalse(MaelstromLobby.OffersStartWithoutThem(0, 2, 120f, 60f));
            Assert.IsFalse(MaelstromLobby.OffersStartWithoutThem(2, 2, 120f, 60f));
            Assert.IsFalse(MaelstromLobby.OffersStartWithoutThem(1, 1, 120f, 60f));
        }

        [Test]
        public void ZeroSeconds_IsNeverOffered()
        {
            Assert.IsFalse(MaelstromLobby.OffersStartWithoutThem(1, 2, 1000f, 0f));
        }
    }
}
#endif
