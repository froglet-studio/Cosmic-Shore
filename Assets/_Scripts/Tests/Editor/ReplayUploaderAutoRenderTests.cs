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
