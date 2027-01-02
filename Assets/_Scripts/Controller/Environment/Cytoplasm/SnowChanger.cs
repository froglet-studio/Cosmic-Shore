using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Utility;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Rendering;
using CosmicShore.Gameplay;
namespace CosmicShore.Gameplay
{
    public class SnowChanger : MonoBehaviour
    {
        /// <summary>
        /// A mode's own answer to "which way does the cytoplasm point?", in place of the crystal: Serpent Time's race
        /// line, so the whole cell reads as a current flowing round its circuit (Shombith, 2026-10-31: "show the track
        /// ... not by making a track"). Set with <see cref="SetFlow"/>; null (the default, every other mode) keeps the
        /// shipped law, every shard pointing at the local crystal. Asked once per shard per reorientation pass, so an
        /// implementation must be cheap and allocation-free.
        /// </summary>
        public interface IFlow
        {
            /// <param name="position">The shard's world position.</param>
            /// <param name="direction">Where the shard points (need not be unit length).</param>
            /// <param name="stretch01">How long the shard is drawn, 0 (a small mote) to 1 (the longest streak), in
            /// place of the crystal law's distance.</param>
            /// <returns>False to leave this shard to the shipped law.</returns>
            bool TryFlow(Vector3 position, out Vector3 direction, out float stretch01);
        }

        IFlow _flow;

        /// <summary>
        /// Point the cytoplasm along <paramref name="flow"/> instead of at the crystal (null restores the crystal law),
        /// and reorient once. A cell with no crystal never built its field (<see cref="Initialize"/> is gated on one,
        /// because the shards are how a pilot finds it), so a flow builds it here.
        /// </summary>
        public void SetFlow(IFlow flow)
        {
            _flow = flow;
            if (flow != null && ShardCount == 0) Initialize();
            ChangeSnowOrientation();
        }

        [SerializeField]
        CellRuntimeDataSO cellData;

        [SerializeField] GameObject snow;

        float nucleusRadius;
        float membraneRadius;

        [Header("Shard Density")]
        [Tooltip("Approximate spacing between shards - lower values produce more shards")]
        [SerializeField] int shardDistance = 100;

        [Tooltip("How the shards are strewn: evenly, or gathered into strands, shells or puffs. The count is the same " +
                 "in every layout and no part of the cell is left empty.")]
        [SerializeField] CytoplasmLayout layout = CytoplasmLayout.Even;

        [Tooltip("How large the shards are, against the size they have always been. The layouts that draw one figure across " +
                 "the cell use larger ones, or the figure is lost. The stretch with distance from the crystal is unchanged.")]
        [SerializeField, Min(0.1f)] float shardSize = 1f;

        [Header("Two Kinds Of Shard")]
        [Tooltip("A second shard among the first, such as a bee among petals: a shard prefab of one mesh. It wears the " +
                 "first one's material, so a cell's tint reaches both. Empty = every shard is the first kind.")]
        [SerializeField] GameObject companion;

        [Tooltip("One shard in this many is the companion. The count, the places and where they point are unchanged.")]
        [SerializeField, Min(2)] int companionEvery = 5;

        [Header("Optional Fields")]
        [SerializeField] bool lookAt;

        [Tooltip("Shards reoriented per frame. Reorientation used to run as one O(shardCount) " +
                 "LookAt loop inline in the OnCellItemsUpdated raise — i.e. inside the crystal-" +
                 "pickup physics callback, a multi-ms self-time spike at ~4k shards. Slicing " +
                 "spreads it invisibly over a few frames (shards drift slowly by design).")]
        [SerializeField] int shardsPerFrame = 128;

        [Header("Limbs Into Shards")]
        [Tooltip("Most shards the cell's dying spindles may add to the field. A withering or dying " +
                 "limb condenses into a new shard where it stood (Spindle.StampEvaporate -> " +
                 "AddMorphedShard), so the field fills with the ecology's history. Scaled by the " +
                 "cytoplasm density the device tier / quality preset allows, like the field itself. " +
                 "Past it a limb evaporates exactly as it always did. A performance backstop, not a " +
                 "look knob: each shard is one more instance to draw and reorient.")]
        [SerializeField] int maxMorphedShards = 800;

        [Tooltip("How many dying limbs it takes to leave one shard: 1 = every limb (Garrett, 2026-12-11: " +
                 "spindles decay into shards, and growing spindles draw them back in), 5 = every fifth " +
                 "(the 2026-10-21 rate, before the shards cycled). The other limbs evaporate. Counted " +
                 "per cell, so a plant's ordered wither still leaves its shards in order.")]
        [SerializeField, Min(1)] int limbsPerMorphedShard = 1;

        [Tooltip("How many settled limb shards a growing limb looks at to find the nearest one to draw in " +
                 "(TakeMorphedShard). A bound on the work one limb's birth does, not a look knob.")]
        [SerializeField, Min(1)] int takeSearchLimit = 64;

        // A List, not an array: dying limbs append to it (AddMorphedShard).
        List<GameObject> shards;

