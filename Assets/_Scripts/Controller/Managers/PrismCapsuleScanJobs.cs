using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The wide-radius fallback of <see cref="PrismSpatialIndex.QuerySphere"/> and
    /// <see cref="PrismSpatialIndex.QuerySegment"/>: one pass over the packed hot array, the same
    /// flag test and the same capsule distance (<see cref="PrismSpatialIndex.DistanceToSegmentSq"/>,
    /// a zero-length segment for a sphere) as the managed loop it replaces, writing the matching slots
    /// in ascending order. That managed loop read every slot through the NativeArray indexer; Fulmen's
    /// burn (200 u radius, up to 128 segment queries a frame) paid ~1.3 ms a query on a 12-15k
    /// index and froze Yash's menu for 126-162 ms a frame (10-30). Runs synchronously (.Run()).
    /// </summary>
    [BurstCompile]
    public struct LinearCapsuleScanJob : IJob
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Spatial;
        public int Count;
        public float3 A;
        public float3 AB;
        public float AbLenSq;
        public float RadiusSq;
        public NativeList<int> Hits;

        public void Execute()
        {
            for (int i = 0; i < Count; i++)
            {
                var s = Spatial[i];
                if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                if (PrismSpatialIndex.DistanceToSegmentSq(s.Position, A, AB, AbLenSq) > RadiusSq) continue;
                Hits.Add(i);
            }
        }
    }

    /// <summary>
    /// The bucket walk of <see cref="PrismSpatialIndex.QuerySphere"/> and <see cref="PrismSpatialIndex.QuerySegment"/>
    /// as one Burst pass: the same buckets in the same x, y, z order, the same chain order inside a bucket, the same
    /// flag test and capsule distance (a zero-length segment for a sphere), so the hits come out in the order the managed
    /// walk gives. A creature's 82 u sense covers ~10,000 buckets, and once the index holds more slots than that the
    /// query leaves <see cref="LinearCapsuleScanJob"/> for this walk. Runs synchronously (.Run()).
    /// </summary>
    [BurstCompile]
    public struct BucketCapsuleScanJob : IJob
    {
        /// <summary>
        /// Buckets a walk may cover before it runs as this job. A smaller probe (4³ and under: contact tests, growth
        /// sites) stays managed, where starting a job would cost more than its few lookups.
        /// </summary>
        const int WorthStartingAboveBuckets = 64;

        public static bool IsWorthStarting(int3 min, int3 max) =>
            (long)(max.x - min.x + 1) * (max.y - min.y + 1) * (max.z - min.z + 1) > WorthStartingAboveBuckets;

        [ReadOnly] public NativeArray<PrismSpatialData> Spatial;
        [ReadOnly] public NativeParallelMultiHashMap<int3, int> Buckets;
        public int3 Min;
        public int3 Max;
        public float3 A;
        public float3 AB;
        public float AbLenSq;
        public float RadiusSq;
        public NativeList<int> Hits;

        public void Execute()
        {
            for (int x = Min.x; x <= Max.x; x++)
            for (int y = Min.y; y <= Max.y; y++)
            for (int z = Min.z; z <= Max.z; z++)
            {
                if (!Buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it)) continue;
                do
                {
                    var s = Spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (PrismSpatialIndex.DistanceToSegmentSq(s.Position, A, AB, AbLenSq) > RadiusSq) continue;
                    Hits.Add(idx);
                } while (Buckets.TryGetNextValue(out idx, ref it));
            }
        }
    }
}
