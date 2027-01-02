using CosmicShore.Editor;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>Which background tasks a Play session stops, and on which machines (<see cref="QuietImportsInPlay"/>).</summary>
    public class QuietImportsInPlayTests
    {
        [TestCase("Building assets search index", true)]
        [TestCase("Updating assets search index", true)]
        [TestCase("Loading assets search index", false)]
        [TestCase("Building Player", false)]
        [TestCase("Baking lightmaps", false)]
        [TestCase("", false)]
        [TestCase(null, false)]
        public void OnlyAnIndexBuild_IsStopped(string task, bool stopped) =>
            Assert.AreEqual(stopped, QuietImportsInPlay.IsIndexBuild(task));

        [TestCase(true, 15700, true)]
        [TestCase(true, 32000, true)]
        [TestCase(false, 16000, true)]
        [TestCase(false, 32000, false)]
        public void AGraphicsCardWithRoomyMemory_IsLeftAlone(bool builtInGpu, int memoryMB, bool tight) =>
            Assert.AreEqual(tight, QuietImportsInPlay.IsTight(builtInGpu, memoryMB));
    }
}
