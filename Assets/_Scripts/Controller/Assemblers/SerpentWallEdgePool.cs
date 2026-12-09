using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Serpent seed wall's bookkeeping, kept INCREMENTALLY so no per-sweep or per-landing step walks the whole
    /// wall (design: R_VesselActions/SERPENT_SEED_WALL.md, "Cost"). Pure: no Unity objects, tested headless.
    ///
    /// <para><b>Filled and edge.</b> <see cref="Filled"/> is every site holding a brick (standing or in flight)
    /// plus the seed's (0, 0); the EDGE is every open site beside a filled one. Both change by a few entries when
    /// one brick is claimed (<see cref="Fill"/>) or lost (<see cref="Unfill"/>), never by a rebuild.</para>
    ///
    /// <para><b>Chunks.</b> Edge sites are grouped by square chunks of <see cref="ChunkSites"/> sites a side, so a
    /// sweep can visit a constant number of chunks (<see cref="NextBatch"/>) with one bounded spatial query each,
    /// whatever the wall's size. A chunk whose edge just changed (a claim opened new edge, a brick was shot out,
    /// the Serpent's skimmer passed it: <see cref="WakeNear"/>) is HOT and is visited first; the rest are visited
    /// round-robin, a few a sweep.</para>
    ///
    /// <para><b>Closure (Lockdown).</b> A cell (i, j) is the square hole between sites (i, j), (i+1, j),
    /// (i+1, j+1) and (i, j+1). Whether it is closed (all four corners STANDING) is decided once, when a brick
    /// lands (<see cref="Land"/>: the four cells that brick is a corner of, four lookups each) or is lost. While
    /// sealing is on (<see cref="SetSealing"/>), each newly closed cell joins the seal queue; turning sealing on
    /// queues every cell already closed once, so the holes fill over time (<see cref="TryNextSeal"/>).</para>
    /// </summary>
    public sealed class SerpentWallEdgePool
    {
        static readonly Vector2Int[] Neighbours =
            { Vector2Int.right, Vector2Int.up, Vector2Int.left, Vector2Int.down };

        readonly HashSet<Vector2Int> _filled = new();
        readonly HashSet<Vector2Int> _standing = new();
        readonly HashSet<Vector2Int> _edge = new();
        readonly Dictionary<Vector2Int, HashSet<Vector2Int>> _edgeByChunk = new();
        readonly Stack<HashSet<Vector2Int>> _spareSets = new();

        // Chunks holding at least one edge site, for the round-robin; a slot map makes removal O(1).
        readonly List<Vector2Int> _chunks = new();
        readonly Dictionary<Vector2Int, int> _chunkSlot = new();
        int _cursor;

        readonly Queue<Vector2Int> _hot = new();
        readonly HashSet<Vector2Int> _hotSet = new();
        readonly HashSet<Vector2Int> _batchSet = new();

        readonly HashSet<Vector2Int> _closed = new();
        readonly Queue<Vector2Int> _sealQueue = new();
        readonly HashSet<Vector2Int> _queued = new();
        bool _sealing;

        public int ChunkSites { get; private set; } = 3;

        /// <summary>Every site holding a brick, standing or in flight, plus the seed. Read it; change it only
        /// through <see cref="Fill"/> and <see cref="Unfill"/>.</summary>
        public HashSet<Vector2Int> Filled => _filled;

        /// <summary>The open sites beside a brick (read only; for tests and diagnostics).</summary>
        public IReadOnlyCollection<Vector2Int> Edge => _edge;
        /// <summary>The holes whose four corners stand (read only; for tests and diagnostics).</summary>
        public IReadOnlyCollection<Vector2Int> Closed => _closed;
        public int EdgeCount => _edge.Count;
        public int ChunkCount => _chunks.Count;
        public int ClosedCount => _closed.Count;
        public int PendingSeals => _sealQueue.Count;
        public bool Sealing => _sealing;

        public bool IsEdge(Vector2Int site) => _edge.Contains(site);
        public bool IsClosed(Vector2Int cell) => _closed.Contains(cell);
        public bool IsStanding(Vector2Int site) => _standing.Contains(site);

        /// <summary>Empty the pool and plant the seed at (0, 0), standing, its four neighbours the first edge.</summary>
        public void Reset(int chunkSites)
        {
            ChunkSites = Mathf.Max(1, chunkSites);
            _filled.Clear();
            _standing.Clear();
            _edge.Clear();
            foreach (var set in _edgeByChunk.Values) { set.Clear(); _spareSets.Push(set); }
            _edgeByChunk.Clear();
            _chunks.Clear();
            _chunkSlot.Clear();
            _cursor = 0;
            _hot.Clear();
            _hotSet.Clear();
            _closed.Clear();
            _sealQueue.Clear();
            _queued.Clear();
            _sealing = false;

            Fill(Vector2Int.zero);
            Land(Vector2Int.zero);
        }

        public Vector2Int ChunkOf(Vector2Int site) =>
            new(FloorDiv(site.x, ChunkSites), FloorDiv(site.y, ChunkSites));

        /// <summary>The centre of a chunk in site units (multiply by the pitch for wall-local space).</summary>
        public Vector2 ChunkCentreSites(Vector2Int chunk) =>
            new((chunk.x + 0.5f) * ChunkSites - 0.5f, (chunk.y + 0.5f) * ChunkSites - 0.5f);

        // ---------------- Filled / edge ----------------

        /// <summary>A brick was claimed for <paramref name="site"/> (it is in flight). The site leaves the edge and
        /// its open neighbours join it. Returns false if the site was already filled.</summary>
        public bool Fill(Vector2Int site)
        {
            if (!_filled.Add(site)) return false;
            RemoveEdge(site);
            foreach (var d in Neighbours)
            {
                var n = site + d;
                if (!_filled.Contains(n)) AddEdge(n);
            }
            return true;
        }

        /// <summary>The brick at <paramref name="site"/> was lost (shot out, or returned to the pool, standing or
        /// in flight). The site reopens as edge if a neighbour still holds a brick; a neighbouring edge site left
        /// with no brick beside it leaves the edge; every hole it was a corner of opens. The seed's (0, 0) is never
        /// unfilled: the seed dying ends the whole wall.</summary>
        public bool Unfill(Vector2Int site)
        {
            if (site == Vector2Int.zero || !_filled.Remove(site)) return false;
            Unland(site);
            if (HasFilledNeighbour(site)) AddEdge(site);
            foreach (var d in Neighbours)
            {
                var n = site + d;
                if (_edge.Contains(n) && !HasFilledNeighbour(n)) RemoveEdge(n);
            }
            return true;
        }

        bool HasFilledNeighbour(Vector2Int site)
        {
            foreach (var d in Neighbours)
                if (_filled.Contains(site + d)) return true;
            return false;
        }

        void AddEdge(Vector2Int site)
        {
            if (!_edge.Add(site)) return;
            var chunk = ChunkOf(site);
            if (!_edgeByChunk.TryGetValue(chunk, out var set))
            {
                set = _spareSets.Count > 0 ? _spareSets.Pop() : new HashSet<Vector2Int>();
                _edgeByChunk[chunk] = set;
                _chunkSlot[chunk] = _chunks.Count;
                _chunks.Add(chunk);
            }
            set.Add(site);
            MarkHot(chunk);
        }

        void RemoveEdge(Vector2Int site)
        {
            if (!_edge.Remove(site)) return;
            var chunk = ChunkOf(site);
            if (!_edgeByChunk.TryGetValue(chunk, out var set)) return;
            set.Remove(site);
            if (set.Count > 0) return;

            _edgeByChunk.Remove(chunk);
            _spareSets.Push(set);
            int slot = _chunkSlot[chunk];
            int last = _chunks.Count - 1;
            if (slot != last)
            {
                var moved = _chunks[last];
                _chunks[slot] = moved;
                _chunkSlot[moved] = slot;
            }
            _chunks.RemoveAt(last);
            _chunkSlot.Remove(chunk);
            if (_cursor > _chunks.Count) _cursor = 0;
        }

        // ---------------- Batches ----------------

        void MarkHot(Vector2Int chunk)
        {
            if (_hotSet.Add(chunk)) _hot.Enqueue(chunk);
        }

        /// <summary>Wake every edge chunk within <paramref name="reachSites"/> of a wall-local point given in site
        /// units: the Serpent's skimmer met a prism there, so the next sweep looks there first. At most a 5 x 5
        /// block of chunks, so a skim costs the same whatever the wall's size.</summary>
        public void WakeNear(Vector2 siteUnits, float reachSites)
        {
            var centre = ChunkOf(new Vector2Int(Mathf.RoundToInt(siteUnits.x), Mathf.RoundToInt(siteUnits.y)));
            int r = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(0f, reachSites) / ChunkSites), 0, 2);
            for (int dx = -r; dx <= r; dx++)
            for (int dy = -r; dy <= r; dy++)
            {
                var c = new Vector2Int(centre.x + dx, centre.y + dy);
                if (_edgeByChunk.ContainsKey(c)) MarkHot(c);
            }
        }

        /// <summary>
        /// The chunks one sweep visits, written to <paramref name="into"/> (cleared first): up to
        /// <paramref name="maxHot"/> hot chunks, oldest first, then up to <paramref name="maxCold"/> more from the
        /// round-robin. A hot chunk whose edge has since emptied is dropped. Constant work per call.
        /// </summary>
        public int NextBatch(int maxHot, int maxCold, List<Vector2Int> into)
        {
            into.Clear();
            _batchSet.Clear();
            while (_hot.Count > 0 && into.Count < maxHot)
            {
                var c = _hot.Dequeue();
                _hotSet.Remove(c);
                if (_edgeByChunk.ContainsKey(c) && _batchSet.Add(c)) into.Add(c);
            }

            int cold = 0;
            for (int tries = 0; tries < _chunks.Count && cold < maxCold; tries++)
            {
                if (_cursor >= _chunks.Count) _cursor = 0;
                var c = _chunks[_cursor++];
                if (!_batchSet.Add(c)) continue;
                into.Add(c);
                cold++;
            }
            return into.Count;
        }

        /// <summary>The edge sites in one chunk, written to <paramref name="into"/> (cleared first).</summary>
        public int EdgesIn(Vector2Int chunk, List<Vector2Int> into)
        {
            into.Clear();
            if (_edgeByChunk.TryGetValue(chunk, out var set)) into.AddRange(set);
            return into.Count;
        }

        // ---------------- Standing / closure ----------------

        /// <summary>The brick at <paramref name="site"/> has landed: decide, once, whether each of the four holes
        /// it is a corner of is now closed.</summary>
        public void Land(Vector2Int site)
        {
            if (!_filled.Contains(site) || !_standing.Add(site)) return;
            for (int dx = -1; dx <= 0; dx++)
            for (int dy = -1; dy <= 0; dy++)
            {
                var cell = new Vector2Int(site.x + dx, site.y + dy);
                if (_closed.Contains(cell) || !CornersStanding(cell)) continue;
                _closed.Add(cell);
                if (_sealing) QueueSeal(cell);
            }
        }

        void Unland(Vector2Int site)
        {
            if (!_standing.Remove(site)) return;
            for (int dx = -1; dx <= 0; dx++)
            for (int dy = -1; dy <= 0; dy++)
                _closed.Remove(new Vector2Int(site.x + dx, site.y + dy));
        }

        bool CornersStanding(Vector2Int c) =>
            _standing.Contains(c) && _standing.Contains(new Vector2Int(c.x + 1, c.y)) &&
            _standing.Contains(new Vector2Int(c.x + 1, c.y + 1)) && _standing.Contains(new Vector2Int(c.x, c.y + 1));

        /// <summary>Lockdown on or off. Turned on, every hole already closed is queued once; off, the queue is
        /// dropped (closure is still tracked, so turning it on again needs no rescan of the bricks).</summary>
        public void SetSealing(bool on)
        {
            if (on == _sealing) return;
            _sealing = on;
            _sealQueue.Clear();
            _queued.Clear();
            if (on) foreach (var cell in _closed) QueueSeal(cell);
        }

        /// <summary>Queue a closed hole for a panel (a panel was shot out, or the seed's wall was held again).
        /// A hole already queued, or no longer closed, is ignored.</summary>
        public void QueueSeal(Vector2Int cell)
        {
            if (!_sealing || !_closed.Contains(cell)) return;
            if (_queued.Add(cell)) _sealQueue.Enqueue(cell);
        }

        /// <summary>Re-queue every closed hole: a one-off, for a wall that comes back to life.</summary>
        public void QueueAllClosed()
        {
            if (!_sealing) return;
            foreach (var cell in _closed) QueueSeal(cell);
        }

        /// <summary>The next hole still closed that is due a panel. False when the queue is empty.</summary>
        public bool TryNextSeal(out Vector2Int cell)
        {
            while (_sealQueue.Count > 0)
            {
                cell = _sealQueue.Dequeue();
                _queued.Remove(cell);
                if (_closed.Contains(cell)) return true;
            }
            cell = default;
            return false;
        }

        /// <summary>True if <paramref name="cell"/> has the seed's (0, 0) as a corner.</summary>
        public static bool TouchesSeed(Vector2Int cell) =>
            (cell.x == 0 || cell.x == -1) && (cell.y == 0 || cell.y == -1);

        static int FloorDiv(int a, int b) => a >= 0 ? a / b : -((-a + b - 1) / b);
    }
}
