#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The AI sword hand's search (<see cref="SwordfishSwordAutopilot.Look"/>) was made cheaper on 2026-12-02
    /// (Cleave I4: 12-19 ms a look on the host). Performance never changes the design, so this pins the new
    /// search against the one it replaced, kept here verbatim as <see cref="LookAsBefore"/>: on seeded prism
    /// fields, over many ship positions, reaches, domains and blade states, both must decide the same
    /// energize and pick the same target.
    /// </summary>
    [TestFixture]
    public class SwordfishSwordSearchTests
    {
        const float HardenedSearchMultiple = 1.6f; // the shipped default on SwordfishSwordAutopilot

        static readonly Domains[] PrismDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };

        static readonly FieldInfo TeamManagerField =
            typeof(Prism).GetField("teamManager", BindingFlags.Instance | BindingFlags.NonPublic);
        static readonly FieldInfo CurrentDomainField =
            typeof(PrismTeamManager).GetField("currentDomain", BindingFlags.Instance | BindingFlags.NonPublic);

        GameObject _indexGo;
        PrismSpatialIndex _index;
        readonly List<GameObject> _spawned = new();
        readonly List<Prism> _scratch = new();
        readonly HashSet<Prism> _ownAfterimage = new();

        [SetUp]
        public void SetUp()
        {
            Assert.IsNotNull(TeamManagerField, "Prism.teamManager was renamed: update this test's domain setup");
            Assert.IsNotNull(CurrentDomainField, "PrismTeamManager.currentDomain was renamed: update this test");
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
            _ownAfterimage.Clear();
            typeof(PrismSpatialIndex)
                .GetMethod("OnDestroy", BindingFlags.Instance | BindingFlags.NonPublic)
                .Invoke(_index, null);
            Object.DestroyImmediate(_indexGo);
        }

        /// <summary>The search as it shipped before 2026-12-02 (SwordfishSwordAutopilot.Think), with
        /// <c>sword.IsOwnAfterimage</c> passed in as a predicate. Do not optimise this copy.</summary>
        static SwordfishSwordAutopilot.SwordLook LookAsBefore(PrismSpatialIndex index, List<Prism> nearby,
            Vector3 shipPosition, float reach, float hardenedSearchMultiple, Domains domain, bool canEnergize,
            bool canPop, int energizeCrowd, System.Predicate<Prism> isOwnAfterimage)
        {
            index.QuerySphere(shipPosition, reach * hardenedSearchMultiple, nearby);

            Prism nearest = null;
            float nearestSq = reach * reach;
            bool hardenedNear = false;
            int inReach = 0;
            for (int i = 0; i < nearby.Count; i++)
            {
                var p = nearby[i];
                if (!p || p.destroyed || p.Domain == domain || isOwnAfterimage(p)) continue;
                if (canPop && p.prismProperties is { IsSuperShielded: true }) hardenedNear = true;
                float sq = (p.transform.position - shipPosition).sqrMagnitude;
                if (sq < reach * reach) inReach++;
                if (sq < nearestSq)
                {
                    nearestSq = sq;
                    nearest = p;
                }
            }
            nearby.Clear();

            return canEnergize && (hardenedNear || inReach >= energizeCrowd)
                ? new SwordfishSwordAutopilot.SwordLook(true, null)
                : new SwordfishSwordAutopilot.SwordLook(false, nearest);
        }

        Prism Spawn(Vector3 position, Domains domain)
        {
            var go = new GameObject("sword search prism");
            go.transform.position = position;
            var prism = go.AddComponent<Prism>(); // RequireComponent adds the PrismTeamManager
            var team = go.GetComponent<PrismTeamManager>();
            CurrentDomainField.SetValue(team, domain);
            TeamManagerField.SetValue(prism, team);
            prism.SpatialIndexId = _index.Register(prism);
            _spawned.Add(go);
            return prism;
        }

        /// <summary>A seeded field: prisms of three domains scattered through a box, some hardened, some
        /// destroyed on the managed side only, some the hand's own afterimage.</summary>
        void BuildField(int seed, int count, float halfSize)
        {
            var rng = new System.Random(seed);
            for (int i = 0; i < count; i++)
            {
                var pos = new Vector3(
                    (float)(rng.NextDouble() * 2 - 1) * halfSize,
                    (float)(rng.NextDouble() * 2 - 1) * halfSize,
                    (float)(rng.NextDouble() * 2 - 1) * halfSize);
                var prism = Spawn(pos, PrismDomains[rng.Next(PrismDomains.Length)]);
                double roll = rng.NextDouble();
                if (roll < 0.04) prism.prismProperties = new PrismProperties { IsSuperShielded = true };
                else if (roll < 0.10) prism.prismProperties = new PrismProperties();
                if (rng.NextDouble() < 0.03) prism.destroyed = true;
                if (rng.NextDouble() < 0.05) _ownAfterimage.Add(prism);
            }
        }

        bool IsOwnAfterimage(Prism p) => _ownAfterimage.Contains(p);

        [TestCase(11, 2500, 120f)]
        [TestCase(29, 1200, 60f)]
        [TestCase(47, 3000, 250f)]
        public void NewSearch_DecidesWhatTheOldSearchDecided(int seed, int prismCount, float halfSize)
        {
            BuildField(seed, prismCount, halfSize);
            var rng = new System.Random(seed * 7919);
            System.Predicate<Prism> own = IsOwnAfterimage;
            int energized = 0, swung = 0, idle = 0;

            for (int trial = 0; trial < 400; trial++)
            {
                // Some ships outside the field, so some looks find nothing.
                float spread = halfSize * 1.3f;
                var ship = new Vector3(
                    (float)(rng.NextDouble() * 2 - 1) * spread,
                    (float)(rng.NextDouble() * 2 - 1) * spread,
                    (float)(rng.NextDouble() * 2 - 1) * spread);
                // Short reaches (the bucket walk) and long ones (the linear scan) in turn.
                float reachSpan = trial % 2 == 0 ? halfSize * 0.15f : halfSize * 0.8f;
                float reach = 5f + (float)rng.NextDouble() * reachSpan;
                var domain = PrismDomains[rng.Next(PrismDomains.Length)];
                bool canEnergize = rng.Next(2) == 0;
                bool canPop = rng.Next(2) == 0;
                int crowd = 1 + rng.Next(40);

                var before = LookAsBefore(_index, _scratch, ship, reach, HardenedSearchMultiple, domain,
                    canEnergize, canPop, crowd, own);
                var now = SwordfishSwordAutopilot.Look(_index, _scratch, ship, reach, HardenedSearchMultiple,
                    domain, canEnergize, canPop, crowd, own);

                string context = $"trial {trial}: ship {ship}, reach {reach:0.00}, domain {domain}, " +
                                 $"canEnergize {canEnergize}, canPop {canPop}, crowd {crowd}";
                Assert.AreEqual(before.Energize, now.Energize, "energize differs - " + context);
                Assert.AreSame(before.Nearest, now.Nearest, "target differs - " + context);
                Assert.IsEmpty(_scratch, "the search must leave its scratch list empty");

                if (before.Energize) energized++;
                else if (before.Nearest) swung++;
                else idle++;
            }

            // Every outcome must be exercised, or the comparison proves less than it claims.
            Assert.Greater(energized, 10, "too few energize decisions to compare");
            Assert.Greater(swung, 10, "too few swings to compare");
            Assert.Greater(idle, 10, "too few empty looks to compare");
        }
    }
}
#endif
