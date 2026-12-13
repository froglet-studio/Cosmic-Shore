using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>The size brackets of the fauna ladder's colonies (crystals a body): Big 3 to 10, Giant 20 to 30, Kaiju 50 to 100.</summary>
    public enum ShapeshifterColonyTier
    {
        Big = 1,
        Giant = 2,
        Kaiju = 3,
    }

    /// <summary>
    /// A SHAPESHIFTER COLONY: a giant made of shapeshifters (a dragon, a kraken, a leviathan), each member a fauna of
    /// its own with its own heart (<see cref="ShapeshifterMember"/>). This root is the population's anchor and is
    /// heartless, as the worm colony's is (Docs/ECOSYSTEM.md §23.3).
    ///
    /// <para><b>The body.</b> The library holds each colony's stations for every number of crystals it can have: where
    /// each member rides, which part it is, how big, and the wave that moves it. The colony is born as one of its
    /// tier's colonies at random, with a number of crystals in <see cref="bornWithCrystals"/>.</para>
    ///
    /// <para><b>The swim.</b> It circles its cell outside the membrane (<see cref="ShapeshifterOrbit"/>): the stations
    /// are bent along the circle, so a body longer than three cells wraps round the cell it belongs to. The circle is
    /// as tight as the body allows (its whole width stays outside the membrane's clearance, and its head never meets
    /// its tail).</para>
    ///
    /// <para><b>Dying down the ladder.</b> When a member dies the body has one crystal fewer and takes the layout for
    /// that count: the member whose station that layout no longer has changes into the dead member's part and swims to
    /// its place. Below its tier the colony becomes the smaller colony the ladder names (a dragon hurt below 30
    /// crystals is a kraken, then a siphonophore, then a whale), every member changing part as it goes. It dies when
    /// its last member does. Nothing is added: a colony only ever closes ranks.</para>
    ///
    /// <para>Colliders: a member's prisms are ordinary body prisms, so the platform's proximity collider LOD
    /// (<c>PrismColliderLodManager</c>) keeps only those near a vessel or a shot live; a kaiju of 1,500 prisms costs
    /// the cell the colliders within its LOD radius, not 1,500.</para>
    ///
    /// <para><b>Networked</b> (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): the anchor rides the fauna stream and its
    /// TOPOLOGY rides channel 17 (<see cref="KaijuTopologyState"/>): which colony it is, which member holds each
    /// station of the layout for its count, and its orbit. The host rolls the colony, bears it, decides every death
    /// and closes ranks; a puppet bears the members the host names, closes ranks the way the host did
    /// (<see cref="MoveSlot"/>, the same code) and follows the host's orbit. Members are not streamed on their own:
    /// each carries its own heart (gameplay), and a member's prism loss travels on the colony's stream id
    /// (<see cref="ColonyMemberPrism"/>).</para>
    /// </summary>
    public class ShapeshifterColony : Fauna
    {
        [Header("Shapeshifter colony")]
        [Tooltip("The library of forms and colonies.")]
        [SerializeField] ShapeshifterLibraryAsset shapes;

        [Tooltip("The member every station is filled with (its part is set at birth).")]
        [SerializeField] ShapeshifterMember memberPrefab;

        [Tooltip("Which bracket of the ladder it is born in. The colony is one of that bracket's, at random.")]
        [SerializeField] ShapeshifterColonyTier tier = ShapeshifterColonyTier.Kaiju;

        [Tooltip("How many crystals (members) it is born with: a number in this range at random, kept inside what the colony it is can hold.")]
        [SerializeField] Vector2Int bornWithCrystals = new(50, 100);

        [Tooltip("Members born a frame. A kaiju is a hundred members of about fifteen prisms: born over a second, never in one frame.")]
        [SerializeField, Min(1)] int membersBornAFrame = 2;

        [Header("The swim round the cell")]
        [Tooltip("How far outside the membrane the nearest edge of the body stays, as a multiple of the membrane's radius.")]
        [SerializeField, Min(0.1f)] float orbitClearance = 1.15f;

        [Tooltip("Its speed along the circle, in units a second.")]
        [SerializeField, Min(0f)] float swimSpeed = 90f;

        [Tooltip("How far the circle's axis leans from the cell's up, in degrees (a range, rolled at birth).")]
        [SerializeField] Vector2 orbitTiltDegrees = new(10f, 35f);

        [Tooltip("The membrane radius assumed when the cell has no membrane yet.")]
        [SerializeField, Min(1f)] float fallbackMembraneRadius = 1200f;

        [Tooltip("Seconds a member takes to swim to a new station when the body closes ranks.")]
        [SerializeField, Min(0.1f)] float closeRanksSeconds = 6f;

        [Tooltip("How fast the circle's radius follows a body that has shrunk, in units a second.")]
        [SerializeField, Min(0f)] float orbitRadiusRate = 40f;

        [Header("Networking")]
        [Tooltip("In a party, how often the host re-sends the orbit so a guest's colony never drifts from it (seconds). " +
                 "Every death and closing of ranks is sent at once; this only corrects the swim.")]
        [SerializeField, Min(1f)] float orbitResyncSeconds = 10f;

        // One row a live member.
        sealed class Slot
        {
            public ShapeshifterMember Member;
            public byte Id;                       // its member id on the wire: its birth order
            public int Record;                    // its station in the colony it is part of
            public Vector3 At, FromAt;            // where it is in the body's frame, and where it was when it was last moved
            public Quaternion Facing, FromFacing;
            public float Scale, FromScale;
            public float MovedAt = float.NegativeInfinity;
        }

        readonly List<Slot> _slots = new();
        ShapeshifterLibrary _lib;
        ShapeshifterOrbit _orbit;
        Element _element = Element.None;
        int _colony = -1;
        float _theta, _clock, _wantRadius;
        bool _born, _closeRanksOwed;

        // The topology on the stream (S4). The host: the layout count its members' stations come from, the orbit it
        // rolled, and what it last sent. A puppet: what it last took, and a correction it eases into its swim.
        float _tilt, _heading;
        int _layoutCount;
        ushort _epoch;
        bool _published, _hasTopology, _hasPendingTopology;
        float _nextOrbitPublish, _lastMovedAt, _thetaCorrection;
        byte _lastDeathStyle;
        readonly List<byte> _goneUnborn = new();
        KaijuTopologyState _pendingTopology;
        const float ThetaCorrectionSeconds = 1f;

        public override float CurrentSpeed => swimSpeed;

        /// <summary>Live members (one crystal each).</summary>
        public int Crystals => _slots.Count;

        /// <summary>The library's key of the colony it is now (for tools and tests; never shown to a player).</summary>
        public string ColonyKey => _lib != null && _colony >= 0 ? _lib.Colonies[_colony].Key : string.Empty;

        /// <summary>True once every member it was born with exists.</summary>
        public bool IsBorn => _born;

        // A colony is not prey: its members are.
        public override bool Predated(string predatorName, Transform devourTarget) => false;

        protected override void ProvisionHeart(Element element)
        {
            _element = element;
            for (int i = 0; i < _slots.Count; i++)
                if (_slots[i].Member) _slots[i].Member.ReprovisionHeart(element);
        }

        public override void Initialize(Cell cell)
        {
            base.Initialize(cell);
            _lib = shapes ? shapes.Library : null;
            if (_lib == null || !memberPrefab)
            {
                CSDebug.LogError($"{nameof(ShapeshifterColony)} on {name} is missing its library or member prefab.");
                return;
            }

            // A puppet rolls nothing: the host's topology names the colony, its members and its orbit (S4).
            if (!IsSimAuthority) return;

            _colony = RandomColony();
            if (_colony < 0)
            {
                CSDebug.LogError($"{nameof(ShapeshifterColony)} on {name}: the library has no colony of tier {tier}.");
                return;
            }
            var colony = _lib.Colonies[_colony];
            int lo = Mathf.Clamp(Mathf.Min(bornWithCrystals.x, bornWithCrystals.y), colony.Lo, colony.Hi);
            int hi = Mathf.Clamp(Mathf.Max(bornWithCrystals.x, bornWithCrystals.y), lo, colony.Hi);
            int crystals = Random.Range(lo, hi + 1);

            Vector3 centre = cell ? cell.transform.position : transform.position;
            transform.position = centre;
            _wantRadius = OrbitRadius(colony, crystals);
            _tilt = Random.Range(orbitTiltDegrees.x, orbitTiltDegrees.y) * Mathf.Deg2Rad;
            _heading = Random.Range(0f, Mathf.PI * 2f);
            _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, _wantRadius, _tilt, _heading);
            _theta = Random.Range(0f, Mathf.PI * 2f);
            _layoutCount = crystals;

            if (isActiveAndEnabled) StartCoroutine(Bear(colony.Layout(crystals), null));
        }

        int RandomColony()
        {
            int n = 0, pick = -1;
            for (int i = 0; i < _lib.Colonies.Length; i++)
            {
                if (_lib.Colonies[i].Tier != (int)tier) continue;
                n++;
                if (Random.Range(0, n) == 0) pick = i;
            }
            return pick;
        }

        float MembraneRadius
        {
            get
            {
                var host = HostCell;
                float r = host ? host.MembraneRadius : 0f;
                return r > 0f ? r : fallbackMembraneRadius;
            }
        }

        float OrbitRadius(ShapeshifterLibrary.Colony colony, int crystals)
        {
            ShapeshifterColonyPose.Extent(_lib, colony, crystals, out float length, out float halfWidth, out _);
            return ShapeshifterOrbit.RadiusFor(MembraneRadius, orbitClearance, halfWidth, length);
        }

        // The colony steers itself round its cell; it has no goal to chase.
        protected override void Start() { }

        /// <summary>Bear the members, head first. <paramref name="ids"/> null: the host's own birth (member i is id i);
        /// otherwise a puppet bears the member the host names at each station (none at <see cref="KaijuTopologyState.NoMember"/>).</summary>
        IEnumerator Bear(int[] layout, byte[] ids)
        {
            var colony = _lib.Colonies[_colony];
            for (int i = 0; i < layout.Length; i++)
            {
                byte id = ids != null ? ids[i] : (byte)Mathf.Min(i, KaijuTopologyState.NoMember - 1);
                if (id == KaijuTopologyState.NoMember) continue;
                // head first: the body grows back along its own length
                var station = colony.Records[layout[i]];
                var slot = new Slot { Id = id, Record = layout[i], Scale = station.S, FromScale = station.S };
                Pose(colony, slot, out Vector3 at, out Quaternion facing);
                var member = Instantiate(memberPrefab, at, facing);
                member.name = $"{colony.Name} {station.Id}";
                member.domain = domain;
                member.Colony = this;
                member.ColonyId = id;
                // a puppet colony's members are puppets too: the host decides what happens to each (S4)
                if (!IsSimAuthority) member.EnterPuppetMode();
                member.transform.localScale = Vector3.one * station.S;
                member.Configure(station.Form, _element);
                member.Initialize(HostCell);
                member.ApplyHeartSize();
                if (HostCell) HostCell.RegisterSpawnedObject(member.gameObject);
                FaunaNetworkSync.ServerSpawn(member);
                slot.Member = member;
                _slots.Add(slot);
                if ((i + 1) % membersBornAFrame == 0) yield return null;
            }
            _born = true;
            if (_closeRanksOwed) CloseRanks();
            if (_hasPendingTopology)
            {
                _hasPendingTopology = false;
                ApplyTopology(_pendingTopology);
            }
        }

        /// <summary>Where a slot's member is in the world now: its station under the colony's wave, bent along the circle.</summary>
        void Pose(ShapeshifterLibrary.Colony colony, Slot slot, out Vector3 at, out Quaternion facing)
        {
            ShapeshifterColonyPose.Posed(colony, in colony.Records[slot.Record], _clock,
                out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw);
            var p = new Vector3(px, py, pz);
            var q = new Quaternion(qx, qy, qz, qw);
            float scale = colony.Records[slot.Record].S;

            // a member that was moved to this station swims to it from where it was
            float moved = (Time.time - slot.MovedAt) / closeRanksSeconds;
            if (moved < 1f)
            {
                float e = moved <= 0f ? 0f : moved * moved * (3f - 2f * moved);
                p = Vector3.Lerp(slot.FromAt, p, e);
                q = Quaternion.Slerp(slot.FromFacing, q, e);
                scale = Mathf.Lerp(slot.FromScale, scale, e);
            }
            slot.At = p;
            slot.Facing = q;
            slot.Scale = scale;

            _orbit.Place(_theta, p.x, p.y, p.z, out float wx, out float wy, out float wz, out float fx, out float fy, out float fz, out float fw);
            at = new Vector3(wx, wy, wz);
            facing = new Quaternion(fx, fy, fz, fw) * q;
        }

        void Update()
        {
            if (_colony < 0) return;
            // a member destroyed outside its death path (teardown, a cell reset) leaves no hole in the list
            if (_slots.RemoveAll(s => !s.Member) > 0 && _slots.Count == 0 && _born && IsSimAuthority)
            {
                Die();
                return;
            }

            // the host's topology goes out once the stream holds the colony, and the orbit again every so often
            if (IsSimAuthority && Stream && (!_published || Time.unscaledTime >= _nextOrbitPublish)) PublishTopology();

            float dt = Time.deltaTime;
            _clock += dt;
            _orbit.Radius = Mathf.MoveTowards(_orbit.Radius, _wantRadius, orbitRadiusRate * dt);
            _theta += swimSpeed / Mathf.Max(1f, _orbit.Radius) * dt;
            if (_thetaCorrection != 0f)
            {
                // a puppet eases into the host's place on the circle rather than jumping to it
                float step = _thetaCorrection * Mathf.Min(1f, dt / ThetaCorrectionSeconds);
                _theta += step;
                _thetaCorrection = Mathf.Abs(_thetaCorrection - step) < 1e-5f ? 0f : _thetaCorrection - step;
            }

            var colony = _lib.Colonies[_colony];
            for (int i = 0; i < _slots.Count; i++)
            {
                var slot = _slots[i];
                Pose(colony, slot, out Vector3 at, out Quaternion facing);
                var tr = slot.Member.transform;
                tr.SetPositionAndRotation(at, facing);
                if (!Mathf.Approximately(tr.localScale.x, slot.Scale))
                {
                    // a member's size is its station's: uniform, and its heart keeps the one crystal size
                    tr.localScale = Vector3.one * slot.Scale;
                    slot.Member.ApplyHeartSize();
                }
                slot.Member.SyncBodyPrismsToIndex();
            }
        }

        /// <summary>A member died: the body has one crystal fewer and closes ranks round the hole.</summary>
        public void HandleMemberDeath(ShapeshifterMember member, string killerName = "")
        {
            int at = _slots.FindIndex(s => s.Member == member);
            if (at < 0) return;
            _lastDeathStyle = (byte)member.DeathStyleForReplication;
            _slots.RemoveAt(at);
            // A puppet: the host decided this death and closes ranks; its topology moves the rest (ApplyTopology).
            if (!IsSimAuthority) return;
            if (!_born)
            {
                _closeRanksOwed = true;     // still being born: close ranks once every member exists
                _goneUnborn.Add(member.ColonyId);
                PublishTopology();
                return;
            }
            if (_slots.Count == 0)
            {
                PublishTopology();          // every peer's last member dies before the colony does
                Die(killerName);
                return;
            }
            CloseRanks();
        }

        readonly List<int> _open = new();
        readonly List<Slot> _loose = new();

        /// <summary>
        /// Take the layout for the crystals the body has now. A member whose station the layout still has keeps it; the
        /// others take the stations left open, nearest first, change into those stations' parts and swim there. Below
        /// its bracket the colony is the next one down the ladder, and every member is placed anew.
        /// </summary>
        void CloseRanks()
        {
            CloseRanksHere();
            PublishTopology();
        }

        void CloseRanksHere()
        {
            _closeRanksOwed = false;
            _goneUnborn.Clear();
            int crystals = _slots.Count;
            int now = _lib.ColonyAt(_colony, crystals);
            if (now < 0) return;                            // the ladder's end: the last members keep their places
            var colony = _lib.Colonies[now];
            var layout = colony.Layout(crystals);
            bool same = now == _colony;

            _open.Clear();
            _loose.Clear();
            for (int i = 0; i < layout.Length; i++) _open.Add(layout[i]);
            for (int i = 0; i < _slots.Count; i++)
            {
                var slot = _slots[i];
                int kept = same ? _open.IndexOf(slot.Record) : -1;
                if (kept >= 0) _open.RemoveAt(kept);
                else _loose.Add(slot);
            }

            float t = Time.time;
            for (int i = 0; i < _loose.Count && _open.Count > 0; i++)
            {
                var slot = _loose[i];
                int best = 0;
                float bestSq = float.MaxValue;
                for (int k = 0; k < _open.Count; k++)
                {
                    var st = colony.Records[_open[k]];
                    float sq = (new Vector3(st.Px, st.Py, st.Pz) - slot.At).sqrMagnitude;
                    if (sq < bestSq) { bestSq = sq; best = k; }
                }
                MoveSlot(slot, _open[best], t, colony);
                _open.RemoveAt(best);
            }

            _colony = now;
            _layoutCount = crystals;
            _lastMovedAt = ShapeshifterNetClock.Now;
            _wantRadius = OrbitRadius(colony, crystals);
        }

        /// <summary>A member takes another station: it changes into that station's part and swims there from where it
        /// is, from <paramref name="movedAt"/>. The host's closing of ranks and a puppet's copy of it.</summary>
        void MoveSlot(Slot slot, int record, float movedAt, ShapeshifterLibrary.Colony colony)
        {
            slot.FromAt = slot.At;
            slot.FromFacing = slot.Facing;
            slot.FromScale = slot.Scale;
            slot.MovedAt = movedAt;
            slot.Record = record;
            slot.Member.BecomePart(colony.Records[record].Form);
        }

        // ═══════════════════════════════════════════════════════════════════════════════════════════════════════════
        //  The topology on the stream (ECOLOGY_SYNC_PLAN S4, channel 17)
        // ═══════════════════════════════════════════════════════════════════════════════════════════════════════════

        /// <summary>The host's topology now. Sends nothing when the colony is not streamed.</summary>
        void PublishTopology()
        {
            if (!IsSimAuthority || _colony < 0 || _lib == null) return;
            var layout = _lib.Colonies[_colony].Layout(_layoutCount);
            if (layout.Length > KaijuTopologyState.MostMembers) return;   // no library colony is this big (100 at most)
            var members = new byte[layout.Length];
            if (!_born)
            {
                // still being born: station i is member i, unless it already died
                for (int k = 0; k < members.Length; k++)
                    members[k] = _goneUnborn.Contains((byte)k) ? KaijuTopologyState.NoMember : (byte)Mathf.Min(k, KaijuTopologyState.NoMember - 1);
            }
            else
            {
                for (int k = 0; k < members.Length; k++) members[k] = KaijuTopologyState.NoMember;
                for (int i = 0; i < _slots.Count; i++)
                {
                    int k = System.Array.IndexOf(layout, _slots[i].Record);
                    if (k >= 0) members[k] = _slots[i].Id;
                }
            }

            var state = new KaijuTopologyState
            {
                Epoch = ++_epoch,
                Colony = (ushort)_colony,
                Tilt = _tilt,
                Heading = _heading,
                Theta = _theta,
                Radius = _orbit.Radius,
                Clock = _clock,
                Time = ShapeshifterNetClock.Now,
                MovedAt = _lastMovedAt,
                DeathStyle = _lastDeathStyle,
                Members = members,
            };
            var bytes = new byte[state.SizeOf];
            if (!state.TryWrite(bytes, out _)) return;
            if (PublishExtraState(FaunaExtraChannel.ColonyTopology, bytes))
            {
                _published = true;
                _nextOrbitPublish = Time.unscaledTime + orbitResyncSeconds;
            }
        }

        /// <summary>Taken onto a stream (again): the topology is published again on the next tick.</summary>
        protected internal override void OnStreamBound()
        {
            _published = false;
            base.OnStreamBound();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel != FaunaExtraChannel.ColonyTopology)
            {
                base.OnReplicatedExtraState(channel, payload);
                return;
            }
            if (_lib == null || !KaijuTopologyState.TryRead(payload, out var state)) return;
            if (_hasTopology && !ShapeshifterFormState.IsNewer(state.Epoch, _epoch)) return;
            if (state.Colony >= _lib.Colonies.Length) return;
            var colony = _lib.Colonies[state.Colony];
            var layout = colony.Layout(state.Members.Length);
            if (layout.Length != state.Members.Length) return;      // another library: nothing here can be placed
            _epoch = state.Epoch;

            if (!_hasTopology)
            {
                // the first word: the host's colony, its orbit and its members, born here as the host bore them
                _hasTopology = true;
                _colony = state.Colony;
                _layoutCount = state.Members.Length;
                _tilt = state.Tilt;
                _heading = state.Heading;
                float elapsed = ShapeshifterNetClock.Since(state.Time);
                Vector3 centre = HostCell ? HostCell.transform.position : transform.position;
                transform.position = centre;
                _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, state.Radius, _tilt, _heading);
                _theta = state.Theta + swimSpeed / Mathf.Max(1f, state.Radius) * elapsed;
                _clock = state.Clock + elapsed;
                int live = 0;
                for (int k = 0; k < state.Members.Length; k++)
                    if (state.Members[k] != KaijuTopologyState.NoMember) live++;
                _wantRadius = OrbitRadius(colony, Mathf.Max(1, live));
                if (isActiveAndEnabled) StartCoroutine(Bear(layout, state.Members));
                return;
            }
            if (!_born)
            {
                _pendingTopology = state;       // still bearing what the host named: apply once every member exists
                _hasPendingTopology = true;
                return;
            }
            ApplyTopology(state);
        }

        /// <summary>A puppet takes the host's topology: the members it no longer names die (the host's death, in its
        /// style), the rest take the stations it names (the host's closing of ranks), and the swim follows its orbit.</summary>
        void ApplyTopology(in KaijuTopologyState state)
        {
            var colony = _lib.Colonies[state.Colony];
            var layout = colony.Layout(state.Members.Length);
            if (layout.Length != state.Members.Length) return;

            for (int i = _slots.Count - 1; i >= 0; i--)
            {
                var slot = _slots[i];
                if (System.Array.IndexOf(state.Members, slot.Id) >= 0) continue;
                _slots.RemoveAt(i);
                if (slot.Member && !slot.Member.IsDead) slot.Member.ApplyReplicatedDeath((LifeformDeathStyle)state.DeathStyle);
            }

            float movedAt = Time.time - ShapeshifterNetClock.Since(state.MovedAt);
            for (int k = 0; k < layout.Length; k++)
            {
                byte id = state.Members[k];
                if (id == KaijuTopologyState.NoMember) continue;
                var slot = _slots.Find(s => s.Id == id);
                if (slot != null && slot.Member && slot.Record != layout[k]) MoveSlot(slot, layout[k], movedAt, colony);
            }

            _colony = state.Colony;
            _layoutCount = state.Members.Length;
            _wantRadius = OrbitRadius(colony, Mathf.Max(1, _slots.Count));

            // the swim: where the host is on the circle now, eased into; the wave clock and the radius are taken as sent
            float elapsed = ShapeshifterNetClock.Since(state.Time);
            float predicted = state.Theta + swimSpeed / Mathf.Max(1f, state.Radius) * elapsed;
            _thetaCorrection = Mathf.DeltaAngle(_theta * Mathf.Rad2Deg, predicted * Mathf.Rad2Deg) * Mathf.Deg2Rad;
            _clock = state.Clock + elapsed;
            _orbit.Radius = state.Radius;
        }

        // ── A member's prism, on the colony's stream id (ColonyMemberPrism) ─────────────────────────────────────

        /// <summary>The host lost a member's prism (its own shot, or a guest's report it applied): every guest drops it.</summary>
        internal void MemberPrismLost(ShapeshifterMember member, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(member.ColonyId, prism);
            if (stream && IsSimAuthority && packed >= 0) stream.ServerPrismLost(this, packed, killerName);
        }

        /// <summary>A guest shot a puppet member's prism: the host decides what the shot did.</summary>
        internal void ReportMemberPrismLoss(ShapeshifterMember member, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(member.ColonyId, prism);
            if (stream && !IsSimAuthority && packed >= 0) stream.ClientReportPrismLoss(StreamId, packed, killerName);
        }

        /// <summary>The index names a member and its prism (<see cref="ColonyMemberPrism"/>); the anchor has no prism.</summary>
        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            ColonyMemberPrism.Unpack(prismIndex, out int id, out int prism);
            var slot = _slots.Find(s => s.Id == id);
            if (slot != null && slot.Member) slot.Member.ApplyColonyPrismLoss(prism, killerName);
        }

        protected override void OnDestroy()
        {
            // A puppet's members cannot outlive it: nothing else would ever decide what becomes of them.
            if (!IsSimAuthority)
                for (int i = 0; i < _slots.Count; i++)
                    if (_slots[i].Member) Destroy(_slots[i].Member.gameObject);
            base.OnDestroy();
        }

        readonly Dictionary<long, float> _pace = new();
        float[] _skinA, _skinB, _genome;
        readonly float[] _centreA = new float[3], _centreB = new float[3];

        /// <summary>The least seconds the change from one part to another may take (the lab's pace rule: no vertex
        /// crosses more than 6% of the body in a thirtieth of a second). Measured once for each pair of parts.</summary>
        public float PartChangeSeconds(int from, int to)
        {
            long key = ((long)from << 32) | (uint)to;
            if (_pace.TryGetValue(key, out float seconds)) return seconds;
            var genome = shapes.Genome;
            _skinA ??= new float[_lib.VertexCount * 3];
            _skinB ??= new float[_lib.VertexCount * 3];
            _genome ??= new float[_lib.Dim];
            var a = _lib.Forms[from];
            var b = _lib.Forms[to];
            _centreA[0] = a.Cx; _centreA[1] = a.Cy; _centreA[2] = a.Cz;
            _centreB[0] = b.Cx; _centreB[1] = b.Cy; _centreB[2] = b.Cz;
            seconds = genome.PaceSeconds(_lib.Genomes, from * _lib.Dim, _lib.Genomes, to * _lib.Dim, _centreA, _centreB, a.Scale, b.Scale, _skinA, _skinB, _genome);
            _pace[key] = seconds;
            return seconds;
        }

        /// <summary>Every member has gone its own way (each through its own sealed death, dropping its own heart). Only
        /// the anchor is left: remove it. It has no crystal by design.</summary>
        protected override void OnDeath(string killerName = "")
        {
            StopAllCoroutines();
            Destroy(gameObject);
        }
    }
}
