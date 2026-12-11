using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Serpent seed wall's incremental bookkeeping (SerpentWallEdgePool, SERPENT_SEED_WALL.md "Cost"): the edge
    /// and Lockdown's closed holes kept in step brick by brick agree with a rebuild from scratch, a sweep's batch
    /// is the same size however big the wall grows, the hot chunks come first, and closure is decided once, as a
    /// hole's fourth brick lands, then sealed over time once Lockdown is on.
    /// </summary>
    public class SerpentWallEdgePoolTests
    {
        static readonly Vector2Int[] Four = { Vector2Int.right, Vector2Int.up, Vector2Int.left, Vector2Int.down };

        static SerpentWallEdgePool NewPool(int chunk = 3)
        {
            var pool = new SerpentWallEdgePool();
            pool.Reset(chunk);
            return pool;
        }

        static HashSet<Vector2Int> BruteEdge(HashSet<Vector2Int> filled)
        {
            var edge = new HashSet<Vector2Int>();
            foreach (var s in filled)
                foreach (var d in Four)
                    if (!filled.Contains(s + d)) edge.Add(s + d);
            return edge;
        }

        static HashSet<Vector2Int> BruteClosed(HashSet<Vector2Int> standing)
        {
            var closed = new HashSet<Vector2Int>();
            foreach (var s in standing)
                for (int dx = -1; dx <= 0; dx++)
                for (int dy = -1; dy <= 0; dy++)
                {
                    var c = new Vector2Int(s.x + dx, s.y + dy);
                    if (standing.Contains(c) && standing.Contains(new Vector2Int(c.x + 1, c.y)) &&
                        standing.Contains(new Vector2Int(c.x + 1, c.y + 1)) && standing.Contains(new Vector2Int(c.x, c.y + 1)))
                        closed.Add(c);
                }
            return closed;
        }

        static void AssertSame(HashSet<Vector2Int> expected, IReadOnlyCollection<Vector2Int> actual, string what)
        {
            Assert.AreEqual(expected.Count, actual.Count, $"{what} size");
            foreach (var s in actual) Assert.IsTrue(expected.Contains(s), $"{what} holds {s}, which a rebuild does not");
        }

        [Test]
        public void TheSeedStartsTheEdgeWithItsFourNeighbours()
        {
            var pool = NewPool();
            Assert.AreEqual(4, pool.EdgeCount);
            foreach (var d in Four) Assert.IsTrue(pool.IsEdge(d), $"{d}");
            Assert.IsTrue(pool.Filled.Contains(Vector2Int.zero));
            Assert.IsFalse(pool.Unfill(Vector2Int.zero), "the seed is never unfilled");
        }

        [Test]
        public void TheIncrementalEdgeAndClosureMatchARebuildAfterRandomGrowthAndLoss()
        {
            var pool = NewPool();
            var rng = new System.Random(20261208);
            var filled = new HashSet<Vector2Int> { Vector2Int.zero };
            var standing = new HashSet<Vector2Int> { Vector2Int.zero };
            var inFlight = new List<Vector2Int>();

            for (int step = 0; step < 4000; step++)
            {
                int roll = rng.Next(10);
                if (roll < 6)
                {
                    // Claim an edge site: pick one from the brute-force edge so the test does not trust the pool.
                    var edge = new List<Vector2Int>(BruteEdge(filled));
                    var site = edge[rng.Next(edge.Count)];
                    Assert.IsTrue(pool.Fill(site));
                    filled.Add(site);
                    inFlight.Add(site);
                }
                else if (roll < 9 && inFlight.Count > 0)
                {
                    int k = rng.Next(inFlight.Count);
                    var site = inFlight[k];
                    inFlight.RemoveAt(k);
                    pool.Land(site);
                    standing.Add(site);
                }
                else if (filled.Count > 1)
                {
                    var all = new List<Vector2Int>(filled);
                    var site = all[rng.Next(all.Count)];
                    if (site == Vector2Int.zero) continue;
                    Assert.IsTrue(pool.Unfill(site));
                    filled.Remove(site);
                    standing.Remove(site);
                    inFlight.Remove(site);
                }

                if (step % 97 == 0)
                {
                    AssertSame(BruteEdge(filled), pool.Edge, $"edge at step {step}");
                    AssertSame(BruteClosed(standing), pool.Closed, $"closed at step {step}");
                }
            }
            AssertSame(BruteEdge(filled), pool.Edge, "edge at the end");
            AssertSame(BruteClosed(standing), pool.Closed, "closed at the end");
        }

        [Test]
        public void ABatchIsTheSameSizeHoweverBigTheWallGrows()
        {
            var pool = NewPool();
            // A solid 61 x 61 wall: its edge spans dozens of chunks.
            for (int x = -30; x <= 30; x++)
            for (int y = -30; y <= 30; y++)
                pool.Fill(new Vector2Int(x, y));
            Assert.Greater(pool.ChunkCount, 20);

            var batch = new List<Vector2Int>();
            for (int sweep = 0; sweep < 50; sweep++)
                Assert.LessOrEqual(pool.NextBatch(3, 1, batch), 4, $"sweep {sweep}");
        }

        [Test]
        public void TheRoundRobinVisitsEveryEdgeChunk()
        {
            var pool = NewPool();
            for (int x = -12; x <= 12; x++)
            for (int y = -12; y <= 12; y++)
                pool.Fill(new Vector2Int(x, y));

            var batch = new List<Vector2Int>();
            while (pool.NextBatch(64, 0, batch) > 0) { }   // drain the hot queue the growth left
            var seen = new HashSet<Vector2Int>();
            for (int sweep = 0; sweep < pool.ChunkCount + 2; sweep++)
            {
                pool.NextBatch(0, 1, batch);
                foreach (var c in batch) seen.Add(c);
            }
            Assert.AreEqual(pool.ChunkCount, seen.Count);
        }

        [Test]
        public void NewEdgeAndTheSkimmerWakeAChunkAheadOfTheRoundRobin()
        {
            var pool = NewPool();
            for (int x = -12; x <= 12; x++)
            for (int y = -12; y <= 12; y++)
                pool.Fill(new Vector2Int(x, y));
            var batch = new List<Vector2Int>();
            while (pool.NextBatch(64, 0, batch) > 0) { }

            // Nothing hot: a hot-only batch is empty.
            Assert.AreEqual(0, pool.NextBatch(3, 0, batch));

            // A brick on the far right is claimed: its new edge's chunk is hot.
            pool.Fill(new Vector2Int(13, 0));
            pool.NextBatch(3, 0, batch);
            Assert.IsTrue(batch.Contains(pool.ChunkOf(new Vector2Int(14, 0))), "the claim's new edge is hot");

            // The skimmer passes the top edge: that chunk comes first.
            pool.WakeNear(new Vector2(0f, 13f), 1f);
            pool.NextBatch(3, 0, batch);
            Assert.IsTrue(batch.Contains(pool.ChunkOf(new Vector2Int(0, 13))), "the skimmed chunk is hot");

            // A brick shot out of the left edge reopens its site, and wakes it.
            pool.Unfill(new Vector2Int(-12, 0));
            pool.NextBatch(3, 0, batch);
            Assert.IsTrue(batch.Contains(pool.ChunkOf(new Vector2Int(-12, 0))), "the lost brick's site is hot");
        }

        [Test]
        public void AHoleClosesOnceAsItsFourthBrickLandsAndIsSealedOverTimeOnceLockdownIsOn()
        {
            var pool = NewPool();
            // The hole (0, 0) between the seed, (1, 0), (1, 1) and (0, 1).
            foreach (var s in new[] { new Vector2Int(1, 0), new Vector2Int(1, 1), new Vector2Int(0, 1) }) pool.Fill(s);
            pool.Land(new Vector2Int(1, 0));
            pool.Land(new Vector2Int(1, 1));
            Assert.IsFalse(pool.IsClosed(Vector2Int.zero), "three corners");
            pool.Land(new Vector2Int(0, 1));
            Assert.IsTrue(pool.IsClosed(Vector2Int.zero), "the fourth corner landed");

            // No Lockdown yet: nothing is queued.
            Assert.AreEqual(0, pool.PendingSeals);
            Assert.IsFalse(pool.TryNextSeal(out _));

            // Lockdown comes on: the hole already closed is queued once.
            pool.SetSealing(true);
            Assert.AreEqual(1, pool.PendingSeals);
            pool.QueueSeal(Vector2Int.zero);
            Assert.AreEqual(1, pool.PendingSeals, "a queued hole is not queued twice");
            Assert.IsTrue(pool.TryNextSeal(out var cell));
            Assert.AreEqual(Vector2Int.zero, cell);

            // A new hole closing while Lockdown is on is queued as its fourth brick lands.
            foreach (var s in new[] { new Vector2Int(2, 0), new Vector2Int(2, 1) }) pool.Fill(s);
            pool.Land(new Vector2Int(2, 0));
            Assert.AreEqual(0, pool.PendingSeals);
            pool.Land(new Vector2Int(2, 1));
            Assert.AreEqual(1, pool.PendingSeals);

            // A corner shot out before its turn: the hole opens and its queued seal is skipped.
            pool.Unfill(new Vector2Int(2, 1));
            Assert.IsFalse(pool.IsClosed(new Vector2Int(1, 0)));
            Assert.IsFalse(pool.TryNextSeal(out _));
        }

        [Test]
        public void TurningLockdownOnQueuesEveryClosedHoleOfABigWallOnce()
        {
            var pool = NewPool();
            for (int x = -5; x <= 5; x++)
            for (int y = -5; y <= 5; y++)
            {
                var s = new Vector2Int(x, y);
                pool.Fill(s);
                pool.Land(s);
            }
            Assert.AreEqual(100, pool.ClosedCount);
            pool.SetSealing(true);
            Assert.AreEqual(100, pool.PendingSeals);

            var seen = new HashSet<Vector2Int>();
            while (pool.TryNextSeal(out var cell)) Assert.IsTrue(seen.Add(cell), $"{cell} sealed twice");
            Assert.AreEqual(100, seen.Count);

            // Off and on again: queued afresh from the tracked closure, no rescan of the bricks needed.
            pool.SetSealing(false);
            Assert.AreEqual(0, pool.PendingSeals);
            pool.SetSealing(true);
            Assert.AreEqual(100, pool.PendingSeals);
        }

        [Test]
        public void ChunksAreSquareAndNegativeSitesFloor()
        {
            var pool = NewPool(3);
            Assert.AreEqual(new Vector2Int(0, 0), pool.ChunkOf(new Vector2Int(2, 2)));
            Assert.AreEqual(new Vector2Int(1, 0), pool.ChunkOf(new Vector2Int(3, 0)));
            Assert.AreEqual(new Vector2Int(-1, -1), pool.ChunkOf(new Vector2Int(-1, -3)));
            Assert.AreEqual(new Vector2Int(-2, 0), pool.ChunkOf(new Vector2Int(-4, 0)));
        }
    }
}
