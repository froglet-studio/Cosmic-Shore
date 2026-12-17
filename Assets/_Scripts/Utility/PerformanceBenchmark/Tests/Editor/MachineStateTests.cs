using NUnit.Framework;

namespace CosmicShore.Utility.PerformanceBenchmark.Tests
{
    /// <summary>
    /// The machine block's rules (Docs/DIAGNOSTICS.md § "The machine block"): what counts as a suspect on the
    /// computer, and who held a stuck frame. The cases are the ones the block exists for: a paging machine, a
    /// throttled CPU, another busy process, code compiled into a playing editor, and the three kinds of stuck frame
    /// measured on 2026-12-01 (a canvas rebuild inside the game's loop, a CLI call inside the editor's, a frame
    /// nothing accounts for).
    /// </summary>
    [TestFixture]
    public class MachineStateTests
    {
        static MachineState Healthy() => new MachineState
        {
            available = true, totalPhysicalMB = 32000, freePhysicalMB = 19000, totalCommitMB = 53000,
            freeCommitMB = 26000, cpuSpeedPct = 100f, cpuMhz = 3696, cpuMaxMhz = 3696, systemCpuPct = 20f, otherCpuPct = 40f,
        };

        [Test]
        public void Suspects_HealthyMachine_AccusesNothing()
        {
            Assert.That(Healthy().Suspects(), Is.Empty);
            StringAssert.Contains("nothing outside the game stands out", Healthy().Describe());
        }

        [Test]
        public void Suspects_UnreadMachine_AccusesNothing()
        {
            var unread = new MachineState { available = false, totalPhysicalMB = 16000, freePhysicalMB = 0, note = "Windows only" };
            Assert.That(unread.Suspects(), Is.Empty);
            StringAssert.Contains("Windows only", unread.Describe());
        }

        [Test]
        public void Suspects_LowMemory_NamesRamAndCommit()
        {
            var paging = Healthy();
            paging.freePhysicalMB = MachineState.LowFreePhysicalMB - 1;
            paging.freeCommitMB = MachineState.LowFreeCommitMB - 1;
            var suspects = paging.Suspects();
            Assert.That(suspects, Has.Count.EqualTo(2));
            StringAssert.Contains("free RAM", suspects[0]);
            StringAssert.Contains("free commit", suspects[1]);
        }

        [Test]
        public void Suspects_ThrottledOnBattery_NamesBoth()
        {
            var laptop = Healthy();
            laptop.cpuSpeedPct = 45f;
            laptop.onBattery = true;
            var suspects = laptop.Suspects();
            Assert.That(suspects, Has.Count.EqualTo(2));
            StringAssert.Contains("throttled", suspects[0]);
            StringAssert.Contains("battery", suspects[1]);
        }

        [Test]
        public void Suspects_SpeedNotRead_IsNotThrottled()
        {
            var unknown = Healthy();
            unknown.cpuSpeedPct = 0f;
            Assert.That(unknown.Suspects(), Is.Empty);
        }

        [Test]
        public void Suspects_BusyOthers_NamesTheBusiest()
        {
            var busy = Healthy();
            busy.otherCpuPct = 250f;
            busy.busiestOthers.Add(new MachineProcess { name = "MsMpEng", cpuPct = 180f, ramMB = 557 });
            var suspects = busy.Suspects();
            Assert.That(suspects, Has.Count.EqualTo(1));
            StringAssert.Contains("MsMpEng 180%", suspects[0]);
        }

        [Test]
        public void Suspects_CodeCompiledIntoTheProcess_NamesTheLastAssembly()
        {
            var driven = Healthy();
            driven.dynamicAssembliesLoaded = 3;
            driven.lastDynamicAssembly = "eval_7";
            var suspects = driven.Suspects();
            Assert.That(suspects, Has.Count.EqualTo(1));
            StringAssert.Contains("3 assemblies", suspects[0]);
            StringAssert.Contains("eval_7", suspects[0]);
        }

        [Test]
        public void Sampler_BeginEnd_NeverThrowsAndMeasuresItsWindow()
        {
            var sampler = MachineStateSampler.Begin();
            var until = System.Diagnostics.Stopwatch.StartNew();
            while (until.ElapsedMilliseconds < 120) { }
            var state = sampler.End();
            Assert.That(state, Is.Not.Null);
            Assert.That(state.windowSec, Is.GreaterThan(0.1f));
            Assert.That(state.Describe(), Is.Not.Empty);
#if UNITY_EDITOR_WIN
            Assert.That(state.available, Is.True, state.note);
            Assert.That(state.totalPhysicalMB, Is.GreaterThan(1000));
            Assert.That(state.freePhysicalMB, Is.InRange(1, state.totalPhysicalMB));
            Assert.That(state.processRamMB, Is.GreaterThan(100), "the editor's own working set");
            Assert.That(state.processCpuPct, Is.GreaterThan(20f), "this thread spun for the whole window");
#endif
        }

        [Test]
        public void FrameSplit_CanvasRebuild_IsTheGames()
        {
            Assert.That(FrameSplit.Held(380f, 378f, 2f), Is.EqualTo(FrameSplit.Game));
            Assert.That(FrameSplit.UnaccountedMs(380f, 378f, 2f), Is.EqualTo(0f));
        }

        [Test]
        public void FrameSplit_CliCall_IsTheEditors()
        {
            Assert.That(FrameSplit.Held(1400f, 30f, 1360f), Is.EqualTo(FrameSplit.Editor));
        }

        [Test]
        public void FrameSplit_NothingAccountsForIt_IsOutside()
        {
            Assert.That(FrameSplit.Held(900f, 20f, 5f), Is.EqualTo(FrameSplit.Outside));
            Assert.That(FrameSplit.UnaccountedMs(900f, 20f, 5f), Is.EqualTo(875f));
            Assert.That(FrameSplit.Held(900f, 20f, -1f), Is.EqualTo(FrameSplit.Outside), "an unrecorded loop counts as zero");
        }

        [Test]
        public void FrameSplit_NoHalf_IsMixed_AndLoopsNeverExceedTheFrame()
        {
            Assert.That(FrameSplit.Held(100f, 40f, 30f), Is.EqualTo(FrameSplit.Mixed));
            Assert.That(FrameSplit.UnaccountedMs(100f, 90f, 30f), Is.EqualTo(0f));
            Assert.That(FrameSplit.Largest(-1f, 12f), Is.EqualTo(12f));
            Assert.That(FrameSplit.Largest(-1f, -1f), Is.EqualTo(-1f));
        }
    }
}
