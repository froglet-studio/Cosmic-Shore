using System;
using System.Collections.Generic;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using Unity.Profiling;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Prism motion's BOX path for many movers at once (levels 1 and 2 of the ladder, up to
    /// <c>PrismMotionConfigSO.BoxMaxMovers</c>): for each mover, the earliest prism its oriented box runs into
    /// over its step, exactly what <see cref="PrismMotion.TryFirstContact"/> returns for it one mover at a time.
    ///
    /// <para><b>Why it exists (2026-12-03, Slingshot).</b> The gravity field ran <see cref="PrismMotion.TryFirstContact"/>
    /// once per body on the main thread: a managed segment query, then every neighbour's box read from its
    /// transform and tested on all 15 axes, per PAIR. Bodies packed in a black hole made that bodies x
    /// neighbours transform reads every frame: Yash's Slingshot capture of 2026-12-03 put
    /// <c>BlackHole.GravityField.BoxContacts</c> at p95 16.4 ms, max 31.9 ms, on 36 % of frames, the whole of
    /// every frame spike in the race. The rule is unchanged; only where the work runs moved.</para>
    ///
    /// <para><b>The pass, per call:</b>
    /// <list type="number">
    /// <item>Main thread, per mover: its box at the start of the step (<see cref="PrismMotion.TryGetBox"/>).</item>
    /// <item><see cref="CandidatesJob"/> (Burst): <see cref="PrismSpatialIndex.QuerySegment"/>'s own walk and test
    /// for every mover, each candidate slot recorded once in a unique list.</item>
    /// <item>Main thread, per UNIQUE candidate: its box, read once (not once per mover that meets it).</item>
    /// <item><see cref="NarrowJob"/> (Burst, parallel): the 15-axis test of every mover against its candidates,
    /// other movers met along their own step, the earliest touch kept, ties to the first in walk order.</item>
    /// <item>Main thread, per mover: virtual swarm members, as <see cref="PrismMotion.TryFirstContact"/> does.</item>
    /// </list></para>
    ///
    /// Same-frame only: it reads the index's hot arrays, so call it before any index write.
    /// </summary>
    public sealed class PrismBoxPass : IDisposable
    {
        const int InitialCapacity = 256;
        const int NarrowBatch = 8;

        static readonly ProfilerMarker s_movers = new("PrismBoxPass.Movers");
        static readonly ProfilerMarker s_candidates = new("PrismBoxPass.Candidates");
        static readonly ProfilerMarker s_boxes = new("PrismBoxPass.Boxes");
        static readonly ProfilerMarker s_narrow = new("PrismBoxPass.Narrow");
        static readonly ProfilerMarker s_virtual = new("PrismBoxPass.Virtual");

        // Per mover.
        NativeArray<PrismMotion.Box> _moverBox;
        NativeArray<float3> _moverStep;
        NativeArray<float> _moverReach;
        NativeArray<int> _moverSelf;
        NativeArray<byte> _moverActive;
        NativeArray<int> _pairStart;
        NativeArray<int> _pairCount;
        NativeArray<int> _hitSlot;
        NativeArray<float> _hitT;
        int _moverCapacity;

        // Per candidate (unique slot), and the pairs that point at them.
        NativeList<int> _uniqueSlots;
        NativeList<int> _pairs;
        NativeList<PrismMotion.Box> _uniqueBox;
        NativeList<int> _uniqueId;
        NativeList<byte> _uniqueOk;

        // Per index slot: the stamp of the call that last met it, and its place in the unique list.
        NativeArray<int> _stampOfSlot;
        NativeArray<int> _uniqueOfSlot;
        NativeArray<int> _stamp;

        readonly List<int> _virtuals = new();

        public void Dispose()
        {
            DisposeMovers();
            if (_uniqueSlots.IsCreated) _uniqueSlots.Dispose();
            if (_pairs.IsCreated) _pairs.Dispose();
            if (_uniqueBox.IsCreated) _uniqueBox.Dispose();
            if (_uniqueId.IsCreated) _uniqueId.Dispose();
            if (_uniqueOk.IsCreated) _uniqueOk.Dispose();
            if (_stampOfSlot.IsCreated) _stampOfSlot.Dispose();
            if (_uniqueOfSlot.IsCreated) _uniqueOfSlot.Dispose();
            if (_stamp.IsCreated) _stamp.Dispose();
        }

        /// <summary>
        /// Every eligible mover's earliest contact, appended to <paramref name="contacts"/> in mover order.
        /// Mover <c>i</c> is <paramref name="movers"/>[i]; its transform already stands at the END of its step
        /// <paramref name="from"/>[i] → <paramref name="to"/>[i]; <paramref name="eligible"/>[i] = 0 skips it.
        /// <paramref name="moverOfSlot"/> maps an index slot to the mover standing in it.
        /// </summary>
        public void Run(PrismSpatialIndex index, IReadOnlyList<Prism> movers, int n,
            NativeArray<byte> eligible, NativeArray<float3> from, NativeArray<float3> to,
            NativeParallelHashMap<int, int> moverOfSlot, NativeList<PrismMotion.Contact> contacts)
        {
            if (n <= 0 || index == null || !index.IsAvailable) return;
            if (!index.TryGetMotionView(out var spatial, out _, out var buckets, out int highWaterMark)) return;

            EnsureMovers(n);
            EnsureSlots(highWaterMark);

            int active = 0;
            using (s_movers.Auto())
            {
                for (int i = 0; i < n; i++)
                {
                    _moverActive[i] = 0;
                    if (eligible[i] == 0) continue;
                    var p = movers[i];
                    if (p == null || p.destroyed) continue;
                    float3 step = to[i] - from[i];
                    // A body that did not move runs into nothing; one moving into it finds it.
                    if (math.lengthsq(step) < 1e-12f) continue;
                    if (!PrismMotion.TryGetBox(p, out var box)) continue;
                    box.Center -= step;
                    _moverBox[i] = box;
                    _moverStep[i] = step;
                    _moverReach[i] = box.BoundRadius + PrismMotion.MaxBoxReach;
                    _moverSelf[i] = p.SpatialIndexId;
                    _moverActive[i] = 1;
                    active++;
                }
            }
            if (active == 0) return;

            _uniqueSlots.Clear();
            _pairs.Clear();
            using (s_candidates.Auto())
            {
                new CandidatesJob
                {
                    Count = n,
                    Active = _moverActive,
                    Box = _moverBox,
                    Step = _moverStep,
                    Reach = _moverReach,
                    Spatial = spatial,
                    Buckets = buckets,
                    HighWaterMark = highWaterMark,
                    BucketSize = PrismSpatialIndex.BucketSizeMeters,
                    StampOfSlot = _stampOfSlot,
                    UniqueOfSlot = _uniqueOfSlot,
                    Stamp = _stamp,
                    UniqueSlots = _uniqueSlots,
                    Pairs = _pairs,
                    PairStart = _pairStart,
                    PairCount = _pairCount,
                }.Run();
            }

            int unique = _uniqueSlots.Length;
            using (s_boxes.Auto())
            {
                _uniqueBox.ResizeUninitialized(unique);
                _uniqueId.ResizeUninitialized(unique);
                _uniqueOk.ResizeUninitialized(unique);
                for (int u = 0; u < unique; u++)
                {
                    // QuerySegment's own filter (a real prism in the slot), then TryFirstContact's.
                    var other = index.ResolvePrism(_uniqueSlots[u], materialise: false);
                    byte ok = 0;
                    int id = -1;
                    PrismMotion.Box box = default;
                    if (other && !other.destroyed)
                    {
                        id = other.SpatialIndexId;
                        if (id >= 0 && PrismMotion.TryGetBox(other, out box)) ok = 1;
                    }
                    _uniqueBox[u] = box;
                    _uniqueId[u] = id;
                    _uniqueOk[u] = ok;
                }
            }

            using (s_narrow.Auto())
            {
                new NarrowJob
                {
                    Active = _moverActive,
                    Box = _moverBox,
                    Step = _moverStep,
                    Self = _moverSelf,
                    PairStart = _pairStart,
                    PairCount = _pairCount,
                    Pairs = _pairs.AsArray(),
                    UniqueBox = _uniqueBox.AsArray(),
                    UniqueId = _uniqueId.AsArray(),
                    UniqueOk = _uniqueOk.AsArray(),
                    MoverOfSlot = moverOfSlot,
                    From = from,
                    To = to,
                    HitSlot = _hitSlot,
                    HitT = _hitT,
                }.Schedule(n, NarrowBatch).Complete();
            }

            using (s_virtual.Auto())
            {
                for (int i = 0; i < n; i++)
                {
                    if (_moverActive[i] == 0) continue;
                    int slot = _hitSlot[i];
                    float t = _hitT[i];
                    // Virtual swarm members: TryFirstContact's second half, unchanged (cubes of their contact radius).
                    if (index.VirtualCount > 0)
                    {
                        var start = _moverBox[i];
                        float3 step = _moverStep[i];
                        index.QuerySegmentVirtualIds(start.Center, start.Center + step, _moverReach[i], _virtuals);
                        for (int v = 0; v < _virtuals.Count; v++)
                        {
                            int id = _virtuals[v];
                            var cube = PrismMotion.Box.Cube(index.StoredPosition(id),
                                PrismMotion.ContactRadius(index.ContactVolume(id)));
                            if (PrismMotion.EntersContact(in start, step, in cube, float3.zero, out float hit) && hit < t)
                            {
                                t = hit;
                                slot = id;
                            }
                        }
                        _virtuals.Clear();
                    }
                    if (slot >= 0)
                        contacts.Add(new PrismMotion.Contact { Mover = i, Slot = slot, T = t });
                }
            }
        }

        // ---------------- jobs ----------------

        /// <summary>
        /// Every active mover's segment query (<see cref="PrismSpatialIndex.QuerySegment"/>: the same bucket walk,
        /// the same linear-scan fallback, the same live-flags and centre-distance test, so the same slots in the
        /// same order), each slot entered once in <see cref="UniqueSlots"/> and once per mover in <see cref="Pairs"/>.
        /// </summary>
        [BurstCompile]
        struct CandidatesJob : IJob
        {
            public int Count;
            [ReadOnly] public NativeArray<byte> Active;
            [ReadOnly] public NativeArray<PrismMotion.Box> Box;
            [ReadOnly] public NativeArray<float3> Step;
            [ReadOnly] public NativeArray<float> Reach;
            [ReadOnly] public NativeArray<PrismSpatialData> Spatial;
            [ReadOnly] public NativeParallelMultiHashMap<int3, int> Buckets;
            public int HighWaterMark;
            public float BucketSize;

            public NativeArray<int> StampOfSlot;
            public NativeArray<int> UniqueOfSlot;
            public NativeArray<int> Stamp;
            public NativeList<int> UniqueSlots;
            public NativeList<int> Pairs;
            public NativeArray<int> PairStart;
            public NativeArray<int> PairCount;

            public void Execute()
            {
                int stamp = Stamp[0] + 1;
                if (stamp <= 0)
                {
                    // Wrapped: forget every slot's old stamp.
                    for (int s = 0; s < StampOfSlot.Length; s++) StampOfSlot[s] = 0;
                    stamp = 1;
                }
                Stamp[0] = stamp;

                for (int i = 0; i < Count; i++)
                {
                    PairStart[i] = Pairs.Length;
                    PairCount[i] = 0;
                    if (Active[i] == 0 || HighWaterMark == 0) continue;

                    float3 p0 = Box[i].Center;
                    float3 ab = Step[i];
                    float3 p1 = p0 + ab;
                    float abLenSq = math.lengthsq(ab);
                    float radius = Reach[i];
                    float radiusSq = radius * radius;
                    float3 lo = math.min(p0, p1) - radius;
                    float3 hi = math.max(p0, p1) + radius;
                    int3 min = (int3)math.floor(lo / BucketSize);
                    int3 max = (int3)math.floor(hi / BucketSize);

                    long bucketVolume = (long)(max.x - min.x + 1) * (max.y - min.y + 1) * (max.z - min.z + 1);
                    if (bucketVolume > HighWaterMark)
                    {
                        for (int slot = 0; slot < HighWaterMark; slot++)
                            Consider(i, slot, p0, ab, abLenSq, radiusSq, stamp);
                    }
                    else
                    {
                        for (int x = min.x; x <= max.x; x++)
                        for (int y = min.y; y <= max.y; y++)
                        for (int z = min.z; z <= max.z; z++)
                        {
                            if (!Buckets.TryGetFirstValue(new int3(x, y, z), out int slot, out var it)) continue;
                            do
                            {
                                Consider(i, slot, p0, ab, abLenSq, radiusSq, stamp);
                            } while (Buckets.TryGetNextValue(out slot, ref it));
                        }
                    }
                    PairCount[i] = Pairs.Length - PairStart[i];
                }
            }

            void Consider(int mover, int slot, float3 p0, float3 ab, float abLenSq, float radiusSq, int stamp)
            {
                var s = Spatial[slot];
                if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) return;
                if (DistanceToSegmentSq(s.Position, p0, ab, abLenSq) > radiusSq) return;
                int u;
                if (StampOfSlot[slot] == stamp)
                {
                    u = UniqueOfSlot[slot];
                }
                else
                {
                    StampOfSlot[slot] = stamp;
                    u = UniqueSlots.Length;
                    UniqueOfSlot[slot] = u;
                    UniqueSlots.Add(slot);
                }
                Pairs.Add(u);
            }

            // PrismSpatialIndex.DistanceToSegmentSq, the metric QuerySegment uses.
            static float DistanceToSegmentSq(float3 p, float3 a, float3 ab, float abLenSq)
            {
                float t = abLenSq > 1e-8f ? math.saturate(math.dot(p - a, ab) / abLenSq) : 0f;
                return math.distancesq(p, a + ab * t);
            }
        }

        /// <summary>
        /// Each mover against its candidates, box against box (<see cref="PrismMotion.EntersContact(in PrismMotion.Box, float3, in PrismMotion.Box, float3, out float)"/>):
        /// a candidate that is itself a mover is met along its own step; the earliest touch wins, the first in
        /// walk order on a tie.
        /// </summary>
        [BurstCompile]
        struct NarrowJob : IJobParallelFor
        {
            [ReadOnly] public NativeArray<byte> Active;
            [ReadOnly] public NativeArray<PrismMotion.Box> Box;
            [ReadOnly] public NativeArray<float3> Step;
            [ReadOnly] public NativeArray<int> Self;
            [ReadOnly] public NativeArray<int> PairStart;
            [ReadOnly] public NativeArray<int> PairCount;
            [ReadOnly] public NativeArray<int> Pairs;
            [ReadOnly] public NativeArray<PrismMotion.Box> UniqueBox;
            [ReadOnly] public NativeArray<int> UniqueId;
            [ReadOnly] public NativeArray<byte> UniqueOk;
            [ReadOnly] public NativeParallelHashMap<int, int> MoverOfSlot;
            [ReadOnly] public NativeArray<float3> From;
            [ReadOnly] public NativeArray<float3> To;

            [WriteOnly] public NativeArray<int> HitSlot;
            [WriteOnly] public NativeArray<float> HitT;

            public void Execute(int i)
            {
                int slot = -1;
                float t = float.MaxValue;
                if (Active[i] != 0)
                {
                    var start = Box[i];
                    float3 step = Step[i];
                    int self = Self[i];
                    int end = PairStart[i] + PairCount[i];
                    for (int k = PairStart[i]; k < end; k++)
                    {
                        int u = Pairs[k];
                        if (UniqueOk[u] == 0) continue;
                        int id = UniqueId[u];
                        if (id == self) continue;
                        var box = UniqueBox[u];
                        float3 otherStep = float3.zero;
                        if (MoverOfSlot.TryGetValue(id, out int j))
                        {
                            otherStep = To[j] - From[j];
                            box.Center -= otherStep;
                        }
                        if (PrismMotion.EntersContact(in start, step, in box, otherStep, out float hit) && hit < t)
                        {
                            t = hit;
                            slot = id;
                        }
                    }
                }
                HitSlot[i] = slot;
                HitT[i] = t;
            }
        }

        // ---------------- memory ----------------

        void EnsureMovers(int n)
        {
            if (_moverCapacity >= n && _moverBox.IsCreated) return;
            int cap = math.max(InitialCapacity, math.ceilpow2(n));
            DisposeMovers();
            _moverBox = new NativeArray<PrismMotion.Box>(cap, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            _moverStep = new NativeArray<float3>(cap, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            _moverReach = new NativeArray<float>(cap, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            _moverSelf = new NativeArray<int>(cap, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            _moverActive = new NativeArray<byte>(cap, Allocator.Persistent);
            _pairStart = new NativeArray<int>(cap, Allocator.Persistent);
            _pairCount = new NativeArray<int>(cap, Allocator.Persistent);
            _hitSlot = new NativeArray<int>(cap, Allocator.Persistent);
            _hitT = new NativeArray<float>(cap, Allocator.Persistent);
            _moverCapacity = cap;

            if (!_uniqueSlots.IsCreated)
            {
                _uniqueSlots = new NativeList<int>(InitialCapacity * 4, Allocator.Persistent);
                _pairs = new NativeList<int>(InitialCapacity * 16, Allocator.Persistent);
                _uniqueBox = new NativeList<PrismMotion.Box>(InitialCapacity * 4, Allocator.Persistent);
                _uniqueId = new NativeList<int>(InitialCapacity * 4, Allocator.Persistent);
                _uniqueOk = new NativeList<byte>(InitialCapacity * 4, Allocator.Persistent);
                _stamp = new NativeArray<int>(1, Allocator.Persistent);
            }
        }

        void EnsureSlots(int highWaterMark)
        {
            if (_stampOfSlot.IsCreated && _stampOfSlot.Length >= highWaterMark) return;
            int cap = math.max(1024, math.ceilpow2(math.max(1, highWaterMark)));
            if (_stampOfSlot.IsCreated) _stampOfSlot.Dispose();
            if (_uniqueOfSlot.IsCreated) _uniqueOfSlot.Dispose();
            // Zeroed: a stamp is never 0 once a pass has run, so no slot reads as met.
            _stampOfSlot = new NativeArray<int>(cap, Allocator.Persistent);
            _uniqueOfSlot = new NativeArray<int>(cap, Allocator.Persistent);
        }

        void DisposeMovers()
        {
            if (_moverBox.IsCreated) _moverBox.Dispose();
            if (_moverStep.IsCreated) _moverStep.Dispose();
            if (_moverReach.IsCreated) _moverReach.Dispose();
            if (_moverSelf.IsCreated) _moverSelf.Dispose();
            if (_moverActive.IsCreated) _moverActive.Dispose();
            if (_pairStart.IsCreated) _pairStart.Dispose();
            if (_pairCount.IsCreated) _pairCount.Dispose();
            if (_hitSlot.IsCreated) _hitSlot.Dispose();
            if (_hitT.IsCreated) _hitT.Dispose();
            _moverCapacity = 0;
        }
    }
}