        // ── Instanced path (2026-10-16, lever L6) ──────────────────────────────────────
        // A shard prefab that is ONE mesh on ONE renderer with no children (shard.prefab) is drawn as one
        // instanced call from these arrays instead of ~4k GameObjects: the same shards, the same positions,
        // the same reorientation and scale law, minus ~4k renderers in the culling population (4,189 enabled
        // SnowMaterial renderers were the largest family in the first shared Unity capture) and ~4k
        // Instantiates at cell boot. Any other prefab keeps the GameObject path, unchanged.
        bool _instanced;
        Vector3[] _shardPos;
        Quaternion[] _shardRot;
        Vector3[] _shardScale;     // the shard's localScale, as the GameObject path would set it
        Matrix4x4[] _matrices;
        // The companion's own matrices: an instanced call draws one mesh, so the two kinds lie in two arrays, each
        // without gaps (CytoplasmKinds). Shard i's place, rotation and scale above are kept whole, in field order.
        Matrix4x4[] _companionMatrices;
        Mesh _companionMesh;
        int _every;                  // companionEvery while a companion is drawn, else 0
        // Live shards in the arrays above. The arrays are CAPACITY and grow by doubling as limbs
        // become shards, so _count, never Length, is the shard count.
        int _count;
        Mesh _mesh;
        Material _instancedMaterial; // a runtime copy with GPU instancing on; the asset is untouched
        RenderParams _renderParams;
        static readonly ProfilerMarker s_submit = new("SnowChanger.RenderMeshInstanced");
        readonly float nodeScaler = 10;
        readonly float nodeSize = .25f;
        Vector3 origin = Vector3.zero;
        Vector3 targetAxis;

        // Reorientation cursor: index of the next shard to process, or >= ShardCount
        // when idle. OnCellItemsUpdated only rewinds the cursor; Update does the work.
        int _reorientCursor = int.MaxValue;

        // A mode-side tint (CellVisualTint): ONE material clone for this cell's shards, made once, so recolouring the
        // whole cytoplasm is one SetColor a frame however many shards there are (a property block per shard would be
        // thousands of writes a frame). On the instanced path the clone IS _instancedMaterial (already this cell's own
        // copy). The snow prefab's own material is never written.
        static readonly int ColorId = Shader.PropertyToID("_Color");
        Material _tintMaterial;
        Color _baseColour = Color.white;

        // ── Shards condensing out of dying limbs ──────────────────────────────────────────
        // A shard a limb became grows from nothing to its law scale while the limb's own fade
        // runs, turning from the limb's heading to the crystal (continuity of existence: the
        // limb never pops out, the shard never pops in). Only these few shards are touched per
        // frame; a settled one is an ordinary shard and leaves the list.
        struct Condensing
        {
            public int Index;
            public float StartTime;
            public float Duration;
            public Quaternion From;
        }

        readonly List<Condensing> _condensing = new();
        int _morphedShards;
        int _dyingLimbs;

        // ── Shards drawn back into growing limbs (Garrett, 2026-12-11) ─────────────────────
        // The substance cycles: a dying limb condenses into a shard (above), and a growing limb
        // draws the nearest settled limb shard into itself, the shard travelling to the limb and
        // shrinking to nothing on the limb's own condense clock. Only shards limbs left are ever
        // taken: the field's own shards are the cytoplasm that points the way to the crystal.
        // A taken shard's slot is kept (zero scale, or its GameObject inactive) and reused by the
        // next limb that dies, so the arrays never shift and no index above goes stale.
        struct Dissolving
        {
            public int Index;
            public float StartTime;
            public float Duration;
            public Vector3 From;
            public Vector3 To;
            public Vector3 FromScale;
            public Quaternion FromRotation;
        }

        const float SpiralTurns = 3f;     // turns a drawn-in shard makes round its path
        const float SpiralWidth = 0.35f;  // the corkscrew's widest radius, as a share of the path's length

        readonly List<int> _settledMorphed = new();   // limb shards that finished condensing and can be drawn in
        readonly List<Dissolving> _dissolving = new();
        readonly Stack<int> _spentSlots = new();
        readonly HashSet<int> _spent = new();

        /// <summary>Settled limb shards across every field: a growing limb skips the cell lookup when there are none.</summary>
        public static int FreeMorphedShards { get; private set; }

        void OnEnable()
        {
            if (cellData) cellData.OnCellItemsUpdated.OnRaised += ChangeSnowOrientation;
        }

        void OnDisable()
        {
            if (cellData) cellData.OnCellItemsUpdated.OnRaised -= ChangeSnowOrientation;
        }

        // A satellite's field (Cell.SatelliteCytoplasmEnabled): bound to the satellite's OWN runtime data rather than the
        // scene asset the prefab names, thinned by a spacing scale, and built on the crystal's arrival when the cell has
        // none yet (a traversal cell's core crystal is handed to it just after its bootstrap).
        bool _initWhenCrystal;
        float _spacingScale = 1f;

