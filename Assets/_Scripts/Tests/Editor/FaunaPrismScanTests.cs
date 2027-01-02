#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="FaunaPrismScan"/> skips questions whose answer cannot matter. These tests hold it to the loop it
    /// replaced in <c>LightFauna.UpdateBehavior</c>, kept below as <see cref="OldScan"/>: the same prisms must give the
    /// same meal and exactly the same separation, for every diet, in and out of a Frenzy, with paint and dead prisms.
    /// </summary>
    [TestFixture]
    public class FaunaPrismScanTests
    {
        /// <summary>Stands in for a creature: edibility depends on the prism AND on where it stands (a nucleus), like
        /// the real diet rule.</summary>
        readonly struct Rules : IFaunaPrismScanRules
        {
            readonly HashSet<Prism> _inedible, _hunted, _own;
            readonly int[] _asked;

            public Rules(HashSet<Prism> inedible, HashSet<Prism> hunted, HashSet<Prism> own, int[] asked)
            {
                _inedible = inedible;
                _hunted = hunted;
                _own = own;
                _asked = asked;
            }

            public bool IsEdible(Prism prism, Vector3 position)
            {
                _asked[0]++;
                return !_inedible.Contains(prism) && (position - new Vector3(20f, 0f, 0f)).sqrMagnitude > 25f * 25f;
            }

            public bool IsHuntedBody(HealthPrism body) => _hunted.Contains(body);
            public bool IsOwnDomain(HealthPrism body) => _own.Contains(body);
        }

        readonly List<GameObject> _spawned = new();
        float _preference;

        [SetUp]
        public void SetUp() => _preference = PaintedPrey.Preference;

        [TearDown]
        public void TearDown()
        {
            PaintedPrey.Preference = _preference;
            foreach (var go in _spawned)
            {
                if (!go) continue;
                PaintedPrey.Forget(go.GetComponent<Prism>());
                Object.DestroyImmediate(go);
            }
            _spawned.Clear();
        }

        /// <summary>The scan as LightFauna ran it until 2026-12-30, its rules asked through the same interface.</summary>
        static FaunaPrismScan.Result OldScan(List<Prism> prisms, int count, Vector3 myPosition, FaunaDiet diet,
            float separationRadiusSqr, bool dropFriendlyAvoidance, Vector3 separation, Rules rules)
        {
            int neighborCount = 0;
            Prism feedCandidate = null;
            float bestFeedSqr = float.PositiveInfinity;

            for (int pi = 0; pi < count; pi++)
            {
                var prism = prisms[pi];
                if (!prism || prism.destroyed) continue;

                Vector3 prismPosition = prism.transform.position;
                Vector3 diff = myPosition - prismPosition;
                float sqr = diff.sqrMagnitude;
                if (sqr <= 0f) continue;

                if (diet == FaunaDiet.Predator && prism is HealthPrism preyBody)
                {
                    if (rules.IsHuntedBody(preyBody))
                    {
                        neighborCount++;
                        continue;
                    }
                }

                if (prism is HealthPrism otherHealthBlock)
                {
                    neighborCount++;
                    if (diet == FaunaDiet.Herbivore && rules.IsEdible(prism, prismPosition))
                    {
                        float rank = PaintedPrey.Rank(prism, sqr);
                        if (rank < bestFeedSqr)
                        {
                            bestFeedSqr = rank;
                            feedCandidate = prism;
                        }
                        continue;
                    }

                    bool sameDomain = rules.IsOwnDomain(otherHealthBlock);
                    if (sqr < separationRadiusSqr && !(dropFriendlyAvoidance && sameDomain))
                        separation += diff / sqr;
                    continue;
                }

                if (diet == FaunaDiet.Herbivore)
                {
                    float rank = PaintedPrey.Rank(prism, sqr);
                    if (rank < bestFeedSqr && rules.IsEdible(prism, prismPosition))
                    {
                        bestFeedSqr = rank;
                        feedCandidate = prism;
                    }
                }
            }
            return new FaunaPrismScan.Result { Meal = feedCandidate, Separation = separation, Neighbors = neighborCount };
        }

        [Test]
        public void Scan_MatchesTheLoopItReplaced(
            [Values(FaunaDiet.Herbivore, FaunaDiet.Predator, FaunaDiet.Pollinator)] FaunaDiet diet,
            [Values(false, true)] bool frenzy,
            [Values(1f, 3f)] float paintPreference)
        {
            PaintedPrey.Preference = paintPreference;
            var rng = new System.Random(20261230);
            int oldAsked = 0, newAsked = 0, meals = 0, pushes = 0;

            for (int round = 0; round < 12; round++)
            {
                var prisms = new List<Prism>();
                var inedible = new HashSet<Prism>();
                var hunted = new HashSet<Prism>();
                var own = new HashSet<Prism>();
                Vector3 self = Point(rng, 10f);

                for (int i = 0; i < 150; i++)
                {
                    var go = new GameObject("scan prism");
                    _spawned.Add(go);
                    // Whole units now and then, so equal distances happen and the walk order has to decide the tie.
                    Vector3 at = Point(rng, 60f);
                    if (i % 5 == 0) at = self + new Vector3(0f, i % 10 == 0 ? 30f : -30f, 0f);
                    if (i == 77) at = self;
                    go.transform.position = at;
                    Prism prism = rng.Next(3) == 0 ? go.AddComponent<Prism>() : go.AddComponent<HealthPrism>();
                    // Round 0 has no food at all; later rounds go from scarce to plentiful.
                    if (round == 0 || rng.Next(12) >= round) inedible.Add(prism);
                    if (rng.Next(4) == 0) hunted.Add(prism);
                    if (rng.Next(2) == 0) own.Add(prism);
                    if (rng.Next(10) == 0) prism.destroyed = true;
                    if (rng.Next(6) == 0) PaintedPrey.Mark(prism);
                    prisms.Add(prism);
                }
                Object.DestroyImmediate(prisms[5].gameObject); // gone since the snapshot

                Vector3 vessels = Point(rng, 0.1f);
                int[] askedOld = { 0 }, askedNew = { 0 };
                var was = OldScan(prisms, prisms.Count, self, diet, 45f * 45f, frenzy, vessels,
                    new Rules(inedible, hunted, own, askedOld));
                var now = FaunaPrismScan.Run(prisms, prisms.Count, self, diet, 45f * 45f, frenzy, vessels,
                    new Rules(inedible, hunted, own, askedNew));

                Assert.AreSame(was.Meal, now.Meal, $"round {round}: the meal");
                Assert.IsTrue(was.Separation.Equals(now.Separation),
                    $"round {round}: separation {was.Separation:R} became {now.Separation:R}");
                Assert.AreEqual(was.Neighbors, now.Neighbors, $"round {round}: neighbours");
                oldAsked += askedOld[0];
                newAsked += askedNew[0];
                if (now.Meal) meals++;
                if (!now.Separation.Equals(vessels)) pushes++;
            }

            Assert.Greater(pushes, 0, "no round pushed: the field tests nothing");
            if (diet == FaunaDiet.Herbivore)
            {
                Assert.Greater(meals, 0, "no round had a meal: the field tests nothing");
                Assert.Less(newAsked, oldAsked, "the scan is meant to ask the diet rule about fewer prisms");
            }
        }

        static Vector3 Point(System.Random rng, float half) => new(
            ((float)rng.NextDouble() * 2f - 1f) * half,
            ((float)rng.NextDouble() * 2f - 1f) * half,
            ((float)rng.NextDouble() * 2f - 1f) * half);
    }
}
#endif
