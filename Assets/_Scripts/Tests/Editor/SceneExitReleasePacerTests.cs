#if UNITY_EDITOR
using CosmicShore.Utility;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The slice size of a scene exit's trail release (Docs/PartySystem/BUGS.md B45, 2026-12-30). At a fixed 12 ms a
    /// frame, 161,322 of 171,973 menu prisms were still alive when the load's frame came.
    /// </summary>
    public class SceneExitReleasePacerTests
    {
        const int Plenty = 1000000;

        /// <summary>Releases <paramref name="prisms"/> on a machine where a frame costs a fixed part plus a part per
        /// prism. Returns the seconds taken; <paramref name="worstMs"/> is the longest frame.</summary>
        static float Drain(int prisms, float fixedMs, float msPerPrism, out float worstMs)
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            float lastMs = fixedMs, totalMs = 0f;
            worstMs = 0f;
            for (int frame = 1; prisms > 0; frame++)
            {
                int taken = pacer.Take(frame, lastMs, prisms);
                Assert.Greater(taken, 0, "every frame makes progress");
                prisms -= taken;
                lastMs = fixedMs + taken * msPerPrism;
                totalMs += lastMs;
                worstMs = System.Math.Max(worstMs, lastMs);
            }
            return totalMs / 1000f;
        }

        // The two costs measured for a prism's destroy (B45, 2026-11-20): 0.057 ms in an unload, 0.15 ms in play.
        [TestCase(0.057f)]
        [TestCase(0.15f)]
        public void ALongTrail_IsMostlyReleaseWork_AndNoFrameIsNearRelaysLimit(float msPerPrism)
        {
            const int trail = 171973;
            float seconds = Drain(trail, 50f, msPerPrism, out float worstMs);
            Assert.Less(worstMs, 1000f, "far under the 10 s after which Relay drops a silent player");
            Assert.Less(seconds, trail * msPerPrism / 1000f * 1.5f, "the frames are spent on the release");
        }

        [Test]
        public void ASlowMachine_GetsSmallerSlices_DownToTheFloor()
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            Assert.AreEqual(SceneExitReleasePacer.CoveredStart, pacer.Take(1, 16f, Plenty));
            for (int frame = 2; frame < 10; frame++) pacer.Take(frame, 3000f, Plenty);
            Assert.AreEqual(SceneExitReleasePacer.CoveredMin, pacer.Take(10, 3000f, Plenty));
        }

        [Test]
        public void TheFirstSlice_IgnoresTheFrameBeforeIt()
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            Assert.AreEqual(SceneExitReleasePacer.CoveredStart, pacer.Take(1, 9000f, Plenty),
                "that frame carried none of this work");
        }

        [Test]
        public void PoolsShareOneFramesAllowance()
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            int first = pacer.Take(1, 16f, 400);
            pacer.BeginCovered();   // the second pool's start must not hand out a fresh allowance
            int second = pacer.Take(1, 16f, Plenty);
            Assert.AreEqual(400, first);
            Assert.AreEqual(SceneExitReleasePacer.CoveredStart - 400, second);
            Assert.AreEqual(0, pacer.Take(1, 16f, Plenty), "nothing left this frame");
        }

        [Test]
        public void ASliceThatWasNotUsedUp_DoesNotGrow()
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            pacer.Take(1, 16f, 10);
            Assert.AreEqual(SceneExitReleasePacer.CoveredStart, pacer.Take(2, 16f, Plenty));
        }

        [Test]
        public void OnceTheNextSceneIsUp_TheSliceIsSmall_AndANewExitIsCoveredAgain()
        {
            var pacer = new SceneExitReleasePacer();
            pacer.BeginCovered();
            pacer.Take(1, 16f, Plenty);
            pacer.EndCovered();
            Assert.AreEqual(SceneExitReleasePacer.UncoveredPerFrame, pacer.Take(2, 16f, Plenty));
            Assert.AreEqual(SceneExitReleasePacer.UncoveredPerFrame, pacer.Take(3, 16f, Plenty));
            pacer.BeginCovered();
            Assert.AreEqual(SceneExitReleasePacer.CoveredStart, pacer.Take(4, 16f, Plenty));
        }
    }
}
#endif
