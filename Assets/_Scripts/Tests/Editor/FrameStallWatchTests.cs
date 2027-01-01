#if UNITY_EDITOR
using System.Linq;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B36 (Docs/PartySystem/BUGS.md): Unity Relay drops a host it has not heard from for ~10 s, and the
    /// transport only pings from the main thread, so a frame that freezes for seconds ends the session.
    /// The watch records such a frame while online, and a drop names the freeze it followed.
    /// </summary>
    [TestFixture]
    public class FrameStallWatchTests
    {
        double _clock;
        bool _online;

        [SetUp]
        public void SetUp()
        {
            _clock = 500;
            _online = true;
            FrameStallWatch.Now = () => _clock;
            FrameStallWatch.OnlineProvider = () => _online;
            FrameStallWatch.Reset();
            StallFrameMarkers.Sample = () => _markers;
            NetSessionRecorder.Now = () => _clock;
            NetSessionRecorder.Reset();
        }

        [TearDown]
        public void TearDown()
        {
            FrameStallWatch.Now = () => Time.realtimeSinceStartupAsDouble;
            // The real provider, not "offline": the editor keeps statics into the next Play when there is no domain
            // reload, and a provider left at false switched the stall record off in that Play (2026-11-21).
            FrameStallWatch.OnlineProvider = FrameStallWatch.NetworkIsListening;
            FrameStallWatch.Reset();
            StallFrameMarkers.Sample = null;
            StallFrameMarkers.Stop();
            NetSessionRecorder.Now = () => Time.realtimeSinceStartupAsDouble;
            NetSessionRecorder.Reset();
        }

        System.Collections.Generic.KeyValuePair<string, long>[] _markers =
            System.Array.Empty<System.Collections.Generic.KeyValuePair<string, long>>();

        static System.Collections.Generic.KeyValuePair<string, long> Ms(string name, double ms) =>
            new(name, (long)(ms * 1e6));

        string[] FrameMarks() => NetSessionRecorder.BuildRecord().lifecycle
            .Where(e => e.e == "stallFrame").Select(e => e.detail).ToArray();

        // Cleave, 2026-12-02: a 9.4 s editor-host frame was named only "Update.ScriptRunBehaviourUpdate 9340 ms".
        // Skim Race, 2026-12-28: an 11.8 s one still was, because Unity's real names (these, copied from the shared
        // Profiler captures) carry an assembly in front and " [Invoke]" behind.
        [TestCase("Update.ScriptRunBehaviourUpdate", "PlayerLoop", false, StallFrameMarkers.Kind.Engine)]
        [TestCase("GC.Collect", "GC", false, StallFrameMarkers.Kind.Engine)]
        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::CrystalRaceRing.LateUpdate() [Invoke]", "Scripts", false, StallFrameMarkers.Kind.None)]
        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::CrystalRaceRing.LateUpdate() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.ScriptCallback)]
        [TestCase("Assembly-CSharp.dll!::VisibilityFlushHost.LateUpdate() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.ScriptCallback)]
        [TestCase("FMODUnity.dll!FMODUnity::RuntimeManager.Update() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.ScriptCallback)]
        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::ImpactorBase.OnTriggerEnter() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.ScriptCallback)]
        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::Prism.Awake() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.LoadCallback)]
        [TestCase("KitText.OnEnable()", "Scripts", true, StallFrameMarkers.Kind.LoadCallback)]
        [TestCase("KitText.OnEnable()", "Scripts", false, StallFrameMarkers.Kind.None)]
        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::Prism.OnDestroy() [Invoke]", "Scripts", true, StallFrameMarkers.Kind.None)]
        [TestCase("Skimmer.FixedUpdate()", "Scripts", true, StallFrameMarkers.Kind.ScriptCallback)]
        [TestCase("CustomCameraController.LateUpdate", "Scripts", true, StallFrameMarkers.Kind.OwnMarker)]
        [TestCase("PrismRender.VisibilityFlush", "Scripts", true, StallFrameMarkers.Kind.OwnMarker)]
        [TestCase("PrismRender.VisibilityFlush", "Scripts", false, StallFrameMarkers.Kind.None)]
        [TestCase("Inl_UniversalRenderTotal", "Scripts", true, StallFrameMarkers.Kind.None)]
        [TestCase("Some.EngineMarker", "Render", true, StallFrameMarkers.Kind.None)]
        [TestCase("JobHandle.Complete", "Jobs", true, StallFrameMarkers.Kind.Wait)]
        [TestCase("", "Scripts", true, StallFrameMarkers.Kind.None)]
        public void Markers_AreRecordedByKind(string marker, string category, bool includeScripts, object kind)
        {
            Assert.AreEqual(kind, StallFrameMarkers.Classify(marker, category, includeScripts));
        }

        [TestCase("Assembly-CSharp.dll!CosmicShore.Gameplay::CrystalRaceRing.LateUpdate() [Invoke]", "CrystalRaceRing.LateUpdate()")]
        [TestCase("Assembly-CSharp.dll!::VisibilityFlushHost.LateUpdate() [Invoke]", "VisibilityFlushHost.LateUpdate()")]
        [TestCase("Loose.Update() [Invoke]", "Loose.Update()")]
        [TestCase("PrismRender.VisibilityFlush", "PrismRender.VisibilityFlush")]
        public void AMark_NamesTheScriptWithoutUnitysDecoration(string marker, string shown)
        {
            Assert.AreEqual(shown, StallFrameMarkers.DisplayName(marker));
        }

        [Test]
        public void AScriptFreeze_SaysWhenNoScriptMarkerNamesIt()
        {
            Frame(0.02);
            // The 28 Dec 2026 record, word for word.
            _markers = new[] { Ms("PlayerLoop", 11836), Ms("PreLateUpdate.ScriptRunBehaviourLateUpdate", 11761), Ms("FloraGrowthPump.LateUpdate", 700) };
            Frame(11.8);
            _markers = System.Array.Empty<System.Collections.Generic.KeyValuePair<string, long>>();
            Frame(0.02);
            StringAssert.Contains("no script marker named most of it (recording engine 0, waits 0, script callbacks 0, our own markers 0)",
                FrameMarks().Single());
        }

        [TestCase("PrismRender.VisibilityFlush")]
        [TestCase("CrystalRaceRing.LateUpdate()")]
        public void AScriptFreeze_IsNamedByItsScript(string script)
        {
            Frame(0.02);
            _markers = new[] { Ms("PlayerLoop", 11836), Ms("PreLateUpdate.ScriptRunBehaviourLateUpdate", 11761), Ms(script, 11700) };
            Frame(11.8);
            _markers = System.Array.Empty<System.Collections.Generic.KeyValuePair<string, long>>();
            Frame(0.02);
            Assert.AreEqual($"PlayerLoop 11836 ms; PreLateUpdate.ScriptRunBehaviourLateUpdate 11761 ms | scripts: {script} 11700 ms",
                FrameMarks().Single());
        }

        /// <summary>A real recorder on a marker of our own: the path that does not depend on Unity's naming.</summary>
        [Test]
        public void OurOwnMarkers_AreFoundByTheRecorders()
        {
            var marker = new Unity.Profiling.ProfilerMarker("FrameStallWatchTests.Probe");
            using (marker.Auto()) { }
            StallFrameMarkers.EnsureStarted();
            StringAssert.DoesNotContain("our own markers 0", StallFrameMarkers.Census());
        }

        [Test]
        public void AStall_IsNamedByTheMarkersItSpentItsTimeIn_OneFrameLater()
        {
            Frame(0.02);
            // The frame that ended at the stall held the scene load; the next one finished the destroy.
            _markers = new[] { Ms("PlayerLoop", 8000), Ms("Loading.UpdatePreloading", 6000), Ms("Destroy", 900), Ms("Instantiate", 5) };
            Frame(9.0, "Menu_Main");
            Assert.IsEmpty(FrameMarks(), "the stall's own frame is not complete when it is noticed");

            _markers = new[] { Ms("PlayerLoop", 30), Ms("Destroy", 2500) };
            Frame(0.03, "Menu_Main");
            CollectionAssert.AreEqual(
                new[] { "PlayerLoop 8030 ms; Loading.UpdatePreloading 6000 ms; Destroy 3400 ms" },
                FrameMarks(), "the two frames the stall spans, added, longest first, small ones left out");

            Frame(0.02);
            Assert.AreEqual(1, FrameMarks().Length, "one mark per stall");
        }

        // The return to the menu, 2026-12: twenty recorded freezes named only the engine's nested containers, because each
        // script's Start was far below 5% of the frame.
        [Test]
        public void AStall_NamesItsLargestScripts_AfterTheEnginesContainers()
        {
            Frame(0.02);
            _markers = new[]
            {
                Ms("PlayerLoop", 4600), Ms("EarlyUpdate.UpdatePreloading", 3100), Ms("EarlyUpdate.ScriptRunDelayedStartupFrame", 980),
                Ms("ScreenSwitcher.Start()", 40), Ms("ArcadeExploreView.Start()", 120), Ms("KitText.OnEnable()", 60), Ms("CreditsModal.Start()", 4),
            };
            Frame(4.7);
            _markers = System.Array.Empty<System.Collections.Generic.KeyValuePair<string, long>>();
            Frame(0.02);
            CollectionAssert.AreEqual(
                new[] { "PlayerLoop 4600 ms; EarlyUpdate.UpdatePreloading 3100 ms; EarlyUpdate.ScriptRunDelayedStartupFrame 980 ms" +
                        " | scripts: ArcadeExploreView.Start() 120 ms; KitText.OnEnable() 60 ms; ScreenSwitcher.Start() 40 ms" },
                FrameMarks(), "scripts are ranked among themselves; one under 10 ms is left out");
        }

        [Test]
        public void ReadingOneFrameForTheLoadReport_LeavesTheStallBeingFoldedAlone()
        {
            Frame(0.02);
            _markers = new[] { Ms("PlayerLoop", 4600) };
            Frame(4.7);
            Assert.AreEqual("PlayerLoop 4600 ms", StallFrameMarkers.ReadLastFrame(4.7));
            _markers = new[] { Ms("PlayerLoop", 30) };
            Frame(0.03);
            CollectionAssert.AreEqual(new[] { "PlayerLoop 4630 ms" }, FrameMarks());
        }

        [Test]
        public void NoStall_ReadsNoMarkers()
        {
            int reads = 0;
            StallFrameMarkers.Sample = () => { reads++; return _markers; };
            for (int i = 0; i < 5; i++) Frame(0.5);
            Assert.AreEqual(0, reads, "ordinary frames cost nothing");
            Assert.IsEmpty(FrameMarks());
        }

        double Frame(double seconds, string scene = "Menu_Main")
        {
            _clock += seconds;
            return FrameStallWatch.ObserveFrame(scene);
        }

        string[] Stalls() => NetSessionRecorder.BuildRecord().lifecycle
            .Where(e => e.e == "stall").Select(e => e.detail).ToArray();

        [Test]
        public void AFrozenFrameOnline_IsRecordedWithItsScene()
        {
            Frame(0, "MinigameBloomrush");
            Assert.AreEqual(0, Frame(0.29, "MinigameBloomrush"), "a slow frame (Bloomrush ran at 290 ms) is not a stall");
            Assert.AreEqual(12.5, Frame(12.5, "MinigameBloomrush"), 1e-9);
            CollectionAssert.AreEqual(new[] { "12.5s in MinigameBloomrush" }, Stalls());
            Assert.AreEqual(12.5, FrameStallWatch.LongestStallSeconds, 1e-9);
        }

        [Test]
        public void AStall_IsFollowedByWhatTheMachineWasDoing()
        {
            FrameStallWatch.ContextProvider = () => "focused no; async prism clones waiting 1";
            try
            {
                Frame(0);
                Frame(39.6);
                var context = NetSessionRecorder.BuildRecord().lifecycle.Where(e => e.e == "stallContext").Select(e => e.detail).ToArray();
                CollectionAssert.AreEqual(new[] { "focused no; async prism clones waiting 1" }, context,
                    "the 30 Oct freezes said only '39.6s in Menu_Main'");
                Frame(0.016);
                Assert.AreEqual(1, NetSessionRecorder.BuildRecord().lifecycle.Count(e => e.e == "stallContext"), "only stalls carry it");
            }
            finally { FrameStallWatch.ContextProvider = FrameStallWatch.DescribeContext; }
        }

        [Test]
        public void AsyncClonesInFlight_AreCountedAndNeverGoNegative()
        {
            FrameStallWatch.BeginAsyncClone();
            FrameStallWatch.BeginAsyncClone();
            FrameStallWatch.EndAsyncClone();
            StringAssert.Contains("async prism clones waiting 1", FrameStallWatch.DescribeContext());
            FrameStallWatch.EndAsyncClone();
            FrameStallWatch.EndAsyncClone();
            StringAssert.Contains("async prism clones waiting 0", FrameStallWatch.DescribeContext());

            // B45, 2026-12-22: the context also says whether the editor was filming the match (Unity Recorder).
            StringAssert.Contains("match video filming no", FrameStallWatch.DescribeContext());
            FrameStallWatch.VideoCaptureRunning = true;
            try { StringAssert.Contains("match video filming yes", FrameStallWatch.DescribeContext()); }
            finally { FrameStallWatch.VideoCaptureRunning = false; }
        }

        [Test]
        public void AFreezeAcrossASceneChange_NamesTheSceneItStartedIn()
        {
            Frame(0, "MinigameBloomrush");
            Frame(11.0, "Menu_Main");
            CollectionAssert.AreEqual(new[] { "11.0s in MinigameBloomrush, ending in Menu_Main" }, Stalls(),
                "the teardown froze, not the menu it led to");
        }

        [Test]
        public void AFreezeOffline_IsNotRecorded()
        {
            Frame(0);
            _online = false;
            Assert.AreEqual(0, Frame(20), "no Relay to lose (negative control)");
            Assert.IsEmpty(Stalls());
        }

        [Test]
        public void TheFirstFrameOfAPlay_IsNotAStall()
        {
            _clock += 100;
            Assert.AreEqual(0, FrameStallWatch.ObserveFrame("Bootstrap"), "no previous frame to measure from");
        }

        [Test]
        public void ADrop_NamesTheFreezeItFollowed_ForThirtySeconds()
        {
            Frame(0);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.DescribeRecentStall());
            Frame(11.0, "Menu_Main");
            _clock += 2.9;
            Assert.AreEqual("after a 11.0 s freeze 2.9 s earlier", FrameStallWatch.DescribeRecentStall(),
                "the owner's drops came ~3 s after the teardown");
            _clock += 40;
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.DescribeRecentStall(), "an old freeze is not blamed");
        }

        [Test]
        public void ADrop_NamesTheLongestRecentFreeze_NotTheLatest()
        {
            // A recorded drop read "after a 3.2 s freeze" and hid the 21.1 s one (B36).
            Frame(0);
            Frame(21.1);
            Frame(7.6);
            Frame(3.2);
            _clock += 3.5;
            Assert.AreEqual("after a 21.1 s freeze 14.3 s earlier", FrameStallWatch.DescribeRecentStall());

            _clock += 17;
            Assert.AreEqual("after a 7.6 s freeze 23.7 s earlier", FrameStallWatch.DescribeRecentStall(),
                "the 21.1 s freeze ended more than 30 s ago, so the longest one left is named");
        }

        [Test]
        public void EqualFreezes_NameTheLaterOne()
        {
            Frame(0);
            Frame(11.0);
            Frame(11.0);
            _clock += 2.0;
            Assert.AreEqual("after a 11.0 s freeze 2.0 s earlier", FrameStallWatch.DescribeRecentStall());
        }

        /// <summary>Ordinary half-second frames, so time passes without a stall.</summary>
        void Wait(double seconds)
        {
            for (double t = 0; t < seconds; t += 0.5) Frame(0.5);
        }

        [TestCase(40.0, 12.0, 1.0, "after a 12.0 s freeze 1.0 s earlier")]
        [TestCase(35.0, 15.0, 0.0, "after a 15.0 s freeze 0.0 s earlier")]
        public void ASecondDrop_NamesItsOwnFreeze_NotTheLongerOneBeforeTheFirstDrop(
            double first, double second, double beforeDrop, string expected)
        {
            Frame(0);
            Frame(first);
            Wait(2);
            StringAssert.StartsWith($"after a {(int)first}.0 s freeze", FrameStallWatch.RecordRelayDrop());

            Wait(8); // hosted again
            Frame(second);
            Wait(beforeDrop);
            Assert.Less(2 + 8 + second + beforeDrop, FrameStallWatch.BLAME_WINDOW_SECONDS,
                "the first freeze is still in the window, so only the first drop rules it out");
            Assert.AreEqual(expected, FrameStallWatch.RecordRelayDrop());
        }

        [Test]
        public void RepeatedReports_AreOneDrop_MeasuredFromTheFirst()
        {
            Frame(0);
            Frame(20);
            Wait(1);
            const string answer = "after a 20.0 s freeze 1.0 s earlier";
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop());
            Wait(2);
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop(), "2 s after the first report");
            Wait(2);
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop(), "4 s after the first report");
            Wait(2);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.RecordRelayDrop(),
                "6 s after the first report is a new drop, though only 2 s after the last repeat");
        }

        [Test]
        public void AReportExactlyFiveSecondsAfterTheFirst_IsTheSameDrop()
        {
            Frame(0);
            Frame(20);
            string answer = FrameStallWatch.RecordRelayDrop();
            Assert.AreEqual("after a 20.0 s freeze 0.0 s earlier", answer);
            Wait(FrameStallWatch.SAME_DROP_SECONDS);
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop());
            Wait(0.5);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.RecordRelayDrop(), "past 5 s it is a new drop");
        }

        [Test]
        public void AFreezeThatEndsExactlyAtADrop_BelongsToThatDropOnly()
        {
            Frame(0);
            Frame(20);
            Assert.AreEqual("after a 20.0 s freeze 0.0 s earlier", FrameStallWatch.RecordRelayDrop());
            Wait(10);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.RecordRelayDrop());
        }

        [Test]
        public void AFreezeThatEndsAfterTheFirstReport_IsLeftForTheNextDrop()
        {
            Frame(0);
            Wait(1);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.RecordRelayDrop());
            Frame(4); // under way at the first report, over 4 s after it
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.RecordRelayDrop(), "a repeat keeps the first answer");
            Wait(2);
            Assert.AreEqual("after a 4.0 s freeze 2.0 s earlier", FrameStallWatch.RecordRelayDrop());
        }

        [Test]
        public void ARepeat_KeepsAFreezeThatHasSinceLeftTheWindow()
        {
            Frame(0);
            Frame(10);
            Wait(28);
            const string answer = "after a 10.0 s freeze 28.0 s earlier";
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop());
            Frame(4.5); // ends 32.5 s after the first freeze, and its record clears out old ones
            Assert.AreEqual(answer, FrameStallWatch.RecordRelayDrop());
        }

        [Test]
        public void AFreezeThatEndedExactlyThirtySecondsAgo_StillCounts()
        {
            Frame(0);
            Frame(10);
            Wait(FrameStallWatch.BLAME_WINDOW_SECONDS);
            Assert.AreEqual("after a 10.0 s freeze 30.0 s earlier", FrameStallWatch.DescribeRecentStall());
            Wait(0.5);
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.DescribeRecentStall());
        }

        [Test]
        public void ReadingTheAnswer_RecordsNoDrop()
        {
            Frame(0);
            Frame(20);
            Wait(1);
            for (int i = 0; i < 3; i++)
                Assert.AreEqual("after a 20.0 s freeze 1.0 s earlier", FrameStallWatch.DescribeRecentStall());
            Wait(10);
            Assert.AreEqual("after a 20.0 s freeze 11.0 s earlier", FrameStallWatch.RecordRelayDrop(),
                "the reads were not drops");
            Assert.AreEqual("after a 20.0 s freeze 11.0 s earlier", FrameStallWatch.DescribeRecentStall(),
                "a read just after the drop gives its answer");
        }

        [Test]
        public void ANewPlay_ForgetsTheLastPlaysDrop()
        {
            Frame(0);
            Frame(11.0);
            FrameStallWatch.RecordRelayDrop();
            FrameStallWatch.Reset();
            Frame(0);
            Frame(4.0); // 4 s after the old drop: if it were remembered, this would be its repeat
            Assert.AreEqual("after a 4.0 s freeze 0.0 s earlier", FrameStallWatch.RecordRelayDrop());
        }

        [Test]
        public void ANewPlay_ForgetsTheLastPlaysFreezes()
        {
            Frame(0);
            Frame(11.0);
            FrameStallWatch.Reset();
            Assert.AreEqual("no freeze in the last 30 s", FrameStallWatch.DescribeRecentStall(), "statics outlive a Play here");
        }

        [Test]
        public void TheRelayRiskLine_SitsUnderTheRelayTimeout()
        {
            Assert.Less(FrameStallWatch.RELAY_RISK_SECONDS, 10.0, "Unity Relay drops after ~10 s of silence");
            Assert.Less(FrameStallWatch.STALL_SECONDS, FrameStallWatch.RELAY_RISK_SECONDS);
        }
    }
}
#endif
