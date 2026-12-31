#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using NUnit.Framework;
using Unity.Collections;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Tests for <see cref="PrismSpatialIndex"/>'s query views (Docs/SPATIAL_INDEX.md):
    ///
    ///   - QuerySphere gathers live prisms by stored position (the Phase 2
    ///     replacement for Physics.OverlapSphere against prisms)
    ///   - IsAnyPrismWithin boolean probe, including the wide-radius linear-scan
    ///     fallback path
    ///   - Lifecycle visibility: MarkDestroyed / MarkRestored / Unregister /
    ///     UpdatePosition (the movers contract fauna bodies and bond steering
    ///     rely on)
    ///   - Reservation claims: TryReserve / IsPositionOccupied / ReleaseReservation
    ///
    /// Edit mode doesn't run MonoBehaviour lifecycle callbacks for regular
    /// scripts, so Awake/OnDestroy are invoked explicitly to allocate and
    /// dispose the index's persistent native containers.
    /// </summary>
    [TestFixture]
    public class PrismSpatialIndexTests
    {
        GameObject _indexGo;
        PrismSpatialIndex _index;
        readonly List<GameObject> _spawned = new();
        readonly List<Prism> _results = new();

        [SetUp]
        public void SetUp()
        {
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

            // Dispose the persistent NativeArrays - OnDestroy doesn't run for
            // regular scripts in edit mode, and leaked Persistent allocations
            // spam the console across test runs.
            typeof(PrismSpatialIndex)
                .GetMethod("OnDestroy", BindingFlags.Instance | BindingFlags.NonPublic)
                .Invoke(_index, null);
            Object.DestroyImmediate(_indexGo);
        }

        Prism SpawnRegisteredPrism(Vector3 position)
        {
            var go = new GameObject("test prism");
            go.transform.position = position;
            var prism = go.AddComponent<Prism>();
            prism.SpatialIndexId = _index.Register(prism);
            _spawned.Add(go);
            return prism;
        }

        /// <summary>
        /// Queries pick bucket-walk vs linear-scan by comparing the probe's bucket
        /// AABB volume against the slot high-water mark, so a near-empty test index
        /// routes everything to the linear path. Registering distant padding raises
        /// the mark enough that a tight-radius probe (radius 4 → 2³ = 8 buckets)
        /// takes the bucket walk.
        /// </summary>
        void SpawnPaddingPrisms(int count)
        {
            for (int i = 0; i < count; i++)
                SpawnRegisteredPrism(new Vector3(2000f + 30f * i, 0f, 0f));
        }

        [Test]
        public void QuerySphere_EmptyIndex_ReturnsZero()
        {
            int count = _index.QuerySphere(Vector3.zero, 50f, _results);

            Assert.AreEqual(0, count);
            Assert.IsEmpty(_results);
        }

        [Test]
        public void QuerySphere_FindsPrismWithinRadius_ExcludesPrismOutside()
        {
            var near = SpawnRegisteredPrism(new Vector3(3f, 0f, 0f));
            SpawnRegisteredPrism(new Vector3(100f, 0f, 0f));

            int count = _index.QuerySphere(Vector3.zero, 10f, _results);

            Assert.AreEqual(1, count);
            Assert.AreSame(near, _results[0]);
        }

        [Test]
        public void QuerySphere_BucketWalkPath_FindsPrismWithinRadius()
        {
            SpawnPaddingPrisms(10); // raise the slot count above the 8-bucket AABB
            var near = SpawnRegisteredPrism(new Vector3(3f, 0f, 0f));
            SpawnRegisteredPrism(new Vector3(100f, 0f, 0f));

            int count = _index.QuerySphere(Vector3.zero, 4f, _results);

            Assert.AreEqual(1, count);
            Assert.AreSame(near, _results[0]);
        }

        [Test]
        public void QuerySphere_ClearsResultsBetweenCalls()
        {
            SpawnRegisteredPrism(Vector3.zero);

            _index.QuerySphere(Vector3.zero, 10f, _results);
            int count = _index.QuerySphere(new Vector3(500f, 0f, 0f), 10f, _results);

            Assert.AreEqual(0, count);
            Assert.IsEmpty(_results);
        }

        [Test]
        public void QuerySphere_ExcludesDestroyed_IncludesAfterRestore()
        {
            var prism = SpawnRegisteredPrism(Vector3.zero);

            _index.MarkDestroyed(prism.SpatialIndexId);
            Assert.AreEqual(0, _index.QuerySphere(Vector3.zero, 10f, _results),
                "Destroyed mass must not appear in neighborhood queries.");

            _index.MarkRestored(prism.SpatialIndexId);
            Assert.AreEqual(1, _index.QuerySphere(Vector3.zero, 10f, _results),
                "Restored mass must re-enter neighborhood queries.");
        }

        [Test]
        public void QuerySphere_ExcludesUnregistered()
        {
            var prism = SpawnRegisteredPrism(Vector3.zero);

            _index.Unregister(prism.SpatialIndexId);

            Assert.AreEqual(0, _index.QuerySphere(Vector3.zero, 10f, _results));
        }

        [Test]
        public void UpdatePosition_MovesPrismBetweenBuckets()
        {
            // The movers contract: bond steering and swimming fauna bodies push
            // fresh positions in; queries must see the prism where it IS, not
            // where it registered. 50m guarantees a bucket-key change (8m buckets);
            // padding forces the bucket-walk path so rebucketing is what's tested.
            SpawnPaddingPrisms(10);
            var prism = SpawnRegisteredPrism(Vector3.zero);
            var newPosition = new Vector3(50f, 0f, 0f);
            prism.transform.position = newPosition;

            _index.UpdatePosition(prism.SpatialIndexId, newPosition);

            Assert.AreEqual(0, _index.QuerySphere(Vector3.zero, 4f, _results),
                "Old site must read empty after the move.");
            Assert.AreEqual(1, _index.QuerySphere(newPosition, 4f, _results),
                "New site must contain the moved prism.");
        }

        [Test]
        public void QuerySphere_WideRadius_LinearScanPath_FindsAll()
        {
            // Radius 500 spans far more 8m buckets than the index has slots,
            // forcing the linear hot-array fallback. Results must match the
            // bucket-walk path's.
            var a = SpawnRegisteredPrism(new Vector3(10f, 0f, 0f));
            var b = SpawnRegisteredPrism(new Vector3(0f, 200f, 0f));
            SpawnRegisteredPrism(new Vector3(0f, 0f, 5000f)); // outside even the wide probe

            int count = _index.QuerySphere(Vector3.zero, 500f, _results);

            Assert.AreEqual(2, count);
            CollectionAssert.AreEquivalent(new[] { a, b }, _results);
        }

        [Test]
        public void IsAnyPrismWithin_RespectsRadius_OnBothStrategies()
        {
            SpawnPaddingPrisms(10); // tight radii now take the bucket walk
            SpawnRegisteredPrism(new Vector3(3f, 0f, 0f));

            // Bucket-walk path (radius 4 → 8-bucket AABB ≤ slot count).
            Assert.IsTrue(_index.IsAnyPrismWithin(Vector3.zero, 4f));
            Assert.IsFalse(_index.IsAnyPrismWithin(new Vector3(0f, 50f, 0f), 4f));

            // Linear-scan path (radius 500 → AABB far exceeds slot count).
            Assert.IsTrue(_index.IsAnyPrismWithin(Vector3.zero, 500f));
            Assert.IsFalse(_index.IsAnyPrismWithin(new Vector3(0f, 50000f, 0f), 500f));
        }

        [Test]
        public void QuerySphere_SkipsDestroyedManagedRefs()
        {
            // A prism destroyed without Unregister (no lifecycle callbacks in
            // edit mode) leaves a fake-null managed ref - queries must skip it
            // rather than hand callers a dead object.
            var prism = SpawnRegisteredPrism(Vector3.zero);
            Object.DestroyImmediate(prism.gameObject);

            int count = _index.QuerySphere(Vector3.zero, 10f, _results);

            Assert.AreEqual(0, count);
        }

        [Test]
        public void TryReserve_ClaimsSite_SecondClaimFails_ReleaseFrees()
        {
            var site = new Vector3(4f, 4f, 4f);

            Assert.IsTrue(_index.TryReserve(site, 3f), "First claim on a free site must succeed.");
            Assert.IsFalse(_index.TryReserve(site, 3f), "Second claim on the same site must fail.");
            Assert.IsTrue(_index.IsPositionOccupied(site, 3f));

            _index.ReleaseReservation(site);

            Assert.IsFalse(_index.IsPositionOccupied(site, 3f));
            Assert.IsTrue(_index.TryReserve(site, 3f), "Released site must be claimable again.");
        }

        [Test]
        public void TryReserve_FailsOnSiteOccupiedByLivePrism()
        {
            SpawnRegisteredPrism(Vector3.zero);

            Assert.IsFalse(_index.TryReserve(new Vector3(1f, 0f, 0f), 3f),
                "A live prism within clearRadius must block the claim.");
            Assert.IsTrue(_index.TryReserve(new Vector3(50f, 0f, 0f), 3f),
                "A site beyond clearRadius must remain claimable.");
        }

        // ---- Cell density view (Phase 3) ------------------------------------
        // Binding against a REAL cell needs Cell's runtime grid builder + config
        // and is play-mode territory; what edit mode can lock down is that the
        // cell-view hooks riding every lifecycle call are robust with no cells
        // present (Cell.ActiveCells only populates via OnEnable at runtime, so
        // every Register/MarkDestroyed/MarkRestored/Unregister above already
        // exercises BindCell/UnbindCell with a null binding) and that the
        // domain-change forwarder rejects bad indices.

        [Test]
        public void ForwardDomainChangeToCell_InvalidOrUnboundIndex_DoesNotThrow()
        {
            var prism = SpawnRegisteredPrism(Vector3.zero);

            Assert.DoesNotThrow(() => _index.ForwardDomainChangeToCell(-1));
            Assert.DoesNotThrow(() => _index.ForwardDomainChangeToCell(9999));
            // Valid slot, but no cell bound (open space) - must be a clean no-op.
            Assert.DoesNotThrow(() => _index.ForwardDomainChangeToCell(prism.SpatialIndexId));
        }

        [Test]
        public void FullLifecycle_WithNoCellsPresent_KeepsQueryViewsConsistent()
        {
            // Register → destroy → restore → unregister, end to end, with the
            // cell-view hooks firing at every step against an empty cell registry.
            var prism = SpawnRegisteredPrism(Vector3.zero);

            _index.MarkDestroyed(prism.SpatialIndexId);
            Assert.IsFalse(_index.IsAnyPrismWithin(Vector3.zero, 10f));

            _index.MarkRestored(prism.SpatialIndexId);
            Assert.IsTrue(_index.IsAnyPrismWithin(Vector3.zero, 10f));

            _index.Unregister(prism.SpatialIndexId);
            Assert.IsFalse(_index.IsAnyPrismWithin(Vector3.zero, 10f));
            Assert.AreEqual(0, _index.QuerySphere(Vector3.zero, 10f, _results));
        }

        // ---- Cell-volume summation view (CellVolumeSumJob) -------------------
        // Binding is normally written only by Cell.AddBlock/RemoveBlock; edit mode
        // has no live cells, so these tests drive SetCellBinding/UpdateCellVolume
        // directly to lock down the job's filter + accumulation semantics.

        float[] NewResults() => new float[PrismSpatialIndex.CellVolumeResultCount];

        Prism SpawnBoundPrism(Vector3 position, short cellId, bool envMass, Domains domain, float volume)
        {
            var prism = SpawnRegisteredPrism(position);
            _index.SetCellBinding(prism.SpatialIndexId, cellId, envMass, domain);
            _index.UpdateCellVolume(prism.SpatialIndexId, volume);
            return prism;
        }

        [Test]
        public void SumCellVolumes_SumsOnlyTheBoundCell_ByDomainSlot()
        {
            SpawnBoundPrism(Vector3.zero, 7, true, Domains.Jade, 10f);
            SpawnBoundPrism(new Vector3(5f, 0f, 0f), 7, true, Domains.Ruby, 20f);
            SpawnBoundPrism(new Vector3(10f, 0f, 0f), 8, true, Domains.Jade, 40f); // other cell
            SpawnRegisteredPrism(new Vector3(15f, 0f, 0f));                        // unbound

            var results = NewResults();
            Assert.IsTrue(_index.SumCellVolumes(7, Vector3.zero, 0f, results));

            Assert.AreEqual(10f, results[PrismSpatialIndex.CellVolumeBySlot + 0], 1e-4f); // Jade
            Assert.AreEqual(20f, results[PrismSpatialIndex.CellVolumeBySlot + 1], 1e-4f); // Ruby
            Assert.AreEqual(30f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);
            Assert.AreEqual(30f, results[PrismSpatialIndex.CellEnvVolumeTotal], 1e-4f);
            // No nucleus zone → the whole cell is the feeding ground.
            Assert.AreEqual(30f, results[PrismSpatialIndex.CellExteriorEnvVolumeTotal], 1e-4f);

            Assert.IsTrue(_index.SumCellVolumes(8, Vector3.zero, 0f, results));
            Assert.AreEqual(40f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);
        }

        [Test]
        public void SumCellVolumes_FaunaBody_IsVolumeOnly()
        {
            SpawnBoundPrism(Vector3.zero, 7, false, Domains.Gold, 12f); // fauna body

            var results = NewResults();
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);

            Assert.AreEqual(12f, results[PrismSpatialIndex.CellVolumeBySlot + 2], 1e-4f);
            Assert.AreEqual(12f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellEnvVolumeTotal], 1e-4f,
                "Fauna bodies feed volume but must not read as environment mass.");
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellExteriorEnvVolumeTotal], 1e-4f);
        }

        [Test]
        public void SumCellVolumes_SplitsEnvironmentMassAcrossTheNucleusBoundary()
        {
            SpawnBoundPrism(new Vector3(2f, 0f, 0f), 7, true, Domains.Jade, 10f);   // inside r=5
            SpawnBoundPrism(new Vector3(50f, 0f, 0f), 7, true, Domains.Ruby, 20f);  // outside

            var results = NewResults();
            _index.SumCellVolumes(7, Vector3.zero, 25f, results); // radiusSqr = 5²

            Assert.AreEqual(10f, results[PrismSpatialIndex.CellNucleusEnvVolumeBySlot + 0], 1e-4f,
                "Interior environment mass is the territorial claim.");
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellNucleusEnvVolumeBySlot + 1], 1e-4f);
            Assert.AreEqual(20f, results[PrismSpatialIndex.CellExteriorEnvVolumeTotal], 1e-4f,
                "Exterior environment mass is the contested feeding ground.");
            Assert.AreEqual(30f, results[PrismSpatialIndex.CellEnvVolumeTotal], 1e-4f);
        }

        [Test]
        public void SumCellVolumes_ExcludesDestroyed_AndFreedSlots()
        {
            var prism = SpawnBoundPrism(Vector3.zero, 7, true, Domains.Jade, 10f);
            var results = NewResults();

            _index.MarkDestroyed(prism.SpatialIndexId);
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f,
                "Destroyed mass weighs nothing.");

            _index.MarkRestored(prism.SpatialIndexId);
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(10f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f,
                "Restored mass weighs again (binding was set manually — no cells in edit mode).");

            _index.Unregister(prism.SpatialIndexId);
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f,
                "A freed slot must not keep contributing through the free-list window.");
        }

        [Test]
        public void ClearCellBinding_OnlyReleasesTheOwningCell()
        {
            var prism = SpawnBoundPrism(Vector3.zero, 7, true, Domains.Jade, 10f);
            var results = NewResults();

            _index.ClearCellBinding(prism.SpatialIndexId, 8); // not the owner — no-op
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(10f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);

            _index.ClearCellBinding(prism.SpatialIndexId, 7);
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);
        }

        [Test]
        public void TryScheduleCellVolumeSum_MatchesSyncResults()
        {
            // The async path (snapshot + worker-thread job) must produce exactly
            // the sums the sync .Run() path does — same job, point-in-time copy.
            SpawnBoundPrism(new Vector3(2f, 0f, 0f), 7, true, Domains.Jade, 10f);   // inside r=5 nucleus
            SpawnBoundPrism(new Vector3(50f, 0f, 0f), 7, true, Domains.Ruby, 20f);  // outside
            SpawnBoundPrism(new Vector3(60f, 0f, 0f), 7, false, Domains.Gold, 30f); // fauna body

            var sync = NewResults();
            Assert.IsTrue(_index.SumCellVolumes(7, Vector3.zero, 25f, sync));

            var native = new NativeArray<float>(PrismSpatialIndex.CellVolumeResultCount, Allocator.Persistent);
            try
            {
                Assert.IsTrue(_index.TryScheduleCellVolumeSum(7, Vector3.zero, 25f, native, out var handle));
                handle.Complete();
                for (int i = 0; i < PrismSpatialIndex.CellVolumeResultCount; i++)
                    Assert.AreEqual(sync[i], native[i], 1e-4f, $"result slot {i} diverged between sync and async paths");
            }
            finally
            {
                native.Dispose();
            }
        }

        [Test]
        public void ClearAllCellBindings_ReleasesEveryBindingOfThatCellOnly()
        {
            SpawnBoundPrism(Vector3.zero, 7, true, Domains.Jade, 10f);
            SpawnBoundPrism(new Vector3(5f, 0f, 0f), 7, false, Domains.Ruby, 20f);
            SpawnBoundPrism(new Vector3(10f, 0f, 0f), 8, true, Domains.Gold, 40f);

            _index.ClearAllCellBindings(7);

            var results = NewResults();
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(0f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);
            _index.SumCellVolumes(8, Vector3.zero, 0f, results);
            Assert.AreEqual(40f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f,
                "Another cell's bindings must survive the bulk clear.");
        }
        // ------------------------------------------------------------------
        // Virtual entries (data-driven prisms with no GameObject Prism yet)
        // ------------------------------------------------------------------

        /// <summary>Test owner: materialises a member by spawning + registering a real
        /// prism at the member's stored position (what a swarm proxy does).</summary>
        sealed class TestVirtualOwner : IVirtualPrismOwner
        {
            public PrismSpatialIndexTests Fixture;
            public readonly Dictionary<int, Vector3> Positions = new();
            public readonly Dictionary<int, Prism> Materialised = new();
            public int Calls;
            public bool Refuse;

            public Prism MaterialiseVirtualPrism(int slot)
            {
                Calls++;
                if (Refuse) return null;
                if (Materialised.TryGetValue(slot, out var existing)) return existing;
                var prism = Fixture.SpawnRegisteredPrism(Positions[slot]);
                Materialised[slot] = prism;
                return prism;
            }
        }

        TestVirtualOwner NewOwner() => new TestVirtualOwner { Fixture = this };

        int AddVirtual(TestVirtualOwner owner, int slot, Vector3 position, int domain = 0, float volume = 1f)
        {
            owner.Positions[slot] = position;
            return _index.RegisterVirtual(owner, slot, position, domain, volume);
        }

        readonly List<int> _ids = new();

        [Test]
        public void Virtual_IsSeenByIdQueryAndProbes_ButNotByPrismListQueries()
        {
            var owner = NewOwner();
            int id = AddVirtual(owner, 3, Vector3.zero);

            Assert.IsTrue(_index.IsVirtual(id));
            Assert.IsTrue(_index.IsLiveVirtual(id));
            Assert.AreEqual(1, _index.VirtualCount);
            Assert.IsTrue(_index.IsAnyPrismWithin(Vector3.zero, 2f), "Occupancy must see virtual members.");
            Assert.AreEqual(1, _index.QuerySphereIds(Vector3.zero, 5f, _ids));
            Assert.AreEqual(id, _ids[0]);
            Assert.IsTrue(_index.TryGetVirtual(id, out var o, out int slot));
            Assert.AreSame(owner, o);
            Assert.AreEqual(3, slot);

            // Sensing through the Prism-list queries never materialises.
            Assert.AreEqual(0, _index.QuerySphere(Vector3.zero, 5f, _results));
            Assert.AreEqual(0, _index.QuerySegment(new Vector3(-5f, 0f, 0f), new Vector3(5f, 0f, 0f), 2f, _results));
            Assert.AreEqual(0, _index.CopyLivePrisms(_results));
            Assert.IsNull(_index.ResolvePrism(id, materialise: false));
            Assert.AreEqual(0, owner.Calls);
        }

        [Test]
        public void Virtual_BucketWalkPath_FindsVirtualEntry()
        {
            SpawnPaddingPrisms(40);
            var owner = NewOwner();
            int id = AddVirtual(owner, 0, new Vector3(1f, 1f, 1f));

            Assert.AreEqual(1, _index.QuerySphereIds(Vector3.zero, 4f, _ids));
            Assert.AreEqual(id, _ids[0]);
        }

        [Test]
        public void Virtual_Materialise_SuspendsSlot_SoMemberCountsOnce()
        {
            var owner = NewOwner();
            int id = AddVirtual(owner, 1, Vector3.zero);
            int liveBefore = _index.LiveCount;

            var prism = _index.ResolvePrism(id, materialise: true);
            Assert.IsNotNull(prism);
            Assert.AreEqual(1, owner.Calls);
            Assert.IsFalse(_index.IsLiveVirtual(id), "Materialising must suspend the virtual slot.");
            Assert.IsTrue(_index.IsVirtual(id), "Suspended slots keep their owner record.");
            Assert.AreEqual(liveBefore, _index.LiveCount, "Proxy registered, virtual suspended: net count unchanged.");

            // Exactly one entry for the member: the proxy's real slot.
            Assert.AreEqual(1, _index.QuerySphereIds(Vector3.zero, 5f, _ids));
            Assert.AreEqual(prism.SpatialIndexId, _ids[0]);
            Assert.AreEqual(1, _index.QuerySphere(Vector3.zero, 5f, _results));

            // A suspended slot does not materialise again.
            Assert.IsNull(_index.ResolvePrism(id, materialise: true));
            Assert.AreEqual(1, owner.Calls);
        }

        [Test]
        public void Virtual_RefusedMaterialise_LeavesSlotLive()
        {
            var owner = NewOwner();
            owner.Refuse = true;
            int id = AddVirtual(owner, 0, Vector3.zero);

            Assert.IsNull(_index.ResolvePrism(id, materialise: true));
            Assert.IsTrue(_index.IsLiveVirtual(id));
        }

        [Test]
        public void Virtual_ResumeAfterProxyRetires_ReentersQueriesAtUpdatedPosition()
        {
            var owner = NewOwner();
            int id = AddVirtual(owner, 0, Vector3.zero);
            var proxy = _index.ResolvePrism(id, materialise: true);

            // Proxy retires: its slot goes, the member continues as data elsewhere.
            _index.Unregister(proxy.SpatialIndexId);
            proxy.SpatialIndexId = -1;
            var moved = new Vector3(100f, 0f, 0f);
            _index.UpdatePosition(id, moved);
            _index.SetVirtualSuspended(id, false);

            Assert.IsTrue(_index.IsLiveVirtual(id));
            Assert.AreEqual(0, _index.QuerySphereIds(Vector3.zero, 5f, _ids));
            Assert.AreEqual(1, _index.QuerySphereIds(moved, 5f, _ids));
            Assert.AreEqual(id, _ids[0]);
        }

        [Test]
        public void Virtual_UpdatePositionsBatch_RebucketsEveryEntry()
        {
            SpawnPaddingPrisms(40);
            var owner = NewOwner();
            int a = AddVirtual(owner, 0, Vector3.zero);
            int b = AddVirtual(owner, 1, new Vector3(1f, 0f, 0f));

            var ids = new NativeArray<int>(new[] { a, b }, Allocator.TempJob);
            var pos = new NativeArray<Unity.Mathematics.float3>(2, Allocator.TempJob);
            pos[0] = new Unity.Mathematics.float3(300f, 0f, 0f);
            pos[1] = new Unity.Mathematics.float3(301f, 0f, 0f);
            _index.UpdatePositionsBatch(ids, pos);
            ids.Dispose();
            pos.Dispose();

            Assert.AreEqual(0, _index.QuerySphereIds(Vector3.zero, 4f, _ids), "Old buckets must be vacated.");
            Assert.AreEqual(2, _index.QuerySphereIds(new Vector3(300f, 0f, 0f), 4f, _ids));
        }

        [Test]
        public void Virtual_CellMass_CountsOnce_AcrossMaterialisation()
        {
            var owner = NewOwner();
            int id = AddVirtual(owner, 0, Vector3.zero, (int)Domains.Gold, 12f);
            _index.SetCellBinding(id, 7, false, Domains.Gold);
            _index.UpdateCellVolume(id, 12f);

            var results = NewResults();
            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(12f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f);

            // Materialise: the proxy takes over the binding; the virtual slot drops out.
            var proxy = _index.ResolvePrism(id, materialise: true);
            _index.SetCellBinding(proxy.SpatialIndexId, 7, false, Domains.Gold);
            _index.UpdateCellVolume(proxy.SpatialIndexId, 12f);

            _index.SumCellVolumes(7, Vector3.zero, 0f, results);
            Assert.AreEqual(12f, results[PrismSpatialIndex.CellVolumeTotal], 1e-4f,
                "A materialised member must not be summed twice (virtual + proxy).");
        }

        [Test]
        public void Virtual_Unregister_FreesSlotAndOwnerRecord_SlotReuseIsClean()
        {
            var owner = NewOwner();
            int id = AddVirtual(owner, 0, Vector3.zero);
            int liveBefore = _index.LiveCount;

            _index.Unregister(id);
            Assert.IsFalse(_index.IsVirtual(id));
            Assert.AreEqual(0, _index.VirtualCount);
            Assert.AreEqual(liveBefore - 1, _index.LiveCount);
            Assert.AreEqual(0, _index.QuerySphereIds(Vector3.zero, 5f, _ids));
            _index.Unregister(id); // double free is a no-op
            Assert.AreEqual(liveBefore - 1, _index.LiveCount);

            // The freed slot is reused by a real prism with no virtual residue.
            var prism = SpawnRegisteredPrism(Vector3.zero);
            Assert.AreEqual(id, prism.SpatialIndexId);
            Assert.IsFalse(_index.IsVirtual(prism.SpatialIndexId));
            Assert.AreSame(prism, _index.ResolvePrism(prism.SpatialIndexId, materialise: true));
        }

        /// <summary>
        /// The wide-radius queries run as one Burst pass (LinearCapsuleScanJob). Both QuerySphere and QuerySegment must
        /// return exactly the brute-force set on BOTH paths, and the linear path in slot order (what the managed scan it
        /// replaced produced). A destroyed prism inside the radius must stay out.
        /// </summary>
        [Test]
        public void WideAndTightQueries_MatchBruteForce_OnBothPaths()
        {
            var rng = new System.Random(20261102);
            var prisms = new List<Prism>();
            for (int i = 0; i < 300; i++)
                prisms.Add(SpawnRegisteredPrism(new Vector3(
                    (float)rng.NextDouble() * 120f - 60f,
                    (float)rng.NextDouble() * 120f - 60f,
                    (float)rng.NextDouble() * 120f - 60f)));
            _index.MarkDestroyed(prisms[7].SpatialIndexId);

            Vector3 a = new(-20f, 5f, 3f), b = new(25f, -10f, 12f);
            // 200 u (Fulmen's burn) takes the linear path; 6 u takes the bucket walk at this high-water mark.
            foreach (float radius in new[] { 200f, 40f, 6f })
            {
                var expectSphere = new List<Prism>();
                var expectSegment = new List<Prism>();
                foreach (var p in prisms)
                {
                    if (p == prisms[7]) continue;
                    Vector3 at = p.transform.position;
                    if ((at - a).sqrMagnitude <= radius * radius) expectSphere.Add(p);
                    Vector3 ab = b - a;
                    float t = Mathf.Clamp01(Vector3.Dot(at - a, ab) / ab.sqrMagnitude);
                    if ((a + ab * t - at).sqrMagnitude <= radius * radius) expectSegment.Add(p);
                }

                _index.QuerySphere(a, radius, _results);
                CollectionAssert.AreEquivalent(expectSphere, _results, $"QuerySphere r={radius}");
                if (radius >= 40f) CollectionAssert.AreEqual(expectSphere, _results, $"QuerySphere r={radius}: slot order");

                _index.QuerySegment(a, b, radius, _results);
                CollectionAssert.AreEquivalent(expectSegment, _results, $"QuerySegment r={radius}");
                if (radius >= 40f) CollectionAssert.AreEqual(expectSegment, _results, $"QuerySegment r={radius}: slot order");
            }
        }

        /// <summary>
        /// A walk of more than 64 buckets runs as BucketCapsuleScanJob. Callers depend on the ORDER as well as the set (a
        /// creature's mouthful takes the first few in range), so it must equal the managed walk it replaced, kept here.
        /// </summary>
        [Test]
        public void WideBucketWalk_MatchesTheManagedWalk_InOrder()
        {
            var rng = new System.Random(20261230);
            Vector3 Point(float half) => new(
                ((float)rng.NextDouble() * 2f - 1f) * half,
                ((float)rng.NextDouble() * 2f - 1f) * half,
                ((float)rng.NextDouble() * 2f - 1f) * half);
            var prisms = new List<Prism>();
            for (int i = 0; i < 900; i++) prisms.Add(SpawnRegisteredPrism(Point(30f)));
            // Removals, restores and moves shuffle the chains inside the buckets.
            for (int i = 0; i < 900; i += 7) _index.MarkDestroyed(prisms[i].SpatialIndexId);
            for (int i = 0; i < 900; i += 21) _index.MarkRestored(prisms[i].SpatialIndexId);
            for (int i = 3; i < 900; i += 11) _index.UpdatePosition(prisms[i].SpatialIndexId, Point(30f));

            var buckets = Field<NativeParallelMultiHashMap<Unity.Mathematics.int3, int>>("_buckets");
            var spatial = Field<NativeArray<PrismSpatialData>>("_spatial");
            var slots = Field<Prism[]>("_prisms");

            for (int q = 0; q < 40; q++)
            {
                Vector3 a = Point(20f), b = q % 2 == 0 ? a : a + Point(8f);
                float radius = 13f + q * 0.2f;
                var min = (Unity.Mathematics.int3)Unity.Mathematics.math.floor(
                    ((Unity.Mathematics.float3)Vector3.Min(a, b) - radius) / PrismSpatialIndex.BucketSizeMeters);
                var max = (Unity.Mathematics.int3)Unity.Mathematics.math.floor(
                    ((Unity.Mathematics.float3)Vector3.Max(a, b) + radius) / PrismSpatialIndex.BucketSizeMeters);
                int walked = (max.x - min.x + 1) * (max.y - min.y + 1) * (max.z - min.z + 1);
                Assert.That(walked, Is.InRange(65, _index.HighWaterMark), "this query would not take the Burst walk");

                Unity.Mathematics.float3 from = a, along = (Unity.Mathematics.float3)b - from;
                float lengthSq = Unity.Mathematics.math.lengthsq(along);
                var expected = new List<Prism>();
                for (int x = min.x; x <= max.x; x++)
                for (int y = min.y; y <= max.y; y++)
                for (int z = min.z; z <= max.z; z++)
                {
                    if (!buckets.TryGetFirstValue(new Unity.Mathematics.int3(x, y, z), out int idx, out var it)) continue;
                    do
                    {
                        var s = spatial[idx];
                        if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                        if (PrismSpatialIndex.DistanceToSegmentSq(s.Position, from, along, lengthSq) > radius * radius)
                            continue;
                        expected.Add(slots[idx]);
                    } while (buckets.TryGetNextValue(out idx, ref it));
                }

                Assert.IsNotEmpty(expected, "an empty query tests nothing");
                if (q % 2 == 0) _index.QuerySphere(a, radius, _results);
                else _index.QuerySegment(a, b, radius, _results);
                CollectionAssert.AreEqual(expected, _results, $"query {q}, r={radius}");
            }
        }

        T Field<T>(string name) => (T)typeof(PrismSpatialIndex)
            .GetField(name, BindingFlags.Instance | BindingFlags.NonPublic).GetValue(_index);

        // ProjectileSweepBatch skips a round's QuerySegment when SegmentsOccupied says 0, so a 0 must mean
        // QuerySegment finds nothing - on the bucket walk, and with a destroyed prism in the field.
        [Test]
        public void SegmentsOccupied_AgreesWithQuerySegment()
        {
            var rng = new System.Random(20261103);
            var prisms = new List<Prism>();
            for (int i = 0; i < 300; i++)
                prisms.Add(SpawnRegisteredPrism(new Vector3(
                    (float)rng.NextDouble() * 160f - 80f,
                    (float)rng.NextDouble() * 160f - 80f,
                    (float)rng.NextDouble() * 160f - 80f)));
            _index.MarkDestroyed(prisms[11].SpatialIndexId);

            const int n = 400;
            var a = new NativeArray<Unity.Mathematics.float3>(n, Allocator.TempJob);
            var ab = new NativeArray<Unity.Mathematics.float3>(n, Allocator.TempJob);
            var radius = new NativeArray<float>(n, Allocator.TempJob);
            var occupied = new NativeArray<byte>(n, Allocator.TempJob);
            try
            {
                for (int i = 0; i < n; i++)
                {
                    var from = new Vector3((float)rng.NextDouble() * 200f - 100f, (float)rng.NextDouble() * 200f - 100f,
                                           (float)rng.NextDouble() * 200f - 100f);
                    var step = new Vector3((float)rng.NextDouble() - 0.5f, (float)rng.NextDouble() - 0.5f,
                                           (float)rng.NextDouble() - 0.5f) * (i % 2 == 0 ? 6f : 50f);
                    // Every tenth segment ends on a live prism: a sure hit, the negative control.
                    if (i % 10 == 0) from = prisms[(i / 10) % 300 == 11 ? 12 : (i / 10) % 300].transform.position;
                    a[i] = from;
                    ab[i] = step;
                    radius[i] = i % 3 == 0 ? 0.9f : 8.8f;
                }

                _index.SegmentsOccupied(a, ab, radius, occupied, n);

                int clear = 0, sure = 0;
                for (int i = 0; i < n; i++)
                {
                    Vector3 from = a[i];
                    int found = _index.QuerySegment(from, from + (Vector3)ab[i], radius[i], _results);
                    if (found > 0)
                        Assert.AreEqual(1, occupied[i], $"segment {i}: QuerySegment found {found} prism(s), batch said clear");
                    else if (occupied[i] == 0) clear++;
                    if (i % 10 == 0) { Assert.AreEqual(1, occupied[i], $"segment {i} starts on a prism"); sure++; }
                }
                Assert.Greater(clear, n / 4, "the batch should answer most open-space segments clear");
                Assert.AreEqual(n / 10, sure);
            }
            finally
            {
                a.Dispose(); ab.Dispose(); radius.Dispose(); occupied.Dispose();
            }
        }

        // The batch trusts a "clear" only while nothing was added or moved since it was taken.
        [Test]
        public void WriteStamp_MovesOnAddAndMove_NotOnDestroy()
        {
            var p = SpawnRegisteredPrism(new Vector3(1f, 2f, 3f));
            int s0 = _index.WriteStamp;
            _index.MarkDestroyed(p.SpatialIndexId);
            Assert.AreEqual(s0, _index.WriteStamp, "a removal can only make a query find less");
            _index.MarkRestored(p.SpatialIndexId);
            Assert.AreNotEqual(s0, _index.WriteStamp, "a restored prism is new to a query");
            int s1 = _index.WriteStamp;
            _index.UpdatePosition(p.SpatialIndexId, new Vector3(1.5f, 2f, 3f));
            Assert.AreNotEqual(s1, _index.WriteStamp, "a move within the bucket still moves the stamp");
            int s2 = _index.WriteStamp;
            SpawnRegisteredPrism(new Vector3(40f, 0f, 0f));
            Assert.AreNotEqual(s2, _index.WriteStamp, "a register moves the stamp");
        }

        [Test]
        public void Virtual_NullOwner_IsRejected()
        {
            Assert.AreEqual(-1, _index.RegisterVirtual(null, 0, Unity.Mathematics.float3.zero, 0));
        }
    }
}
#endif
