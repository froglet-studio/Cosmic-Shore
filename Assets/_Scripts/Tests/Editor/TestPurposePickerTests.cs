#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Editor;
using CosmicShore.Utility;
using NUnit.Framework;
using Decision = CosmicShore.Editor.TestPurposeRules.Decision;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Play-time test-purpose picker (2026-12-04): when it asks, what each choice does to the log channels, and the
    /// label on the run's record.
    /// </summary>
    [TestFixture]
    public class TestPurposePickerTests
    {
        static Decision Decide(bool batch = false, bool automated = false, bool answered = false, bool clone = false,
            bool focused = true, bool askEvery = true) =>
            TestPurposeRules.Decide(batch, automated, answered, clone, focused, askEvery);

        [Test]
        public void AFocusedPlayPress_Asks()
        {
            Assert.AreEqual(Decision.Ask, Decide());
        }

        [Test]
        public void AutomatedRuns_AreNeverTouched()
        {
            Assert.AreEqual(Decision.LeaveAlone, Decide(batch: true), "batch mode: CI, the look sheet, Compute");
            Assert.AreEqual(Decision.LeaveAlone, Decide(automated: true), "a launcher marked the Play as an AI test");
            Assert.AreEqual(Decision.LeaveAlone, Decide(automated: true, answered: true));
        }

        [Test]
        public void TheseReuseTheLastChoice_WithoutAsking()
        {
            Assert.AreEqual(Decision.UseLast, Decide(answered: true), "SceneBootstrapper restarting the same press");
            Assert.AreEqual(Decision.UseLast, Decide(clone: true), "an MPPM virtual player follows the main editor");
            Assert.AreEqual(Decision.UseLast, Decide(focused: false), "a script or the CLI pressed Play");
            Assert.AreEqual(Decision.UseLast, Decide(askEvery: false));
        }

        [Test]
        public void Channels_AddKeepOrReplaceTheLoggingWindows()
        {
            var window = CSLogChannel.Ecology;
            var mp = TestPurposeProfilesSO.FindIn(null, TestPurpose.Multiplayer);
            var on = TestPurposeRules.ChannelsFor(mp, window);
            Assert.IsTrue(on.HasFlag(CSLogChannel.Party) && on.HasFlag(CSLogChannel.NetworkFlow) &&
                          on.HasFlag(CSLogChannel.ArcadeMatch) && on.HasFlag(CSLogChannel.Boot),
                "the channels Dragun's machine had off on 3 Dec");
            Assert.IsTrue(on.HasFlag(CSLogChannel.Ecology), "the Logging window's own stay on");

            Assert.AreEqual(CSLogChannel.None,
                TestPurposeRules.ChannelsFor(TestPurposeProfilesSO.FindIn(null, TestPurpose.Performance), window),
                "a performance run logs nothing extra");
            Assert.AreEqual(window,
                TestPurposeRules.ChannelsFor(TestPurposeProfilesSO.FindIn(null, TestPurpose.JustPlaying), window));
        }

        [Test]
        public void Release_RecompilesOnlyFromDebug()
        {
            Assert.IsTrue(TestPurposeRules.NeedsRecompile(releaseTicked: true, editorInDebug: true));
            Assert.IsFalse(TestPurposeRules.NeedsRecompile(releaseTicked: true, editorInDebug: false));
            Assert.IsFalse(TestPurposeRules.NeedsRecompile(releaseTicked: false, editorInDebug: true), "unticked never switches back to Debug");
        }

        [Test]
        public void EveryChoice_HasOneBuiltInRow_WithItsOwnTag()
        {
            var purposes = (TestPurpose[])Enum.GetValues(typeof(TestPurpose));
            var rows = TestPurposeProfilesSO.Defaults;
            CollectionAssert.AreEquivalent(purposes, rows.Select(r => r.Purpose));
            Assert.AreEqual(rows.Length, rows.Select(r => r.Tag).Distinct().Count());
            Assert.IsTrue(rows.All(r => !string.IsNullOrEmpty(r.Label) && !string.IsNullOrEmpty(r.Tag)));
            Assert.IsTrue(TestPurposeProfilesSO.FindIn(null, TestPurpose.Performance).WantsRelease);
            Assert.IsTrue(TestPurposeProfilesSO.FindIn(null, TestPurpose.Multiplayer).OpenMultiplayerOverlay);
            Assert.IsTrue(TestPurposeProfilesSO.FindIn(null, TestPurpose.AIs).OpenAIDiagnose);
        }

        [Test]
        public void AnAssetRow_WinsOverTheBuiltInOne_AndAMissingRowFallsBack()
        {
            var edited = new List<TestPurposeProfile>
            {
                new() { Purpose = TestPurpose.Vessels, Label = "Hulls", Tag = "hulls", Channels = CSLogChannel.Audio },
            };
            Assert.AreEqual("hulls", TestPurposeProfilesSO.FindIn(edited, TestPurpose.Vessels).Tag);
            Assert.AreEqual("ai", TestPurposeProfilesSO.FindIn(edited, TestPurpose.AIs).Tag);
        }

        [Test]
        public void TheRun_IsMarkedFirstOnTheTestLog()
        {
            NetSessionRecorder.Reset();
            TestPurposeRun.Begin("multiplayer");
            var first = NetSessionRecorder.BuildRecord().lifecycle[0];
            Assert.AreEqual("testPurpose", first.e);
            Assert.AreEqual("multiplayer", first.detail);
            Assert.AreEqual("multiplayer", TestPurposeRun.Current);

            NetSessionRecorder.Reset();
            TestPurposeRun.Begin("");
            Assert.AreEqual(0, NetSessionRecorder.EventCount, "an unasked run marks nothing");
            NetSessionRecorder.Reset();
        }
    }
}
#endif