        /// <summary>Point the field at <paramref name="data"/> (a satellite cell's own runtime) instead of the prefab's
        /// asset: its crystal is the one the shards point at, and its cell-items event re-aims them.</summary>
        public void Rebind(CellRuntimeDataSO data)
        {
            if (!data || data == cellData) return;
            if (isActiveAndEnabled && cellData) cellData.OnCellItemsUpdated.OnRaised -= ChangeSnowOrientation;
            cellData = data;
            if (isActiveAndEnabled) cellData.OnCellItemsUpdated.OnRaised += ChangeSnowOrientation;
        }

        /// <summary>Spread the shards this much wider than the config says (a satellite's field: fewer shards).</summary>
        public float SpacingScale { get => _spacingScale; set => _spacingScale = Mathf.Max(1f, value); }

        /// <summary>When the cell has no crystal yet, build the field when one arrives instead of never.</summary>
        public bool InitializeWhenCrystalArrives { get => _initWhenCrystal; set => _initWhenCrystal = value; }

        public void Initialize()
        {
            if (!cellData.TryGetLocalCrystal(out Crystal crystal) && _flow == null)
            {
                _pendingInit = _initWhenCrystal;
                return;
            }
            _pendingInit = false;

            _condensing.Clear();
            ForgetCycle();   // a slot freed in the field this one replaces may lie past the end of the new one
            _morphedShards = 0;
            _dyingLimbs = 0;

            if (cellData.Cell != null)
            {
                nucleusRadius = cellData.Cell.NucleusRadius;
                membraneRadius = cellData.Cell.MembraneRadius;
            }

            float innerR = nucleusRadius;
            float outerR = membraneRadius;
            // a cell config may space its motes wider than the prefab does (a big arena: the count is a CUBE of the radius)
            var config = cellData.Cell != null ? cellData.Cell.Config : null;
            float spacing = config != null && config.CytoplasmShardDistance > 0 ? config.CytoplasmShardDistance : shardDistance;
            spacing *= _spacingScale;
            float cellVolume = spacing * spacing * spacing;

            // Uniform density throughout the full sphere (0 → membrane)
            float sphereVolume = (4f / 3f) * Mathf.PI * (outerR * outerR * outerR);
            // A device tier or quality preset may THIN the field (GraphicsCuts.CytoplasmDensity:
            // MobileLow, the Low preset): fewer transparent shards to draw and reorient. Never to
            // zero - the shards point at the crystal, so they are how a pilot finds it.
            // Docs/PLATFORM_UNIFICATION.md §3.6, §3.10.
            int shardCount = Mathf.Max(1, Mathf.RoundToInt(sphereVolume / cellVolume * GraphicsCuts.CytoplasmDensity));

            _instanced = TryBeginInstanced(shardCount, outerR);
            if (!_instanced) shards = new List<GameObject>(shardCount);
            for (int i = 0; i < shardCount; i++)
            {
                Vector3 place = origin + CytoplasmLayouts.Place(layout, outerR);
                if (_instanced)
                {
                    _shardPos[i] = place;
                    _shardRot[i] = Quaternion.Normalize(snow.transform.rotation);
                    _shardScale[i] = Vector3.one * nodeScaler;
                    WriteMatrix(i);
                    _count++;
                    continue;
                }

                GameObject tempSnow = Instantiate(KindOf(i), transform, true);
                tempSnow.transform.localScale = Vector3.one * nodeScaler;
                tempSnow.transform.position = place;

                shards.Add(tempSnow);
                if (_tintMaterial) AssignTint(tempSnow);
            }

            ChangeSnowOrientation();
        }

        /// <summary>The cytoplasm's own colour (SnowGraph's <c>_Color</c> on the shard prefab's material).</summary>
        public bool TryGetMaterialColour(out Color colour)
        {
            colour = Color.white;
            var r = snow ? snow.GetComponentInChildren<Renderer>() : null;
            var m = r ? r.sharedMaterial : null;
            if (!m || !m.HasProperty(ColorId)) return false;
            colour = m.GetColor(ColorId);
            return true;
        }

        /// <summary>
        /// Make this cell's shards tintable: clone the shard material ONCE and point every shard at the clone. A loop over
        /// every shard, so call it before the moment that needs it (a mode's ready screen), not inside a transition.
        /// </summary>
        public void PrepareColourOverride()
        {
            if (_tintMaterial) return;
            if (_instanced)
            {
                // the instanced path already draws from this cell's own runtime copy (_instancedMaterial): tint that
                // one - no second clone, nothing to assign
                _tintMaterial = _instancedMaterial;
                if (_tintMaterial && _tintMaterial.HasProperty(ColorId)) _baseColour = _tintMaterial.GetColor(ColorId);
                return;
            }
            var r = snow ? snow.GetComponentInChildren<Renderer>() : null;
            var baseMat = r ? r.sharedMaterial : null;
            if (!baseMat) return;
            _tintMaterial = new Material(baseMat) { name = baseMat.name + " (cell tint)" };
            if (baseMat.HasProperty(ColorId)) _baseColour = baseMat.GetColor(ColorId);
            if (shards == null) return;
            for (int i = 0; i < shards.Count; i++) if (shards[i]) AssignTint(shards[i]);
        }

