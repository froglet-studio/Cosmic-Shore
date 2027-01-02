using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using UnityEngine;
using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Shared plumbing for the authored CELL ENVIRONMENTS - the large deterministic prism
    /// gardens a <c>CellConfigDataSO.EnvironmentPrefab</c> (or a SegmentSpawner slot) spawns:
    /// Atlantis, the freestyle seven (Yggdra, Daedala, Orrery, Zephyr, Caldera, Geode, Ourobor)
    /// and the GARDEN cell Hesperides (which also SOWS planting sites - see
    /// <see cref="PlantingSites"/>). One definition of the lay/stream/noise contract so nine
    /// generators cannot drift:
    ///
    ///   • DETERMINISM - clients build environments locally with no seed sync, so all
    ///     randomness flows from the serialized seed through one System.Random plus the
    ///     seeded noise in <see cref="PaintingStrokeToolkit"/>; a seed of 0 falls back to the
    ///     subclass's fixed <see cref="DefaultSeed"/>, never time.
    ///   • STREAMING - per-prism domain + kind via <see cref="PrismLay"/>, streamed with
    ///     <see cref="PrismTrailBuilder.LayBudgetedAsync"/>. Behind a game load the arena
    ///     gate raises the slice to 250ms; cell-spawned environments in gate-less scenes
    ///     (Menu_Main freestyle) raise an <see cref="EnvironmentLoadVeil"/> that brackets the
    ///     same gate machinery - building a big world UNDER live gameplay crashed the menu,
    ///     so the tiny ungated slice below is only a last-resort fallback.
    ///   • Subclasses implement <see cref="BuildEnvironment"/> (Emit everything) and
    ///     <see cref="BuildParameterHash"/> (their own generation-affecting params); the base
    ///     hashes seed/density/clearance and owns the SpawnableBase cache contract.
    /// </summary>
    public abstract class CellEnvironmentSpawnableBase : SpawnableBase
    {
        [Header("Block Settings")]
        [SerializeField] protected Prism prism;

        /// <summary>Laying slice per frame when NO gate holds - a last-resort fallback only,
        /// since both the game connecting screens and the freestyle EnvironmentLoadVeil raise
        /// the gate (PrismTrailBuilder.EffectiveLayBudget then boosts the slice to 250ms).</summary>
        protected const float LayBudgetMsPerFrame = 8f;

        [Header("Population")]
        [Tooltip("Scales the population-heavy families (each environment applies it to its biggest counts). 1 = the authored weight.")]
        [Range(0.5f, 1.3f)]
        [SerializeField] protected float density = 1f;

        [Header("Spawn Clearance")]
        [Tooltip("No prism is laid within this radius of any clearance point (player spawn pads). 0/empty = no clearance.")]
        [SerializeField] protected float spawnClearRadius = 0f;

        [Tooltip("Clearance points in the structure's local space.")]
        [SerializeField] protected Vector3[] spawnClearPoints = System.Array.Empty<Vector3>();

        /// <summary>The base fields that feed generation, in the order the layout-bake fingerprint
        /// mixes them (<see cref="PrismLayoutBakeFormat.Fingerprint"/>). Named with <c>nameof</c> so a
        /// rename moves the fingerprint - and with it the bake file the game asks for - instead of
        /// silently dropping that field from the key and serving a stale bake.</summary>
        internal static readonly string[] FingerprintBaseFields =
            { nameof(seed), nameof(density), nameof(spawnClearRadius), nameof(spawnClearPoints) };

        /// <summary>Golden angle in radians - the phyllotaxis constant (same value as
        /// PrismGeometry.AddShellPatch) behind canopies, whorls, and placement spirals.</summary>
        protected const float GoldenAngle = 2.39996323f;

        // Generation state (valid during GenerateTrailData; _cachedLays persists for
        // SpawnLeafObjects, mirroring SpawnableGyroid/SpawnableSchwarzPSurface).
        protected List<PrismLay> _cachedLays;
        protected System.Random _r;
        protected int _noiseSeed;

        /// <summary>Fixed fallback seed used when the serialized seed is 0 - generation must
        /// never time-seed (clients must agree on every prism).</summary>
        protected abstract int DefaultSeed { get; }

        /// <summary>Pre-size for the lay list (avoid growth churn on big builds).</summary>
        protected virtual int LayCapacity => 40000;

        /// <summary>Emit the whole environment via <see cref="Emit"/>.</summary>
        protected abstract void BuildEnvironment();

        /// <summary>
        /// True if this environment's authored prism sizes must survive
        /// <c>PrismScaleAnimator</c>'s per-axis clamp. Default FALSE — every environment that
        /// fits inside the shared prism prefab's serialized window wants the clamp as the
        /// backstop it is.
        ///
        /// <para>Turn it on only when the generator STATES a size outside that window on purpose.
        /// The clamp lives INSIDE the setter with no log and no return value, so an over-range
        /// axis is not an error, it is a different arena that looks authored (see
        /// <c>Docs/PRISM_ANIMATION.md</c> — the fitted-flora passes that measured and shipped
        /// sizes the engine never used). Cleave's four arenas set it as a standing GUARD rather
        /// than as a fix: every size they state today is well inside the window (longest 44), but
        /// the window is a property of a prefab ~30 spawnables share, and an arena whose sizes are
        /// computed from a dial is one edit away from stating one outside it. At the 6x envelope
        /// pass, before prism size became its own dial, three of the Panes' lengths (102 / 108 /
        /// 132) cleared even <c>SpawnablePrism.prefab</c>'s widened max of 100 and nothing said
        /// so.</para>
        ///
        /// <para>It is a per-ENVIRONMENT opt-in rather than a widened prefab because
        /// <c>SpawnablePrism.prefab</c> is shared by ~30 spawnables, and admitting a size one of
        /// them is relying on the clamp to cut is a behaviour change for that one.</para>
        /// </summary>
        protected virtual bool AdmitsAuthoredPrismScale => false;

        /// <summary>Hash of every SUBCLASS parameter that affects generation (the base already
        /// covers seed, density, and clearance). Bump a constant here to invalidate caches
        /// after a code-level layout change.</summary>
        protected abstract int BuildParameterHash();

        /// <summary>
        /// The per-prism lay list from the most recent generation - pose <b>and domain and
        /// kind</b>, which <see cref="SpawnableBase.GetTrailData"/>'s <see cref="SpawnTrailData"/>
        /// cannot carry (it holds one domain for a whole trail). Exposed so a PREVIEW consumer -
        /// the freestyle Cell Selector's scale models - can render an environment's real structure
        /// and its real domain composition without spawning a single prism.
        ///
        /// Null until a generation has run: call <see cref="SpawnableBase.GetTrailData"/> first
        /// (it is cached, so this costs the generation math at most once). Read-only - the list
        /// is live generation state, not a copy.
        /// </summary>
        public IReadOnlyList<PrismLay> CachedLays => _cachedLays;

        /// <summary>
        /// Spots this environment has prepared for LIVING flora - see <see cref="FloraPlantingSite"/>.
        /// Empty for every structural environment (the freestyle seven author none); a GARDEN
        /// environment sows them with <see cref="Sow"/> from the same seeded math that lays its
        /// beds, so the planting and the architecture cannot drift apart. <see cref="Cell"/> reads
        /// the list once the build starts and hands the sites to its ordinary flora spawner -
        /// the environment never spawns a lifeform itself.
        ///
        /// Null until a generation has run (call <see cref="SpawnableBase.GetTrailData"/> first).
        /// </summary>
        public IReadOnlyList<FloraPlantingSite> PlantingSites => _plantingSites;

        protected List<FloraPlantingSite> _plantingSites;

        /// <summary>
        /// True when this environment WILL sow planting sites, answerable off the prefab asset before any
        /// generation has run (<see cref="PlantingSites"/> is null until then). A flora spawner waits on the
        /// cell's deferred environment build only for such an environment, so a cell whose world prepares
        /// no ground keeps its planting timing exactly as it was. False by default; an environment that
        /// sows overrides it (<see cref="SpawnableRegattaRails"/>, when its course authors sites).
        /// </summary>
        public virtual bool PreparesPlantingSites => false;

        /// <summary>
        /// Drop the generated point data (both the <see cref="SpawnableBase"/> trail cache and
        /// <see cref="CachedLays"/>). For a PREVIEW consumer that generated an environment only to
        /// sample it: a freestyle cell's lay list is tens of thousands of structs, and holding
        /// seven of them so the menu can show seven thumbnails is a bad trade on a mobile target -
        /// re-generating on load is a small fraction of the lay cost. Safe during an in-flight
        /// lay: <c>LayBudgetedAsync</c> holds its own reference to the list it was handed.
        /// </summary>
        public void ReleaseGeneratedData()
        {
            InvalidateCache();
            _cachedLays = null;
            _plantingSites = null;
        }

        /// <summary>
        /// True when this world's layout may be served from its BAKE (<see cref="PrismLayoutBake"/>)
        /// instead of running <see cref="BuildEnvironment"/> while the game loads. Its whole
        /// output must be the lay list and the planting sites. A world whose
        /// <see cref="SpawnLeafObjects"/> reads other build state (a rail world that indexes its
        /// lays by range) overrides this false and always generates live.
        /// </summary>
        protected virtual bool BakesLayout => true;

        protected override SpawnTrailData[] GenerateTrailData()
        {
            // The layout is fitted flush at authoring time (Docs/ECOSYSTEM.md §62), and that fit
            // is the expensive part of a build, so the bake made by Tools/Build/bake_prism_layouts.py
            // is read instead whenever one exists for these exact parameters.
            if (!BakesLayout || !PrismLayoutBake.TryLoad(this, out _cachedLays, out _plantingSites))
            {
                _noiseSeed = seed != 0 ? seed : DefaultSeed;
                _r = new System.Random(_noiseSeed);
                _cachedLays = new List<PrismLay>(LayCapacity);
                _plantingSites = new List<FloraPlantingSite>();

                BuildEnvironment();
            }

            var points = new SpawnPoint[_cachedLays.Count];
            for (int i = 0; i < _cachedLays.Count; i++)
                points[i] = _cachedLays[i].Point;

            return new[] { new SpawnTrailData(points, false, domain) };
        }

        /// <summary>True for a world that is laid whole beside live play (a voyage's cells, the mode preview) as long as it
        /// is no heavier than the worlds thinned there (<see cref="PrismLayDecimation.StrideFor"/>).</summary>
        protected virtual bool ThinsOnlyToBudget => false;

        protected override void SpawnLeafObjects(SpawnTrailData[] trailData, GameObject container)
        {
            if (prism == null || _cachedLays == null) return;

            // Preview thinning (PrismLayDecimation) applies HERE, not in SpawnPrismTrail — this
            // family bypasses that path entirely, which is how every authored world used to build
            // at full density in the mode preview. Outside a decimation scope this returns
            // _cachedLays untouched; inside one it hands the builder a strided copy, leaving the
            // cached list whole for the miniature builder and the planting model.
            var lays = ThinsOnlyToBudget
                ? PrismLayDecimation.ApplyWithinBudget(_cachedLays)
                : PrismLayDecimation.Apply(_cachedLays);
            // The cell's scenery paint, when the cell building this names one (PrismLayLook; the cached and baked
            // lays carry none, so they are stamped here, on the copy handed to the builder).
            lays = PrismLayLook.In(lays, PrismLayLook.Current);

            // DECLARED VOLUME, not the container's 1D default. Every authored world that keeps
            // this base lay puts its whole structure (shells, plates, ribs, burrs - tens of
            // thousands of prisms) into ONE container, and PrismscapeTopology.DimensionOf reads
            // a container's declared dimension before any census - so the default Trail made a
            // rider try to rail-grind a 3D world in index order (URCHIN_BACKLOG U5). Volume
            // routes to the boundary (face) ride, which is also what Surface would do. A world
            // that genuinely lays ribbons (Skein, Regatta rails, Switchyard, Breakwater)
            // overrides this method and declares its own per-trail dimension.
            var trail = new Trail { Dimension = PrismscapeDimension.Volume };

            // Streamed + batched at play time (tens of thousands of prisms; laying the 25k
            // geodesic shells in one frame measured ~95s). Behind a game load the arena-ready
            // gate holds the connecting screen until every prism is revealed and grown; in
            // ungated contexts the structure blooms in over frames. Edit-mode spawns stay
            // synchronous.
            if (Application.isPlaying)
                PrismTrailBuilder.LayBudgetedAsync(prism, lays, container.transform, trail,
                    $"{container.name}::BLOCK", LayBudgetMsPerFrame,
                    admitAuthoredScale: AdmitsAuthoredPrismScale).Forget();
            else
                PrismTrailBuilder.LaySync(prism, lays, container.transform, trail,
                    $"{container.name}::BLOCK", AdmitsAuthoredPrismScale);

            trails.Add(trail);
        }

        protected override int GetParameterHash()
        {
            // Clearance point VALUES feed Emit's rejection test, so they must invalidate the
            // SpawnableBase cache too - length alone would serve a stale arena after a pad edit.
            int clearHash = System.HashCode.Combine(spawnClearRadius, spawnClearPoints?.Length ?? 0, seed);
            if (spawnClearPoints != null)
                for (int i = 0; i < spawnClearPoints.Length; i++)
                    clearHash = System.HashCode.Combine(clearHash, spawnClearPoints[i]);
            return System.HashCode.Combine(density, clearHash, BuildParameterHash());
        }

        // ── Shared helpers (one deterministic vocabulary for all environments) ──

        protected float RangeF(float min, float max) => (float)(_r.NextDouble() * (max - min) + min);

        /// <summary>One uniform jitter factor per prism (min-clamped so no axis falls under the
        /// prism scale animator's 0.5 floor and silently clamps).</summary>
        protected Vector3 Jit(Vector3 s, float amt = 0.2f)
        {
            float k = 1f + RangeF(-amt, amt);
            return new Vector3(Mathf.Max(0.5f, s.x * k), Mathf.Max(0.5f, s.y * k), Mathf.Max(0.5f, s.z * k));
        }

        /// <summary>
        /// <see cref="Jit"/> for a prism authored FLUSH with its neighbours: the same one draw from
        /// the shared stream (so swapping it in moves no other prism), but the factor only ever
        /// SHRINKS, into [1 - 2*amt, 1]. A size fitted to touch its neighbours that a jitter can
        /// grow is a size that clips (NO PRISM MAY INTERPENETRATE ANOTHER, Docs/ECOSYSTEM.md §62).
        /// </summary>
        protected Vector3 JitDown(Vector3 s, float amt = 0.2f)
        {
            float k = 1f - RangeF(0f, 2f * amt);   // one draw, like Jit: swapping it in moves no other prism
            return new Vector3(Mathf.Max(0.5f, s.x * k), Mathf.Max(0.5f, s.y * k), Mathf.Max(0.5f, s.z * k));
        }

        /// <summary>Order-independent per-index hash in [0,1) - stable decoration values that do
        /// not disturb the shared System.Random stream.</summary>
        protected static float Hash01(int n)
        {
            unchecked
            {
                uint h = (uint)n;
                h = (h ^ 61u) ^ (h >> 16);
                h *= 9u;
                h ^= h >> 4;
                h *= 0x27d4eb2du;
                h ^= h >> 15;
                return (h & 0xffffffu) / (float)0x1000000;
            }
        }

        /// <summary>Seeded 3D value noise remapped to [0,1] (PaintingStrokeToolkit returns ~[-1,1]).</summary>
        protected float N01(float x, float y, float z, int seedOffset) =>
            0.5f * (PaintingStrokeToolkit.ValueNoise(new Vector3(x, y, z), _noiseSeed + seedOffset) + 1f);

        protected Vector3 Curl(Vector3 p, float freq, int seedOffset) =>
            PaintingStrokeToolkit.CurlNoise(p, freq, _noiseSeed + seedOffset);

        /// <summary>Population count scaled by the density knob.</summary>
        protected int Scaled(int n) => Mathf.Max(1, Mathf.RoundToInt(n * density));

        protected void Emit(Vector3 pos, Quaternion rot, Vector3 scale, Domains dom, PrismKind kind = PrismKind.Plain)
        {
            if (spawnClearPoints != null && spawnClearRadius > 0f)
            {
                float rr = spawnClearRadius * spawnClearRadius;
                for (int i = 0; i < spawnClearPoints.Length; i++)
                    if ((pos - spawnClearPoints[i]).sqrMagnitude < rr)
                        return;
            }
            _cachedLays.Add(new PrismLay(new SpawnPoint(pos, rot, scale), dom, kind));
        }

        /// <summary>
        /// Prepare a planting site (see <see cref="PlantingSites"/>). Sites respect the same spawn
        /// clearance as prisms - a pad the player spawns on should not have a tree growing out of
        /// it either.
        /// </summary>
        protected void Sow(Vector3 pos, Vector3 up, FloraSiteKind kind = FloraSiteKind.Bed)
        {
            if (_plantingSites == null) return;
            if (spawnClearPoints != null && spawnClearRadius > 0f)
            {
                float rr = spawnClearRadius * spawnClearRadius;
                for (int i = 0; i < spawnClearPoints.Length; i++)
                    if ((pos - spawnClearPoints[i]).sqrMagnitude < rr)
                        return;
            }
            _plantingSites.Add(new FloraPlantingSite(pos, up, kind));
        }
    }
}
