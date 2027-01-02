#if UNITY_EDITOR
using System;
using CosmicShore.Editor;
using NUnit.Framework;
using Decision = CosmicShore.Editor.TestPurposeRules.Decision;

namespace CosmicShore.Tests
{
    /// <summary>
    /// When the Replay Uploader may take Play mode by itself (2026-12-19: with the Play-time picker's "Ask every Play"
    /// off, two editors kept entering Play on their own to render a backlog of replay videos, and stopping Play only
    /// started the next one). The rules are pure; the stop itself (SessionState, play-mode events) is on
    /// Docs/UNITY_VERIFICATION_CHECKLIST.md.
    /// </summary>
    [TestFixture]
    public class ReplayUploaderAutoRenderTests
    {
        static readonly DateTime PlayBegan = new(2026, 12, 19, 10, 0, 0, DateTimeKind.Utc);

        [Test]
        public void AnEditorThatWasNeverSetUp_NeverRendersByItself()
        {
            Assert.IsFalse(ReplayUploadPump.AutoRenderAfterPlay(renderVideoAfterPlay: true, configured: false),
                "no server and key: the video could not be uploaded, so Play mode is not taken for it");
            Assert.IsFalse(ReplayUploadPump.AutoRenderAfterPlay(renderVideoAfterPlay: false, configured: true));
            Assert.IsTrue(ReplayUploadPump.AutoRenderAfterPlay(renderVideoAfterPlay: true, configured: true));
        }

        [Test]
        public void AMatchIsFilmedLive_OnlyWhereTheVideoCanBeUploaded_AndTheGpuHasRoom()
        {
            Assert.IsTrue(ReplayLiveRecorder.RecordsLive(true, configured: true, renderAfterPlay: true, integratedGpu: false));
            Assert.IsFalse(ReplayLiveRecorder.RecordsLive(true, configured: false, renderAfterPlay: true, integratedGpu: false),
                "no server and key: the video could never be uploaded");
            Assert.IsFalse(ReplayLiveRecorder.RecordsLive(true, configured: true, renderAfterPlay: true, integratedGpu: true),
                "built-in graphics: the replay is rendered after Play instead");
            Assert.IsTrue(ReplayLiveRecorder.RecordsLive(true, configured: true, renderAfterPlay: false, integratedGpu: true),
                "nothing would render it afterwards, so the live recording is the only video");
            Assert.IsFalse(ReplayLiveRecorder.RecordsLive(false, configured: true, renderAfterPlay: true, integratedGpu: false));
        }

        // B45, 2026-12-22: Tollway ran at 11-14 fps while filmed on a tester's editor and froze 82.5 s and 142.2 s in the
        // GPU read-back 11 and 15 s after the film started; Relay dropped the session both times.
        [Test]
        public void ASlowMatch_StopsItsLiveVideo_BeforeTheFreeze()
        {
            var floor = new LiveVideoFrameFloor();
            floor.Begin(now: 100.0);
            int frame = 0;
            bool stood = false;
            double stoodAt = 0;
            for (double t = 100.0; t < 111.0 && !stood; t += 0.078)   // 78 ms a frame, about 13 fps
            {
                stood = floor.Observe(t, frame++, minFps: 20f);
                stoodAt = t;
            }
            Assert.IsTrue(stood, "13 fps is under the 20 fps floor");
            Assert.Less(stoodAt - 100.0, 6.0, "the grace and one window: well before the freezes at 11 and 15 s");
            Assert.That(floor.LastFps, Is.EqualTo(12.8).Within(0.5));
        }

        [Test]
        public void AMatchThatHoldsItsFrameRate_KeepsItsLiveVideo()
        {
            var floor = new LiveVideoFrameFloor();
            floor.Begin(now: 0.0);
            int frame = 0;
            for (double t = 0.0; t < 60.0; t += 1.0 / 45.0)
                Assert.IsFalse(floor.Observe(t, frame++, minFps: 20f), "45 fps holds the floor");
        }

        [Test]
        public void OneSlowFrame_AndTheLoadAtTheStart_DecideNothing()
        {
            var floor = new LiveVideoFrameFloor();
            floor.Begin(now: 0.0);
            int frame = 0;
            // The first two seconds are a slide show (the match's own load): inside the grace.
            for (double t = 0.0; t < LiveVideoFrameFloor.GraceSeconds; t += 0.5)
                Assert.IsFalse(floor.Observe(t, frame++, minFps: 20f));
            // Then 60 fps with one frame of a full second in the middle of a window.
            double now = LiveVideoFrameFloor.GraceSeconds;
            for (int i = 0; i < 600; i++)
            {
                now += i == 90 ? 1.0 : 1.0 / 60.0;
                Assert.IsFalse(floor.Observe(now, frame++, minFps: 20f), "a window's average, not its worst frame");
            }
        }

        [Test]
        public void AFloorOfZero_NeverStops_AndAPauseStartsTheCountAgain()
        {
            var off = new LiveVideoFrameFloor();
            off.Begin(0.0);
            int frame = 0;
            for (double t = 0.0; t < 30.0; t += 0.5) Assert.IsFalse(off.Observe(t, frame++, minFps: 0f));

            // A paused editor draws nothing for a minute; the recorder calls Begin while paused, so the pause is not a window.
            var floor = new LiveVideoFrameFloor();
            floor.Begin(0.0);
            frame = 0;
            for (double t = 0.0; t < 10.0; t += 1.0 / 60.0) floor.Observe(t, frame++, 20f);
            floor.Begin(70.0);
            for (double t = 70.0; t < 80.0; t += 1.0 / 60.0)
                Assert.IsFalse(floor.Observe(t, frame++, 20f), "60 fps after the pause");
        }

        [Test]
        public void OnlyTheReplaysOfThePlayTestThatEnded_WaitForARender()
        {
            Assert.IsTrue(ReplayUploadQueue.WaitsForRender(true, hasVideo: false, PlayBegan.AddMinutes(3), PlayBegan));
            Assert.IsFalse(ReplayUploadQueue.WaitsForRender(true, hasVideo: false, PlayBegan.AddDays(-2), PlayBegan),
                "a backlog replay is queued without a video; it never takes Play mode by itself");
            Assert.IsFalse(ReplayUploadQueue.WaitsForRender(true, hasVideo: true, PlayBegan.AddMinutes(3), PlayBegan),
                "the live recording already made its video");
            Assert.IsFalse(ReplayUploadQueue.WaitsForRender(false, hasVideo: false, PlayBegan.AddMinutes(3), PlayBegan));
        }

        [Test]
        public void ByHand_EveryReplayWithoutAVideoWaits()
        {
            Assert.IsTrue(ReplayUploadQueue.WaitsForRender(true, hasVideo: false, PlayBegan.AddDays(-2), waitOnlySinceUtc: null),
                "Sync local footage and Upload all were asked for by a person: no time limit");
        }

        [Test]
        public void ThePickerLeavesARenderPlayAlone_WithAskEveryPlayOnOrOff()
        {
            // TestPurposePicker passes ReplayVideoRenderer.IsBusy as an automated run.
            Assert.AreEqual(Decision.LeaveAlone, TestPurposeRules.Decide(false, automatedRun: true, false, false, true, askEveryPlay: true));
            Assert.AreEqual(Decision.LeaveAlone, TestPurposeRules.Decide(false, automatedRun: true, false, false, true, askEveryPlay: false));
        }
    }
}
#endif