        /// <summary>Recolour every shard of this cell (the clone's colour; prepared on first use).</summary>
        public void SetColourOverride(Color colour)
        {
            PrepareColourOverride();
            if (_tintMaterial) _tintMaterial.SetColor(ColorId, colour);
        }

        /// <summary>Back to the material's own colour (the clone stays assigned; it now matches the original).</summary>
        public void ClearColourOverride()
        {
            if (_tintMaterial) _tintMaterial.SetColor(ColorId, _baseColour);
        }

        void AssignTint(GameObject shard)
        {
            var renderers = shard.GetComponentsInChildren<Renderer>();
            for (int k = 0; k < renderers.Length; k++) renderers[k].sharedMaterial = _tintMaterial;
        }

        /// <summary>Requests a reorientation pass. The work is time-sliced in Update
        /// (shardsPerFrame per frame) so SOAP raisers — e.g. the crystal-pickup chain,
        /// which raises OnCellItemsUpdated from a physics callback — never pay the
        /// O(shardCount) loop inline.</summary>
        public void ChangeSnowOrientation()
        {
            if (_pendingInit)
            {
                if (cellData && cellData.TryGetLocalCrystal(out _)) Initialize();
                return;
            }
            _reorientCursor = 0;
        }

        bool _pendingInit;

        int ShardCount => _instanced ? _count : shards?.Count ?? 0;

        /// <summary>Most shards dying limbs may still add: <see cref="maxMorphedShards"/> thinned by the
        /// same cytoplasm density as the field (Docs/PLATFORM_UNIFICATION.md §3.10).</summary>
        int MorphedShardCap => Mathf.FloorToInt(maxMorphedShards * GraphicsCuts.CytoplasmDensity + 0.5f);

        /// <summary>
        /// A dying spindle becomes a shard of this cytoplasm (Docs/ECOSYSTEM.md, "A dying limb
        /// becomes a cytoplasm shard"). The shard joins the shard list at <paramref name="position"/>,
        /// starts at zero scale facing <paramref name="limbRotation"/>, and condenses to an ordinary
        /// shard (its law scale, facing the crystal) over <paramref name="duration"/> seconds from
        /// <paramref name="startTime"/> (a <see cref="PrismClock"/> time: the limb's own fade start,
        /// so an ordered wither stays ordered). Only every <see cref="limbsPerMorphedShard"/>-th dying
        /// limb leaves one. Returns false, adding nothing, for the limbs in between, once the field holds
        /// <see cref="maxMorphedShards"/> limb shards, or before <see cref="Initialize"/> built it.
        /// </summary>
        public bool AddMorphedShard(Vector3 position, Quaternion limbRotation, float startTime, float duration)
        {
            // A match replay places the shards the match's limbs left (AddRecordedMorphedShard), not this run's.
            if (ReplayHoldsMorphs) return false;
            if (_morphedShards >= MorphedShardCap) return false;
            if (!_instanced && shards == null) return false;
            if (_dyingLimbs++ % Mathf.Max(1, limbsPerMorphedShard) != 0) return false;

            AddMorphedShardUngated(position, limbRotation, startTime, duration);
            MorphedShardAdded?.Invoke(this, position, limbRotation, startTime, duration);
            return true;
        }

        // ---- Match replay (Docs/REPLAYS.md §6.4). Additive: nothing here runs unless a replay asks. ----

        /// <summary>Raised after a dying limb's shard joined a field (field, position, limb rotation, start time, duration):
        /// the match recorder keeps it so a replay can leave the same shard at the same moment.</summary>
        public static event System.Action<SnowChanger, Vector3, Quaternion, float, float> MorphedShardAdded;

        /// <summary>While a match replay plays, live dying limbs leave no shards; the replay adds the recorded ones.</summary>
        public static bool ReplayHoldsMorphs { get; set; }

        // Fast enter-play-mode keeps statics: a replay that never reached its teardown must not hold the next session's morphs.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetReplayState()
        {
            ReplayHoldsMorphs = false;
            MorphedShardAdded = null;
            FreeMorphedShards = 0;
        }

