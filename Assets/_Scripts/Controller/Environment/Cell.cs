// Cell.cs
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Game;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Reflex.Attributes;
using Unity.Collections;
using Unity.Netcode;
using Unity.Jobs;
using Unity.Profiling;
using UnityEngine;
using Random = UnityEngine.Random;
namespace CosmicShore.Gameplay
{
    public partial class Cell : MonoBehaviour
    {
        enum CellTypeChoiceOptions
        {
            Random = 0,
            IntensityWise = 1,

            /// <summary>
            /// Boot on the first config that carries NO authored EnvironmentPrefab - the
            /// fastest possible entry, because the multi-second prepopulated build never
            /// runs. The environment-bearing configs stay in the list and become OPT-IN:
            /// the player picks one through the freestyle Cell Selector toy
            /// (<see cref="RequestCellSwap"/>), which is the only place the load cost is
            /// paid. Falls back to index 0 when every config carries an environment.
            /// See Docs/ECOSYSTEM.md §19.
            /// </summary>
            EnvironmentFree = 2,

            /// <summary>
            /// The config is the match's COURSE VARIANT: <c>CellConfigs[GameDataSO.CourseVariant]</c>, the entry of
            /// the mode's course pool the host drew for this match (Regatta's <c>RegattaCoursePoolSO</c>, whose
            /// entries are these configs in this order) and sent to every client in the game-config sync. Intensity
            /// does not pick it. Like IntensityWise it depends on replicated state, so the choice waits until the
            /// variant is known on this peer (on the host too: the controller draws it in its spawn), and it runs
            /// the same timer-driven life spawner IntensityWise does.
            /// </summary>
            CourseVariantWise = 3,
        }

        [SerializeField] public int ID;

        [Header("Cell Config Selection")]
        [SerializeField] List<CellConfigDataSO> CellConfigs;
        [SerializeField] CellTypeChoiceOptions cellTypeChoiceOptions = CellTypeChoiceOptions.Random;

        [SerializeField, Tooltip("Environment Free only: boot into the bare canvas (the first config that grows nothing), " +
                                 "never the Boot Default world. For a scene that reverts its cell to the bare canvas as it " +
                                 "starts anyway (Voyage.unity: the Arkway's revert), so the Boot Default world (Garland) is " +
                                 "not built only to be thrown away behind the loading screen (Shombith 2026-11-20).")]
        bool bootBareCanvas;

        [Header("Runtime Cell Swap (freestyle Cell Selector toy)")]
        [SerializeField, Min(0f), Tooltip("Seconds the retiring world suctions toward the cell centre " +
                                          "before it is released. Continuity of existence: the old world " +
                                          "shrinks away, it never pops out. 0 = use the built-in default " +
                                          "(a Cell serialized before this field existed reads 0, and an " +
                                          "instant teardown would be a continuity violation).")]
        float retireSuctionSeconds;

        const float DefaultRetireSuctionSeconds = 1.1f;

        [Header("Runtime Data")]
        [SerializeField] CellRuntimeDataSO runtime;
        [Inject] GameDataSO gameData;

        [SerializeField] float nucleusScaleMultiplier = 1f;

        // Local phase recompute interval. Constant rather than a serialized field so
        // existing scene-placed Cells deserialized before this tick existed don't end
        // up with phaseTickIntervalSeconds=0 (the default(float) for new serialized
        // fields), which would silently disable phase advancement.
        const float PhaseTickIntervalSeconds = 0.5f;

        float _nextPhaseTickAt;


        CellConfigDataSO cellConfigData => runtime ? runtime.Config : null;
        public CellConfigDataSO Config => cellConfigData;

        /// <summary>
        /// The intensity this cell was BUILT for: the place of the config it holds in an IntensityWise list (1-based),
        /// or 0 when the cell cannot say (no config yet, another choice rule, or a list that names the config twice).
        /// Read by the arcade fidelity run, which compares it with the intensity the launch panel showed.
        /// </summary>
        public int BuiltIntensity
        {
            get
            {
                var held = cellConfigData;
                if (!held || cellTypeChoiceOptions != CellTypeChoiceOptions.IntensityWise) return 0;
                return ListsOnce(held, out int first) ? first + 1 : 0;
            }
        }

        // ── The fauna roster (authored species + the element ladder's I4 rung) ──

        readonly List<FaunaConfigurationSO> _ladderFauna = new();
        readonly List<FaunaConfigurationSO> _faunaRoster = new();
        CellConfigDataSO _rosterBuiltFor;

        /// <summary>
        /// The fauna species this cell spawns and the fauna sync indexes: its spawn profile's
        /// <c>SupportedFaunas</c> (in a Charge arcade game, the Charge standard's wildlife instead:
        /// <see cref="ChargeWildlifeRoster"/>), except at I4+ of an arcade match (the standard element ladder, Garrett 2026-11-16),
        /// where every species is a clone pinned to the game's element - the profile's own species when it authors
        /// any, else <see cref="ElementLadderFaunaSO"/>'s. Every reader that used to walk <c>SpawnProfile.SupportedFaunas</c> for SPAWNING or SYNC
        /// walks this, so both spawners, reproduction and the sync agree. Built once per config and identical on every
        /// peer: the inputs (mode, intensity, arena flag) are the synced game config, and the clones follow the
        /// ladder asset's list order. Fauna wear the cell's controlling colour as always.
        /// </summary>
        public IReadOnlyList<FaunaConfigurationSO> FaunaRoster
        {
            get
            {
                var config = cellConfigData;
                if (config != _rosterBuiltFor) RebuildFaunaRoster(config);
                return _faunaRoster;
            }
        }

        void RebuildFaunaRoster(CellConfigDataSO config)
        {
            _rosterBuiltFor = config;
            _faunaRoster.Clear();
            DestroyLadderFauna();

            IReadOnlyList<FaunaConfigurationSO> authored =
                config && config.SpawnProfile ? config.SpawnProfile.SupportedFaunas : null;
            authored = ChargeWildlifeRoster(authored);
            Element element = default;
            bool ladder = config && LadderFaunaApplies(out element);
            if (!ladder)
            {
                if (authored != null) _faunaRoster.AddRange(authored);
                return;
            }

            // The ladder's I4: a profile that authors fauna keeps its species, every one born in the game's element
            // (Garrett's card, 2026-11-16: "arenas with fauna keep theirs, recoloured to the element"); a profile with
            // none gets the ladder's species. Either way the roster is pinned clones in list order on every peer.
            IReadOnlyList<FaunaConfigurationSO> source = authored;
            if (source is not { Count: > 0 })
            {
                var asset = ElementLadderFaunaSO.Load();
                source = asset ? asset.Species : null;
            }
            if (source == null) return;
            for (int i = 0; i < source.Count; i++)
            {
                var species = source[i];
                if (!species || !species.FaunaPrefab)
                {
                    // Keep the slot so the sync's config index still lines up with the authored list.
                    _faunaRoster.Add(species);
                    continue;
                }
                var pinned = ElementLadderFaunaSO.PinnedTo(species, element);
                _ladderFauna.Add(pinned);
                _faunaRoster.Add(pinned);
            }
        }

        /// <summary>
        /// The Charge standard's wildlife (Garrett, 2026-12-09; <see cref="ChargeWildlifeSO"/>), and the Mass-Space
        /// standard's (<see cref="MassSpaceWildlifeSO"/>): in an arcade game either lists, the arena's species give way to the standard mix (or are followed by it, in a game whose
        /// arena creatures are a mechanic). Same gate as the ladder's (an arcade match with a mode controller, not an
        /// arena card) and the same synced input (the game mode), so every peer builds one roster.
        /// </summary>
        IReadOnlyList<FaunaConfigurationSO> ChargeWildlifeRoster(IReadOnlyList<FaunaConfigurationSO> arena)
        {
            if (gameData == null || gameData.IsArenaMatch) return arena;
            var mode = gameData.GameMode;
            // The Mass-Space standard (MassSpaceWildlifeSO, Garrett 2026-12-09) works the same way; a game is in one.
            WildlifeStandardSO wildlife = ChargeWildlifeSO.Load();
            if (!wildlife || !wildlife.AppliesTo(mode)) wildlife = MassSpaceWildlifeSO.Load();
            if (!wildlife || !wildlife.AppliesTo(mode)) return arena;
            if (!FindAnyObjectByType<MultiplayerMiniGameControllerBase>()) return arena;
            return wildlife.RosterFor(mode, arena);
        }

        /// <summary>The I4 rung's gate: an arcade match (a mode controller in the scene), not an arena card, at I4 or
        /// above, whose game names exactly one element.</summary>
        bool LadderFaunaApplies(out Element element)
        {
            element = Element.None;
            if (gameData == null || gameData.IsArenaMatch || gameData.SelectedIntensity == null) return false;
            if (!ElementLadder.HasFauna(gameData.SelectedIntensity.Value)) return false;
            if (!FindAnyObjectByType<MultiplayerMiniGameControllerBase>()) return false;
            if (!ModePreviewLibrarySO.TryGenres(gameData.GameMode, out element, out var secondary)) return false;
            return secondary == Element.None &&
                   element is Element.Mass or Element.Charge or Element.Space or Element.Time;
        }

        void DestroyLadderFauna()
        {
            for (int i = 0; i < _ladderFauna.Count; i++)
                if (_ladderFauna[i]) Destroy(_ladderFauna[i]);
            _ladderFauna.Clear();
        }
        GameObject membrane;
        GameObject nucleus;

        /// <summary>The cell's own spawned VISUALS, for a mode-side effect that changes how they LOOK and nothing else
        /// (<see cref="CellVisualTint"/>). Null until <c>SpawnVisuals</c> has run, or when the config has none. The
        /// boundary, the nucleus control radius and every gameplay read stay the cell's own.</summary>
        public CapsuleMembrane MembraneVisual => membrane ? membrane.GetComponentInChildren<CapsuleMembrane>() : null;
        public GameObject NucleusVisual => nucleus;
        public SnowChanger CytoplasmVisual => spawnedCytoplasm;
        GameObject environment;   // config-authored structural environment (lives/dies with the cell)

        // Optional target WORLD radius for the nucleus, requested by a mode (e.g. Astro League uses
        // the nucleus as its spherical play boundary). 0 = use the prefab/multiplier size as-is.
        // Cached so it survives the nucleus-spawn-vs-request ordering race (applied in SpawnVisuals).
        float _pendingNucleusWorldRadius;

        // Optional replacement MESH for the nucleus, requested by a mode that repurposes the nucleus as
        // a NON-spherical play boundary (Astro League's ricochet courts - box/octagon/etc.). The mesh
        // is already in world units (centered on origin), so the nucleus renders it at unit scale with
        // its existing material. Cached so it survives the same nucleus-spawn-vs-request ordering race.
        Mesh _pendingNucleusMesh;

        public float NucleusRadius => nucleus ? nucleus.transform.localScale.x : 0f;

        /// <summary>
        /// The nucleus control zone's WORLD radius - renderer-bounds derived, so it is correct
        /// regardless of the prefab mesh's base size, and it is the SAME number
        /// <see cref="IsInsideNucleus"/> tests against (unlike <see cref="NucleusRadius"/>, which
        /// is a raw localScale read). 0 when the cell has no nucleus.
        ///
        /// This is the canonical "size of this intensity's cell core": crystal placement and the
        /// cell-relative player spawn ring both measure off it, so they stay consistent with the
        /// nucleus the config actually spawned.
        /// </summary>
        public float NucleusWorldRadius =>
            _nucleusControlRadiusSqr > 0f ? Mathf.Sqrt(_nucleusControlRadiusSqr) : 0f;

        /// <summary>
        /// The nucleus marker's GEOMETRIC world radius — renderer-bounds derived like
        /// <see cref="NucleusWorldRadius"/>, but INDEPENDENT of whether the nucleus is a control
        /// zone. 0 only when the cell genuinely has no nucleus.
        ///
        /// The two differ exactly where <see cref="NucleusIsControlZone"/> is false: a mode that
        /// borrowed the nucleus as PLAY GEOMETRY (Astro League's court) collapses the control
        /// radius to 0 on purpose, so <see cref="NucleusWorldRadius"/> reports 0 while the marker
        /// is still very much there and still very much the size of the arena. Anything asking
        /// "how big is the core, in metres" — a soft boundary, a placement ring, a camera frame —
        /// wants THIS; anything asking "who owns this cell" wants the other one. Reading the
        /// control radius for a geometric question is the §25 mistake in reverse: instead of
        /// inheriting semantics with the geometry, you lose the geometry with the semantics.
        /// </summary>
        public float NucleusVisualWorldRadius { get; private set; }

        /// <summary>
        /// The config this cell HAS, or — before it has latched one — the config it WILL choose,
        /// when that is knowable without rolling dice. Null when it is not.
        ///
        /// <para>This is to <see cref="Config"/> what <see cref="ExpectedNucleusWorldRadius"/> is
        /// to <see cref="NucleusWorldRadius"/>, and it exists for the same reason: <c>Config</c>
        /// is not "this cell's configuration", it is "the configuration this cell has LATCHED",
        /// and it latches inside <c>AssignConfig</c>, which runs from <c>Initialize</c> on
        /// <c>OnInitializeGame</c> behind <c>InitDelayMs</c> (1000 ms). Every mode controller's
        /// <c>OnNetworkSpawn</c> beats that by a full second, so a controller reading
        /// <c>Config</c> to decide anything about its arena reads null and — if it only reads
        /// once — reads null forever. Skein shipped exactly that: no rings, in any match.</para>
        ///
        /// <para><b>It answers, or it says it cannot — it never guesses.</b> A
        /// <c>Random</c> cell returns null rather than rolling, because an unlatched roll is a
        /// DIFFERENT roll from the one <c>AssignConfig</c> will make and answering would be worse
        /// than declining. A client that cannot yet know its intensity
        /// (<see cref="IntensityChoiceReady"/>) likewise returns null; that is not a limitation
        /// for the callers here, because every one of them is server-side and the client
        /// RECEIVES what the server derived rather than deriving it too.</para>
        ///
        /// <para>Deliberately SILENT: it is a prediction, not a decision, so it leaves the
        /// misauthored-config-list warnings to <c>AssignConfig</c>, which is asked once. This is
        /// read per plant and per crystal through <see cref="ExpectedNucleusWorldRadius"/>.</para>
        /// </summary>
        public CellConfigDataSO ExpectedConfig
        {
            get
            {
                var latched = cellConfigData;
                if (latched) return latched;

                int count = ConfigCount;
                if (count == 0) return null;

                // A guest of a host-decided cell (the networked lava lamp) will be the HOST's config: the
                // pinned one if it has arrived, and no answer while it has not (Cell.ConfigReplication.cs).
                // This also keeps CoverBootWorld from covering a boot world this guest may never build.
                if (ConfigIndexOf(_hostConfigPin) >= 0) return _hostConfigPin;
                if (ComputeWaitsForHostConfig(FaunaNetworkSync.IsSimAuthority, HostDecidesConfig,
                        hasPin: false, _hostConfigWaitExpired))
                    return null;
                if (!IntensityChoiceReady || !WorldChoiceReady) return null;
                var world = PickedWorldConfig();
                if (world) return world;

                switch (cellTypeChoiceOptions)
                {
                    // An unrolled Random cell has no knowable answer - see above.
                    case CellTypeChoiceOptions.Random:
                        return count == 1 ? ConfigAt(0) : null;

                    case CellTypeChoiceOptions.IntensityWise:
                    {
                        if (gameData == null) return null;
                        int intensity = Mathf.Max(1, gameData.SelectedIntensity.Value);
                        return ConfigAt(Mathf.Clamp(intensity - 1, 0, count - 1));
                    }

                    case CellTypeChoiceOptions.CourseVariantWise:
                        return gameData == null
                            ? ConfigAt(0)
                            : ConfigAt(CourseVariantIndexFor(gameData.CourseVariant, count));

                    case CellTypeChoiceOptions.EnvironmentFree:
                    {
                        // ResolveBootIndex, not BootIndex: the warning belongs to the one site
                        // that is asked once (AssignConfig), and this property can be polled.
                        int i = ResolveBootIndex();
                        return ConfigAt(i < 0 ? 0 : i);
                    }

                    default:
                        return ConfigAt(0);
                }
            }
        }

        /// <summary>
        /// The world radius the nucleus HAS, or WILL have once <see cref="SpawnVisuals"/> runs —
        /// measured off the config's <c>NucleusPrefab</c> asset without instantiating anything.
        ///
        /// This exists because the vessel-spawn chain has to place things relative to the core
        /// LONG before the cell initializes: <c>Cell.Initialize</c> runs on <c>OnInitializeGame</c>,
        /// gated by <c>MultiplayerMiniGameControllerBase.InitDelayMs</c> (1000 ms), while vessels
        /// spawn at <c>preSpawnDelayMs</c> (200 ms) and AI spawn at <c>OnNetworkSpawn</c> (t≈0).
        /// Reading <see cref="NucleusWorldRadius"/> that early silently returns 0 — which is how
        /// the spawn ring first shipped placing players 40u from the cell CENTRE, deep inside the
        /// nucleus. Prefer this property for any placement decision made during the spawn chain.
        ///
        /// 0 when the cell has no nucleus configured, or when the config is not knowable yet
        /// (a multi-config cell that has not rolled) — callers must handle 0 rather than adding
        /// an offset to it.
        /// </summary>
        public float ExpectedNucleusWorldRadius
        {
            get
            {
                if (_nucleusControlRadiusSqr > 0f) return Mathf.Sqrt(_nucleusControlRadiusSqr);

                // Before AssignConfig, only a single-config cell has a knowable answer.
                //
                // NOT ExpectedConfig, deliberately - see its remarks. ExpectedConfig CAN answer
                // for a multi-config IntensityWise cell, and routing this through it would move
                // the spawn ring outward in the twelve shipped modes whose cells are
                // IntensityWise and whose scenes set arrangeSpawnPointsAroundCell. That is
                // arguably the fix this property was written for, and it is a play-tested
                // change to modes this branch was not asked to touch: the summary above states
                // the 0 as the contract, and callers are written against it.
                var cfg = cellConfigData;
                if (cfg == null && ConfigCount == 1) cfg = ConfigAt(0);
                if (cfg == null || cfg.NucleusPrefab == null) return 0f;

                return MeasurePrefabRadius(cfg.NucleusPrefab) * nucleusScaleMultiplier;
            }
        }

        /// <summary>
        /// The nucleus radius a cell built from <paramref name="config"/> would report through
        /// <see cref="ExpectedNucleusWorldRadius"/> at the shipped scale multiplier of 1 - for a
        /// caller with a config and no cell. The arcade card's scale model is that caller: it
        /// builds a gate race's course before any cell exists, and the course's inner wall is a
        /// multiple of this, so a model built at 0 would draw a different course from the one the
        /// tap flies. 0 when the config has no nucleus.
        /// </summary>
        public static float MeasureNucleusRadius(CellConfigDataSO config) =>
            config ? MeasurePrefabRadius(config.NucleusPrefab) : 0f;

        /// <summary>
        /// Max half-extent of a prefab ASSET's meshes about its root, at the authored scale — the
        /// asset-time counterpart of <see cref="RefreshNucleusControlRadius"/>'s
        /// <c>Renderer.bounds</c> read, and equal to it for a centred mesh.
        /// </summary>
        static float MeasurePrefabRadius(GameObject prefab)
        {
            if (prefab == null) return 0f;

            float best = 0f;
            var root = prefab.transform;
            foreach (var mf in prefab.GetComponentsInChildren<MeshFilter>(true))
            {
                var mesh = mf.sharedMesh;
                if (mesh == null) continue;

                var b = mesh.bounds;
                Vector3 ext = Vector3.Scale(b.extents, mf.transform.lossyScale);
                Vector3 centre = root.InverseTransformPoint(mf.transform.TransformPoint(b.center));

                best = Mathf.Max(best, Mathf.Abs(centre.x) + Mathf.Abs(ext.x));
                best = Mathf.Max(best, Mathf.Abs(centre.y) + Mathf.Abs(ext.y));
                best = Mathf.Max(best, Mathf.Abs(centre.z) + Mathf.Abs(ext.z));
            }
            return best;
        }

        /// <summary>
        /// The live cell bound to <paramref name="runtimeData"/>. <c>CellRuntimeDataSO.Cell</c> is
        /// assigned in <see cref="Initialize"/>, so it is null for the first second of a scene;
        /// the static registry is populated in <c>OnEnable</c> and is therefore usable immediately.
        /// </summary>
        public static Cell FindByRuntimeData(CellRuntimeDataSO runtimeData)
        {
            if (runtimeData == null) return null;
            if (runtimeData.Cell) return runtimeData.Cell;

            foreach (var c in ActiveCells)
                if (c && c.runtime == runtimeData) return c;

            return null;
        }
        public float MembraneRadius
        {
            get
            {
                if (!membrane) return 0f;
                if (membrane.TryGetComponent<CapsuleMembrane>(out var cm))
                    return cm.Radius;
                return membrane.transform.localScale.x;
            }
        }

        /// <summary>
        /// Radius used for mass SENSING - prism registration (<see cref="ContainsPosition"/>)
        /// and the density grids that fauna seek mass with. Defaults to the visual
        /// <see cref="MembraneRadius"/>, but a CellConfig can override it
        /// (<c>SenseRadiusOverride</c>) to sense across a larger arena than the membrane
        /// visual - e.g. the Skim Race track - so fauna find + seek mass track-wide instead
        /// of only inside the central bubble. Independent of the membrane so the visual /
        /// its baked animation are untouched. See Docs/ECOSYSTEM.md §7.2.
        /// </summary>
        public float SenseRadius
        {
            get
            {
                float over = cellConfigData != null ? cellConfigData.SenseRadiusOverride : 0f;
                return over > 0f ? over : MembraneRadius;
            }
        }

        public Dictionary<Domains, BlockCountDensityGrid> countGrids = new();
        public Dictionary<Domains, BlockVolumeDensityGrid> volumeGrids = new();
        readonly Dictionary<Domains, float> teamVolumes = new();
        readonly Dictionary<Domains, int> domainBlockCounts = new();

        readonly List<GameObject> spawnedLifeForms = new();
        // Prism → the domain it was REGISTERED under. RemoveBlock decrements the
        // grids/counts for the registration-time domain, not the prism's current
        // one - so steals / ChangeTeam between Add and Remove can't desync the
        // per-domain bookkeeping (the §2.3.1 phantom-count class of bug).
        readonly Dictionary<Prism, Domains> trackedBlocks = new();

        // Per-domain VOLUME accounting ("volume is the spine": trail, flora, AND
        // fauna bodies all add to the cell's mass regardless of source - fauna
        // bodies are volume-only and stay out of the targeting grids/counts above:
        // a forager swarm must not read as its own mass concentration, and fauna
        // bodies are not edible prey). Membership lives in the spatial index's
        // packed summation view (PrismCellData.CellId, written ONLY by
        // AddBlock/RemoveBlock below); sums are recomputed from live prism state
        // (cached volume + live Domain) on a short cadence via one Burst pass
        // (PrismSpatialIndex.SumCellVolumes), so growth, steals, and consumption
        // are all reflected without incremental-drift bookkeeping.
        readonly Dictionary<Domains, float> liveVolumeByDomain = new();
        readonly Dictionary<Domains, float> liveEnvVolumeByDomain = new();
        float liveVolumeTotal;
        float liveEnvVolumeTotal;

        // ------------------------------------------------------------------
        //  Nucleus control zone - "node control" lives INSIDE the nucleus.
        //  Per-domain ENVIRONMENT volume (trail + flora; fauna bodies excluded -
        //  a swimming school must not tip territorial control) inside the
        //  nucleus' world radius determines DominantDomain. Everything OUTSIDE
        //  the nucleus is the contested feeding ground: voraciously edible by
        //  herbivores of ANY domain and the only mass the targeting grids see.
        //  Cells with no nucleus (no NucleusPrefab) have no control zone and
        //  keep the legacy whole-cell behavior. See Docs/ECOSYSTEM.md §13.
        // ------------------------------------------------------------------
        readonly Dictionary<Domains, float> nucleusEnvVolumeByDomain = new();
        float liveExteriorEnvVolumeTotal;
        float _nucleusControlRadiusSqr;

        // Prisms actually registered in the targeting grids. Interior (nucleus)
        // prisms are volume/count-tracked but never grid-tracked - fauna must not
        // be led to mass they cannot eat - so RemoveBlock has to know which
        // prisms the grids really hold (the nucleus radius can change between
        // Add and Remove; re-deriving membership would desync bucket counts).
        // Grid-registered prisms → the POSITION their grid entries were filed at. The value is
        // what keeps Add/Remove symmetric for mass that MOVES (the Ark's hull, gyroid bonding):
        // AddBlock files the four density grids at the position read at add time, so RemoveBlock
        // must decrement at that SAME position — reading transform.position again at remove time
        // decrements whichever bucket the prism has wandered into, leaving a permanent phantom
        // count in the bucket it was actually filed under (and lets a destroyed ref, whose
        // transform is unreadable, skip grid removal entirely — the same leak from another door).
        readonly Dictionary<Prism, Vector3> gridTracked = new();

        // Server-replicated dominant domain (CellNetworkSync, client side only).
        // Fauna spawn color must match the server's scored control read, so on
        // networked clients the replicated value overrides the locally-computed
        // one (client-local trail reconstruction can drift near the boundary).
        Domains? _replicatedDominantDomain;

