using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Boid's mound hunt decides whether it is finished BEFORE it yields, so an assembler destroyed
    /// during the yielded frame does not restart it. This steps the private coroutine by hand; it does
    /// not show that the hunt can be reached in shipped play, and it never builds a block.
    /// </summary>
    public class BoidMoundHuntTests
    {
        static readonly MethodInfo s_hunt =
            typeof(Boid).GetMethod("AddToMoundCoroutine", BindingFlags.Instance | BindingFlags.NonPublic);

        // Far from anything an open scene holds (the hunt looks 30 units around the boid).
        static readonly Vector3 s_farAway = new(0f, 9000f, 0f);

        readonly List<GameObject> _spawned = new();

        GameObject Spawn(string n)
        {
            var go = new GameObject(n);
            go.transform.position = s_farAway;
            _spawned.Add(go);
            return go;
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var go in _spawned) if (go) Object.DestroyImmediate(go);
            _spawned.Clear();
            Physics.SyncTransforms();
        }

        [Test]
        public void AssemblerDestroyedDuringTheYield_DoesNotRestartTheHunt()
        {
            Assert.IsNotNull(s_hunt, "Boid.AddToMoundCoroutine was renamed: update this test");
            int layer = LayerMask.NameToLayer("Mound");
            Assert.That(layer, Is.GreaterThanOrEqualTo(0), "the Mound layer is missing");

            var block = Spawn("mound block");
            block.layer = layer;
            block.AddComponent<SphereCollider>();
            var assembler = block.AddComponent<GyroidAssembler>();
            // A block that already has a preferred mate is found but never built on, so NewBlock is not called.
            assembler.preferedBlocks.Enqueue(assembler);
            var boid = Spawn("boid").AddComponent<Boid>();
            Physics.SyncTransforms();
            Assert.AreEqual(1, Physics.OverlapSphere(s_farAway, 30f, 1 << layer).Length,
                "the hunt must see this test's block and nothing else");

            var hunt = (IEnumerator)s_hunt.Invoke(boid, null);
            Assert.IsTrue(hunt.MoveNext(), "the hunt yields once after its search");
            Assert.AreEqual(1, assembler.preferedBlocks.Count, "nothing was built");
            Assert.AreEqual(0, boid.transform.childCount, "nothing was built");

            Object.DestroyImmediate(block);
            Physics.SyncTransforms();
            Assert.IsFalse(hunt.MoveNext(), "the hunt was already finished when it yielded");
        }
    }
}
