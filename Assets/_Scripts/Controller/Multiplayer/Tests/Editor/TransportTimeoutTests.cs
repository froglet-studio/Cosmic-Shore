#if UNITY_EDITOR
using System.IO;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// B36: a frozen frame sends nothing, and two different clocks then run against the player who froze.
    /// <list type="bullet">
    /// <item>Unity Relay unbinds a player after 10 s of inactivity, and any message to OR from that player resets
    /// it. So it cuts a player who is alone (a solo host), and no setting of ours moves it.</item>
    /// <item>In a party the others keep sending to the frozen player, who stays bound. The limit there is the
    /// transport's disconnect timeout on the OTHER players' machines: Garrett's host froze 11.8 s on 28 Dec 2026
    /// with the timeout at 10 s, kept its Relay link, and both guests bounced with "Host disconnected".</item>
    /// </list>
    /// These hold the shipped transport settings to that reasoning. They read the prefab's text, so they run
    /// without a scene.
    /// </summary>
    [TestFixture]
    public class TransportTimeoutTests
    {
        const string NetworkManagerPrefab = "Assets/_Prefabs/CORE/NetworkManager.prefab";

        /// <summary>Relay's own inactivity limit (Unity's Relay message protocol, PING).</summary>
        const int RelayInactivityMs = 10000;

        /// <summary>The longest freeze on record that broke a party of two or more through this timeout:
        /// 17.9 s (a guest loading Bloomrush, 15 Nov 2026). The others: 11.8 s, 15.1-16.5 s (four), 15.8 s.</summary>
        const int LongestRecordedPartyFreezeMs = 17900;

        /// <summary>Unity Transport's own default. Past it a player who is really gone holds their seat and
        /// vessel too long before anyone is told (the reason it was cut on 7 Oct 2026).</summary>
        const int TransportDefaultMs = 30000;

        [Test]
        public void APartyOutlastsEveryRecordedFreeze_ThatRelayItselfSurvived()
        {
            int timeout = Read("m_DisconnectTimeoutMS");
            Assert.Greater(timeout, RelayInactivityMs,
                "at Relay's 10 s the transport drops a frozen party member that Relay would have kept (B36)");
            Assert.Greater(timeout, LongestRecordedPartyFreezeMs,
                "a freeze this long has already broken a party; the timeout must outlast it (B36)");
        }

        [Test]
        public void APlayerWhoIsGone_IsStillNoticedSoonerThanTheTransportsDefault()
        {
            Assert.Less(Read("m_DisconnectTimeoutMS"), TransportDefaultMs,
                "a dead peer would hold the ready gate and its vessel for 30 s again");
        }

        [Test]
        public void TheHeartbeat_KeepsASoloHostBoundToRelay()
        {
            // Unity: "Clients must send PING messages every second or two". The transport pings when it has sent
            // nothing else for this long.
            Assert.LessOrEqual(Read("m_HeartbeatTimeoutMS"), 2000);
        }

        static int Read(string field)
        {
            Assert.IsTrue(File.Exists(NetworkManagerPrefab), $"{NetworkManagerPrefab} moved; update this test.");
            var match = Regex.Match(File.ReadAllText(NetworkManagerPrefab), @"^\s*" + Regex.Escape(field) + @":\s*(\d+)\s*$",
                RegexOptions.Multiline);
            Assert.IsTrue(match.Success, $"{field} not found on {NetworkManagerPrefab}; update this test.");
            return int.Parse(match.Groups[1].Value);
        }
    }
}
#endif