        // Server-replicated authored starting controller (CellNetworkSync, client side only) - see
        // StartingController. Unlike the dominant pin it survives a config swap: the server's
        // mirror re-sends it within one interval, and a stale value can only be read while the
        // swapped-in cell has no leader yet.
        Domains? _replicatedStartingController;
        float _nextVolumeRecomputeAt = float.NegativeInfinity;
        const float VolumeRecomputeIntervalSeconds = 0.25f;

        // ---- Burst volume recompute state ----
        // The recompute is one CellVolumeSumJob pass over the spatial index's
        // packed summation view (slot order Jade/Ruby/Gold/Blue, matching
        // s_volumeDomainSlots), published atomically into the dictionaries above.
        // Scheduled on a WORKER thread against the index's snapshot
        // (TryScheduleCellVolumeSum) and harvested on a later read - the
        // main-thread cost per recompute is the snapshot memcpy, whether or not
        // the job executes Burst-compiled (the sync .Run() variant read ~6 ms in
        // editor captures where Burst wasn't applied). Replaces the managed
        // 8000-prisms-per-frame slice, whose per-entry object-graph cost made
        // every recompute a ~10 ms reader-attributed frame spike at high prism
        // counts (Docs/archive/PERFORMANCE_LOG_2026.md).
        static readonly Domains[] s_volumeDomainSlots = { Domains.Jade, Domains.Ruby, Domains.Gold, Domains.Blue };

        /// <summary>The three playable domains, hoisted to a static. These used to be
        /// built as a fresh <c>Domains[3]</c> inside AddBlock / RemoveBlock — i.e. a
        /// managed allocation on the per-prism CREATION and per-prism DEATH paths, so a
        /// 2,400-death AOE frame allocated 2,400 throwaway arrays inside the spatial
        /// index's UnbindCell. Same list, no garbage.</summary>
        static readonly Domains[] s_playableDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };

        /// <summary>Dominant-domain scan order — playable domains first, Blue (the
        /// "no team" sentinel) last. Hoisted for the same reason: DominantDomain is a
        /// hot read (phase ladder, HUD, fauna spawning), not a once-per-round one.</summary>
        static readonly Domains[] s_dominantScanOrder = { Domains.Jade, Domains.Ruby, Domains.Gold, Domains.Blue };
        static readonly ProfilerMarker s_volumeSumMarker = new("Cell.VolumeSum");
        NativeArray<float> _volumeSumNative;
        JobHandle _volumeSumHandle;
        bool _volumeSumPending;

        // Identity in the summation view. Assigned once per Cell instance (never
        // reused within a session) so a stale binding from a destroyed cell can
        // never leak into another cell's sums. 0 = not yet assigned.
        static short s_nextVolumeCellId = 1;
        short _volumeCellId;

        SnowChanger spawnedCytoplasm;

        /// <summary>This cell's cytoplasm (its drifting shard field), or null: a satellite, a config with
        /// no cytoplasm, or before the bootstrap spawned it. Dying spindles add their shards to it.</summary>
        public SnowChanger Cytoplasm => spawnedCytoplasm;

        // ---------------------------------------------------------------------
        // Static spatial registry. Pooled prefab-spawned objects (trail prisms)
        // use this to find their containing cell - they have no scene identity
        // to wire a CellRuntimeDataSO into, and the per-prefab-asset alternative
        // breaks in multi-cell scenes where one prefab would need to point at
        // every cell's runtime SO at once.
        // ---------------------------------------------------------------------
        static readonly List<Cell> ActiveCells = new();

