using CosmicShore.Gameplay;
using NUnit.Framework;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fauna stream's wire (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.1): every struct round-trips field for field (a field
    /// missing from a Write or a Read reads as zero on every peer, Docs/claude/ANTI_PATTERNS.md:75), every size constant
    /// is what the writer actually writes (the byte budget in the doc is computed from them), the quantization stays
    /// inside its stated error bounds, and the interpolation buffer refuses stale samples.
    /// </summary>
    public class FaunaStreamWireTests
    {
        delegate void WriteFn(FastBufferWriter w);

        static FastBufferReader RoundTrip(WriteFn write, out int written)
        {
            var w = new FastBufferWriter(64, Allocator.Temp, 4096);
            write(w);
            written = w.Length;
            var r = new FastBufferReader(w, Allocator.Temp);
            w.Dispose();
            return r;
        }

        static FaunaQuantizedPose SamplePose => new() { X = 1, Y = 60000, Z = 32768, Rotation = 0xC0FFEE11u };

        [Test]
        public void IdentityRoundTrips()
        {
            var a = new FaunaIdentity { Species = 309, PaletteIndex = -1, Element = 3, Domain = 2 };
            var r = RoundTrip(a.Write, out int n);
            using (r)
            {
                Assert.AreEqual(FaunaIdentity.Size, n);
                Assert.AreEqual(a, FaunaIdentity.Read(r));
            }
        }

        [Test]
        public void BirthRoundTrips()
        {
            var a = new FaunaBirth
            {
                NetId = 65000,
                Identity = new FaunaIdentity { Species = 12, PaletteIndex = 3, Element = 1, Domain = 4 },
                Pose = SamplePose,
                ServerTime = 1234.5f,
            };
            var r = RoundTrip(a.Write, out int n);
            using (r)
            {
                Assert.AreEqual(FaunaBirth.Size, n);
                var b = FaunaBirth.Read(r);
                Assert.AreEqual(a.NetId, b.NetId);
                Assert.AreEqual(a.Identity, b.Identity);
                Assert.AreEqual(a.Pose, b.Pose);
                Assert.AreEqual(a.ServerTime, b.ServerTime);
            }
        }

        [Test]
        public void DeathRoundTrips()
        {
            var a = new FaunaDeath { NetId = 7, Style = 2 };
            var r = RoundTrip(a.Write, out int n);
            using (r)
            {
                Assert.AreEqual(FaunaDeath.Size, n);
                Assert.IsTrue(a.Equals(FaunaDeath.Read(r)));
            }
        }

        [Test]
        public void PrismLossRoundTripsWithAndWithoutAKiller()
        {
            foreach (var killer in new[] { "Pilot Nine", "", null })
            {
                var a = new FaunaPrismLoss { NetId = 42, PrismIndex = 17, Killer = killer };
                var r = RoundTrip(a.Write, out int n);
                using (r)
                {
                    Assert.AreEqual(a.SizeOf, n);
                    var b = FaunaPrismLoss.Read(r);
                    Assert.AreEqual(a.NetId, b.NetId);
                    Assert.AreEqual(a.PrismIndex, b.PrismIndex);
                    Assert.AreEqual(killer ?? string.Empty, b.Killer);
                }
            }
        }

        [Test]
        public void ExtraStateRoundTripsEveryPayloadSize()
        {
            foreach (int size in new[] { 0, 1, 4, FaunaExtraState.MaxPayload })
            {
                var payload = new byte[size];
                for (int i = 0; i < size; i++) payload[i] = (byte)(i * 31 + 7);
                var a = new FaunaExtraState { NetId = 300, Channel = FaunaExtraChannel.ShapeshifterForm, Payload = payload };
                var r = RoundTrip(a.Write, out int n);
                using (r)
                {
                    Assert.AreEqual(a.SizeOf, n);
                    var b = FaunaExtraState.Read(r);
                    Assert.AreEqual(a.NetId, b.NetId);
                    Assert.AreEqual(a.Channel, b.Channel);
                    CollectionAssert.AreEqual(payload, b.Payload);
                }
            }
        }

        [Test]
        public void ExtraStateRefusesAnOversizedPayload()
        {
            var a = new FaunaExtraState { NetId = 1, Channel = FaunaExtraChannel.LeashMark, Payload = new byte[FaunaExtraState.MaxPayload + 1] };
            var w = new FastBufferWriter(64, Allocator.Temp, 4096);
            try { Assert.Throws<System.ArgumentOutOfRangeException>(() => a.Write(w)); }
            finally { w.Dispose(); }
        }

        [Test]
        public void PoseRecordAndBatchHeaderRoundTrip()
        {
            var rec = new FaunaPoseRecord { NetId = 999, Pose = SamplePose };
            var r = RoundTrip(rec.Write, out int n);
            using (r)
            {
                Assert.AreEqual(FaunaPoseRecord.Size, n);
                Assert.AreEqual(rec, FaunaPoseRecord.Read(r));
            }

            var head = new FaunaPoseBatchHeader { ServerTime = 77.25f, Count = 84 };
            var r2 = RoundTrip(head.Write, out int n2);
            using (r2)
            {
                Assert.AreEqual(FaunaPoseBatchHeader.Size, n2);
                Assert.AreEqual(head, FaunaPoseBatchHeader.Read(r2));
            }
        }

        [Test]
        public void APoseIsTwelveBytes()
        {
            // The number the bandwidth budget is computed from (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.1): 2 id + 6 position
            // + 4 rotation. Changing it changes the doc's bytes per creature per second.
            Assert.AreEqual(12, FaunaPoseRecord.Size);
        }

        [Test]
        public void PositionErrorStaysInsideItsBound()
        {
            const float extent = 4096f;
            float bound = FaunaPoseQuantizer.PositionErrorBound(extent) + 1e-3f;
            var rng = new System.Random(5);
            for (int i = 0; i < 2000; i++)
            {
                var p = new Vector3(Rand(rng, extent), Rand(rng, extent), Rand(rng, extent));
                var q = FaunaPoseQuantizer.Quantize(p, Quaternion.identity, extent);
                var back = FaunaPoseQuantizer.DequantizePosition(q, extent);
                Assert.LessOrEqual(Mathf.Abs(back.x - p.x), bound);
                Assert.LessOrEqual(Mathf.Abs(back.y - p.y), bound);
                Assert.LessOrEqual(Mathf.Abs(back.z - p.z), bound);
            }
            Assert.Less(FaunaPoseQuantizer.PositionErrorBound(extent), 0.07f, "the shipped extent's error grew past 0.07 u");
        }

        [Test]
        public void APositionOutsideTheCubeIsClampedToItsFace()
        {
            var q = FaunaPoseQuantizer.Quantize(new Vector3(9000f, -9000f, 0f), Quaternion.identity, 4096f);
            var back = FaunaPoseQuantizer.DequantizePosition(q, 4096f);
            Assert.AreEqual(4096f, back.x, 1e-2f);
            Assert.AreEqual(-4096f, back.y, 1e-2f);
            Assert.IsFalse(FaunaPoseQuantizer.InRange(new Vector3(9000f, 0f, 0f), 4096f));
        }

        [Test]
        public void RotationErrorStaysUnderAQuarterDegree()
        {
            var rng = new System.Random(11);
            float worst = 0f;
            for (int i = 0; i < 5000; i++)
            {
                var q = Quaternion.Normalize(new Quaternion(Rand(rng, 1f), Rand(rng, 1f), Rand(rng, 1f), Rand(rng, 1f)));
                var back = FaunaPoseQuantizer.UnpackRotation(FaunaPoseQuantizer.PackRotation(q));
                worst = Mathf.Max(worst, Quaternion.Angle(q, back));
            }
            // Edge cases: identity, a half turn, and a negated quaternion (the same rotation).
            foreach (var q in new[] { Quaternion.identity, Quaternion.Euler(0f, 180f, 0f), new Quaternion(0f, 0f, 0f, -1f) })
                worst = Mathf.Max(worst, Quaternion.Angle(q, FaunaPoseQuantizer.UnpackRotation(FaunaPoseQuantizer.PackRotation(q))));
            Assert.Less(worst, 0.25f, $"worst rotation error {worst} degrees");
        }

        [Test]
        public void ADegenerateRotationPacksAsIdentity()
        {
            var back = FaunaPoseQuantizer.UnpackRotation(FaunaPoseQuantizer.PackRotation(new Quaternion(0f, 0f, 0f, 0f)));
            Assert.Less(Quaternion.Angle(Quaternion.identity, back), 0.25f);
        }

        [Test]
        public void TheBufferInterpolatesBetweenSamples()
        {
            var buf = new FaunaPoseBuffer();
            buf.Reset(10f, Vector3.zero, Quaternion.identity);
            Assert.IsTrue(buf.Push(10.25f, new Vector3(10f, 0f, 0f), Quaternion.identity));
            Assert.IsTrue(buf.Sample(10.125f, out var p, out _));
            Assert.AreEqual(5f, p.x, 1e-3f);
            Assert.IsTrue(buf.Push(10.5f, new Vector3(20f, 0f, 0f), Quaternion.identity));
            Assert.IsTrue(buf.Sample(10.1f, out p, out _));
            Assert.AreEqual(4f, p.x, 1e-3f, "the oldest segment is still sampled");
        }

        [Test]
        public void TheBufferRefusesStaleSamplesAndPosesOlderThanTheBirth()
        {
            var buf = new FaunaPoseBuffer();
            buf.Reset(10f, Vector3.zero, Quaternion.identity);
            Assert.IsFalse(buf.Push(9f, Vector3.one, Quaternion.identity), "a pose older than the birth (a recycled id) was taken");
            Assert.IsTrue(buf.Push(11f, Vector3.one, Quaternion.identity));
            Assert.IsFalse(buf.Push(10.5f, Vector3.zero, Quaternion.identity), "an overtaken batch was taken");
            Assert.IsFalse(buf.Push(11f, Vector3.zero, Quaternion.identity), "a duplicate time was taken");
            Assert.AreEqual(2, buf.Count);
        }

        [Test]
        public void TheBufferExtrapolatesBrieflyThenHolds()
        {
            var buf = new FaunaPoseBuffer();
            buf.Reset(0f, Vector3.zero, Quaternion.identity);
            buf.Push(1f, new Vector3(1f, 0f, 0f), Quaternion.identity);
            buf.Sample(1.25f, out var ahead, out _);
            Assert.AreEqual(1.25f, ahead.x, 1e-3f);
            buf.Sample(100f, out var held, out _);
            Assert.AreEqual(1f + FaunaPoseBuffer.MaxExtrapolationSeconds, held.x, 1e-3f);
        }

        static float Rand(System.Random rng, float extent) => (float)(rng.NextDouble() * 2.0 - 1.0) * extent;
    }
}