        /// <summary>
        /// A growing limb draws a shard of this cytoplasm into itself (Garrett, 2026-12-11: "the spindle substance
        /// [should] multiply from and morph from shards"). The settled limb shard nearest
        /// <paramref name="limbPoint"/> (of the last <see cref="takeSearchLimit"/>) travels there and shrinks to
        /// nothing over <paramref name="duration"/> seconds from <paramref name="startTime"/> (the limb's own
        /// condense start), so the shard is gone exactly as the limb has grown. Growth never waits on a shard:
        /// false, taking nothing, when the field holds no settled limb shard, before <see cref="Initialize"/>, or
        /// while a match replay places the recorded field.
        /// </summary>
        public bool TakeMorphedShard(Vector3 limbPoint, float startTime, float duration)
        {
            if (ReplayHoldsMorphs || _settledMorphed.Count == 0) return false;
            if (!_instanced && shards == null) return false;

            int best = -1;
            float bestSqr = float.PositiveInfinity;
            int first = Mathf.Max(0, _settledMorphed.Count - Mathf.Max(1, takeSearchLimit));
            for (int k = first; k < _settledMorphed.Count; k++)
            {
                float d = (ShardPosition(_settledMorphed[k]) - limbPoint).sqrMagnitude;
                if (d < bestSqr) { bestSqr = d; best = k; }
            }
            if (best < 0) return false;

            int index = _settledMorphed[best];
            _settledMorphed[best] = _settledMorphed[^1];
            _settledMorphed.RemoveAt(_settledMorphed.Count - 1);
            FreeMorphedShards--;
            _morphedShards--;

            Vector3 fromScale = _instanced ? _shardScale[index] : shards[index] ? shards[index].transform.localScale : Vector3.zero;
            Quaternion fromRotation = _instanced ? _shardRot[index] : shards[index] ? shards[index].transform.rotation : Quaternion.identity;
            _dissolving.Add(new Dissolving
            {
                Index = index, StartTime = startTime, Duration = Mathf.Max(0.01f, duration),
                From = ShardPosition(index), To = limbPoint, FromScale = fromScale, FromRotation = fromRotation,
            });
            return true;
        }

        /// <summary>A new or recorded field replaces this one: no shard is settled, drawn in or spent any more.</summary>
        void ForgetCycle()
        {
            FreeMorphedShards -= _settledMorphed.Count;
            _settledMorphed.Clear();
            _dissolving.Clear();
            _spentSlots.Clear();
            _spent.Clear();
            if (!_instanced && shards != null)
                for (int i = 0; i < shards.Count; i++)
                    if (shards[i] && !shards[i].activeSelf) shards[i].SetActive(true);
        }

        Vector3 ShardPosition(int index) =>
            _instanced ? _shardPos[index] : shards[index] ? shards[index].transform.position : Vector3.zero;

        void DissolveTick()
        {
            float now = PrismClock.Now;
            for (int c = _dissolving.Count - 1; c >= 0; c--)
            {
                var d = _dissolving[c];
                float t = Mathf.Clamp01((now - d.StartTime) / d.Duration);
                float k = t * t * (3f - 2f * t);
                // Bonkers on purpose (Garrett's bimodal rule, 2026-12-11: perfect science or strikingly aphysical, never
                // nearly real): the shard does not glide in, it corkscrews round its path to the limb, spinning on it,
                // and the spiral closes to nothing at both ends so it leaves the field and meets the limb exactly.
                Vector3 path = d.To - d.From;
                float length = path.magnitude;
                Vector3 axis = length > 1e-5f ? path / length : Vector3.up;
                Vector3 side = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                Vector3 up = Vector3.Cross(axis, side);
                float turn = k * SpiralTurns * 2f * Mathf.PI, radius = SpiralWidth * length * Mathf.Sin(Mathf.PI * k);
                Vector3 position = Vector3.Lerp(d.From, d.To, k) + radius * (Mathf.Cos(turn) * side + Mathf.Sin(turn) * up);
                Quaternion spin = Quaternion.AngleAxis(turn * Mathf.Rad2Deg, axis);
                Vector3 scale = d.FromScale * (1f - k);
                if (_instanced)
                {
                    _shardPos[d.Index] = position;
                    _shardRot[d.Index] = spin * d.FromRotation;
                    _shardScale[d.Index] = scale;
                    WriteMatrix(d.Index);
                }
                else
                {
                    var go = shards[d.Index];
                    if (go) { go.transform.SetPositionAndRotation(position, spin * d.FromRotation); go.transform.localScale = scale; }
                }

                if (t < 1f) continue;
                _dissolving.RemoveAt(c);
                if (!_instanced && shards[d.Index]) shards[d.Index].SetActive(false);
                _spent.Add(d.Index);
                _spentSlots.Push(d.Index);
            }
        }

        /// <summary>How many shards the field holds now (its own and the limbs'), less those growing limbs drew in.</summary>
        public int ShardTotal => ShardCount - _spent.Count;

        /// <summary>Every shard's position, in field order, into <paramref name="into"/> (cleared first).</summary>
        public void CopyShardPositions(List<Vector3> into)
        {
            into.Clear();
            int n = ShardCount;
            for (int i = 0; i < n; i++)
            {
                if (_spent.Count > 0 && _spent.Contains(i)) continue;   // drawn into a limb: not in the field
                if (_instanced) into.Add(_shardPos[i]);
                else into.Add(shards[i] ? shards[i].transform.position : Vector3.zero);
            }
        }