        // OnEnable/OnDisable keep the registry balanced across a clean play exit; the reset
        // covers the unclean one (a crash mid-play) and restarts the id counter so the short
        // can never wrap into PrismSpatialIndex's 0/-1 sentinels across many sessions.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            ActiveCells.Clear();
            s_nextVolumeCellId = 1;
        }

        /// <summary>
        /// Read-only view of the enabled cells in the scene. Exposed for read-only
        /// diagnostics (e.g. <see cref="EcosystemPerfProbe"/> summing prisms + live
        /// fauna across cells); do not mutate or cache across frames.
        /// </summary>
        public static IReadOnlyList<Cell> ActiveCellsSnapshot => ActiveCells;

        /// <summary>
        /// The enabled cell whose membrane contains <paramref name="position"/>,
        /// or null when the position is in open space. O(cells-in-scene) - call
        /// at object lifecycle points (spawn/destroy), not per frame.
        /// </summary>
        /// <param name="sceneCellsOnly">Skip satellites (preview arenas, Arkway traversal
        /// cells). A caller that wants the SCENE'S cell — the one to revert, swap or return
        /// home to — must not be handed a satellite that happens to be closer.</param>
        public static Cell FindCellContaining(Vector3 position, bool sceneCellsOnly = false)
        {
            for (int i = 0; i < ActiveCells.Count; i++)
            {
                var c = ActiveCells[i];
                if (!c || (sceneCellsOnly && c.IsSatellite)) continue;
                if (c.ContainsPosition(position))
                    return c;
            }
            return null;
        }

        /// <summary>
        /// The enabled cell whose transform is closest to <paramref name="position"/>,
        /// or null if no cells are active. Distance is centre-to-point; ties resolve
        /// in iteration order. Useful as a fallback for HUDs that need *a* cell to
        /// read state from when the player isn't inside any (e.g. Menu_Main's
        /// orbital camera, between-cell transit).
        /// </summary>
        public static Cell FindNearestActiveCell(Vector3 position, bool sceneCellsOnly = false)
        {
            Cell best = null;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < ActiveCells.Count; i++)
            {
                var c = ActiveCells[i];
                if (!c || (sceneCellsOnly && c.IsSatellite)) continue;
                float d = (c.transform.position - position).sqrMagnitude;
                if (d < bestSqr) { bestSqr = d; best = c; }
            }
            return best;
        }

        CellPhase phase = CellPhase.Calm;

        /// <summary>
        /// Live count of unique prisms tracked through Add/RemoveBlock. Read-only signal
        /// for systems that respond to prism load (e.g., LightFaunaManager scales its
        /// fauna population with this so consumption keeps pace with growth, and the
        /// phase system gates flora and fauna behavior on it).
        /// </summary>
        public int LiveBlockCount => trackedBlocks.Count;

        /// <summary>
        /// The shared runtime SO this cell writes to. Read-only handle for residents that
        /// need to raise its events through their host cell (e.g. Fauna's hearts-changed
        /// poke) — more reliable than a per-prefab CellRuntimeDataSO wire, which several
        /// fauna prefabs author as null or dangling.
        /// </summary>
        public CellRuntimeDataSO RuntimeData => runtime;

        /// <summary>
        /// Live leader by per-domain prism VOLUME - "volume is the spine" (locked
        /// invariant). NODE CONTROL IS THE NUCLEUS: when this cell has a nucleus
        /// control zone, only the ENVIRONMENT volume INSIDE the nucleus counts -
        /// lay your mass through the core to claim the cell; the exterior is the
        /// fauna's feeding ground and never sways control. Cells without a nucleus
        /// keep the legacy whole-cell read. On networked clients the server's
        /// replicated answer (CellNetworkSync) overrides the local compute so
        /// fauna spawn color always matches the scored control. Returns
        /// <see cref="Domains.Blue"/> (the "no team" sentinel) when the deciding
        /// volume is empty. Ties resolve in fixed order (Jade > Ruby > Gold > Blue).
        /// </summary>
        public Domains DominantDomain
        {
            get
            {
                if (_replicatedDominantDomain.HasValue)
                    return _replicatedDominantDomain.Value;

                EnsureVolumeFresh();
                var source = HasNucleusControlZone ? nucleusEnvVolumeByDomain : liveVolumeByDomain;
                Domains leader = Domains.Blue;
                float leaderVolume = 0f;
                foreach (var d in s_dominantScanOrder)
                {
                    if (!source.TryGetValue(d, out float v)) continue;
                    if (v > leaderVolume)
                    {
                        leader = d;
                        leaderVolume = v;
                    }
                }
                return leader;
            }
        }

        /// <summary>
        /// True when this cell has a spawned nucleus with a measurable world radius -
        /// the node-control zone. Without one (no NucleusPrefab in the CellConfig)
        /// control and edibility keep their legacy whole-cell semantics.
        /// </summary>
        public bool HasNucleusControlZone => _nucleusControlRadiusSqr > 0f;

        /// <summary>True when <paramref name="position"/> is inside the nucleus control zone (always false without one).</summary>
        public bool IsInsideNucleus(Vector3 position) =>
            _nucleusControlRadiusSqr > 0f &&
            (position - NucleusCentre).sqrMagnitude <= _nucleusControlRadiusSqr;

        Vector3? _movedNucleusCentre;

        /// <summary>The nucleus's world centre: the cell's own, unless a mode moved it (<see cref="MoveNucleus"/>).</summary>
        public Vector3 NucleusCentre => _movedNucleusCentre ?? transform.position;

        /// <summary>
        /// Carry the nucleus, its look and its control zone, to <paramref name="worldCentre"/>. For a mode whose nucleus
        /// travels (Hotseat); call it on every peer. The cell, its membrane and its mass stay where they are.
        /// </summary>
        public void MoveNucleus(Vector3 worldCentre)
        {
            _movedNucleusCentre = worldCentre;
            if (nucleus) nucleus.transform.position = worldCentre;
        }

        /// <summary>
        /// The domain holding the nucleus claim right now. False when the cell has no
        /// nucleus control zone OR nobody has laid environment mass inside it yet -
        /// distinct from <see cref="ControllingDomain"/>, which falls back through
        /// gameData so fauna always get a spawn color. Scoring systems (Brood Rush)
        /// read THIS so an unclaimed nucleus never awards a fallback-team point.
        /// </summary>
        public bool TryGetNucleusClaim(out Domains claimant)
        {
            claimant = Domains.Blue;
            if (!HasNucleusControlZone) return false;
            claimant = DominantDomain;
            return claimant != Domains.Blue;
        }

        /// <summary>
        /// The herbivore diet rule, spatialized. With a nucleus control zone: mass
        /// OUTSIDE the nucleus is voraciously edible by any herbivore REGARDLESS of
        /// domain (the exterior is the contested feeding ground - extends the Boid
        /// forager's existing any-domain grazing to all herbivores), while mass
        /// INSIDE the nucleus is the territorial claim and is never fauna-consumed
        /// (players contest it with abilities and by out-laying volume). Without a
        /// nucleus zone the legacy rule stands: herbivores eat opposing-domain mass.
        /// </summary>
        public bool IsPreyForHerbivore(Vector3 position, Domains faunaDomain, Domains preyDomain)
        {
            // Containment first: a PENNED brood cannot reach the world outside its pen, so
            // nothing out there is food no matter whose domain it wears. Cleave's cage starts
            // contained - the brood is visibly penned inside and will eat the trail of any
            // vessel that ventures IN (that is the whole point of respecting the cage), but it
            // cannot touch the match going on outside. The 25% release clears the radius and
            // the ordinary rules below resume.
            if (FaunaContainmentRadius > 0f && !IsInsideFaunaContainment(position))
                return false;

            // The path corridor (Switchback): mass on the course is never fauna food.
            if (_faunaCorridor.IsActive && _faunaCorridor.Contains(position))
                return false;

            if (SparesOwnMass(faunaDomain, preyDomain)) return false;

            if (HasNucleusControlZone)
                return !IsInsideNucleus(position);
            return preyDomain != faunaDomain;
        }

        /// <summary>
        /// A PACIFIED world (the Ark escort; Garrett, 2026-10-31: a squad that takes a world's territory pacifies it, and
        /// its fauna then help protect the Ark): this domain's fauna do not graze this domain's mass anywhere in the cell,
        /// the nucleus exterior included. Null (every other cell) keeps the diet as it was. Set ONLY by
        /// <c>ArkEscortRun.TryPacify</c>, together with <see cref="SetModeControlOverride"/> (which re-colours the live
        /// swarm and pins the spawn colour), so a pacified world's one fauna colour is the squad's and its creatures eat only
        /// other domains' mass. Symmetric (it names a domain, not the Ark). Recorded in Docs/ECOSYSTEM.md section 0.
        /// </summary>
        public Domains? SparedDomain { get; set; }

        /// <summary>True when a pacified world spares <paramref name="preyDomain"/>'s mass from its own fauna.</summary>
        public bool SparesOwnMass(Domains eaterDomain, Domains preyDomain) =>
            SparedDomain is { } spared && preyDomain == spared && eaterDomain == spared;

        /// <summary>
        /// Radius (world units, centred on the cell) the cell's fauna are penned inside, or 0
        /// for no containment - the default, and what every biome that is not a mode's pen
        /// uses. While set: mass outside is not prey (<see cref="IsPreyForHerbivore"/>) and
        /// every creature's goal is clamped inside (<see cref="ClampToFaunaContainment"/>).
        ///
        /// This is a spatial DIET + STEERING rule, not a wall: nothing is teleported and no
        /// collider is added, so a creature can still drift out on its own momentum - it just
        /// has no reason to and nothing to eat there. Cleave sets it to the cage's shell
        /// radius while the cage is sealed and clears it on the first release.
        /// </summary>
        public float FaunaContainmentRadius { get; set; }

        /// <summary>
        /// The INNER wall of the same pen, or 0 for none (the default, and every biome that is
        /// not a mode's pen). While set, the sphere of this radius around the cell centre is
        /// OUT of bounds: mass inside it is not prey and every fauna goal is pushed back out to
        /// it - the exact mirror of <see cref="FaunaContainmentRadius"/>, on the exact same two
        /// rules (diet + steering), so together they express an annulus at the CELL level the way
        /// <c>FaunaConfigurationSO.BandInner/BandOuterRadius</c> expresses one per SPECIES.
        ///
        /// The band already proved the annulus; the cell pen already proved runtime control. This
        /// is the missing quadrant - the annulus a MODE can open and close while the match runs -
        /// and it exists because Astro League wanted its creatures waiting outside the court and
        /// invading it only once the pitch silts up. The mode drives it off the cell's OWN volume
        /// phase ladder (Calm = closed, Restless+ = open), so "the arena is getting crowded" is
        /// read from the spine rather than from a new signal invented for the mode.
        ///
        /// Same contract as every other pen (Docs/ECOSYSTEM.md §22.2b): a spatial DIET + STEERING
        /// rule, never a wall. Nothing is teleported, no collider is added, nothing is culled for
        /// crossing it - a creature can still drift in on its own momentum, it just has no reason
        /// to and nothing to eat there.
        /// </summary>
        public float FaunaExclusionRadius { get; set; }

        readonly FaunaCorridor _faunaCorridor = new();

        /// <summary>
        /// The path corridor, or inactive (every biome but a race mode that sets one): a tube round a course's
        /// gate-to-gate path the cell's fauna keep out of - born outside it, goals pushed out of it, mass in it not prey
        /// (<see cref="FaunaCorridor"/>). Same diet + steering contract as the radii above, never a wall.
        /// </summary>
        public FaunaCorridor FaunaPathCorridor => _faunaCorridor;

        /// <summary>True when any fauna pen (outer, inner or path corridor) is set - the spawn sites' one gate.</summary>
        public bool HasFaunaPen => FaunaContainmentRadius > 0f || FaunaExclusionRadius > 0f || _faunaCorridor.IsActive;

        /// <summary>
        /// Sets the path corridor (<paramref name="radius"/> 0 or an empty path clears it), takes the mass inside it out of
        /// the targeting grids (<see cref="IsTargetable"/>), and re-steers every live creature through the clamped
        /// <see cref="Fauna.Goal"/> setter, so fauna already in the cell leave the path.
        /// </summary>
        public void SetFaunaPathCorridor(IReadOnlyList<Vector3> path, float radius, bool closed, float goalStandoff = 0f)
        {
            _faunaCorridor.Set(path, radius, closed, goalStandoff);
            RefileForCorridor();
            for (int i = 0; i < liveFauna.Count; i++)
            {
                var f = liveFauna[i];
                if (f) f.Goal = f.Goal;
            }
        }

        public void ClearFaunaPathCorridor()
        {
            if (!_faunaCorridor.IsActive) return;
            _faunaCorridor.Clear();
            RefileForCorridor();
        }

        /// <summary>
        /// True when the pen currently holds edible mass - i.e. somebody flew in and laid trail.
        /// Sampled on the PHASE tick (not per frame) through the canonical spatial index
        /// (Docs/SPATIAL_INDEX.md), never a physics query, and only while a pen exists.
        ///
        /// The pen radius deliberately sits inside the cage shell, so the cage's own bars - the
        /// shielded ones AND the unshielded danger traps - are outside it and can never register
        /// as an intruder. Shielded mass is filtered anyway (it is not food), which also keeps a
        /// player's own shielded prisms from tripping it.
        /// </summary>
        public bool HasPreyInsideFaunaContainment
        {
            get
            {
                if (FaunaContainmentRadius <= 0f) return false;
                if (Time.time < _nextContainmentProbeAt) return _containmentHasPrey;
                _nextContainmentProbeAt = Time.time + ContainmentProbeIntervalSeconds;

                _containmentProbe.Clear();
                var index = PrismSpatialIndex.Instance;
                _containmentHasPrey = false;
                if (index == null) return false;

                index.QuerySphere(transform.position, FaunaContainmentRadius, _containmentProbe);
                for (int i = 0; i < _containmentProbe.Count; i++)
                {
                    var p = _containmentProbe[i];
                    if (!p || IsInedibleShield(p)) continue;   // an inedible shield is not food, so not an intruder
                    _containmentHasPrey = true;
                    break;
                }
                _containmentProbe.Clear();
                return _containmentHasPrey;
            }
        }

        // Reused buffer + cadence for the pen's intruder probe - one Burst sphere query per
        // interval, shared across every reader in the frame.
        static readonly List<Prism> _containmentProbe = new();
        const float ContainmentProbeIntervalSeconds = 0.4f;
        float _nextContainmentProbeAt = float.NegativeInfinity;
        bool _containmentHasPrey;

        /// <summary>
        /// True when <paramref name="position"/> is inside the cell's fauna pen - i.e. within
        /// <see cref="FaunaContainmentRadius"/> AND outside <see cref="FaunaExclusionRadius"/>.
        /// Always true for the biomes that author neither, which is all of them except a mode's
        /// pen, so the common path is two compares against zero.
        /// </summary>
        public bool IsInsideFaunaContainment(Vector3 position)
        {
            float sqr = (position - transform.position).sqrMagnitude;
            if (FaunaContainmentRadius > 0f && sqr > FaunaContainmentRadius * FaunaContainmentRadius)
                return false;
            if (FaunaExclusionRadius > 0f && sqr < FaunaExclusionRadius * FaunaExclusionRadius)
                return false;
            return true;
        }

        /// <summary>
        /// Pulls a fauna goal back into the pen: in past the outer wall
        /// (<see cref="FaunaContainmentRadius"/>) and out past the inner one
        /// (<see cref="FaunaExclusionRadius"/>). Returns the point unchanged when there is no pen
        /// or the goal already sits in it, so the common path costs one compare.
        ///
        /// <paramref name="selfPosition"/> resolves the one degenerate case: a goal AT the centre
        /// is the ecology's "nothing sensed" answer, not a destination, and it has no outward
        /// radial to push along. Pass the creature's own position (every steering caller has it)
        /// and it mills where it already is instead of the whole population collapsing onto one
        /// point on the inner wall - the same reasoning as <c>Fauna.ClampToBand</c>.
        /// </summary>
        public Vector3 ClampToFaunaContainment(Vector3 goal, Vector3? selfPosition = null)
        {
            var sphere = ClampToFaunaSphere(goal, selfPosition);
            return _faunaCorridor.IsActive ? _faunaCorridor.PushOut(sphere, selfPosition) : sphere;
        }

        Vector3 ClampToFaunaSphere(Vector3 goal, Vector3? selfPosition)
        {
            bool hasOuter = FaunaContainmentRadius > 0f;
            bool hasInner = FaunaExclusionRadius > 0f;
            if (!hasOuter && !hasInner) return goal;

            Vector3 centre = transform.position;
            Vector3 offset = goal - centre;
            float d = offset.magnitude;

            if ((!hasOuter || d <= FaunaContainmentRadius) && (!hasInner || d >= FaunaExclusionRadius))
                return goal;

            if (d <= 0.0001f)
            {
                // Only reachable with an INNER wall (a centre goal is already legal under an outer
                // wall alone): fall back to the creature's own outward radial so an unfed population
                // mills where it is instead of every member collapsing onto one point on the wall.
                offset = (selfPosition ?? centre) - centre;
                d = offset.magnitude;
                if (d <= 0.0001f) return centre + Vector3.up * FaunaExclusionRadius;
            }

            float lo = hasInner ? FaunaExclusionRadius : 0f;
            float hi = hasOuter ? FaunaContainmentRadius : float.PositiveInfinity;
            if (lo > hi) lo = hi; // a pen squeezed shut collapses onto the outer wall, never inverts
            return centre + offset / d * Mathf.Clamp(d, lo, hi);
        }

        /// <summary>
        /// True while the targeting grids hold any environment mass - with a nucleus
        /// zone that means EXTERIOR mass (interior prisms are never grid-tracked).
        /// Fauna use this to hunt the feeding ground even at Calm ("voracious").
        /// </summary>
        public bool HasSensedExteriorMass => gridTracked.Count > 0;

        /// <summary>
        /// Client-side hook for <see cref="CellNetworkSync"/>: pins DominantDomain to
        /// the server's replicated answer so spawn color and control UI can't drift
        /// from the scored value. Pass null (server / single-player) to clear.
        /// </summary>
        public void SetReplicatedDominantDomain(Domains? domain) => _replicatedDominantDomain = domain;

        /// <summary>
        /// SERVER-side hook for a game mode that defines "control" by its own scored rule
        /// rather than by laid volume - the same authority move Brood Rush makes when it
        /// says node control IS the nucleus, expressed here as a pin instead of a
        /// different volume source. Cleave uses it: the cell's controlling domain is the
        /// team currently leading the cage-destruction race, so the fauna wave that hatches
        /// wears the leader's colour and the untouched legacy herbivore diet (eat
        /// opposing-domain mass) points the swarm at every trailing team's trails. No
        /// bespoke fauna targeting exists anywhere - the diet rule was already this.
        ///
        /// Writes the same field the client-side replication pin uses, and that is
        /// deliberate: only ONE side ever writes it (the mode on the server, where
        /// <see cref="CellNetworkSync"/> deliberately skips its own writes; CellNetworkSync
        /// on clients, mirroring the server's already-pinned answer). So a mode pin
        /// replicates to every peer through the existing phase/domain sync for free.
        ///
        /// Re-colours the LIVE swarm as well as the next wave - the no-domain-asymmetry
        /// invariant says a cell's fauna are the CONTROLLER's fauna, and letting the
        /// standing swarm keep a deposed team's colour would leave two fauna colours in
        /// one cell. Doing it inside this setter is what keeps the two from drifting.
        /// Pass null to release the pin.
        /// </summary>
        public void SetModeControlOverride(Domains? domain)
        {
            _replicatedDominantDomain = domain;

            if (!domain.HasValue || domain.Value == Domains.Blue) return;

            // Re-colour UNCONDITIONALLY - deliberately not gated on "the value changed".
            // On a client both writers touch this field: CellNetworkSync's replication
            // callback (which does NOT re-colour) and this setter, and the NetworkVariable
            // delta can land BEFORE the mode's RPC. An equality early-return would then see
            // the field already correct and skip the swarm, leaving that client's creatures
            // wearing the deposed team's colour - hunting the wrong trails - for the rest of
            // the match. Callers only invoke this on control TRANSITIONS and the loop is
            // O(live fauna) (tens), so paying it every call is the cheap side of the trade.
            for (int i = 0; i < liveFauna.Count; i++)
            {
                var f = liveFauna[i];
                if (f) f.SetTeam(domain.Value);
            }
        }

        /// <summary>
        /// Is this cell's nucleus a NODE-CONTROL ZONE (the default, true), or is it merely
        /// PLAY GEOMETRY a mode has repurposed?
        ///
        /// The invariant "node control is the nucleus" makes the nucleus interior a territorial
        /// claim and a fauna SANCTUARY - <see cref="IsPreyForHerbivore"/> refuses to feed anything
        /// inside it, and <see cref="DominantDomain"/> reads only the volume laid in there. That is
        /// exactly right for a cell whose nucleus is a core somebody contests.
        ///
        /// It is exactly WRONG for a mode that borrowed the nucleus as its playfield boundary.
        /// Astro League morphs the nucleus into its whole ricochet court
        /// (<see cref="SetNucleusMesh"/>), which made the control radius the court's circumscribing
        /// radius - so every prism in the match was "inside the nucleus", nothing on the pitch was
        /// ever food, and the mode's trail-grazing food web could not remove a single prism no
        /// matter how it was tuned. The arena silted up and the fauna starved beside it.
        ///
        /// Setting this false says "this nucleus is a wall, not a claim": the control zone
        /// collapses to nothing and the cell falls back to its whole-cell semantics exactly as if
        /// no NucleusPrefab were authored - herbivores eat opposing-domain mass anywhere,
        /// DominantDomain reads the whole cell. It does not relitigate the invariant; it declares
        /// that this cell has no control zone, which is a state the ecology already supports.
        /// </summary>
        public bool NucleusIsControlZone
        {
            get => _nucleusIsControlZone;
            set
            {
                if (_nucleusIsControlZone == value) return;
                _nucleusIsControlZone = value;
                RefreshNucleusControlRadius();
            }
        }
        bool _nucleusIsControlZone = true;

        /// <summary>
        /// Staged fauna release: a species may seed only when its
        /// <see cref="FaunaConfigurationSO.ReleaseTier"/> is at or below this value.
        /// Defaults to <see cref="int.MaxValue"/> ("everything released"), and every
        /// existing config authors tier 0, so no shipped biome changes behaviour.
        ///
        /// Cleave holds the cage's brood at -1 (nothing released) until the leader
        /// cracks 25% of the target, then 0 (the grazer swarm), then 1 at 50% (the
        /// predator joins). Gating PRODUCTION is explicitly allowed by the conserved-mass
        /// law - not creating mass is fine, aging it out is not.
        /// </summary>
        public int FaunaReleaseTier { get; set; } = int.MaxValue;

        // ------------------------------------------------------------------
        //  Live volume - the spine. Recomputed from live prism state on a short
        //  cadence (growth animates continuously, so event-driven deltas would
        //  drift). The recompute is ONE Burst pass over the spatial index's packed
        //  summation view (PrismSpatialIndex.SumCellVolumes) and publishes
        //  atomically - the previous managed slice loop over the prism object
        //  graph (null-check + CachedVolume + trackedBlocks lookup +
        //  transform.position per prism, 8000/frame) cost whoever read volume on
        //  a stale tick ~10 ms per slice frame at high prism counts; the Burst
        //  scan is ~0.1-0.3 ms for the same population (the LodClassifyJob
        //  collapse, applied to volume). Reader-driven, at most once per interval.
        // ------------------------------------------------------------------

        void EnsureVolumeFresh()
        {
            // Harvest the async pass scheduled on an earlier read. IsCompleted
            // avoids ever blocking the main thread on the job - readers keep the
            // previously published sums until the worker is done (typically the
            // next frame; the tolerance the 0.25s cadence already declares).
            if (_volumeSumPending && _volumeSumHandle.IsCompleted)
            {
                _volumeSumHandle.Complete(); // required handshake; no-op wait
                _volumeSumPending = false;
                PublishVolumeSums();
            }

            if (Time.time < _nextVolumeRecomputeAt) return;
            if (_volumeSumPending) return; // previous pass still crunching

            var index = PrismSpatialIndex.Instance;
            if (index == null || !index.IsAvailable) return; // no index (tooling scene) - keep published sums, retry next read

            if (!_volumeSumNative.IsCreated)
                _volumeSumNative = new NativeArray<float>(PrismSpatialIndex.CellVolumeResultCount, Allocator.Persistent);

            using (s_volumeSumMarker.Auto())
            {
                if (!index.TryScheduleCellVolumeSum(_volumeCellId, transform.position, _nucleusControlRadiusSqr,
                        _volumeSumNative, out _volumeSumHandle))
                    return;
                _macroFauna.Latch();   // round 11f: the macro ledger as of THIS index snapshot (counted once, never twice)
                _volumeSumPending = true;
                _nextVolumeRecomputeAt = Time.time + VolumeRecomputeIntervalSeconds;
            }
        }

        /// <summary>
        /// Atomic publish of a completed volume pass. Slot order matches
        /// s_volumeDomainSlots (Jade/Ruby/Gold/Blue) on both sides. The job already
        /// folds the no-nucleus case into ExteriorEnvVolumeTotal (== env total),
        /// the legacy opposing-domain prey math's else-branch.
        /// </summary>
        void PublishVolumeSums()
        {
            for (int i = 0; i < PrismSpatialIndex.CellDomainSlotCount; i++)
            {
                liveVolumeByDomain[s_volumeDomainSlots[i]] = _volumeSumNative[PrismSpatialIndex.CellVolumeBySlot + i]
                                                             + (float)_macroFauna.Latched(i);
                liveEnvVolumeByDomain[s_volumeDomainSlots[i]] = _volumeSumNative[PrismSpatialIndex.CellEnvVolumeBySlot + i];
                nucleusEnvVolumeByDomain[s_volumeDomainSlots[i]] = _volumeSumNative[PrismSpatialIndex.CellNucleusEnvVolumeBySlot + i];
            }
            liveVolumeTotal = _volumeSumNative[PrismSpatialIndex.CellVolumeTotal] + (float)_macroFauna.LatchedTotal;
            liveEnvVolumeTotal = _volumeSumNative[PrismSpatialIndex.CellEnvVolumeTotal];
            liveExteriorEnvVolumeTotal = _volumeSumNative[PrismSpatialIndex.CellExteriorEnvVolumeTotal];
        }

        // ------------------------------------------------------------------
        //  VIRTUAL fauna body mass (round 11a, Docs/SWARM_FAUNA.md §19.1).
        //  A swarm member that is only data is a PrismSpatialIndex VIRTUAL entry,
        //  so the Burst pass above sums its body exactly where a fauna body prism
        //  lands - volume-only (EnvMass 0): the all-source per-domain volume and
        //  the total, never the environment / nucleus / exterior sums. Round 8's
        //  per-source aggregate (SetVirtualVolume) is retired with it: a member
        //  whose proxy body is a registered prism has its virtual entry
        //  SUSPENDED, which the sum job skips, so nothing counts twice.
        // ------------------------------------------------------------------

        /// <summary>
        /// Binds a VIRTUAL index entry (a data-only fauna body) to this cell's summation view as volume-only fauna
        /// mass in <paramref name="domain"/>. The virtual-entry counterpart of the binding <see cref="AddBlock"/>
        /// writes for a registered fauna body prism - this cell stays the single writer of its own bindings. Re-call
        /// to re-attribute the domain; <see cref="PrismSpatialIndex.Unregister"/> releases it.
        /// </summary>
        public void BindVirtualMass(int spatialIndexId, Domains domain)
        {
            if (spatialIndexId < 0) return;
            if (_volumeCellId == 0) _volumeCellId = s_nextVolumeCellId++;
            PrismSpatialIndex.Instance?.SetCellBinding(spatialIndexId, _volumeCellId, false, domain);
        }

        // ------------------------------------------------------------------
        //  MACRO fauna mass + the soil (round 11f, Docs/ECOLOGY_LOD.md §4).
        //  A population collapsed to a macro state either keeps its virtual
        //  entries (the swarm: its frozen formation is still in the index) or
        //  releases them and books the same body volume here, in the same call.
        //  The ledger is latched with each index snapshot (see EnsureVolumeFresh)
        //  so LiveVolume and the phase ladder read one number either way.
        // ------------------------------------------------------------------

        readonly MacroFaunaLedger _macroFauna = new();

        /// <summary>
        /// Books (+) or releases (-) fauna body volume held by a MACRO population in <paramref name="domain"/>. Call it in
        /// the same frame the population releases (or re-registers) the matching index entries.
        /// </summary>
        public void BookMacroFaunaVolume(Domains domain, double volume)
        {
            int slot = System.Array.IndexOf(s_volumeDomainSlots, domain);
            if (slot >= 0) _macroFauna.Book(slot, volume);
        }

        /// <summary>Body volume currently held by macro populations (all domains), as booked now (not latched).</summary>
        public double MacroFaunaVolume => _macroFauna.LiveTotal;

        /// <summary>
        /// The soil: volume fauna metabolism burned and stomach overflow returned (Fauna's conserved stomach, round 11f).
        /// A ledger bucket - the seam nutrient-limited flora growth would draw from (research N -> F); nothing in the
        /// game draws from it yet, because flora growth here is phase-driven, not nutrient-driven.
        /// </summary>
        public double SoilNutrientVolume { get; private set; }

        public void DepositSoilNutrient(float volume)
        {
            if (volume > 0f) SoilNutrientVolume += volume;
        }

        /// <summary>
        /// Drops all volume accounting - published sums and the recompute timer -
        /// so a cleared cell reads as empty immediately instead of serving a
        /// pre-reset snapshot until the next recompute.
        /// </summary>
        void ResetVolumeAccounting()
        {
            _nextVolumeRecomputeAt = float.NegativeInfinity; // resum on next read
            // Discard (never publish) an in-flight pass - it summed pre-reset
            // state. Complete() first: the results array is about to be re-used
            // by the next scheduled job.
            if (_volumeSumPending)
            {
                _volumeSumHandle.Complete();
                _volumeSumPending = false;
            }
            liveVolumeByDomain.Clear();
            liveEnvVolumeByDomain.Clear();
            nucleusEnvVolumeByDomain.Clear();
            liveVolumeTotal = 0f;
            liveEnvVolumeTotal = 0f;
            liveExteriorEnvVolumeTotal = 0f;
            _macroFauna.Clear();   // the reset also destroys every population that booked into it
        }

        /// <summary>
        /// Total live prism volume in this cell - ALL prisms (trail, flora, fauna
        /// bodies). THE phase-ladder measure ("volume is the spine").
        /// </summary>
        public float LiveVolume
        {
            get { EnsureVolumeFresh(); return liveVolumeTotal; }
        }

        /// <summary>Live volume tracked under <paramref name="domain"/> - all prism sources.</summary>
        public float GetDomainVolume(Domains domain)
        {
            EnsureVolumeFresh();
            return liveVolumeByDomain.GetValueOrDefault(domain, 0f);
        }

        /// <summary>
        /// ENVIRONMENT volume laid under <paramref name="domain"/> INSIDE the nucleus - the
        /// territorial claim itself. 0 when this cell has no nucleus control zone.
        /// </summary>
        public float GetNucleusDomainVolume(Domains domain)
        {
            if (!HasNucleusControlZone) return 0f;
            EnsureVolumeFresh();
            return nucleusEnvVolumeByDomain.GetValueOrDefault(domain, 0f);
        }

        /// <summary>
        /// The volume that DECIDES this cell - exactly the source <see cref="DominantDomain"/>
        /// reads: the nucleus environment volume in a cell with a control zone, the whole-cell
        /// live volume in one without.
        ///
        /// It exists so a HUD cannot disagree with the control it is drawing. A gauge fed from
        /// <see cref="GetDomainVolume"/> in a nucleus cell reports whole-cell mass while
        /// <see cref="DominantDomain"/> is deciding on the nucleus alone - so it can show one
        /// domain leading while the cell is held by another, with nothing wrong on either side.
        /// Ask this when the question is "who holds this cell"; ask
        /// <see cref="GetDomainVolume"/> when it is "how full is this cell".
        /// </summary>
        public float GetControlVolume(Domains domain) =>
            HasNucleusControlZone ? GetNucleusDomainVolume(domain) : GetDomainVolume(domain);

        /// <summary>
        /// The herbivore PREY signal in volume units (fauna bodies excluded - not
        /// edible, counting them would seed fauna against phantom food). With a
        /// nucleus control zone this is ALL environment volume outside the nucleus
        /// (the exterior is voraciously edible regardless of domain); without one it
        /// is the legacy opposing-domain read (env volume not of <paramref name="domain"/>).
        /// </summary>
        public float OpposingVolume(Domains domain)
        {
            EnsureVolumeFresh();
            if (HasNucleusControlZone)
                return liveExteriorEnvVolumeTotal;
            return Mathf.Max(0f, liveEnvVolumeTotal - liveEnvVolumeByDomain.GetValueOrDefault(domain, 0f));
        }

        /// <summary>
        /// Live count of prisms tracked under <paramref name="domain"/>. Mirrors the
        /// per-domain bookkeeping that <see cref="DominantDomain"/> reads, exposed so
        /// HUD widgets (volume wedges, etc.) don't need to walk Add/RemoveBlock state
        /// themselves. Returns 0 for untracked domains.
        /// </summary>
        public int GetDomainBlockCount(Domains domain) =>
            domainBlockCounts.TryGetValue(domain, out int c) ? c : 0;

        /// <summary>
        /// Prism COUNT at which the perf backstop forces Frenzy. The phase ladder
        /// itself runs on volume - see <see cref="FrenzyEnterVolume"/>.
        /// </summary>
        public int FrenzyEnterThreshold => ResolveThresholds().FrenzyEnter;

        /// <summary>
        /// LiveVolume at which the cell crosses into Frenzy. HUD widgets use this as
        /// the "max" - when summed mass approaches it, the cell is about to enter Level2
        /// aggression (and flora freeze) and the UI should communicate that.
        /// </summary>
        public float FrenzyEnterVolume => ResolveThresholds().FrenzyEnterVolume;

        /// <summary>
        /// The full resolved phase-threshold table for this cell (config table, or
        /// <see cref="CellPhaseThresholds.Default"/> when no config / legacy zeroed
        /// asset). Exposed so the concentric-hexagon volume indicator can draw one
        /// ring per phase boundary (Restless, then Frenzy at the centre) at a radius
        /// proportional to its enter threshold, lighting each ring as the cell's
        /// summed mass crosses it. Read-only - the cell is the single writer.
        /// </summary>
        public CellPhaseThresholds ResolvedThresholds => ResolveThresholds();

        /// <summary>
        /// True once this cell's CellConfig has been assigned (Initialize ran). While
        /// false, threshold reads fall back to CellPhaseThresholds.Default - HUD
        /// diagnostics surface this so a mis-scaled indicator is explainable at a
        /// glance instead of looking like dead data.
        /// </summary>
        public bool HasConfigAssigned => cellConfigData != null;

        // ---------------------------------------------------------------------
        //  Fauna spawn cycle telemetry - read by the volume-indicator ring HUD.
        //  Written by IntensityWiseLifeSpawner.SpawnFaunaTypeLoop when it ticks a
        //  periodic fauna spawn. The Cell exposes a 0..1 progress fraction toward
        //  the next spawn so the indicator can draw a rotating ring without
        //  knowing anything about the spawner's internals.
        // ---------------------------------------------------------------------

        float _lastFaunaSpawnTime = -1f;

        /// <summary>
        /// Records that a periodic fauna spawn just happened. The spawn-cycle ring
        /// resets to 0% and counts back up to 100% over the next CurrentFaunaSpawnPeriod
        /// seconds. Called by IntensityWiseLifeSpawner's fauna loop.
        /// </summary>
        public void RecordFaunaSpawn() => _lastFaunaSpawnTime = Time.time;

        /// <summary>
        /// Fixed period (seconds) between this cell's periodic fauna population spawns -
        /// BaseFaunaSpawnTime, or the running mode's interval (<see cref="ResolveFaunaSpawnPeriod"/>). Per the ecology redesign the spawn cadence and swarm
        /// size are FIXED; prism count drives fauna *aggression/behavior*, not spawn rate
        /// (Docs/ECOSYSTEM.md §5). HUDs read this for the spawn-cycle ring. Returns 0 when
        /// no profile is wired (HUD treats 0 as "no cycle to show").
        /// </summary>
        public float CurrentFaunaSpawnPeriod
        {
            get
            {
                var profile = cellConfigData ? cellConfigData.SpawnProfile : null;
                if (!profile) return 0f;
                return Mathf.Max(0.05f, ResolveFaunaSpawnPeriod(profile) * Mathf.Max(0.05f, RuntimeFaunaSpawnPeriodScale));
            }
        }

        /// <summary>Multiplier on this cell's fauna spawn period (below 1: creatures come faster). 1 everywhere but a
        /// mode that asks (the Ark escort's tiers). Production gating only: nothing is culled.</summary>
        public float RuntimeFaunaSpawnPeriodScale { get; set; } = 1f;

        // ── The feeding lure (an Ark escort carve-out) ──────────────────────

        Transform _feedingLure;
        Domains _feedingLureDomain = Domains.Blue;
        float _feedingLureShare;
        float _feedingLureJitter = 60f;

        /// <summary>
        /// A GRANTED, FENCED carve-out of "no direct Ark weighting" (Garrett, 2026-10-31: "way more fauna relentlessly
        /// attacking our Ark ... mad never-ending chaos" at the high difficulties; recorded in Docs/ECOSYSTEM.md §0.z):
        /// while set, a <paramref name="share"/> of this cell's fauna goal picks (the densest-region queries every grazer
        /// steers by) land on <paramref name="lure"/> (jittered by <paramref name="jitter"/> units) instead of the densest
        /// mass. Fauna of <paramref name="ownDomain"/> are never lured. The ONE caller is <c>ArkEscortRun</c>, on its own
        /// worlds, with the Ark as the lure and the tier's share; null clears it. Steering only: diets, edibility, deaths
        /// and populations are untouched, so a lured creature still only eats what its diet allows on arrival.
        /// </summary>
        public void SetFeedingLure(Transform lure, Domains ownDomain, float share, float jitter = 60f)
        {
            _feedingLure = lure;
            _feedingLureDomain = ownDomain;
            _feedingLureShare = Mathf.Clamp01(share);
            _feedingLureJitter = Mathf.Max(0f, jitter);
        }

        /// <summary>The lure's point for a goal pick of <paramref name="eaterDomain"/> (null: any), when the roll takes it.
        /// An all-domain query (null) is only lured when the cell's fauna are not the lure's own domain.</summary>
        bool TryFeedingLure(Domains? eaterDomain, out Vector3 point)
        {
            point = default;
            if (!_feedingLure || _feedingLureShare <= 0f) return false;
            // GetExplosionTarget(domain) asks for mass NOT of `domain` (the asker's own colour): the lure's colour.
            var asker = eaterDomain ?? ControllingDomain;
            if (asker == _feedingLureDomain) return false;
            if (Random.value >= _feedingLureShare) return false;
            point = _feedingLure.position + Random.insideUnitSphere * _feedingLureJitter;
            return true;
        }

        /// <summary>
        /// 0..1 progress through the current fauna spawn cycle. 0 = just spawned,
        /// 1 = about to spawn. Returns 0 when no period is configured or no spawn
        /// has been recorded yet.
        /// </summary>
        public float FaunaSpawnCycleFraction
        {
            get
            {
                float period = CurrentFaunaSpawnPeriod;
                if (period <= 0f || _lastFaunaSpawnTime < 0f) return 0f;
                return Mathf.Clamp01((Time.time - _lastFaunaSpawnTime) / period);
            }
        }

        /// <summary>
        /// Current phase. Written exclusively by <see cref="CellNetworkSync"/> via
        /// <see cref="ApplyAuthoritativePhaseAndDomain"/> - the server's compute on a
        /// networked cell, or the local-only fallback in single-player. Cell never
        /// recomputes phase itself; it just exposes the inputs.
        /// </summary>
        public CellPhase Phase => phase;

        // ---------------------------------------------------------------------
        // Derived gates - projections of Phase the consumers actually care about.
        // Flora planting and growing now share ONE rule (steady until Frenzy); fauna
        // read the aggression band. These properties give each consumer exactly the
        // boolean it needs without re-deriving phase semantics.
        // ---------------------------------------------------------------------

        /// <summary>
        /// True while new flora may be planted AND existing flora may grow: the cell is
        /// below Frenzy. Planting and growth run at a STEADY rate all the way up - there
        /// is no early planting cap and no mid-range growth cap (those staggered phase
        /// gates were a growth-side cheat: a hard-coded self-limit faking the homeostasis
        /// the food web is meant to produce). The only down-force on flora is the food web
        /// (opposing-domain fauna grazing the prisms) or vessel abilities. Once a cell
        /// fills to Frenzy, growth stops and stays stopped until an ACTIVE force lowers the
        /// live prism count back below the Frenzy exit threshold (hysteresis), at which
        /// point growth resumes on its own. Mass is conserved: no passive decay, no growth
        /// oscillator - a frozen-solid cell is a valid state, not a defect to auto-correct.
        /// See Docs/ECOSYSTEM.md §0/§5.
        /// </summary>
        public bool FloraGrowingEnabled => phase < CellPhase.Frenzy && !DiagnosticProductionHold;

        /// <summary>
        /// True while new flora may be planted. Identical to <see cref="FloraGrowingEnabled"/>
        /// - planting and growth share the single "below Frenzy" rule now (steady until
        /// frenzy). Kept as a separate name so spawner code reads intent at the call site.
        /// </summary>
        public bool FloraPlantingEnabled => FloraGrowingEnabled;

        /// <summary>
        /// True once the cell holds any ENVIRONMENT mass - the spawn floor for the
        /// timer-driven IntensityWise fauna loop. Volume-keyed ("volume is the
        /// spine") and environment-only: fauna bodies must not satisfy their own
        /// spawn floor. The prey-linked RandomLifeSpawner gates on
        /// <see cref="OpposingVolume"/> + FaunaFoodFloor instead, which is the real
        /// population bound (Docs/ECOSYSTEM.md §6).
        /// </summary>
        public bool FaunaSpawningEnabled
        {
            get
            {
                if (DiagnosticProductionHold) return false;
                EnsureVolumeFresh();
                return liveEnvVolumeTotal > 0f;
            }
        }

        // ---------------------------------------------------------------------
        // Diagnostic production hold - the DiagnosticsHUD `freeze` console command.
        // ---------------------------------------------------------------------

        /// <summary>
        /// True while a DIAGNOSTIC production hold is in force on EVERY cell: no plant grows,
        /// is planted or reproduces, no creature is seeded, born or grown onto a colony. It
        /// exists for one reason - an A/B measurement is only valid between two arms taken in
        /// the SAME state (Docs/PERFORMANCE_OPTIMIZATION.md §4.3), and a growing world is a
        /// different world ten seconds later, so without a hold the arm measured second always
        /// carries more mass than the arm measured first.
        ///
        /// <para>It is PRODUCTION gating and nothing else, the same class of gate Frenzy
        /// already is (<see cref="FloraGrowingEnabled"/> is false at Frenzy, and that has always
        /// been legal under the conserved-mass law): nothing is removed, nothing is aged, no
        /// timer runs. Every ACTIVE force keeps working - grazing, predation, starvation,
        /// vessel abilities - so a held world can only lose mass, never gain it, and fauna
        /// aggression is untouched because <see cref="Phase"/> is not touched. Nothing banks
        /// the held time either: every producer already turns its cycle whether or not it
        /// produces (the lattice colony books, the worm colony, the seeders), so releasing the
        /// hold resumes production at its ordinary rate rather than catching up.</para>
        ///
        /// <para>Settable only in the Editor and Development builds; in a Release build nothing
        /// can raise it, so every read is a constant false. Reset at subsystem registration so
        /// an editor session can never start held, and released by the owning switch on any
        /// scene change so a measurement setting cannot escape into the next scene.</para>
        /// </summary>
        public static bool DiagnosticProductionHold { get; private set; }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>Raises or releases <see cref="DiagnosticProductionHold"/>. Diagnostics only.</summary>
        public static void SetDiagnosticProductionHold(bool held) => DiagnosticProductionHold = held;
