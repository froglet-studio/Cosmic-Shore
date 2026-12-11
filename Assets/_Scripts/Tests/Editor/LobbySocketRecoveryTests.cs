#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// LobbySocketRecovery Tests - B65 (Docs/PartySystem/BUGS.md).
    ///
    /// WHY THIS MATTERS:
    /// When the one websocket to Unity's lobby service dies, the service removes the player from the
    /// party and the presence lobby 120 s later, which ended a host's match twice on 2026-12-07 while
    /// the game link was fine. The recovery tells the service "still here" inside those 120 s. A
    /// trigger that misses the websocket's failure line, or a schedule that never fires, puts the
    /// drop back with nothing on screen to say why.
    ///
    /// The clock, the lobby ids and the reconnect call are passed in, so every path runs inside one
    /// NUnit call with no PlayerLoop and no service.
    /// </summary>
    [TestFixture]
    public class LobbySocketRecoveryTests
    {
        // The line the websocket library logged on 2026-12-07, as Unity received it (a plain log).
        private const string FatalLine =
            "[Wire - ws#]: [12/7/2026 6:31:29 PM] FATAL <>c__DisplayClass169_0.<startReceiving>b__2:2577 " +
            "The header part of a frame could not be read.";

        private string _party;
        private string _presence;
        private List<string> _calls;
        private Func<string, UniTask> _reconnect;

        [SetUp]
        public void SetUp()
        {
            _party = "party-1";
            _presence = "presence-1";
            _calls = new List<string>();
            _reconnect = id => { _calls.Add(id); return UniTask.CompletedTask; };
        }

        private LobbySocketRecovery Make(params float[] delays) =>
            new LobbySocketRecovery(() => _party, () => _presence, delays, id => _reconnect(id));

        [Test]
        public void IsSocketFault_MatchesTheFatalLineTheWebsocketLogged()
        {
            Assert.IsTrue(LobbySocketRecovery.IsSocketFault(FatalLine, LogType.Log));
        }

        [Test]
        public void IsSocketFault_MatchesAnErrorUnderTheWebsocketTag()
        {
            Assert.IsTrue(LobbySocketRecovery.IsSocketFault("[Wire - ws#]: The connection has been closed.", LogType.Error));
        }

        [Test]
        public void IsSocketFault_LeavesEveryOtherLineAlone()
        {
            Assert.IsFalse(LobbySocketRecovery.IsSocketFault("[Wire - ws#]: a plain note", LogType.Log));
            Assert.IsFalse(LobbySocketRecovery.IsSocketFault("[HostConnectionService] FATAL thing", LogType.Error));
            Assert.IsFalse(LobbySocketRecovery.IsSocketFault("said [Wire - ws#]:  FATAL  later in the line", LogType.Log));
            Assert.IsFalse(LobbySocketRecovery.IsSocketFault(null, LogType.Error));
            // Its own warning must not re-trigger it.
            Assert.IsFalse(LobbySocketRecovery.IsSocketFault(
                "[LobbySocketRecovery] The lobby websocket failed. Telling the lobby service we are still here", LogType.Warning));
        }

        [Test]
        public void Tick_WithNoFault_CallsNothing()
        {
            var recovery = Make(5f, 40f, 80f);
            recovery.Tick(0f);
            recovery.Tick(500f);
            Assert.IsEmpty(_calls);
            Assert.AreEqual(0, recovery.AttemptsLeft);
        }

        [Test]
        public void AfterAFault_EachDelayReconnectsThePartyAndThePresenceLobby()
        {
            var recovery = Make(5f, 40f, 80f);
            recovery.NoteFault(100f);

            recovery.Tick(104.9f);
            Assert.IsEmpty(_calls, "nothing before the first delay");

            recovery.Tick(105f);
            CollectionAssert.AreEqual(new[] { "party-1", "presence-1" }, _calls);

            recovery.Tick(139f);
            Assert.AreEqual(2, _calls.Count, "nothing between delays");

            recovery.Tick(140f);
            recovery.Tick(180f);
            Assert.AreEqual(6, _calls.Count, "three attempts, two lobbies each");

            recovery.Tick(181f);
            recovery.Tick(900f);
            Assert.AreEqual(6, _calls.Count, "no attempt after the last delay");
            Assert.AreEqual(0, recovery.AttemptsLeft);
        }

        [Test]
        public void EveryAttemptLandsInsideTheServicesRemovalTime()
        {
            // The serialized default on HostConnectionService. The lobby service removes at 120 s.
            foreach (float delay in new[] { 5f, 40f, 80f }) Assert.Less(delay, 120f);
        }

        [Test]
        public void ANewFault_RestartsTheAttempts()
        {
            var recovery = Make(5f, 40f);
            recovery.NoteFault(0f);
            recovery.Tick(5f);
            recovery.NoteFault(20f);
            recovery.Tick(24f);
            Assert.AreEqual(2, _calls.Count, "the second fault's first delay has not passed");
            recovery.Tick(25f);
            Assert.AreEqual(4, _calls.Count);
            Assert.AreEqual(1, recovery.AttemptsLeft);
        }

        [Test]
        public void OnlyThePresenceLobby_ReconnectsOnlyThat()
        {
            _party = null;
            var recovery = Make(5f);
            recovery.NoteFault(0f);
            recovery.Tick(5f);
            CollectionAssert.AreEqual(new[] { "presence-1" }, _calls);
        }

        [Test]
        public void InNoLobby_AFaultSchedulesNothing()
        {
            _party = null;
            _presence = null;
            var recovery = Make(5f, 40f);
            recovery.NoteFault(0f);
            recovery.Tick(50f);
            Assert.IsEmpty(_calls);
            Assert.AreEqual(0, recovery.AttemptsLeft);
        }

        [Test]
        public void NoDelays_SwitchesItOff()
        {
            var recovery = Make();
            recovery.Listen();
            recovery.NoteFault(0f);
            recovery.Tick(500f);
            recovery.Dispose();
            Assert.IsEmpty(_calls);
        }

        [Test]
        public void ARefusedReconnect_DoesNotThrow_AndTheNextAttemptStillRuns()
        {
            int n = 0;
            _reconnect = id => { _calls.Add(id); n++; if (n == 1) throw new InvalidOperationException("service down"); return UniTask.CompletedTask; };
            var recovery = Make(5f, 40f);
            recovery.NoteFault(0f);
            Assert.DoesNotThrow(() => recovery.Tick(5f));
            recovery.Tick(40f);
            Assert.AreEqual(4, _calls.Count);
        }

        [Test]
        public void RemovedFromEveryLobbyAlready_StopsTheAttempts()
        {
            _reconnect = id => { _calls.Add(id); throw new SessionException("Player is not part of an active lobby.", SessionError.NotInLobby, null); };
            var recovery = Make(5f, 40f, 80f);
            recovery.NoteFault(0f);
            recovery.Tick(5f);
            Assert.AreEqual(2, _calls.Count);
            Assert.AreEqual(0, recovery.AttemptsLeft, "nothing left to save");
            recovery.Tick(40f);
            recovery.Tick(80f);
            Assert.AreEqual(2, _calls.Count);
        }
    }
}
#endif