        /// <summary>
        /// Stand the field's shards at <paramref name="positions"/> (a recorded field), growing or trimming it to that
        /// many; each then points and sizes by the shard law as usual. Any shard still condensing is settled. False,
        /// changing nothing, before <see cref="Initialize"/> built the field or for an empty list.
        /// </summary>
        public bool ApplyShardPositions(IReadOnlyList<Vector3> positions)
        {
            if (positions == null || positions.Count == 0) return false;
            if (!_instanced && shards == null) return false;
            _condensing.Clear();
            ForgetCycle();
            int n = positions.Count;

            if (_instanced)
            {
                while (_shardPos.Length < n) GrowInstancedCapacity();
                for (int i = 0; i < n; i++)
                {
                    if (i >= _count)
                    {
                        _shardRot[i] = snow ? Quaternion.Normalize(snow.transform.rotation) : Quaternion.identity;
                        _shardScale[i] = Vector3.one * nodeScaler;
                    }
                    _shardPos[i] = positions[i];
                    WriteMatrix(i);
                }
                _count = n;
            }
            else
            {
                for (int i = shards.Count - 1; i >= n; i--)
                {
                    if (shards[i]) Destroy(shards[i]);
                    shards.RemoveAt(i);
                }
                for (int i = 0; i < n; i++)
                {
                    if (i >= shards.Count || !shards[i])
                    {
                        var shard = Instantiate(KindOf(i), transform, true);
                        shard.transform.localScale = Vector3.one * nodeScaler;
                        if (_tintMaterial) AssignTint(shard);
                        if (i >= shards.Count) shards.Add(shard); else shards[i] = shard;
                    }
                    shards[i].transform.position = positions[i];
                }
            }

            ChangeSnowOrientation();
            return true;
        }

        /// <summary>A recorded limb's shard, as <see cref="AddMorphedShard"/> adds one but without its thinning or cap
        /// (the recording already kept only the shards the match's field took).</summary>
        public bool AddRecordedMorphedShard(Vector3 position, Quaternion limbRotation, float startTime, float duration)
        {
            if (!_instanced && shards == null) return false;
            AddMorphedShardUngated(position, limbRotation, startTime, duration);
            return true;
        }

        void AddMorphedShardUngated(Vector3 position, Quaternion limbRotation, float startTime, float duration)
        {
            // A limb's world rotation, read through scaled parents, comes back a hair off unit length
            // (1.000011 measured). Matrix4x4.TRS refuses such a quaternion ("Quaternion To Matrix conversion
            // failed", 13 in one run, E-2ac492440f and its twelve siblings) and the instanced shard gets no
            // matrix. Same orientation, unit length.
            limbRotation = Quaternion.Normalize(limbRotation);

            int index;
            if (_spentSlots.Count > 0)
            {
                // A slot a growing limb emptied: the arrays keep their order, so nothing else moves.
                index = _spentSlots.Pop();
                _spent.Remove(index);
                if (_instanced)
                {
                    _shardPos[index] = position;
                    _shardRot[index] = limbRotation;
                    _shardScale[index] = Vector3.zero;
                    WriteMatrix(index);
                }
                else if (shards[index])
                {
                    var reused = shards[index];
                    reused.transform.SetPositionAndRotation(position, limbRotation);
                    reused.transform.localScale = Vector3.zero;
                    reused.SetActive(true);
                }
                else
                {
                    var fresh = Instantiate(KindOf(index), transform, true);
                    fresh.transform.SetPositionAndRotation(position, limbRotation);
                    fresh.transform.localScale = Vector3.zero;
                    if (_tintMaterial) AssignTint(fresh);
                    shards[index] = fresh;
                }
            }
            else if (_instanced)
            {
                index = _count;
                if (index == _shardPos.Length) GrowInstancedCapacity();
                _shardPos[index] = position;
                _shardRot[index] = limbRotation;
                _shardScale[index] = Vector3.zero;
                WriteMatrix(index);
                _count++;
            }
            else
            {
                index = shards.Count;
                GameObject shard = Instantiate(KindOf(index), transform, true);
                shard.transform.SetPositionAndRotation(position, limbRotation);
                shard.transform.localScale = Vector3.zero;
                shards.Add(shard);
                if (_tintMaterial) AssignTint(shard);   // a tinted cell's new shard wears the tint too
            }

            _morphedShards++;
            _condensing.Add(new Condensing { Index = index, StartTime = startTime, Duration = Mathf.Max(0.01f, duration), From = limbRotation });
        }

        void GrowInstancedCapacity()
        {
            int capacity = Mathf.Max(16, _shardPos.Length * 2);
            System.Array.Resize(ref _shardPos, capacity);
            System.Array.Resize(ref _shardRot, capacity);
            System.Array.Resize(ref _shardScale, capacity);
            System.Array.Resize(ref _matrices, capacity - CytoplasmKinds.Companions(capacity, _every));
            System.Array.Resize(ref _companionMatrices, CytoplasmKinds.Companions(capacity, _every));
        }

        /// <summary>The prefab shard <paramref name="i"/> is made from, on the GameObject path.</summary>
        GameObject KindOf(int i) => companion && CytoplasmKinds.IsCompanion(i, companionEvery) ? companion : snow;