#endif

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetDiagnosticProductionHold() => DiagnosticProductionHold = false;

        // ---------------------------------------------------------------------
        // Diagnostic read-outs - the DiagnosticsHUD `cells` console command.
        // Read-only views of the private bootstrap state, so "why is this cell empty?" is one
        // command rather than a code read. Nothing here changes behaviour.
        // ---------------------------------------------------------------------

        /// <summary>True once the first-crystal bootstrap has run: cytoplasm spawned, life spawner started.</summary>
        public bool IsPostInitialized => postInitilized;

        /// <summary>True while that bootstrap waits on a config this peer could not choose yet.</summary>
        public bool IsPostInitDeferred => postInitDeferred;

        /// <summary>The running life spawner's class name, or null when none runs.</summary>
        public string ActiveSpawnerName => activeSpawner?.GetType().Name;

        /// <summary>How this cell picks its config (Random / IntensityWise / EnvironmentFree).</summary>
        public string ConfigChoiceName => cellTypeChoiceOptions.ToString();

        /// <summary>
        /// Live ENVIRONMENT volume (trail + flora; fauna bodies excluded) - the floor the
        /// IntensityWise fauna loop needs above zero before it seeds anything.
        /// </summary>
        public float LiveEnvironmentVolume
        {
            get { EnsureVolumeFresh(); return liveEnvVolumeTotal; }
        }

        /// <summary>
        /// Fauna aggression level derived from <see cref="Phase"/> - a 1:1 mapping now
        /// that flora are no longer staggered on separate rungs:
        ///   Calm     → Level0  (head toward crystal, normal cadence)
        ///   Restless → Level1  (head toward opposing-color centroid)
        ///   Frenzy   → Level2  (any-domain centroid, drop friendly avoidance, danger-immune)
        /// </summary>
        public CellAggressionLevel AggressionLevel => phase switch
        {
            CellPhase.Restless => CellAggressionLevel.Level1,
            CellPhase.Frenzy => CellAggressionLevel.Level2,
            _ => CellAggressionLevel.Level0,
        };

        /// <summary>
        /// "Controlling color" for fauna spawns - resolved by <see cref="CellControlRules.ControllingDomain"/>:
        /// the cell's live <see cref="DominantDomain"/> (per-domain prism-count leader), then the
        /// config's authored <see cref="StartingController"/>, then gameData's controlling team by
        /// remaining volume, then the local pilot's domain (Menu_Main has no scored controlling
        /// team), then Jade. Never returns Blue (the "no team" sentinel) - callers can use it
        /// directly without further branching.
        /// </summary>
        public Domains ControllingDomain
        {
            get
            {
                var dominant = DominantDomain;
                if (dominant != Domains.Blue)
                    return dominant;

                var top = gameData != null
                    ? gameData.GetControllingTeamStatsBasedOnVolumeRemaining()
                    : (Team: Domains.Blue, Volume: 0f);
                return CellControlRules.ControllingDomain(
                    dominant, StartingController, top.Team, top.Volume, LocalPilotDomain);
            }
        }

        /// <summary>
        /// The config's authored starting controller (<see cref="CellConfigDataSO.InitialControllingDomain"/>),
        /// resolved against this machine's local pilot; Blue when the config authors none. On a
        /// networked CLIENT the server's answer (<see cref="CellNetworkSync"/>) overrides the local
        /// resolve, so "opposing the local pilot" means opposing the HOST's pilot on every peer and
        /// all peers spawn one colour. Not latched: a pilot who changes domain still faces an
        /// opposing cell until they claim it.
        /// </summary>
        public Domains StartingController
        {
            get
            {
                if (_replicatedStartingController.HasValue)
                    return _replicatedStartingController.Value;
                var rule = cellConfigData ? cellConfigData.InitialControllingDomain : InitialControllingDomain.Unset;
                return CellControlRules.StartingController(rule, LocalPilotDomain);
            }
        }

        /// <summary>
        /// Client-side hook for <see cref="CellNetworkSync"/>: pins <see cref="StartingController"/>
        /// to the server's replicated answer. Pass null (server / single-player / despawn) to clear.
        /// </summary>
        public void SetReplicatedStartingController(Domains? domain) => _replicatedStartingController = domain;

        Domains LocalPilotDomain =>
            gameData != null
                ? gameData.LocalRoundStats?.Domain ?? gameData.LocalPlayer?.Domain ?? Domains.Blue
                : Domains.Blue;

        /// <summary>
        /// Sole entry point for phase mutation. Updates the local field and the
        /// runtime SO's per-cell stats; the runtime SO raises <c>OnPhaseChanged</c>
        /// when the value transitions. Both <see cref="CellNetworkSync"/>'s server
        /// tick and its <c>OnValueChanged</c> client listener route through here so
        /// the runtime SO is the single observable source of truth on every machine.
        /// </summary>
        public void ApplyAuthoritativePhaseAndDomain(CellPhase newPhase, Domains newDominantDomain)
        {
            phase = newPhase;
            SyncShieldFoodFiling();
            if (runtime != null)
                runtime.WriteCellRuntimeStats(ID, LiveBlockCount, newPhase, newDominantDomain);
        }

        void Update()
        {
            // Drive phase locally every tick interval. Server-authoritative replication
            // (CellNetworkSync) overlays this on networked clients via OnValueChanged
            // - server's compute wins when the two diverge - but for single-player and
            // for the server itself this is the only path that advances phase. Without
            // it, no fauna ever spawn because phase stays at Calm forever.
            if (Time.time < _nextPhaseTickAt) return;
            _nextPhaseTickAt = Time.time + PhaseTickIntervalSeconds;

            var thresholds = ResolveThresholds();
            // Volume is the spine: the ladder climbs on live volume; prism count is
            // only the Frenzy perf backstop inside Compute.
            // ResolveThresholds applies the one Frenzy rule (CellPhaseThresholds.WithUniformFrenzyRules).
            // The Ark sailing here is the squads' ship, not this world's growth: its live hull leaves both measures.
            PhaseExemptHull(out int hullPrisms, out float hullVolume);
            float volume = Mathf.Max(0f, LiveVolume - hullVolume);
            int count = Mathf.Max(0, LiveBlockCount - hullPrisms);
            var newPhase = CellPhaseRules.Compute(volume, count, phase, in thresholds);

            // No floor, no forced Frenzy: only a party game breaks the rules of the HyperSea (Garrett, 2026-12-19).

            ApplyAuthoritativePhaseAndDomain(newPhase, DominantDomain);
            EnsureNucleusControlTint();
        }

        CellPhaseThresholds ResolveThresholds()
        {
            var cfg = cellConfigData;
            if (!cfg) return CellPhaseThresholds.Default;

            // Existing CellConfig assets serialized before PhaseThresholds existed
            // deserialize as struct zero - Unity does not apply the C# initializer.
            // Substitute the Default table so legacy biomes don't snap to Frenzy the
            // moment the first prism is added. Assets authored before volume became
            // the spine derive their volume ladder from the count fields (×16).
            var t = cfg.PhaseThresholds;
            t = t.IsAllZero ? CellPhaseThresholds.Default : t.WithDerivedVolumeScale();
            // An environment that laid more than its config was measured on (a Regatta course genome's placements)
            // raises the ladder by what it added, so the course opens in the phase the measured one does.
            if (cfg.EnvironmentPrefab is ICellPhaseBaseline baseline
                && (baseline.PhaseBaselineVolume > 0f || baseline.PhaseBaselinePrisms > 0))
                t = t.Raised(baseline.PhaseBaselineVolume, baseline.PhaseBaselinePrisms);
            return t.WithUniformFrenzyRules();
        }

        /// <summary>The live Ark hull prisms bound to this cell, as of each Ark's last integrity scan.</summary>
        void PhaseExemptHull(out int prisms, out float volume)
        {
            prisms = 0;
            volume = 0f;
            var arks = Ark.Live;
            for (int i = 0; i < arks.Count; i++)
            {
                if (!arks[i]) continue;
                arks[i].HullIn(this, out int p, out float v);
                prisms += p;
                volume += v;
            }
        }

        readonly ICellLifeSpawner intensitySpawner = new IntensityWiseLifeSpawner();
        readonly ICellLifeSpawner randomSpawner = new RandomLifeSpawner();
        ICellLifeSpawner activeSpawner;
        bool postInitilized = false;

        void OnEnable()
        {
            // Summation-view identity - once per instance, before any prism can
            // bind (AddBlock reads it). See the field remarks.
            if (_volumeCellId == 0)
                _volumeCellId = s_nextVolumeCellId++;

            // Spatial registry - lets pooled, prefab-spawned objects (trail prisms)
            // find which cell contains them without per-prefab SO wiring or the
            // deprecated CellControlManager singleton. See FindCellContaining.
            if (!ActiveCells.Contains(this))
                ActiveCells.Add(this);

            // Clear stale config BEFORE subscribing to events.
            // CellRuntimeDataSO is a shared SO asset - Menu_Main's Cell sets
            // runtime.Config to Blob Cell Config, which persists into the next
            // scene. Without clearing here, OnCellItemsUpdated could fire between
            // OnEnable (subscription) and Start (where the clear previously lived),
            // causing InitilizePostFirstCellItem to use the stale config and spawn
            // flora from the wrong CellConfig. This was the root cause of Gyroids
            // appearing on clients in SkimRace despite using a Barren Cell Config.
            if (runtime != null)
                runtime.Config = null;

            if (gameData != null)
                gameData.OnInitializeGame.OnRaised += Initialize;

            if (!runtime) return;

            // We keep events ONLY in runtime.
            if (runtime.OnCellItemsUpdated != null)
                runtime.OnCellItemsUpdated.OnRaised += OnCellItemUpdated;

            if (runtime.OnResetForReplay != null)
                runtime.OnResetForReplay.OnRaised += ResetCell;
        }

        void Start()
        {
            // [Inject] fields aren't available in OnEnable. Retry subscription
            // here with deduplicate guard so Initialize() fires on OnInitializeGame.
            // Never for a satellite: InitializeSatellite unsubscribes deliberately, and a
            // satellite activated and initialised in the same frame reaches Start AFTER that
            // — re-subscribing here would let a later OnInitializeGame raise re-run a
            // traversal cell's whole bootstrap under a player flying in it.
            if (gameData != null && !IsSatellite)
            {
                gameData.OnInitializeGame.OnRaised -= Initialize;
                gameData.OnInitializeGame.OnRaised += Initialize;
            }

            CoverBootWorld();
        }

        /// <summary>
        /// The world a gate-less scene boots into (<see cref="CellConfigDataSO.BootDefault"/> -
        /// Garland, in Menu_Main) is built BEFORE the screen is revealed. Its build waits for the
        /// scene to settle (<see cref="DeferredEnvironmentBuild"/>, a second or more after this
        /// frame), and the menu shown in the meantime used to be covered by its own loading veil
        /// mid-look. The cover goes up now and the build claims it. Keyed to the authored boot
        /// bit, not to the scene: no game scene carries a BootDefault config, so their connecting
        /// screens are untouched.
        /// </summary>
        void CoverBootWorld()
        {
            if (!Application.isPlaying || IsSatellite) return;
            if (cellTypeChoiceOptions != CellTypeChoiceOptions.EnvironmentFree) return;
            var boot = ExpectedConfig;
            if (boot && boot.BootDefault && boot.EnvironmentPrefab != null)
                EnvironmentLoadVeil.Cover(boot.CellName);
        }

        void OnDisable()
        {
            ActiveCells.Remove(this);
            WarpFieldRuntime.Release(this);

            if (gameData != null)
                gameData.OnInitializeGame.OnRaised -= Initialize;

            if (runtime != null)
            {
                if (runtime.OnCellItemsUpdated != null)
                    runtime.OnCellItemsUpdated.OnRaised -= OnCellItemUpdated;

                if (runtime.OnResetForReplay != null)
                    runtime.OnResetForReplay.OnRaised -= ResetCell;
            }

            if (spawnedCytoplasm)
            {
                Destroy(spawnedCytoplasm.gameObject);
                spawnedCytoplasm = null;
            }

            // Settle the in-flight volume pass (never published) - the results
            // array must be quiescent before a re-enable schedules into it again.
            if (_volumeSumPending)
            {
                _volumeSumHandle.Complete();
                _volumeSumPending = false;
            }

            StopSpawner();
            runtime?.ResetRuntimeData();
        }

        void OnDestroy()
        {
            DestroyLadderFauna();
            if (_volumeSumPending)
            {
                _volumeSumHandle.Complete();
                _volumeSumPending = false;
            }
            if (_volumeSumNative.IsCreated) _volumeSumNative.Dispose();

            // Each density grid owns persistent NativeArrays; SetupDensityGrids disposes the
            // old set on re-init, but a destroyed cell must free its last set too, or every
            // cell leaks them once per scene load. Dispose is idempotent, and clearing means
            // a late re-init can't reach these again.
            if (countGrids != null)
            {
                foreach (var grid in countGrids.Values)
                    grid?.Dispose();
                countGrids.Clear();
            }

            // The colony books are static and keyed by cell. ResetCell and Initialize retire this
            // cell's entries, but a cell destroyed with its scene went through neither, and after
            // the unload every Clear(cell) returns at its `!cell` guard - so the key could never be
            // removed: each Menu_Main load leaked the previous colony's books (each entry pinning a
            // destroyed AssembledFlora's object graph) and the colony census counted dead worlds'
            // sites. `this` still passes the guard inside OnDestroy.
            GyroidColonyFrontier.Clear(this);
            NestedGyroidColony.Clear(this);
            SchwarzPColonyFrontier.Clear(this);
            SchwarzPTileRegistry.Clear(this);
            QuasicrystalColonyFrontier.Clear(this);
            QuasicrystalHeartRegistry.Clear(this);
        }

        void ResetCell()
        {
            // Destroy all spawned lifeforms
            for (int i = spawnedLifeForms.Count - 1; i >= 0; i--)
            {
                if (spawnedLifeForms[i]) Destroy(spawnedLifeForms[i]);
            }
            spawnedLifeForms.Clear();
            trackedBlocks.Clear();
            domainBlockCounts.Clear();
            // Packed counterpart of the old massTracked.Clear(): drop every
            // summation-view binding this cell holds, so surviving prisms don't
            // keep contributing to the post-reset sums.
            PrismSpatialIndex.Instance?.ClearAllCellBindings(_volumeCellId);
            gridTracked.Clear();
            _replicatedDominantDomain = null;
            ResetVolumeAccounting();
            liveFaunaCounts.Clear();
            liveFloraCounts.Clear();
            liveFauna.Clear();
            // The gyroid colony's frontier is a POPULATION-level book of open octagons, so it
            // outlives any individual plant by design - which means only the cell can retire it.
            // Left behind, the next world grown here inherits the dead one's sites and plants
            // daughters into lattice that no longer exists (the Cell Selector swaps worlds in
            // the very scene this colony ships in). Keyed by cell, so this touches no other.
            GyroidColonyFrontier.Clear(this);
            NestedGyroidColony.Clear(this);
            SchwarzPColonyFrontier.Clear(this);
            SchwarzPTileRegistry.Clear(this);
            QuasicrystalColonyFrontier.Clear(this);
            QuasicrystalHeartRegistry.Clear(this);
            phase = CellPhase.Calm;
            SyncShieldFoodFiling();

            if (spawnedCytoplasm)
            {
                Destroy(spawnedCytoplasm.gameObject);
                spawnedCytoplasm = null;
            }

            StopSpawner();
            AssignConfig();
            ResetVolumes();

            runtime.EnsureCellStats(ID);
            UpdateCellStats();
        }

        void UpdateCellStats()
        {
            if (!runtime) return;

            runtime.EnsureCellStats(ID);
            var cs = runtime.CellStatsList[ID];
            cs.LifeFormsInCell = spawnedLifeForms.Count;
        }

        /// <summary>
        /// Toggles visibility of all spawned lifeforms (flora/fauna).
        /// The scored shape-drawing caller was deleted (C15); the API remains.
        /// </summary>
        public void SetLifeFormsActive(bool active)
        {
            for (int i = spawnedLifeForms.Count - 1; i >= 0; i--)
            {
                if (spawnedLifeForms[i])
                    spawnedLifeForms[i].SetActive(active);
            }
        }

        /// <summary>
        /// Read-only view of what this cell's spawners registered (plants, creatures and their managers). For the
        /// match replay's census (<c>TheaterActorRecorder</c>, Docs/REPLAYS.md §6.4); entries may be destroyed.
        /// </summary>
        public IReadOnlyList<GameObject> SpawnedLifeForms => spawnedLifeForms;

        public void RegisterSpawnedObject(GameObject obj)
        {
            if (!obj) return;
            spawnedLifeForms.Add(obj);
            UpdateCellStats();
        }

        public void UnregisterSpawnedObject(GameObject obj)
        {
            if (spawnedLifeForms.Remove(obj))
                UpdateCellStats();
        }

        // ---------------------------------------------------------------------
        //  Live fauna registry - instances plus per-species counts (keyed by the
        //  FaunaConfigurationSO that defines the species). Fauna register on
        //  AssignLineage (spawner and reproduction paths both) and unregister in
        //  OnDestroy. This registry is the cell "sensing" its inhabitants - the
        //  fauna analogue of the prism density grid: counts feed the seeder
        //  (top up to seed floor) and reproduction (MaxLivePopulation backstop);
        //  instances feed predator prey-seeking (nearest live herbivore) and the
        //  predator seeding gate. Manager-spawned fauna (no lineage) are invisible
        //  to it - acceptable, those legacy populations never instantiate (§7).
        //  See Docs/ECOSYSTEM.md §6/§7.
        // ---------------------------------------------------------------------

        readonly Dictionary<FaunaConfigurationSO, int> liveFaunaCounts = new();
        readonly List<Fauna> liveFauna = new();

        /// <summary>Live population of the species defined by <paramref name="config"/> in this cell.</summary>
        public int GetLiveFaunaCount(FaunaConfigurationSO config) =>
            config && liveFaunaCounts.TryGetValue(config, out int c) ? c : 0;

        /// <summary>All lineage-registered live fauna in this cell (any species, any diet).</summary>
        public IReadOnlyList<Fauna> LiveFauna => liveFauna;

        /// <summary>
        /// THIS CELL's take on an authored fauna population number - a seed count
        /// (<c>InitialSpawnCount</c> / <c>PopulationSize</c>) or the hard cap
        /// (<c>MaxLivePopulation</c>) - after its SpawnProfile's
        /// <see cref="SpawnProfileSO.FaunaPopulationScale"/>. A cell with no profile, or the
        /// default scale of 1, returns the authored number untouched, so every biome that
        /// authors nothing is bit-for-bit unchanged.
        ///
        /// <para><b>Every producer must ask the CELL, never the config.</b> There are four
        /// (<c>RandomLifeSpawner</c>, <c>IntensityWiseLifeSpawner</c>, <c>Fauna.TryReproduce</c>
        /// and the freestyle <c>Microscene</c> conveyor), and which SPAWNER a biome runs is
        /// decided by an unrelated field - <c>CellTypeChoiceOptions.IntensityWise</c> silently
        /// swaps the class - so a density rule implemented in one spawner is dead code in
        /// exactly the modes that asked for it. The cell is the one thing all four already
        /// hold. A fifth producer that asks here gets the scalar for free; one that reads
        /// <c>cfg.MaxLivePopulation</c> directly silently opts a species out of it.</para>
        /// </summary>
        public int ResolveFaunaPopulation(int authored)
        {
            var profile = cellConfigData ? cellConfigData.SpawnProfile : null;
            return ApplyRuntimePopulationScale(profile ? profile.ScaleFaunaPopulation(authored) : authored);
        }

        /// <summary>
        /// This cell's live cap for a species: <see cref="FaunaConfigurationSO.MaxLivePopulation"/>
        /// through <see cref="ResolveFaunaPopulation"/>. 0 stays 0 (uncapped).
        /// </summary>
        public int ResolveFaunaCap(FaunaConfigurationSO config) =>
            config ? ScaleTuned(ResolveFaunaPopulation(config.MaxLivePopulation),
                RuntimeFaunaCapScale * (RuntimeFaunaTuning?.CapScale(SpeciesOf(config)) ?? 1f)) : 0;

        /// <summary>
        /// This cell's seed FLOOR for a species (<c>PopulationSize</c> / <c>InitialSpawnCount</c>, as the spawner names
        /// it): <see cref="ResolveFaunaPopulation"/>, then the run's floor scales (<see cref="RuntimeFaunaFloorScale"/>,
        /// the species' <c>floorScale</c> in <see cref="RuntimeFaunaTuning"/>). Untuned cells: identical to
        /// <see cref="ResolveFaunaPopulation"/>. A floor above the cap is still clamped by the cap where producers check it.
        /// </summary>
        public int ResolveFaunaFloor(FaunaConfigurationSO config, int authored) =>
            ScaleTuned(ResolveFaunaPopulation(authored),
                RuntimeFaunaFloorScale * (config ? RuntimeFaunaTuning?.FloorScale(SpeciesOf(config)) ?? 1f : 1f));

        /// <summary>A run's per-species fauna overrides for this cell, or null (every cell but a tuned escort world).
        /// Set by the Ark escort's PrepareCell; read as each creature registers (<c>Fauna.Initialize</c>).</summary>
        public FaunaRuntimeTuning RuntimeFaunaTuning { get; set; }

        /// <summary>Multiplier on every species' seed floor here (a run's <c>fauna.&lt;world&gt;.floorScale</c>); 1 = untouched.</summary>
        public float RuntimeFaunaFloorScale { get; set; } = 1f;

        /// <summary>Multiplier on every species' live cap here (a run's <c>fauna.&lt;world&gt;.capScale</c>); 1 = untouched.
        /// Production gating only: nothing is culled to meet a lowered cap.</summary>
        public float RuntimeFaunaCapScale { get; set; } = 1f;

        static string SpeciesOf(FaunaConfigurationSO config) =>
            config && config.FaunaPrefab ? FaunaRuntimeTuning.SpeciesKey(config.FaunaPrefab.name) : null;

        /// <summary>0 stays 0 (uncapped), a non-zero number never rounds below 1, scale 1 is the identity.</summary>
        static int ScaleTuned(int resolved, float scale)
        {
            if (resolved <= 0 || scale <= 0f || Mathf.Approximately(scale, 1f)) return resolved;
            return Mathf.Max(1, Mathf.FloorToInt(resolved * scale + 0.5f));
        }

        /// <summary>
        /// True when this species is already at or over this cell's live cap - the one place
        /// the "cap" comparison is written, so a producer cannot accidentally test the
        /// unscaled authored number. An uncapped species (0) is never full.
        /// </summary>
        public bool IsFaunaAtCap(FaunaConfigurationSO config)
        {
            // Every fauna producer that asks the cell asks HERE (the seeders, reproduction, the
            // Microscene conveyor), so a diagnostic hold reads as "full" to all of them at once.
            if (DiagnosticProductionHold) return true;
            int cap = ResolveFaunaCap(config);
            return cap > 0 && GetLiveFaunaCount(config) >= cap;
        }

        /// <summary>
        /// Live fauna still eligible as prey - herbivores and pollinators (FaunaDiets.IsPrey) - the prey signal for
        /// predator seeding (a real prey count, not the prism-mass proxy).
        /// </summary>
        public int GetLiveHerbivoreCount()
        {
            int n = 0;
            for (int i = 0; i < liveFauna.Count; i++)
            {
                var f = liveFauna[i];
                if (f && FaunaDiets.IsPrey(f.Diet) && f.IsAlivePrey) n++;
            }
            return n;
        }

        public void RegisterLiveFauna(Fauna fauna)
        {
            if (!fauna || !fauna.SourceConfig) return;
            liveFaunaCounts.TryGetValue(fauna.SourceConfig, out int c);
            liveFaunaCounts[fauna.SourceConfig] = c + 1;
            liveFauna.Add(fauna);
        }

        public void UnregisterLiveFauna(Fauna fauna)
        {
            // `is null` guard only - a destroyed-but-non-null fauna must still be
            // removable from the registry during teardown.
            if (fauna is null || !fauna.SourceConfig) return;
            if (liveFaunaCounts.TryGetValue(fauna.SourceConfig, out int c) && c > 0)
                liveFaunaCounts[fauna.SourceConfig] = c - 1;
            liveFauna.Remove(fauna);
        }

        // ---------------------------------------------------------------------
        //  Live FLORA registry - the plant-side twin of the fauna registry above,
        //  and it exists for the same reason: flora now reproduce (Flora.TryReproduce),
        //  so the periodic spawner is no longer the only producer and "how many plants
        //  of this species are alive" has to be a fact the cell owns rather than
        //  something a producer guesses. Plants register on Flora.AssignLineage (both
        //  the spawner path and the reproduction path) and unregister in OnDestroy.
        //  A plant spawned with no config (a toy clone, a microscene release) carries
        //  no lineage and is invisible here - same rule fauna follow.
        //  See Docs/ECOSYSTEM.md §32.
        // ---------------------------------------------------------------------

        readonly Dictionary<FloraConfigurationSO, int> liveFloraCounts = new();

        /// <summary>Live plant count for the species defined by <paramref name="config"/> in this cell.</summary>
        public int GetLiveFloraCount(FloraConfigurationSO config) =>
            config && liveFloraCounts.TryGetValue(config, out int c) ? c : 0;

        /// <summary>
        /// THIS CELL's take on an authored flora population number - a seed count
        /// (<c>InitialSpawnCount</c> / <c>PopulationSize</c>) or the hard cap
        /// (<c>MaxLivePopulation</c>) - after its SpawnProfile's
        /// <see cref="SpawnProfileSO.FloraPopulationScale"/>.
        ///
        /// <para><b>Every producer must ask the CELL, never the config</b> - the same rule, for
        /// the same reason, as <see cref="ResolveFaunaPopulation"/>. Flora has FOUR producers
        /// (<c>RandomLifeSpawner</c>, <c>IntensityWiseLifeSpawner</c>, <c>Flora.TryReproduce</c>
        /// and the freestyle <c>Microscene</c> conveyor / Spawn Matrix toy), and which
        /// SPAWNER a biome runs is decided by an unrelated field - <c>CellTypeChoiceOptions</c>
        /// <c>.IntensityWise</c> silently swaps the class - so a density rule implemented in one
        /// producer is dead code in exactly the modes that asked for it. The cell is the one
        /// thing all four already hold.</para>
        /// </summary>
        public int ResolveFloraPopulation(int authored)
        {
            var profile = cellConfigData ? cellConfigData.SpawnProfile : null;
            return ApplyRuntimePopulationScale(profile ? profile.ScaleFloraPopulation(authored) : authored,
                RuntimePopulationScale * RuntimeFloraShare);
        }

        /// <summary>
        /// Composes <see cref="RuntimePopulationScale"/> onto a profile-resolved population
        /// number, on the profile scaler's own contract: 0 stays 0 (uncapped / does-not-breed
        /// keeps meaning exactly that), a non-zero number never rounds below 1, and scale 1 is
        /// exactly the identity so every cell that never sets the scale is bit-for-bit unchanged.
        /// </summary>
        int ApplyRuntimePopulationScale(int resolved) => ApplyRuntimePopulationScale(resolved, RuntimePopulationScale);

        static int ApplyRuntimePopulationScale(int resolved, float scale)
        {
            if (resolved <= 0) return resolved;
            if (scale <= 0f || Mathf.Approximately(scale, 1f)) return resolved;
            return Mathf.Max(1, Mathf.FloorToInt(resolved * scale + 0.5f));
        }

        /// <summary>
        /// THIS CELL's take on a plant's authored leaf size, after its SpawnProfile's
        /// <see cref="SpawnProfileSO.FloraPrismScale"/> - how chunky this biome's flora reads.
        ///
        /// <para><b>Ask the CELL, never the profile</b>, for the same reason
        /// <see cref="ResolveFloraPopulation"/> says so: a biome's spawner class is chosen by an
        /// unrelated field, so a rule implemented in one producer is dead code in exactly the
        /// modes that asked for it.</para>
        ///
        /// <para><b>This is not a lifeform LEVEL.</b> It is a per-CELL constant, so every plant of
        /// a species in this cell is the same size and a plant's size says nothing about its own
        /// history - which is the thing Docs/ECOSYSTEM.md 40 retired. It is applied once, at
        /// <c>Flora.Initialize</c>, and never again in that plant's life.</para>
        ///
        /// <para><b>It lands on the volume ladder.</b> Volume is the spine, so a cell that scales
        /// its prisms must re-derive its own <c>PhaseThresholds</c> - and the exponent differs per
        /// flora family (branching s^3, phyllotactic s^2, since the latter reads only
        /// <c>leafSize.x/y</c> and takes its lengths from its own structure). Prism COUNT and
        /// therefore the collider budget are unchanged.</para>
        /// </summary>
        public float ResolveFloraPrismScale(float authored)
        {
            var profile = cellConfigData ? cellConfigData.SpawnProfile : null;
            return profile ? profile.ScaleFloraPrism(authored) : authored;
        }

        /// <summary>
        /// This cell's live cap for a flora species: <see cref="FloraConfigurationSO.MaxLivePopulation"/>
        /// through <see cref="ResolveFloraPopulation"/>. 0 stays 0 (uncapped).
        /// </summary>
        public int ResolveFloraCap(FloraConfigurationSO config) =>
            config ? ResolveFloraPopulation(config.MaxLivePopulation) : 0;

        /// <summary>
        /// True when this species is already at or over this cell's live plant cap - the one
        /// place the "cap" comparison is written, so a producer cannot accidentally test the
        /// unscaled authored number. An uncapped species (0) is never full.
        /// </summary>
        public bool IsFloraAtCap(FloraConfigurationSO config)
        {
            // Redundant with FloraPlantingEnabled at every current producer; kept so a producer
            // that asks only for the cap still cannot plant through a diagnostic hold.
            if (DiagnosticProductionHold) return true;
            int cap = ResolveFloraCap(config);
            return cap > 0 && GetLiveFloraCount(config) >= cap;
        }

        public void RegisterLiveFlora(Flora flora)
        {
            if (!flora || !flora.SourceConfig) return;
            liveFloraCounts.TryGetValue(flora.SourceConfig, out int c);
            liveFloraCounts[flora.SourceConfig] = c + 1;
        }

        public void UnregisterLiveFlora(Flora flora)
        {
            // `is null` guard only - see UnregisterLiveFauna.
            if (flora is null || !flora.SourceConfig) return;
            if (liveFloraCounts.TryGetValue(flora.SourceConfig, out int c) && c > 0)
                liveFloraCounts[flora.SourceConfig] = c - 1;
        }

        void Initialize()
        {
            // Already bootstrapped by the first-crystal path (OnClientReady can land the first
            // crystal inside InitDelayMs, so InitilizePostFirstCellItem ran the lazy Initialize
            // AND started the spawner before OnInitializeGame arrived). The config is sticky
            // (AssignConfig), the visuals and grids exist, so this pass has nothing to build -
            // but it used to CLEAR every registry underneath a spawner that was already
            // planting: the cell forgot its first wave (the seeder planted the floor again,
            // species caps ignored the forgotten plants, their deaths decremented counts of
            // plants still tracked) and their seed prisms left LiveVolume and the targeting
            // grids. Rebind and refresh the stats only.
            if (postInitilized && cellConfigData)
            {
                runtime.Cell = this;
                runtime.EnsureCellStats(ID);
                UpdateCellStats();
                return;
            }

            spawnedLifeForms.Clear();
            trackedBlocks.Clear();
            domainBlockCounts.Clear();
            // Packed counterpart of the old massTracked.Clear() (see ResetCell).
            PrismSpatialIndex.Instance?.ClearAllCellBindings(_volumeCellId);
            gridTracked.Clear();
            _replicatedDominantDomain = null;
            ResetVolumeAccounting();
            liveFaunaCounts.Clear();
            liveFloraCounts.Clear();
            liveFauna.Clear();
            // The gyroid colony's frontier is a POPULATION-level book of open octagons, so it
            // outlives any individual plant by design - which means only the cell can retire it.
            // Left behind, the next world grown here inherits the dead one's sites and plants
            // daughters into lattice that no longer exists (the Cell Selector swaps worlds in
            // the very scene this colony ships in). Keyed by cell, so this touches no other.
            GyroidColonyFrontier.Clear(this);
            NestedGyroidColony.Clear(this);
            SchwarzPColonyFrontier.Clear(this);
            SchwarzPTileRegistry.Clear(this);
            QuasicrystalColonyFrontier.Clear(this);
            QuasicrystalHeartRegistry.Clear(this);
            phase = CellPhase.Calm;
            SyncShieldFoodFiling();

            // Bind runtime -> this cell
            runtime.Cell = this;
            runtime.EnsureCellStats(ID);

            AssignConfig();

            // AssignConfig can decline (a client that cannot yet know its intensity - see
            // IntensityChoiceReady). Everything below dereferences the config, so bail and let
            // OnInitializeGame - which fires on EVERY peer a full second after the config
            // broadcast - run this again with an answer.
            if (!cellConfigData)
            {
                postInitDeferred = true;
                return;
            }

            // SpawnVisuals must run before SetupDensityGrids: the density grids
            // are now sized to the cell's membrane radius, and MembraneRadius
            // reads the membrane GameObject that SpawnVisuals instantiates.
            using (LoadInsights.Measure(LoadInsightCategory.Environment,
                       $"Cell membrane+nucleus instantiate (cell {ID})"))
            {
                SpawnVisuals();
            }
            using (LoadInsights.Measure(LoadInsightCategory.Environment,
                       $"Cell density grid allocation (cell {ID})"))
            {
                SetupDensityGrids();
            }
            ResetVolumes();

            UpdateCellStats();

            // Finish a bootstrap the first-crystal path had to defer while it waited for the
            // config. Without this the cell would have a config but no cytoplasm and no spawner.
            if (postInitDeferred) InitilizePostFirstCellItem();
        }
        
        void InitilizePostFirstCellItem()
        {
            if (!cellConfigData)
            {
                CSDebug.LogWarning($"[Cell {ID}] Crystal spawned before Cell Initialized. Attempting lazy init.");
                Initialize();

                // Still no config - AssignConfig deferred an IntensityWise choice it could not
                // make yet. Do NOT latch postInitilized here: that is what made the deferral
                // permanent, leaving the cell with no spawner and no cytoplasm for the match.
                if (!cellConfigData)
                {
                    postInitDeferred = true;
                    return;
                }
            }

            postInitilized = true;
            postInitDeferred = false;

            SpawnCytoplasm();
            ApplyModifiers();
            StartSpawnerForMode();
            RaisePopulationReady();
        }

        // Set when the first-crystal bootstrap ran before this peer could choose a config.
        // Initialize() (OnInitializeGame, a full second after the config broadcast) finishes it.
        bool postInitDeferred;

        void OnCellItemUpdated()
        {
            if (postInitilized)
                return;
            InitilizePostFirstCellItem();
        }

        void AssignConfig()
        {
            // Sticky per scene: OnEnable nulls runtime.Config, so the first Initialize pass
            // rolls fresh - but repeat passes (lazy crystal init + OnInitializeGame both run
            // it) must NOT re-roll. With multiple configs a re-roll could swap the config
            // out from under an already-spawning prepopulated environment (e.g. the Yggdra
            // garden streaming in while the cell re-labels itself Blob), stranding ~950k of
            // environment volume under thresholds authored for an empty cell.
            if (runtime && runtime.Config) return;

            if (ConfigCount == 0)
            {
                CSDebug.LogError($"{nameof(Cell)}: No CellConfigs found to assign.");
                return;
            }

            // A guest of a host-decided cell (the networked lava lamp) takes the HOST's config, so it
            // must not choose before it arrives (Cell.ConfigReplication.cs). Bail without latching,
            // like the IntensityWise deferral below; PinHostConfig resumes the boot.
            if (HoldBootForHostConfig()) return;

            // A connected CLIENT derives its IntensityWise index from a value only the server can
            // send it, and the choice above is STICKY - so choosing early is choosing wrong,
            // permanently. Bail without latching; the caller retries (see postInitDeferred).
            if (!IntensityChoiceReady)
            {
                // A CourseVariantWise cell waits on the host too (until the controller draws the variant), and that
                // is the normal order of a match, not a fault: no warning for it.
                if (cellTypeChoiceOptions == CellTypeChoiceOptions.CourseVariantWise)
                    CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] CourseVariantWise config choice deferred " +
                        "until the match's course variant is drawn / received. Retrying on OnInitializeGame.");
                else
                    CSDebug.LogWarning($"[Cell {ID}] IntensityWise config choice DEFERRED - the " +
                        "server's game config has not replicated to this client yet. Retrying on " +
                        "OnInitializeGame.");
                return;
            }

            // A mode that can be played in any world waits for the host's pick the same way (Cell.World.cs).
            if (!WorldChoiceReady)
            {
                CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] config choice deferred until the match's " +
                    "world is received. Retrying on OnInitializeGame.");
                return;
            }

            var picked = PickedWorldConfig();
            if (picked)
            {
                LatchConfig(picked);
                return;
            }

            int hostIndex = TakeHostConfigIndex();
            var index = hostIndex >= 0 ? hostIndex : cellTypeChoiceOptions switch
            {
                CellTypeChoiceOptions.Random => RandomListedIndex(),
                CellTypeChoiceOptions.IntensityWise => IntensityIndex(),
                CellTypeChoiceOptions.CourseVariantWise => CourseVariantIndex(),
                CellTypeChoiceOptions.EnvironmentFree => BootIndex(),
                _ => 0
            };

            var chosen = ConfigAt(index);
            if (!chosen && ListsByCatalog)
            {
                // A catalog key with no asset behind it (OnDemandAssets has said which): regenerate the handles.
                CSDebug.LogError($"[Cell {ID}] World {index} of {ConfigCount} could not be loaded from the cell's " +
                                 "catalog - no world is assigned. Run python3 Tools/Build/on_demand.py.");
                return;
            }

            LatchConfig(chosen);
        }

        /// <summary>
        /// The paint this cell's scenery wears: <see cref="PrismLook.Scenery"/> when its config names a
        /// <see cref="CellConfigDataSO.SceneryLook"/> (and the theme is told to wear it; asking again costs one
        /// compare), else the domains' own. Asked by everything that lays scenery here: the environment build, the
        /// lifeforms' prisms (<c>HealthBlockTracker</c>) and a mode laying its own (Skim Race's ruins).
        /// </summary>
        public PrismLook ResolveSceneryLook()
        {
            var look = cellConfigData ? cellConfigData.SceneryLook : null;
            if (!look) return PrismLook.Domain;
            var theme = ThemeManager.Data;
            if (theme) theme.WearSceneryLook(look);
            return PrismLook.Scenery;
        }

        void LatchConfig(CellConfigDataSO assigned)
        {
            runtime.Config = assigned;

            // Seed the fauna release gate from the biome BEFORE any spawner can tick. A mode
            // that seals its cell (Cleave) must not depend on its controller's OnNetworkSpawn
            // beating the cell's own bootstrap clock - AssignConfig is upstream of
            // StartSpawnerForMode by construction, so the seal is in place from the first tick.
            // Mode writes (Cell.FaunaReleaseTier) always win afterwards, and RestartSpawnerForMode
            // does not come back through here, so a release is never silently re-sealed.
            if (assigned && assigned.SpawnProfile)
                FaunaReleaseTier = assigned.SpawnProfile.InitialFaunaReleaseTier;

            RaiseConfigChosen(assigned, isSwap: false, clearLooseTrailMass: false);
        }

        /// <summary>
        /// May this cell make its (sticky, unrepeatable) config choice yet? Only IntensityWise
        /// depends on replicated state; Random and EnvironmentFree are answerable from local data
        /// alone, and a server, a single-player scene or a scene with no NetworkManager is
        /// authoritative by definition.
        ///
        /// See <see cref="GameDataSO.GameConfigSynced"/> for what goes wrong without this: a
        /// client's cell bootstraps off its first crystal, which can beat the config broadcast, and
        /// silently builds a different intensity's arena than the host for the whole match.
        /// </summary>
        bool IntensityChoiceReady =>
            cellTypeChoiceOptions == CellTypeChoiceOptions.CourseVariantWise
                ? CourseVariantChoiceReady
                : cellTypeChoiceOptions != CellTypeChoiceOptions.IntensityWise
            || gameData == null
            || gameData.GameConfigSynced
            || NetworkManager.Singleton == null
            || !NetworkManager.Singleton.IsListening
            || NetworkManager.Singleton.IsServer;

        /// <summary>
        /// May a CourseVariantWise cell choose yet? Once the match's variant is known on THIS peer - drawn on the host
        /// by the controller's spawn, received in the game-config sync on a client. Unlike IntensityWise the host is
        /// not ready by definition: the cell's first-crystal bootstrap can run before the controller has drawn, and a
        /// sticky choice made then would lay entry 0 while every client lays the drawn one. With no network running
        /// (a scene opened directly) nothing will ever draw, so the first entry is taken.
        /// </summary>
        bool CourseVariantChoiceReady =>
            gameData == null
            || gameData.CourseVariant >= 0
            || NetworkManager.Singleton == null
            || !NetworkManager.Singleton.IsListening;

        /// <summary>The <c>CellConfigs</c> index for course variant <paramref name="variant"/> of a list of
        /// <paramref name="count"/>: the variant itself, 0 when none was drawn, the last when it over-runs.</summary>
        public static int CourseVariantIndexFor(int variant, int count) =>
            count <= 0 ? 0 : Mathf.Clamp(variant, 0, count - 1);

        int CourseVariantIndex()
        {
            int variant = gameData ? gameData.CourseVariant : -1;
            if (variant >= ConfigCount)
                CSDebug.LogWarning($"[Cell {ID}] Course variant {variant} drawn but only {ConfigCount} " +
                    "CellConfigs are authored - clamping to the last. The mode's course pool and this cell's " +
                    "CellConfigs must list the same configs in the same order.");
            return CourseVariantIndexFor(variant, ConfigCount);
        }

        /// <summary>
        /// The <c>CellConfigs</c> index for the selected intensity, floored at 1 and fail-loud on
        /// over-run. The floor matters because the intensity SOAP asset defaults to 0 (so a scene
        /// opened directly in the editor asks for index -1), and the warning matters because the
        /// clamp is otherwise silent - a mode whose SO_ArcadeGame offers four intensities but whose
        /// cell authors two would quietly serve the same arena for 3 and 4.
        /// </summary>
        int IntensityIndex()
        {
            int intensity = Mathf.Max(1, gameData.SelectedIntensity.Value);
            int count = ConfigCount;
            if (intensity > count)
                CSDebug.LogWarning($"[Cell {ID}] Intensity {intensity} selected but only " +
                    $"{count} CellConfigs are authored - clamping to the last. " +
                    "Author one config per SO_ArcadeGame.MaxIntensity.");
            return Mathf.Clamp(intensity - 1, 0, count - 1);
        }

        /// <summary>
        /// The config a freestyle scene boots into: the first that DECLARES itself the boot
        /// default (<see cref="CellConfigDataSO.BootDefault"/>), else the first with no authored
        /// <c>EnvironmentPrefab</c>, else 0. This is what makes entry to a freestyle scene cheap:
        /// the heavy prepopulated worlds are still listed (the Cell Selector toy offers
        /// them), they just are not paid for until the player asks.
        ///
        /// <para>The authored flag outranks the scan because the scan tests what a config
        /// CONTAINS as a proxy for the thing actually wanted — how CHEAP it is to BUILD — and a
        /// config can be both cheap and prepopulated. Garland is the first: 4,259 prisms,
        /// composed for the home-screen camera rather than for a pilot inside it, so it builds
        /// in a fraction of a heavy world's veil and still boots into a world rather than into
        /// an empty sphere. No content predicate can express that, which is the same split
        /// <see cref="BareCanvasConfig"/> records from the other side (Docs/ECOSYSTEM.md §36.10):
        /// a property named for what something CONTAINS will eventually be asked how it BUILDS.
        /// The scan stays as the fallback, so a cell that authors no boot default is unchanged.</para>
        /// </summary>
        int BootIndex()
        {
            int index = ResolveBootIndex();
            if (index >= 0) return index;

            CSDebug.LogWarning($"[Cell {ID}] Choice mode EnvironmentFree, but no config in " +
                               "CellConfigs sets BootDefault and every one authors an EnvironmentPrefab - " +
                               "booting index 0 and paying its build cost. Mark a cheap config " +
                               "BootDefault, or add an environment-free one (e.g. Barren) to the list.");
            return 0;
        }

        /// <summary>
        /// The boot config's index, or -1 when neither rule finds one. Pure and silent, so
        /// <see cref="ExpectedConfig"/> — which callers may poll every frame — and
        /// <c>AssignConfig</c> — which is asked once and owns the warning — cannot drift apart
        /// about which world a scene boots into.
        /// </summary>
        int ResolveBootIndex()
        {
            // By listing, so a cataloged cell finds its boot world without loading any other (Cell.ConfigList.cs).
            if (bootBareCanvas)
            {
                int bare = FirstListed(CellCatalogSO.Traits.BareCanvas);
                if (bare >= 0) return bare;
            }

            int declared = FirstListed(CellCatalogSO.Traits.BootDefault);
            return declared >= 0 ? declared : FirstListed(CellCatalogSO.Traits.Environment, has: false);
        }

        void SetupDensityGrids()
        {
            // Size the density grids to the cell's SENSE radius (membrane radius by
            // default, or a CellConfig override for large arenas like the Skim Race track).
            // With a 1200m membrane the old fixed cube saw only ~14% of the cell - outer
            // mass was invisible to FindDensestRegion so fauna never sought it. See
            // Docs/DENSITY_PARTITIONING_AUDIT.md.
            float membraneRadius = SenseRadius;
            float worldDiameter = membraneRadius > 0f
                ? membraneRadius * 2f
                : 2400f; // fallback when the membrane prefab is missing
            Vector3 cellCenter = transform.position;

            // Dispose any existing grids before replacing them - each holds
            // persistent NativeArrays, and Initialize() can run more than once
            // across a session (e.g. replay).
            foreach (var existing in countGrids.Values)
                existing?.Dispose();

            countGrids.Clear();
            foreach (Domains t in s_playableDomains)
                countGrids[t] = new BlockCountDensityGrid(t, cellCenter, worldDiameter);

            // Blue-keyed grid accumulates every block regardless of domain so
            // GetDensestRegionAnyDomain() can answer aggression-2 fauna's "head toward
            // nearest centroid" goal - friendly + enemy mass both count. Blue is the
            // "no specific team" sentinel; this grid does double duty as the wildcard.
            countGrids[Domains.Blue] = new BlockCountDensityGrid(Domains.Blue, cellCenter, worldDiameter);
        }

        /// <summary>The membrane at <paramref name="factor"/> times its authored size: a capsule membrane through its own
        /// runtime scale (its baked wobble kept), any other membrane by its transform (its radius is its scale).</summary>
        void GrowMembrane(float factor)
        {
            if (!membrane) return;
            if (membrane.TryGetComponent<CapsuleMembrane>(out var cm)) cm.SetRuntimeScale(factor);
            else membrane.transform.localScale *= factor;
        }

        /// <summary>
        /// Spawn the config's membrane, environment, and nucleus.
        /// </summary>
        /// <param name="spawnEnvironment">
        /// True (boot) also kicks off the deferred environment build. A runtime cell swap
        /// passes false and calls <see cref="BuildEnvironmentNow"/> itself AFTER the density
        /// grids are rebuilt - on boot the build is deferred past scene start so the grids are
        /// always ready first, but an immediate build would otherwise register its first prisms
        /// into grids that <see cref="SetupDensityGrids"/> is about to dispose.
        /// </param>
        void SpawnVisuals(bool spawnEnvironment = true)
        {
            if (!cellConfigData) return;

            // The sky is the whole screen's, so only the world being flown sets it, never one beside it.
            if (!IsSatellite && Application.isPlaying) PlatformRenderApplier.ShowCellSky(this, cellConfigData.Sky);

            // Every spawn here is guarded for repeat Initialize passes (the lazy-init nudge in
            // InitilizePostFirstCellItem, then OnInitializeGame). The fields hold ONE of each and
            // every cleanup path - ResetCell, the swap retire, the toy re-parent - reads only the
            // field, so a second Instantiate orphans the first: an untracked membrane/nucleus
            // rendering on top of the real one that nothing can ever collect. Same reason a
            // duplicated 70k-prism environment would double the cell's mass.
            if (cellConfigData.MembranePrefab != null && membrane == null)
            {
                membrane = Instantiate(cellConfigData.MembranePrefab, transform.position, Quaternion.identity);
                if (IsSatellite && SatelliteSizeScale > 1f) GrowMembrane(SatelliteSizeScale);
            }

            if (spawnEnvironment && cellConfigData.EnvironmentPrefab != null && environment == null)
                SpawnEnvironment();

            // The config's warp field, centred on this cell. A satellite never owns it: the field
            // rescales the PLAYER, and a satellite is a world beside the one they are in.
            if (cellConfigData.WarpField && !IsSatellite && Application.isPlaying)
                WarpFieldRuntime.Activate(this, cellConfigData.WarpField, transform);

            if (cellConfigData.NucleusPrefab == null || nucleus != null) return;
            nucleus = Instantiate(cellConfigData.NucleusPrefab, NucleusCentre, Quaternion.identity);
            nucleus.transform.localScale *= nucleusScaleMultiplier;
            if (IsSatellite && SatelliteSizeScale > 1f) nucleus.transform.localScale *= SatelliteSizeScale;
            ApplyNucleusWorldRadius(); // honor any radius a mode requested before the nucleus existed
            ApplyNucleusMesh();        // ...or a replacement boundary mesh (non-spherical court)
            RefreshNucleusControlRadius();
        }

        /// <summary>
        /// Spawn the config's authored structural environment (e.g. the Atlantis garden the
        /// Yggdra cell begins with). Called on the prefab ASSET, mirroring SegmentSpawner:
        /// SpawnableBase.Spawn() creates its own container GameObject, which we parent to the
        /// cell so the environment lives and dies with it. Prisms flow through the canonical
        /// PrismTrailBuilder lay path, register with this cell's volume/density bookkeeping
        /// like any other mass, and are ordinary prey/territory thereafter - prepopulation is
        /// a head start for the ecosystem, not a parallel system. In gate-less scenes the
        /// EnvironmentLoadVeil holds the screen (with the standard prism/percent readout)
        /// until the build settles - the world is never half-built under live play.
        /// </summary>
        void SpawnEnvironment()
        {
            // Edit mode builds synchronously, immediately.
            if (!Application.isPlaying)
            {
                BuildEnvironmentNow();
                return;
            }

            // Play mode: the game connecting screens hold a QUIESCENT, fully-loaded scene -
            // that is why gated minigame builds are smooth. A gate-less scene (Menu_Main) is
            // still BOOTING when the cell initializes: the Netcode vessel-spawn chain, eager
            // Relay/session creation, presence-lobby joins, and audio-bank loads all need
            // responsive frames, and they share the engine's async budget with the batched
            // prism instantiates (building during boot starved audio into underruns and
            // wedged a clone batch mid-integration). So defer until the scene reports ready
            // (local player pair initialized - the same beat OnClientReady fires on) with a
            // hard deadline, THEN raise the veil and build over a settled scene. The
            // environment field is pre-claimed so a repeat Initialize pass can't double-book.
            environment = gameObject;
            _deferredEnvironmentBuild = StartCoroutine(DeferredEnvironmentBuild());
        }

        // Handle on the boot-time deferred build so a runtime cell swap can cancel a build
        // that has not started yet (otherwise it would fire after the swap and stack a
        // second environment on top of the new one).
        Coroutine _deferredEnvironmentBuild;

        IEnumerator DeferredEnvironmentBuild()
        {
            float deadline = Time.unscaledTime + 12f;
            while (gameData != null && gameData.LocalPlayer == null && Time.unscaledTime < deadline && !BuildsBeforeTheHost)
                yield return null;
            // A settle beat after readiness so spawn-chain tail work (camera snap, autopilot
            // activation, HUD fades) clears the frame before the build takes the gate. Only for a
            // gate-less, booting scene (Menu_Main): when a loading screen already holds the gate, the
            // scene is quiescent and covered, and the beat was 0.75 s of waiting on every game entry
            // (Docs/MENU_REDESIGN_B.md section 99.2). A return from a game skips it for the same reason.
            if (WaitsForBootToSettle(PrismTrailBuilder.IsLoadGateHolding, BuildsBeforeTheHost, SceneLoader.IsCoveredMenuReturn))
            {
                // Background: a cell swap stops this coroutine mid-wait, and a span left open must not claim the rest of the load.
                int beat = LoadInsights.BeginBackground(LoadInsightCategory.ScriptedDelay, "Cell settle beat before the boot world builds", isWait: true);
                yield return new WaitForSecondsRealtime(BootSettleSeconds);
                LoadInsights.End(beat);
            }
            BuildEnvironmentNow();
        }

        void BuildEnvironmentNow()
        {
            // Cleared unconditionally: a swap into a config with no environment (or none at all)
            // must not leave the previous world's beds addressable.
            ClearPlantingSites();
            ReleaseEnvironmentFaunaCorridor();

            if (!cellConfigData || cellConfigData.EnvironmentPrefab == null) return;
            using (LoadInsights.Measure(LoadInsightCategory.Environment,
                       $"Cell environment spawn (cell {ID}, {cellConfigData.EnvironmentPrefab.name})"))
            {
                // Raised BEFORE Spawn() so the first lay slice sees the gate's boosted budget.
                // NEVER for a satellite: the veil is a full-screen hold, and a satellite builds
                // beside a scene the player is still using (see InitializeSatellite).
                if (Application.isPlaying && !IsSatellite)
                    EnvironmentLoadVeil.Hold(cellConfigData.CellName);
                // A satellite may build THINNED (same shape, every Nth prism) - see
                // SatellitePrismStride. A scene cell's stride is pinned to 1 by the guard.
                using (PrismLayDecimation.At(IsSatellite ? SatellitePrismStride : 1))
                using (PrismLayLook.At(ResolveSceneryLook()))
                    environment = cellConfigData.EnvironmentPrefab.Spawn(Mathf.Max(1, cellConfigData.EnvironmentIntensity));
                if (environment == null) return;
                environment.transform.SetParent(transform, false);
                environment.transform.localPosition = Vector3.zero;
                environment.transform.localRotation = Quaternion.identity;
                AdoptPlantingSites();
                AdoptFaunaCorridor();
            }
        }

        // ---------------------------------------------------------------------
        //  Environment fauna corridor - an authored world (a race course) may ask its cell to keep
        //  fauna off a path, the way a garden offers beds (ICellFaunaCorridorSource). Adopted with
        //  the environment and released with it; a corridor a MODE set (Switchback) is never
        //  touched here, because this only clears one it adopted itself.
        // ---------------------------------------------------------------------

        readonly List<Vector3> _environmentCorridorPath = new();
        bool _environmentCorridorAdopted;

        void AdoptFaunaCorridor()
        {
            if (cellConfigData.EnvironmentPrefab is not ICellFaunaCorridorSource source) return;
            if (!source.TryGetFaunaCorridor(_environmentCorridorPath, out float radius, out bool closed,
                    out float standoff) || radius <= 0f || _environmentCorridorPath.Count < 2)
                return;

            for (int i = 0; i < _environmentCorridorPath.Count; i++)
                _environmentCorridorPath[i] = transform.TransformPoint(_environmentCorridorPath[i]);
            SetFaunaPathCorridor(_environmentCorridorPath, radius, closed, standoff);
            _environmentCorridorAdopted = true;
        }

        void ReleaseEnvironmentFaunaCorridor()
        {
            if (!_environmentCorridorAdopted) return;
            _environmentCorridorAdopted = false;
            ClearFaunaPathCorridor();
        }

        // ---------------------------------------------------------------------
        //  Planting sites - an authored GARDEN environment tells the cell where it
        //  prepared ground; the ordinary flora spawner plants there instead of on a
        //  random membrane shell. The environment never spawns a lifeform itself:
        //  the Cell owns the ecology, so the sites flow into the SAME spawn path
        //  every other flora uses and the plants are ordinary food-web citizens.
        // ---------------------------------------------------------------------

        readonly List<FloraPlantingSite> _plantingSites = new();
        int _nextPlantingSite;

        // Sites bucketed by ground kind, each with its own cursor, so a species that prefers
        // basket ground walks the baskets rather than scanning past every terrace bed - and two
        // species preferring different ground never advance each other's rotation.
        readonly Dictionary<FloraSiteKind, List<FloraPlantingSite>> _sitesByKind = new();
        readonly Dictionary<FloraSiteKind, int> _kindCursor = new();
        int _kindRotation;
        static readonly FloraSiteKind[] SiteKinds =
        {
            FloraSiteKind.Bed, FloraSiteKind.Climb, FloraSiteKind.Basket,
            FloraSiteKind.Water, FloraSiteKind.Ledge,
        };

        /// <summary>True when this cell's environment prepared ground for planting.</summary>
        public bool HasPlantingSites => _plantingSites.Count > 0;

        /// <summary>
        /// True while an authored environment has been claimed but not yet built - the boot-path
        /// deferred build (<see cref="DeferredEnvironmentBuild"/>) pre-claims the field with this
        /// cell's own GameObject as a double-book guard. The flora spawner waits on it so plants
        /// seed into a world that exists (and into its prepared beds), instead of dispersing over
        /// empty space seconds before the garden arrives underneath them.
        /// </summary>
        public bool IsEnvironmentBuildPending => environment == gameObject;

        /// <summary>
        /// The next prepared planting spot in WORLD space, walked round-robin. The ring WRAPS
        /// rather than exhausting: a bed whose plant was grazed to nothing is prepared ground
        /// again, so the garden regrows where it was planted. Returns false (and the caller
        /// falls back to the legacy shell dispersal) when the environment prepared none.
        /// </summary>
        public bool TryTakePlantingSite(out Vector3 position, out Vector3 up) =>
            TryTakePlantingSite(FloraSiteKind.Any, out position, out up);

        /// <summary>
        /// The next prepared spot whose ground is one of <paramref name="preferred"/>. A species
        /// that prefers ground the garden doesn't have falls back to any site rather than never
        /// planting - a preference is a preference, not a requirement.
        /// </summary>
        public bool TryTakePlantingSite(FloraSiteKind preferred, out Vector3 position, out Vector3 up)
        {
            position = default;
            up = Vector3.up;
            if (_plantingSites.Count == 0) return false;

            if (preferred != FloraSiteKind.None && preferred != FloraSiteKind.Any &&
                TryTakeFromKinds(preferred, out var match))
            {
                Project(match, out position, out up);
                return true;
            }

            var site = _plantingSites[_nextPlantingSite % _plantingSites.Count];
            _nextPlantingSite++;
            Project(site, out position, out up);
            return true;
        }

        void Project(in FloraPlantingSite site, out Vector3 position, out Vector3 up)
        {
            position = transform.TransformPoint(site.Position);
            up = transform.TransformDirection(site.Up);
        }

        /// <summary>
        /// Round-robin across the preferred kinds AND within each kind: the per-kind cursors
        /// advance together so a species asking for Bed|Ledge alternates between them instead of
        /// draining one. Returns false when the garden prepared none of the preferred kinds.
        /// </summary>
        bool TryTakeFromKinds(FloraSiteKind preferred, out FloraPlantingSite site)
        {
            site = default;
            int matched = 0;
            // Deterministic starting offset that advances per call, so successive plants of the
            // same species rotate through the preferred kinds rather than always draining the
            // first. Its own counter - advancing the generic cursor here would make a
            // preference-matched plant silently skip a site for the species that use the
            // fallback.
            int offset = _kindRotation++;

            for (int pass = 0; pass < SiteKinds.Length; pass++)
            {
                var kind = SiteKinds[(offset + pass) % SiteKinds.Length];
                if ((preferred & kind) == 0) continue;
                if (!_sitesByKind.TryGetValue(kind, out var list) || list.Count == 0) continue;

                int cursor = _kindCursor.TryGetValue(kind, out var c) ? c : 0;
                site = list[cursor % list.Count];
                _kindCursor[kind] = cursor + 1;
                matched++;
                break;
            }
            return matched > 0;
        }

        void AdoptPlantingSites()
        {
            ClearPlantingSites();

            if (cellConfigData.EnvironmentPrefab is not CellEnvironmentSpawnableBase garden) return;
            var sites = garden.PlantingSites;
            if (sites is not { Count: > 0 }) return;

            _plantingSites.AddRange(sites);

            // Deal the sites in a fixed but shuffled order (seeded off the cell so a client
            // can't diverge): planting walks the list, and generation order groups sites by
            // structure - unshuffled, the first seeding batch would fill one terrace solid
            // and leave the rest bare until much later.
            var rng = new System.Random(ID * 7919 + _plantingSites.Count);
            for (int i = _plantingSites.Count - 1; i > 0; i--)
            {
                int j = rng.Next(i + 1);
                (_plantingSites[i], _plantingSites[j]) = (_plantingSites[j], _plantingSites[i]);
            }

            // Bucket the (already shuffled) sites by ground kind for the preference path.
            foreach (var site in _plantingSites)
            {
                if (!_sitesByKind.TryGetValue(site.Kind, out var list))
                    _sitesByKind[site.Kind] = list = new List<FloraPlantingSite>();
                list.Add(site);
            }
        }

        void ClearPlantingSites()
        {
            _plantingSites.Clear();
            _sitesByKind.Clear();
            _kindCursor.Clear();
            _nextPlantingSite = 0;
            _kindRotation = 0;
        }

        // =====================================================================
        //  Runtime cell swap - the freestyle Cell Selector toy's one entry point
        // =====================================================================

        /// <summary>
        /// The configs this cell lists BY REFERENCE (an arcade cell's intensities or course variants). Read-only:
        /// the Cell owns the environment (CLAUDE.md - "the Cell owns the environment, minigames/toys don't build
        /// parallel systems").
        ///
        /// <para>A freestyle cell lists its worlds in a catalog and none here: a reader that must work for both
        /// (the Cell Selector, the corridor of cells) walks <see cref="ConfigCount"/> / <see cref="ListingAt"/> and
        /// takes the one it wants with <see cref="ConfigAt"/> (Cell.ConfigList.cs).</para>
        /// </summary>
        public IReadOnlyList<CellConfigDataSO> AvailableConfigs => CellConfigs;

        /// <summary>True while a <see cref="RequestCellSwap"/> is retiring + rebuilding.</summary>
        public bool IsSwappingConfig => _swapping;

        /// <summary>
        /// The first config with no authored <c>EnvironmentPrefab</c> — the world
        /// <see cref="CellTypeChoiceOptions.EnvironmentFree"/> boots into, chosen because an
        /// authored environment costs a multi-second veiled build and entering Menu_Main should
        /// not. Null when every config authors an environment.
        ///
        /// <para><b>Environment-free is NOT the same as BARE</b>, and conflating them shipped a
        /// bug the moment a second environment-free config existed. This property answers "what
        /// is cheap to BUILD" — it says nothing about what the cell then grows. The Lattice cell
        /// authors no environment at all (so it boots instantly, correctly) and then grows a
        /// 21,600-prism forest out of eight seeds. Anything that wants an EMPTY WORLD rather than
        /// a cheap load wants <see cref="BareCanvasConfig"/>.</para>
        /// </summary>
        public CellConfigDataSO EnvironmentFreeConfig
        {
            get
            {
                int index = FirstListed(CellCatalogSO.Traits.Environment, has: false);
                return index >= 0 ? ConfigAt(index) : null;
            }
        }

        /// <summary>
        /// The first config that grows NOTHING: no authored <c>EnvironmentPrefab</c> <b>and</b> a
        /// <c>SpawnProfile</c> that lists no flora and no fauna. This is the empty world — what
        /// the Wanderway run hands the cell so a wander happens in open space instead of inside
        /// a world the player is trying to leave.
        ///
        /// <para>It is a PREDICATE over the authored data rather than a new serialized field, so
        /// there is no reference to forget to wire and no way for a cell to claim a canvas that
        /// is not actually bare. Falls back to <see cref="EnvironmentFreeConfig"/> so a cell that
        /// authors no bare config still gets the cheapest world it has rather than nothing —
        /// degraded, never broken.</para>
        ///
        /// <para>Split out from <see cref="EnvironmentFreeConfig"/> when the Lattice cell landed:
        /// it is environment-free (cheap to build) but the opposite of bare (it grows a forest),
        /// so the single "first config with no EnvironmentPrefab" test stopped meaning one thing.
        /// See Docs/ECOSYSTEM.md §36.10.</para>
        /// </summary>
        public CellConfigDataSO BareCanvasConfig
        {
            get
            {
                int index = FirstListed(CellCatalogSO.Traits.BareCanvas);
                return index >= 0 ? ConfigAt(index) : EnvironmentFreeConfig;
            }
        }

        /// <summary>
        /// Does THIS config grow nothing — no authored <c>EnvironmentPrefab</c> and a
        /// <c>SpawnProfile</c> listing no flora and no fauna? The one-config half of
        /// <see cref="BareCanvasConfig"/>, split out because a second reader arrived that asks
        /// about a config it already has rather than searching for one.
        ///
        /// <para>It is the answer to a question <c>EnvironmentPrefab == null</c> looks like it
        /// answers and does not: that field says how a world is BUILT (laid up front, or grown),
        /// and MOST environment-free configs are not empty at all — the Lattice cell IS twelve
        /// colonies, the Arboretum IS sixteen specimens, and every Rampage, Tollway and Wrecking
        /// Ball cell grows its whole forest. Docs/ECOSYSTEM.md §36.10's rule, met by its third
        /// reader.</para>
        /// </summary>
        public static bool IsBareCanvas(CellConfigDataSO config)
        {
            if (!config || config.EnvironmentPrefab != null) return false;

            var profile = config.SpawnProfile;
            // No profile at all is as bare as it gets.
            if (!profile) return true;
            if (profile.SupportedFloras is { Count: > 0 }) return false;
            if (profile.SupportedFaunas is { Count: > 0 }) return false;
            return true;
        }

        // ── Satellite cells ──────────────────────────────────────────────────

        /// <summary>
        /// True when this cell was brought up by <see cref="InitializeSatellite"/> rather than by
        /// the scene's own <c>OnInitializeGame</c>. A satellite must never raise the
        /// <see cref="EnvironmentLoadVeil"/>: the veil is a full-screen hold, and a satellite by
        /// definition builds while the player is still using the scene it sits beside.
        /// </summary>
        public bool IsSatellite { get; private set; }

        /// <summary>
        /// Prism-lay stride for a SATELLITE's authored environment: at N, every dense trail lays
        /// every Nth prism (<see cref="PrismLayDecimation"/>) - the same shape at a fraction of
        /// the prisms, colliders and spatial-index load, beside a menu that is still running.
        /// Set by the preview arena before <see cref="InitializeSatellite"/>; honoured ONLY while
        /// <see cref="IsSatellite"/> - a real scene cell always builds its world in full. It
        /// lives on the cell rather than as a scope around InitializeSatellite because the
        /// environment build can be DEFERRED (<see cref="DeferredEnvironmentBuild"/>), which
        /// would escape any caller-side scope.
        /// </summary>
        public int SatellitePrismStride { get; set; } = 1;

        /// <summary>
        /// A SATELLITE's membrane and nucleus at this many times their authored size (the voyages' cells, Shombith
        /// 2026-11-16: "make the cell big by 50%"). The membrane's radius grows with it, so everything that reads
        /// <see cref="MembraneRadius"/> or <see cref="SenseRadius"/> (the density grids, spawn points, the Ark's
        /// approach, the leash) sees the bigger world; the config's environment mass keeps its authored size. Set
        /// BEFORE <see cref="InitializeSatellite"/>. Honoured only while <see cref="IsSatellite"/>; 1 = as authored.
        /// </summary>
        public float SatelliteSizeScale { get; set; } = 1f;

        /// <summary>
        /// A SATELLITE whose life is born all through its open water (the voyages' cells, Shombith 2026-11-17: "the cell
        /// is not big and all crystals and everything come in the same spot"): every fauna birth that has no band and no
        /// pen of its own, and every flora planting, lands at a fresh volume-uniform point between the nucleus and the
        /// membrane (<see cref="CellLifeSpawnerBase.RandomPointInCytoplasm"/>) instead of the wave's one feeding ground,
        /// the densest mass (the environment at the core, or the Ark under a lure) or an authored planting site. Placement
        /// only: diets, steering, populations and every creature's own goal picks are untouched, so the hearts (the
        /// elemental crystals) start spread across the bigger cell. Set BEFORE <see cref="InitializeSatellite"/>. Honoured
        /// only while <see cref="IsSatellite"/>; false = as authored.
        /// </summary>
        public bool ScatterLifeSpawns { get; set; }

        /// <summary>
        /// Opt a SATELLITE into running its life spawner. Default false - the mode preview's
        /// satellites are structure-only, because a seeded ecology is most of a second world's
        /// frame cost beside a menu that is still running (see <see cref="StartSpawnerForMode"/>).
        /// The Arkway's traversal cells are the shipped opt-in: their whole mechanic IS the food
        /// web (fauna waves in the controlling colour attack or defend the Ark), so they pay for
        /// their ecology deliberately - thinned by <see cref="SatellitePrismStride"/> and scaled
        /// down by <see cref="RuntimePopulationScale"/> so three of them stay inside the
        /// Wanderway-stock envelope. Set BEFORE <see cref="InitializeSatellite"/>: the spawner
        /// starts inside it. Honoured only while <see cref="IsSatellite"/>; a scene cell always
        /// runs its spawner.
        /// </summary>
        public bool SatelliteEcologyEnabled { get; set; }

        /// <summary>
        /// Opt a SATELLITE into its cytoplasm: the drifting shard field that points at the cell's crystal (a satellite
        /// otherwise runs none, see <see cref="SpawnCytoplasm"/>). The Ark escort's worlds are the opt-in (Garrett,
        /// 2026-11-01: "the cells should have their own shards (cytoplasm) that help find their own crystal"): the field
        /// is bound to the satellite's own runtime, so its shards point at that world's crystal, and it is thinned by
        /// <see cref="SatelliteCytoplasmSpacingScale"/> because three worlds stand at once. Set BEFORE
        /// <see cref="InitializeSatellite"/>. Honoured only while <see cref="IsSatellite"/>.
        /// </summary>
        public bool SatelliteCytoplasmEnabled { get; set; }

        /// <summary>A satellite's shard spacing over its config's (1 = as authored; 1.5 = about 30% of the shards).</summary>
        public float SatelliteCytoplasmSpacingScale { get; set; } = 1.5f;

        /// <summary>
        /// Runtime multiplier over every flora/fauna population this cell resolves, composed on
        /// top of the profile's own authored scales inside <see cref="ResolveFaunaPopulation"/> /
        /// <see cref="ResolveFloraPopulation"/> - so, like
        /// <see cref="SpawnProfileSO.FaunaPopulationScale"/>, it moves seed floors AND caps
        /// together and reaches every producer through the Cell's one resolver. PRODUCTION
        /// GATING only (Docs/ECOSYSTEM.md §0 permits it): lowering it never culls a living thing,
        /// it only shrinks what future seeding and reproduction may produce. Default 1 = exactly
        /// the authored ecology. Set by code (the Arkway sets it on its satellite traversal
        /// cells); deliberately not serialized, so a scene cell cannot be quietly authored
        /// lighter than its profile says.
        /// </summary>
        public float RuntimePopulationScale { get; set; } = 1f;

        /// <summary>
        /// The FLORA's share of <see cref="RuntimePopulationScale"/>: flora populations resolve at
        /// RuntimePopulationScale x this, fauna at RuntimePopulationScale alone. Default 1 (both alike). A voyage doubles
        /// its cells' creatures but keeps their plants near authored (a plant is the cell's growing prism mass, which
        /// every sense, sweep and draw pays for; 2026-11-17). Production gating only, like the scale it shares; set by
        /// code, never serialized.
        /// </summary>
        public float RuntimeFloraShare { get; set; } = 1f;

        /// <summary>
        /// Creatures born in this cell stop animating their rigs while no camera sees them (their Animators cull
        /// completely; the body still swims where its code steers it). Off by default; a voyage on a phone sets it on its
        /// cells (VoyageToyDefinitionSO.StillOffscreenCreatures, Shombith 2026-11-20). Set by code, never serialized.
        /// </summary>
        public bool CullOffscreenAnimation { get; set; }

        /// <summary>
        /// Hand this cell its OWN runtime data instance. <b>Must be called while the cell is still
        /// inactive</b>, before <c>OnEnable</c> has run.
        ///
        /// <para>That timing is the whole point and it is not a nicety: <c>OnEnable</c> clears
        /// <c>runtime.Config</c> to stop a stale config leaking across a scene load, and
        /// <see cref="CellRuntimeDataSO"/> is a shared ASSET — so a satellite instantiated straight
        /// from the prefab would wipe the config out from under the live scene cell that is using
        /// the same asset. Instantiate the cell under an INACTIVE parent, bind here, then activate.</para>
        /// </summary>
        public void BindSatelliteRuntime(CellRuntimeDataSO instance)
        {
            if (!instance)
            {
                CSDebug.LogWarning($"[Cell {ID}] BindSatelliteRuntime needs an instance - ignored.");
                return;
            }

            IsSatellite = true;
            runtime = instance;
        }

        /// <summary>
        /// Bring this cell up at runtime as a <b>satellite</b> of an already-running scene: a
        /// second, fully-isolated cell that lives alongside the scene's own one instead of
        /// replacing it. Call after the cell has been activated and
        /// <see cref="BindSatelliteRuntime"/> has given it its own runtime data.
        ///
        /// <para>Everything that makes two cells safe together is already per-instance — the
        /// volume summation id (<c>_volumeCellId</c>, handed out from a static counter in
        /// <c>OnEnable</c>), the spatial-index bindings keyed by it, the block/domain/fauna books,
        /// and every lattice colony frontier (all keyed by <c>this</c>). What is NOT per-instance
        /// is the <see cref="CellRuntimeDataSO"/>, which is a shared ASSET — which is what
        /// <see cref="BindSatelliteRuntime"/> exists to hand over, and why it must run first.</para>
        ///
        /// <para>This is the opposite trade from <see cref="RequestCellSwap"/>: a swap replaces the
        /// world and keeps the collider budget flat, a satellite keeps the world and pays for a
        /// second one. Use it only when the scene's own cell must survive untouched — the mode
        /// preview's windowed arena is the case it was written for — and state the collider-budget
        /// impact when you do (Docs/ECOSYSTEM_MASTERPLAN.md §4).</para>
        ///
        /// <para>Mass is conserved: nothing here is on a clock. A satellite is created by an
        /// explicit player action and removed by one, the same event class as a cell swap or a
        /// scene load (Docs/ECOSYSTEM.md §19).</para>
        /// </summary>
        /// <param name="config">The world this satellite becomes. Latched before
        /// <c>AssignConfig</c> runs, so the scene's own config-choice rules never apply to it.</param>
        public bool InitializeSatellite(CellConfigDataSO config)
        {
            if (!Application.isPlaying) return false;

            if (!config)
            {
                CSDebug.LogWarning($"[Cell {ID}] InitializeSatellite needs a config - ignored.");
                return false;
            }

            if (!runtime)
            {
                CSDebug.LogError($"[Cell {ID}] InitializeSatellite before BindSatelliteRuntime - " +
                                 "a satellite sharing the scene cell's runtime asset would fight it " +
                                 "over one Config, one crystal list and one stats table.");
                return false;
            }

            IsSatellite = true;

            // A satellite is not part of the scene's game lifecycle: OnInitializeGame belongs to
            // the scene's own cell, and letting a later raise reach this one would re-run its
            // whole bootstrap underneath a player who is flying in it.
            if (gameData != null)
                gameData.OnInitializeGame.OnRaised -= Initialize;

            // Latch the config before Initialize: AssignConfig is deliberately sticky on
            // runtime.Config, so pre-setting it makes the scene's Random / IntensityWise /
            // EnvironmentFree choice rules a no-op here rather than something to work around.
            runtime.Config = config;

            // AssignConfig also seeds the fauna release gate, and we just made it return early -
            // so seed it here or a sealed biome opens itself on the first spawner tick.
            if (config.SpawnProfile)
                FaunaReleaseTier = config.SpawnProfile.InitialFaunaReleaseTier;

            Initialize();

            // A scene cell finishes its bootstrap (cytoplasm, modifiers, spawner) on the first
            // crystal event - see OnCellItemUpdated. A satellite has its own runtime instance
            // and no CrystalManager feeding it, so that event never comes: run the completion
            // here. The life-SPAWNER and CYTOPLASM halves are deliberately no-ops for satellites
            // (each gates on IsSatellite): a preview is the mode's structure, and the ecology -
            // flora, fauna, their element hearts - plus the SnowChanger's ~4k drifting shard
            // motes are the bulk of a second world's frame cost beside a menu that is still
            // running.
            InitilizePostFirstCellItem();
            return true;
        }

        /// <summary>
        /// Retire this satellite's world the way a cell swap retires one — and NOT the way a
        /// plain <c>Destroy(root)</c> would, which is how the first preview teardown corrupted
        /// the prism pool: pooled prisms (the vessel's trail laid in the arena) were destroyed
        /// outright, and a pool whose accounting is corrupted breaks every trail in the scene,
        /// including the menu world the player returns to.
        ///
        /// <para>What it does, in the swap's own order: cancel any pending deferred build, stop
        /// the spawner, detach every vessel's trail bookkeeping (a <c>Trail</c> dereferences its
        /// prisms without null guards, so nothing may hold a reference to mass that is about to
        /// leave), gather the world into a retiring root, return the POOLED prisms to their pool,
        /// clear this cell's bookkeeping, and un-pause the spawners. The retiring root — now
        /// holding only instantiated mass — is <b>returned to the caller to drain over frames</b>
        /// (a 10-20k-prism world destroyed in one frame is a multi-second freeze), because this
        /// cell is itself about to be destroyed and cannot outlive its own drain coroutine.</para>
        ///
        /// <para>There is no suction animation on the way out: the arena sits far outside every
        /// camera's far clip and the window that showed it is already gone, so the removal is
        /// unseen — the same clause the microscene conveyor's off-screen transport rides.
        /// Mass conservation holds: this runs only from the explicit player action of leaving
        /// the preview (Docs/ECOSYSTEM.md §19).</para>
        /// </summary>
        /// <returns>The retiring root for the caller to drain and destroy, or null when there
        /// was nothing to retire.</returns>
        public GameObject StrikeSatelliteWorld()
        {
            if (!IsSatellite)
            {
                CSDebug.LogError($"[Cell {ID}] StrikeSatelliteWorld on a non-satellite cell - " +
                                 "refused. A scene cell's world is retired by RequestCellSwap.");
                return null;
            }

            // The scene is closing: its unload takes this world, and a retiring root made now is left behind
            // (WorldIsClosing, E-c703a8f80b). Every caller already handles "no root".
            if (WorldIsClosing) return null;

            if (_deferredEnvironmentBuild != null)
            {
                StopCoroutine(_deferredEnvironmentBuild);
                _deferredEnvironmentBuild = null;
            }

            StopSpawner();
            SetVesselTrailsDetached(pauseSpawners: true);

            var retiring = RetireWorldIntoSuctionRoot(clearLooseTrailMass: true, out var pooledRetiring);

            for (int i = 0; i < pooledRetiring.Count; i++)
            {
                var block = pooledRetiring[i];
                if (!block) continue;
                block.transform.SetParent(null, false);
                block.ReturnToPool();
            }
            pooledRetiring.Clear();

            // The same bookkeeping reset the swap performs once its drain completes. Here it runs
            // BEFORE the drain: the caller drains after this cell is gone, and a prism destroyed
            // then finds its cell binding already cleared instead of dangling.
            trackedBlocks.Clear();
            domainBlockCounts.Clear();
            PrismSpatialIndex.Instance?.ClearAllCellBindings(_volumeCellId);
            gridTracked.Clear();
            _replicatedDominantDomain = null;
            ResetVolumeAccounting();
            liveFaunaCounts.Clear();
            liveFloraCounts.Clear();
            liveFauna.Clear();
            GyroidColonyFrontier.Clear(this);
            NestedGyroidColony.Clear(this);
            SchwarzPColonyFrontier.Clear(this);
            SchwarzPTileRegistry.Clear(this);
            QuasicrystalColonyFrontier.Clear(this);
            QuasicrystalHeartRegistry.Clear(this);
            phase = CellPhase.Calm;
            SyncShieldFoodFiling();

            SetVesselTrailsDetached(pauseSpawners: false);

            return retiring;
        }

        /// <summary>The swap drain's frame slice (see <see cref="ReleaseRetiredWorld"/>).</summary>
        const double DefaultReleaseSliceMs = 12.0;

        int _lastReleaseParkedCount;
        int _lastReleaseDestroyedCount;

        /// <summary>
        /// The bookkeeping a retired world leaves behind (the same set ResetCell clears). Run AFTER the drain:
        /// every destroyed prism's OnDestroy routes through RemoveBlock, so clearing first would be undone.
        /// </summary>
        void ResetBooksAfterRetire()
        {
            trackedBlocks.Clear();
            domainBlockCounts.Clear();
            PrismSpatialIndex.Instance?.ClearAllCellBindings(_volumeCellId);
            gridTracked.Clear();
            _replicatedDominantDomain = null;
            ResetVolumeAccounting();
            liveFaunaCounts.Clear();
            liveFloraCounts.Clear();
            liveFauna.Clear();
            // The gyroid colony's frontier is a POPULATION-level book of open octagons, so it
            // outlives any individual plant by design - which means only the cell can retire it.
            // Left behind, the next world grown here inherits the dead one's sites and plants
            // daughters into lattice that no longer exists (the Cell Selector swaps worlds in
            // the very scene this colony ships in). Keyed by cell, so this touches no other.
            GyroidColonyFrontier.Clear(this);
            NestedGyroidColony.Clear(this);
            SchwarzPColonyFrontier.Clear(this);
            SchwarzPTileRegistry.Clear(this);
            QuasicrystalColonyFrontier.Clear(this);
            QuasicrystalHeartRegistry.Clear(this);
            phase = CellPhase.Calm;
            SyncShieldFoodFiling();
            _nucleusControlRadiusSqr = 0f;
        }

        bool _swapping;

        /// <summary>
        /// Become <paramref name="config"/>: retire the current world and rebuild from the new
        /// config. This is the opt-in half of <see cref="CellTypeChoiceOptions.EnvironmentFree"/>
        /// - freestyle scenes boot empty (fast) and the player pays a load only when they ask
        /// for a world, through the Cell Selector toy.
        ///
        /// Re-selecting the SAME config is legal and meaningful: it is the reset (clear the
        /// world, grow it back fresh).
        ///
        /// <b>Continuity of existence (platform law):</b> the retiring world does not pop out.
        /// Everything the cell owns is gathered under one root that SUCTIONS to a point over
        /// <see cref="retireSuctionSeconds"/> - the same sanctioned transition the microscene
        /// conveyor uses to transport its stock - and is only released once it is gone from
        /// sight. The new world then streams back in behind an <see cref="EnvironmentLoadVeil"/>,
        /// blooming prism by prism through the canonical lay path.
        ///
        /// <b>Mass conservation:</b> this is not decay. Nothing here is on a clock, no prism
        /// ages out, and no population is culled to hit a number. A cell swap is an explicit,
        /// player-initiated world change - the same class of event as a scene load, which has
        /// always ended a cell's mass - and it is the ONLY thing that removes this mass.
        /// See Docs/ECOSYSTEM.md §19.
        /// </summary>
        /// <param name="config">The config to become. Must be non-null.</param>
        /// <param name="clearLooseTrailMass">
        /// Also retire the POOLED prisms the cell tracks (the vessels' accumulated trail) -
        /// the "reset the scene" half of the toy. Instantiated mass that belongs to a closed
        /// toy system (the Wanderway conveyor transports its own fixed stock) is never touched
        /// either way.
        /// </param>
        /// <returns>False when the swap could not start (no config, edit mode, already swapping).</returns>
        public bool RequestCellSwap(CellConfigDataSO config, bool clearLooseTrailMass = true)
        {
            if (!config)
            {
                CSDebug.LogWarning($"[Cell {ID}] RequestCellSwap called with a null config - ignored.");
                return false;
            }
            if (!Application.isPlaying) return false;

            // A guest of a host-decided cell never swaps locally: it asks the host, and the swap reaches
            // every peer (this one included) as the host's replicated config (Cell.ConfigReplication.cs).
            switch (CurrentSwapRoute)
            {
                case SwapRoute.AskHost:
                    return TryGetComponent(out CellNetworkSync sync) && sync.AskHostToSwap(config, clearLooseTrailMass);
                case SwapRoute.Refuse:
                    CSDebug.LogVerbose(CSLogChannel.Ecology,
                        $"[Cell {ID}] Swap refused: the host decides this cell's config and is not reachable yet.");
                    return false;
            }
            return BeginLocalSwap(config, clearLooseTrailMass);
        }

        /// <summary>The swap itself, on THIS peer: the host's own swap, or the host's decision arriving on a
        /// guest (<see cref="ApplyHostConfigSwap"/>). Never routed.</summary>
        bool BeginLocalSwap(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            if (!config || !Application.isPlaying) return false;
            if (_swapping || _retiringForSceneExit) return false;
            if (WorldIsClosing) return false;   // a swap's first step is the retiring root (E-c703a8f80b)
            if (!runtime)
            {
                CSDebug.LogWarning($"[Cell {ID}] RequestCellSwap needs a CellRuntimeDataSO - ignored.");
                return false;
            }

            _configFromHost = false;
            RaiseConfigChosen(config, isSwap: true, clearLooseTrailMass);
            StartCoroutine(SwapCellConfigRoutine(config, clearLooseTrailMass));
            return true;
        }

        IEnumerator SwapCellConfigRoutine(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            _swapping = true;
            WorldRetiredForSceneExit = false;   // the swap stands a new world
            // A world swap is a load the player waits through behind the veil, so with Record
            // Insight Mode armed (FrogletTools > Performance > Performance Benchmark > Load Time
            // Insights) it records like a game launch: the suction and release below, then the
            // build's own spans (layout bake, streamed lay, settle), ending when the veil lifts.
            LoadInsights.BeginLoad($"Cell swap -> {config.CellName}");
            if (CSDebug.IsVerbose(CSLogChannel.Ecology))
                CSDebug.LogVerbose(CSLogChannel.Ecology,
                    $"[Cell {ID}] Cell swap -> {config.CellName} " +
                    $"(environment: {(config.EnvironmentPrefab ? config.EnvironmentPrefab.name : "none")}).");

            // A boot-time deferred build that has not fired yet would otherwise land AFTER
            // the swap and stack a second environment on the new world.
            if (_deferredEnvironmentBuild != null)
            {
                StopCoroutine(_deferredEnvironmentBuild);
                _deferredEnvironmentBuild = null;
            }

            // Stop producing before retiring, or the spawner seeds lifeforms into a world
            // that is already suctioning away.
            StopSpawner();

            // Trails dereference their prisms without null guards (Trail.LookAhead / Project,
            // the Squirrel's TrailFollower), so every vessel must let go of the retiring mass
            // BEFORE it leaves. Pen-up too: nobody lays new trail into a world being replaced.
            SetVesselTrailsDetached(pauseSpawners: true);

            var retiring = RetireWorldIntoSuctionRoot(clearLooseTrailMass, out var pooledRetiring);

            // ── Suction (continuity law) ──────────────────────────────────────
            float duration = retireSuctionSeconds > 0.01f ? retireSuctionSeconds : DefaultRetireSuctionSeconds;
            int suctionSpan = LoadInsights.Begin(LoadInsightCategory.ScriptedDelay,
                $"Cell swap: the retiring world suctions away ({duration:F1}s)", isWait: true);
            yield return SuctionRetiringWorld(retiring, duration);
            LoadInsights.End(suctionSpan);
            int trailSpan = LoadInsights.Begin(LoadInsightCategory.Environment,
                $"Cell swap: {pooledRetiring.Count} pooled trail prisms return to their pool");

            yield return ReturnRetiredTrailToPool(pooledRetiring);
            LoadInsights.End(trailSpan);

            int releaseSpan = LoadInsights.Begin(LoadInsightCategory.Environment,
                "Cell swap: the retired world is released (500 prisms a frame)");
            yield return ReleaseRetiredWorld(retiring);
            LoadInsights.End(releaseSpan);

            // After the drain: every prism's OnDestroy routes through RemoveBlock, so
            // clearing first would just be undone (and would mutate mid-iteration).
            ResetBooksAfterRetire();

            // ── Become the new config ────────────────────────────────────────
            // Direct write: AssignConfig is deliberately sticky (it must never re-roll under
            // a streaming environment), so a swap is the one sanctioned re-assignment.
            runtime.Config = config;

            // Membrane + nucleus first (the grids are sized off the membrane), THEN the grids,
            // THEN the environment - an immediate build would otherwise file its first prisms
            // into grids SetupDensityGrids is about to dispose.
            SpawnVisuals(spawnEnvironment: false);
            SetupDensityGrids();
            ResetVolumes();
            SpawnCytoplasm();
            ApplyModifiers();

            runtime.EnsureCellStats(ID);
            UpdateCellStats();

            // The veil raised inside BuildEnvironmentNow holds the screen while the world
            // streams in - the same treatment a boot-time build gets.
            BuildEnvironmentNow();
            if (LoadInsights.IsRecording)
            {
                if (EnvironmentLoadVeil.IsCovering) EnvironmentLoadVeil.Released += CompleteSwapRecording;
                else LoadInsights.CompleteLoad("Cell swap: nothing to build behind a veil");
            }

            // Let the lay drain before life returns, so flora/fauna seed into a finished world
            // rather than racing it. The deadline mirrors the veil's own stall cap: a wedged
            // build must never wedge the cell with it.
            float layDeadline = Time.unscaledTime + 240f;
            while (PrismTrailBuilder.IsLayingInProgress && Time.unscaledTime < layDeadline)
                yield return null;

            StartSpawnerForMode();
            SetVesselTrailsDetached(pauseSpawners: false);

            _swapping = false;
            CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] Cell swap complete -> {config.CellName}.");
            RaisePopulationReady();
        }

        /// <summary>The swap's Load Time Insights recording ends when the player can see the new
        /// world: the veil lifts once every prism is laid and grown.</summary>
        static void CompleteSwapRecording()
        {
            EnvironmentLoadVeil.Released -= CompleteSwapRecording;
            LoadInsights.CompleteLoad("Cell swap: the new world is laid and grown, the veil lifts");
        }

        /// <summary>
        /// Send the retired loose trail back to its pool, newest first, in 12 ms slices.
        ///
        /// WHY (B36, Docs/PartySystem/BUGS.md): one Menu_Main swap returned 76,115 pooled prisms
        /// in a single 24.2 s frame (Garrett's 29 Oct Load Time Insights capture), long enough
        /// for Relay to drop a hosting player. The prisms are the retiring root's children in
        /// list order, and detaching a transform shifts every later sibling, so detaching from
        /// the front costs the square of the count; from the back each detach is constant. The
        /// slice caps what is left. The world has already suctioned out of sight, so the prisms
        /// still waiting under the root for a later frame are not seen.
        /// </summary>
        IEnumerator ReturnRetiredTrailToPool(List<Prism> pooledRetiring)
        {
            const double ReturnSliceMs = 12.0;
            double msPerTick = 1000.0 / System.Diagnostics.Stopwatch.Frequency;
            long sliceStart = System.Diagnostics.Stopwatch.GetTimestamp();

            // Pooled prisms go back to their pool (destroying one corrupts the pool's
            // accounting). Detach with worldPositionStays:FALSE so the suction factor is not
            // baked into their localScale on the way out. Clear the GPU stamp first —
            // ClearPrismStamps on the next Initialize also covers it, but a prism that sits
            // in the pool with a live suction Duration would replay on the next pull.
            for (int i = pooledRetiring.Count - 1; i >= 0; i--)
            {
                var block = pooledRetiring[i];
                if (!block) continue;
                block.ClearSuctionClockStamp();
                block.transform.SetParent(null, false);
                block.ReturnToPool();

                if (i > 0 && (System.Diagnostics.Stopwatch.GetTimestamp() - sliceStart) * msPerTick >= ReturnSliceMs)
                {
                    yield return null;
                    sliceStart = System.Diagnostics.Stopwatch.GetTimestamp();
                }
            }
            pooledRetiring.Clear();
        }

        /// <summary>
        /// Drain the suctioned world over frames. A 35k-prism world destroyed in one frame is
        /// a multi-second freeze (every <c>Prism.OnDestroy</c> unregisters from the spatial
        /// index and unbinds from this cell), and it would land right where the player is
        /// waiting to see the new world. The root is already suctioned to a point, so nothing
        /// is visible while it drains.
        /// </summary>
        IEnumerator ReleaseRetiredWorld(GameObject retiring, double releaseSliceMs = DefaultReleaseSliceMs)
        {
            _lastReleaseParkedCount = 0;
            _lastReleaseDestroyedCount = 0;
            if (!retiring) yield break;

            // A time slice, not a count: 500 a frame took 1.1-1.4 s for 4,259 Garland prisms in the Orrery swap
            // captures because the frames were slow, not the work (T-20261021-a743, handed over by Garrett).
            // Destroy is deferred to the end of the frame, where the slice cannot see its cost (every
            // Prism.OnDestroy unregisters), so deferred destroys keep the old per-frame cap.
            double sliceMs = releaseSliceMs > 0.0 ? releaseSliceMs : DefaultReleaseSliceMs;
            const int MaxDeferredDestroysPerFrame = 500;
            double msPerTick = 1000.0 / System.Diagnostics.Stopwatch.Frequency;
            var prisms = retiring.GetComponentsInChildren<Prism>(true);
            long sliceStart = System.Diagnostics.Stopwatch.GetTimestamp();
            int destroysThisFrame = 0;
            // Newest first, as ReturnRetiredTrailToPool does: the environment is one container of thousands of
            // prisms, and detaching from the front of a parent shifts every later sibling (the square of the count).
            for (int i = prisms.Length - 1; i >= 0; i--)
            {
                var p = prisms[i];
                if (!p) continue;
                if (!EnvironmentPrismPool.TryRelease(p))
                {
                    Destroy(p.gameObject);
                    destroysThisFrame++;
                    _lastReleaseDestroyedCount++;
                }
                else
                {
                    _lastReleaseParkedCount++;
                }
                if (destroysThisFrame >= MaxDeferredDestroysPerFrame
                    || (System.Diagnostics.Stopwatch.GetTimestamp() - sliceStart) * msPerTick >= sliceMs)
                {
                    yield return null;
                    sliceStart = System.Diagnostics.Stopwatch.GetTimestamp();
                    destroysThisFrame = 0;
                }
            }

            // Whatever is left (lifeform bodies, the old membrane / nucleus / cytoplasm) dies
            // with the root.
            if (retiring) Destroy(retiring);
            yield return null; // let the deferred destroys land before the bookkeeping reset
        }

        /// <summary>
        /// The retiring world eases away to a point over <paramref name="duration"/> (continuity law): the prisms
        /// converge on their GPU stamp, everything else rides the root's scale.
        /// </summary>
        IEnumerator SuctionRetiringWorld(GameObject retiring, float duration)
        {
            float elapsed = 0f;
            StampRetiredWorldSuction(retiring, duration);
            while (elapsed < duration && retiring)
            {
                elapsed += Time.unscaledDeltaTime;
                float t = Mathf.Clamp01(elapsed / duration);
                // Smoothstep out, so the world eases away rather than snapping small.
                // Instanced prism companions ignore parent scale (Docs/PRISM_ANIMATION.md
                // §3.8 #1 / §5 C9) — those converge on the GPU stamp above. This remaining
                // write is for the NON-PRISM riders on the same root (membrane / nucleus /
                // cytoplasm / lifeform spindles).
                float eased = 1f - (t * t * (3f - 2f * t));
                retiring.transform.localScale = Vector3.one * Mathf.Max(SuctionFloorScale, eased);
                yield return null;
            }
        }

        /// <summary>Never exactly zero - a zero-scale parent makes every child's lossyScale degenerate.</summary>
        const float SuctionFloorScale = 0.002f;

        /// <summary>
        /// GPU-stamp every prism under the retiring root toward this cell's world centre
        /// (Docs/PRISM_ANIMATION.md §5 C9). Companion entities ignore parent scale, so the
        /// root write that still runs for membrane / nucleus / cytoplasm / spindles cannot
        /// move instanced mass — the stamp is the visual.
        /// </summary>
        void StampRetiredWorldSuction(GameObject retiring, float duration)
        {
            if (!retiring || duration <= 0.01f) return;
            Vector3 centre = transform.position;
            var prisms = retiring.GetComponentsInChildren<Prism>(true);
            for (int i = 0; i < prisms.Length; i++)
            {
                var prism = prisms[i];
                if (!prism) continue;
                prism.StampSuctionToward(centre, duration);
            }
        }

        /// <summary>
        /// Gather everything this cell owns under one root. Instanced prisms are GPU-stamped
        /// toward the cell centre (<see cref="StampRetiredWorldSuction"/>); this root's
        /// remaining scale write suctions membrane / nucleus / cytoplasm / lifeform non-prism
        /// parts that still ride the GameObject transform. The authored environment is one
        /// container of tens of thousands of prisms, so the expensive case costs one re-parent;
        /// lifeforms and (optionally) pooled trail prisms are re-parented individually.
        /// </summary>
        /// <param name="leaveSpawnedNetworkLifeForms">Do not re-parent a lifeform that is a spawned NetworkObject:
        /// Netcode refuses a parent that is not one and logs an exception per creature. The scene-exit retire sets
        /// it (the scene's own teardown takes those creatures); the swap keeps its behaviour.</param>
        GameObject RetireWorldIntoSuctionRoot(bool clearLooseTrailMass, out List<Prism> pooledRetiring,
            bool leaveSpawnedNetworkLifeForms = false)
        {
            var root = new GameObject($"Cell{ID}_RetiringWorld");
            root.transform.SetPositionAndRotation(transform.position, Quaternion.identity);
            var rootT = root.transform;

            // The authored environment. `environment == gameObject` is SpawnEnvironment's
            // pre-claim sentinel for "a build is pending" - there is nothing to retire.
            if (environment && environment != gameObject)
                environment.transform.SetParent(rootT, true);
            environment = null;

            for (int i = spawnedLifeForms.Count - 1; i >= 0; i--)
            {
                var lifeForm = spawnedLifeForms[i];
                if (!lifeForm) continue;
                if (leaveSpawnedNetworkLifeForms
                    && lifeForm.TryGetComponent(out NetworkObject netObject) && netObject.IsSpawned)
                    continue;
                lifeForm.transform.SetParent(rootT, true);
            }
            spawnedLifeForms.Clear();

            // Loose POOLED mass - the vessels' accumulated trail. A pooled prism is the one
            // that carries a return handler; instantiated mass (the environment, flora health
            // prisms, and a toy conveyor's transported stock) has none. Skipping the latter is
            // what leaves the Wanderway's closed, conserved belt intact through a cell swap.
            pooledRetiring = new List<Prism>();
            if (clearLooseTrailMass)
            {
                // Snapshot before re-parenting: nothing in SetParent should touch the
                // dictionary, but iterating a live collection while moving its keys around
                // the scene is not a bet worth taking.
                // Newest first: a trail container holds its prisms in lay order, and detaching
                // from the back of a parent is constant where detaching from the front shifts
                // every later sibling (B36: tens of thousands of trail prisms in one frame).
                var tracked = new List<Prism>(trackedBlocks.Keys);
                for (int i = tracked.Count - 1; i >= 0; i--)
                {
                    var block = tracked[i];
                    if (!block || block.OnReturnToPool == null) continue;
                    pooledRetiring.Add(block);
                    block.transform.SetParent(rootT, true);
                }
            }

            // The old config's own visuals. These are instantiated un-parented (world-space
            // siblings of the cell), so they need explicit collection.
            if (membrane) membrane.transform.SetParent(rootT, true);
            membrane = null;
            if (nucleus) nucleus.transform.SetParent(rootT, true);
            nucleus = null;
            if (spawnedCytoplasm) spawnedCytoplasm.transform.SetParent(rootT, true);
            spawnedCytoplasm = null;

            // The retiring world's warp field eases out with it (a no-op if it had none).
            WarpFieldRuntime.Release(this);

            return root;
        }

        /// <summary>
        /// Release every vessel's trail bookkeeping (and optionally pen-up its spawner) so no
        /// <see cref="Trail"/> or follower holds a reference to mass that is about to leave.
        /// <c>ClearTrails</c> only drops the bookkeeping - it never removes a prism - so this
        /// is not a mass sink.
        ///
        /// NOTE: <c>SetSpawnerPaused</c> is a single last-writer-wins flag, also used by the
        /// painting toy's pen-up between strokes. A swap taken mid-painting therefore un-pens a
        /// run that was between strokes; the runner re-asserts the pen at its next stroke
        /// boundary, so the cost is bounded to a short stretch of unwanted trail.
        /// </summary>
        void SetVesselTrailsDetached(bool pauseSpawners)
        {
            if (gameData?.Players == null) return;

            foreach (var player in gameData.Players)
            {
                var status = player?.Vessel?.VesselStatus;
                if (status == null) continue;
                // Interface refs skip Unity's null overload, so a vessel destroyed mid-swap
                // is still non-null by reference - test the object itself (same guard the toy
                // base uses for its exit gate).
                if (status is UnityEngine.Object destroyed && !destroyed) continue;

                var prismController = status.VesselPrismController;
                if (!prismController) continue;

                prismController.SetSpawnerPaused(pauseSpawners);
                if (!pauseSpawners) continue;

                status.AttachedPrism = null;
                prismController.ClearTrails();
            }
        }

        /// <summary>
        /// Re-measure the nucleus' WORLD radius (renderer bounds - mesh-agnostic, so
        /// morphed court meshes and world-radius requests are honored) and cache it
        /// as the node-control zone boundary. Called whenever the nucleus spawns or
        /// is resized/re-meshed; a missing nucleus clears the zone (legacy behavior).
        /// </summary>
        void RefreshNucleusControlRadius()
        {
            _nucleusControlRadiusSqr = 0f;
            NucleusVisualWorldRadius = MeasureNucleusWorldRadius();   // geometry, always

            // A nucleus a mode borrowed as play geometry is a wall, not a claim - no control
            // zone, so the cell keeps its whole-cell control + diet semantics. See
            // NucleusIsControlZone.
            if (!_nucleusIsControlZone) return;
            if (NucleusVisualWorldRadius <= 1e-3f) return;

            _nucleusControlRadiusSqr = NucleusVisualWorldRadius * NucleusVisualWorldRadius;
        }

        float MeasureNucleusWorldRadius()
        {
            if (nucleus == null) return 0f;

            var r = nucleus.GetComponentInChildren<Renderer>();
            if (r == null) return 0f;

            Vector3 ext = r.bounds.extents;
            return Mathf.Max(ext.x, Mathf.Max(ext.y, ext.z));
        }

        /// <summary>
        /// Resize the nucleus marker to a target WORLD radius (mesh-agnostic, via renderer bounds, so
        /// it works regardless of the prefab mesh's base size). Lets a mode repurpose the nucleus as
        /// its play boundary - e.g. Astro League uses it for the Sphere-shaped court (see
        /// <see cref="SetNucleusMesh"/> for the flat-walled polytope courts).
        /// Safe to call before the nucleus spawns: the target is cached and applied in SpawnVisuals.
        /// </summary>
        public void SetNucleusWorldRadius(float worldRadius)
        {
            if (worldRadius <= 0f) return;
            _pendingNucleusWorldRadius = worldRadius;
            ApplyNucleusWorldRadius();
            RefreshNucleusControlRadius();
        }

        void ApplyNucleusWorldRadius()
        {
            if (nucleus == null || _pendingNucleusWorldRadius <= 0f) return;

            var r = nucleus.GetComponentInChildren<Renderer>();
            if (r == null) return;

            Vector3 ext = r.bounds.extents;
            float current = Mathf.Max(ext.x, Mathf.Max(ext.y, ext.z));
            if (current < 1e-4f) return;

            nucleus.transform.localScale *= _pendingNucleusWorldRadius / current;
        }

        /// <summary>
        /// Replace the nucleus MESH so a mode can repurpose the nucleus as a NON-spherical play boundary
        /// (e.g. Astro League's ricochet courts - box/octagon/etc.), keeping the prefab's material so the
        /// glowing-cage look carries over. The mesh must be in world units centered on the origin; the
        /// nucleus renders it at unit scale. Race-proof: cached and applied in SpawnVisuals if the
        /// nucleus hasn't spawned yet. Pass null to leave the prefab mesh in place.
        /// </summary>
        public void SetNucleusMesh(Mesh mesh)
        {
            _pendingNucleusMesh = mesh;
            ApplyNucleusMesh();
            RefreshNucleusControlRadius();
        }

        void ApplyNucleusMesh()
        {
            if (nucleus == null || _pendingNucleusMesh == null) return;

            var mf = nucleus.GetComponentInChildren<MeshFilter>();
            if (mf == null) return;

            // sharedMesh on an instance only repoints THIS filter (doesn't mutate the prefab asset).
            mf.sharedMesh = _pendingNucleusMesh;
            if (nucleus.TryGetComponent(out NucleusMotion motion)) motion.HideParts();
            // The mesh is already world-sized, so render at unit scale - overrides the prefab's base
            // scale and any world-radius request (which targeted the original sphere mesh's bounds).
            nucleus.transform.localScale = Vector3.one;
        }

        void ResetVolumes()
        {
            teamVolumes[Domains.Jade] = 0;
            teamVolumes[Domains.Ruby] = 0;
            teamVolumes[Domains.Gold] = 0;
            teamVolumes[Domains.Blue] = 0;
        }

        void ApplyModifiers()
        {
            var cfg = cellConfigData;
            if (!cfg || cfg.CellModifiers == null) return;

            foreach (var modifier in cfg.CellModifiers)
                modifier.Apply(this);
        }

        void SpawnCytoplasm()
        {
            if (!cellConfigData || cellConfigData.CytoplasmPrefab == null) return;

            // A SATELLITE gets no cytoplasm. The SnowChanger literally spawns ~4k individual
            // "shard" GameObjects (its own field names) drifting through the cell - the spiky
            // star motes playtest reported as "shards in a lot of levels" - and a preview arena
            // paying a second cell's worth of them beside the running menu is atmosphere nobody
            // asked for at a frame cost everybody feels. Structure only; the scene cell's own
            // cytoplasm is untouched.
            // The one opt-in (SatelliteCytoplasmEnabled): an Ark escort's worlds, where the shards are how a pilot finds
            // each world's own crystal.
            if (IsSatellite && !SatelliteCytoplasmEnabled) return;

            // Guarded for repeat passes, exactly like the environment spawn: the field holds ONE
            // cytoplasm and every cleanup path (ResetCell, the swap retire, the toy re-parent) reads
            // only that field, so a second Instantiate would orphan the first - an untracked
            // SnowChanger drifting in the scene forever, invisible to the Cell that made it. The
            // Cell owns its visuals; owning them means never losing one.
            if (spawnedCytoplasm) return;

            using (LoadInsights.Measure(LoadInsightCategory.Environment,
                       $"Cytoplasm (SnowChanger) instantiate+init (cell {ID})"))
            {
                spawnedCytoplasm = Instantiate(cellConfigData.CytoplasmPrefab, transform.position, Quaternion.identity);
                spawnedCytoplasm.SetOrigin(transform.position);
                if (IsSatellite)
                {
                    // its OWN runtime (its crystal, its cell-items event), thinned, built when its crystal arrives
                    spawnedCytoplasm.Rebind(runtime);
                    spawnedCytoplasm.SpacingScale = SatelliteCytoplasmSpacingScale;
                    spawnedCytoplasm.InitializeWhenCrystalArrives = true;
                }
                spawnedCytoplasm.Initialize();
            }
        }

        void StartSpawnerForMode()
        {
            StopSpawner();

            // A SATELLITE runs no life spawner. The flight preview is the mode's STRUCTURE at a
            // fraction of the cost, and a seeded ecology is most of a second world's frame cost
            // while the menu is still running (Wildlife Liberation alone seeds ~519 fauna; a
            // lattice world grows tens of thousands of colony prisms plus one always-on heart
            // collider per plant). This is production GATING, which Docs/ECOSYSTEM.md §0 permits:
            // no seeds means reproduction, colony growth and heart drops never begin, and nothing
            // is ever culled. The gate sits ABOVE the spawner-class pick so it covers
            // RandomLifeSpawner and IntensityWiseLifeSpawner alike, and every start site
            // (satellite bootstrap, swap completion, RestartSpawnerForMode) by construction.
            // Stated cost: a GROWN world (Rampage's cactus belt IS its spawner's planting)
            // previews as its authored structure alone; the looking-phase miniature still models
            // the planting as markers (ModePreviewPlantingModel).
            //
            // SatelliteEcologyEnabled is the one opt-in: a satellite whose MECHANIC is the food
            // web (the Arkway's traversal cells) runs its spawner deliberately, paying for it
            // with a prism stride and a RuntimePopulationScale (see both properties).
            if (IsSatellite && !SatelliteEcologyEnabled)
            {
                CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] Satellite: life spawner suppressed - structure-only preview.");
                return;
            }

            activeSpawner = cellTypeChoiceOptions is CellTypeChoiceOptions.IntensityWise
                                                  or CellTypeChoiceOptions.CourseVariantWise
                ? intensitySpawner
                : randomSpawner;

            activeSpawner.Start(this, cellConfigData, runtime, gameData);

            LoadInsights.Mark($"Flora/fauna spawner started (cell {ID}, {activeSpawner.GetType().Name})");
            CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] Spawner started: {activeSpawner.GetType().Name}");
        }

        void StopSpawner()
        {
            if (activeSpawner == null) return;
            activeSpawner.Stop(this);
            activeSpawner = null;
            CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] Spawner stopped");
        }

        /// <summary>
        /// Stops and restarts the life spawner so its fixed-period fauna clock
        /// re-aligns to NOW. Used by modes whose scoring rides the fauna spawn cycle
        /// (Brood Rush realigns the 30s wave clock to the GO of the countdown -
        /// the spawner otherwise starts when the first crystal registers, which is
        /// during the ready screen). No-op until the cell has post-initialized.
        /// Note: a profile with flora re-runs its initial flora batch on restart -
        /// intended callers are fauna-only biomes.
        /// </summary>
        public void RestartSpawnerForMode()
        {
            if (!postInitilized || !cellConfigData) return;
            StartSpawnerForMode();
        }

        internal Transform GetCrystalTransform()
        {
            if (runtime != null && runtime.TryGetLocalCrystal(out var crystal) && crystal)
                return crystal.transform;

            CSDebug.LogWarning($"[Cell {ID}] No crystal found!");
            return null;
        }

        /// <summary>
        /// Sentinel default for AddBlock/RemoveBlock's spatialIndexId parameter:
        /// "resolve from block.SpatialIndexId". PrismSpatialIndex.BindCell passes
        /// the slot explicitly because at Register time the prism hasn't stored its
        /// returned id yet.
        /// </summary>
        internal const int UnknownSpatialIndex = int.MinValue;

        static int ResolveSpatialIndexId(Prism block, int explicitId) =>
            explicitId != UnknownSpatialIndex ? explicitId : block.SpatialIndexId;

        /// <summary>
        /// Files a prism into this cell's bookkeeping. ALL prisms enter the volume
        /// accounting ("volume is the spine" - trail, flora, and fauna bodies alike
        /// feed <see cref="LiveVolume"/>; membership lives in the spatial index's
        /// packed summation view, this method is its single writer). Only
        /// ENVIRONMENT mass (<paramref name="environmentMass"/> true, the default)
        /// also enters the targeting grids and per-domain counts: fauna bodies are
        /// volume, but they are neither fauna-seekable mass concentrations nor
        /// edible prey.
        /// </summary>
        public void AddBlock(Prism block, bool environmentMass = true, int spatialIndexId = UnknownSpatialIndex)
        {
            // `is null` (not `!block`) so destroyed-but-non-null Unity refs can still be
            // removed from trackedBlocks via the matching RemoveBlock path; otherwise
            // LiveBlockCount drifts upward when prisms die outside the normal flow.
            if (block is null) return;

            if (environmentMass && !trackedBlocks.ContainsKey(block))
            {
                // Snapshot the domain at registration time - RemoveBlock uses this snapshot
                // so a team change (steal) between Add and Remove can't desync the grids.
                Domains registeredDomain = block ? block.Domain : Domains.Blue;
                trackedBlocks[block] = registeredDomain;

                if (block)
                {
                    // Nucleus-interior mass is the territorial claim, not prey: it stays
                    // out of the TARGETING grids (fauna must never be led to mass they
                    // cannot eat) while still counting toward volume, per-domain counts,
                    // and the phase backstop. gridTracked remembers the classification so
                    // RemoveBlock stays symmetric even if the nucleus radius changes.
                    //
                    // SHIELDED mass is excluded for exactly the same reason, and it is the
                    // same rule: Docs/ECOSYSTEM.md §16.2 already removed shielded prisms
                    // from every herbivore's DIET (Consume is a no-op on super-shielded and
                    // only sheds the shield on shielded), but they stayed in the grids, so
                    // the density centroids kept STEERING swarms onto mass they had just
                    // been told they cannot eat - the residue behind §16.3's Skim Race
                    // stall, and fatal to a mode like Cleave whose arena IS a shielded
                    // structure. Shield state can change at runtime, so
                    // NotifyBlockShieldStateChanged re-files the prism on the transition.
                    //
                    // One transform.position read for the nucleus test AND all four
                    // grid writes — it is the same instant, and the read is a
                    // managed→engine interop on the per-prism creation path.
                    Vector3 blockPosition = block.transform.position;
                    if (IsTargetable(block, blockPosition))
                    {
                        gridTracked[block] = blockPosition; // remembered for the symmetric remove

                        foreach (var t in s_playableDomains)
                            if (t != registeredDomain && countGrids.TryGetValue(t, out var grid))
                                grid.AddBlockAt(blockPosition);

                        if (countGrids.TryGetValue(Domains.Blue, out var anyGrid))
                            anyGrid.AddBlockAt(blockPosition);
                    }

                    domainBlockCounts.TryGetValue(registeredDomain, out int count);
                    domainBlockCounts[registeredDomain] = count + 1;
                }
            }

            // Volume membership (all sources): bind the prism's summation-view slot
            // to this cell. EnvMass mirrors trackedBlocks so a volume-only re-bind
            // (fauna-body restore) can't clear env status the flora tracker stream
            // set. Sums refresh on their own cadence.
            int slotIndex = ResolveSpatialIndexId(block, spatialIndexId);
            if (slotIndex >= 0)
                PrismSpatialIndex.Instance?.SetCellBinding(slotIndex, _volumeCellId,
                    trackedBlocks.ContainsKey(block), block ? block.Domain : Domains.Blue);
        }

        public void RemoveBlock(Prism block, int spatialIndexId = UnknownSpatialIndex)
        {
            if (block is null) return;

            // Volume membership goes first - fauna bodies are bound in the summation
            // view but not trackedBlocks, and must not survive the early-return below.
            int slotIndex = ResolveSpatialIndexId(block, spatialIndexId);
            if (slotIndex >= 0)
                PrismSpatialIndex.Instance?.ClearCellBinding(slotIndex, _volumeCellId);

            if (!trackedBlocks.Remove(block, out Domains registeredDomain)) return; // not counted

            // Drop grid membership even for destroyed-but-non-null refs so the
            // sensed-mass signal (gridTracked.Count) can't leak upward.
            //
            // Grid entries are removed at the position they were FILED at (stored in
            // gridTracked's value), never at transform.position re-read now: a prism that
            // MOVED since AddBlock (the Ark's hull, gyroid bonding) would otherwise
            // decrement the wrong bucket and strand a phantom count in the one it actually
            // occupies in the grids — and this also lets a destroyed ref, whose transform
            // is gone, still leave the grids cleanly.
            if (gridTracked.Remove(block, out Vector3 filedAt))
            {
                foreach (Domains t in s_playableDomains)
                    if (t != registeredDomain && countGrids.TryGetValue(t, out var grid))
                        grid.RemoveBlockAt(filedAt);

                if (countGrids.TryGetValue(Domains.Blue, out var anyGrid))
                    anyGrid.RemoveBlockAt(filedAt);
            }

            if (block)
            {
                if (domainBlockCounts.TryGetValue(registeredDomain, out int count) && count > 0)
                    domainBlockCounts[registeredDomain] = count - 1;
            }
        }

        /// <summary>
        /// Re-registers a tracked prism whose domain changed (steal / ChangeTeam) so the
        /// per-domain grids and counts move it from the old domain's buckets to the new
        /// one's. No-op for prisms this cell isn't tracking.
        /// </summary>
        public void NotifyBlockDomainChanged(Prism block)
        {
            if (block is null || !trackedBlocks.ContainsKey(block)) return;
            RemoveBlock(block);
            AddBlock(block);
        }

        /// <summary>
        /// Re-registers a tracked prism whose SHIELD state changed, so it leaves the
        /// targeting grids when a shield engages and re-enters them when one is shed.
        /// Shielded mass is not food (Docs/ECOSYSTEM.md §16.2), so it must not be a
        /// steering target either - see AddBlock. Called from
        /// <c>PrismStateManager.SyncAOERegistryShieldState</c>, the single funnel every
        /// shield transition already passes through. No-op when the classification did
        /// not actually change, so the common "shield re-applied" path costs one bool
        /// compare rather than a grid remove/add.
        /// </summary>
        public void NotifyBlockShieldStateChanged(Prism block)
        {
            if (block is null || !trackedBlocks.ContainsKey(block)) return;

            bool shouldBeGridTracked = IsTargetable(block, block.transform.position);
            if (shouldBeGridTracked == gridTracked.ContainsKey(block)) return;

            RemoveBlock(block);
            AddBlock(block);
        }

        /// <summary>
        /// Whether a tracked prism at <paramref name="position"/> belongs in the TARGETING grids (the density centroids every
        /// creature's goal is read from): mass a creature can eat there. Nucleus-interior mass (the territorial claim), an
        /// inedible shield and mass inside the path corridor (<see cref="FaunaPathCorridor"/>: "mass inside it is not prey")
        /// stay out, so the centroids never steer a swarm onto mass it may not eat. Before the corridor rule, Switchback's
        /// race trail was the densest mass in the cell, every forager's goal sat on the path, the corridor pushed it to its
        /// wall, and the PC playtest of 2026-11-02 found the boids piled 207-222 u from the path (radius 220) and every
        /// creature within 256 u of it.
        /// </summary>
        bool IsTargetable(Prism block, Vector3 position) =>
            !IsInsideNucleus(position) && !IsInedibleShield(block) && !_faunaCorridor.Contains(position);

        /// <summary>Re-files every tracked prism whose targeting classification changed (the corridor moved, appeared or
        /// went): out of the grids if it is now in the tube, back in if the tube left it.</summary>
        void RefileForCorridor()
        {
            _shieldRefile.Clear();
            foreach (var kv in trackedBlocks)
            {
                var block = kv.Key;
                if (!block) continue;
                if (IsTargetable(block, block.transform.position) != gridTracked.ContainsKey(block)) _shieldRefile.Add(block);
            }
            for (int i = 0; i < _shieldRefile.Count; i++)
            {
                RemoveBlock(_shieldRefile[i]);
                AddBlock(_shieldRefile[i]);
            }
            _shieldRefile.Clear();
        }

        /// <summary>
        /// True while this cell's SHIELDED (not super-shielded) mass is food: the cell is in <see cref="CellPhase.Frenzy"/>,
        /// it holds too much mass, and its grazers may eat through the shields (the designer, 2026-10-21: "in general
        /// shielded prisms should be food during a frenzy when the cell has too many prism"). Super-shielded mass is never
        /// food (<see cref="Prism.AbsorbSuperShieldHit"/>).
        /// </summary>
        public bool ShieldedMassIsFood => phase == CellPhase.Frenzy;

        bool _armourIsFood;

        /// <summary>
        /// This world lets creatures that can GNAW armour wear through shielded and super-shielded mass
        /// (<c>Fauna.ArmourBite</c> above 0; <see cref="Prism.GnawArmour"/>): armour is then filed in the targeting grids
        /// like any other mass, and those species' diets take it a bite of wear at a time. Set ONLY by the Ark escort on
        /// its own worlds (<c>ArkEscortRun.PrepareCell</c>; Garrett, 2026-10-31: the fauna should eat the Ark's armoured
        /// plates for real), so Skim Race tracks, arenas and every other cell keep their armour inviolate. A species with
        /// no bite still never eats armour here. Side effect, accepted: armoured mass counts as an intruder for a pen's
        /// containment Frenzy. Recorded in Docs/ECOSYSTEM.md §0 (a granted carve-out of "super-shielded mass is never food").
        /// </summary>
        public bool ArmourIsFood
        {
            get => _armourIsFood;
            set
            {
                if (_armourIsFood == value) return;
                _armourIsFood = value;
                _shieldRefile.Clear();
                foreach (var kv in trackedBlocks)
                {
                    var props = kv.Key ? kv.Key.prismProperties : null;
                    if (props != null && (props.IsShielded || props.IsSuperShielded)) _shieldRefile.Add(kv.Key);
                }
                for (int i = 0; i < _shieldRefile.Count; i++) NotifyBlockShieldStateChanged(_shieldRefile[i]);
                _shieldRefile.Clear();
            }
        }

        /// <summary>
        /// The diet's shield rule in this cell, used for grid membership AND by every grazer
        /// (<c>Fauna.IsInedibleShield</c>), so "not food" and "not a steering target" can never disagree:
        /// super-shielded mass is never food; shielded mass is food only during a Frenzy (<see cref="ShieldedMassIsFood"/>).
        /// </summary>
        public bool IsInedibleShield(Prism block)
        {
            var props = block ? block.prismProperties : null;
            if (props == null) return false;
            if (!props.IsShielded && !props.IsSuperShielded) return false;
            if (_armourIsFood) return false;   // gnawable armour (ArmourIsFood): a steering target like any mass
            if (props.IsSuperShielded) return true;
            return !ShieldedMassIsFood;
        }

        // The Frenzy state the targeting grids were last filed under. Entering or leaving a Frenzy flips whether shielded
        // mass is food, so every shielded prism is re-filed once at the edge (NotifyBlockShieldStateChanged, which is a
        // no-op for every prism whose classification did not change). Rare: a cell crosses the Frenzy line a few times a
        // match at most.
        bool _shieldFoodFiled;
        readonly List<Prism> _shieldRefile = new();

        void SyncShieldFoodFiling()
        {
            bool food = ShieldedMassIsFood;
            if (food == _shieldFoodFiled) return;
            _shieldFoodFiled = food;
            _shieldRefile.Clear();
            foreach (var kv in trackedBlocks)
            {
                var props = kv.Key ? kv.Key.prismProperties : null;
                if (props != null && props.IsShielded && !props.IsSuperShielded) _shieldRefile.Add(kv.Key);
            }
            for (int i = 0; i < _shieldRefile.Count; i++) NotifyBlockShieldStateChanged(_shieldRefile[i]);
            _shieldRefile.Clear();
        }

        /// <summary>
        /// Densest region of all blocks NOT belonging to the given domain - the
        /// "nearest opposing-color centroid" for fauna at aggression Level 1.
        /// Empty grids default to the cell anchor (crystal or cell transform)
        /// instead of the grid's bottom-corner sentinel, which otherwise pulled
        /// every fauna querying an empty grid to the world-space −X/−Y/−Z corner.
        /// </summary>
        public Vector3 GetExplosionTarget(Domains domain)
        {
            if (TryFeedingLure(domain, out var lure)) return lure;
            if (!countGrids.TryGetValue(domain, out var grid) || grid == null)
                return GetCellAnchorPosition();

            var region = grid.FindDensestRegion();
            // LastResultDensity is the peak smoothed density the job found - 0 means
            // the grid is empty. (Checking GetDensityAtPosition(region) here instead
            // would false-negative when sub-voxel interp / mean-shift lands the
            // answer in a low-count voxel adjacent to the true mass.)
            if (grid.LastResultDensity <= 0f)
                return GetCellAnchorPosition();
            return region;
        }

        /// <summary>
        /// Densest region across all domains - the "nearest centroid of any color"
        /// goal for fauna at aggression Level 2. Reads the synthesized
        /// countGrids[Domains.Blue] grid that <see cref="AddBlock"/> populates with
        /// every block regardless of its domain (Blue serves double-duty as the
        /// "no specific team" sentinel and the all-domain wildcard bucket).
        /// </summary>
        public Vector3 GetDensestRegionAnyDomain()
        {
            TryGetDensestRegionAnyDomain(out var region);
            return region;
        }

        /// <summary>
        /// <see cref="GetDensestRegionAnyDomain"/> as a QUESTION: false when the cell holds no
        /// mass at all, in which case <paramref name="region"/> is the same anchor fallback the
        /// demand form returns. Lets a caller that has a better idea than "the crystal" for an
        /// empty cell (the Spawn Matrix releasing into the Barren cell) tell the two apart.
        /// </summary>
        public bool TryGetDensestRegionAnyDomain(out Vector3 region)
        {
            if (TryFeedingLure(null, out region)) return true;
            region = GetCellAnchorPosition();
            if (!countGrids.TryGetValue(Domains.Blue, out var anyGrid) || anyGrid == null)
                return false;

            var densest = anyGrid.FindDensestRegion();
            if (anyGrid.LastResultDensity <= 0f)
                return false;
            region = densest;
            return true;
        }

        /// <summary>
        /// Alias for <see cref="GetDensestRegionAnyDomain"/> - historical name from
        /// the gyroid-overflow regulation work, kept so external callers can use
        /// either spelling.
        /// </summary>
        public Vector3 GetPrimaryCentroid() => GetDensestRegionAnyDomain();

        /// <summary>
        /// Fallback position for goal resolution when density grids are empty:
        /// the local crystal if one exists, otherwise the cell's own transform.
        /// Keeps fauna near the cell instead of drifting to the empty-grid corner.
        /// </summary>
        Vector3 GetCellAnchorPosition()
        {
            if (runtime != null && runtime.CrystalTransform)
                return runtime.CrystalTransform.position;
            return transform.position;
        }

        /// <summary>
        /// True when <paramref name="position"/> is inside this cell's VISIBLE MEMBRANE — the
        /// boundary the player can see, as distinct from <see cref="ContainsPosition"/>'s
        /// SENSING radius, which a large arena widens past the membrane
        /// (<see cref="CellConfigDataSO.SenseRadiusOverride"/>) so fauna can find mass across a
        /// whole track. Anything answering "which cell am I in" for the PLAYER wants this one:
        /// the sensing radius can legitimately swallow a neighbouring world, which is a correct
        /// answer for prism registration and a wrong one for a HUD. False before the membrane
        /// has spawned.
        /// </summary>
        public bool IsInsideMembrane(Vector3 position)
        {
            float radius = MembraneRadius;
            if (radius <= 0f) return false;
            return (position - transform.position).sqrMagnitude < radius * radius;
        }

        /// <summary>The enabled cell whose visible MEMBRANE contains <paramref name="position"/>,
        /// or null. See <see cref="IsInsideMembrane"/> for why this is not
        /// <see cref="FindCellContaining"/>.</summary>
        public static Cell FindCellByMembrane(Vector3 position)
        {
            for (int i = 0; i < ActiveCells.Count; i++)
            {
                var c = ActiveCells[i];
                if (c && c.IsInsideMembrane(position)) return c;
            }
            return null;
        }

        public bool ContainsPosition(Vector3 position)
        {
            // Use SenseRadius (membrane radius, or a CellConfig override for large arenas)
            // so prisms across the whole sensed space register with the cell - not just
            // those inside the visual membrane. This is what lets fauna find + seek mass
            // across the full Skim Race track. See SenseRadius / Docs/ECOSYSTEM.md §7.2.
            float radius = SenseRadius;
            if (radius <= 0f) return false;
            return (position - transform.position).sqrMagnitude < radius * radius;
        }

        public void ChangeVolume(Domains domain, float volume)
        {
            teamVolumes.TryAdd(domain, 0);
            teamVolumes[domain] += volume;
        }

        public float GetTeamVolume(Domains domain)
        {
            return teamVolumes.GetValueOrDefault(domain, 0);
        }


        internal Domains GetHostileDomainToLocalLegacy()
        {
            var local = gameData.LocalRoundStats?.Domain ?? Domains.Jade;
            var candidates = new[] { Domains.Ruby, Domains.Gold, Domains.Blue, Domains.Jade };
            return candidates.First(d => d != local);
        }
    }
}