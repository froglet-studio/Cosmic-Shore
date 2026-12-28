using CosmicShore.Utility;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>B66: the PC stays awake only while other pilots depend on it.</summary>
    public class PartyStayAwakeTests
    {
        [Test]
        public void AwakeOnlyInAPartyWithOthers()
        {
            Assert.IsTrue(PartyStayAwake.InPartyWithOthers(listening: true, isHost: true, connectedClients: 2),
                "a host with a guest: its sleep ends the party");
            Assert.IsTrue(PartyStayAwake.InPartyWithOthers(listening: true, isHost: false, connectedClients: 0),
                "a guest of somebody else's host");
            Assert.IsFalse(PartyStayAwake.InPartyWithOthers(listening: true, isHost: true, connectedClients: 1),
                "alone in the menu, hosting only itself: the PC may sleep");
            Assert.IsFalse(PartyStayAwake.InPartyWithOthers(listening: false, isHost: false, connectedClients: 0),
                "offline");
        }
    }
}