        void Update()
        {
            if (ShardCount > 0 && _reorientCursor < ShardCount) ReorientSlice();
            // After the slice: a condensing shard the slice just set to its full law scale is
            // brought back to where its condense has reached, in the same frame.
            if (_condensing.Count > 0) CondenseTick();
            if (_dissolving.Count > 0) DissolveTick();
            if (_instanced)
                using (s_submit.Auto())
                {
                    int companions = CytoplasmKinds.Companions(_count, _every);
                    Submit(_mesh, _matrices, _count - companions);
                    Submit(_companionMesh, _companionMatrices, companions);
                }
        }

        /// <summary>In calls of 1023, the per-call instance limit NcaCreatureFauna's fallback draw keeps to.</summary>
        void Submit(Mesh mesh, Matrix4x4[] matrices, int count)
        {
            for (int start = 0; start < count; start += 1023)
                Graphics.RenderMeshInstanced(_renderParams, mesh, 0, matrices, Mathf.Min(1023, count - start), start);
        }

        void CondenseTick()
        {
            cellData.TryGetLocalCrystal(out Crystal crystal);
            float now = PrismClock.Now;
            for (int c = _condensing.Count - 1; c >= 0; c--)
            {
                var condensing = _condensing[c];
                float t = Mathf.Clamp01((now - condensing.StartTime) / condensing.Duration);
                float k = t * t * (3f - 2f * t);

                Vector3 position;
                Transform shard = null;
                if (_instanced) position = _shardPos[condensing.Index];
                else
                {
                    var go = shards[condensing.Index];
                    if (!go) { _condensing.RemoveAt(c); continue; }
                    shard = go.transform;
                    position = shard.position;
                }

                ShardLaw(position, crystal, condensing.From, out Quaternion lawRotation, out Vector3 lawScale);
                Quaternion rotation = Quaternion.Slerp(condensing.From, lawRotation, k);
                Vector3 scale = lawScale * k;
                if (_instanced)
                {
                    _shardRot[condensing.Index] = rotation;
                    _shardScale[condensing.Index] = scale;
                    WriteMatrix(condensing.Index);
                }
                else
                {
                    shard.rotation = rotation;
                    shard.localScale = scale;
                }

                if (t >= 1f)
                {
                    _condensing.RemoveAt(c);
                    _settledMorphed.Add(condensing.Index);   // a growing limb may draw it in now
                    FreeMorphedShards++;
                }
            }
        }

        void OnDestroy()
        {
            FreeMorphedShards -= _settledMorphed.Count;
            _settledMorphed.Clear();
            if (_instancedMaterial) Destroy(_instancedMaterial);
            if (_tintMaterial && _tintMaterial != _instancedMaterial) Destroy(_tintMaterial);   // the GameObject path's clone
        }

        /// <summary>Sets up the instanced path when the shard prefab is a single mesh with a single material
        /// and no children; false keeps the GameObject path.</summary>
        bool TryBeginInstanced(int count, float outerRadius)
        {
            if (!SystemInfo.supportsInstancing) return false;
            if (!snow || snow.transform.childCount > 0) return false;
            if (!snow.TryGetComponent(out MeshFilter filter) || !filter.sharedMesh) return false;
            if (!snow.TryGetComponent(out MeshRenderer renderer) || renderer.sharedMaterials.Length != 1 || !renderer.sharedMaterial) return false;
            // Only Transform + MeshFilter + MeshRenderer: anything else on the shard is behaviour the
            // GameObject path runs and this one would silently drop.
            if (snow.GetComponents<Component>().Length != 3) return false;
            // A companion that is not one plain mesh sends the whole field down the GameObject path, which draws anything.
            MeshFilter companionFilter = null;
            if (companion && (companion.transform.childCount > 0 || companion.GetComponents<Component>().Length != 3 ||
                              !companion.TryGetComponent(out companionFilter) || !companionFilter.sharedMesh)) return false;
            _every = companion ? companionEvery : 0;
            _companionMesh = companion ? companionFilter.sharedMesh : null;

            _mesh = filter.sharedMesh;
            _instancedMaterial = new Material(renderer.sharedMaterial) { name = renderer.sharedMaterial.name + " (instanced)", enableInstancing = true };
            _renderParams = new RenderParams(_instancedMaterial)
            {
                layer = snow.layer,
                worldBounds = new Bounds(origin, Vector3.one * (Mathf.Max(1f, outerRadius) * 2.2f)),
                shadowCastingMode = renderer.shadowCastingMode,
                receiveShadows = renderer.receiveShadows,
                renderingLayerMask = renderer.renderingLayerMask,
            };
            _shardPos = new Vector3[count];
            _shardRot = new Quaternion[count];
            _shardScale = new Vector3[count];
            _companionMatrices = new Matrix4x4[CytoplasmKinds.Companions(count, _every)];
            _matrices = new Matrix4x4[count - _companionMatrices.Length];
            _count = 0;
            return true;
        }

