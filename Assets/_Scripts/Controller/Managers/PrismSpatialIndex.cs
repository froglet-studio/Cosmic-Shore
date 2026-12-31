using System.Collections.Generic;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using Unity.Profiling;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Utility;
using CosmicShore.Gameplay;
using System;
using System.Linq;


namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Bit flags for prism status, packed into a single byte.
    /// The Burst job only checks bits 0-1 (IsActive + Destroyed).
    /// Bits 2-3 (shields) are only read on the main thread for the small hit set.
    /// </summary>
    public static class PrismFlags
    {
        public const byte IsActive       = 1 << 0; // bit 0
        public const byte Destroyed      = 1 << 1; // bit 1
        public const byte IsShielded     = 1 << 2; // bit 2
        public const byte IsSuperShielded = 1 << 3; // bit 3

        // Collider-LOD state: this slot was within the LOD radius of a focus at the
        // last classification pass (LodClassifyJob). Owned exclusively by
        // RunLodClassification - not part of JobSkipMask semantics, and reset for
        // free when Register writes fresh flags into a reused slot.
        public const byte LodNear        = 1 << 4; // bit 4

        // Virtual entry: a data-driven prism with no GameObject Prism yet (its managed
        // _prisms slot is null). Informational for jobs/debug - the managed owner record
        // (PrismSpatialIndex._virtualOwners) is the source of truth. A virtual slot that
        // is SUSPENDED (its member currently has a materialised GameObject proxy that is
        // registered in its own slot) also carries Destroyed, so the member is never
        // seen - or summed into cell mass - twice.
        public const byte Virtual        = 1 << 5; // bit 5

        // Mask for the Burst job's early-exit check:
        // Active (bit 0 set) AND not destroyed (bit 1 clear) → value == 0x01
        public const byte JobSkipMask    = IsActive | Destroyed;
        public const byte JobPassValue   = IsActive; // exactly active, not destroyed

        // Either shield bit — the shell-contact tier's candidate filter.
        public const byte AnyShieldMask  = IsShielded | IsSuperShielded;
    }

    /// <summary>
    /// HOT data: read by every Execute() call in the Burst spatial query job.
    /// 16 bytes - exactly 4 prisms per 64-byte cache line, zero waste.
    ///
    /// Layout:
    ///   offset 0:  Position.x  (4B)
    ///   offset 4:  Position.y  (4B)
    ///   offset 8:  Position.z  (4B)
    ///   offset 12: Flags       (1B)  bit-packed status
    ///   offset 13: _pad        (3B)  alignment to 16B
    ///
    /// For 3000 prisms: 48 KB - fits comfortably in L2,
    /// and on devices with 64KB+ L1D (Snapdragon 8 Gen 2, Apple M-series), in L1.
    /// </summary>
    public struct PrismSpatialData
    {
        public float3 Position; // 12B
        public byte Flags;      // 1B (see PrismFlags)
        public byte _pad0;      // 1B
        public byte _pad1;      // 1B
        public byte _pad2;      // 1B
        // Total: 16B - exactly 4 per 64B cache line
    }

    /// <summary>
    /// COLD data: only read on the main thread for prisms that pass the spatial filter.
    /// Typically a few dozen per frame as the AOE sphere grows - not a cache concern.
    ///
    /// Layout:
    ///   offset 0: Volume  (4B)
    ///   offset 4: Domain  (4B)
    ///   Total: 8B
    /// </summary>
    public struct PrismDamageData
    {
        public float Volume; // 4B
        public int Domain;   // 4B
        // Total: 8B
    }

    /// <summary>
    /// Cell-volume summation view data - one entry per slot, packed for the Burst
    /// <see cref="CellVolumeSumJob"/> that replaces Cell's managed per-prism volume
    /// recompute (the old 8000-prisms-per-frame slice was a ~10 ms reader-attributed
    /// frame spike at high prism counts; see Docs/archive/PERFORMANCE_LOG_2026.md).
    ///
    /// Distinct from <see cref="PrismDamageData"/> on purpose: the damage view's
    /// Volume/Domain are registration-time snapshots whose staleness is part of the
    /// tested AOE behavior ("Known gaps" in Docs/SPATIAL_INDEX.md), while this view
    /// must be LIVE - Volume mirrors Prism.CachedVolume (pushed by RefreshVolumeCache,
    /// O(growing)/frame), DomainSlot follows steals via ForwardDomainChangeToCell,
    /// and CellId/EnvMass mirror Cell.AddBlock/RemoveBlock membership exactly
    /// (Cell is the single writer of the binding, so the two cannot diverge).
    ///
    /// Layout:
    ///   offset 0: Volume     (4B)  live CachedVolume mirror
    ///   offset 4: CellId     (2B)  volume-membership cell id, -1 = unbound
    ///   offset 6: DomainSlot (1B)  live domain slot (0 Jade / 1 Ruby / 2 Gold / 3 Blue)
    ///   offset 7: EnvMass    (1B)  1 = environment mass (cell trackedBlocks mirror)
    ///   Total: 8B - 8 entries per 64B cache line
    /// </summary>
    public struct PrismCellData
    {
        public float Volume;    // 4B
        public short CellId;    // 2B
        public byte DomainSlot; // 1B
        public byte EnvMass;    // 1B
        // Total: 8B
    }

    /// <summary>Which analytic shield shell a slot currently presents to probes.</summary>
    public static class ShellKind
    {
        public const byte None = 0;
        public const byte Octahedron = 1; // SHIELDED: L1 ball circumscribing the authored box
        public const byte Stella = 2;     // SUPER-SHIELDED: union of two tetrahedra (non-convex)
        public const byte Box = 3;        // UNSHIELDED: the prism's own authored box (extended coverage only)
    }

    /// <summary>
    /// Shell view (cold): the world pose of a shielded prism's analytic shell, read
    /// by <see cref="ShellContactQueryJob"/> only for slots whose flags carry a
    /// shield bit. Refreshed at shield engage/disengage (UpdateShieldState /
    /// Register), on growth steps (RefreshVolumeCache → UpdateShellTransform), and
    /// for movers (NotifyPositionChanged → UpdateShellTransform). Kind is cleared on
    /// Unregister so slot reuse can never inherit a stale shell.
    ///
    /// SemiAxes are WORLD semi-axes: shieldScale · authoredHalfExtents ⊙ lossyScale.
    /// Valid because prism transforms are rigid rotation × axis-aligned scale (no
    /// shear in any spawn path).
    /// </summary>
    public struct PrismShellData
    {
        public quaternion Rotation; // 16B
        public float3 Center;       // 12B  world shell center (TransformPoint(boxCollider.center))
        public float3 SemiAxes;     // 12B  world semi-axes
        public float BoundRadius;   // 4B   conservative bounding-sphere radius about Center
        public byte Kind;           // 1B   ShellKind
        // 3B pad — 48B total
    }

    /// <summary>Probe shape classification for the shell-contact query.</summary>
    public static class ShellProbeKind
    {
        public const byte Sphere = 0;
        public const byte Capsule = 1;
        public const byte Box = 2;
    }

    /// <summary>
    /// One collision probe (a vessel hull collider or skimmer sphere/capsule) in
    /// world space, rebuilt each frame by <see cref="PrismShellContactManager"/>
    /// from the live collider transforms.
    /// </summary>
    public struct ShellProbe
    {
        public float3 A;           // sphere center / capsule endpoint 0 / box center
        public float3 B;           // capsule endpoint 1 (unused otherwise)
        public float3 E1, E2, E3;  // box half-edge world vectors (unused otherwise)
        public float Radius;       // sphere/capsule world radius
        public float3 BoundCenter; // conservative bounding sphere for the coarse reject
        public float BoundRadius;
        public int OwnerSlot;      // index into the manager's registered-owner list
        public byte Kind;          // ShellProbeKind
    }

    /// <summary>One probe-vs-shell overlap found by the query job.</summary>
    public struct ShellContactHit
    {
        public int ProbeIndex;
        public int PrismIndex;
    }

    /// <summary>
    /// Burst query for the shielded-prism analytic-collision tier: scans the hot
    /// spatial array exactly like <see cref="AOESpatialQueryJob"/>, but only slots
    /// carrying a shield flag proceed to the exact shell narrowphase
    /// (<see cref="ShieldShellMath"/> — octahedron, or the NON-CONVEX two-tet
    /// stella union: a probe touching a spike tip overlaps; a probe threaded
    /// between spikes inside the bounding box does not).
    /// </summary>
    [BurstCompile]
    public struct ShellContactQueryJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Prisms;
        [ReadOnly] public NativeArray<PrismShellData> Shells;
        [ReadOnly] public NativeArray<ShellProbe> Probes;
        [ReadOnly] public int ProbeCount;
        /// <summary>1 while the tier also owns UNSHIELDED prisms. This is the flag-byte
        /// early-out below going away: with it set the scan pays a bound test per slot
        /// per probe instead of one byte read, which is the whole cost question.</summary>
        [ReadOnly] public byte CoverUnshielded;

        public NativeList<ShellContactHit>.ParallelWriter Hits;

        public void Execute(int index)
        {
            var p = Prisms[index];
            if ((p.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) return;
            if (CoverUnshielded == 0 && (p.Flags & PrismFlags.AnyShieldMask) == 0) return;

            var shell = Shells[index];
            if (shell.Kind == ShellKind.None) return;

            bool frameBuilt = false;
            ShieldShellMath.ShellFrame frame = default;

            for (int i = 0; i < ProbeCount; i++)
            {
                var probe = Probes[i];
                float reach = probe.BoundRadius + shell.BoundRadius;
                if (math.distancesq(probe.BoundCenter, shell.Center) > reach * reach)
                    continue;

                if (!frameBuilt)
                {
                    frame = ShieldShellMath.CreateFrame(shell.Center, shell.Rotation, shell.SemiAxes);
                    frameBuilt = true;
                }

                byte kind = shell.Kind;
                bool hit;
                switch (probe.Kind)
                {
                    case ShellProbeKind.Sphere:
                        hit = kind == ShellKind.Octahedron
                            ? ShieldShellMath.SphereOverlapsOcta(in frame, probe.A, probe.Radius)
                            : kind == ShellKind.Stella
                                ? ShieldShellMath.SphereOverlapsStella(in frame, probe.A, probe.Radius)
                                : ShieldShellMath.SphereOverlapsBox(in frame, probe.A, probe.Radius);
                        break;
                    case ShellProbeKind.Capsule:
                        hit = kind == ShellKind.Octahedron
                            ? ShieldShellMath.CapsuleOverlapsOcta(in frame, probe.A, probe.B, probe.Radius)
                            : kind == ShellKind.Stella
                                ? ShieldShellMath.CapsuleOverlapsStella(in frame, probe.A, probe.B, probe.Radius)
                                : ShieldShellMath.CapsuleOverlapsBox(in frame, probe.A, probe.B, probe.Radius);
                        break;
                    default:
                        hit = kind == ShellKind.Octahedron
                            ? ShieldShellMath.BoxOverlapsOcta(in frame, probe.A, probe.E1, probe.E2, probe.E3)
                            : kind == ShellKind.Stella
                                ? ShieldShellMath.BoxOverlapsStella(in frame, probe.A, probe.E1, probe.E2, probe.E3)
                                : ShieldShellMath.BoxOverlapsBox(in frame, probe.A, probe.E1, probe.E2, probe.E3);
                        break;
                }

                if (hit)
                    Hits.AddNoResize(new ShellContactHit { ProbeIndex = i, PrismIndex = index });
            }
        }
    }

    /// <summary>
    /// One prism hit by an AOE query frame: slot index plus the unit blast
    /// direction (blast origin → prism), computed in-job so the main thread
    /// never pays a managed sqrt per hit.
    /// </summary>
    public struct AOEHit
    {
        public int Index;
        public float3 ImpactDir;
    }

    /// <summary>
    /// Burst-compiled spatial query over cache-line-packed PrismSpatialData.
    /// Each Execute() reads exactly 16B (one PrismSpatialData entry).
    /// With 4 entries per cache line, a sequential scan of 3000 prisms
    /// touches only 750 cache lines (48KB).
    ///
    /// The query sphere (Center/RadiusSq) belongs to the SPHERICAL explosion: a
    /// stationary Center with a growing radius, so each frame's volume strictly
    /// contains the previous frame's. BlastOrigin is the emission point every hit's
    /// impact direction radiates from, so struck prisms fly outward with the blast.
    ///
    /// The conic explosion does NOT use this job - its volume translates rather than
    /// grows, so it queries an exact cone slab via <see cref="AOEConicSweepQueryJob"/>.
    /// </summary>
    [BurstCompile]
    public struct AOESpatialQueryJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Prisms;
        [ReadOnly] public float3 Center;
        [ReadOnly] public float RadiusSq;
        [ReadOnly] public float3 BlastOrigin;

        public NativeList<AOEHit>.ParallelWriter Hits;

        public void Execute(int index)
        {
            var p = Prisms[index];

            // Single byte check: must be active (bit 0) and not destroyed (bit 1)
            if ((p.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) return;

            float distSq = math.lengthsq(p.Position - Center);
            if (distSq > RadiusSq) return;

            // Unit vector without a scalar sqrt: Burst lowers math.rsqrt to the
            // hardware reciprocal-sqrt on the squared length it already has,
            // vectorized across the scan. The max() guards a prism sitting
            // exactly on the origin (degenerates to a ~zero vector, no NaN).
            float3 diff = p.Position - BlastOrigin;
            float3 dir = diff * math.rsqrt(math.max(math.lengthsq(diff), 1e-12f));

            Hits.AddNoResize(new AOEHit { Index = index, ImpactDir = dir });
        }
    }

    /// <summary>
    /// One explosion hit deferred by the per-frame budget, waiting in the
    /// explosion's backlog. Carries the slot's occupancy GENERATION as an identity
    /// guard: registry slots are recycled through the free list and a deferred hit
    /// may wait many frames, so the raw index alone can silently alias onto a
    /// different prism — or onto the same pooled instance living a new life — by the
    /// time it drains. A generation stamp catches both; an object reference catches
    /// only the first (and a Unity-destroyed reference compares fake-null, which
    /// would disable the check in exactly the case it exists for).
    /// </summary>
    public struct PendingExplosionHit
    {
        public int Index;
        public int Generation;   // _slotGeneration[Index] captured at defer time
        public float3 ImpactDir;
    }

    /// <summary>
    /// Burst-compiled spatial query for the CONIC explosion: an exact test against
    /// the swept blast, sliced into the axial slab this frame newly covers.
    ///
    /// Why not a sphere. The conic explosion used to derive one ball per frame
    /// riding the cone's leading base plane. That family of balls is *tangent* to
    /// the rendered cone - its envelope half-angle asin(k) beats the cone's atan(k)
    /// by only 0.37% at the Dolphin's min charge (k = 1/12) - so it has almost no
    /// coverage margin: any discretisation leaves a scalloped shell along the mantle
    /// plus a solid never-sampled plug at the muzzle, and the ball simultaneously
    /// over-reaches a full hemisphere PAST the visible tip (which is what let a
    /// super-shielded prism outside the cone abort the blast).
    ///
    /// The slab test has none of that. Slice [SliceMin, SliceMax] is the axial
    /// interval between the previous frame's height and this frame's, so the union
    /// over the explosion's frames is EXACTLY the swept solid - no gaps at any
    /// frame rate and no over-reach.
    ///
    /// The cross-section is a CAPSULE (a 2D stadium), not a disc: a circle of the
    /// CORE radius swept along <see cref="GapeAxis"/>, the axis the emitting vessel's
    /// jaws open across. Both are self-similar in the axial depth s, so the two
    /// tangents below are invariant for the whole blast:
    ///
    ///     core half-width  = CoreTanHalfAngle * s      (never grows with charge)
    ///     gape half-length = TanGapePerUnit   * s      (all of what charge buys)
    ///
    /// Their sum is the rendered cone's base radius, so the capsule is inscribed in
    /// the visible cone and touches it exactly along the gape axis. TanGapePerUnit
    /// == 0 collapses this to the original circular cone test, term for term.
    ///
    /// Apex is both the blast origin and the sweep origin, so the apex-relative
    /// vector the containment test already computed doubles as the impact direction.
    /// </summary>
    [BurstCompile]
    public struct AOEConicSweepQueryJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Prisms;
        [ReadOnly] public float3 Apex;
        [ReadOnly] public float3 Axis;             // unit vector, blast opening direction
        [ReadOnly] public float3 GapeAxis;         // unit vector perpendicular to Axis - the capsule's long axis
        [ReadOnly] public float SliceMin;          // axial distance already swept (previous frame's height)
        [ReadOnly] public float SliceMax;          // this frame's height
        [ReadOnly] public float CoreTanHalfAngle;  // coreRadius / height - the capsule's RADIUS per unit depth
        [ReadOnly] public float TanGapePerUnit;    // (baseRadius - coreRadius) / height - its HALF-LENGTH per unit depth

        public NativeList<AOEHit>.ParallelWriter Hits;

        public void Execute(int index)
        {
            var p = Prisms[index];

            // Same single-byte liveness gate as the spherical query.
            if ((p.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) return;

            float3 rel = p.Position - Apex;

            // Axial band: only the slab this frame newly covers.
            float s = math.dot(rel, Axis);
            if (s < SliceMin || s > SliceMax) return;

            // Capsule band: distance from the cross-section's SEGMENT, not from the
            // axis. Clamping onto the segment first is what makes the ends round -
            // the same point-to-segment distance a CapsuleCollider uses, so the Burst
            // volume and the trigger volume are the same shape by construction.
            float3 radial = rel - Axis * s;
            float halfLength = TanGapePerUnit * s;
            float along = math.dot(radial, GapeAxis);
            float3 offAxis = radial - GapeAxis * math.clamp(along, -halfLength, halfLength);

            float coreRadius = CoreTanHalfAngle * s;
            if (math.lengthsq(offAxis) > coreRadius * coreRadius) return;

            // Impact direction radiates from the apex - reuse rel, no extra work.
            float3 dir = rel * math.rsqrt(math.max(math.lengthsq(rel), 1e-12f));

            Hits.AddNoResize(new AOEHit { Index = index, ImpactDir = dir });
        }
    }

    /// <summary>
    /// Burst-compiled spatial query for the CYLINDRICAL explosion — the Scarab's cavitation
    /// punch. The volume is a flat circular PLATE of constant radius that starts centred on the
    /// hull with its face normal along the dash and sweeps that normal; there is no apex and no
    /// half-angle, so the cone job cannot express it (its cross-section is proportional to depth,
    /// which is the one thing this shape refuses to do).
    ///
    /// Coverage follows the cone job's contract exactly: slice [SliceMin, SliceMax] is the axial
    /// interval between the previous frame's sweep depth and this frame's, so the union over the
    /// blast's frames is EXACTLY the swept cylinder — no gaps at any frame rate and no reach past
    /// the visible end cap.
    ///
    /// THE IMPACT DIRECTION IS THE SWEEP AXIS, not a radial from an origin. A plate does not
    /// radiate; it shoves. Every prism it claims leaves along <see cref="Axis"/> at the blast's
    /// own speed, so the debris field travels with the punch instead of blooming out of it — the
    /// direction is a constant, which is also why this job does no per-hit normalize at all.
    ///
    /// <see cref="Mirrored"/> reflects the claimed volume through the START PLANE, doubling it
    /// about the emitter — and deliberately does NOT reflect the impulse. That asymmetry is the
    /// mode: the back half throws mass the same way the front half does, so a mirrored plate drags
    /// what is behind the emitter forward THROUGH it rather than blowing it further away.
    /// </summary>
    [BurstCompile]
    public struct AOECylinderSweepQueryJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Prisms;
        [ReadOnly] public float3 Origin;    // the plate's starting centre (the hull)
        [ReadOnly] public float3 Axis;      // unit vector, the plate's face normal = sweep direction
        [ReadOnly] public float SliceMin;   // axial depth already swept (previous frame)
        [ReadOnly] public float SliceMax;   // this frame's sweep depth
        [ReadOnly] public float RadiusSq;   // the plate's radius, squared — CONSTANT along the sweep
        [ReadOnly] public bool Mirrored;    // also claim the reflection through the start plane

        public NativeList<AOEHit>.ParallelWriter Hits;

        public void Execute(int index)
        {
            var p = Prisms[index];

            // Same single-byte liveness gate as the spherical and conic queries.
            if ((p.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) return;

            float3 rel = p.Position - Origin;

            // Axial band: only the slab this frame newly covers. MIRRORED tests |axial|, so one
            // frame claims the two slabs [-SliceMax,-SliceMin] and [SliceMin, SliceMax] together.
            // The tiling property survives exactly: successive frames' |axial| bands are
            // consecutive and their union over the blast is |axial| <= the full reach, with the
            // shared endpoints deduped by the caller's alreadyHit claim just as before.
            float s = math.dot(rel, Axis);
            float axial = Mirrored ? math.abs(s) : s;
            if (axial < SliceMin || axial > SliceMax) return;

            // Radial band: constant radius about the axis — a true cylinder, flat end caps.
            float3 radial = rel - Axis * s;
            if (math.lengthsq(radial) > RadiusSq) return;

            Hits.AddNoResize(new AOEHit { Index = index, ImpactDir = Axis });
        }
    }

    /// <summary>
    /// Burst-compiled collider-LOD classification over the packed hot array.
    /// Maintains the per-slot <see cref="PrismFlags.LodNear"/> bit and emits only
    /// TRANSITIONS (slots whose near/far state changed since the last pass), so the
    /// managed apply that follows is O(changed) instead of O(population). With
    /// Reconcile set (first sweep / LOD re-enable) every live slot is emitted and
    /// the bits are rewritten from scratch. Single-threaded IJob: 25k entries is
    /// ~0.1-0.3 ms in Burst, and ordered appends keep the output deterministic.
    /// </summary>
    [BurstCompile]
    public struct LodClassifyJob : IJob
    {
        public NativeArray<PrismSpatialData> Prisms; // read-write: maintains the LodNear bit
        [ReadOnly] public NativeArray<float3> Centers;
        public int EntryCount;
        public int CenterCount;
        public float NearRadiusSq; // enter threshold: a FAR prism becomes near inside this
        public float FarRadiusSq;  // exit threshold (≥ NearRadiusSq): a NEAR prism becomes far outside this
        public bool Reconcile;
        public NativeList<int> BecameNear;
        public NativeList<int> BecameFar;

        public void Execute()
        {
            for (int i = 0; i < EntryCount; i++)
            {
                var p = Prisms[i];
                if ((p.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;

                bool wasNear = (p.Flags & PrismFlags.LodNear) != 0;

                // Hysteresis: entering the bubble uses the tight radius, leaving it
                // the wide one - prisms in the annulus keep their prior state, so
                // the boundary of a MOVING focus stops emitting near/far flip
                // transitions (and collider re-toggles) every tick. A reconcile has
                // no trusted prior state: classify by the wide radius (collider-on
                // is the safe direction).
                float thresholdSq = (Reconcile || wasNear) ? FarRadiusSq : NearRadiusSq;

                bool near = false;
                for (int cI = 0; cI < CenterCount; cI++)
                {
                    if (math.distancesq(p.Position, Centers[cI]) <= thresholdSq)
                    {
                        near = true;
                        break; // near at least one focus - no need to test the rest
                    }
                }

                if (near == wasNear && !Reconcile) continue;

                if (near)
                {
                    p.Flags |= PrismFlags.LodNear;
                    BecameNear.Add(i);
                }
                else
                {
                    p.Flags = (byte)(p.Flags & ~PrismFlags.LodNear);
                    BecameFar.Add(i);
                }
                Prisms[i] = p;
            }
        }
    }

    /// <summary>
    /// <see cref="PrismSpatialIndex.SegmentsOccupied"/>'s kernel: per capsule, QuerySegment's bucket walk and test
    /// (the same AABB, bucket size, flag test and <see cref="PrismSpatialIndex.DistanceToSegmentSq"/>), stopping at
    /// the first live entry inside. A capsule whose bucket walk QuerySegment would refuse (more buckets than slots,
    /// its linear path) is answered 1 - unknown, so the caller asks QuerySegment itself.
    /// </summary>
    [BurstCompile]
    public struct SegmentOccupancyJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Spatial;
        [ReadOnly] public NativeParallelMultiHashMap<int3, int> Buckets;
        [ReadOnly] public NativeArray<float3> A;
        [ReadOnly] public NativeArray<float3> AB;
        [ReadOnly] public NativeArray<float> Radius;
        public int HighWaterMark;
        [WriteOnly] public NativeArray<byte> Occupied;

        public void Execute(int i)
        {
            float3 a = A[i];
            float3 ab = AB[i];
            float r = Radius[i];
            float rSq = r * r;
            float abLenSq = math.lengthsq(ab);
            float3 b = a + ab;

            int3 min = (int3)math.floor((math.min(a, b) - r) / PrismSpatialIndex.BucketSizeMeters);
            int3 max = (int3)math.floor((math.max(a, b) + r) / PrismSpatialIndex.BucketSizeMeters);
            long volume = (long)(max.x - min.x + 1) * (max.y - min.y + 1) * (max.z - min.z + 1);
            if (volume > HighWaterMark) { Occupied[i] = 1; return; }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!Buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it)) continue;
                do
                {
                    var s = Spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (PrismSpatialIndex.DistanceToSegmentSq(s.Position, a, ab, abLenSq) > rSq) continue;
                    Occupied[i] = 1;
                    return;
                } while (Buckets.TryGetNextValue(out idx, ref it));
            }
            Occupied[i] = 0;
        }
    }

    /// <summary>
    /// Burst-compiled per-cell volume summation over the packed arrays - the
    /// compute half of Cell.EnsureVolumeFresh ("volume is the spine"). One linear
    /// pass filters slots bound to the target cell (live, not destroyed) and
    /// accumulates the exact sums the old managed per-prism pass produced:
    /// all-source volume by domain, environment volume by domain, environment
    /// volume inside the nucleus by domain, plus the three totals. ~0.1-0.3 ms
    /// at 25k entries vs ~10 ms/frame for the managed 8000-prism slice it
    /// replaces (same collapse as LodClassifyJob). Runs synchronously (.Run()),
    /// like every other query in this index - no job/mutation races.
    /// </summary>
    [BurstCompile]
    public struct CellVolumeSumJob : IJob
    {
        [ReadOnly] public NativeArray<PrismSpatialData> Spatial;
        [ReadOnly] public NativeArray<PrismCellData> CellData;
        public int EntryCount;
        public short CellId;
        public float3 Centre;
        public float NucleusRadiusSqr;
        public NativeArray<float> Results; // layout: PrismSpatialIndex.CellVolume* constants

        public void Execute()
        {
            for (int i = 0; i < PrismSpatialIndex.CellVolumeResultCount; i++)
                Results[i] = 0f;

            for (int i = 0; i < EntryCount; i++)
            {
                var cd = CellData[i];
                if (cd.CellId != CellId) continue;
                var s = Spatial[i];
                if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                float v = cd.Volume;
                if (v <= 0f) continue; // destroyed / not yet grown

                int slot = cd.DomainSlot;
                Results[PrismSpatialIndex.CellVolumeBySlot + slot] += v;
                Results[PrismSpatialIndex.CellVolumeTotal] += v;

                if (cd.EnvMass == 0) continue; // fauna bodies: volume-only mass

                // A team's super-shielded prism: it holds the nucleus claim like any mass, and nothing else.
                if (cd.EnvMass == PrismSpatialIndex.EnvMassClaimOnly)
                {
                    if (NucleusRadiusSqr > 0f && math.distancesq(s.Position, Centre) <= NucleusRadiusSqr)
                        Results[PrismSpatialIndex.CellNucleusEnvVolumeBySlot + slot] += v;
                    continue;
                }

                Results[PrismSpatialIndex.CellEnvVolumeBySlot + slot] += v;
                Results[PrismSpatialIndex.CellEnvVolumeTotal] += v;

                // Node control vs feeding ground: environment mass inside the
                // nucleus claims control; everything outside is edible prey.
                // Without a nucleus zone the whole cell is the feeding ground
                // (exterior == environment total, OpposingVolume's else-branch).
                if (NucleusRadiusSqr > 0f &&
                    math.distancesq(s.Position, Centre) <= NucleusRadiusSqr)
                    Results[PrismSpatialIndex.CellNucleusEnvVolumeBySlot + slot] += v;
                else
                    Results[PrismSpatialIndex.CellExteriorEnvVolumeTotal] += v;
            }
        }
    }

    /// <summary>
    /// Owner of "virtual" spatial-index entries: data-driven prisms (e.g. swarm members
    /// simulated in a job) that have no GameObject <see cref="Prism"/> until something
    /// actually needs one. Queries that only DETECT see the entry by slot id
    /// (<see cref="PrismSpatialIndex.QuerySphereIds"/>); anything that must APPLY gameplay
    /// to it (AOE damage) calls <see cref="MaterialiseVirtualPrism"/>, which returns a
    /// real, registered Prism (or null when the member is gone / cannot materialise).
    /// The index suspends the virtual slot as soon as a materialisation succeeds, so a
    /// member is counted exactly once; the owner calls
    /// <see cref="PrismSpatialIndex.SetVirtualSuspended"/>(id, false) when its proxy retires.
    /// </summary>
    public interface IVirtualPrismOwner
    {
        Prism MaterialiseVirtualPrism(int slot);
    }

    /// <summary>
    /// Optional companion of <see cref="IVirtualPrismOwner"/>: a per-frame budget on how many of the
    /// owner's entries BULK paths may materialise (each materialisation is an Instantiate). Asked by
    /// the AOE resolve (an over-budget virtual hit is deferred into the blast's backlog, never lost)
    /// and by <see cref="VirtualFauna"/>'s prey searches. A single targeted hit (a hitscan round, a
    /// projectile's own contact) resolves through <see cref="PrismSpatialIndex.ResolvePrism"/> and is
    /// never refused - the shot must land on the frame it is fired. Owners without a budget are
    /// always materialised. Docs/SWARM_FAUNA.md §19.
    /// </summary>
    public interface IVirtualPrismBudget
    {
        bool HasMaterialiseBudget(int slot);
    }

    /// <summary>
    /// THE canonical spatial index of all live prism mass. One registration
    /// lifecycle, multiple query views - see Docs/SPATIAL_INDEX.md before adding
    /// any new spatial query against prisms (Physics.OverlapSphere / CheckBox
    /// against prisms is an anti-pattern; query this index instead).
    ///
    /// Views served:
    ///   1. AOE damage    - Burst brute-force scan over the hot array, in two
    ///                      shapes: a sphere for the spherical explosion
    ///                      (ExplosionImpactor.ProcessBatchFrame) and an exact
    ///                      cone slab for the conic one (ProcessBatchConeFrame).
    ///                      Work an explosion cannot afford within its per-frame
    ///                      budget is deferred to a backlog and resolved by
    ///                      DrainPendingExplosionDamage - see "The AOE damage
    ///                      budget" in Docs/SPATIAL_INDEX.md.
    ///   2. Occupancy     - bucket hash grid + reservation set. Growth systems
    ///                      (GyroidAssembler / WallAssembler / SchwarzPAssembler)
    ///                      call TryReserve at the grow DECISION, before
    ///                      Instantiate - this closes the race that
    ///                      Physics.CheckBox could never close (prism colliders
    ///                      are disabled for the first Prism.waitTime seconds
    ///                      after spawn).
    ///   3. Neighborhood  - QuerySphere (gather live prisms in range) and
    ///                      IsAnyPrismWithin (boolean probe) serve fauna senses
    ///                      (LightFauna / Boid), assembler mate-finding
    ///                      (GyroidAssembler / WallAssembler) and trail passives
    ///                      (ScoutTrailPrismScaler) - no physics broadphase, no
    ///                      per-collider GetComponent, no scratch-array
    ///                      truncation. See Docs/SPATIAL_INDEX.md.
    ///   4. Cell density  - Register/MarkRestored file each prism into its
    ///                      containing cell's per-domain density grids
    ///                      (Cell.AddBlock); MarkDestroyed/Unregister remove it.
    ///                      The coarse view rides the same lifecycle stream as
    ///                      the fine views, so they cannot diverge (Phase 3).
    ///
    /// Data layout (hot/cold split):
    ///   _spatial[i]  - PrismSpatialData (16B) - read by Burst job for ALL prisms
    ///   _damage[i]   - PrismDamageData  (8B)  - read on main thread for HIT prisms only
    ///   _cellData[i] - PrismCellData    (8B)  - cell-volume summation view (CellVolumeSumJob)
    ///   _prisms[i]   - Prism reference         - managed array for applying damage
    ///   _buckets     - int3 bucket key → index - incremental, prisms are mostly static
    ///
    /// The Burst job scans only _spatial, keeping the working set tight.
    /// Domain/shield/volume data in _damage is never loaded into cache during the scan -
    /// it's only touched for the small set of prisms that actually got hit.
    ///
    /// Registration lifecycle (all main-thread):
    ///   Assembler.GetGrowthInfo()  → TryReserve(pos) BEFORE Instantiate (growth only)
    ///   Prism.CreateBlockCoroutine → Register(prism) → stores index on Prism,
    ///                                consumes the matching reservation, binds the
    ///                                containing cell's density grids
    ///   Prism.SetupDestruction     → MarkDestroyed(index) → AOE skips, bucket
    ///                                freed, cell grids release the prism
    ///   Prism.Restore              → MarkRestored(index) → re-enters AOE +
    ///                                bucket + cell grids
    ///   Prism.OnDisable/OnDestroy  → Unregister(index) → frees slot, releases
    ///                                the cell binding
    ///   PrismTeamManager (steal)   → ForwardDomainChangeToCell(index) re-files
    ///                                the prism in its cell's per-domain grids
    ///   PrismStateManager          → UpdateShieldState(index, ...) on state change
    ///   Assembler movers / fauna   → UpdatePosition(index, pos) - anything that
    ///                                moves a registered prism (gyroid/wall bond
    ///                                steering, fauna body prisms swimming) must
    ///                                keep the stored position honest
    /// </summary>
    public class PrismSpatialIndex : Singleton<PrismSpatialIndex>
    {
        private const int INITIAL_CAPACITY = 4096;
        private const int JOB_BATCH_SIZE = 256;

        /// <summary>
        /// Edge length of the occupancy hash-grid buckets. Sized to the gyroid
        /// bond spacing (~8m: |DeltaPosition| ≈ 2.7 × separationDistance 3) so an
        /// occupancy probe of radius ≤ half-spacing touches at most 8 buckets.
        /// </summary>
        public const float BucketSizeMeters = 8f;

        /// <summary>Quantization step for reservation keys (half bond spacing).</summary>
        private const float ReservationQuantum = 4f;

        // --- Cell-volume summation view: result layout (CellVolumeSumJob) ---
        // Domain slots are 0 Jade / 1 Ruby / 2 Gold / 3 Blue, matching
        // Cell's published dictionary order.
        public const int CellDomainSlotCount = 4;
        public const int CellVolumeBySlot = 0;            // [0..3]  all-source volume by domain slot
        public const int CellEnvVolumeBySlot = 4;         // [4..7]  environment volume by domain slot
        public const int CellNucleusEnvVolumeBySlot = 8;  // [8..11] environment volume inside the nucleus by slot
        public const int CellVolumeTotal = 12;
        public const int CellEnvVolumeTotal = 13;
        public const int CellExteriorEnvVolumeTotal = 14;
        public const int CellVolumeResultCount = 15;

        /// <summary>
        /// Safety net for reservations that are claimed but never confirmed by a
        /// Register (spawn skipped, prism AOE-killed inside Prism.waitTime, caller
        /// abandoned the GrowthInfo). Spawn-to-register is waitTime (0.6s) plus one
        /// flora grow cadence, so 5s is comfortably past any legitimate confirm.
        /// </summary>
        public const float ReservationTtlSeconds = 5f;

        /// <summary>
        /// Maximum prisms an explosion may DAMAGE per frame.
        /// Spreading damage across frames prevents catastrophic frame spikes
        /// (e.g. 2000+ prisms destroyed in one frame → 426ms).
        ///
        /// The budget bounds COST, not coverage. It is spent only on an actual
        /// <see cref="Prism.Damage"/> call - a dead slot, a super-shield block, or a
        /// same-domain shield activation resolves for free, so friendly mass sharing
        /// the blast can no longer starve enemy mass out of the budget.
        ///
        /// Over-budget hits are NOT dropped: they are claimed into the explosion's
        /// alreadyHit set and pushed onto its pending backlog, which is drained FIFO
        /// on later frames (and past the end of the visual, see
        /// <see cref="DrainPendingExplosionDamage"/>). The previous contract - skip
        /// without claiming and trust "the Burst job will re-find these prisms next
        /// frame" - is only sound while the query volume is NESTED frame to frame.
        /// That holds for the spherical explosion (fixed centre, growing radius) but
        /// is false for the conic explosion, whose volume TRANSLATES: its slab
        /// advances past skipped prisms and never returns, so every deferred prism
        /// was permanently undamaged. That was the "prisms inside the cone survive
        /// the blast" bug.
        /// </summary>
        private const int MAX_NEW_HITS_PER_FRAME = 48;

        /// <summary>
        /// Benchmark/diagnostic override of the per-frame damage budget (0 = the
        /// authored default above). The budget was sized for the CPU-per-effect era;
        /// the stress rig lifts it to measure what the clock-material system can
        /// take UNWEAKENED — the wavefront then destroys prisms the frame it reaches
        /// them instead of trickling at 48/frame. Gameplay never sets this.
        /// </summary>
        public static int DamageBudgetPerFrameOverride = 0;

        // Benchmark-harness override; a play exit mid-run must not leave gameplay unthrottled.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetBudgetOverride() => DamageBudgetPerFrameOverride = 0;

        static int EffectiveDamageBudget =>
            DamageBudgetPerFrameOverride > 0 ? DamageBudgetPerFrameOverride : MAX_NEW_HITS_PER_FRAME;

        /// <summary>
        /// Upper bound on backlog entries a single frame may dequeue — 8× the damage
        /// budget, tracking any override. Entries whose prism died (or whose slot was
        /// recycled) resolve for free, so without this a queue full of dead entries
        /// would be walked in one frame.
        /// </summary>
        static int EffectiveDrainExamined
        {
            get
            {
                // long: an int.MaxValue override must not wrap the *8.
                long scaled = (long)EffectiveDamageBudget * 8;
                return scaled > int.MaxValue ? int.MaxValue : (int)scaled;
            }
        }

        /// <summary>
        /// Sentinel for "no generation check" - used by same-frame hits, which have no
        /// aliasing window. Never produced by Register (it pre-increments from 0).
        /// </summary>
        private const int AnyGeneration = 0;

        // Hot: scanned by Burst job every frame during AOE
        private NativeArray<PrismSpatialData> _spatial;

        // Cold: read only for hit prisms on main thread
        private NativeArray<PrismDamageData> _damage;

        // Cell-volume summation view: live volume + cell binding + live domain per
        // slot, scanned by CellVolumeSumJob on each cell's 0.25s recompute.
        private NativeArray<PrismCellData> _cellData;
        private NativeArray<float> _cellVolumeScratch;

        // Shell view (cold): world pose of each shielded slot's analytic shell,
        // read by ShellContactQueryJob only for shield-flagged slots.
        private NativeArray<PrismShellData> _shell;

        // Async summation snapshot: the live arrays are mutated freely on the main
        // thread (Register / UpdateCellVolume per grower / steals), so a
        // worker-thread sum job reads a point-in-time COPY instead. One snapshot
        // per frame is shared by every cell that schedules that frame; taking a
        // new one first completes all prior readers (they finished long ago -
        // requests are 0.25s apart). Main-thread cost = one memcpy, constant
        // whether or not Burst is active in the editor.
        private NativeArray<PrismSpatialData> _sumSnapSpatial;
        private NativeArray<PrismCellData> _sumSnapCellData;
        private int _sumSnapCount;
        private int _sumSnapFrame = -1;
        private JobHandle _sumSnapReaders;
        private static readonly ProfilerMarker s_volumeSnapshotMarker = new("Cell.VolumeSum.Snapshot");

        // Managed: Prism references for applying damage callbacks
        private Prism[] _prisms;

        // Virtual-entry cold record (parallel to _prisms): owner + the owner's own slot
        // key. Non-null owner ⇔ the slot is a virtual entry (its _prisms slot is null).
        private IVirtualPrismOwner[] _virtualOwners;
        private int[] _virtualSlots;
        // Bounding radius of a virtual entry (a real prism's is 0.5 * lossyScale.magnitude, which a
        // swept weapon adds for contact) - cold, read only by the virtual-entry queries' callers.
        private float[] _virtualRadius;
        public int VirtualCount { get; private set; }

        /// <summary>
        /// Bumped by every write that can put a live entry somewhere it was not: a bucket add (register, restore,
        /// a virtual register, a bucket crossing) and every position write (<see cref="UpdatePosition"/>,
        /// <see cref="UpdatePositionsBatch"/>). Removals do not bump it - an entry leaving can only make a query
        /// find less. A caller that answered "is anything near here?" earlier in the frame
        /// (<see cref="SegmentsOccupied"/>, read by <c>ProjectileSweepBatch</c>) may trust a "no" only while this
        /// is unchanged.
        /// </summary>
        public int WriteStamp { get; private set; }

        // Per-slot occupancy stamp, incremented on every Register. A slot index is
        // only a valid handle while its generation is unchanged, so anything that
        // holds an index across frames (the explosion backlog) can detect BOTH a
        // free-list recycle to a different prism AND a pooled prism re-entering the
        // same slot for a new life. Object identity alone catches only the first.
        private int[] _slotGeneration;

        // Managed: the cell whose per-domain density grids each prism is filed in
        // (the coarse view of this same lifecycle), or null - open space, fauna
        // bodies, slot free. Bound on Register/MarkRestored, released on
        // MarkDestroyed/Unregister.
        private Cell[] _cells;

        private int _highWaterMark;
        private readonly Stack<int> _freeList = new(256);
        private NativeList<AOEHit> _aoeHits;

        // Occupancy view: bucket key → registry index, one entry per LIVE
        // (active, not destroyed) prism. Maintained incrementally by
        // Register / MarkDestroyed / MarkRestored / Unregister / UpdatePosition.
        private NativeParallelMultiHashMap<int3, int> _buckets;
        private int _bucketEntryCount;

        // Reservation view: quantized position → claim. Managed dictionary is fine
        // here - reservations are few (bounded by spawn rate × TTL) and main-thread.
        private struct Reservation
        {
            public Vector3 Position;
            public float Expires;
        }
        private readonly Dictionary<Vector3Int, Reservation> _reservations = new();
        private readonly List<Vector3Int> _scratchKeys = new(16);
        private float _nextReservationPrune;

        // --- ProfilerMarkers ---
        // Note: the source branch (PrismAOERegistry on development) had two more
        // markers, AOE.BurstJob.ScheduleECS and AOE.ResolveDamage.ECS - bleeding-edge
        // has no ECS companion-entity path, so they have no code to attach to.
        private static readonly ProfilerMarker s_processExplosion = new("AOE.ProcessExplosion");
        private static readonly ProfilerMarker s_burstJobSchedule = new("AOE.BurstJob.Schedule");
        private static readonly ProfilerMarker s_resolveDamage = new("AOE.ResolveDamage");
        private static readonly ProfilerMarker s_shellQuery = new("ShellContact.Query");
        private static readonly ProfilerMarker s_linearScan = new("PrismSpatialIndex.LinearScan");
        private static readonly ProfilerMarker s_bucketScan = new("PrismSpatialIndex.BucketScan");

        public bool IsAvailable => _spatial.IsCreated;
        public int HighWaterMark => _highWaterMark;

        /// <summary>
        /// Number of live (active, not destroyed) entries - the O(1) counterpart
        /// of <see cref="CopyLivePrisms"/>'s count, maintained by
        /// Register/MarkDestroyed/MarkRestored/Unregister. Telemetry + LOD sizing;
        /// population-scale consumers must not need an O(N) walk just to count.
        /// </summary>
        public int LiveCount { get; private set; }

        public static PrismSpatialIndex EnsureInstance()
        {
            if (Instance != null) return Instance;
            var go = new GameObject("[PrismSpatialIndex]");
            go.AddComponent<PrismSpatialIndex>();
            return Instance;
        }

        public override void Awake()
        {
            base.Awake();
            _spatial = new NativeArray<PrismSpatialData>(INITIAL_CAPACITY, Allocator.Persistent);
            _damage = new NativeArray<PrismDamageData>(INITIAL_CAPACITY, Allocator.Persistent);
            _cellData = new NativeArray<PrismCellData>(INITIAL_CAPACITY, Allocator.Persistent);
            _cellVolumeScratch = new NativeArray<float>(CellVolumeResultCount, Allocator.Persistent);
            _shell = new NativeArray<PrismShellData>(INITIAL_CAPACITY, Allocator.Persistent);
            _prisms = new Prism[INITIAL_CAPACITY];
            _virtualOwners = new IVirtualPrismOwner[INITIAL_CAPACITY];
            _virtualSlots = new int[INITIAL_CAPACITY];
            _virtualRadius = new float[INITIAL_CAPACITY];
            _slotGeneration = new int[INITIAL_CAPACITY];
            _cells = new Cell[INITIAL_CAPACITY];
            _aoeHits = new NativeList<AOEHit>(512, Allocator.Persistent);
            _buckets = new NativeParallelMultiHashMap<int3, int>(INITIAL_CAPACITY, Allocator.Persistent);
            _lodCenters = new NativeArray<float3>(16, Allocator.Persistent);
            _lodBecameNear = new NativeList<int>(512, Allocator.Persistent);
            _lodBecameFar = new NativeList<int>(512, Allocator.Persistent);
            _scanHits = new NativeList<int>(512, Allocator.Persistent);
        }

        #region Prism motion (PrismMotion's contact rule)

        /// <summary>The position this slot is filed under — last frame's for anything a mover has
        /// not written back yet. Out of range reads as the origin.</summary>
        internal float3 StoredPosition(int index) =>
            index >= 0 && index < _highWaterMark ? _spatial[index].Position : float3.zero;

        /// <summary>The slot's LIVE volume (the cell-summation view's, refreshed on growth), the input
        /// to <see cref="PrismMotion.ContactRadius"/>. Out of range reads as 0.</summary>
        internal float ContactVolume(int index) =>
            index >= 0 && index < _highWaterMark && _cellData.IsCreated ? _cellData[index].Volume : 0f;

        /// <summary>
        /// The hot arrays and the bucket grid, read-only, for <see cref="PrismMotion.ContactJob"/>.
        /// Same-frame only: a job holding these must be completed before ANY index write (a move, a
        /// register, a destroy), since every write may move or reallocate them.
        /// </summary>
        internal bool TryGetMotionView(out NativeArray<PrismSpatialData> spatial, out NativeArray<PrismCellData> cellData,
            out NativeParallelMultiHashMap<int3, int> buckets, out int highWaterMark)
        {
            spatial = _spatial;
            cellData = _cellData;
            buckets = _buckets;
            highWaterMark = _highWaterMark;
            return _spatial.IsCreated && _cellData.IsCreated && _buckets.IsCreated;
        }

        #endregion

        #region Bucket grid

        private static int3 BucketKey(float3 position) =>
            (int3)math.floor(position / BucketSizeMeters);

        private void AddToBucket(int index, float3 position)
        {
            WriteStamp++;
            if (_bucketEntryCount >= _buckets.Capacity)
                _buckets.Capacity = _buckets.Capacity * 2;
            _buckets.Add(BucketKey(position), index);
            _bucketEntryCount++;
        }

        private void RemoveFromBucket(int index, float3 position)
        {
            var key = BucketKey(position);
            if (!_buckets.TryGetFirstValue(key, out int value, out var it)) return;
            do
            {
                if (value != index) continue;
                _buckets.Remove(it);
                _bucketEntryCount--;
                return;
            } while (_buckets.TryGetNextValue(out value, ref it));
        }

        /// <summary>
        /// True when probing every bucket in the AABB would touch more entries than a
        /// straight scan of the slot array - wide queries (Scout open-space probes reach
        /// 100m → 26³ ≈ 17k bucket lookups) are cheaper as one pass over the hot array.
        /// </summary>
        private bool BucketWalkCostsMoreThanLinearScan(int3 min, int3 max)
        {
            long bucketVolume = (long)(max.x - min.x + 1) * (max.y - min.y + 1) * (max.z - min.z + 1);
            return bucketVolume > _highWaterMark;
        }

        /// <summary>
        /// True if any LIVE prism (active, not destroyed - reservations excluded)
        /// sits within <paramref name="radius"/> of <paramref name="position"/>.
        /// Bucket-accelerated for tight radii, linear hot-array scan for wide ones.
        /// No physics, no allocation.
        /// </summary>
        public bool IsAnyPrismWithin(Vector3 position, float radius)
        {
            if (!_buckets.IsCreated) return false;
            float3 center = position;
            float radiusSq = radius * radius;
            int3 min = (int3)math.floor((center - radius) / BucketSizeMeters);
            int3 max = (int3)math.floor((center + radius) / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
            {
                for (int i = 0; i < _highWaterMark; i++)
                {
                    var s = _spatial[i];
                    if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue &&
                        math.distancesq(s.Position, center) <= radiusSq)
                        return true;
                }
                return false;
            }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue &&
                        math.distancesq(s.Position, center) <= radiusSq)
                        return true;
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return false;
        }

        /// <summary>
        /// Gathers every LIVE prism (active, not destroyed) within
        /// <paramref name="radius"/> of <paramref name="center"/> into
        /// <paramref name="results"/> (cleared first) and returns the count.
        /// The replacement for Physics.OverlapSphere against prisms: same
        /// population as the AOE view, returns Prism references directly (no
        /// per-collider GetComponent), unbounded (no NonAlloc truncation), and
        /// allocation-free given a reused caller list.
        ///
        /// Results are an unordered snapshot - entries can be destroyed by the
        /// caller's own side effects mid-iteration (consume, steal, convert), so
        /// iterate with a null/destroyed guard, exactly as collider snapshots
        /// required. Main-thread only.
        /// </summary>
        public int QuerySphere(Vector3 center, float radius, List<Prism> results)
        {
            results.Clear();
            if (!_buckets.IsCreated || _highWaterMark == 0) return 0;
            float3 c = center;
            float radiusSq = radius * radius;
            int3 min = (int3)math.floor((c - radius) / BucketSizeMeters);
            int3 max = (int3)math.floor((c + radius) / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
                return LinearCapsuleScan(c, float3.zero, 0f, radiusSq, results);
            if (BucketCapsuleScanJob.IsWorthStarting(min, max))
                return BucketCapsuleScan(min, max, c, float3.zero, 0f, radiusSq, results);

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (math.distancesq(s.Position, c) > radiusSq) continue;
                    var prism = _prisms[idx];
                    if (prism) results.Add(prism);
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return results.Count;
        }

        /// <summary>
        /// The SWEPT counterpart of <see cref="QuerySphere"/>: gathers every LIVE prism whose
        /// centre lies within <paramref name="radius"/> of the SEGMENT
        /// <paramref name="a"/>→<paramref name="b"/>, i.e. inside a capsule.
        ///
        /// This exists because a fast projectile is a **teleport, not a sweep**:
        /// <c>Projectile.MoveProjectileAsync</c> advances the transform by
        /// <c>Velocity·Δt</c> each frame, and PhysX samples that discrete trigger once per
        /// physics step. A Sparrow round at its base 375 u/s covers 6.25 u per frame behind a
        /// 1.65-diameter hit sphere, so **~74% of its path is never tested** — and at high
        /// SPACE (3375 u/s) that becomes ~97%. Prisms in the gaps are silently passed
        /// through, which reads in play as a gun that cannot clear a small area no matter how
        /// much you shoot. Querying the segment restores full path coverage without inflating
        /// the projectile.
        ///
        /// Same conventions as <see cref="QuerySphere"/>: results are cleared first, the test
        /// is against the prism's CENTRE (callers wanting contact against a prism's extent
        /// must add their own allowance and refine), the snapshot is unordered and entries can
        /// be destroyed by the caller's own side effects mid-iteration, and it is main-thread
        /// only with no allocation given a reused list.
        ///
        /// A degenerate segment (a == b) reduces to exactly <see cref="QuerySphere"/>.
        /// </summary>
        public int QuerySegment(Vector3 a, Vector3 b, float radius, List<Prism> results)
        {
            results.Clear();
            if (!_buckets.IsCreated || _highWaterMark == 0) return 0;

            float3 p0 = a;
            float3 ab = (float3)b - p0;
            float abLenSq = math.lengthsq(ab);
            float radiusSq = radius * radius;

            // The capsule's AABB — thin in the two axes across the flight, so the bucket walk
            // stays cheap even on a long step.
            float3 lo = math.min(p0, (float3)b) - radius;
            float3 hi = math.max(p0, (float3)b) + radius;
            int3 min = (int3)math.floor(lo / BucketSizeMeters);
            int3 max = (int3)math.floor(hi / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
                return LinearCapsuleScan(p0, ab, abLenSq, radiusSq, results);
            if (BucketCapsuleScanJob.IsWorthStarting(min, max))
                return BucketCapsuleScan(min, max, p0, ab, abLenSq, radiusSq, results);

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (DistanceToSegmentSq(s.Position, p0, ab, abLenSq) > radiusSq) continue;
                    var prism = _prisms[idx];
                    if (prism) results.Add(prism);
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return results.Count;
        }

        /// <summary>
        /// The TAPERING counterpart of <see cref="QuerySegment"/>: gathers every LIVE prism
        /// whose centre lies inside a cone of half-angle <paramref name="halfAngleDegrees"/>
        /// opening from <paramref name="apex"/> along <paramref name="direction"/>, out to
        /// <paramref name="length"/>, with a <paramref name="minRadius"/> floor near the apex.
        ///
        /// It exists because a hitscan weapon is aimed in ANGLE and a capsule is not. A fixed
        /// radius is a tube: 4 u at 3,000 u subtends 0.076°, which inside a 22° scope is about
        /// 7 px — a needle the player cannot aim, while the same 4 u at point-blank range is a
        /// blunderbuss. A cone covers a CONSTANT on-screen area at every range, so "put the
        /// reticle on it" means the same thing everywhere along the beam, and the reticle can
        /// be drawn at the cone's true angular size.
        ///
        /// The floor is what keeps the apex honest: a pure cone has zero radius at the muzzle,
        /// so mass the ship is about to fly into would be missed by the one weapon pointed
        /// straight at it.
        ///
        /// Same conventions as <see cref="QuerySegment"/>: results are cleared first, the test
        /// is against the prism's CENTRE, the snapshot is UNORDERED (callers that stop at the
        /// first hit must sort along <paramref name="direction"/> themselves), entries can be
        /// destroyed by the caller's own side effects mid-iteration, and it is main-thread only
        /// with no allocation given a reused list.
        ///
        /// <paramref name="direction"/> need not be normalized; a zero direction returns 0.
        /// </summary>
        public int QueryCone(Vector3 apex, Vector3 direction, float length, float halfAngleDegrees,
            float minRadius, List<Prism> results)
        {
            results.Clear();
            if (!_buckets.IsCreated || _highWaterMark == 0) return 0;
            if (length <= 0f) return 0;

            float3 dir = direction;
            float dirLenSq = math.lengthsq(dir);
            if (dirLenSq < 1e-8f) return 0;
            dir *= math.rsqrt(dirLenSq);

            float3 p0 = apex;
            float tanHalf = math.tan(math.radians(math.clamp(halfAngleDegrees, 0f, 89f)));
            minRadius = math.max(minRadius, 0f);
            float endRadius = math.max(minRadius, length * tanHalf);

            // Conservative AABB: the capsule that circumscribes the cone. Thin across the
            // flight for any sane half-angle, so the bucket walk stays cheap on a long shot.
            float3 end = p0 + dir * length;
            float3 lo = math.min(p0, end) - endRadius;
            float3 hi = math.max(p0, end) + endRadius;
            int3 min = (int3)math.floor(lo / BucketSizeMeters);
            int3 max = (int3)math.floor(hi / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
            {
                for (int i = 0; i < _highWaterMark; i++)
                {
                    var s = _spatial[i];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (!ConeContains(s.Position, p0, dir, length, tanHalf, minRadius)) continue;
                    var prism = _prisms[i];
                    if (prism) results.Add(prism);
                }
                return results.Count;
            }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (!ConeContains(s.Position, p0, dir, length, tanHalf, minRadius)) continue;
                    var prism = _prisms[idx];
                    if (prism) results.Add(prism);
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return results.Count;
        }

        /// <summary>
        /// Is <paramref name="p"/> inside the cone from <paramref name="apex"/> along the UNIT
        /// <paramref name="dir"/>? The allowed radius at axial distance t is
        /// <c>max(minRadius, t · tanHalf)</c>, and the perpendicular distance falls out of the
        /// axial projection for free because <paramref name="dir"/> is unit length.
        /// </summary>
        public static bool ConeContains(float3 p, float3 apex, float3 dir, float length,
            float tanHalf, float minRadius)
        {
            float3 rel = p - apex;
            float t = math.dot(rel, dir);
            if (t < 0f || t > length) return false;
            float allowed = math.max(minRadius, t * tanHalf);
            float perpSq = math.max(0f, math.lengthsq(rel) - t * t);
            return perpSq <= allowed * allowed;
        }

        /// <summary>
        /// How many LIVE prisms stand inside the CONE from <paramref name="apex"/> (a point) to
        /// the disc of <paramref name="baseRadius"/> at <paramref name="basePoint"/> — i.e. how
        /// much mass is between a lens and a thing it is looking at.
        ///
        /// <para>A COUNT rather than a gather, deliberately: the caller wants "is this view
        /// blocked, and by how much", and in a dense arena (Atlantis ~69k prisms, Rampage's
        /// intensity-1 forest ~49k) materialising a <c>List&lt;Prism&gt;</c> of several thousand
        /// managed references per candidate vantage — and then discarding all of them — costs far
        /// more than the walk itself. Nothing here touches <c>_prisms</c>.</para>
        ///
        /// <para>The shape is a CONE and not <see cref="QuerySegment"/>'s capsule because that is
        /// what occlusion actually is: a prism a metre off the axis at the far end barely clips the
        /// subject's silhouette, while the same prism a metre off the axis right at the lens fills
        /// the frame. The cone from the eye to the subject's circumscribing sphere is very nearly
        /// <c>PrismOcclusionCorridor</c>'s own volume, so a caller counting here and the shader
        /// clearing there are describing one geometry — with one difference worth stating rather
        /// than papering over: the corridor is a FRUSTUM (a circle of <c>nearRadiusScale</c> hull
        /// radii at the lens, because a pure cone is thinnest exactly where a prism does the most
        /// damage) and this count is a pure CONE. They diverge only within a half-hull-radius of
        /// the lens, which sits inside the camera's own near clip and so cannot be photographed.</para>
        ///
        /// <para>Both caps are exclusive: a prism behind the apex or past the base disc is not
        /// between them and is not counted, which is what lets a caller end the cone one hull
        /// radius short of the subject and so count what OBSCURES the ship rather than the ship's
        /// own surroundings. Main-thread only; allocates nothing.</para>
        /// </summary>
        public int CountInCone(Vector3 apex, Vector3 basePoint, float baseRadius)
        {
            if (!_buckets.IsCreated || _highWaterMark == 0) return 0;

            float3 p0 = apex;
            float3 ab = (float3)basePoint - p0;
            float abLenSq = math.lengthsq(ab);
            if (abLenSq < 1e-6f || baseRadius <= 0f) return 0;

            // The cone is contained in the capsule of the same axis and radius, so the AABB — and
            // therefore the bucket walk — is QuerySegment's.
            float3 lo = math.min(p0, (float3)basePoint) - baseRadius;
            float3 hi = math.max(p0, (float3)basePoint) + baseRadius;
            int3 min = (int3)math.floor(lo / BucketSizeMeters);
            int3 max = (int3)math.floor(hi / BucketSizeMeters);

            int count = 0;

            if (BucketWalkCostsMoreThanLinearScan(min, max))
            {
                for (int i = 0; i < _highWaterMark; i++)
                {
                    var s = _spatial[i];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (IsInsideCone(s.Position, p0, ab, abLenSq, baseRadius)) count++;
                }
                return count;
            }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (IsInsideCone(s.Position, p0, ab, abLenSq, baseRadius)) count++;
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return count;
        }

        /// <summary>
        /// Is <paramref name="p"/> inside the cone from <paramref name="a"/> (a point) to the disc
        /// of <paramref name="baseRadius"/> at <c>a + ab</c>? The axial parameter is deliberately
        /// UNCLAMPED, unlike <see cref="DistanceToSegmentSq"/>'s: clamping would round a prism
        /// behind the apex onto the apex and a prism past the base onto the base disc, turning a
        /// cone into a capsule with rounded caps and counting mass on the wrong side of both ends.
        ///
        /// <para>Public for the same reason <see cref="DistanceToSegmentSq"/> is: the geometry is
        /// the part that can be silently wrong, and it is the only part an edit-mode test can
        /// reach without a live index.</para>
        /// </summary>
        public static bool IsInsideCone(float3 p, float3 a, float3 ab, float abLenSq, float baseRadius)
        {
            float3 ap = p - a;
            float t = math.dot(ap, ab) / abLenSq;
            if (t <= 0f || t >= 1f) return false;

            // |ap|^2 - (t|ab|)^2 is the squared perpendicular offset; the cone's allowance there
            // grows linearly from nothing at the lens to baseRadius at the subject.
            float perpSq = math.lengthsq(ap) - t * t * abLenSq;
            float allowed = baseRadius * t;
            return perpSq <= allowed * allowed;
        }
        /// <summary>
        /// Squared distance from <paramref name="p"/> to the segment starting at
        /// <paramref name="a"/> with direction/length <paramref name="ab"/> — the same
        /// point-to-segment metric a CapsuleCollider uses, clamped to the endpoints.
        /// </summary>
        public static float DistanceToSegmentSq(float3 p, float3 a, float3 ab, float abLenSq)
        {
            float t = abLenSq > 1e-8f ? math.saturate(math.dot(p - a, ab) / abLenSq) : 0f;
            return math.distancesq(p, a + ab * t);
        }

        static readonly ProfilerMarker s_SegmentsOccupiedMarker = new("PrismSpatialIndex.SegmentsOccupied");

        /// <summary>
        /// MANY segments at once: for each capsule <c>a[i]..a[i]+ab[i]</c> of radius <c>radius[i]</c>, writes 1 when
        /// <see cref="QuerySegment"/> on it COULD return a prism and 0 when it certainly returns none. One parallel
        /// Burst job (<see cref="SegmentOccupancyJob"/>) with QuerySegment's own bucket walk and test, so a 0 is exact
        /// for these arrays at this <see cref="WriteStamp"/>. It errs only towards 1: a virtual entry counts (it has
        /// no Prism, so QuerySegment would drop it), and a capsule wide enough that QuerySegment would take its linear
        /// path is answered 1 without looking. Main thread; completes before it returns.
        /// <para>Built for the held guns (<c>ProjectileSweepBatch</c>): a Brittle Star keeps up to ~2000 rounds in
        /// the air and each one asked QuerySegment every frame, ~3.6 us apiece in the editor, almost always for
        /// nothing in open space.</para>
        /// </summary>
        public void SegmentsOccupied(NativeArray<float3> a, NativeArray<float3> ab, NativeArray<float> radius,
            NativeArray<byte> occupied, int count)
        {
            using var _ = s_SegmentsOccupiedMarker.Auto();
            if (count <= 0) return;
            if (!_buckets.IsCreated || !_spatial.IsCreated || _highWaterMark == 0)
            {
                for (int i = 0; i < count; i++) occupied[i] = 0;
                return;
            }

            new SegmentOccupancyJob
            {
                Spatial = _spatial,
                Buckets = _buckets,
                A = a,
                AB = ab,
                Radius = radius,
                HighWaterMark = _highWaterMark,
                Occupied = occupied,
            }.Schedule(count, 64).Complete();
        }

        /// <summary>
        /// Every live prism within <paramref name="radiusSq"/> of the segment a..a+ab (a sphere when ab is zero),
        /// by one Burst pass over the whole hot array (<see cref="LinearCapsuleScanJob"/>), appended to
        /// <paramref name="results"/> in slot order - the order the managed scan it replaced produced.
        /// </summary>
        int LinearCapsuleScan(float3 a, float3 ab, float abLenSq, float radiusSq, List<Prism> results)
        {
            using (s_linearScan.Auto())
            {
                _scanHits.Clear();
                new LinearCapsuleScanJob
                {
                    Spatial = _spatial,
                    Count = _highWaterMark,
                    A = a,
                    AB = ab,
                    AbLenSq = abLenSq,
                    RadiusSq = radiusSq,
                    Hits = _scanHits,
                }.Run();
                AppendHitPrisms(results);
            }
            return results.Count;
        }

        /// <summary>
        /// The same answer from the bucket grid, by one Burst pass (<see cref="BucketCapsuleScanJob"/>), appended to
        /// <paramref name="results"/> in the managed bucket walk's order.
        /// </summary>
        int BucketCapsuleScan(int3 min, int3 max, float3 a, float3 ab, float abLenSq, float radiusSq, List<Prism> results)
        {
            using (s_bucketScan.Auto())
            {
                _scanHits.Clear();
                new BucketCapsuleScanJob
                {
                    Spatial = _spatial,
                    Buckets = _buckets,
                    Min = min,
                    Max = max,
                    A = a,
                    AB = ab,
                    AbLenSq = abLenSq,
                    RadiusSq = radiusSq,
                    Hits = _scanHits,
                }.Run();
                AppendHitPrisms(results);
            }
            return results.Count;
        }

        void AppendHitPrisms(List<Prism> results)
        {
            for (int k = 0; k < _scanHits.Length; k++)
            {
                var prism = _prisms[_scanHits[k]];
                if (prism) results.Add(prism);
            }
        }

        #endregion

        #region Reservations

        private static Vector3Int ReservationKey(Vector3 position) => new(
            Mathf.FloorToInt(position.x / ReservationQuantum),
            Mathf.FloorToInt(position.y / ReservationQuantum),
            Mathf.FloorToInt(position.z / ReservationQuantum));

        /// <summary>
        /// Atomically checks that nothing occupies <paramref name="position"/>
        /// (no live prism, no unexpired reservation within
        /// <paramref name="clearRadius"/>) and claims it. Call at the grow
        /// DECISION, before Instantiate - the claim is what closes the
        /// spawn-vs-spawn race that collider-based checks can't see. The claim is
        /// consumed when the spawned prism registers at (or near) the reserved
        /// position, or lapses after <see cref="ReservationTtlSeconds"/>.
        /// </summary>
        public bool TryReserve(Vector3 position, float clearRadius)
        {
            PruneExpiredReservations();
            if (IsAnyPrismWithin(position, clearRadius)) return false;
            if (HasActiveReservationWithin(position, clearRadius)) return false;
            _reservations[ReservationKey(position)] = new Reservation
            {
                Position = position,
                Expires = Time.time + ReservationTtlSeconds
            };
            return true;
        }

        /// <summary>Read-only occupancy probe: live prism or active reservation in range.</summary>
        public bool IsPositionOccupied(Vector3 position, float clearRadius) =>
            IsAnyPrismWithin(position, clearRadius) ||
            HasActiveReservationWithin(position, clearRadius);

        /// <summary>Explicitly cancels a claim made by <see cref="TryReserve"/>.</summary>
        public void ReleaseReservation(Vector3 position) =>
            _reservations.Remove(ReservationKey(position));

        private bool HasActiveReservationWithin(Vector3 position, float clearRadius)
        {
            if (_reservations.Count == 0) return false;
            float radiusSq = clearRadius * clearRadius;
            float now = Time.time;
            Vector3Int min = ReservationKey(position - Vector3.one * clearRadius);
            Vector3Int max = ReservationKey(position + Vector3.one * clearRadius);
            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_reservations.TryGetValue(new Vector3Int(x, y, z), out var r)) continue;
                if (r.Expires <= now) continue; // lapsed - prune pass will collect it
                if ((r.Position - position).sqrMagnitude <= radiusSq) return true;
            }
            return false;
        }

        /// <summary>
        /// Called by <see cref="Register"/>: the spawned prism has materialized, so
        /// the claim that protected its site is fulfilled. Matched by proximity, not
        /// exact key - re-parenting under a spindle round-trips the position through
        /// parent matrices, so the registered position can drift a few millimetres
        /// (and across a quantization boundary) from the reserved one.
        /// </summary>
        private void ConsumeReservationNear(Vector3 position)
        {
            if (_reservations.Count == 0) return;
            const float confirmRadiusSq = 2f * 2f;
            _scratchKeys.Clear();
            foreach (var kvp in _reservations)
            {
                if ((kvp.Value.Position - position).sqrMagnitude <= confirmRadiusSq)
                    _scratchKeys.Add(kvp.Key);
            }
            foreach (var key in _scratchKeys)
                _reservations.Remove(key);
        }

        /// <summary>Lazy TTL sweep, amortized to at most one pass per second.</summary>
        private void PruneExpiredReservations()
        {
            if (_reservations.Count == 0 || Time.time < _nextReservationPrune) return;
            _nextReservationPrune = Time.time + 1f;
            float now = Time.time;
            _scratchKeys.Clear();
            foreach (var kvp in _reservations)
            {
                if (kvp.Value.Expires <= now)
                    _scratchKeys.Add(kvp.Key);
            }
            foreach (var key in _scratchKeys)
                _reservations.Remove(key);
        }

        #endregion

        #region Cell density view

        /// <summary>The cell a registered slot is bound to (its volume membership), or null. Quiet on a bad slot.</summary>
        public Cell BoundCell(int index) =>
            _cells != null && index >= 0 && index < _cells.Length ? _cells[index] : null;

        /// <summary>
        /// Files the prism into the per-domain density grids of the cell that
        /// spatially contains it - the COARSE view of this same registration
        /// lifecycle (fauna anti-domain targeting reads the grids; the cell phase
        /// system reads LiveBlockCount). Before Phase 3 these call sites lived in
        /// Prism beside every index call; folding them in here means the fine
        /// (occupancy/AOE) and coarse (density) views are fed by one stream and
        /// cannot diverge.
        ///
        /// Fauna bodies (LightFauna / Boid HealthPrisms) bind as VOLUME-ONLY mass:
        /// "volume is the spine" says ALL prisms feed the cell's volume accounting
        /// (Cell.LiveVolume - phase, dominant domain, HUD), so they enter the
        /// volume membership - but they must NOT enter the targeting grids or
        /// prism counts, otherwise a forager swarm reads as its own "mass
        /// concentration" and seeks itself instead of the trail/flora buildup
        /// (and herbivores would be seeded against inedible "prey"). Only
        /// HealthPrisms can be fauna bodies, so the GetComponentInParent walk is
        /// gated to that subtype to keep ordinary trail-prism registrations cheap.
        /// (They stay in the AOE and occupancy views - they are damageable,
        /// space-occupying mass.)
        ///
        /// Coexists with the flora ownership stream: HealthBlockTracker also
        /// AddBlocks flora health prisms into the LifeForm's host cell.
        /// Cell.AddBlock no-ops on already-tracked prisms and RemoveBlock
        /// tolerates double removal, so the two contributors stay consistent.
        /// </summary>
        private void BindCell(int index, Prism prism, Vector3 position)
        {
            bool environmentMass = ComputeEnvironmentMass(prism);
            var cell = Cell.FindCellContaining(position);
            _cells[index] = cell;
            // Pass the slot index explicitly: during Register the caller hasn't
            // stored the returned id on prism.SpatialIndexId yet, so Cell.AddBlock
            // could not resolve it from the prism.
            if (cell) cell.AddBlock(prism, environmentMass, index);
        }

        /// <summary>
        /// Environment-mass classification for the cell density view. Two prism kinds bind
        /// VOLUME-ONLY - they feed the cell's volume accounting ("volume is the spine": ALL
        /// prisms count) but stay out of the targeting grids, per-domain counts, control and
        /// prey signals:
        ///   - FAUNA BODIES (see the BindCell remarks): a forager swarm must not read as its
        ///     own mass concentration, nor seed herbivores against inedible "prey".
        ///   - SUPER-SHIELDED structure (e.g. the Astro League edge lining): fully invulnerable
        ///     mass no force can consume. The same "never lead fauna to mass they cannot eat"
        ///     rule applies, and permanent neutral structure must not sway DominantDomain or
        ///     the prey-volume signal.
        /// Super-shield state is applied AFTER spawn (post-bloom), so UpdateShieldState re-files
        /// the classification on every engage/disengage - the Register-time read alone would be
        /// stale.
        /// </summary>
        static bool ComputeEnvironmentMass(Prism prism)
        {
            if (prism is HealthPrism bodyPrism && bodyPrism.ResolveOwnerFauna() != null) return false;
            if (prism && prism.prismProperties != null && prism.prismProperties.IsSuperShielded) return false;
            return true;
        }

        /// <summary>
        /// Re-file a prism with its bound cell after a state change that alters its
        /// environment-mass classification (super-shield engage/disengage). RemoveBlock +
        /// AddBlock are idempotent/tolerant by design, so this is safe for any state.
        /// </summary>
        private void RefileCellClassification(int index)
        {
            var cell = _cells[index];
            var prism = _prisms[index];
            if (!cell || prism == null) return;
            cell.RemoveBlock(prism, index);
            cell.AddBlock(prism, ComputeEnvironmentMass(prism), index);
        }

        /// <summary>
        /// Removes the prism from its bound cell's density grids. Idempotent -
        /// the destroyed→unregistered path calls this twice. The prism ref is
        /// passed (not read from _prisms) so Unregister can unbind before it
        /// frees the slot; Cell.RemoveBlock handles destroyed-but-non-null refs
        /// by design, so no Unity-aliveness gate here.
        /// </summary>
        private void UnbindCell(int index, Prism prism)
        {
            var cell = _cells[index];
            _cells[index] = null;
            if (cell) cell.RemoveBlock(prism, index);
        }

        // Collider-LOD classification scratch (persistent, reused per sweep).
        NativeArray<float3> _lodCenters;
        NativeList<int> _lodBecameNear;
        NativeList<int> _lodBecameFar;

        // Query scratch (LinearCapsuleScanJob's and BucketCapsuleScanJob's output, persistent, reused per query).
        NativeList<int> _scanHits;

        /// <summary>
        /// Collider-LOD classification view: one Burst pass over the packed hot
        /// array that maintains a per-slot near-any-focus bit
        /// (<see cref="PrismFlags.LodNear"/>) and emits only the prisms whose
        /// near/far state CHANGED since the last pass - or the full classification
        /// when <paramref name="reconcile"/> is true (first sweep / LOD re-enable).
        /// <paramref name="enterRadius"/>/<paramref name="exitRadius"/> form the
        /// hysteresis band: far→near inside enter, near→far outside exit, prior
        /// state preserved in the annulus (kills boundary flapping around moving
        /// foci - the transition count is what the managed apply pays for).
        /// Replaces the managed 8000-entries-per-frame sliced scan, whose per-entry
        /// interop cost made every sweep O(population) on the main thread
        /// (5.5 ms slice frames at 25k prisms); the Burst scan is ~0.1-0.3 ms for
        /// the same population and the managed cost becomes O(transitions).
        /// Runs synchronously (Run - Bursted on the main thread), same as every
        /// other query in this index, so there are no job/mutation races.
        /// The LodNear bit lives in the slot flags and is reset naturally when a
        /// slot is re-registered (Register writes fresh flags), so slot reuse can
        /// at worst cost one idempotent extra transition on the next sweep.
        /// </summary>
        public void RunLodClassification(List<Vector3> centers, float enterRadius, float exitRadius, bool reconcile,
            List<Prism> becameNear, List<Prism> becameFar)
        {
            becameNear.Clear();
            becameFar.Clear();
            if (!_spatial.IsCreated || _highWaterMark == 0 || centers == null || centers.Count == 0) return;

            if (!_lodCenters.IsCreated || _lodCenters.Length < centers.Count)
            {
                if (_lodCenters.IsCreated) _lodCenters.Dispose();
                _lodCenters = new NativeArray<float3>(Mathf.NextPowerOfTwo(centers.Count), Allocator.Persistent);
            }
            for (int cI = 0; cI < centers.Count; cI++)
                _lodCenters[cI] = (float3)centers[cI];

            _lodBecameNear.Clear();
            _lodBecameFar.Clear();
            if (_lodBecameNear.Capacity < _highWaterMark) _lodBecameNear.Capacity = _highWaterMark;
            if (_lodBecameFar.Capacity < _highWaterMark) _lodBecameFar.Capacity = _highWaterMark;

            float farRadius = Mathf.Max(enterRadius, exitRadius);
            new LodClassifyJob
            {
                Prisms = _spatial,
                Centers = _lodCenters,
                EntryCount = _highWaterMark,
                CenterCount = centers.Count,
                NearRadiusSq = enterRadius * enterRadius,
                FarRadiusSq = farRadius * farRadius,
                Reconcile = reconcile,
                BecameNear = _lodBecameNear,
                BecameFar = _lodBecameFar,
            }.Run();

            // Resolve indices to managed refs - O(transitions), the only managed cost.
            for (int i = 0; i < _lodBecameNear.Length; i++)
            {
                var prism = _prisms[_lodBecameNear[i]];
                if (prism) becameNear.Add(prism);
            }
            for (int i = 0; i < _lodBecameFar.Length; i++)
            {
                var prism = _prisms[_lodBecameFar[i]];
                if (prism) becameFar.Add(prism);
            }
        }

        /// <summary>
        /// Copies every LIVE prism (active, not destroyed) into
        /// <paramref name="results"/> (cleared first); returns the count. One linear
        /// pass over the managed refs - the iteration view for whole-population
        /// passes (proximity collider-LOD, telemetry). Allocation-free with a
        /// pre-sized caller list; main-thread only.
        /// </summary>
        public int CopyLivePrisms(List<Prism> results)
        {
            results.Clear();
            if (!_spatial.IsCreated) return 0;
            for (int i = 0; i < _highWaterMark; i++)
            {
                if ((_spatial[i].Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                var prism = _prisms[i];
                if (prism) results.Add(prism);
            }
            return results.Count;
        }

        /// <summary>
        /// Re-files a tracked prism whose domain changed (steal / ChangeTeam) in
        /// its bound cell's per-domain grids. Caller:
        /// Prism.HandleTeamChangedForCell only. Does NOT itself touch the AOE
        /// cold data - the caller pairs this with UpdateDomain so the damage
        /// view's friend/foe domain stays live on steals (the Charge-5 "spare
        /// own domain" unlock depends on it; see Docs/SPATIAL_INDEX.md).
        /// </summary>
        public void ForwardDomainChangeToCell(int index)
        {
            if (index < 0 || index >= _highWaterMark) return;
            var prism = _prisms[index];

            // Keep the summation view's LIVE domain fresh for every registered
            // prism - volume-only mass (fauna bodies) and unbound mass never
            // re-file through NotifyBlockDomainChanged below, but their volume
            // must still re-attribute on a team change ("steals re-attribute
            // next pass", same as the old live prism.Domain read).
            if (prism && _cellData.IsCreated)
            {
                var cd = _cellData[index];
                cd.DomainSlot = DomainToSlot(prism.Domain);
                _cellData[index] = cd;
            }

            var cell = _cells[index];
            if (cell && prism) cell.NotifyBlockDomainChanged(prism);
        }

        /// <summary>
        /// Re-files a tracked prism whose SHIELD state changed in its bound cell's
        /// targeting grids - shielded mass is not food (Docs/ECOSYSTEM.md §16.2) and so
        /// must not be a fauna steering target either (see Cell.AddBlock). Caller:
        /// PrismStateManager.SyncAOERegistryShieldState only, which is the single funnel
        /// every shield transition already passes through - it pairs this with
        /// UpdateShieldState so the analytic shell view and the cell grids move together.
        /// </summary>
        public void ForwardShieldChangeToCell(int index)
        {
            if (index < 0 || index >= _highWaterMark) return;

            var prism = _prisms[index];
            var cell = _cells[index];
            if (cell && prism) cell.NotifyBlockShieldStateChanged(prism);
        }

        // ------------------------------------------------------------------
        //  Cell-volume summation view (CellVolumeSumJob)
        //  Binding is written ONLY by Cell.AddBlock/RemoveBlock (both membership
        //  streams - Register→BindCell and the flora HealthBlockTracker - funnel
        //  through them), so the packed view mirrors the cell's membership
        //  bookkeeping by construction. Volume is pushed by
        //  Prism.RefreshVolumeCache (O(growing)/frame); domain by
        //  ForwardDomainChangeToCell above.
        // ------------------------------------------------------------------

        static byte DomainToSlot(Domains domain) => domain switch
        {
            Domains.Jade => 0,
            Domains.Ruby => 1,
            Domains.Gold => 2,
            _ => 3, // Blue - the "no team" sentinel bucket
        };

        /// <summary>
        /// Binds slot <paramref name="index"/> to <paramref name="cellId"/> in the
        /// summation view. Caller: Cell.AddBlock only (single writer).
        /// <paramref name="environmentMass"/> mirrors the cell's trackedBlocks
        /// membership; <paramref name="domain"/> is the prism's live domain.
        /// </summary>
        public void SetCellBinding(int index, short cellId, bool environmentMass, Domains domain)
        {
            if (!_cellData.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var cd = _cellData[index];
            cd.CellId = cellId;
            cd.EnvMass = environmentMass ? EnvMassFull
                : IsClaimingSuperShield(_prisms[index], domain) ? EnvMassClaimOnly : (byte)0;
            cd.DomainSlot = DomainToSlot(domain);
            _cellData[index] = cd;
        }

        /// <summary><see cref="PrismCellData.EnvMass"/>: environment mass (targeting, prey, control).</summary>
        public const byte EnvMassFull = 1;

        /// <summary>
        /// <see cref="PrismCellData.EnvMass"/>: a TEAM's super-shielded prism. It stays volume-only everywhere but the
        /// nucleus claim (Garrett, 2026-12-09: super-shielded mass inside the nucleus counts toward control), so it still
        /// steers no creature and feeds no prey signal, and neutral super-shielded structure (an arena's lining, Blue)
        /// still claims nothing.
        /// </summary>
        public const byte EnvMassClaimOnly = 2;

        static bool IsClaimingSuperShield(Prism prism, Domains domain) =>
            domain != Domains.Blue && prism && prism.prismProperties is { IsSuperShielded: true }
            && !(prism is HealthPrism body && body.ResolveOwnerFauna() != null);

        /// <summary>
        /// Releases slot <paramref name="index"/> from <paramref name="cellId"/>'s
        /// summation view. No-op when the slot is bound to a different cell - with
        /// dual membership (flora host-cell stream vs spatial containment) the last
        /// binder owns the slot, and the other cell's RemoveBlock must not evict it.
        /// Caller: Cell.RemoveBlock only (single writer). Idempotent.
        /// </summary>
        public void ClearCellBinding(int index, short cellId)
        {
            if (!_cellData.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var cd = _cellData[index];
            if (cd.CellId != cellId) return;
            cd.CellId = -1;
            cd.EnvMass = 0;
            _cellData[index] = cd;
        }

        /// <summary>
        /// Drops every summation-view binding held by <paramref name="cellId"/> -
        /// the packed counterpart of Cell's bulk membership clears
        /// (Initialize / ResetCell), which reset the cell's bookkeeping without a
        /// per-prism RemoveBlock. O(highWaterMark), rare (scene init / replay reset).
        /// </summary>
        public void ClearAllCellBindings(short cellId)
        {
            if (!_cellData.IsCreated) return;
            for (int i = 0; i < _highWaterMark; i++)
            {
                var cd = _cellData[i];
                if (cd.CellId != cellId) continue;
                cd.CellId = -1;
                cd.EnvMass = 0;
                _cellData[i] = cd;
            }
        }

        /// <summary>
        /// Mirrors a prism's live cached volume into the summation view. Caller:
        /// Prism.RefreshVolumeCache - the same O(growing)/frame cadence that keeps
        /// CachedVolume itself fresh, so settled prisms cost nothing.
        /// </summary>
        public void UpdateCellVolume(int index, float volume)
        {
            if (!_cellData.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var cd = _cellData[index];
            cd.Volume = volume;
            _cellData[index] = cd;
        }

        /// <summary>
        /// One Burst pass summing every live prism bound to <paramref name="cellId"/>
        /// into <paramref name="results"/> (layout: the CellVolume* constants).
        /// Replaces Cell's managed per-prism recompute slice - see
        /// Docs/archive/PERFORMANCE_LOG_2026.md. Returns false (results untouched) when
        /// the index isn't allocated or the buffer is undersized; the caller keeps
        /// its previously published sums.
        /// </summary>
        public bool SumCellVolumes(short cellId, Vector3 centre, float nucleusRadiusSqr, float[] results)
        {
            if (!_spatial.IsCreated || !_cellData.IsCreated || !_cellVolumeScratch.IsCreated) return false;
            if (results == null || results.Length < CellVolumeResultCount) return false;

            new CellVolumeSumJob
            {
                Spatial = _spatial,
                CellData = _cellData,
                EntryCount = _highWaterMark,
                CellId = cellId,
                Centre = centre,
                NucleusRadiusSqr = nucleusRadiusSqr,
                Results = _cellVolumeScratch,
            }.Run();

            for (int i = 0; i < CellVolumeResultCount; i++)
                results[i] = _cellVolumeScratch[i];
            return true;
        }

        /// <summary>
        /// Async counterpart of <see cref="SumCellVolumes"/>: schedules the sum on
        /// a worker thread against a point-in-time snapshot of the packed arrays
        /// and returns immediately. Caller (Cell.EnsureVolumeFresh) completes the
        /// handle lazily on a later read and publishes then - readers keep the
        /// previously published sums meanwhile, the same tolerance the old sliced
        /// pass declared. Main-thread cost is the snapshot memcpy (shared by every
        /// cell that schedules in the same frame), so the pass stays cheap even
        /// when the job executes managed (editor with Burst disabled).
        /// <paramref name="results"/> must be a caller-owned persistent
        /// NativeArray the caller does not read until the handle completes.
        /// </summary>
        public bool TryScheduleCellVolumeSum(short cellId, Vector3 centre, float nucleusRadiusSqr,
            NativeArray<float> results, out JobHandle handle)
        {
            handle = default;
            if (!_spatial.IsCreated || !_cellData.IsCreated) return false;
            if (!results.IsCreated || results.Length < CellVolumeResultCount) return false;

            if (_sumSnapFrame != Time.frameCount)
            {
                using (s_volumeSnapshotMarker.Auto())
                {
                    // Prior readers reference the buffers being overwritten; they
                    // were scheduled ≥ one 0.25s window ago, so this is a no-op wait.
                    _sumSnapReaders.Complete();
                    _sumSnapReaders = default;

                    if (!_sumSnapSpatial.IsCreated || _sumSnapSpatial.Length < _highWaterMark)
                    {
                        if (_sumSnapSpatial.IsCreated) _sumSnapSpatial.Dispose();
                        if (_sumSnapCellData.IsCreated) _sumSnapCellData.Dispose();
                        int size = Mathf.NextPowerOfTwo(Mathf.Max(INITIAL_CAPACITY, _highWaterMark));
                        _sumSnapSpatial = new NativeArray<PrismSpatialData>(size, Allocator.Persistent);
                        _sumSnapCellData = new NativeArray<PrismCellData>(size, Allocator.Persistent);
                    }

                    if (_highWaterMark > 0)
                    {
                        NativeArray<PrismSpatialData>.Copy(_spatial, _sumSnapSpatial, _highWaterMark);
                        NativeArray<PrismCellData>.Copy(_cellData, _sumSnapCellData, _highWaterMark);
                    }
                    _sumSnapCount = _highWaterMark;
                    _sumSnapFrame = Time.frameCount;
                }
            }

            handle = new CellVolumeSumJob
            {
                Spatial = _sumSnapSpatial,
                CellData = _sumSnapCellData,
                EntryCount = _sumSnapCount,
                CellId = cellId,
                Centre = centre,
                NucleusRadiusSqr = nucleusRadiusSqr,
                Results = results,
            }.Schedule();
            // Read-read concurrency across cells is fine; the combined handle only
            // gates the NEXT snapshot overwrite (and teardown).
            _sumSnapReaders = JobHandle.CombineDependencies(_sumSnapReaders, handle);
            return true;
        }

        #endregion

        #region Registration

        /// <summary>
        /// Who is watching prism lives - the match replay's world recorder (<c>TheaterWorldRecorder</c>,
        /// <c>Docs/REPLAYS.md</c>), or nobody. Every real prism's birth (<see cref="Register"/>), death
        /// (<see cref="MarkDestroyed"/>, <see cref="Unregister"/>), restoration and movement passes
        /// through this index, so one observer here records the whole prism world without a hook in
        /// <see cref="Prism"/>. Null costs one comparison per call.
        /// </summary>
        public static IPrismLifeObserver LifeObserver;

        /// <summary>Hand every live real prism to <paramref name="observer"/> as a birth - the world as it stands now.</summary>
        public void VisitLive(IPrismLifeObserver observer)
        {
            if (observer == null || !_spatial.IsCreated) return;
            for (int i = 0; i < _highWaterMark; i++)
            {
                var flags = _spatial[i].Flags;
                if ((flags & PrismFlags.IsActive) == 0 || (flags & PrismFlags.Destroyed) != 0) continue;
                var prism = _prisms[i];
                if (prism != null) observer.OnPrismBorn(i, prism);
                else if (_virtualOwners[i] != null) VisitVirtual(observer, i);
            }
        }

        void VisitVirtual(IPrismLifeObserver observer, int index) =>
            observer.OnVirtualBorn(index, _spatial[index].Position, (Domains)_damage[index].Domain, _virtualRadius[index],
                                   (_spatial[index].Flags & (PrismFlags.IsShielded | PrismFlags.IsSuperShielded)) != 0);

        /// <summary>
        /// Registers a prism for batch AOE processing, growth occupancy, and the
        /// containing cell's density grids. Returns the registry index which
        /// should be stored on the Prism for O(1) updates and unregistration.
        /// </summary>
        public int Register(Prism prism)
        {
            if (!_spatial.IsCreated) return -1;
            int index;
            if (_freeList.Count > 0)
            {
                index = _freeList.Pop();
            }
            else
            {
                index = _highWaterMark++;
                EnsureCapacity(index);
            }

            _prisms[index] = prism;
            ClearVirtualRecord(index);
            unchecked { _slotGeneration[index]++; }
            // Never let a live slot carry the "no check" sentinel (only reachable
            // after a full 2^32 wrap on one slot, but the guard is one comparison).
            if (_slotGeneration[index] == AnyGeneration) _slotGeneration[index] = 1;

            // Build flags byte
            byte flags = PrismFlags.IsActive;
            if (prism.prismProperties is { IsShielded: true }) flags |= PrismFlags.IsShielded;
            if (prism.prismProperties is { IsSuperShielded: true }) flags |= PrismFlags.IsSuperShielded;

            float3 position = (float3)(Vector3)prism.transform.position;
            _spatial[index] = new PrismSpatialData
            {
                Position = position,
                Flags = flags
            };

            _damage[index] = new PrismDamageData
            {
                Volume = Mathf.Max(prism.prismProperties?.volume ?? 1f, 1f),
                Domain = (int)prism.Domain
            };

            // Summation view: seed with the live volume cache (CreateBlock refreshes
            // it just before registering; grows are pushed via UpdateCellVolume).
            // CellId stays unbound until BindCell → Cell.AddBlock claims the slot.
            _cellData[index] = new PrismCellData
            {
                Volume = prism.CachedVolume,
                CellId = -1,
                DomainSlot = DomainToSlot(prism.Domain),
                EnvMass = 0,
            };

            AddToBucket(index, position);
            LiveCount++;
            // The prism this reservation protected has materialized - fulfil it.
            ConsumeReservationNear(prism.transform.position);
            // Coarse view: file into the containing cell's density grids.
            BindCell(index, prism, (Vector3)position);

            // Shell view: prisms whose shield engaged before registration (authored
            // IsShielded, SegmentSpawner track super-shielding, spawn-window engages)
            // publish their shell here — the flags above are the source of truth.
            RefreshShellData(index);

            LifeObserver?.OnPrismBorn(index, prism);
            return index;
        }

        public void Unregister(int index)
        {
            if (!_spatial.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var s = _spatial[index];
            // Already freed (e.g. OnDisable then ResetState both fire) - don't
            // double-push the slot onto the free list.
            if (s.Flags == 0 && _prisms[index] == null) return;
            LifeObserver?.OnPrismGone(index);
            // Live entries hold a bucket slot; destroyed ones were already removed.
            if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue)
            {
                RemoveFromBucket(index, s.Position);
                LiveCount--;
            }
            // Coarse view: leave the cell grids (no-op if MarkDestroyed already did).
            UnbindCell(index, _prisms[index]);
            // Summation view hygiene: a freed slot must not keep contributing to a
            // cell's sums through the free-list window (Register re-seeds on reuse).
            if (_cellData.IsCreated)
            {
                var cd = _cellData[index];
                cd.CellId = -1;
                cd.EnvMass = 0;
                _cellData[index] = cd;
            }
            s.Flags = 0; // clear all flags including IsActive
            _spatial[index] = s;
            _prisms[index] = null;
            ClearVirtualRecord(index);
            // Shell view hygiene: a freed slot must not present a shell through the
            // free-list window (slot reuse would alias a stale shell onto a new prism).
            if (_shell.IsCreated) _shell[index] = default;
            _freeList.Push(index);
        }

        public void MarkDestroyed(int index)
        {
            if (!_spatial.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var s = _spatial[index];
            if ((s.Flags & PrismFlags.Destroyed) != 0) return; // already destroyed
            LifeObserver?.OnPrismGone(index);
            // Destroyed mass no longer occupies space - growth may fill the site.
            if ((s.Flags & PrismFlags.IsActive) != 0)
            {
                RemoveFromBucket(index, s.Position);
                LiveCount--;
            }
            s.Flags |= PrismFlags.Destroyed;
            _spatial[index] = s;
            // Coarse view: destroyed mass must stop attracting fauna, and the
            // cell's LiveBlockCount must fall so the phase system can descend
            // (the consumption half of the oscillation).
            UnbindCell(index, _prisms[index]);
        }

        /// <summary>
        /// Re-activates a destroyed entry (trail restore mechanics). Refreshes the
        /// stored position and re-enters the occupancy bucket - restored mass
        /// blocks growth and takes AOE damage again. (Before the spatial-index
        /// unification, Restore never told the registry anything, so restored
        /// prisms stayed permanently invisible to batch AOE.)
        /// </summary>
        public void MarkRestored(int index)
        {
            if (!_spatial.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var s = _spatial[index];
            if ((s.Flags & PrismFlags.Destroyed) == 0) return; // not destroyed
            var prism = _prisms[index];
            if (prism != null)
                s.Position = (float3)(Vector3)prism.transform.position;
            s.Flags &= unchecked((byte)~PrismFlags.Destroyed);
            _spatial[index] = s;
            if ((s.Flags & PrismFlags.IsActive) != 0)
            {
                AddToBucket(index, s.Position);
                LiveCount++;
            }
            // Coarse view: restored mass re-enters the cell's density grids
            // (re-resolved at the restored position, like the old
            // Prism.RegisterWithCell call this replaces).
            if (prism) BindCell(index, prism, (Vector3)s.Position);
            // Shell view: a restored prism that is still shielded re-captures its
            // shell at the restored pose (stale data from before destruction).
            RefreshShellData(index);
            // A virtual entry has no Prism: the observer brings back the pose it last recorded.
            LifeObserver?.OnPrismRestored(index, prism ? prism : null);
        }

        /// <summary>
        /// Keeps the index honest for the few prisms that move after registration
        /// (gyroid bonding steers existing blocks into bond sites). Cheap when the
        /// bucket key is unchanged; rebuckets otherwise.
        /// </summary>
        public void UpdatePosition(int index, Vector3 position)
        {
            if (!_spatial.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var s = _spatial[index];
            float3 newPosition = position;
            WriteStamp++;
            if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue)
            {
                int3 oldKey = BucketKey(s.Position);
                int3 newKey = BucketKey(newPosition);
                if (!oldKey.Equals(newKey))
                {
                    RemoveFromBucket(index, s.Position);
                    AddToBucket(index, newPosition);
                }
            }
            s.Position = newPosition;
            _spatial[index] = s;
            LifeObserver?.OnPrismMoved(index, position);
        }

        public void UpdateShieldState(int index, bool shielded, bool superShielded)
        {
            if (!_spatial.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var s = _spatial[index];
            bool wasSuperShielded = (s.Flags & PrismFlags.IsSuperShielded) != 0;
            // Clear shield bits, then set
            s.Flags = (byte)(s.Flags & ~(PrismFlags.IsShielded | PrismFlags.IsSuperShielded));
            if (shielded) s.Flags |= PrismFlags.IsShielded;
            if (superShielded) s.Flags |= PrismFlags.IsSuperShielded;
            _spatial[index] = s;

            // Shell view: engage publishes the world shell pose; disengage clears it.
            RefreshShellData(index);

            // A super-shield transition flips the prism between environment mass and volume-only
            // structure (see ComputeEnvironmentMass) - re-file it with its bound cell so the
            // targeting grids, per-domain counts and control reads stay truthful.
            if (wasSuperShielded != superShielded)
                RefileCellClassification(index);
        }

        /// <summary>
        /// Re-files a prism whose OWNERSHIP changed. The one caller today is
        /// <see cref="HealthPrism.LeaveAsSkeleton"/>: a fauna body prism left behind as a
        /// dead creature's skeleton stops being body tissue, so it must graduate from
        /// volume-only mass to full environment mass (targeting grids, per-domain counts,
        /// prey) - otherwise the food web can neither see nor eat what the creature left.
        /// Same shape and same tolerance as the super-shield re-file in
        /// <see cref="UpdateShieldState"/>.
        /// </summary>
        public void NotifyOwnershipChanged(int index)
        {
            if (index < 0 || index >= _highWaterMark) return;
            RefileCellClassification(index);
        }

        /// <summary>
        /// Re-binds a prism whose POSITION has carried it into a different cell (or out of every
        /// cell). <see cref="UpdatePosition"/> deliberately re-buckets only the fine spatial view -
        /// a prism's CELL binding (volume books, targeting grids, per-domain counts) is filed once
        /// at Register time, because nothing that moved ever crossed a cell before the Ark. A
        /// travelling structure calls this on a coarse cadence so the cell it is actually IN is
        /// the cell whose food web can see it: unbind from the bound cell, re-resolve by the
        /// index's CURRENT stored position (kept fresh by the mover's UpdatePosition calls), and
        /// re-file. Between cells the prism binds to nothing - it still occupies space and takes
        /// AOE damage, it is just not any cell's mass. Cell.AddBlock/RemoveBlock are
        /// idempotent/tolerant, so calling this when nothing changed re-files in place (which
        /// also refreshes the prism's stale density-grid bucket - the same reason a slow mover
        /// wants a cadence rather than a crossing test).
        /// </summary>
        public void NotifyCellChanged(int index)
        {
            if (index < 0 || index >= _highWaterMark) return;
            if (!_spatial.IsCreated) return;
            var prism = _prisms[index];
            if (prism == null) return;
            UnbindCell(index, prism);
            BindCell(index, prism, _spatial[index].Position);
        }

        public void UpdateDomain(int index, int domain)
        {
            if (!_damage.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var d = _damage[index];
            d.Domain = domain;
            _damage[index] = d;
        }

        /// <summary>
        /// Updates the cached volume after a prism finishes growing.
        /// </summary>
        public void UpdateVolume(int index, float volume)
        {
            if (!_damage.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            var d = _damage[index];
            d.Volume = volume;
            _damage[index] = d;
        }

        /// <summary>
        /// Re-captures a shielded slot's world shell pose from its transform —
        /// called on growth steps (RefreshVolumeCache) and mover updates
        /// (NotifyPositionChanged). O(1) no-op for the unshielded majority: one
        /// cold-array byte read decides.
        /// </summary>
        public void UpdateShellTransform(int index)
        {
            if (!_shell.IsCreated) return;
            if (index < 0 || index >= _highWaterMark) return;
            // While the extension is live an unshielded slot legitimately holds a Box
            // shell, so "Kind == None" can no longer stand in for "nothing to refresh".
            if (_shell[index].Kind == ShellKind.None && !PrismShellContactManager.ExtendToUnshieldedPrisms) return;
            RefreshShellData(index);
        }

        /// <summary>
        /// (Re)derives the shell view entry for a slot from its shield flags and its
        /// prism's live transform. Unshielded / dead / geometry-less slots clear to
        /// Kind = None, which the query job skips.
        /// </summary>
        private void RefreshShellData(int index)
        {
            if (!_shell.IsCreated) return;

            var s = _spatial[index];
            byte kind = ShellKind.None;
            if ((s.Flags & PrismFlags.IsSuperShielded) != 0) kind = ShellKind.Stella;
            else if ((s.Flags & PrismFlags.IsShielded) != 0) kind = ShellKind.Octahedron;
            else if (PrismShellContactManager.ExtendToUnshieldedPrisms) kind = ShellKind.Box;

            var prism = _prisms[index];
            // Written out rather than folded into a ternary: an `out` behind a
            // short-circuited && is exactly the shape C#'s definite-assignment analysis
            // refuses, and that is an editor-only error no out-of-editor gate can see.
            Vector3 centerLocal = Vector3.zero, semiAxesLocal = Vector3.zero;
            bool haveGeometry = false;
            if (kind != ShellKind.None && prism != null)
            {
                haveGeometry = kind == ShellKind.Box
                    ? prism.TryGetBoxGeometry(out centerLocal, out semiAxesLocal)
                    : prism.TryGetShellGeometry(out centerLocal, out semiAxesLocal);
            }
            if (!haveGeometry)
            {
                _shell[index] = default;
                return;
            }

            Transform t = prism.transform;
            Vector3 lossy = t.lossyScale;
            float3 semi = new float3(
                Mathf.Abs(semiAxesLocal.x * lossy.x),
                Mathf.Abs(semiAxesLocal.y * lossy.y),
                Mathf.Abs(semiAxesLocal.z * lossy.z));
            // Octahedron vertices sit at ±semi along each axis; stella spike tips at
            // the scaled cube corners (±sx, ±sy, ±sz).
            float bound = kind == ShellKind.Octahedron ? math.cmax(semi) : math.length(semi);

            _shell[index] = new PrismShellData
            {
                Rotation = t.rotation,
                // A gliding prism's shell rides with its picture, for the vessels this view serves; its
                // position in the index stays at the destination (Prism.ContactGlide.cs).
                Center = t.TransformPoint(centerLocal) + prism.ContactGlideOffset,
                SemiAxes = semi,
                BoundRadius = bound,
                Kind = kind,
            };
        }

        /// <summary>
        /// Managed back-reference for a query-result slot (the same parallel-array
        /// resolve <see cref="ResolveExplosionHits"/> uses). Callers must treat the
        /// reference as same-frame only — never cache a registry index across frames,
        /// because the free list recycles slots and the index will silently alias
        /// onto a different prism.
        ///
        /// The one sanctioned exception is the explosion backlog
        /// (<see cref="PendingExplosionHit"/>), which holds indices across frames
        /// ONLY because it also captures the <see cref="Prism"/> and drops any entry
        /// whose slot no longer holds it. Anything else that needs to outlive the
        /// frame must carry the same identity guard.
        /// </summary>
        internal Prism GetRegisteredPrism(int index)
        {
            if (index < 0 || index >= _highWaterMark) return null;
            return _prisms[index];
        }

        /// <summary>
        /// Rebuilds every slot's shell entry. Called when
        /// <see cref="PrismShellContactManager.ExtendToUnshieldedPrisms"/> is toggled:
        /// the shell view is maintained incrementally (register / shield change /
        /// growth / move), so a policy change that alters which slots HAVE a shell has
        /// no incremental event to ride and must sweep.
        /// </summary>
        public void RebuildAllShells()
        {
            if (!_shell.IsCreated) return;
            for (int i = 0; i < _highWaterMark; i++) RefreshShellData(i);
        }

        /// <summary>Live shell-view census (diagnostics): how many slots present each kind.</summary>
        public void CountShells(out int box, out int octa, out int stella)
        {
            box = octa = stella = 0;
            if (!_shell.IsCreated) return;
            for (int i = 0; i < _highWaterMark; i++)
            {
                switch (_shell[i].Kind)
                {
                    case ShellKind.Box: box++; break;
                    case ShellKind.Octahedron: octa++; break;
                    case ShellKind.Stella: stella++; break;
                }
            }
        }

        /// <summary>
        /// Does this slot currently present a shell to probes? The authority for
        /// <see cref="PrismShellContactManager.ShellOwnsContact"/> under extended
        /// coverage: a prism the tier claims but has no shell for would be suppressed
        /// out of the trigger path AND invisible to the query — an uninteractable
        /// prism, which is the one failure this mode must not be able to produce.
        /// </summary>
        public bool HasShell(int index)
        {
            if (!_shell.IsCreated || index < 0 || index >= _highWaterMark) return false;
            return _shell[index].Kind != ShellKind.None;
        }

        /// <summary>
        /// Shell-contact query: one synchronous Burst pass over the hot array that
        /// tests every shield-flagged slot's analytic shell against the probe set
        /// and appends overlaps to <paramref name="hits"/>. Same
        /// Schedule-then-Complete discipline as ProcessExplosionFrame — the caller
        /// dispatches from the results afterwards, never during the scan.
        /// </summary>
        public void CollectShellContacts(NativeArray<ShellProbe> probes, int probeCount, NativeList<ShellContactHit> hits)
        {
            hits.Clear();
            if (!_spatial.IsCreated || !_shell.IsCreated || _highWaterMark == 0 || probeCount <= 0)
                return;

            // AddNoResize throws on overflow; size for a dense worst case (a large
            // skimmer riding a fully super-shielded track lining).
            // AddNoResize THROWS on overflow, so the capacity is the crash surface, not a
            // perf knob. Extended coverage puts every prism a probe overlaps in the list
            // (a 30 u skimmer inside dense flora), so it is sized against the population
            // rather than the probe count there.
            int capacity = PrismShellContactManager.ExtendToUnshieldedPrisms
                ? math.min(262144, math.max(4096, _highWaterMark))
                : math.min(65536, math.max(1024, probeCount * 512));
            if (hits.Capacity < capacity)
                hits.Capacity = capacity;

            using (s_shellQuery.Auto())
            {
                var job = new ShellContactQueryJob
                {
                    Prisms = _spatial,
                    Shells = _shell,
                    Probes = probes,
                    ProbeCount = probeCount,
                    CoverUnshielded = (byte)(PrismShellContactManager.ExtendToUnshieldedPrisms ? 1 : 0),
                    Hits = hits.AsParallelWriter()
                };
                job.Schedule(_highWaterMark, JOB_BATCH_SIZE).Complete();
            }
        }

        #endregion

        #region Virtual entries

        /// <summary>
        /// Registers a data-driven prism that has no GameObject <see cref="Prism"/> yet.
        /// The entry is fully visible to every POSITION query (AOE jobs, occupancy,
        /// <see cref="IsAnyPrismWithin"/>, <see cref="QuerySphereIds"/>, LOD
        /// classification) and is resolved to a real prism through
        /// <paramref name="owner"/> only when something must apply gameplay to it
        /// (<see cref="ResolvePrism"/>, AOE damage). The managed <c>_prisms</c> slot is
        /// null, so the <see cref="List{Prism}"/> queries (QuerySphere / QuerySegment /
        /// QueryCone / CopyLivePrisms) skip it - sensing never forces a materialisation.
        ///
        /// Mass: the entry starts UNBOUND (CellId -1, no cell density-grid filing), so
        /// it contributes nothing to Cell volume until the owner opts in with
        /// <see cref="SetCellBinding"/> + <see cref="UpdateCellVolume"/>. Suspension
        /// (see <see cref="SetVirtualSuspended"/>) drops it out of the sums, which is
        /// what keeps a materialised member from counting twice.
        /// Returns the slot id (or -1 when the index is not allocated / owner is null).
        /// Release with <see cref="Unregister"/>.
        /// </summary>
        public int RegisterVirtual(IVirtualPrismOwner owner, int slot, float3 position, int domain,
            float volume = 1f, bool shielded = false, bool superShielded = false, float boundingRadius = 0f)
        {
            if (!_spatial.IsCreated || owner == null) return -1;
            int index;
            if (_freeList.Count > 0)
                index = _freeList.Pop();
            else
            {
                index = _highWaterMark++;
                EnsureCapacity(index);
            }

            _prisms[index] = null;
            _cells[index] = null;
            _virtualOwners[index] = owner;
            _virtualSlots[index] = slot;
            _virtualRadius[index] = math.max(boundingRadius, 0f);
            VirtualCount++;
            unchecked { _slotGeneration[index]++; }
            if (_slotGeneration[index] == AnyGeneration) _slotGeneration[index] = 1;

            byte flags = (byte)(PrismFlags.IsActive | PrismFlags.Virtual);
            if (shielded) flags |= PrismFlags.IsShielded;
            if (superShielded) flags |= PrismFlags.IsSuperShielded;
            _spatial[index] = new PrismSpatialData { Position = position, Flags = flags };
            _damage[index] = new PrismDamageData { Volume = math.max(volume, 1f), Domain = domain };
            _cellData[index] = new PrismCellData
            {
                Volume = volume,
                CellId = -1,
                DomainSlot = DomainToSlot((Domains)domain),
                EnvMass = 0,
            };
            // No Prism to derive a shell from: virtual entries never present a
            // shell to the shell-contact tier (contact is PhysX on the proxy).
            if (_shell.IsCreated) _shell[index] = default;

            AddToBucket(index, position);
            LiveCount++;
            if (LifeObserver != null) VisitVirtual(LifeObserver, index);
            return index;
        }

        /// <summary>True when <paramref name="index"/> is a registered virtual entry
        /// (suspended or not).</summary>
        public bool IsVirtual(int index) =>
            index >= 0 && index < _highWaterMark && _virtualOwners[index] != null;

        /// <summary>True when the slot is a virtual entry that is live (active, not
        /// suspended) - i.e. it is what queries currently see for that member.</summary>
        public bool IsLiveVirtual(int index) =>
            IsVirtual(index) &&
            (_spatial[index].Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue;

        /// <summary>The owner and the owner's slot key of a virtual entry.</summary>
        public bool TryGetVirtual(int index, out IVirtualPrismOwner owner, out int slot)
        {
            owner = null;
            slot = -1;
            if (!IsVirtual(index)) return false;
            owner = _virtualOwners[index];
            slot = _virtualSlots[index];
            return true;
        }

        /// <summary>
        /// Suspends (true) or resumes (false) a virtual entry. Suspended = the member
        /// currently has a materialised GameObject proxy registered in its own slot, so
        /// the virtual slot leaves every query view and the cell sums (it rides the
        /// Destroyed bit, exactly like <see cref="MarkDestroyed"/>, but keeps its owner
        /// record and slot id). Resuming re-files it at its stored position - push a
        /// fresh position first if the proxy moved. No-op for non-virtual slots.
        /// </summary>
        public void SetVirtualSuspended(int index, bool suspended)
        {
            if (!_spatial.IsCreated || !IsVirtual(index)) return;
            if (suspended) MarkDestroyed(index);
            else MarkRestored(index);
        }

        /// <summary>
        /// Main-thread bulk position push for virtual (or any) entries, e.g. after a
        /// swarm tick job publishes. Same bucket maintenance as <see cref="UpdatePosition"/>,
        /// without a managed call per member at the caller.
        /// </summary>
        public void UpdatePositionsBatch(NativeArray<int> indices, NativeArray<float3> positions, int count = -1)
        {
            if (!_spatial.IsCreated) return;
            int n = count < 0 ? math.min(indices.Length, positions.Length) : count;
            if (n <= 0) return;
            WriteStamp++;

            // Burst, inline (Docs/SWARM_FAUNA.md §19.4): an entry whose point did not move is skipped before anything is
            // touched, one that stayed in its 8 u bucket gets a field write, and only a bucket CROSSING (~10% of swarm
            // members per tick, R11b) pays a hash-map remove + add. The job never grows the map: it stops at the first
            // add that could exceed the capacity and the managed loop below finishes from there, growing as it goes
            // (AddToBucket's own rule), so the outcome is exactly the managed loop's.
            var result = new NativeArray<int>(2, Allocator.TempJob);
            new UpdatePositionsJob
            {
                Indices = indices,
                Positions = positions,
                Count = n,
                HighWaterMark = _highWaterMark,
                Spatial = _spatial,
                Buckets = _buckets,
                EntryCount = _bucketEntryCount,
                Capacity = _buckets.Capacity,
                Result = result,
            }.Run();
            int processed = result[0];
            _bucketEntryCount += result[1];
            result.Dispose();

            for (int i = processed; i < n; i++)
            {
                int index = indices[i];
                if (index < 0 || index >= _highWaterMark) continue;
                var s = _spatial[index];
                float3 p = positions[i];
                if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue)
                {
                    int3 oldKey = BucketKey(s.Position);
                    int3 newKey = BucketKey(p);
                    if (!oldKey.Equals(newKey))
                    {
                        RemoveFromBucket(index, s.Position);
                        AddToBucket(index, p);
                    }
                }
                s.Position = p;
                _spatial[index] = s;
            }

            var observer = LifeObserver;
            if (observer == null) return;
            for (int i = 0; i < n; i++)
            {
                int index = indices[i];
                if (index >= 0 && index < _highWaterMark) observer.OnPrismMoved(index, positions[i]);
            }
        }

        /// <summary><see cref="UpdatePositionsBatch"/>'s loop, Burst-compiled and run inline. Result[0] = entries processed
        /// (all of them unless an add could have grown the map), Result[1] = the net change in bucket entries.</summary>
        [BurstCompile]
        struct UpdatePositionsJob : IJob
        {
            [ReadOnly] public NativeArray<int> Indices;
            [ReadOnly] public NativeArray<float3> Positions;
            public int Count, HighWaterMark, EntryCount, Capacity;
            public NativeArray<PrismSpatialData> Spatial;
            public NativeParallelMultiHashMap<int3, int> Buckets;
            public NativeArray<int> Result;

            public void Execute()
            {
                int delta = 0, i = 0;
                for (; i < Count; i++)
                {
                    int index = Indices[i];
                    if (index < 0 || index >= HighWaterMark) continue;
                    var s = Spatial[index];
                    float3 p = Positions[i];
                    if (math.all(p == s.Position)) continue;   // did not move: nothing to write
                    if ((s.Flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue)
                    {
                        int3 oldKey = BucketKey(s.Position);
                        int3 newKey = BucketKey(p);
                        if (!oldKey.Equals(newKey))
                        {
                            if (EntryCount + delta >= Capacity) break;   // AddToBucket would grow the map: managed from here
                            if (Buckets.TryGetFirstValue(oldKey, out int value, out var it))
                            {
                                do
                                {
                                    if (value != index) continue;
                                    Buckets.Remove(it);
                                    delta--;
                                    break;
                                } while (Buckets.TryGetNextValue(out value, ref it));
                            }
                            Buckets.Add(newKey, index);
                            delta++;
                        }
                    }
                    s.Position = p;
                    Spatial[index] = s;
                }
                Result[0] = i;
                Result[1] = delta;
            }
        }

        /// <summary>
        /// Resolves a slot id from <see cref="QuerySphereIds"/> (or any held id) to a
        /// Prism. Real slots return their prism. Live virtual slots return null unless
        /// <paramref name="materialise"/> is true, in which case the owner materialises
        /// the member and the virtual slot is suspended (count-once). Destroyed/freed
        /// slots return null.
        /// </summary>
        public Prism ResolvePrism(int index, bool materialise)
        {
            if (index < 0 || index >= _highWaterMark) return null;
            var prism = _prisms[index];
            if (prism) return prism;
            if (!materialise || !IsLiveVirtual(index)) return null;
            return MaterialiseVirtual(index);
        }

        private Prism MaterialiseVirtual(int index)
        {
            var owner = _virtualOwners[index];
            if (owner == null) return null;
            Prism prism;
            try { prism = owner.MaterialiseVirtualPrism(_virtualSlots[index]); }
            catch (Exception e)
            {
                Debug.LogException(e);
                return null;
            }
            if (prism == null) return null;
            // The owner may have released the slot inside the callback (member gone);
            // only suspend if it is still the same virtual entry.
            if (_virtualOwners[index] == owner) SetVirtualSuspended(index, true);
            return prism;
        }

        private void ClearVirtualRecord(int index)
        {
            if (_virtualOwners[index] == null) return;
            _virtualOwners[index] = null;
            _virtualSlots[index] = -1;
            VirtualCount--;
        }

        /// <summary>
        /// Id-returning sphere query: every LIVE entry (real AND virtual) whose stored
        /// centre is within <paramref name="radius"/>. Each member appears once - a
        /// materialised member's virtual slot is suspended, so only its proxy's slot is
        /// returned. Resolve with <see cref="ResolvePrism"/>. Main-thread only.
        /// </summary>
        public int QuerySphereIds(Vector3 center, float radius, List<int> results)
        {
            results.Clear();
            if (!_buckets.IsCreated || _highWaterMark == 0) return 0;
            float3 c = center;
            float radiusSq = radius * radius;
            int3 min = (int3)math.floor((c - radius) / BucketSizeMeters);
            int3 max = (int3)math.floor((c + radius) / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
            {
                for (int i = 0; i < _highWaterMark; i++)
                {
                    var s = _spatial[i];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (math.distancesq(s.Position, c) > radiusSq) continue;
                    if (_prisms[i] || _virtualOwners[i] != null) results.Add(i);
                }
                return results.Count;
            }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (math.distancesq(s.Position, c) > radiusSq) continue;
                    if (_prisms[idx] || _virtualOwners[idx] != null) results.Add(idx);
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return results.Count;
        }

        /// <summary>Sets a virtual entry's bounding radius (its body's half scale-diagonal) - what a swept
        /// weapon adds for contact, exactly as it adds <c>0.5 * lossyScale.magnitude</c> for a real prism.</summary>
        public void SetVirtualRadius(int index, float radius)
        {
            if (IsVirtual(index)) _virtualRadius[index] = math.max(radius, 0f);
        }

        /// <summary>
        /// A virtual entry as the index stores it: its centre, its domain (the AOE / friend-or-foe
        /// view's) and its bounding radius. What a weapon reads to order, spare or contact-test a
        /// virtual hit BEFORE it pays for a materialisation. False for a non-virtual slot.
        /// </summary>
        public bool TryGetVirtualEntry(int index, out Vector3 position, out Domains domain, out float boundingRadius)
        {
            position = default;
            domain = Domains.Blue;
            boundingRadius = 0f;
            if (!IsVirtual(index)) return false;
            position = (Vector3)_spatial[index].Position;
            domain = (Domains)_damage[index].Domain;
            boundingRadius = _virtualRadius[index];
            return true;
        }

        /// <summary>True when the entry's owner has room in its per-frame materialisation budget
        /// (<see cref="IVirtualPrismBudget"/>); owners without one always do.</summary>
        public bool HasMaterialiseBudget(int index)
        {
            if (!IsVirtual(index)) return true;
            return _virtualOwners[index] is not IVirtualPrismBudget budget || budget.HasMaterialiseBudget(_virtualSlots[index]);
        }

        // The three managed query shapes, so the virtual-entry queries below run the SAME predicate the
        // List<Prism> queries run (QuerySphere's distance, DistanceToSegmentSq, ConeContains) - a virtual
        // entry and a prism standing at one point always get one answer.
        struct VirtualQueryShape
        {
            public byte Kind;          // 0 sphere, 1 capsule (QuerySegment), 2 cone (QueryCone)
            public float3 A, Ab, Dir;
            public float RadiusSq, AbLenSq, Length, TanHalf, MinRadius;

            public bool Contains(float3 p) => Kind switch
            {
                0 => math.distancesq(p, A) <= RadiusSq,
                1 => DistanceToSegmentSq(p, A, Ab, AbLenSq) <= RadiusSq,
                _ => ConeContains(p, A, Dir, Length, TanHalf, MinRadius),
            };
        }

        int CollectVirtual(in VirtualQueryShape shape, float3 lo, float3 hi, List<int> results)
        {
            if (!_buckets.IsCreated || _highWaterMark == 0 || VirtualCount == 0) return 0;
            int3 min = (int3)math.floor(lo / BucketSizeMeters);
            int3 max = (int3)math.floor(hi / BucketSizeMeters);

            if (BucketWalkCostsMoreThanLinearScan(min, max))
            {
                for (int i = 0; i < _highWaterMark; i++)
                {
                    if (_virtualOwners[i] == null) continue;
                    var s = _spatial[i];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (shape.Contains(s.Position)) results.Add(i);
                }
                return results.Count;
            }

            for (int x = min.x; x <= max.x; x++)
            for (int y = min.y; y <= max.y; y++)
            for (int z = min.z; z <= max.z; z++)
            {
                if (!_buckets.TryGetFirstValue(new int3(x, y, z), out int idx, out var it))
                    continue;
                do
                {
                    if (_virtualOwners[idx] == null) continue;
                    var s = _spatial[idx];
                    if ((s.Flags & PrismFlags.JobSkipMask) != PrismFlags.JobPassValue) continue;
                    if (shape.Contains(s.Position)) results.Add(idx);
                } while (_buckets.TryGetNextValue(out idx, ref it));
            }
            return results.Count;
        }

        /// <summary>
        /// <see cref="QuerySphere"/> for the entries it cannot return: every LIVE virtual entry whose
        /// stored centre is within <paramref name="radius"/>, by slot id (cleared first). A suspended
        /// entry is not returned - its materialised prism is, by <see cref="QuerySphere"/>. Resolve
        /// with <see cref="ResolvePrism"/>. Main-thread only; no allocation given a reused list.
        /// </summary>
        public int QuerySphereVirtualIds(Vector3 center, float radius, List<int> results)
        {
            results.Clear();
            float3 c = center;
            var shape = new VirtualQueryShape { Kind = 0, A = c, RadiusSq = radius * radius };
            return CollectVirtual(shape, c - radius, c + radius, results);
        }

        /// <summary><see cref="QuerySegment"/>'s capsule (same <see cref="DistanceToSegmentSq"/>, same
        /// centre test) over the live VIRTUAL entries only, by slot id. A round that relies on PhysX
        /// triggers for prisms still sweeps these, because a virtual entry has no collider.</summary>
        public int QuerySegmentVirtualIds(Vector3 a, Vector3 b, float radius, List<int> results)
        {
            results.Clear();
            float3 p0 = a;
            float3 ab = (float3)b - p0;
            var shape = new VirtualQueryShape
            {
                Kind = 1, A = p0, Ab = ab, AbLenSq = math.lengthsq(ab), RadiusSq = radius * radius,
            };
            return CollectVirtual(shape, math.min(p0, (float3)b) - radius, math.max(p0, (float3)b) + radius, results);
        }

        /// <summary><see cref="QueryCone"/>'s cone (same preprocessing, same <see cref="ConeContains"/>)
        /// over the live VIRTUAL entries only, by slot id. Unordered, like QueryCone.</summary>
        public int QueryConeVirtualIds(Vector3 apex, Vector3 direction, float length, float halfAngleDegrees,
            float minRadius, List<int> results)
        {
            results.Clear();
            if (length <= 0f) return 0;
            float3 dir = direction;
            float dirLenSq = math.lengthsq(dir);
            if (dirLenSq < 1e-8f) return 0;
            dir *= math.rsqrt(dirLenSq);
            float3 p0 = apex;
            float tanHalf = math.tan(math.radians(math.clamp(halfAngleDegrees, 0f, 89f)));
            minRadius = math.max(minRadius, 0f);
            float endRadius = math.max(minRadius, length * tanHalf);
            float3 end = p0 + dir * length;
            var shape = new VirtualQueryShape
            {
                Kind = 2, A = p0, Dir = dir, Length = length, TanHalf = tanHalf, MinRadius = minRadius,
            };
            return CollectVirtual(shape, math.min(p0, end) - endRadius, math.max(p0, end) + endRadius, results);
        }

        #endregion

        #region Benchmark Support

        /// <summary>
        /// Registers synthetic prism data for benchmarking without requiring a Prism
        /// MonoBehaviour. The managed _prisms[index] slot is null - ProcessExplosionFrame
        /// skips it after the spatial query, so this isolates Burst job cost from damage
        /// application cost. Maintains the live-entry-implies-bucket invariant so the
        /// occupancy view stays consistent with Unregister/MarkDestroyed. Deliberately
        /// NOT filed into the cell density view - synthetic mass must not perturb
        /// Cell.LiveVolume / phase / fauna-targeting accounting.
        /// </summary>
        internal int RegisterSynthetic(float3 position, byte flags, float volume, int domain)
        {
            if (!_spatial.IsCreated) return -1;
            int index;
            if (_freeList.Count > 0)
                index = _freeList.Pop();
            else
            {
                index = _highWaterMark++;
                EnsureCapacity(index);
            }

            _prisms[index] = null;
            ClearVirtualRecord(index);
            _cells[index] = null;
            _spatial[index] = new PrismSpatialData { Position = position, Flags = flags };
            _damage[index] = new PrismDamageData { Volume = volume, Domain = domain };
            // Synthetic slots have no Prism to derive a shell from - stay Kind None.
            if (_shell.IsCreated) _shell[index] = default;
            // Synthetic mass stays out of the summation view (CellId -1) - it must
            // not perturb Cell.LiveVolume / phase accounting (see remarks above).
            _cellData[index] = new PrismCellData
            {
                Volume = volume,
                CellId = -1,
                DomainSlot = DomainToSlot((Domains)domain),
                EnvMass = 0,
            };
            if ((flags & PrismFlags.JobSkipMask) == PrismFlags.JobPassValue)
                AddToBucket(index, position);
            return index;
        }

        /// <summary>
        /// Clears all registered prisms, buckets, reservations, and cell bindings.
        /// Used by the AOE benchmark to reset between runs - never call during
        /// gameplay.
        /// </summary>
        internal void ClearAll()
        {
            if (!_spatial.IsCreated) return;
            for (int i = 0; i < _highWaterMark; i++)
            {
                // Real prisms registered before the benchmark ran are filed in
                // their cell's density grids - release them so the coarse view
                // doesn't keep counting mass the index dropped.
                UnbindCell(i, _prisms[i]);
                _prisms[i] = null;
                ClearVirtualRecord(i);
                var s = _spatial[i];
                s.Flags = 0;
                _spatial[i] = s;
                var cd = _cellData[i];
                cd.CellId = -1;
                cd.EnvMass = 0;
                _cellData[i] = cd;
            }
            _freeList.Clear();
            _highWaterMark = 0;
            if (_buckets.IsCreated) _buckets.Clear();
            _bucketEntryCount = 0;
            _reservations.Clear();
            LiveCount = 0;
            VirtualCount = 0;
        }

        #endregion

        #region AOE Processing

        /// <summary>
        /// Processes one frame of AOE explosion damage.
        ///
        /// Phase 1 (Burst job): Scans _spatial array (16B/prism, 4 per cache line).
        ///   - Checks Flags byte + distance² against all registered prisms.
        ///   - Outputs {index, unit blast direction} per prism within radius to
        ///     _aoeHits - the direction radiates from blastOrigin, normalized
        ///     in-job via rsqrt so the main thread never pays a per-hit sqrt.
        ///
        /// Phase 2 (main thread): For each hit (typically dozens, not thousands):
        ///   - Reads _damage[idx] for domain/shield info (cold data, not in Burst working set).
        ///   - Applies domain logic, shield activation/deactivation, or damage.
        ///   - Syncs results back to registry.
        ///
        /// The query sphere (center/radius) has a STATIONARY centre and a growing
        /// radius, so each frame's volume strictly contains the previous frame's -
        /// the nesting the deferred-hit backlog and the once-per-pair alreadyHit set
        /// both rely on. blastOrigin is the emission point all impact vectors radiate
        /// from; <see cref="ExplosionImpulse"/> carries the magnitude they leave at and
        /// the debris ceiling that magnitude is measured against.
        /// The conic explosion does NOT use this entry point: its volume translates,
        /// so it queries an exact cone slab via <see cref="ProcessExplosionConeFrame"/>.
        ///
        /// Returns true if the explosion should continue, false if it should be destroyed
        /// (e.g. hit a super-shielded enemy prism - mirrors original Destroy(gameObject) behavior).
        /// </summary>
        public bool ProcessExplosionFrame(
            Vector3 center,
            float radius,
            Vector3 blastOrigin,
            in ExplosionImpulse impulse,
            Domains explosionDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            IVessel vessel,
            HashSet<int> alreadyHit,
            Queue<PendingExplosionHit> pending = null)
        {
            using var processScope = s_processExplosion.Auto();

            // --- Phase 1: Burst job over hot spatial data ---
            _aoeHits.Clear();

            // A degenerate query must not stall the backlog - resolve the debt anyway.
            if (_highWaterMark == 0 || !_spatial.IsCreated)
                return ResolveExplosionHits(
                    impulse, explosionDomain, affectSelf, destructive, devastating,
                    shielding, anonymous, vessel, alreadyHit, pending);

            // Ensure NativeList capacity can hold all prisms - AddNoResize in
            // ParallelWriter will throw if capacity < count, killing the async loop
            // and leaving the explosion stuck at max scale.
            if (_aoeHits.Capacity < _highWaterMark)
                _aoeHits.Capacity = _highWaterMark;

            using (s_burstJobSchedule.Auto())
            {
                var job = new AOESpatialQueryJob
                {
                    Prisms = _spatial,
                    Center = (float3)center,
                    RadiusSq = radius * radius,
                    BlastOrigin = (float3)blastOrigin,
                    Hits = _aoeHits.AsParallelWriter()
                };

                job.Schedule(_highWaterMark, JOB_BATCH_SIZE).Complete();
            }

            return ResolveExplosionHits(
                impulse, explosionDomain, affectSelf, destructive, devastating,
                shielding, anonymous, vessel, alreadyHit, pending);
        }

        /// <summary>
        /// Batch AOE damage for the CONIC explosion. Phase 1 runs
        /// <see cref="AOEConicSweepQueryJob"/> over the axial slab
        /// [<paramref name="sliceMin"/>, <paramref name="sliceMax"/>] the blast newly
        /// covers this frame; phase 2 is the shared resolve pass. The interval is
        /// CLOSED at both ends on purpose - consecutive slabs share an endpoint, so
        /// no prism can fall between them; the alreadyHit claim dedupes the overlap.
        ///
        /// The cross-section is a capsule: <paramref name="tanCoreHalfAngle"/> is its
        /// radius per unit depth and <paramref name="tanGapePerUnit"/> its half-length
        /// per unit depth along <paramref name="gapeAxis"/> (0 = a plain circular cone).
        ///
        /// Unlike the spherical path there is no separate blast origin - the sweep's
        /// apex is the emission point, and the slabs tile the swept solid exactly, so
        /// coverage is frame-rate independent and never reaches past the visible tip.
        /// </summary>
        public bool ProcessExplosionConeFrame(
            Vector3 apex,
            Vector3 axis,
            Vector3 gapeAxis,
            float sliceMin,
            float sliceMax,
            float tanCoreHalfAngle,
            float tanGapePerUnit,
            in ExplosionImpulse impulse,
            Domains explosionDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            IVessel vessel,
            HashSet<int> alreadyHit,
            Queue<PendingExplosionHit> pending = null)
        {
            using var processScope = s_processExplosion.Auto();

            // A degenerate query must not stall the backlog: already-claimed hits are
            // this explosion's debt and need no query at all to resolve. Fall through
            // to the shared resolve pass with an empty hit list instead of returning.
            bool queryable = _highWaterMark > 0 && _spatial.IsCreated
                             && sliceMax > 0f && tanCoreHalfAngle > 0f;

            _aoeHits.Clear();
            if (!queryable)
                return ResolveExplosionHits(
                    impulse, explosionDomain, affectSelf, destructive, devastating,
                    shielding, anonymous, vessel, alreadyHit, pending);

            if (_aoeHits.Capacity < _highWaterMark)
                _aoeHits.Capacity = _highWaterMark;

            using (s_burstJobSchedule.Auto())
            {
                float3 sweepAxis = math.normalizesafe((float3)axis, new float3(0f, 0f, 1f));

                // Re-orthogonalise the gape axis against the sweep axis here rather than
                // trusting the caller: any on-axis component would tilt the capsule out of
                // the cross-section plane and the slabs would stop tiling the swept solid.
                float3 gape = (float3)gapeAxis;
                gape -= sweepAxis * math.dot(gape, sweepAxis);
                gape = math.normalizesafe(gape, math.normalizesafe(
                    math.cross(sweepAxis, new float3(0f, 1f, 0f)), new float3(1f, 0f, 0f)));

                var job = new AOEConicSweepQueryJob
                {
                    Prisms = _spatial,
                    Apex = (float3)apex,
                    Axis = sweepAxis,
                    GapeAxis = gape,
                    SliceMin = math.max(sliceMin, 0f),
                    SliceMax = sliceMax,
                    CoreTanHalfAngle = tanCoreHalfAngle,
                    TanGapePerUnit = math.max(tanGapePerUnit, 0f),
                    Hits = _aoeHits.AsParallelWriter()
                };

                job.Schedule(_highWaterMark, JOB_BATCH_SIZE).Complete();
            }

            return ResolveExplosionHits(
                impulse, explosionDomain, affectSelf, destructive, devastating,
                shielding, anonymous, vessel, alreadyHit, pending);
        }

        /// <summary>
        /// Batch AOE damage for the CYLINDRICAL explosion (the Scarab's cavitation plate). Phase 1
        /// runs <see cref="AOECylinderSweepQueryJob"/> over the axial slab
        /// [<paramref name="sliceMin"/>, <paramref name="sliceMax"/>] the plate newly covers this
        /// frame; phase 2 is the shared resolve pass. The interval is CLOSED at both ends for the
        /// same reason as the cone's — consecutive slabs share an endpoint so no prism can fall
        /// between them, and the alreadyHit claim dedupes the overlap.
        ///
        /// <paramref name="radius"/> is CONSTANT along the sweep (that is what makes this a
        /// cylinder rather than a cone), and every hit's impact direction is
        /// <paramref name="axis"/> itself: the plate shoves what it claims along the sweep at the
        /// blast's own speed rather than radiating it from a point.
        ///
        /// <paramref name="mirrored"/> makes the slab two-sided (|axial| in the interval), which
        /// doubles the volume about the emitter without touching the impulse.
        /// </summary>
        public bool ProcessExplosionCylinderFrame(
            Vector3 origin,
            Vector3 axis,
            float sliceMin,
            float sliceMax,
            float radius,
            bool mirrored,
            in ExplosionImpulse impulse,
            Domains explosionDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            IVessel vessel,
            HashSet<int> alreadyHit,
            Queue<PendingExplosionHit> pending = null)
        {
            using var processScope = s_processExplosion.Auto();

            // A degenerate query must not stall the backlog: already-claimed hits are this
            // explosion's debt and need no query at all to resolve.
            bool queryable = _highWaterMark > 0 && _spatial.IsCreated
                             && sliceMax > 0f && radius > 0f;

            _aoeHits.Clear();
            if (!queryable)
                return ResolveExplosionHits(
                    impulse, explosionDomain, affectSelf, destructive, devastating,
                    shielding, anonymous, vessel, alreadyHit, pending);

            if (_aoeHits.Capacity < _highWaterMark)
                _aoeHits.Capacity = _highWaterMark;

            using (s_burstJobSchedule.Auto())
            {
                var job = new AOECylinderSweepQueryJob
                {
                    Prisms = _spatial,
                    Origin = (float3)origin,
                    Axis = math.normalizesafe((float3)axis, new float3(0f, 0f, 1f)),
                    SliceMin = math.max(sliceMin, 0f),
                    SliceMax = sliceMax,
                    RadiusSq = radius * radius,
                    Mirrored = mirrored,
                    Hits = _aoeHits.AsParallelWriter()
                };

                job.Schedule(_highWaterMark, JOB_BATCH_SIZE).Complete();
            }

            return ResolveExplosionHits(
                impulse, explosionDomain, affectSelf, destructive, devastating,
                shielding, anonymous, vessel, alreadyHit, pending);
        }

        /// <summary>
        /// Phase 2, shared by the spherical, conic and cylindrical queries: main-thread damage
        /// logic over cold data + managed refs for the slots phase 1 returned in
        /// <c>_aoeHits</c>.
        /// </summary>
        private bool ResolveExplosionHits(
            in ExplosionImpulse impulse,
            Domains explosionDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            IVessel vessel,
            HashSet<int> alreadyHit,
            Queue<PendingExplosionHit> pending)
        {
            using var resolveScope = s_resolveDamage.Auto();
            bool shouldContinue = true;
            int expDomain = (int)explosionDomain;

            // Cache vessel info to avoid repeated interface property access
            Domains vesselDomain = Domains.Blue;
            string vesselPlayerName = null;
            if (!anonymous && vessel != null)
            {
                var status = vessel.VesselStatus;
                vesselDomain = status.Domain;
                vesselPlayerName = status.Player.Name;
            }

            int budgetSpent = 0;

            // --- Backlog first: hits deferred by an earlier frame's budget ---
            // FIFO, so prisms resolve roughly in the order the blast reached them
            // (apex outward) rather than the near ones lingering while far ones die.
            // These were already claimed in alreadyHit, so the query can never
            // re-emit them; draining here is their ONLY resolution path.
            budgetSpent += DrainBacklog(
                pending, budgetSpent, impulse, expDomain, affectSelf, destructive,
                devastating, shielding, anonymous, vesselDomain, vesselPlayerName,
                ref shouldContinue, alreadyHit);

            for (int i = 0; i < _aoeHits.Length; i++)
            {
                int idx = _aoeHits[i].Index;

                // Skip if already hit by this explosion (mirrors OnTriggerEnter once-per-pair behavior)
                if (alreadyHit.Contains(idx)) continue;

                if (budgetSpent >= EffectiveDamageBudget)
                {
                    // Over budget. Defer with this frame's impact direction so the hit
                    // resolves identically later even once the blast has moved on, and
                    // claim it so the query cannot double-queue it. The claim is what
                    // makes the deferral lossless for a TRANSLATING query volume.
                    // Without a backlog to defer into, fall back to the legacy contract
                    // - leave it unclaimed for a NESTED (spherical) query to re-find.
                    if (pending == null) continue;

                    var live = _prisms[idx];
                    // A live virtual entry has no Prism yet - defer it un-materialised;
                    // the drain materialises it at resolve time.
                    if (!IsLiveVirtual(idx) && (live == null || live.destroyed)) { alreadyHit.Add(idx); continue; }

                    alreadyHit.Add(idx);
                    pending.Enqueue(new PendingExplosionHit
                    {
                        Index = idx,
                        Generation = _slotGeneration[idx],
                        ImpactDir = _aoeHits[i].ImpactDir
                    });
                    continue;
                }

                alreadyHit.Add(idx);

                if (ResolveExplosionHit(idx, AnyGeneration, _aoeHits[i].ImpactDir,
                        impulse, expDomain, affectSelf, destructive, devastating,
                        shielding, anonymous, vesselDomain, vesselPlayerName, ref shouldContinue,
                        alreadyHit, pending))
                    budgetSpent++;
            }

            return shouldContinue;
        }

        /// <summary>
        /// THE per-hit decision, shared by the fresh-query loop and the backlog drain
        /// so a deferred hit resolves under the prism's state at DRAIN time, not at
        /// query time (a prism that gained a super-shield or changed domain while
        /// queued must be re-judged, not blindly damaged).
        ///
        /// <paramref name="expectedGeneration"/> is the identity guard: registry
        /// slots are recycled through <c>_freeList</c>, so a hit that sat in the
        /// backlog for several frames may find a different prism in its slot — or the
        /// same pooled instance living a new life. Pass the generation captured at
        /// defer time; a mismatch drops the hit. Pass <see cref="AnyGeneration"/> for
        /// a same-frame hit, where no aliasing window exists.
        ///
        /// Returns true if the frame's budget should be charged - i.e. real work was
        /// done. Both outcomes that do work are charged: <see cref="Prism.Damage"/>
        /// (destruction + VFX) and <c>ActivateShield</c> (shield-geometry engage +
        /// material swap + a per-prism SFX). A dead slot or a super-shield block is
        /// free.
        /// </summary>
        private bool ResolveExplosionHit(
            int idx,
            int expectedGeneration,
            float3 impactDir,
            in ExplosionImpulse impulse,
            int expDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            Domains vesselDomain,
            string vesselPlayerName,
            ref bool shouldContinue,
            HashSet<int> alreadyHit = null,
            Queue<PendingExplosionHit> deferInto = null)
        {
            // Slot-recycling guard - see the summary. Checked BEFORE the prism is
            // touched: a stale entry must not resolve against whatever now owns the slot.
            if (expectedGeneration != AnyGeneration && _slotGeneration[idx] != expectedGeneration)
                return false;

            var prism = _prisms[idx];
            if (prism == null && IsLiveVirtual(idx))
            {
                // The spare rule below, asked of the entry's own domain BEFORE paying for a
                // materialisation (an Instantiate): a spared prism is only LIT, which needs no
                // GameObject - unless the blast authors a shield, which does (Docs/SWARM_FAUNA.md §19).
                int virtualDomain = _damage[idx].Domain;
                bool spared = (virtualDomain == expDomain && !affectSelf) || !destructive;
                if (spared && !(shielding && virtualDomain == expDomain)) return false;

                // The owner's per-frame materialisation budget: over it, the hit waits in this
                // blast's backlog (generation-guarded like every deferred hit) - never lost. With
                // no backlog, the claim is released so a NESTED query re-finds it next frame.
                if (!HasMaterialiseBudget(idx))
                {
                    if (deferInto != null)
                        deferInto.Enqueue(new PendingExplosionHit
                        {
                            Index = idx,
                            Generation = _slotGeneration[idx],
                            ImpactDir = impactDir
                        });
                    else
                        alreadyHit?.Remove(idx);
                    return false;
                }

                // Virtual entry hit: materialise the member (suspends this virtual
                // slot) and continue against the real prism - re-keyed onto the real
                // prism's own slot so every registry sync below lands there, and that
                // slot is claimed so the same blast cannot hit the member twice.
                prism = MaterialiseVirtual(idx);
                if (prism == null) return false;
                int realIdx = prism.SpatialIndexId;
                if (!(realIdx >= 0 && realIdx < _highWaterMark && _prisms[realIdx] == prism))
                {
                    // Every shipped owner finishes the proxy's creation (which registers it) before handing it
                    // back; one that did not is finished here. If the proxy STILL has no slot of its own, stop:
                    // everything below syncs _damage/_cellData by idx, and idx is the virtual slot that was just
                    // suspended - writing the hit there would book it against the wrong entry.
                    prism.CompleteCreationImmediately();
                    realIdx = prism.SpatialIndexId;
                    if (!(realIdx >= 0 && realIdx < _highWaterMark && _prisms[realIdx] == prism)) return false;
                }
                if (alreadyHit != null && !alreadyHit.Add(realIdx)) return false;
                idx = realIdx;
            }
            if (prism == null || prism.destroyed) return false;

            // Read cold data - only for hit prisms, never pollutes the Burst job's cache
            var flags = _spatial[idx].Flags;
            int prismDomain = _damage[idx].Domain;

            // Super-shielded prisms are fully invulnerable. AOE explosions
            // are physically blocked by the shield (shouldContinue = false
            // stops the explosion expanding past this layer) but cause no
            // damage and no state change. Ways to break super-shields will
            // be added later as targeted opt-in mechanics.
            //
            // The blast is not silent, though: the shared gate stamps the
            // deflection wobble (Prism.AbsorbSuperShieldHit), so the shield
            // visibly rocks instead of the explosion stopping dead against
            // nothing. Magnitude is Speed x Inertia — the impact vector's
            // length, without building the vector or taking its root.
            // Photons only; every gameplay consequence below is still skipped.
            if ((flags & PrismFlags.IsSuperShielded) != 0)
            {
                prism.AbsorbSuperShieldHit(impulse.Speed * impulse.Inertia);
                shouldContinue = false;
                return false;
            }

            // Same team (and not affectSelf) or non-destructive: shield the prism
            if ((prismDomain == expDomain && !affectSelf) || !destructive)
            {
                // The blast is ACCEPTED, not ignored - and since 2026-09 what says so is LIT:
                // the impactor publishes its swept volume once per frame
                // (ExplosionImpactor.PublishLit) and every prism inside it is drawn lit in the
                // blast's domain colour, replacing the 2-second shield this used to put on each
                // prism individually. That shield was a stand-in for a VISUAL and quietly carried
                // three gameplay side effects with it - see ExplosionImpactor.SparesWhatItTouches
                // and Docs/LIT.md. Mirrors ExecuteCommonPrismCommands, as this branch must.
                //
                // An AUTHORED shield still lands. `shielding` is a real ability (the Sparrow's
                // CHARGE-5 "Shielded Prisms"), it is PERMANENT rather than timed, and it is a
                // gameplay grant rather than a stand-in - so it keeps its registry sync too,
                // which is now INSIDE the branch: writing it unconditionally would have told the
                // index every spared prism was shielded when none of them are any more, which is
                // the food-web blackout the swap exists to remove.
                if (shielding && prismDomain == expDomain)
                {
                    prism.ActivateShieldFromImpact(impulse.Speed * impulse.Inertia,
                                                   impulse.DebrisSpeedLimit);
                    UpdateShieldState(idx, true, false);
                }
                return true;
            }

            // Impact vector: the in-job unit direction (blastOrigin → prism)
            // at the blast-wave speed - no managed normalize per hit. The impulse's own
            // ceiling rides along: without it the explosion prefab's authored clamp
            // applies, and every AOE magnitude sits far enough above that clamp to
            // saturate, flattening blasts of every strength to one debris speed.
            Vector3 impactVector = impulse.Along(impactDir);

            if (anonymous)
                prism.Damage(impactVector, Domains.Blue, "🔥GuyFawkes🔥", devastating,
                             debrisSpeedLimit: impulse.DebrisSpeedLimit);
            else
                prism.Damage(impactVector, vesselDomain, vesselPlayerName, devastating,
                             debrisSpeedLimit: impulse.DebrisSpeedLimit);

            // Sync registry with the result of Damage()
            if (prism.destroyed)
                MarkDestroyed(idx);
            else
                UpdateShieldState(idx,
                    prism.prismProperties.IsShielded,
                    prism.prismProperties.IsSuperShielded);

            return true;
        }

        /// <summary>
        /// Spends what is left of a frame's budget on the deferred backlog.
        /// Returns how much budget it consumed. The examined cap keeps a queue full
        /// of dead/recycled slots from being walked in one frame.
        /// </summary>
        private int DrainBacklog(
            Queue<PendingExplosionHit> pending,
            int alreadySpent,
            in ExplosionImpulse impulse,
            int expDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            Domains vesselDomain,
            string vesselPlayerName,
            ref bool shouldContinue,
            HashSet<int> alreadyHit = null)
        {
            if (pending == null || pending.Count == 0) return 0;

            int spent = 0;
            int examined = 0;
            int cap = EffectiveDamageBudget - alreadySpent;
            // Only the entries queued BEFORE this drain: a virtual hit re-deferred by its owner's
            // materialisation budget goes to the back and must wait for the next frame, not be
            // re-examined (and re-refused) in this loop.
            int examinable = Math.Min(pending.Count, EffectiveDrainExamined);

            while (pending.Count > 0 && spent < cap && examined < examinable)
            {
                examined++;
                var deferred = pending.Dequeue();
                if (ResolveExplosionHit(deferred.Index, deferred.Generation, deferred.ImpactDir,
                        impulse, expDomain, affectSelf, destructive, devastating,
                        shielding, anonymous, vesselDomain, vesselPlayerName, ref shouldContinue,
                        alreadyHit, pending))
                    spent++;
            }

            return spent;
        }

        /// <summary>
        /// Drains an explosion's deferred backlog without running a new spatial
        /// query, honouring the same per-frame budget. Called by the explosion after
        /// its visual has finished so that a blast dense enough to exceed the budget
        /// still resolves everything it enclosed - a prism's fate is decided by
        /// whether the blast CONTAINED it, never by how long the VFX ran.
        /// Returns true while work remains.
        /// </summary>
        public bool DrainPendingExplosionDamage(
            Queue<PendingExplosionHit> pending,
            in ExplosionImpulse impulse,
            Domains explosionDomain,
            bool affectSelf,
            bool destructive,
            bool devastating,
            bool shielding,
            bool anonymous,
            IVessel vessel)
        {
            if (pending == null || pending.Count == 0) return false;

            using var resolveScope = s_resolveDamage.Auto();

            Domains vesselDomain = Domains.Blue;
            string vesselPlayerName = null;
            if (!anonymous && vessel != null)
            {
                var status = vessel.VesselStatus;
                var player = status?.Player;
                vesselDomain = status?.Domain ?? Domains.Blue;
                vesselPlayerName = player?.Name;
            }

            bool ignored = true;
            DrainBacklog(pending, 0, impulse, (int)explosionDomain, affectSelf,
                destructive, devastating, shielding, anonymous, vesselDomain,
                vesselPlayerName, ref ignored);

            return pending.Count > 0;
        }

        #endregion

        #region Capacity

        private void EnsureCapacity(int requiredIndex)
        {
            if (requiredIndex < _spatial.Length) return;

            int newSize = Mathf.NextPowerOfTwo(requiredIndex + 1);

            // Grow hot array
            var newSpatial = new NativeArray<PrismSpatialData>(newSize, Allocator.Persistent);
            NativeArray<PrismSpatialData>.Copy(_spatial, newSpatial, _spatial.Length);
            _spatial.Dispose();
            _spatial = newSpatial;

            // Grow cold array
            var newDamage = new NativeArray<PrismDamageData>(newSize, Allocator.Persistent);
            NativeArray<PrismDamageData>.Copy(_damage, newDamage, _damage.Length);
            _damage.Dispose();
            _damage = newDamage;

            // Grow cell-volume summation view
            var newCellData = new NativeArray<PrismCellData>(newSize, Allocator.Persistent);
            NativeArray<PrismCellData>.Copy(_cellData, newCellData, _cellData.Length);
            _cellData.Dispose();
            _cellData = newCellData;

            // Grow shell view
            var newShell = new NativeArray<PrismShellData>(newSize, Allocator.Persistent);
            NativeArray<PrismShellData>.Copy(_shell, newShell, _shell.Length);
            _shell.Dispose();
            _shell = newShell;

            // Grow managed arrays
            var newPrisms = new Prism[newSize];
            System.Array.Copy(_prisms, newPrisms, _prisms.Length);
            _prisms = newPrisms;

            var newOwners = new IVirtualPrismOwner[newSize];
            System.Array.Copy(_virtualOwners, newOwners, _virtualOwners.Length);
            _virtualOwners = newOwners;
            var newVirtualSlots = new int[newSize];
            System.Array.Copy(_virtualSlots, newVirtualSlots, _virtualSlots.Length);
            _virtualSlots = newVirtualSlots;
            var newVirtualRadius = new float[newSize];
            System.Array.Copy(_virtualRadius, newVirtualRadius, _virtualRadius.Length);
            _virtualRadius = newVirtualRadius;

            var newGenerations = new int[newSize];
            System.Array.Copy(_slotGeneration, newGenerations, _slotGeneration.Length);
            _slotGeneration = newGenerations;

            var newCells = new Cell[newSize];
            System.Array.Copy(_cells, newCells, _cells.Length);
            _cells = newCells;
        }

        #endregion

        #region Cleanup

        private void OnDestroy()
        {
            // In-flight async volume sums read the snapshot buffers - finish them
            // before the memory goes away.
            _sumSnapReaders.Complete();
            if (_sumSnapSpatial.IsCreated) _sumSnapSpatial.Dispose();
            if (_sumSnapCellData.IsCreated) _sumSnapCellData.Dispose();
            if (_spatial.IsCreated) _spatial.Dispose();
            if (_damage.IsCreated) _damage.Dispose();
            if (_cellData.IsCreated) _cellData.Dispose();
            if (_shell.IsCreated) _shell.Dispose();
            if (_cellVolumeScratch.IsCreated) _cellVolumeScratch.Dispose();
            if (_aoeHits.IsCreated) _aoeHits.Dispose();
            if (_buckets.IsCreated) _buckets.Dispose();
            if (_lodCenters.IsCreated) _lodCenters.Dispose();
            if (_lodBecameNear.IsCreated) _lodBecameNear.Dispose();
            if (_lodBecameFar.IsCreated) _lodBecameFar.Dispose();
            if (_scanHits.IsCreated) _scanHits.Dispose();
            LiveCount = 0;
        }

        #endregion
    }
}
