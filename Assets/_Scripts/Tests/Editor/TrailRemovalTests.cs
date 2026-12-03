using System.Collections.Generic;
using System.Linq;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Trail's two bulk removals against a plain-list reference. A safety check on the result (what is
    /// left, in what order, at which index, and what the events report); it says nothing about cost, the
    /// Ark, Arkway or Wanderway callers, or what happens when a listener throws.
    /// </summary>
    public class TrailRemovalTests
    {
        const int Count = 12;
        readonly List<GameObject> _spawned = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var go in _spawned) if (go) Object.DestroyImmediate(go);
            _spawned.Clear();
        }

        Prism NewPrism(string n)
        {
            var go = new GameObject(n);
            _spawned.Add(go);
            return go.AddComponent<Prism>();
        }

        List<Prism> NewPrisms() => Enumerable.Range(0, Count).Select(i => NewPrism("p" + i)).ToList();

        static Trail TrailOf(List<Prism> prisms)
        {
            var trail = new Trail();
            foreach (var p in prisms) trail.Add(p);
            return trail;
        }

        static void AssertHolds(List<Prism> expected, Trail trail)
        {
            CollectionAssert.AreEqual(expected, trail.TrailList);
            for (int i = 0; i < expected.Count; i++) Assert.AreEqual(i, trail.GetBlockIndex(expected[i]));
        }

        [TestCase(0)]
        [TestCase(Count - 1)]
        [TestCase(5, 2, 9)]
        [TestCase(0, 1, Count - 1)]
        public void RemoveMembers_MatchesAPlainFilter(params int[] removed)
        {
            var prisms = NewPrisms();
            var trail = TrailOf(prisms);
            var members = new HashSet<Prism>(removed.Select(i => prisms[i])) { NewPrism("not in this trail") };
            var reported = new List<int>();
            trail.OnMembersRemoved += indices => reported.AddRange(indices);

            Assert.AreEqual(removed.Length, trail.RemoveMembers(members));

            AssertHolds(prisms.Where(p => !members.Contains(p)).ToList(), trail);
            CollectionAssert.AreEqual(removed.OrderBy(i => i), reported);
        }

        [TestCase(0)]
        [TestCase(5)]
        [TestCase(Count)]
        [TestCase(Count + 3)]
        public void RemoveOldestCount_MatchesThatManySingleCalls(int count)
        {
            var prisms = NewPrisms();
            Trail batched = TrailOf(prisms), single = TrailOf(prisms);
            int batchedEvents = 0, singleEvents = 0;
            batched.OnOldestRemoved += () => batchedEvents++;
            single.OnOldestRemoved += () => singleEvents++;

            batched.RemoveOldest(count);
            for (int i = 0; i < count; i++) single.RemoveOldest();

            AssertHolds(prisms.Skip(count).ToList(), batched);
            AssertHolds(prisms.Skip(count).ToList(), single);
            Assert.AreEqual(singleEvents, batchedEvents);
        }
    }
}
