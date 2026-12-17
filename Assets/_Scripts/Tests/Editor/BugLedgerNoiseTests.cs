#if UNITY_EDITOR
using CosmicShore.Editor;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="BugLedgerNoise"/>: the errors the Bug Ledger drops, each one a message or stack the
    /// ledger really filed, and the game errors it must keep filing (the negative controls).
    /// </summary>
    public class BugLedgerNoiseTests
    {
        const string GameStack =
            "CosmicShore.Gameplay.ProjectilePoolManager:Release (CosmicShore.Gameplay.Projectile) " +
            "(at Assets/_Scripts/Controller/Projectiles/ProjectilePoolManager.cs:21)";

        [TestCase(@"WindowsVideoMedia error 0xc00d5212 while reading C:\repo\Assets\_Graphics\Video\Vessels\Rhino\a.mp4")]
        [TestCase("Error while reading movie: C:/repo/Assets/_Graphics/Video/Minigames/Slipstream.mp4")]
        [TestCase("All compiler errors have to be fixed before you can enter playmode!")]
        [TestCase("Error building Player because scripts are compiling")]
        [TestCase("CommandInvokationFailure: Unity Remote requirements check failed")]
        [TestCase(@"DirectoryNotFoundException: Could not find a part of the path 'A:\Apps\Rider\JetBrains Rider 2025.1.4\plugins\rider-unity\EditorPlugin'.")]
        public void AMessageAboutTheComputerOrTheEditor_IsNoise(string message)
        {
            Assert.IsTrue(BugLedgerNoise.IsNoise(message, null));
        }

        [TestCase("Failed to handle /api/exec request: Main thread operation timed out after 60000ms",
            "Unity.Pipeline.BasePipelineServer/<HandleExecRequest>d__88:MoveNext ()")]
        [TestCase("ExecuteCommandByName: No command named 'list' is available.",
            "Unity.Pipeline.BasePipelineServer:ResolveCommand (string)")]
        [TestCase("[OfflineModeService] StartHost threw: port in use",
            "CosmicShore.Core.OfflineModeService:TryStartOfflineHost ()\nPipelineEvaluation.PipelineEval_7e9dac4e:Execute ()\n" +
            "Unity.Pipeline.Compilation.EvalCodeCompiler:ExecuteCompiledAssembly (System.Reflection.Assembly)")]
        public void AnErrorRaisedThroughTheCliBridge_IsNoise(string message, string stack)
        {
            Assert.IsTrue(BugLedgerNoise.IsNoise(message, stack));
        }

        [TestCase("Projectile already released! Should not call twice!")]
        [TestCase("NullReferenceException: Object reference not set to an instance of an object")]
        [TestCase("[OfflineModeService] StartHost threw: port in use")]
        [TestCase("System.Exception: HTTP/1.1 403 Forbidden")]
        public void AGameError_IsStillFiled(string message)
        {
            Assert.IsFalse(BugLedgerNoise.IsNoise(message, GameStack));
        }

        [Test]
        public void EmptyInput_IsNotNoise()
        {
            Assert.IsFalse(BugLedgerNoise.IsNoise(null, null));
            Assert.IsFalse(BugLedgerNoise.IsNoise("", ""));
        }
    }
}
#endif
