#if UNITY_EDITOR
using System.Collections.Generic;
using System.Diagnostics;
using System.Reflection;
using CosmicShore.Gameplay;
using NUnit.Framework;
using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The gravity field's box pass moved into <see cref="PrismBoxPass"/> on 2026-12-03 (Slingshot: the pass was
    /// every frame spike, p95 16.4 ms). Performance never changes the design, so this pins the new pass against
    /// the per-mover path it replaced (<see cref="PrismMotion.TryFirstContact"/> once per body, the shipped
    /// <c>BlackHoleGravityField.BoxContacts</c> loop, kept here as <see cref="ContactsAsBefore"/>): on seeded
    /// fields shaped like bodies packed in a hole, both must find the same contacts, mover for mover. The timing
    /// line it logs ("[PrismBoxPassBench]") is the before/after of the PR.
    /// </summary>
    [TestFixture]
    public class PrismBoxPassTests
    {
        static readonly FieldInfo BlockColliderField =
            typeof(Prism).GetField("blockCollider", BindingFlags.Instance | BindingFlags.NonPublic);

        GameObject _indexGo;
        PrismSpatialIndex _index;
        readonly List<GameObject> _spawned = new();

        [SetUp]
        public void SetUp()
        {
            Assert.IsNotNull(BlockColliderField, "Prism.blockCollider was renamed: update this test");
            _indexGo = new GameObject("[PrismSpatialIndex under test]");
            _index = _indexGo.AddComponent<PrismSpatialIndex>();
            _index.Awake(); // edit mode: AddComponent does not invoke Awake
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var go in _spawned)
                if (go) Object.DestroyImmediate(go);
            _spawned.Clear();
            typeof(PrismSpatialIndex)
                .GetMethod("OnDestroy", BindingFlags.Instance | BindingFlags.NonPublic)
                .Invoke(_index, null);
            Object.DestroyImmediate(_indexGo);
        }

        /// <summary>The box pass as it shipped before 2026-12-03 (BlackHoleGravityField.BoxContacts), with the
        /// field's valid/captured test folded into <paramref name="eligible"/>. Do not optimise this copy.</summary>
        static void ContactsAsBefore(PrismSpatialIndex index, List<Prism> prisms, int n, NativeArray<byte> eligible,
            NativeArray<float3> prevPoints, NativeArray<float3> points, NativeParallelHashMap<int, int> bodyOfSlot,
            NativeList<PrismMotion.Contact> contacts)
        {
            var movers = new PrismMotion.MoverSteps(bodyOfSlot, prevPoints, points);
            for (int i = 0; i < n; i++)
            {
                if (eligible[i] == 0) continue;
                var p = prisms[i];
                if (p == null || p.destroyed) continue;
                float3 step = points[i] - prevPoints[i];
                if (math.lengthsq(step) < 1e-12f) continue;
                if (!PrismMotion.TryGetBox(p, out var box)) continue;
                box.Center -= step;
                if (PrismMotion.TryFirstContact(index, p, in box, step, in movers, out int slot, out float t))
                    contacts.Add(new PrismMotion.Contact { Mover = i, Slot = slot, T = t });
            }
        }

        Prism Spawn(Vector3 position, Quaternion rotation, Vector3 scale, Vector3 colliderSize)
        {
            var go = new GameObject("box pass prism");
            go.transform.SetPositionAndRotation(position, rotation);
            go.transform.localScale = scale;
            var col = go.AddComponent<BoxCollider>();
            col.size = colliderSize;
            var prism = go.AddComponent<Prism>();
            BlockColliderField.SetValue(prism, col);
            prism.SpatialIndexId = _index.Register(prism);
            _spawned.Add(go);
            return prism;
        }

        /// <summary>
        /// A hole's crowd: <paramref name="statics"/> prisms and <paramref name="movers"/> bodies in a ball of
        /// <paramref name="radius"/>, trail-shaped boxes at random turns, every body stepping toward the centre
        /// (some sideways, some not at all), a few destroyed, a few not eligible (captured).
        /// </summary>
        void BuildField(int seed, int statics, int movers, float radius, List<Prism> bodies,
            out NativeArray<float3> from, out NativeArray<float3> to, out NativeArray<byte> eligible,
            out NativeParallelHashMap<int, int> bodyOfSlot)
        {
            var rng = new System.Random(seed);
            Vector3 InBall()
            {
                while (true)
                {
                    var v = new Vector3((float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1),
                        (float)(rng.NextDouble() * 2 - 1));
                    if (v.sqrMagnitude <= 1f) return v * radius;
                }
            }
            Quaternion Turn() => Quaternion.Euler((float)rng.NextDouble() * 360f, (float)rng.NextDouble() * 360f,
                (float)rng.NextDouble() * 360f);
            Vector3 Scale() => new(0.6f + (float)rng.NextDouble(), 0.6f + (float)rng.NextDouble(),
                1.5f + 3f * (float)rng.NextDouble());

            for (int s = 0; s < statics; s++)
            {
                var p = Spawn(InBall(), Turn(), Scale(), Vector3.one);
                if (rng.NextDouble() < 0.03) p.destroyed = true;
            }

            from = new NativeArray<float3>(movers, Allocator.Persistent);
            to = new NativeArray<float3>(movers, Allocator.Persistent);
            eligible = new NativeArray<byte>(movers, Allocator.Persistent);
            bodyOfSlot = new NativeParallelHashMap<int, int>(movers, Allocator.Persistent);
            for (int i = 0; i < movers; i++)
            {
                var start = InBall();
                var p = Spawn(start, Turn(), Scale(), Vector3.one);
                bodies.Add(p);
                double roll = rng.NextDouble();
                Vector3 step = roll < 0.05 ? Vector3.zero
                    : roll < 0.25 ? Random3(rng) * (0.2f + 2f * (float)rng.NextDouble())
                    : -start.normalized * (0.3f + 3f * (float)rng.NextDouble());
                from[i] = start;
                to[i] = start + step;
                eligible[i] = (byte)(rng.NextDouble() < 0.04 ? 0 : 1);
                if (rng.NextDouble() < 0.02) p.destroyed = true;
                bodyOfSlot.TryAdd(p.SpatialIndexId, i);
            }
            // Bodies stand at the END of their step; the index still holds their start (the field's order).
            for (int i = 0; i < movers; i++) bodies[i].transform.position = to[i];
        }

        static Vector3 Random3(System.Random rng) =>
            new Vector3((float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1),
                (float)(rng.NextDouble() * 2 - 1)).normalized;

        [TestCase(3, 1500, 256, 30f)]
        [TestCase(17, 600, 200, 18f)]
        [TestCase(41, 3000, 64, 60f)]
        [TestCase(59, 200, 256, 10f)]
        public void NewPass_FindsWhatTheOldPassFound(int seed, int statics, int movers, float radius)
        {
            var bodies = new List<Prism>();
            BuildField(seed, statics, movers, radius, bodies, out var from, out var to, out var eligible, out var map);
            var before = new NativeList<PrismMotion.Contact>(movers, Allocator.Persistent);
            var after = new NativeList<PrismMotion.Contact>(movers, Allocator.Persistent);
            var pass = new PrismBoxPass();
            try
            {
                ContactsAsBefore(_index, bodies, movers, eligible, from, to, map, before);
                pass.Run(_index, bodies, movers, eligible, from, to, map, after);

                Assert.Greater(before.Length, 0, "the field must produce contacts, or the comparison proves nothing");
                Assert.AreEqual(before.Length, after.Length, "contact count");
                for (int c = 0; c < before.Length; c++)
                {
                    Assert.AreEqual(before[c].Mover, after[c].Mover, $"contact {c}: mover");
                    Assert.AreEqual(before[c].Slot, after[c].Slot, $"contact {c} (mover {before[c].Mover}): struck slot");
                    Assert.AreEqual(before[c].T, after[c].T, 1e-4f, $"contact {c}: first touch");
                }

                // Again, so the pass's per-slot stamps carry over between calls the way they do frame to frame.
                after.Clear();
                pass.Run(_index, bodies, movers, eligible, from, to, map, after);
                Assert.AreEqual(before.Length, after.Length, "second call: contact count");

                // The bench: the same frame, many times, old against new.
                const int Runs = 20;
                ContactsAsBefore(_index, bodies, movers, eligible, from, to, map, before); // warm
                var sw = Stopwatch.StartNew();
                for (int r = 0; r < Runs; r++)
                {
                    before.Clear();
                    ContactsAsBefore(_index, bodies, movers, eligible, from, to, map, before);
                }
                double oldMs = sw.Elapsed.TotalMilliseconds / Runs;
                sw.Restart();
                for (int r = 0; r < Runs; r++)
                {
                    after.Clear();
                    pass.Run(_index, bodies, movers, eligible, from, to, map, after);
                }
                double newMs = sw.Elapsed.TotalMilliseconds / Runs;
                UnityEngine.Debug.Log($"[PrismBoxPassBench] seed {seed} statics {statics} movers {movers} radius {radius}: " +
                                      $"contacts {before.Length}, old {oldMs:F3} ms, new {newMs:F3} ms a pass " +
                                      $"({oldMs / System.Math.Max(newMs, 1e-6):F1}x)");
            }
            finally
            {
                pass.Dispose();
                before.Dispose();
                after.Dispose();
                from.Dispose();
                to.Dispose();
                eligible.Dispose();
                map.Dispose();
            }
        }
    }
}
#endif
