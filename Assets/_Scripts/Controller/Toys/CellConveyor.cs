using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Game;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Core;
using Reflex.Injectors;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Arkway's corridor: whole CELLS as the conveyor's unit, where the Wanderway's belt
    /// carries microscenes. Keeps <see cref="TargetStanding"/> traversal cells alive at once -
    /// previous / current / next - each a real satellite <see cref="Cell"/> (the mode preview's
    /// own machinery: isolated runtime data, thinned environment build via
    /// <see cref="Cell.SatellitePrismStride"/>) drawn from the cell selector's rotation and
    /// tuned for the voyage:
    ///
    ///   • An ORDINARY CELL: it keeps its authored nucleus AND its control zone (the shipped
    ///     default), and it is handed a CRYSTAL at its core. So control is the nucleus claim -
    ///     lay environment mass through the core to take the cell and its fauna waves spawn in
    ///     your colour - and the herbivore diet is the shipped SPATIAL rule: the nucleus is
    ///     sanctuary and everything outside it is voraciously grazed by any domain. The Ark's
    ///     hull is ordinary mass sailing that exterior, so it is FOOD the whole crossing and
    ///     safe only under the core it is making for. Nothing here is bespoke: it is the
    ///     nucleus-cell ecology as shipped, and both halves of the toy - who owns the cell, and
    ///     what the swarm does to your ship - fall out of it.
    ///   • <see cref="Cell.SatelliteEcologyEnabled"/> = true - unlike a preview, a traversal
    ///     cell RUNS its life spawner (the food web is the point), scaled down by
    ///     <see cref="Cell.RuntimePopulationScale"/>.
    ///
    /// As the Ark crosses into the next cell a fresh one is stood beyond it, and the cell
    /// two-behind retires - but only once its whole membrane sphere is outside the camera
    /// frustum (the microscene conveyor's own removal gate: a world must never be watched
    /// vanishing), struck pool-safely through <see cref="Cell.StrikeSatelliteWorld"/> and
    /// drained a slice per frame. Explicit player-opted apparatus, never decay: the corridor
    /// exists only inside a live voyage and every removal is the voyage's own machinery
    /// (Docs/ECOSYSTEM.md §19).
    /// </summary>
    public sealed class CellConveyor : MonoBehaviour
    {
        /// <summary>Steady-state standing cells (previous / current / next).</summary>
        public const int TargetStanding = 3;

        // Play-mode exit / quit. On leaving Play mode in the editor OnDestroy runs while the scene
        // can still read as loaded, so the scene check below alone let the strike run and leave
        // Cell0_RetiringWorld behind (E-c703a8f80b, Shombith's Voyage runs on 2026-11-28).
        // Application.quitting fires on play-mode exit too; reset per session (domain reload is off).
        static bool s_quitting;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetQuitting()
        {
            s_quitting = false;
            Application.quitting -= HandleQuitting;
            Application.quitting += HandleQuitting;
        }

        static void HandleQuitting() => s_quitting = true;

        /// <summary>How far inside a cell's centre the Ark must reach before the corridor
        /// advances (stand the next cell, retire the oldest).</summary>
        public const float ArriveDistance = 140f;

        sealed class TraversalCell
        {
            public GameObject Root;
            public Cell Cell;
            public CellRuntimeDataSO Runtime;
            public CellConfigDataSO Config;
            public Vector3 Centre;
            public bool RetireQueued;
        }

        ArkwayConfig _cfg;
        Container _container;
        System.Random _rng;

        readonly List<TraversalCell> _cells = new();
        readonly List<TraversalWorld> _bag = new();        // shuffle-bag of traversal worlds
        readonly List<int> _route = new();                 // a voyage's ordered worlds (indices), or empty
        readonly List<TraversalWorld> _worlds = new();     // the route's index space, unshuffled
        int _routeNext;
        readonly Plane[] _frustumPlanes = new Plane[6];
        Camera _cam;

        Cell _template;            // the scene's own cell - prefab + runtime shape to clone
        Vector3 _heading = Vector3.forward;
        int _targetIndex;          // index into _cells of the cell the Ark is sailing toward

        // Worlds struck but not yet fully drained. A strike hands back a NEW world-space root
        // that is deliberately NOT parented to anything the conveyor owns (so the cell can be
        // destroyed immediately while its mass drains a slice per frame) - which also means
        // nothing else can collect it. If the drain is cancelled (the toybox root torn down
        // mid-retire) the root would survive with its whole world in it, so it is tracked and
        // swept on teardown. The general shape: an object deliberately orphaned for the
        // duration of an async is an object whose async no longer owns its cleanup.
        readonly List<GameObject> _retiringRoots = new();

        // Drains in flight - a COUNT, not a bool: a routine off-screen retire and a voyage-end
        // sweep can overlap, and a bool that either one clears reopens Update's one-at-a-time
        // gate while the other still runs.
        int _drains;

        /// <summary>True while any strike/drain is in flight.</summary>
        public bool IsDraining => _drains > 0;

        /// <summary>The cell the Ark is currently sailing toward (or through).</summary>
        public Cell CurrentCell =>
            _targetIndex >= 0 && _targetIndex < _cells.Count ? _cells[_targetIndex].Cell : null;

        /// <summary>Centre of the cell the Ark is currently sailing toward.</summary>
        public Vector3 CurrentTargetCentre =>
            _targetIndex >= 0 && _targetIndex < _cells.Count
                ? _cells[_targetIndex].Centre
                : transform.position;

        /// <summary>Membrane radius of the current traversal cell, else the config fallback -
        /// the live meaning of "a cell radius" for the leash.</summary>
        public float CurrentCellRadius
        {
            get
            {
                var cell = CurrentCell;
                float r = cell ? cell.MembraneRadius : 0f;
                return r > 1f ? r : _cfg?.LeashRadiusFallback ?? 1200f;
            }
        }

        public bool HasCells => _cells.Count > 0;

        /// <summary>Centre to centre between traversal cells: the authored spacing grown with the cells
        /// (<see cref="ArkwayConfig.CellScale"/>) so bigger cells never overlap, or, with a
        /// <see cref="ArkwayConfig.CellGap"/>, two grown membranes and that much open water between them.</summary>
        float Spacing => _cfg.CellGap > 0f
            ? CellSpacingFor(_membraneRadius, _cfg.CellScale, _cfg.CellGap)
            : _cfg.CellSpacing * Mathf.Max(1f, _cfg.CellScale);

        /// <summary>The largest authored membrane radius among the corridor's worlds (read in <see cref="Begin"/>).</summary>
        float _membraneRadius = MembraneRadiusFloor;

        /// <summary>The freestyle membrane's authored radius: the least a world's membrane is taken to be.</summary>
        public const float MembraneRadiusFloor = 1200f;

        /// <summary>Centre to centre for cells of authored membrane <paramref name="radius"/> grown
        /// <paramref name="scale"/> times, with <paramref name="gap"/> of open water between neighbouring membranes.</summary>
        public static float CellSpacingFor(float radius, float scale, float gap) =>
            2f * Mathf.Max(MembraneRadiusFloor, radius) * Mathf.Max(1f, scale) + Mathf.Max(0f, gap);

        /// <inheritdoc cref="Cell.AuthoredMembraneRadius"/>
        public static float AuthoredMembraneRadius(CellConfigDataSO config) => Cell.AuthoredMembraneRadius(config);

        /// <summary>
        /// One world a corridor may stand: a config held by reference (an authored list), or a place in a cell's own
        /// list. What the corridor plans with (the name, the membrane's size) is in the <see cref="Listing"/>, so a
        /// world in a cell's catalog is loaded only when its turn comes to be stood (<see cref="Config"/>).
        /// </summary>
        public readonly struct TraversalWorld
        {
            readonly CellConfigDataSO _config;
            readonly Cell _cell;
            readonly int _index;

            public readonly CellListing Listing;

            public TraversalWorld(CellConfigDataSO config)
            {
                _config = config;
                _cell = null;
                _index = -1;
                Listing = Cell.ListingOf(config);
            }

            public TraversalWorld(Cell cell, int index)
            {
                _config = null;
                _cell = cell;
                _index = index;
                Listing = cell ? cell.ListingAt(index) : default;
            }

            /// <summary>The world's config, loaded now if its cell lists it by key.</summary>
            public CellConfigDataSO Config => _config ? _config : _cell ? _cell.ConfigAt(_index) : null;

            /// <summary>The same world as <paramref name="other"/>: the same config, or the same place in the same list.</summary>
            public bool Same(in TraversalWorld other) =>
                _config ? _config == other._config : !other._config && _cell == other._cell && _index == other._index;
        }

        // The cell the Ark last left (its core reached, the corridor advanced): the departure anchor of the Ark's
        // cell-aware speed profile. None before the first advance (the voyage opens in open water).
        Cell _departedCell;
        Vector3 _departedCentre;
        bool _hasDeparture;

        /// <summary>True once there is a cell behind the Ark (each world whose core it has reached).</summary>
        public bool HasDeparture => _hasDeparture;

        /// <summary>Centre of the cell the Ark is leaving.</summary>
        public Vector3 DepartureCentre => _departedCentre;

        /// <summary>Membrane radius of the cell the Ark is leaving, with the same fallback as <see cref="CurrentCellRadius"/>
        /// (a struck or unbuilt membrane reads 0).</summary>
        public float DepartureRadius
        {
            get
            {
                float r = _departedCell ? _departedCell.MembraneRadius : 0f;
                return r > 1f ? r : _cfg?.LeashRadiusFallback ?? 1200f;
            }
        }

        /// <summary>
        /// Raised as a traversal cell is struck, BEFORE its drain runs. The run listens so the
        /// player's own trail mass laid in (and on the way to) that cell goes with it — a struck
        /// world takes its loose trail mass with it, exactly as
        /// <see cref="Cell.RequestCellSwap"/>'s <c>clearLooseTrailMass</c> does for a world swap.
        /// That is what makes the corridor explorable indefinitely rather than accumulating an
        /// unbounded ribbon behind it.
        /// </summary>
        public event System.Action CellRetired;

        /// <summary>
        /// Called for each traversal cell just before it initializes (its spawners start inside that), with the cell and
        /// its position on the route (-1 off a route): where a route tunes its own worlds, such as an Ark escort raising a
        /// cell's population past the corridor's cap or starting it hostile. Unset, every cell is the corridor's own.
        /// </summary>
        public System.Action<Cell, int> PrepareCell;

        /// <summary>True while the corridor sails an ordered ROUTE (a voyage leg) instead of the shuffle-bag.</summary>
        public bool HasRoute => _route.Count > 0;

        /// <summary>True once every world on the route has been stood: the Ark is at (or bound for) the last.</summary>
        public bool RouteExhausted => _route.Count > 0 && _routeNext >= _route.Count;

        /// <summary>
        /// Sail <paramref name="worlds"/> in order (indices into <see cref="TraversalWorlds"/>, modulo its count) instead
        /// of the shuffle-bag: the voyage's leg (Docs/Voyages/SLICE.md §1.5). Once the last is stood, no further cell
        /// stands, so <see cref="AdvancePastTarget"/> returns false at the last world and the run holds there until a
        /// new route is set. Null or empty goes back to the bag. Safe before <see cref="Begin"/> and mid-voyage.
        /// </summary>
        public void SetRoute(IReadOnlyList<int> worlds)
        {
            _route.Clear();
            _routeNext = 0;
            if (worlds != null) _route.AddRange(worlds);
        }

        /// <summary>
        /// The worlds a corridor may stand, in their authored order: <paramref name="authored"/> when it names any, else
        /// <paramref name="template"/>'s own configs, without the environment-free ones (open water, which the corridor
        /// already has between cells) and without the crystal-wormhole world (its poles would pull the Ark). The
        /// shuffle-bag and a route both draw from this; a route's indices count into it.
        /// </summary>
        public static void TraversalWorlds(IReadOnlyList<CellConfigDataSO> authored, Cell template,
            List<TraversalWorld> into)
        {
            into.Clear();
            if (authored is { Count: > 0 })
            {
                foreach (var config in authored)
                    if (config) AddTraversalWorld(new TraversalWorld(config), into);
                return;
            }

            // The template's own list, by listing: a cataloged cell's worlds are counted and ordered here without
            // one of them being loaded (Cell.ConfigList.cs).
            if (!template) return;
            bool byKey = template.ListsByCatalog;
            int count = template.ConfigCount;
            for (int i = 0; i < count; i++)
            {
                // A list of references can name a config twice: take it as the config, so the second is passed over.
                var held = byKey ? null : template.ConfigAt(i);
                AddTraversalWorld(held ? new TraversalWorld(held) : new TraversalWorld(template, i), into);
            }
        }

        static void AddTraversalWorld(in TraversalWorld world, List<TraversalWorld> into)
        {
            if (!world.Listing.HasEnvironment || world.Listing.IsCrystalWormhole) return;
            for (int i = 0; i < into.Count; i++)
                if (into[i].Same(world)) return;
            into.Add(world);
        }

        static void AddAsAuthored(IReadOnlyList<CellConfigDataSO> cells, List<TraversalWorld> into)
        {
            foreach (var config in cells) into.Add(new TraversalWorld(config));
        }

        /// <summary>
        /// Stand the FIRST traversal cell down the player's heading. Call inside the run's
        /// arena-build bracket: its environment lay joins the raised veil's hold and the veil
        /// releases when it is laid, created and grown. Only ONE cell stands behind the veil —
        /// the second is <see cref="StandAhead"/>, called once the screen is open, so it streams
        /// in beside live play exactly as every later cell does. Two 10k-prism worlds behind
        /// the veil was a 30–90 s blind opening (`Docs/ECOSYSTEM.md` §41.3.3.3); one is half that,
        /// and a satellite build beside live play is what a satellite build is for.
        /// </summary>
        public bool Begin(ArkwayConfig cfg, Container container, Vector3 origin, Vector3 heading)
        {
            // The previous voyage's corridor must be fully gone first: cells a new voyage
            // stands land in the SAME _cells list, and a drain still in flight would strike
            // them out from under the live Ark (and then zero the index bookkeeping mid-run).
            // The run enforces this by awaiting idle (and force-striking behind the veil);
            // this guard is the belt refusing to corrupt itself if some future caller forgets.
            if (IsDraining || _cells.Count > 0)
            {
                CSDebug.LogWarning("[Arkway] CellConveyor.Begin while the previous corridor is " +
                                   "still retiring - refused. Await idle (or StrikeAllAsync) first.");
                return false;
            }

            _cfg = cfg;
            _container = container;
            _rng = cfg.Seed != 0 ? new System.Random(cfg.Seed) : new System.Random(System.Environment.TickCount);
            _heading = heading.sqrMagnitude > 0.01f ? heading.normalized : Vector3.forward;
            _targetIndex = 0;

            _template = Cell.FindCellContaining(origin);
            if (!_template) _template = Cell.FindNearestActiveCell(origin);
            _worlds.Clear();
            if (!_template || !_template.RuntimeData)
            {
                CSDebug.LogWarning($"[Arkway] No scene cell to clone traversal cells from " +
                                   $"(template {(_template ? _template.name : "null")}, runtime " +
                                   $"{(_template && _template.RuntimeData ? "ok" : "null")}) - no voyage.");
                return false;
            }

            // First centre far enough out that its membrane clears the host cell's, and the
            // player + Ark start in open water and fly IN. MembraneRadius reads 0 until the
            // membrane has spawned (the ModePreviewArena.FramingRadius bug class) - floor it
            // at the freestyle membrane's authored size so a mid-rebuild host can't fold the
            // corridor back onto itself.
            // The corridor's membranes, for the gap spacing: the largest any of its worlds authors.
            _membraneRadius = MembraneRadiusFloor;
            var worlds = new List<TraversalWorld>();
            if (cfg is { RouteWorldsAsAuthored: true, Cells: { Count: > 0 } }) AddAsAuthored(cfg.Cells, worlds);
            else TraversalWorlds(cfg.Cells, _template, worlds);
            foreach (var world in worlds)
                _membraneRadius = Mathf.Max(_membraneRadius, world.Listing.MembraneRadius);

            float hostRadius = Mathf.Max(1200f, _template.MembraneRadius);
            Vector3 first = origin + _heading * (hostRadius + Spacing * 0.5f);
            // No departure anchor at the start: the Ark sets sail from wherever the player stood in the host (often deep
            // inside it), and crawling out through the host would be a long empty opening. It cruises to the first cell.
            _departedCell = null;
            _hasDeparture = false;

            if (!StandCell(first))
            {
                CSDebug.LogWarning("[Arkway] The FIRST traversal cell could not be stood - no voyage.");
                return false;
            }
            return _cells.Count > 0;
        }

        /// <summary>
        /// Stand one more cell beyond the last standing one — the voyage's second cell, stood
        /// UNVEILED once the screen is open. Idempotent in effect: <see cref="AdvancePastTarget"/>
        /// retries a missing next cell on its own, so a failure here only costs a warning.
        /// </summary>
        public bool StandAhead()
        {
            if (_cells.Count == 0) return false;
            if (!StandCell(NextCentreFrom(_cells[^1].Centre)))
            {
                CSDebug.LogWarning("[Arkway] The second traversal cell could not be stood - the " +
                                   "corridor will retry when the Ark reaches the first.");
                return false;
            }
            return true;
        }

        /// <summary>
        /// The Ark reached the current target's centre: aim it at the NEXT cell, stand a fresh
        /// one beyond that, and queue the oldest for its off-screen retirement. Returns false
        /// when there is no next cell to sail to (a stand failed earlier) - the run should end
        /// the voyage rather than sail the Ark into nothing.
        /// </summary>
        public bool AdvancePastTarget()
        {
            if (_targetIndex + 1 >= _cells.Count)
            {
                // The next cell failed to stand earlier (config exhaustion, template death).
                // Try once more now; a second failure ends the voyage gracefully.
                if (!StandCell(NextCentreFrom(CurrentTargetCentre)))
                    return false;
            }

            _departedCell = _cells[_targetIndex].Cell;
            _departedCentre = _cells[_targetIndex].Centre;
            _hasDeparture = true;
            _targetIndex++;

            // Stand the new NEXT beyond the new current, so the corridor always reaches one
            // cell ahead of the Ark.
            if (_targetIndex + 1 >= _cells.Count)
                StandCell(NextCentreFrom(_cells[_targetIndex].Centre));

            // Everything older than the new PREVIOUS is done - queue it for the gated retire.
            for (int i = 0; i < _targetIndex - 1; i++)
                _cells[i].RetireQueued = true;

            return true;
        }

        /// <summary>Open water the Ark must put between itself and the membrane of the cell it departed before that cell
        /// is queued for its (off-screen-gated) retirement.</summary>
        public const float DepartedRetireMargin = 600f;

        /// <summary>The margin this conveyor uses (<see cref="DepartedRetireMargin"/> unless its owner sets one: a voyage on a
        /// phone retires the cell behind sooner, VoyageToyDefinitionSO.RetireMargin).</summary>
        public float RetireMargin { get; set; } = DepartedRetireMargin;

        /// <summary>
        /// Queue the cell the Ark departed for its off-screen retirement once the Ark is
        /// <see cref="DepartedRetireMargin"/> clear of its membrane, instead of only when the Ark reaches the NEXT core.
        /// Voyage cells are big (2.5x) and the Ark crawls inside them, so waiting kept the cell behind standing, still
        /// growing its whole ecology, for the length of a cell: three full worlds plus one draining, the frame-rate fall
        /// after a few cells (Shombith, 2026-11-17). The retirement itself is unchanged (off-screen gate, frame-sliced
        /// drain, nothing dies), so nothing is watched popping out.
        /// </summary>
        public void QueueDepartedOnceClear(Vector3 arkPosition)
        {
            if (!_hasDeparture || _targetIndex < 1 || _targetIndex - 1 >= _cells.Count) return;
            var record = _cells[_targetIndex - 1];
            if (record.RetireQueued || !record.Root) return;
            float r = record.Cell && record.Cell.MembraneRadius > 1f ? record.Cell.MembraneRadius : MembraneRadiusFloor;
            float clear = r + Mathf.Max(0f, RetireMargin);
            if ((arkPosition - record.Centre).sqrMagnitude > clear * clear) record.RetireQueued = true;
        }

        // The world whose sky is showing and how far in the camera is, so the sky is only asked for when that changes.
        Material _sky;
        float _skyArrival;

        /// <summary>
        /// The sky of the world the CAMERA is in (<c>CellConfigDataSO.Sky</c>): the scene's own in the open water between
        /// worlds and in a world that names none. A traversal cell never sets it itself (<see cref="Cell.IsSatellite"/>),
        /// because three stand at once and only here is it known which one is being flown.
        /// </summary>
        void TickSky()
        {
            if (!_cam) _cam = Camera.main;
            if (!_cam) return;

            Vector3 eye = _cam.transform.position;
            Material sky = null;
            float arrival = 0f;
            for (int i = 0; i < _cells.Count; i++)
            {
                var record = _cells[i];
                if (!record.Cell || !record.Config || !record.Config.Sky) continue;
                float into = SkyPassage.Arrival(Vector3.Distance(eye, record.Centre), record.Cell.MembraneRadius, Spacing * 0.5f);
                if (into <= arrival) continue;
                sky = record.Config.Sky;
                arrival = into;
            }

            if (sky == _sky && Mathf.Approximately(arrival, _skyArrival)) return;
            _sky = sky;
            _skyArrival = arrival;
            PlatformRenderApplier.ShowSkyPassage(this, sky, arrival);
        }

        void Update()
        {
            TickSky();
            if (IsDraining) return;
            for (int i = 0; i < _cells.Count; i++)
            {
                var record = _cells[i];
                if (!record.RetireQueued || !record.Root) continue;
                if (!IsCellOffScreen(record)) continue;

                RetireCell(record, this.GetCancellationTokenOnDestroy()).Forget();
                break; // one retirement in flight at a time keeps the drain cost flat
            }
        }

        /// <summary>
        /// End of the voyage, the ORDINARY path: queue every standing cell for the same
        /// off-screen-gated retirement the mid-voyage advance uses, so a corridor that is
        /// still in view is never watched popping out (continuity of existence - the
        /// microscene conveyor's removal gate, applied at voyage end too). The cells drain
        /// one at a time as they leave view; a NEW voyage's Begin is what forces the
        /// remainder, behind its raised veil, via <see cref="StrikeAllAsync"/>.
        /// </summary>
        public void RetireAllWhenUnseen()
        {
            for (int i = 0; i < _cells.Count; i++)
                _cells[i].RetireQueued = true;
        }

        // ── Standing a traversal cell ────────────────────────────────────────

        bool StandCell(Vector3 centre)
        {
            // A failed stand must not cost the route its world: NextConfig has consumed the index, and the retry
            // (StandAhead / AdvancePastTarget) would otherwise stand the NEXT world and silently skip this one.
            int routeBefore = _routeNext;
            var config = NextConfig();
            if (!config || !_template || !_template.RuntimeData) { UnconsumeRoute(routeBefore, config); return false; }

            // The mode preview's satellite recipe, verbatim: instantiate under an INACTIVE root
            // so the cell's OnEnable cannot wipe the shared runtime asset's config before it has
            // been handed its own instance (Cell.BindSatelliteRuntime documents the race).
            var root = new GameObject($"ArkwayCell_{_cells.Count}");
            root.transform.SetParent(transform, false);
            root.SetActive(false);
            root.transform.position = centre;

            var cellGo = Instantiate(_template.gameObject, root.transform);
            cellGo.name = $"ArkwayCell_{_cells.Count} ({config.CellName})";
            cellGo.transform.localPosition = Vector3.zero;
            cellGo.transform.localRotation = Quaternion.identity;

            StripAccumulatedContent(cellGo.transform);

            // A runtime Instantiate gets no dependency injection, and the whole of
            // Controller/Environment relies on being present at load - inject or the cell's
            // spawners come up with null GameData and refuse to run.
            if (_container != null)
                GameObjectInjector.InjectRecursive(cellGo, _container);
            else
                CSDebug.LogWarning("[Arkway] No DI container - the traversal cell's injected " +
                                   "dependencies will be null.");

            var cell = cellGo.GetComponentInChildren<Cell>(true);
            if (!cell)
            {
                CSDebug.LogError("[Arkway] The cloned cell carries no Cell component - stand aborted.");
                Destroy(root);
                UnconsumeRoute(routeBefore, config);
                return false;
            }

            var runtime = Instantiate(_template.RuntimeData);
            runtime.name = $"{_template.RuntimeData.name} (arkway {_cells.Count})";
            runtime.ResetRuntimeData();
            cell.BindSatelliteRuntime(runtime);

            root.SetActive(true);

            // The voyage's tuning, all BEFORE InitializeSatellite - the spawner starts inside it.
            cell.SatellitePrismStride = Mathf.Max(1, _cfg.PrismStride);
            cell.SatelliteEcologyEnabled = true;
            cell.RuntimePopulationScale = Mathf.Clamp(_cfg.PopulationScale, 0.1f, 1f);
            cell.SatelliteSizeScale = Mathf.Max(1f, _cfg.CellScale);
            cell.ScatterLifeSpawns = _cfg.ScatterLifeSpawns;
            // NucleusIsControlZone is deliberately LEFT AT ITS DEFAULT (true). A traversal cell
            // is an ordinary cell, not a mode's borrowed play geometry: its nucleus is a claim
            // to contest, its interior is fauna sanctuary, and its exterior is the feeding
            // ground the Ark has to cross. Collapsing the control zone (which this used to do)
            // made the whole cell legacy opposing-domain territory, which is what left the Ark
            // untouchable by any swarm wearing its own colour.

            // A route's own tuning for this world (an Ark escort's per-cell threat), after the voyage's and before the
            // spawner starts. -1 when the corridor sails the shuffle-bag.
            PrepareCell?.Invoke(cell, _route.Count > 0 ? _routeNext - 1 : -1);

            if (!cell.InitializeSatellite(config))
            {
                CSDebug.LogWarning($"[Arkway] Traversal cell '{config.CellName}' refused " +
                                   "InitializeSatellite - stand aborted (the Cell warned above with the reason).");
                Destroy(root);
                Destroy(runtime);
                UnconsumeRoute(routeBefore, config);
                return false;
            }

            SpawnCoreCrystal(runtime, root.transform);

            _cells.Add(new TraversalCell
            {
                Root = root,
                Cell = cell,
                Runtime = runtime,
                Config = config,
                Centre = centre,
            });

            if (CSDebug.IsVerbose(CSLogChannel.ToyBox))
                CSDebug.LogVerbose(CSLogChannel.ToyBox,
                    $"[Arkway] Traversal cell stood: {config.CellName} at {centre} " +
                    $"(stride {cell.SatellitePrismStride}, populations x{cell.RuntimePopulationScale:0.##}).");
            return true;
        }

        /// <summary>
        /// A traversal cell must START EMPTY.
        ///
        /// The corridor clones the LIVE SCENE CELL — there is no prefab to instantiate at
        /// runtime, and the scene cell is the only thing that carries the right prefab, runtime
        /// shape and component wiring — but a live cell ACCUMULATES: <see cref="Cell"/> parents
        /// its authored environment to itself, every lifeform heart the food web drops is
        /// re-homed onto it (<see cref="Crystal.ActivateCrystal"/>,
        /// <see cref="Crystal.DetachHeartToCell"/>), and anything a mode or toy parents there
        /// stays. Cloning it verbatim copies all of that into EVERY traversal cell, three
        /// standing at a time, for the whole voyage — so a session that has been running a while
        /// makes each new cell more expensive than the last, which is exactly the shape of "the
        /// world got sparser and the frame rate got worse".
        ///
        /// So the clone is stripped of world CONTENT and keeps only the cell's own structure.
        /// The doomed branches are re-parented into an INACTIVE scrap root first and destroyed
        /// with it: <c>Destroy</c> alone defers to end of frame, and <c>root.SetActive(true)</c>
        /// runs a few lines later would wake every one of them (a cloned Prism registering with
        /// the spatial index, a cloned Crystal joining <c>Crystal.Active</c>) before the deferred
        /// destroy took them away again.
        ///
        /// Deliberately a DENYLIST of content types rather than an allowlist of components: the
        /// cell's own structure is whatever the prefab author put there and must survive
        /// untouched, while the things that accumulate are a short, knowable list.
        /// </summary>
        static void StripAccumulatedContent(Transform cellRoot)
        {
            GameObject scrap = null;
            int stripped = 0;

            // Depth-first over the clone; a branch that is stripped is not descended into.
            var stack = new Stack<Transform>();
            for (int i = cellRoot.childCount - 1; i >= 0; i--) stack.Push(cellRoot.GetChild(i));

            while (stack.Count > 0)
            {
                var t = stack.Pop();
                if (!t) continue;

                if (t.GetComponent<Prism>() || t.GetComponent<Crystal>() ||
                    t.GetComponent<LifeForm>() || t.GetComponent<Toy>() ||
                    t.GetComponent<Unity.Netcode.NetworkObject>())
                {
                    if (!scrap)
                    {
                        scrap = new GameObject("ArkwayCell_StrippedContent");
                        scrap.SetActive(false);
                    }
                    t.SetParent(scrap.transform, false);
                    stripped++;
                    continue;
                }

                for (int i = t.childCount - 1; i >= 0; i--) stack.Push(t.GetChild(i));
            }

            if (!scrap) return;
            Destroy(scrap);
            CSDebug.LogVerbose(CSLogChannel.ToyBox,
                $"[Arkway] Traversal cell clone stripped of {stripped} accumulated object(s).");
        }

        /// <summary>
        /// Give a traversal cell the CRYSTAL every cell has: one omni crystal at the core,
        /// inside the nucleus - the canonical omni volume (Docs/ECOSYSTEM.md §27: the nucleus
        /// IS the crystal volume, and a crystal that respawns elsewhere makes the nucleus
        /// marker a lie). A satellite gets none by itself, because a scene cell's crystals come
        /// from a <see cref="CrystalManager"/> and a satellite has no manager feeding it, so
        /// this is the one thing the corridor has to hand its cells.
        ///
        /// It is a real crystal, not a marker: registered in the satellite's OWN runtime
        /// (never the scene asset's list), collectable by anyone, and it blooms in through the
        /// crystal's own fade rather than popping. It is also what makes the cell's core worth
        /// flying to, which is the same place the Ark is heading and the one place the food web
        /// cannot follow it.
        ///
        /// One always-on trigger collider per standing cell - three in steady state.
        ///
        /// The prefab's own serialized <c>cellData</c> still points at the shared asset, so its
        /// self-removal on destroy may miss this list; <see cref="CellRuntimeDataSO.PruneDestroyed"/>
        /// makes that self-healing. Same accepted trade the mode preview's crystals make.
        /// </summary>
        void SpawnCoreCrystal(CellRuntimeDataSO runtime, Transform parent)
        {
            var prefab = _cfg?.CrystalPrefab;
            if (!prefab)
            {
                var library = Resources.Load<ModePreviewLibrarySO>(ModePreviewLibrarySO.ResourcePath);
                prefab = library ? library.OmniCrystalPrefab : null;
            }
            if (!prefab)
            {
                CSDebug.LogWarning("[Arkway] No crystal prefab (definition, and no omni crystal on " +
                                   "Resources/ModePreviewLibrary) - the traversal cell's core is bare.");
                return;
            }

            var crystal = Instantiate(prefab, parent);
            crystal.transform.localPosition = Vector3.zero;   // the cell's core
            crystal.gameObject.SetActive(true);
            crystal.enabled = true;
            crystal.DeactivateModels();                        // the crystal's own fade-in bloom
            if (!runtime) return;
            // AddCrystalToList raises the shared OnCellItemsUpdated event: every AI pilot's handler runs inside this
            // call. A listener's exception must not abort the STAND (it did: a pilot reading a destroyed crystal from
            // another runtime's list threw here, and the escort skipped the world).
            try { runtime.AddCrystalToList(crystal); }
            catch (System.Exception e)
            {
                CSDebug.LogWarning($"[Arkway] A cell-items listener threw while the core crystal was registered " +
                                   $"({e.GetType().Name}: {e.Message}) - the cell stands regardless.");
            }
        }

        /// <summary>Give a failed stand's world back to the route (the retry stands the same world, not the next).</summary>
        void UnconsumeRoute(int routeBefore, CellConfigDataSO consumed)
        {
            if (_route.Count > 0 && consumed && _routeNext > routeBefore) _routeNext = routeBefore;
        }

        /// <summary>
        /// Next corridor centre: one spacing on from <paramref name="from"/>, with the heading
        /// deviated inside the authored cone so the corridor wanders instead of running straight.
        /// </summary>
        Vector3 NextCentreFrom(Vector3 from)
        {
            float maxTurn = Mathf.Clamp(_cfg.MaxTurnDegrees, 0f, 60f);
            if (maxTurn > 0.01f && _rng != null)
            {
                float angle = (float)(_rng.NextDouble() * maxTurn);
                float roll = (float)(_rng.NextDouble() * 360.0);
                // A random axis perpendicular to the heading, so the cone is genuinely 3D -
                // the hypersea has no up the corridor must respect.
                Vector3 side = Vector3.Cross(_heading, Mathf.Abs(_heading.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
                Vector3 axis = Quaternion.AngleAxis(roll, _heading) * side;
                _heading = (Quaternion.AngleAxis(angle, axis) * _heading).normalized;
            }
            return from + _heading * Mathf.Max(2000f, Spacing);
        }

        /// <summary>
        /// The traversal rotation: the definition's authored list when present, else the host
        /// cell's own configs (the cell selector's list) minus its environment-free entries - a
        /// cell that builds nothing is open water, which the corridor already has between cells -
        /// and minus its crystal-wormhole world (<see cref="SpawnableCrystalWormhole"/>).
        /// Shuffle-bag so every world appears before any repeats.
        /// </summary>
        CellConfigDataSO NextConfig()
        {
            if (_route.Count > 0)
            {
                // A voyage leg: the next world in order, and nothing once the route is spent.
                if (_routeNext >= _route.Count) return null;
                if (_worlds.Count == 0)
                {
                    // An Ark escort names its worlds exactly, environment or not (a bare world's flora and fauna are
                    // the whole of it); every other route keeps the traversal filter.
                    if (_cfg is { RouteWorldsAsAuthored: true, Cells: { Count: > 0 } }) AddAsAuthored(_cfg.Cells, _worlds);
                    else TraversalWorlds(_cfg?.Cells, _template, _worlds);
                }
                if (_worlds.Count == 0) return null;
                int index = _route[_routeNext++] % _worlds.Count;
                return _worlds[index < 0 ? index + _worlds.Count : index].Config;
            }

            if (_bag.Count == 0)
            {
                // A crystal-wormhole world is skipped too: it lays nothing either, and its poles are
                // live wells that would pull and push the Ark and every vessel in the corridor
                // (Docs/CRYSTAL_WORMHOLE.md). An authored Cells list can still name it on purpose.
                TraversalWorlds(_cfg?.Cells, _template, _bag);

                // Fisher-Yates on the seeded stream, so a seeded voyage is reproducible.
                for (int i = _bag.Count - 1; i > 0; i--)
                {
                    int j = _rng.Next(i + 1);
                    (_bag[i], _bag[j]) = (_bag[j], _bag[i]);
                }

                if (_bag.Count == 0)
                {
                    CSDebug.LogWarning("[Arkway] No traversal-cell configs with an authored " +
                                       "environment - nothing to sail through.");
                    return null;
                }
            }

            var next = _bag[^1];
            _bag.RemoveAt(_bag.Count - 1);
            return next.Config;
        }

        // ── Retiring a traversal cell ────────────────────────────────────────

        /// <summary>
        /// True when the record's whole membrane sphere lies outside the camera frustum - the
        /// only state in which striking it is invisible (the microscene conveyor's own removal
        /// gate, with the cell's membrane as the sphere). Conservative: no camera = not off
        /// screen, so the retire simply waits.
        /// </summary>
        bool IsCellOffScreen(TraversalCell record)
        {
            float radius = (record.Cell ? Mathf.Max(record.Cell.MembraneRadius, 600f) : 1200f) + 200f;

            if (!_cam) _cam = Camera.main;
            if (!_cam) return false;

            GeometryUtility.CalculateFrustumPlanes(_cam, _frustumPlanes);
            for (int i = 0; i < _frustumPlanes.Length; i++)
                if (_frustumPlanes[i].GetDistanceToPoint(record.Centre) < -radius)
                    return true;
            return false;
        }

        async UniTaskVoid RetireCell(TraversalCell record, CancellationToken ct)
        {
            _drains++;
            try
            {
                await StrikeAndDrain(record, ct);
            }
            finally
            {
                _drains--;
            }
        }

        /// <summary>
        /// Pool-safe strike + frame-sliced drain (the mode preview's teardown, per cell): pooled
        /// prisms go back to their pool inside <see cref="Cell.StrikeSatelliteWorld"/> - never
        /// through Destroy, which corrupts the pool and with it every trail in the scene - and
        /// the instantiated remainder is destroyed a slice per frame.
        /// </summary>
        async UniTask StrikeAndDrain(TraversalCell record, CancellationToken ct)
        {
            // Keep _targetIndex pointing at the same cell after the removal: retiring a cell
            // BELOW the target shifts every later index down by one.
            int index = _cells.IndexOf(record);
            _cells.Remove(record);
            CellRetired?.Invoke();
            if (index >= 0 && index < _targetIndex)
                _targetIndex = Mathf.Max(0, _targetIndex - 1);

            GameObject retiring = null;
            if (record.Cell) retiring = record.Cell.StrikeSatelliteWorld();
            if (retiring)
            {
                _retiringRoots.Add(retiring);

                // Quiesce the struck world before the drain, which runs over MANY frames.
                // Cell.StrikeSatelliteWorld re-parents the cell's lifeforms onto this root -
                // which is NOT under record.Root - so they outlive the Destroy calls below by
                // the whole length of the drain, and go on running their behaviour coroutines
                // against a destroyed Cell, a destroyed CellRuntimeDataSO and a spatial index
                // whose bindings for this cell have already been cleared. Deactivating the
                // root stops every Update and coroutine under it in one call, so the drain
                // costs only its own Destroys. The cell is off-screen by the retirement gate,
                // so nothing is watched popping out and the continuity law is untouched;
                // Destroy still reaches an inactive object, and GetComponentsInChildren below
                // already passes includeInactive.
                // The world goes as a whole, so nothing in it DIES: without this each plant
                // ran its full death path (sound, crystal, DamageAll over its tracker) when the
                // root was destroyed at the end of the drain.
                foreach (var lifeForm in retiring.GetComponentsInChildren<LifeForm>(true))
                    if (lifeForm) lifeForm.RetireWithWorld();
                retiring.SetActive(false);
            }

            if (record.Root) Destroy(record.Root);
            if (record.Runtime) Destroy(record.Runtime);

            if (retiring)
            {
                const int PrismsPerFrame = 150;
                var prisms = retiring.GetComponentsInChildren<Prism>(true);
                for (int i = 0; i < prisms.Length; i++)
                {
                    var prism = prisms[i];
                    if (!prism) continue;

                    // A struck world holds mass from TWO pools, and only one of them was
                    // handled. Cell.StrikeSatelliteWorld returns the vessel-trail prisms
                    // (the ones carrying a pool-return delegate) before handing this root
                    // over - but the AUTHORED ENVIRONMENT and every flora HealthPrism come
                    // from EnvironmentPrismPool, whose membership is an issued dictionary
                    // rather than a delegate, so they arrive here still issued. Destroying
                    // them leaks the issue record and forces the next cell to mint its whole
                    // environment from scratch: ~10k Instantiate + ~10k Destroy per corridor
                    // advance, which is most of what the corridor costs. Cell's own swap
                    // drain (ReleaseRetiredWorld) has always released them; this path was
                    // written from the mode preview's teardown, which has no environment
                    // pool to return to, and inherited the omission.
                    if (!EnvironmentPrismPool.TryRelease(prism))
                        Destroy(prism.gameObject);

                    if ((i + 1) % PrismsPerFrame == 0)
                        await UniTask.Yield(PlayerLoopTiming.Update, ct);
                }
                _retiringRoots.Remove(retiring);
                Destroy(retiring);
            }
        }

        /// <summary>
        /// One line naming everything the corridor is holding. Off by default (channel
        /// <see cref="CSLogChannel.ToyBox"/>) and raised once per advance, so it costs
        /// nothing in a normal session and answers "what is growing?" in the one that is
        /// getting slower — which is a question no amount of reading the code settles.
        /// </summary>
        readonly List<Prism> _censusScratch = new();

        /// <summary>
        /// How many prisms under the standing cells are laid and initialized but have not yet
        /// COMPLETED creation - i.e. are waiting, invisible, for Prism's per-frame creation
        /// budget. A spindle needs no such budget, so a cell whose prisms are all pending reads
        /// as "spindles and crystals but no prisms". This is the one number that separates a
        /// world that never grew from one that grew and is still waiting to be SHOWN.
        /// </summary>
        public int CountPendingCreation(out int total)
        {
            int pending = 0;
            total = 0;
            for (int i = 0; i < _cells.Count; i++)
            {
                var root = _cells[i].Root;
                if (!root) continue;
                root.GetComponentsInChildren(false, _censusScratch);
                for (int j = 0; j < _censusScratch.Count; j++)
                {
                    var prism = _censusScratch[j];
                    if (!prism || prism.destroyed) continue;
                    total++;
                    if (!prism.IsCreationComplete) pending++;
                }
            }
            _censusScratch.Clear();
            return pending;
        }

        public string Census()
        {
            int prisms = 0;
            for (int i = 0; i < _cells.Count; i++)
            {
                var cell = _cells[i].Cell;
                if (cell) prisms += cell.LiveBlockCount;
            }
            return $"cells {_cells.Count} (target {_targetIndex}), tracked prisms {prisms}, " +
                   $"draining {_drains}, retiring roots {_retiringRoots.Count}, bag {_bag.Count}, " +
                   $"env pool {EnvironmentPrismPool.IssuedCount} issued / " +
                   $"{EnvironmentPrismPool.ParkedCount} parked";
        }

        /// <summary>
        /// FORCE-strike every standing cell, awaited. This has no off-screen gate, so its only
        /// legitimate callers are contexts where the removal is unseen BY CONSTRUCTION: a new
        /// voyage's Begin with the <see cref="EnvironmentLoadVeil"/> already covering the screen
        /// (the one place a leftover corridor must be cleared NOW), and teardown paths. The
        /// ordinary voyage-end path is <see cref="RetireAllWhenUnseen"/>.
        /// </summary>
        public async UniTask StrikeAllAsync(CancellationToken ct)
        {
            _drains++;
            try
            {
                while (_cells.Count > 0)
                    await StrikeAndDrain(_cells[_cells.Count - 1], ct);
            }
            finally
            {
                _drains--;
                _targetIndex = 0;
                _bag.Clear();
            }
        }

        void OnDestroy()
        {
            // The toybox root torn down while the scene lives: the drain coroutine dies with us, so
            // strike synchronously, pool-safe.
            // The scene itself closing is different: a strike gathers the world under a NEW
            // GameObject, and one made while a scene closes is left behind ("Some objects were not
            // cleaned up when closing the scene", Cell0_RetiringWorld, six machines) and re-parents
            // creatures whose NetworkManager is already gone. The unload destroys every cell and
            // its world in the same sweep, and Cell.OnDestroy retires the cell's own books, so
            // there is nothing for a strike to do.
            bool sceneClosing = s_quitting || !gameObject.scene.isLoaded;
            for (int i = 0; i < _cells.Count; i++)
            {
                var record = _cells[i];
                if (record.Cell && !sceneClosing) record.Cell.StrikeSatelliteWorld();
                if (record.Runtime) Destroy(record.Runtime);
            }
            _cells.Clear();
            if (_sky && !sceneClosing) PlatformRenderApplier.ShowSkyPassage(null, null, 0f);

            // Anything a cancelled drain orphaned. Not a scene-unload concern (that sweeps
            // everything anyway) - it is the toybox root being torn down while the scene lives.
            for (int i = 0; i < _retiringRoots.Count; i++)
            {
                var root = _retiringRoots[i];
                if (!root) continue;

                // Same two-pool rule as the drain: the environment pool's host is
                // DontDestroyOnLoad, so returning this mass keeps the pool whole for the
                // next voyage instead of leaving issue records pointing at dead objects.
                var orphaned = root.GetComponentsInChildren<Prism>(true);
                for (int p = 0; p < orphaned.Length; p++)
                    if (orphaned[p]) EnvironmentPrismPool.TryRelease(orphaned[p]);

                Destroy(root);
            }
            _retiringRoots.Clear();
        }
    }
}
