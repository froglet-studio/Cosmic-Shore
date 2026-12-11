#if UNITY_EDITOR
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B60 (Docs/PartySystem/BUGS.md): a client the host already dropped kept sending for the transport's 10 s
    /// timeout, and Relay answered each packet "not connected" (811 and 803 errors in the two recorded cases).
    /// The watch reports the drop once, after a few errors, so the client leaves at once.
    /// </summary>
    [TestFixture]
    public class RelayNotConnectedWatchTests
    {
        double _clock;

        [SetUp]
        public void SetUp()
        {
            _clock = 100;
            RelayNotConnectedWatch.Now = () => _clock;
            RelayNotConnectedWatch.Reset();
        }

        [TearDown]
        public void TearDown()
        {
            RelayNotConnectedWatch.Now = RelayNotConnectedWatch.StopwatchSeconds;
            RelayNotConnectedWatch.Reset();
        }

        void Errors(int count, double secondsApart = 0.0125)
        {
            for (int i = 0; i < count; i++)
            {
                RelayNotConnectedWatch.Observe();
                _clock += secondsApart;
            }
        }

        [Test]
        public void OnlyTheExactRelayErrorLineCounts()
        {
            Assert.IsTrue(RelayNotConnectedWatch.IsRelayNotConnected(
                "Received error message from Relay: not connected.", LogType.Error));
            Assert.IsFalse(RelayNotConnectedWatch.IsRelayNotConnected(
                "Received error message from Relay: not connected.", LogType.Warning), "our own warning that quotes it");
            Assert.IsFalse(RelayNotConnectedWatch.IsRelayNotConnected(
                "Received error message from Relay: player timed out due to inactivity.", LogType.Error));
            Assert.IsFalse(RelayNotConnectedWatch.IsRelayNotConnected(null, LogType.Error));
        }

        [Test]
        public void TheLineIsTheOneTheTransportPackageLogs()
        {
            // The only signal Unity Transport gives for Relay error 5 is this log line. If a package change rewords
            // it, the watch goes quiet without an error; this fails instead.
            var source = AssetDatabase.LoadAssetAtPath<MonoScript>(
                "Packages/com.unity.transport/Runtime/Relay/Messages/RelayMessageError.cs");
            Assert.IsNotNull(source, "Unity Transport's RelayMessageError.cs moved: find where Relay error 5 is logged now");
            StringAssert.Contains("Debug.LogError(\"" + RelayNotConnectedWatch.RELAY_NOT_CONNECTED_ERROR + "\")", source.text);
        }

        [Test]
        public void AFloodReportsTheDropOnce()
        {
            Errors(RelayNotConnectedWatch.TRIGGER_COUNT - 1);
            Assert.IsFalse(RelayNotConnectedWatch.TryConsumeDrop(), "one short of the count");

            Errors(1);
            Assert.IsTrue(RelayNotConnectedWatch.TryConsumeDrop());
            Assert.IsFalse(RelayNotConnectedWatch.TryConsumeDrop(), "consumed");

            // The recorded floods: about 80 a second for 10 s. All of it is the same drop.
            Errors(800);
            Assert.IsFalse(RelayNotConnectedWatch.TryConsumeDrop(), "the rest of the flood is the drop already reported");
        }

        [Test]
        public void ScatteredErrorsReportNothing()
        {
            // One stray answer now and then (a packet that crossed a guest's leave) is not a drop.
            for (int i = 0; i < 10; i++)
            {
                Errors(1);
                _clock += RelayNotConnectedWatch.WINDOW_SECONDS + 0.5;
            }
            Assert.IsFalse(RelayNotConnectedWatch.TryConsumeDrop());
        }

        [Test]
        public void ALaterDropIsReportedAgain_AfterTheErrorsStopped()
        {
            Errors(50);
            Assert.IsTrue(RelayNotConnectedWatch.TryConsumeDrop());

            _clock += RelayNotConnectedWatch.QUIET_SECONDS + 1;
            Errors(RelayNotConnectedWatch.TRIGGER_COUNT);
            Assert.IsTrue(RelayNotConnectedWatch.TryConsumeDrop(), "a second Play or a second party must not find the watch spent");
        }

        [Test]
        public void ResetForgetsAnUnconsumedDrop()
        {
            Errors(50);
            RelayNotConnectedWatch.Reset();
            Assert.IsFalse(RelayNotConnectedWatch.TryConsumeDrop(), "a drop from the previous Play is not acted on in the next");
        }

        [TestCase(true, true, false, true, TestName = "A connected client was dropped")]
        [TestCase(true, true, true, false, TestName = "A host stays: the error is about a guest that left")]
        [TestCase(false, false, false, false, TestName = "Nothing is running: nothing to leave")]
        [TestCase(false, true, false, false, TestName = "Already shut down: nothing to leave")]
        public void OnlyAConnectedClientLeaves(bool listening, bool isClient, bool isServer, bool expected)
        {
            Assert.AreEqual(expected, RelayNotConnectedWatch.MeansThisClientWasDropped(listening, isClient, isServer));
        }
    }
}
#endif
