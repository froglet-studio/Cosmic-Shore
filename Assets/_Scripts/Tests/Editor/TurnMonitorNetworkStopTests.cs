using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Gameplay;
using CosmicShore.Soap;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What the turn monitors do once the network has gone (Bug Ledger E-b616bf230d): the turn timer kept ticking
    /// after the NetworkManager stopped and sent its ClientRpc, which Netcode refuses with an error.
    /// </summary>
    public class TurnMonitorNetworkStopTests
    {
        const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;

        class CountingMonitor : TurnMonitor
        {
            public int Stops;
            public override bool CheckForEndOfTurn() => false;
            public override void StopMonitor() => Stops++;
        }

        GameObject _go;
        ScriptableEventString _display;

        [SetUp]
        public void SetUp()
        {
            _go = new GameObject("TurnMonitorNetworkStopTests");
            _go.SetActive(false); // no OnEnable: the controller's subscribes to a GameDataSO this test does not need
            _display = ScriptableObject.CreateInstance<ScriptableEventString>();
        }

        [TearDown]
        public void TearDown()
        {
            Object.DestroyImmediate(_go);
            Object.DestroyImmediate(_display);
        }

        [Test]
        public void TimerOffTheNetwork_ShowsItsOwnTime_AndSendsNoRpc()
        {
            var monitor = _go.AddComponent<NetworkTimeBasedTurnMonitor>();
            typeof(TimeBasedTurnMonitor).GetField("duration", Private).SetValue(monitor, 72f);
            typeof(TurnMonitor).GetField("onUpdateTurnMonitorDisplay", Private).SetValue(monitor, _display);

            var shown = new List<string>();
            _display.OnRaised += shown.Add;

            Assert.IsFalse(monitor.IsSpawned, "the test needs a monitor that is not on the network");
            typeof(NetworkTimeBasedTurnMonitor).GetMethod("UpdateTimerUI", Private).Invoke(monitor, null);

            CollectionAssert.AreEqual(new[] { "72" }, shown);
            LogAssert.NoUnexpectedReceived();
        }

        [Test]
        public void AstroLeagueClockOffTheNetwork_ShowsItsOwnTime_AndSendsNoRpc()
        {
            var monitor = _go.AddComponent<AstroLeagueMatchMonitor>();
            typeof(TurnMonitor).GetField("onUpdateTurnMonitorDisplay", Private).SetValue(monitor, _display);
            monitor.ConfigureDuration(72f);

            var shown = new List<string>();
            _display.OnRaised += shown.Add;

            typeof(AstroLeagueMatchMonitor).GetMethod("UpdateDisplay", Private).Invoke(monitor, null);

            CollectionAssert.AreEqual(new[] { "1:12" }, shown);
            LogAssert.NoUnexpectedReceived();
        }

        [Test]
        public void ControllerDespawn_StopsEveryMonitor()
        {
            var controller = _go.AddComponent<TurnMonitorController>();
            var first = _go.AddComponent<CountingMonitor>();
            var second = _go.AddComponent<CountingMonitor>();
            typeof(TurnMonitorController).GetField("monitors", Private)
                .SetValue(controller, new List<TurnMonitor> { first, second });
            var running = typeof(TurnMonitorController).GetField("_isRunning", Private);
            running.SetValue(controller, true);

            controller.OnNetworkDespawn();

            Assert.AreEqual(1, first.Stops);
            Assert.AreEqual(1, second.Stops);
            Assert.IsFalse((bool)running.GetValue(controller), "the controller must stop polling for the turn's end");
        }
    }
}
