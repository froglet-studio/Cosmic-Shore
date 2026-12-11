#if UNITY_EDITOR
using System.IO;
using CosmicShore.Core;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Automated runs tag their analytics ai-test (Yash, 2026-12-02; Docs/Compute/README.md section 21).
    ///
    /// WHY THIS MATTERS:
    /// 1. A PERSON'S PLAY IS NEVER TAGGED: no runner argument and no editor mark means no classification at all.
    /// 2. EVERY RUNNER'S OWN ARGUMENT TAGS IT, so Compute's trainer and the multiplayer auto-pilot need nothing new.
    /// 3. THE ARGUMENT WINS OVER THE EDITOR MARK, so a Compute run names itself even if an editor mark is left over.
    /// 4. THE SCHEMA LISTS THE FIELD, so the analytics server and its readers know what session_class means.
    /// </summary>
    [TestFixture]
    public class AiTestSessionTests
    {
        [Test]
        public void APersonsLaunchIsNotATest()
        {
            Assert.IsNull(AiTestSession.RunnerFromArgs(new[] { "CosmicShore.exe" }));
            Assert.IsNull(AiTestSession.RunnerFromArgs(new[] { "Unity.exe", "-projectPath", "x", "-logFile", "y" }));
            Assert.IsNull(AiTestSession.RunnerFromArgs(null));
            Assert.IsNull(AiTestSession.Classify(null, "", true));
            Assert.IsNull(AiTestSession.Classify("", null, true));
        }

        [Test]
        public void AWindowedEditorsArgumentsDoNotTagALaterPlay()
        {
            // An editor opened with -ttSoak and no quit flag stays open after the soak; the person's next Play has no
            // mark, and the launch line must not tag it.
            Assert.IsFalse(AiTestSession.ArgumentsApply(isEditor: true, isBatchMode: false));
            Assert.IsNull(AiTestSession.Classify("thresher-time-soak", "", AiTestSession.ArgumentsApply(true, false)));
            // The soak's own Play is still tagged, by its launcher's mark.
            Assert.AreEqual("thresher-time-soak",
                AiTestSession.Classify("thresher-time-soak", "thresher-time-soak", AiTestSession.ArgumentsApply(true, false)));
            // A batch-mode editor (no person can press Play) and a player read their arguments.
            Assert.IsTrue(AiTestSession.ArgumentsApply(isEditor: true, isBatchMode: true));
            Assert.IsTrue(AiTestSession.ArgumentsApply(isEditor: false, isBatchMode: false));
        }

        [Test]
        public void EachRunnersArgumentTagsIt()
        {
            Assert.AreEqual("ai-test", AiTestSession.RunnerFromArgs(new[] { "game.exe", AiTestSession.Arg }));
            Assert.AreEqual("froglet-compute", AiTestSession.RunnerFromArgs(
                new[] { "Unity.exe", "-batchmode", "-frogletTrain", "out", "-trainMode", "HexRace" }));
            Assert.AreEqual("mp-auto", AiTestSession.RunnerFromArgs(new[] { "game.exe", "-csMpAutoHost", "-csMpProfile", "a" }));
            Assert.AreEqual("mp-auto", AiTestSession.RunnerFromArgs(new[] { "game.exe", "-csMpAutoJoin", "host" }));
            Assert.AreEqual("thresher-time-soak", AiTestSession.RunnerFromArgs(new[] { "game.exe", "-ttSoak", "1:4:2" }));
        }

        [Test]
        public void TheMultiplayerArgumentsAreTheAutoPilotsOwn()
        {
            CollectionAssert.Contains(ArgsOf(), CosmicShore.Gameplay.MultiplayerAutoArgs.HostArg);
            CollectionAssert.Contains(ArgsOf(), CosmicShore.Gameplay.MultiplayerAutoArgs.JoinArg);
        }

        [Test]
        public void TheArgumentWinsOverTheEditorMark()
        {
            Assert.AreEqual("froglet-compute", AiTestSession.Classify("froglet-compute", "mode-smoke", true));
            Assert.AreEqual("mode-smoke", AiTestSession.Classify(null, "mode-smoke", true));
        }

        [Test]
        public void TheSchemaListsSessionClass()
        {
            string path = Path.Combine(UnityEngine.Application.dataPath, "..", "Docs", "Analytics", "EVENT_SCHEMA.json");
            var envelope = (JObject)JObject.Parse(File.ReadAllText(path))["common_envelope"];
            Assert.IsNotNull(envelope[AiTestSession.Field], "common_envelope is missing session_class");
            StringAssert.Contains(AiTestSession.AiTest, (string)envelope[AiTestSession.Field]["description"]);
        }

        static string[] ArgsOf()
        {
            var list = new string[AiTestSession.RunnerArgs.Length];
            for (int i = 0; i < list.Length; i++) list[i] = AiTestSession.RunnerArgs[i].arg;
            return list;
        }
    }
}
#endif