        void WriteMatrix(int i)
        {
            // The GameObject path parents each shard under this transform with worldPositionStays, so its
            // world scale is this object's lossy scale times the localScale it is given.
            var matrix = Matrix4x4.TRS(_shardPos[i], _shardRot[i], Vector3.Scale(transform.lossyScale, _shardScale[i]));
            int slot = CytoplasmKinds.Slot(i, _every);
            if (CytoplasmKinds.IsCompanion(i, _every)) _companionMatrices[slot] = matrix;
            else _matrices[slot] = matrix;
        }

        void ReorientSlice()
        {
            Crystal crystal = null;
            if (cellData == null || membraneRadius <= 0f ||
                (!cellData.TryGetLocalCrystal(out crystal) && _flow == null))
            {
                _reorientCursor = int.MaxValue;
                return;
            }

            int end = Mathf.Min(_reorientCursor + Mathf.Max(1, shardsPerFrame), ShardCount);
            if (_instanced)
            {
                ReorientInstanced(crystal, _reorientCursor, end);
                _reorientCursor = end;
                return;
            }
            float nodeScalerOverThree = nodeScaler / 3;
            Vector3 axisN = targetAxis.normalized; // hoisted: targetAxis is invariant across the shard loop
            for (int i = _reorientCursor; i < end; i++)
            {
                var shard = shards[i];
                if (!shard || (_spent.Count > 0 && _spent.Contains(i))) continue;   // drawn into a limb
                float normalizedDistance;
                if (_flow != null && _flow.TryFlow(shard.transform.position, out Vector3 flowDir, out float stretch))
                {
                    normalizedDistance = Mathf.Clamp01(stretch);
                    SafeLookRotation.TrySet(shard.transform, flowDir, shard);
                }
                else if (crystal)
                {
                    float clampedDistance =
                        Mathf.Clamp((shard.transform.position - crystal.transform.position).magnitude, 0,
                            membraneRadius);
                    normalizedDistance = clampedDistance / membraneRadius;
                    shard.transform.LookAt(crystal.transform);
                }
                else
                {
                    var reject = shard.transform.position -
                                 (Vector3.Dot(shard.transform.position, axisN) * axisN);
                    float clampedDistance = Mathf.Clamp(reject.magnitude, 0, membraneRadius);
                    normalizedDistance = clampedDistance / membraneRadius;
                    if (lookAt)
                        SafeLookRotation.TrySet(shard.transform, -reject.normalized, shard);
                    else
                        SafeLookRotation.TrySet(shard.transform, targetAxis, shard);
                }

                shard.transform.localScale = shardSize * (Vector3.forward * (normalizedDistance * nodeScaler + nodeSize) +
                                                          Vector3.one * (normalizedDistance * nodeScalerOverThree + nodeSize));
            }

            _reorientCursor = end;
        }

        /// <summary>The GameObject path's per-shard law (LookAt the crystal, else face the axis), on arrays.</summary>
        void ReorientInstanced(Crystal crystal, int start, int end)
        {
            for (int i = start; i < end; i++)
            {
                if (_spent.Count > 0 && _spent.Contains(i)) continue;   // drawn into a limb: stays at zero scale
                ShardLaw(_shardPos[i], crystal, _shardRot[i], out _shardRot[i], out _shardScale[i]);
                WriteMatrix(i);
            }
        }

        /// <summary>Where a shard at <paramref name="p"/> points and how big it is: LookAt the crystal (else
        /// face the axis), stretched by its distance. <paramref name="rotation"/> keeps
        /// <paramref name="current"/> where no heading can be derived.</summary>
        void ShardLaw(Vector3 p, Crystal crystal, Quaternion current, out Quaternion rotation, out Vector3 scale)
        {
            rotation = current;
            float normalizedDistance;
            if (_flow != null && _flow.TryFlow(p, out Vector3 flowDir, out float stretch))
            {
                normalizedDistance = Mathf.Clamp01(stretch);
                if (SafeLookRotation.TryGet(flowDir, out var flowRot, this, logError: false)) rotation = flowRot;
            }
            else if (crystal)
            {
                Vector3 to = crystal.transform.position - p;
                normalizedDistance = Mathf.Clamp(to.magnitude, 0, membraneRadius) / membraneRadius;
                if (SafeLookRotation.TryGet(to, out var rot, this, logError: false)) rotation = rot;
            }
            else
            {
                Vector3 axisN = targetAxis.normalized;
                var reject = p - (Vector3.Dot(p, axisN) * axisN);
                normalizedDistance = Mathf.Clamp(reject.magnitude, 0, membraneRadius) / membraneRadius;
                Vector3 dir = lookAt ? -reject.normalized : targetAxis;
                if (SafeLookRotation.TryGet(dir, out var rot, this, logError: false)) rotation = rot;
            }
            float nodeScalerOverThree = nodeScaler / 3;
            scale = shardSize * (Vector3.forward * (normalizedDistance * nodeScaler + nodeSize) +
                                 Vector3.one * (normalizedDistance * nodeScalerOverThree + nodeSize));
        }

        public void SetOrigin(Vector3 o) => origin = o;
    }
}
