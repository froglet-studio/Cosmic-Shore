using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The second body a hull threads race rings with (<see cref="IRingThreadProbe"/>, the Thresher's ball):
    /// its sampler hands the ring systems a one-frame segment only when the body FLEW it - never on the first
    /// sample, across a re-seed, or on a jump - and a segment it hands over threads a ring the hull missed.
    /// </summary>
    [TestFixture]
    public class RingThreadProbeTests
    {
        sealed class FakeProbe : IRingThreadProbe
        {
            public Vector3 Position;
            public int Epoch;
            public bool Live = true;

            public bool TryGetRingProbe(out Vector3 position, out int epoch)
            {
                position = Position;
                epoch = Epoch;
                return Live;
            }
        }

        const float MaxStepSqr = 100f * 100f;

        [Test]
        public void TheFirstSample_SeedsAndTestsNothing()
        {
            var probe = new FakeProbe { Position = Vector3.zero };
            var sample = new RingThreadProbeSample();
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _));
            probe.Position = Vector3.forward * 10f;
            Assert.IsTrue(sample.Advance(probe, MaxStepSqr, out var prev, out var cur));
            Assert.AreEqual(Vector3.zero, prev);
            Assert.AreEqual(Vector3.forward * 10f, cur);
        }

        [Test]
        public void AReSeed_IsAJump_AndThreadsNothing()
        {
            var probe = new FakeProbe();
            var sample = new RingThreadProbeSample();
            sample.Advance(probe, MaxStepSqr, out _, out _);
            probe.Position = Vector3.forward * 5f;
            probe.Epoch++;
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _), "a ball re-placed beside a respawned hull");
            probe.Position = Vector3.forward * 10f;
            Assert.IsTrue(sample.Advance(probe, MaxStepSqr, out var prev, out _), "the frame after the re-seed flies again");
            Assert.AreEqual(Vector3.forward * 5f, prev);
        }

        [Test]
        public void ALongStep_OrNoBody_ThreadsNothing()
        {
            var probe = new FakeProbe();
            var sample = new RingThreadProbeSample();
            sample.Advance(probe, MaxStepSqr, out _, out _);
            probe.Position = Vector3.forward * 1000f;
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _), "a step past the plausible speed is not a flight");

            probe.Live = false;
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _));
            probe.Live = true;
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _), "a body that comes back seeds again");
            Assert.IsFalse(sample.Advance((IRingThreadProbe)null, MaxStepSqr, out _, out _), "a hull with no second body");
        }

        [Test]
        public void Forget_DropsTheLastSample()
        {
            var probe = new FakeProbe();
            var sample = new RingThreadProbeSample();
            sample.Advance(probe, MaxStepSqr, out _, out _);
            sample.Forget();
            probe.Position = Vector3.forward;
            Assert.IsFalse(sample.Advance(probe, MaxStepSqr, out _, out _));
        }

        // The point of it: a ring the hull flies past outside the mouth is threaded by the ball the chain swings
        // through it - the same mouth test the hull's segment takes.
        [Test]
        public void TheBall_ThreadsARingTheHullMissed()
        {
            Vector3 centre = Vector3.zero, axis = Vector3.forward;
            const float radius = 20f;
            Assert.AreEqual(GatePlaneCrossing.OutsideMouth,
                RaceGateRing.PlaneCrossing(new Vector3(40f, 0f, -5f), new Vector3(40f, 0f, 5f), centre, axis, radius), "the hull");

            var probe = new FakeProbe { Position = new Vector3(5f, 0f, -5f) };
            var sample = new RingThreadProbeSample();
            sample.Advance(probe, MaxStepSqr, out _, out _);
            probe.Position = new Vector3(5f, 0f, 5f);
            Assert.IsTrue(sample.Advance(probe, MaxStepSqr, out var prev, out var cur));
            Assert.AreEqual(GatePlaneCrossing.InsideMouth, RaceGateRing.PlaneCrossing(prev, cur, centre, axis, radius), "the ball");
        }

        // ── Several bodies (IRingThreadProbeSet): the Orca's flown missiles, one a gunner seat (Garrett, 2026-12-09) ──

        sealed class FakeSet : IRingThreadProbeSet
        {
            public readonly FakeProbe[] Slots = { new() { Live = false }, new() { Live = false }, new() { Live = false } };
            public System.Collections.Generic.IReadOnlyList<IRingThreadProbe> RingProbes => Slots;
        }

        static bool Threads(RingThreadProbeSample sample, Vector3 centre, Vector3 axis, float radius) =>
            sample.AnyCrossed((centre, axis, radius), static (g, a, b) =>
                RaceGateRing.PlaneCrossing(a, b, g.centre, g.axis, g.radius) == GatePlaneCrossing.InsideMouth);

        // The point of it: a missile flown through the ring threads it, whichever seat fired it.
        [Test]
        public void AMissile_ThreadsARingTheHullNeverReached()
        {
            var set = new FakeSet();
            var sample = new RingThreadProbeSample();
            Assert.AreEqual(0, sample.Advance(set, MaxStepSqr), "no missile in the air");

            var missile = set.Slots[2];
            missile.Live = true;
            missile.Position = new Vector3(3f, 0f, -6f);
            Assert.AreEqual(0, sample.Advance(set, MaxStepSqr), "the launch seeds");
            missile.Position = new Vector3(3f, 0f, 6f);
            Assert.AreEqual(1, sample.Advance(set, MaxStepSqr));
            Assert.IsTrue(Threads(sample, Vector3.zero, Vector3.forward, 20f), "through the mouth");
            Assert.IsFalse(Threads(sample, new Vector3(100f, 0f, 0f), Vector3.forward, 20f), "a ring it did not go through");
        }

        [Test]
        public void EverySlot_IsTestedOnItsOwn()
        {
            var set = new FakeSet();
            var sample = new RingThreadProbeSample();
            set.Slots[0].Live = set.Slots[1].Live = true;
            set.Slots[0].Position = new Vector3(500f, 0f, -6f);   // far off the ring
            set.Slots[1].Position = new Vector3(0f, 2f, -6f);
            sample.Advance(set, MaxStepSqr);
            set.Slots[0].Position = new Vector3(500f, 0f, 6f);
            set.Slots[1].Position = new Vector3(0f, 2f, 6f);
            Assert.AreEqual(2, sample.Advance(set, MaxStepSqr));
            Assert.IsTrue(Threads(sample, Vector3.zero, Vector3.forward, 20f), "the second missile threads it");
        }

        // A seat's next missile is a new body: the line from where the last one burst to where this one launched is a
        // jump, and threads nothing, even when a ring stands on it.
        [Test]
        public void ANewMissile_IsAReSeed()
        {
            var set = new FakeSet();
            var sample = new RingThreadProbeSample();
            var slot = set.Slots[0];
            slot.Live = true;
            slot.Position = new Vector3(0f, 0f, -6f);
            sample.Advance(set, MaxStepSqr);
            slot.Epoch++;                                          // burst and relaunched between two samples
            slot.Position = new Vector3(0f, 0f, 6f);
            Assert.AreEqual(0, sample.Advance(set, MaxStepSqr));
            Assert.IsFalse(Threads(sample, Vector3.zero, Vector3.forward, 20f));
        }

        // A set's bodies ADD to the hull and never stand in for it: Wrasse Run's "the kite threads instead of the hull"
        // rule (GateRaceController.HullThreadsWhileProbeLive) reads Live, and a missile in the air must not stop the hull.
        [Test]
        public void ASetsBodies_AreNotTheHullsOwnSecondBody()
        {
            var set = new FakeSet();
            var sample = new RingThreadProbeSample();
            set.Slots[0].Live = true;
            sample.Advance(set, MaxStepSqr);
            sample.Advance(set, MaxStepSqr);
            Assert.IsFalse(sample.Live);
        }

        [Test]
        public void Forget_DropsEverySlot()
        {
            var set = new FakeSet();
            var sample = new RingThreadProbeSample();
            set.Slots[1].Live = true;
            sample.Advance(set, MaxStepSqr);
            sample.Forget();
            set.Slots[1].Position = Vector3.forward;
            Assert.AreEqual(0, sample.Advance(set, MaxStepSqr));
        }

        // ── The step guard: a low frame rate is still flight (RingStepGuard) ──

        [Test]
        public void A_long_frame_measured_on_the_short_frame_after_it_is_still_flight()
        {
            // A Manta on Soar at 1100 u/s with Redline's 1400 u/s guard: a 0.2 s frame (5 fps) carries it 220 u.
            // A ring system that runs before the mover sees that step on the NEXT frame, which may be 0.02 s long.
            const float speed = 1100f, guard = 1400f, longFrame = 0.2f, shortFrame = 0.02f;
            float step = speed * longFrame;
            Assert.Greater(step, guard * shortFrame * 2f + 5f, "the old guard (this frame's delta alone) refused it");
            Assert.LessOrEqual(step, RingStepGuard.MaxStep(guard, shortFrame, longFrame), "a real flight across a slow frame");
            Assert.LessOrEqual(step, RingStepGuard.MaxStep(guard, longFrame, shortFrame), "whichever order the frames came in");
        }

        [Test]
        public void A_jump_is_still_refused_at_a_steady_frame_rate()
        {
            // A respawn across the arena (2000 u) at 60 fps is no flight.
            Assert.Greater(2000f, RingStepGuard.MaxStep(1400f, 1f / 60f, 1f / 60f));
        }

        [Test]
        public void The_guard_is_the_old_one_when_both_frames_are_equal()
        {
            Assert.AreEqual(400f * 0.05f * 2f + 5f, RingStepGuard.MaxStep(400f, 0.05f, 0.05f), 1e-4f);
        }
    }
}
