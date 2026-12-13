using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Server-authoritative flora PLACEMENT replication for a <see cref="Cell"/>
    /// (Docs/ECOSYSTEM_NETWORK_SYNC.md). It replicates the DECISION and nothing else:
    ///
    ///   - Server: planting decisions run only here (the client planting loops are
    ///     authority-gated). Every planted replicated species becomes a slot in a
    ///     <see cref="NetworkList{T}"/> — species index into the cell's own spawn profile,
    ///     root pose, domain, element — and flips to Withered when the plant dies.
    ///   - Client: plants the SAME species at the SAME pose in the SAME domain carrying the
    ///     SAME element, then GROWS IT LOCALLY. Late joiners read the whole list on connect
    ///     (NetworkList initial sync), so they reconstruct the standing population without the
    ///     host's world ever being torn down.
    ///
    /// <b>The fidelity contract is deliberate and is the whole design.</b> Same species, same
    /// place, same domain, same element — NOT the same shape. Growth consults the LOCAL
    /// <c>PrismSpatialIndex</c> (it reserves against this peer's own occupancy, which includes
    /// this peer's own trails), so a plant's form is emergent per peer by construction; a shared
    /// seed could not make two peers' forests identical and is not attempted. That is also why
    /// there is no growth mirror on the wire: a plant is a growth RULE, and replicating the rule's
    /// output would cost continuously for a fidelity nobody asked for.
    ///
    /// Flora carry NO NetworkObject of their own — a forest is thousands of plants and one
    /// NetworkObject each is not affordable, whereas one slot list on the cell is a few bytes per
    /// plant, paid once at planting. That is the structural difference from
    /// <see cref="FaunaNetworkSync"/>, where the creatures MOVE and each needs its own transform
    /// stream.
    ///
    /// Like <see cref="CellNetworkSync"/>, this component is OPTIONAL and inert when never
    /// network-spawned: offline scenes, tool scenes and the freestyle toys behave exactly as
    /// before.
    /// </summary>
    [RequireComponent(typeof(Cell))]
    public class FloraNetworkSync : NetworkBehaviour
    {
        public enum SlotState : byte
        {
            Empty = 0,
            Alive = 1,
            Withered = 2,
        }

        /// <summary>Which table a slot's species index points into.</summary>
        public enum SpeciesSource : byte
        {
            /// <summary>An index into the host cell's own <c>SpawnProfile.SupportedFloras</c>.</summary>
            Profile = 0,
            /// <summary>An index into the global species catalog (S2's <c>EcologySpeciesCatalog</c>): a species no
            /// profile lists (the Spawn Matrix toy, a vessel's planting). Reserved until the catalog merges.</summary>
            Catalog = 1,
        }

        /// <summary>
        /// One planting DECISION, packed (protocol 51). Everything a peer needs to stand the same plant in the same
        /// place: which species, the root pose (and the up of the site it was rooted in, when it had one), the
        /// domain, the ELEMENT, whether it was born of a parent, and the slot's state. The element is carried for the
        /// same reason the fauna identity carries it: a lifeform is its species and its element (Docs/ECOSYSTEM.md
        /// §40).
        ///
        /// <para><b>Why packed.</b> A forest is the largest standing population a cell replicates and the whole list
        /// is a late joiner's payload, so the pose is quantized instead of the forest thinned (performance never
        /// changes the design, LOCKED): the position as three 21-bit fixed-point offsets from the cell centre
        /// (1/32 unit, ±32768 units), the attitude as smallest-three at 15 bits a component (under 0.01°), the up as
        /// an 8+8 bit octahedral normal. 21 bytes a slot on the wire, against 33 for the raw floats it replaced
        /// (<see cref="WireBytesPerSlot"/>, held by <c>FloraSlotDataTests</c>).</para>
        ///
        /// <para>Bit layout of <see cref="Attitude"/>: 0-1 the dropped component, 2-46 three 15-bit components,
        /// 47-49 domain, 50-52 element, 53-54 state, 55 has-up, 56 offspring, 57 species source, 58-63 free.</para>
        /// </summary>
        public struct FloraSlotData : INetworkSerializable, System.IEquatable<FloraSlotData>
        {
            public const int WireBytesPerSlot = 8 + 8 + 2 + 2 + 1;
            public const int PositionQuantaPerUnit = 32;
            const int PositionBits = 21;
            const int PositionBias = 1 << (PositionBits - 1);
            const ulong PositionMask = (1UL << PositionBits) - 1;
            /// <summary>How far from the cell centre a root can be and still be carried (world units).</summary>
            public const float PositionRange = (float)PositionBias / PositionQuantaPerUnit;

            const int RotationBits = 15;
            const float RotationQuanta = (1 << RotationBits) - 1;
            const ulong RotationMask = (1UL << RotationBits) - 1;
            const float InvSqrt2 = 0.70710678f;

            const int DomainShift = 47, ElementShift = 50, StateShift = 53;
            const int HasUpBit = 55, OffspringBit = 56, CatalogBit = 57;

            /// <summary>Root position, cell-relative fixed point (x | y &lt;&lt; 21 | z &lt;&lt; 42).</summary>
            public ulong Position;
            /// <summary>Attitude (smallest-three) plus the packed identity bits; see the struct's layout note.</summary>
            public ulong Attitude;
            /// <summary>Index into the table <see cref="Source"/> names.</summary>
            public ushort Species;
            /// <summary>The planting site's up, octahedral 8+8 bits; read only when <see cref="HasUp"/>.</summary>
            public ushort Up;
            /// <summary>Index into the config's ElementPalette; -1 = its own Variant.</summary>
            public sbyte PaletteIndex;

            public static FloraSlotData Create(Vector3 cellRelativePosition, Quaternion rotation, Vector3? up,
                SpeciesSource source, int species, int paletteIndex, Domains domain, Element element,
                SlotState state, bool offspring)
            {
                var slot = new FloraSlotData
                {
                    Position = PackPosition(cellRelativePosition),
                    Attitude = PackRotation(rotation),
                    Species = (ushort)Mathf.Clamp(species, 0, ushort.MaxValue),
                    PaletteIndex = (sbyte)Mathf.Clamp(paletteIndex, -1, sbyte.MaxValue),
                };
                slot.SetBits(DomainShift, 3, (ulong)domain);
                slot.SetBits(ElementShift, 3, (ulong)element);
                slot.SetBits(StateShift, 2, (ulong)state);
                slot.SetBits(CatalogBit, 1, source == SpeciesSource.Catalog ? 1UL : 0UL);
                slot.SetBits(OffspringBit, 1, offspring ? 1UL : 0UL);
                if (up.HasValue && up.Value.sqrMagnitude > 0.0001f)
                {
                    slot.Up = PackNormal(up.Value);
                    slot.SetBits(HasUpBit, 1, 1UL);
                }
                return slot;
            }

            public Domains Domain => (Domains)GetBits(DomainShift, 3);
            public Element Element => (Element)GetBits(ElementShift, 3);
            public SlotState State => (SlotState)GetBits(StateShift, 2);
            public bool HasUp => GetBits(HasUpBit, 1) != 0;
            public bool Offspring => GetBits(OffspringBit, 1) != 0;
            public SpeciesSource Source => GetBits(CatalogBit, 1) != 0 ? SpeciesSource.Catalog : SpeciesSource.Profile;

            /// <summary>This slot with only its state changed (the death path's Withered flip).</summary>
            public FloraSlotData WithState(SlotState state)
            {
                var copy = this;
                copy.SetBits(StateShift, 2, (ulong)state);
                return copy;
            }

            /// <summary>True when a root this far from its cell centre can be carried at all.</summary>
            public static bool InRange(Vector3 cellRelativePosition) =>
                Mathf.Abs(cellRelativePosition.x) < PositionRange &&
                Mathf.Abs(cellRelativePosition.y) < PositionRange &&
                Mathf.Abs(cellRelativePosition.z) < PositionRange;

            public Vector3 CellRelativePosition => new(
                UnpackAxis(Position), UnpackAxis(Position >> PositionBits), UnpackAxis(Position >> (2 * PositionBits)));

            public Quaternion Rotation
            {
                get
                {
                    int dropped = (int)(Attitude & 3UL);
                    float a = UnpackComponent(Attitude >> 2);
                    float b = UnpackComponent(Attitude >> (2 + RotationBits));
                    float c = UnpackComponent(Attitude >> (2 + 2 * RotationBits));
                    float d = Mathf.Sqrt(Mathf.Max(0f, 1f - a * a - b * b - c * c));
                    return dropped switch
                    {
                        0 => new Quaternion(d, a, b, c),
                        1 => new Quaternion(a, d, b, c),
                        2 => new Quaternion(a, b, d, c),
                        _ => new Quaternion(a, b, c, d),
                    };
                }
            }

            public bool TryGetUp(out Vector3 up)
            {
                up = HasUp ? UnpackNormal(Up) : Vector3.zero;
                return HasUp;
            }

            public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
            {
                serializer.SerializeValue(ref Position);
                serializer.SerializeValue(ref Attitude);
                serializer.SerializeValue(ref Species);
                serializer.SerializeValue(ref Up);
                serializer.SerializeValue(ref PaletteIndex);
            }

            public bool Equals(FloraSlotData other) =>
                Position == other.Position && Attitude == other.Attitude && Species == other.Species &&
                Up == other.Up && PaletteIndex == other.PaletteIndex;

            public override bool Equals(object obj) => obj is FloraSlotData other && Equals(other);
            public override int GetHashCode() => System.HashCode.Combine(Position, Attitude, Species, Up, PaletteIndex);

            // ── packing ───────────────────────────────────────────────────

            ulong GetBits(int shift, int width) => (Attitude >> shift) & ((1UL << width) - 1);

            void SetBits(int shift, int width, ulong value)
            {
                ulong mask = ((1UL << width) - 1) << shift;
                Attitude = (Attitude & ~mask) | ((value << shift) & mask);
            }

            static ulong PackPosition(Vector3 p) =>
                PackAxis(p.x) | (PackAxis(p.y) << PositionBits) | (PackAxis(p.z) << (2 * PositionBits));

            static ulong PackAxis(float v)
            {
                long q = (long)Mathf.Floor(v * PositionQuantaPerUnit + 0.5f) + PositionBias;
                if (q < 0) q = 0;
                if (q > (long)PositionMask) q = (long)PositionMask;
                return (ulong)q;
            }

            static float UnpackAxis(ulong bits) =>
                ((long)(bits & PositionMask) - PositionBias) / (float)PositionQuantaPerUnit;

            static ulong PackRotation(Quaternion q)
            {
                float mag = Mathf.Sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
                if (mag < 1e-6f) q = Quaternion.identity;
                else { q.x /= mag; q.y /= mag; q.z /= mag; q.w /= mag; }

                float ax = Mathf.Abs(q.x), ay = Mathf.Abs(q.y), az = Mathf.Abs(q.z), aw = Mathf.Abs(q.w);
                int dropped = 0;
                float largest = ax;
                if (ay > largest) { dropped = 1; largest = ay; }
                if (az > largest) { dropped = 2; largest = az; }
                if (aw > largest) dropped = 3;

                // q and -q are one attitude: send the one whose dropped component is positive, so the receiver
                // can rebuild it as +sqrt(1 - the rest).
                float sign = q[dropped] < 0f ? -1f : 1f;
                float a, b, c;
                switch (dropped)
                {
                    case 0: a = q.y; b = q.z; c = q.w; break;
                    case 1: a = q.x; b = q.z; c = q.w; break;
                    case 2: a = q.x; b = q.y; c = q.w; break;
                    default: a = q.x; b = q.y; c = q.z; break;
                }
                return (ulong)dropped
                       | (PackComponent(a * sign) << 2)
                       | (PackComponent(b * sign) << (2 + RotationBits))
                       | (PackComponent(c * sign) << (2 + 2 * RotationBits));
            }

            static ulong PackComponent(float v)
            {
                float t = Mathf.Clamp01((v / InvSqrt2) * 0.5f + 0.5f);
                return (ulong)Mathf.FloorToInt(t * RotationQuanta + 0.5f);
            }

            static float UnpackComponent(ulong bits)
            {
                float t = (bits & RotationMask) / RotationQuanta;
                return (t * 2f - 1f) * InvSqrt2;
            }

            static ushort PackNormal(Vector3 n)
            {
                n /= Mathf.Abs(n.x) + Mathf.Abs(n.y) + Mathf.Abs(n.z);
                float x = n.x, y = n.y;
                if (n.z < 0f)
                {
                    x = (1f - Mathf.Abs(n.y)) * (n.x >= 0f ? 1f : -1f);
                    y = (1f - Mathf.Abs(n.x)) * (n.y >= 0f ? 1f : -1f);
                }
                int qx = Mathf.Clamp(Mathf.FloorToInt((x * 0.5f + 0.5f) * 255f + 0.5f), 0, 255);
                int qy = Mathf.Clamp(Mathf.FloorToInt((y * 0.5f + 0.5f) * 255f + 0.5f), 0, 255);
                return (ushort)(qx | (qy << 8));
            }

            static Vector3 UnpackNormal(ushort bits)
            {
                float x = (bits & 0xFF) / 255f * 2f - 1f;
                float y = ((bits >> 8) & 0xFF) / 255f * 2f - 1f;
                float z = 1f - Mathf.Abs(x) - Mathf.Abs(y);
                if (z < 0f)
                {
                    float ox = x;
                    x = (1f - Mathf.Abs(y)) * (ox >= 0f ? 1f : -1f);
                    y = (1f - Mathf.Abs(ox)) * (y >= 0f ? 1f : -1f);
                }
                return new Vector3(x, y, z).normalized;
            }
        }

        [SerializeField] Cell cell;

        [Tooltip("The species catalog (generated by Tools/Build/author_ecology_species_catalog.py): names a plant no " +
                 "spawn profile of this cell lists - the Spawn Matrix's, a vessel's planting, a lava-lamp swap's - " +
                 "by its stable index. Empty falls back to the cell's fauna stream's catalog.")]
        [SerializeField] EcologySpeciesCatalog catalog;

        NetworkList<FloraSlotData> _slots;

        // Server: slot index -> the live plant, so a death can find its slot.
        readonly Dictionary<int, Flora> _serverFlora = new();
        // Client: slot index -> the reconstructed local plant.
        readonly Dictionary<int, Flora> _clientFlora = new();

        void Awake()
        {
            if (!cell) cell = GetComponent<Cell>();
            _slots = new NetworkList<FloraSlotData>();
        }

        // ------------------------------------------------------------------
        //  Authority
        // ------------------------------------------------------------------

        /// <summary>
        /// True when THIS peer makes planting decisions. Shares its rule with
        /// <see cref="FaunaNetworkSync.IsSimAuthority"/> rather than restating it — "who
        /// simulates the ecology" is ONE question and a second copy is a second thing to
        /// forget to update.
        /// </summary>
        public static bool IsSimAuthority => FaunaNetworkSync.IsSimAuthority;

        // ------------------------------------------------------------------
        //  Server: planting registration (called from the canonical spawn seam)
        // ------------------------------------------------------------------

        /// <summary>
        /// Registers a freshly planted flora for replication. Safe from ANY caller: no-ops on
        /// clients, offline, on cells without this component, on species that are opted out
        /// (<see cref="FloraConfigurationSO.NetworkSynced"/>), and on flora this cell cannot name:
        /// planted outside the cell's own profile AND missing from the global species catalog
        /// (a config newer than the catalog) - that one stays peer-local. A plant the profile does
        /// not list (the Spawn Matrix, the freestyle conveyor) is named by the catalog (S5).
        /// </summary>
        public static void ServerOnPlanted(Cell host, FloraConfigurationSO config, Flora instance)
        {
            if (!host || !config || !instance) return;
            if (!config.NetworkSynced) return;
            if (!host.TryGetComponent(out FloraNetworkSync sync)) return;
            sync.ServerRegister(config, instance);
        }

        /// <summary>
        /// True when a planting of <paramref name="config"/> in <paramref name="host"/> crosses the wire: the
        /// species is synced, the cell's slot list is live, and the cell can NAME the species. The question a
        /// client's planting gate should ask before it declines to plant a synced species itself - a species this
        /// returns false for will never arrive from the server, so a client that declines it grows nothing
        /// (asked of CellLifeSpawnerBase's owner in the S3 hand-off).
        /// </summary>
        public static bool CanReplicate(Cell host, FloraConfigurationSO config)
        {
            if (!host || !config || !config.NetworkSynced) return false;
            if (!host.TryGetComponent(out FloraNetworkSync sync) || !sync.IsSpawned) return false;
            return sync.TryNameSpecies(config, out _, out _);
        }

        // A root further than this many units from the cell centre cannot be packed; warned once per cell.
        bool _warnedOutOfRange;

        void ServerRegister(FloraConfigurationSO config, Flora instance)
        {
            if (!IsSpawned || !IsServer || _slots == null || !cell) return;
            if (!TryNameSpecies(config, out var source, out int species)) return;

            Vector3 relative = instance.transform.position - cell.transform.position;
            if (!FloraSlotData.InRange(relative))
            {
                if (!_warnedOutOfRange)
                    CSDebug.LogWarning($"[FloraNetworkSync] {name}: a {config.name} rooted {relative.magnitude:F0}u " +
                                       $"from the cell centre is past the slot's ±{FloraSlotData.PositionRange:F0}u " +
                                       "range and stays local to the host.");
                _warnedOutOfRange = true;
                return;
            }

            var slot = FloraSlotData.Create(
                relative, instance.transform.rotation,
                instance.TryGetPlantUpOverride(out var up) ? (Vector3?)up : null,
                source, species,
                ResolvePaletteIndex(config, instance.VariantTuningForReplication),
                instance.domain, instance.Element, SlotState.Alive, instance.IsOffspring);

            // Reuse a spent slot so an hours-long session cannot grow the list — and therefore
            // the late-join payload — without bound.
            for (int i = 0; i < _slots.Count; i++)
            {
                if (_slots[i].State == SlotState.Alive) continue;
                _slots[i] = slot;
                _serverFlora[i] = instance;
                return;
            }

            _serverFlora[_slots.Count] = instance;
            _slots.Add(slot);
        }

        /// <summary>
        /// Marks a plant's slot spent so clients wither their copy. Called from the flora death
        /// path; a plant that was never registered (unreplicated species, offline) is a no-op.
        /// </summary>
        public static void ServerOnDied(Cell host, Flora instance)
        {
            if (!host || !instance) return;
            if (!host.TryGetComponent(out FloraNetworkSync sync)) return;
            sync.ServerUnregister(instance);
        }

        void ServerUnregister(Flora instance)
        {
            if (!IsSpawned || !IsServer || _slots == null) return;

            foreach (var pair in _serverFlora)
            {
                if (pair.Value != instance) continue;
                int i = pair.Key;
                _serverFlora.Remove(i);
                if (i < 0 || i >= _slots.Count) return;
                _slots[i] = _slots[i].WithState(SlotState.Withered);
                return;
            }
        }

        // ------------------------------------------------------------------
        //  Client: reconstruct
        // ------------------------------------------------------------------

        public override void OnNetworkSpawn()
        {
            if (_slots != null) _slots.OnListChanged += OnSlotsChanged;
            SubscribeToCellSeams();

            // Late join: OnListChanged does NOT fire for entries that existed before this client
            // subscribed, so read the standing population out of the list by hand. This is what
            // lets a joiner see the host's forest without the host's world being reset.
            if (!IsServer) SyncExistingSlots();
        }

        public override void OnNetworkDespawn()
        {
            if (_slots != null) _slots.OnListChanged -= OnSlotsChanged;
            UnsubscribeFromCellSeams();
        }

        void SyncExistingSlots()
        {
            if (_slots == null) return;
            for (int i = 0; i < _slots.Count; i++) ApplySlot(i, _slots[i]);
        }

        void OnSlotsChanged(NetworkListEvent<FloraSlotData> e)
        {
            if (IsServer) return;
            switch (e.Type)
            {
                case NetworkListEvent<FloraSlotData>.EventType.Add:
                case NetworkListEvent<FloraSlotData>.EventType.Insert:
                case NetworkListEvent<FloraSlotData>.EventType.Value:
                    ApplySlot(e.Index, e.Value);
                    break;
                case NetworkListEvent<FloraSlotData>.EventType.Clear:
                    _clientFlora.Clear();
                    break;
            }
        }

        void ApplySlot(int index, FloraSlotData slot)
        {
            // Mid-swap or before life starts, a slot would resolve against the config that is leaving (or
            // none) and plant into the world that is retiring. The whole list is replayed on
            // Cell.PopulationReady instead (S1, below).
            if (!cell || !cell.CanPlaceReplicatedLife) return;
            if (slot.State == SlotState.Alive)
            {
                if (_clientFlora.TryGetValue(index, out var live) && live) return; // already standing
                var planted = PlantFromSlot(slot);
                if (planted) _clientFlora[index] = planted;
                return;
            }

            // Spent slot: wither this peer's copy through the plant's own death path, so the
            // crystal drops and the spindles evaporate locally (continuity + mass conservation
            // hold per peer). The slot may then be REUSED for a different plant, so drop the
            // mapping either way.
            if (_clientFlora.TryGetValue(index, out var dying))
            {
                _clientFlora.Remove(index);
                if (dying) dying.KillReplicated();
            }
        }

        Flora PlantFromSlot(FloraSlotData slot)
        {
            if (!cell) return null;
            var config = ResolveConfig(slot.Source, slot.Species);
            if (!config || !config.FloraPrefab) return null;

            var paletteSibling = ResolvePaletteConfig(config, slot.PaletteIndex);
            var tuning = paletteSibling ? paletteSibling.Variant : config.Variant;
            var pick = new LifeformVariantPick<FloraVariantTuning>(slot.Element, tuning);

            Vector3 position = cell.transform.position + slot.CellRelativePosition;
            Quaternion rotation = slot.Rotation;
            Vector3? up = slot.TryGetUp(out var siteUp) ? (Vector3?)siteUp : null;
            bool offspring = slot.Offspring;

            // The ordinary planting path, with the planting facts pinned instead of rolled: the
            // DOMAIN (domainOverride), the POSE (spawnPosition, which Flora.Plant honours in place
            // of its own dispersal; spawnUp, the site's normal its growth axis reads; and the
            // attitude, both as the instantiate rotation and as the pin a family that turns itself
            // on Plant stands in), the ELEMENT (the inherit pick, which RollVariant returns
            // verbatim), and whether it was BORN (a daughter is paid from her colony, not minted).
            // Everything after that - the growth rule, the spatial reservations, the shape - is
            // this peer's own.
            return CellLifeSpawnerBase.SpawnFlora(
                cell, config.FloraPrefab, excludedDomain: null, config: config,
                spawnPosition: position, spawnUp: up, spawnRotation: rotation,
                inherit: pick, preInitialize: f => f.ApplyReplicatedPlanting(rotation, offspring),
                domainOverride: slot.Domain,
                fromReplication: true);
        }

        // ------------------------------------------------------------------
        //  Species resolution
        // ------------------------------------------------------------------

        SpawnProfileSO Profile => cell && cell.Config ? cell.Config.SpawnProfile : null;

        /// <summary>
        /// Names <paramref name="config"/> for the wire: by its index in the host cell's own profile when the
        /// profile lists it (every peer resolves the same cell config for a scene), else by the global species
        /// catalog. False when neither names it, and the planting stays local to the host.
        /// </summary>
        bool TryNameSpecies(FloraConfigurationSO config, out SpeciesSource source, out int index)
        {
            var profile = Profile;
            index = profile && profile.SupportedFloras != null ? profile.SupportedFloras.IndexOf(config) : -1;
            source = SpeciesSource.Profile;
            if (index >= 0 && index <= ushort.MaxValue) return true;

            source = SpeciesSource.Catalog;
            return TryCatalogIndex(config, out index) && index >= 0 && index <= ushort.MaxValue;
        }

        FloraConfigurationSO ResolveConfig(SpeciesSource source, int index)
        {
            if (source == SpeciesSource.Catalog) return CatalogConfigAt(index);
            var profile = Profile;
            if (!profile || profile.SupportedFloras == null) return null;
            return index >= 0 && index < profile.SupportedFloras.Count ? profile.SupportedFloras[index] : null;
        }

        // The global species catalog (S2's EcologySpeciesCatalog, Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md decision 2)
        // names the flora no profile lists: the Spawn Matrix toy's (through its lineage clone's alias), a vessel's
        // planting outside its cell's profile, a lava-lamp cell swapped to a config the scene does not author.
        EcologySpeciesCatalog Catalog
        {
            get
            {
                if (catalog) return catalog;
                var stream = FaunaPopulationSync.ForCell(cell);
                return stream ? stream.Catalog : null;
            }
        }

        bool TryCatalogIndex(FloraConfigurationSO config, out int index)
        {
            var c = Catalog;
            ushort i = c ? c.IndexOf(config) : EcologySpeciesCatalog.None;
            index = i == EcologySpeciesCatalog.None ? -1 : i;
            return index >= 0;
        }

        FloraConfigurationSO CatalogConfigAt(int index)
        {
            var c = Catalog;
            return c && index >= 0 && index < EcologySpeciesCatalog.None ? c.FloraAt((ushort)index) : null;
        }

        static int ResolvePaletteIndex(FloraConfigurationSO config, FloraVariantTuning tuning)
        {
            if (tuning == null || config == null) return -1;
            if (ReferenceEquals(tuning, config.Variant)) return -1;

            var palette = config.ElementPalette;
            if (palette == null) return -1;
            for (int i = 0; i < palette.Count && i <= sbyte.MaxValue; i++)
            {
                var sibling = palette[i];
                if (sibling && ReferenceEquals(sibling.Variant, tuning)) return i;
            }
            return -1;
        }

        static FloraConfigurationSO ResolvePaletteConfig(FloraConfigurationSO config, int paletteIndex)
        {
            if (!config || paletteIndex < 0) return null;
            var palette = config.ElementPalette;
            if (palette == null || paletteIndex >= palette.Count) return null;
            return palette[paletteIndex];
        }
    
        // ------------------------------------------------------------------
        //  The cell's config seams (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S1)
        // ------------------------------------------------------------------

        bool _seamsSubscribed;

        void SubscribeToCellSeams()
        {
            if (_seamsSubscribed || !cell) return;
            cell.ConfigChosen += OnCellConfigChosen;
            cell.PopulationReady += OnCellPopulationReady;
            _seamsSubscribed = true;
        }

        void UnsubscribeFromCellSeams()
        {
            if (!_seamsSubscribed) return;
            if (cell)
            {
                cell.ConfigChosen -= OnCellConfigChosen;
                cell.PopulationReady -= OnCellPopulationReady;
            }
            _seamsSubscribed = false;
        }

        /// <summary>
        /// Server: a swap retires the whole forest with the old world, and every slot's species index points
        /// into the OLD config's profile - so the book is emptied here, and the new world's plantings fill it
        /// again. Clients see the list's Clear and drop their mapping; their own copies retire with their own swap.
        /// </summary>
        void OnCellConfigChosen(CellConfigChange change)
        {
            if (!change.IsSwap || !IsServer || !IsSpawned || _slots == null) return;
            _serverFlora.Clear();
            _slots.Clear();
        }

        /// <summary>Client: the cell can hold life for the host's config - plant every standing slot (idempotent).</summary>
        void OnCellPopulationReady(Cell _)
        {
            if (IsServer || !IsSpawned) return;
            SyncExistingSlots();
        }
    }
}
