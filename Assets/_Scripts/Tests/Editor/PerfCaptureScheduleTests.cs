using System.Collections.Generic;
using CosmicShore.Utility.PerformanceBenchmark;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// When a play test records itself (<see cref="PerfCaptureSchedule"/>, shared by the Editor's auto-capture and a
    /// development build's): the lava lamp at one, four and eight minutes, any other scene once.
    /// </summary>
    [TestFixture]
    public class PerfCaptureScheduleTests
    {
        static (string label, float after) Take(HashSet<string> taken, string scene, string record, float recordAfter, string suffix)
        {
            Assert.IsTrue(PerfCaptureSchedule.Next(taken, scene, record, recordAfter, suffix, out string label, out float after));
            taken.Add(PerfCaptureSchedule.Key(scene, label));
            return (label, after);
        }

        [Test]
        public void LongRecord_IsTakenAtOneMinute_ThenFour_ThenItsOwnTime()
        {
            var taken = new HashSet<string>();
            Assert.AreEqual(("S2-1min-debug", 60f), Take(taken, "Menu_Main", "S2", 480f, "-debug"));
            Assert.AreEqual(("S2-4min-debug", 240f), Take(taken, "Menu_Main", "S2", 480f, "-debug"));
            Assert.AreEqual(("S2-debug", 480f), Take(taken, "Menu_Main", "S2", 480f, "-debug"));
            Assert.IsFalse(PerfCaptureSchedule.Next(taken, "Menu_Main", "S2", 480f, "-debug", out string done, out _));
            Assert.AreEqual("S2-debug", done, "the status line names the record once every stage is taken");
        }

        [Test]
        public void ShortRecord_HasNoEarlyStage()
        {
            var taken = new HashSet<string>();
            Assert.AreEqual(("SkimRace", 90f), Take(taken, "MinigameSkimRace", "SkimRace", 90f, ""));
            Assert.IsFalse(PerfCaptureSchedule.Next(taken, "MinigameSkimRace", "SkimRace", 90f, "", out _, out _));
            Assert.IsFalse(PerfCaptureSchedule.IsEarly("SkimRace", "SkimRace", ""));
            Assert.IsTrue(PerfCaptureSchedule.IsEarly("S2-1min", "S2", ""));
        }

        [Test]
        public void ADebugRecord_DoesNotSpendTheReleaseOne()
        {
            var taken = new HashSet<string>();
            Take(taken, "MinigameSkimRace", "SkimRace", 90f, "-debug");
            Assert.AreEqual(("SkimRace", 90f), Take(taken, "MinigameSkimRace", "SkimRace", 90f, ""),
                "a switch to Release mid-session still gets its own record");
        }

        [Test]
        public void ABuild_RecordsTheLavaLampAsS2_AndOtherScenesByName()
        {
            Assert.AreEqual(("S2", 480f), PlayerPerfAutoCapture.Target("Menu_Main"));
            Assert.AreEqual(("MinigameRegatta", PerfCaptureSchedule.DefaultAfterSeconds), PlayerPerfAutoCapture.Target("MinigameRegatta"));
        }
    }
}
