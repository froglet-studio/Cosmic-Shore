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
    /// <para><b>A serpent swims along its own S.</b> A colony the library marks a serpent (the dragon, a wingless
    /// eastern dragon) has its S in its path, not its stations (<see cref="ShapeshifterSerpent"/>): the head swims a
    /// path fixed in space (the circle, a slow swell, the body's own S) and every member rides it at its distance
    /// behind the head, so the whole body passes where the head passed and the humps stay where they are while the
    /// body slides through them. When it loses crystals the head starts drawing the shorter body's S and the body swims
    /// on into it; a serpent that becomes a colony that is not one swims on into the plain circle.</para>
    ///
    /// <para><b>Dying down the ladder.</b> When a member dies the body has one crystal fewer and takes the layout for
    /// that count: the member whose station that layout no longer has changes into the dead member's part and swims to
    /// its place. Below its tier the colony becomes the smaller colony the ladder names (a dragon hurt below 30
    /// crystals is a kraken, then a siphonophore, then a whale), every member changing part as it goes. It dies when
    /// its last member does. Nothing is added: a colony only ever closes ranks. A member whose crystal was JOUSTED is the
    /// exception: the body carries its prisms at their station and is left standing whole once every crystal is taken
    /// (ShapeshifterColony.Remains.cs).</para>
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
    /// (<see cref="ColonyMemberPrism"/>). The host alone decides what a colony a swarm merged into does next: it takes
    /// in free shapeshifters, lets members go free, buds a daughter, and (a Kaiju) leaves its cell. A puppet reads all
    /// of that from the topology: a member id it does not hold yet is born at its station, a member the topology lists
    /// as having LEFT goes without a death (the host's free shapeshifter, or its daughter colony, arrives on the stream
    /// as its own creature), and the flags say whether the circle is inside the cell or widening out of it.</para>
    /// </summary>
    public partial class ShapeshifterColony : Fauna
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

        [Header("A rider's triggers (the Jewel Wasp)")]
        [Tooltip("Share of a trigger's seconds its ripple takes to run from the head to the tail: the members play it in turn, head first.")]
        [SerializeField, Range(0f, 1f)] float triggerRippleShare = 0.35f;

        [Tooltip("How many members strike at an attack: the head and the members nearest the target.")]
        [SerializeField, Min(1)] int attackStrikers = 6;

        [Header("A colony a swarm merged into (Garrett, 2026-12-13, items 5 and 12)")]
        [Tooltip("The widest circle a Big or Giant colony born inside its cell swims, as a share of the membrane's radius " +
                 "(it is born where its swarm met and circles the cell's centre through there).")]
        [SerializeField, Range(0.1f, 0.95f)] float insideShare = 0.8f;

        [Tooltip("Seconds a Kaiju born of a merge stays in sight before it starts to leave its cell (Garrett: \"kaiju " +
                 "leaving a cell is how a cell can deal with too many shifters\").")]
        [SerializeField, Min(0f)] float kaijuLingerSeconds = 20f;

        [Tooltip("Seconds a colony a swarm merged into takes to grow from the size its swarm was (the mimic's scale) to its own. A Kaiju's swarm mimics it at about a seventh of its length, so it grows the rest here instead of appearing at full size.")]
        [SerializeField, Min(0.1f)] float growSeconds = 10f;

        [Header("Growing into its size by eating (Garrett, 2026-12-19)")]
        [Tooltip("Seconds between a growing Big or Giant colony's bites. A colony a swarm merged into is born the size " +
                 "its swarm's mass pays for and grazes the cell's flora, one mouthful at a time, until it is its own size; " +
                 "then it stops eating.")]
        [SerializeField, Min(0.1f)] float biteSeconds = 1f;

        [Tooltip("How far from a member a growing colony reaches for a mouthful of flora, in units. The members take " +
                 "turns, so the whole body grazes as it swims.")]
        [SerializeField, Min(0f)] float biteReach = 60f;

        [Tooltip("How fast a leaving Kaiju's circle widens, in units a second.")]
        [SerializeField, Min(1f)] float leaveRadiusRate = 150f;

        [Tooltip("How far a leaving Kaiju swims before it has left, as a multiple of the membrane's radius. It takes " +
                 "every crystal it is made of with it: none drops in the cell.")]
        [SerializeField, Min(1.5f)] float leftAtMembranes = 5f;

        [Header("Growing (Garrett, 2026-12-13: forms grow toward Large, Giant and Kaiju)")]
        [Tooltip("Seconds between looks for a free shapeshifter whose crystal is the next its recipe asks for.")]
        [SerializeField, Min(0.5f)] float absorbSeconds = 4f;

        [Tooltip("How near (to the nearest member) a free shapeshifter must be to be taken in, in units.")]
        [SerializeField, Min(1f)] float absorbReach = 300f;

        [Tooltip("Seconds a colony that buds daughters (the Volvox) holds its full count before its wall breaks and it " +
                 "becomes two (Garrett, 2026-12-13: \"the real volvox should reproduce like a real volvox\").")]
        [SerializeField, Min(1f)] float ripenSeconds = 90f;

        [Header("Networking")]
        [Tooltip("In a party, how often the host re-sends the orbit so a guest's colony never drifts from it (seconds). " +
                 "Every death and closing of ranks is sent at once; this only corrects the swim.")]
        [SerializeField, Min(1f)] float orbitResyncSeconds = 10f;

        // One row a live member.
        sealed class Slot
        {
            public ShapeshifterMember Member;
            public byte Id;                       // its member id on the wire: its birth order, or the next free id when it joined later
            public int Record;                    // its station in the colony it is part of
            public Vector3 At, FromAt;            // where it is in the body's frame, and where it was when it was last moved
            public Quaternion Facing, FromFacing;
            public float Scale, FromScale;
            public float MovedAt = float.NegativeInfinity;
            public bool Owed, Strikes;           // a rider's trigger has yet to reach it; it is one of the attack's strikers
            public int Token = -1;                // its crystal: element x domain (ShapeshifterRecipes.Token), -1 with no table
            public bool Freed;                    // it went free when the body closed ranks
            public Vector3 FromWorld;             // a member that came from outside the body swims in from here (world)
            public Quaternion FromWorldFacing;
            public float JoinedAt = float.NegativeInfinity;
        }

        readonly List<Slot> _slots = new();
        ShapeshifterLibrary _lib;
        ShapeshifterOrbit _orbit;
        Element _element = Element.None;
        int _colony = -1;
        float _theta, _clock, _wantRadius;
        ShapeshifterSerpent _path;                 // a serpent's path, or null: then the stations are bent along the circle
        float _sigma, _ahead, _behind;
        bool _born, _closeRanksOwed;
        float _triggerAt = -1f, _triggerSeconds, _triggerHeadZ, _triggerSpan;   // a rider's trigger rippling down the body
        bool _triggerAttack;
        Vector3 _triggerTarget;

        // a colony a swarm merged into: which colony, how many crystals, where its swarm met; whether it lives inside the
        // cell, and (a Kaiju) when it starts to leave and whether it is leaving
        int _givenColony = -1, _givenCrystals;
        Vector3 _metAt;
        float _bornAt;
        // a merged colony grows from its swarm's size (a share of its own) toward the size its mass pays for, at most
        // (1 - _growFrom) / growSeconds a second; a Big or Giant pays for the rest by eating (Garrett, 2026-12-19)
        float _growFrom = 1f, _growTo = 1f, _shown = 1f;
        // the paid-for size the last topology carried; a rise of GrowToResend or more is sent at once (S4 sync)
        float _growToSent = 1f;
        const float GrowToResend = 0.02f;
        // what its swarm brought (world volume; negative: it owes nothing, as a Kaiju), what it has eaten since, and what
        // its body weighs at its own size (measured once every member is born)
        float _brought = -1f, _eaten, _fullVolume, _nextBite;
        int _biteMember;
        // every colony a swarm made, for the ecology's break (a colony that is not one of them never breaks this way)
        static readonly List<ShapeshifterColony> s_merged = new();
        bool _inside, _departing;
        float _leaveAt = float.PositiveInfinity;
        ShapeshifterRecipes _recipes;
        List<(ShapeshifterMember member, int token)> _adopted;    // a budded daughter's members, taken over at birth
        float _nextAbsorb, _ripeAt = float.PositiveInfinity;

        // its heart (Garrett, 2026-12-13): a Giant's is an omni crystal, a Kaiju's a little cell with its own omni crystal;
        // a Big colony's members' crystals are its hearts
        Transform _heart;
        Crystal _omni;
        int _heartTier;

        // The topology on the stream (S4). The host: the layout count its members' stations come from, the orbit it
        // rolled, and what it last sent. A puppet: what it last took, and a correction it eases into its swim.
        float _tilt, _heading;
        int _layoutCount;
        ushort _epoch;
        bool _published, _hasTopology, _hasPendingTopology;
        float _nextOrbitPublish, _lastMovedAt, _thetaCorrection;
        byte _lastDeathStyle, _nextMemberId;
        readonly List<byte> _goneUnborn = new();
        readonly List<byte> _left = new();      // the host: members that left the body alive since the last topology
        KaijuTopologyState _pendingTopology;
        const float ThetaCorrectionSeconds = 1f;

        public override float CurrentSpeed => swimSpeed;

        /// <summary>Live members (one crystal each).</summary>
        public int Crystals => _slots.Count;

        /// <summary>The library's key of the colony it is now (for tools and tests; never shown to a player).</summary>
        public string ColonyKey => _lib != null && _colony >= 0 ? _lib.Colonies[_colony].Key : string.Empty;

        /// <summary>True once every member it was born with exists.</summary>
        public bool IsBorn => _born;

        /// <summary>True for a colony born inside its cell (a swarm's merge into a Big or Giant colony).</summary>
        public bool IsInside => _inside;

        /// <summary>True once a Kaiju born of a merge has started to leave its cell.</summary>
        public bool IsLeaving => _departing;

        /// <summary>
        /// Before <see cref="Initialize"/>: be the colony a swarm merged into, <paramref name="colony"/> at
        /// <paramref name="crystals"/>, born where the swarm met. A Big or Giant colony then circles inside its cell
        /// through there; a Kaiju circles out of it and leaves. <paramref name="fromScale"/> is the size the swarm was,
        /// as a share of the colony's own (its mimic's scale): the body grows from there, so nothing pops.
        /// <paramref name="broughtVolume"/> is the world volume of the prisms its swarm brought (negative: none owed, it
        /// grows to its own size over growSeconds, as a Kaiju that leaves does). A Big or Giant colony grows only as far
        /// as that mass pays for, then eats the rest (Garrett, 2026-12-19: "new forms can grow into their size by eating").
        /// </summary>
        public void Prepare(int colony, int crystals, Vector3 metAt, float fromScale = 1f, float broughtVolume = -1f)
        {
            _givenColony = colony;
            _givenCrystals = crystals;
            _metAt = metAt;
            _growFrom = Mathf.Clamp(fromScale, 0.05f, 4f);
            _shown = _growFrom;
            _brought = broughtVolume;
            // until its members are born and weighed it holds the swarm's size
            _growTo = _brought >= 0f ? _growFrom : 1f;
        }

        /// <summary>The crystal (token) of each live member, added to <paramref name="counts"/>.</summary>
        public void CountTokens(int[] counts)
        {
            for (int i = 0; i < _slots.Count; i++)
                if (_slots[i].Token >= 0) counts[_slots[i].Token]++;
        }

        // A colony is not prey: its members are.
        public override bool Predated(string predatorName, Transform devourTarget) => false;

        protected override void ProvisionHeart(Element element)
        {
            _element = element;
            // with the recipe table every member is its own station's element (and domain): the lineage's roll does not reach it
            if (_recipes != null) return;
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

            _recipes = shapes.Recipes;

            // A puppet rolls nothing: the host's topology names the colony, its members and its orbit (S4).
            if (!IsSimAuthority) return;

            bool merged = _givenColony >= 0 && _givenColony < _lib.Colonies.Length;
            _colony = merged ? _givenColony : ColonyToBeBornAs();
            if (_colony < 0)
            {
                CSDebug.LogError($"{nameof(ShapeshifterColony)} on {name}: the library has no colony of tier {tier} named '{bornAs}'.");
                return;
            }
            var colony = _lib.Colonies[_colony];
            int crystals;
            if (merged) crystals = Mathf.Clamp(_givenCrystals, colony.Lo, colony.Hi);
            else
            {
                int lo = Mathf.Clamp(Mathf.Min(bornWithCrystals.x, bornWithCrystals.y), colony.Lo, colony.Hi);
                int hi = Mathf.Clamp(Mathf.Max(bornWithCrystals.x, bornWithCrystals.y), lo, colony.Hi);
                crystals = Random.Range(lo, hi + 1);
            }

            Vector3 centre = cell ? cell.transform.position : transform.position;
            if (merged)
            {
                // born where its swarm met, circling the cell's centre through there: a Big or Giant colony inside its
                // cell, a Kaiju on its way out of it
                bool kaiju = colony.Tier == (int)ShapeshifterColonyTier.Kaiju;
                _inside = !kaiju;
                // the circle through the meeting point, kept as a lean and a heading (what the topology carries, S4):
                // the same circle, the meeting point at _theta
                _orbit = ShapeshifterOrbit.Through(centre.x, centre.y, centre.z, _metAt.x, _metAt.y, _metAt.z)
                    .AsAround(out _tilt, out _heading, out _theta);
                _wantRadius = Mathf.Clamp(_orbit.Radius, InsideLeast(colony, crystals), Mathf.Max(InsideLeast(colony, crystals), insideShare * MembraneRadius));
                // it starts on the circle through where its swarm met (never a jump away from it), only as wide as the
                // body it is at the swarm's size needs, and widens with its growth (SwimTheCircle / SwimThePath)
                _orbit.Radius = Mathf.Max(_orbit.Radius, Mathf.Min(_wantRadius, InsideLeast(colony, crystals) * _growFrom));
                if (kaiju) _leaveAt = Time.time + kaijuLingerSeconds;
                transform.position = _metAt;        // the swarm implodes into it here
                _bornAt = Time.time;
                if (!kaiju) s_merged.Add(this);
            }
            else if (TakeSeat(centre)) transform.position = centre;
            else
            {
                transform.position = centre;
                _wantRadius = OrbitRadius(colony, crystals);
                _tilt = Random.Range(orbitTiltDegrees.x, orbitTiltDegrees.y) * Mathf.Deg2Rad;
                _heading = Random.Range(0f, Mathf.PI * 2f);
                _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, _wantRadius, _tilt, _heading);
                _theta = Random.Range(0f, Mathf.PI * 2f);
            }
            _layoutCount = crystals;
            if (colony.IsSerpent) BeginPath(colony, crystals);

            _nextAbsorb = Time.time + absorbSeconds * (1f + Random.value);
            if (_adopted != null) TakeOver(colony, crystals);
            else if (isActiveAndEnabled) StartCoroutine(Bear(colony.Layout(crystals), null));
        }

        /// <summary>A serpent's path from where the body is on its circle now: the host's birth, and a puppet's first
        /// topology (the path is a fixed function of the carrier length, so the same length is the same place).</summary>
        void BeginPath(ShapeshifterLibrary.Colony colony, int crystals)
        {
            _path = new ShapeshifterSerpent { Orbit = _orbit };
            _path.Set(colony.ShapeAt(crystals), colony.SwellWave, colony.SwellRise, colony.SwellOut);
            _sigma = _theta * _orbit.Radius;
            Reach(colony, crystals);
            _path.Trace(_sigma, _ahead, _behind);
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

        /// <summary>The least circle a body fits round without meeting its own tail.</summary>
        float InsideLeast(ShapeshifterLibrary.Colony colony, int crystals)
        {
            ShapeshifterColonyPose.Extent(_lib, colony, crystals, out float length, out _, out _);
            return length / (2f * Mathf.PI * ShapeshifterOrbit.MostOfCircle);
        }

        float OrbitRadius(ShapeshifterLibrary.Colony colony, int crystals)
        {
            if (_seat >= 0) return seatRadius;
            if (_inside) return Mathf.Clamp(_orbit.Radius, InsideLeast(colony, crystals), Mathf.Max(InsideLeast(colony, crystals), insideShare * MembraneRadius));
            ShapeshifterColonyPose.Extent(_lib, colony, crystals, out float length, out float halfWidth, out _);
            if (colony.IsSerpent) halfWidth += colony.ShapeAt(crystals).Ax;   // its S weaves toward the cell (the swell only sways out)
            return ShapeshifterOrbit.RadiusFor(MembraneRadius, orbitClearance, halfWidth, length);
        }

        /// <summary>How far a serpent's path must be walked ahead of its head and behind it for this layout.</summary>
        void Reach(ShapeshifterLibrary.Colony colony, int crystals)
        {
            ShapeshifterColonyPose.Extent(_lib, colony, crystals, out float length, out _, out _);
            float ahead = 0f;
            var layout = colony.Layout(crystals);
            for (int i = 0; i < layout.Length; i++)
            {
                ref readonly var s = ref colony.Records[layout[i]];
                ahead = Mathf.Max(ahead, s.Pz + _lib.Forms[s.Form].Scale * s.S);
            }
            // a member closing ranks may still be on its way from a longer body
            _ahead = Mathf.Max(_ahead, ahead + 50f);
            _behind = Mathf.Max(_behind, length + 50f);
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
                _slots.Add(BearMember(colony, layout[i], id));
                if ((i + 1) % membersBornAFrame == 0) yield return null;
            }
            _born = true;
            // the host's birth gave station i the id i: a member taken in later gets the next id after them
            if (ids == null) _nextMemberId = (byte)(layout.Length % (ColonyMemberPrism.MostMember + 1));
            if (_closeRanksOwed) CloseRanks();
            if (_hasPendingTopology)
            {
                _hasPendingTopology = false;
                ApplyTopology(_pendingTopology);
            }
        }

        /// <summary>A new member at a station of the colony it is, under the member id <paramref name="id"/>: its part,
        /// and (with the table) its station's crystal. On a puppet colony it is a puppet too (S4).</summary>
        Slot BearMember(ShapeshifterLibrary.Colony colony, int record, byte id)
        {
            var station = colony.Records[record];
            var slot = new Slot { Id = id, Record = record, Scale = station.S, FromScale = station.S };
            Pose(colony, slot, out Vector3 at, out Quaternion facing);
            var member = Instantiate(memberPrefab, at, facing);
            member.name = $"{colony.Name} {station.Id}";
            // every member is its station's crystal: its element and its domain (the recipe table); without the table,
            // the colony's own (one domain, one element)
            slot.Token = _recipes != null ? _recipes.TokenOfRecord(_colony, record) : -1;
            member.domain = slot.Token >= 0 ? WornDomain(slot.Token) : domain;
            member.Colony = this;
            member.ColonyId = id;
            // a puppet colony's members are puppets too: the host decides what happens to each (S4)
            if (!IsSimAuthority) member.EnterPuppetMode();
            member.transform.localScale = Vector3.one * slot.Scale;     // its station's size, at the colony's growth
            member.Configure(station.Form, slot.Token >= 0 ? (Element)ShapeshifterRecipes.ElementOf(slot.Token) : _element);
            member.Initialize(HostCell);
            member.ApplyHeartSize();
            if (HostCell) HostCell.RegisterSpawnedObject(member.gameObject);
            FaunaNetworkSync.ServerSpawn(member);
            slot.Member = member;
            return slot;
        }

        /// <summary>
        /// The host: the next member id no live member holds. Ids go round (0 to
        /// <see cref="ColonyMemberPrism.MostMember"/>), so an id a member that died or left held is not given again until
        /// every other id has been: a puppet never takes a new member for one it has yet to hear is gone.
        /// <see cref="KaijuTopologyState.NoMember"/> when every id is held (no library colony has 128 members).
        /// </summary>
        byte NextMemberId()
        {
            for (int tries = 0; tries <= ColonyMemberPrism.MostMember; tries++)
            {
                byte id = _nextMemberId;
                _nextMemberId = (byte)(_nextMemberId >= ColonyMemberPrism.MostMember ? 0 : _nextMemberId + 1);
                bool held = false;
                for (int i = 0; i < _slots.Count && !held; i++) held = _slots[i].Id == id;
                if (!held) return id;
            }
            return KaijuTopologyState.NoMember;
        }

        /// <summary>Where a slot's member is in the world now: its station under the colony's wave, bent along the circle.</summary>
        void Pose(ShapeshifterLibrary.Colony colony, Slot slot, out Vector3 at, out Quaternion facing)
        {
            ShapeshifterColonyPose.Posed(colony, in colony.Records[slot.Record], _clock,
                out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw);
            float grown = Grown;
            var p = new Vector3(px, py, pz) * grown;
            var q = new Quaternion(qx, qy, qz, qw);
            float scale = colony.Records[slot.Record].S * grown;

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

            float wx, wy, wz, fx, fy, fz, fw;
            if (_path != null) _path.Place(p.x, p.y, p.z, out wx, out wy, out wz, out fx, out fy, out fz, out fw);
            else _orbit.Place(_theta, p.x, p.y, p.z, out wx, out wy, out wz, out fx, out fy, out fz, out fw);
            at = new Vector3(wx, wy, wz);
            facing = new Quaternion(fx, fy, fz, fw) * q;

            // a member that came from outside the body (taken in, or a mother's cell a daughter took over) swims in
            float joined = (Time.time - slot.JoinedAt) / closeRanksSeconds;
            if (joined < 1f)
            {
                float e = joined <= 0f ? 0f : joined * joined * (3f - 2f * joined);
                at = Vector3.Lerp(slot.FromWorld, at, e);
                facing = Quaternion.Slerp(slot.FromWorldFacing, facing, e);
            }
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

            float dt = Time.deltaTime;
            _clock += dt;
            if (IsSimAuthority)
            {
                if (_born && !_departing && Time.time >= _leaveAt)
                {
                    // a Kaiju born of a merge leaves its cell: its circle widens until it is gone
                    _departing = true;
                    _wantRadius = leftAtMembranes * MembraneRadius;
                    PublishTopology();      // every guest's copy starts to leave with it
                }
                if (_departing && _orbit.Radius >= _wantRadius - 1f)
                {
                    Depart();
                    return;
                }
                // the host's topology goes out once the stream holds the colony, and the orbit again every so often
                if (Stream && (!_published || Time.unscaledTime >= _nextOrbitPublish)) PublishTopology();
            }

            if (_thetaCorrection != 0f)
            {
                // a puppet eases into the host's place on the circle (a serpent: along its path) rather than jumping to it
                float step = _thetaCorrection * Mathf.Min(1f, dt / ThetaCorrectionSeconds);
                if (_path != null) _sigma += step * _orbit.Radius;
                else _theta += step;
                _thetaCorrection = Mathf.Abs(_thetaCorrection - step) < 1e-5f ? 0f : _thetaCorrection - step;
            }
            float radiusRate = _departing ? leaveRadiusRate : orbitRadiusRate;
            if (Growing)
            {
                GrowIntoSize(dt);
                // the size its mass pays for rose (it ate): every guest's copy eases to the new size too
                if (IsSimAuthority && _born && Mathf.Abs(_growTo - _growToSent) >= GrowToResend) PublishTopology();
                // a merged colony growing from its swarm's size: its circle stays wide enough for the body it is now
                var grown = _lib.Colonies[_colony];
                // the body it is NOW, on every peer: the host's birth count would differ from a puppet's once the colony
                // takes in or loses a member while it grows, and the puppet's circle would then widen past the host's
                int count = _layoutCount;
                Widen(Mathf.Min(_wantRadius, InsideLeast(grown, Mathf.Clamp(count, grown.Lo, grown.Hi)) * Grown));
            }
            if (_path != null) SwimThePath(dt, radiusRate);
            else
            {
                _orbit.Radius = Mathf.MoveTowards(_orbit.Radius, _wantRadius, radiusRate * dt);
                _theta += swimSpeed / Mathf.Max(1f, _orbit.Radius) * dt;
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
            PoseCarried(colony);
            if (_triggerAt >= 0f) RippleTrigger();

            // (a puppet whose last member is gone waits for the host's word on the anchor: it grows no heart back)
            if (!_born || _departing || _slots.Count == 0) return;
            KeepHeart(colony);
            if (_recipes == null || !IsSimAuthority) return;
            if (Time.time >= _nextAbsorb)
            {
                _nextAbsorb = Time.time + absorbSeconds;
                TryAbsorb(colony);
            }
            // a colony that buds daughters ripens at its full count, then its wall breaks and it is two
            if (_recipes.BudsDaughters(_colony) && _slots.Count >= colony.Hi)
            {
                if (float.IsPositiveInfinity(_ripeAt)) _ripeAt = Time.time + ripenSeconds;
                else if (Time.time >= _ripeAt) Bud(colony);
            }
            else _ripeAt = float.PositiveInfinity;
        }

        // ------------------------------------------------------------------ a rider's triggers

        /// <summary>
        /// A rider's ATTACK (the Jewel Wasp's right trigger at a vessel): the head and the members nearest
        /// <paramref name="at"/> strike at it, each with its own body (<see cref="FaunaAttackDriver"/> on the member), in
        /// turn from the head back. A colony's root has no body of its own, so the base attack would play on nothing.
        /// Presentation only, and on the members' own bodies: the stations and the path are untouched (a serpent's S stays
        /// in its path, Garrett 2026-12-13).
        /// </summary>
        public override void PlayPossessionAttack(Vector3 at, float seconds)
        {
            if (!BeginTrigger(seconds)) return;
            _triggerAttack = true;
            _triggerTarget = at;
            // the head strikes, and the members nearest the target
            int head = 0;
            for (int i = 1; i < _slots.Count; i++)
                if (_slots[i].At.z > _slots[head].At.z) head = i;
            _slots[head].Strikes = true;
            int strikers = Mathf.Min(attackStrikers, _slots.Count);
            for (int n = 1; n < strikers; n++)
            {
                int best = -1;
                float bestSqr = float.PositiveInfinity;
                for (int i = 0; i < _slots.Count; i++)
                {
                    var slot = _slots[i];
                    if (slot.Strikes || !slot.Member) continue;
                    float sqr = (slot.Member.transform.position - at).sqrMagnitude;
                    if (sqr < bestSqr) { bestSqr = sqr; best = i; }
                }
                if (best < 0) break;
                _slots[best].Strikes = true;
            }
        }

        /// <summary>
        /// A rider's BOOST (the Jewel Wasp's burst): every member streamlines (<see cref="FaunaAttackDriver.PlayBoost"/>)
        /// in a ripple that runs from the head to the tail, so the surge travels down the body the way the body travels
        /// its path. Presentation only: the speed is the rider's, and the stations and the path are untouched.
        /// </summary>
        public override void PlayPossessionBoost(float seconds)
        {
            if (!BeginTrigger(seconds)) return;
            _triggerAttack = false;
        }

        bool BeginTrigger(float seconds)
        {
            if (_slots.Count == 0 || seconds <= 0f) return false;
            float headZ = float.NegativeInfinity, tailZ = float.PositiveInfinity;
            for (int i = 0; i < _slots.Count; i++)
            {
                var slot = _slots[i];
                slot.Owed = true;
                slot.Strikes = false;
                headZ = Mathf.Max(headZ, slot.At.z);
                tailZ = Mathf.Min(tailZ, slot.At.z);
            }
            _triggerAt = Time.time;
            _triggerSeconds = seconds;
            _triggerHeadZ = headZ;
            _triggerSpan = Mathf.Max(1f, headZ - tailZ);
            return true;
        }

        /// <summary>Each member plays the trigger when its ripple reaches it (its distance behind the head, as a share of
        /// the body's length, times <see cref="triggerRippleShare"/> of the trigger's seconds).</summary>
        void RippleTrigger()
        {
            float since = Time.time - _triggerAt, ripple = triggerRippleShare * _triggerSeconds;
            bool owed = false;
            for (int i = 0; i < _slots.Count; i++)
            {
                var slot = _slots[i];
                if (!slot.Owed) continue;
                float delay = ripple * Mathf.Clamp01((_triggerHeadZ - slot.At.z) / _triggerSpan);
                if (since < delay) { owed = true; continue; }
                slot.Owed = false;
                var member = slot.Member;
                if (!member) continue;
                float left = Mathf.Max(0.1f, _triggerSeconds - delay);
                if (!_triggerAttack) member.PlayPossessionBoost(left);
                else if (slot.Strikes) member.PlayPossessionAttack(_triggerTarget, left);
            }
            if (!owed) _triggerAt = -1f;
        }

        /// <summary>Make its circle at least <paramref name="radius"/> now (a serpent's path is rescaled with it).</summary>
        void Widen(float radius)
        {
            if (radius <= _orbit.Radius) return;
            if (_path != null)
            {
                float g = radius / _orbit.Radius;
                _sigma *= g;
                _path.Rescale(g);
            }
            _orbit.Radius = radius;
        }

        /// <summary>
        /// A serpent's head swims along its path at <see cref="swimSpeed"/> (path length, not circle length), and the path
        /// is walked so every member finds its place. The circle only ever widens (a body that lost crystals needs no
        /// more room, and a fixed circle keeps the path where it is in space); when it widens the head keeps its angle.
        /// </summary>
        void SwimThePath(float dt, float radiusRate)
        {
            if (_wantRadius > _orbit.Radius)
            {
                float r = Mathf.MoveTowards(_orbit.Radius, _wantRadius, radiusRate * dt), g = r / _orbit.Radius;
                _sigma *= g;
                _path.Rescale(g);
                _orbit.Radius = r;
            }
            _path.Orbit = _orbit;
            _sigma += swimSpeed * dt / Mathf.Max(0.1f, _path.PathPerCarrier(_sigma));
            _path.Trace(_sigma, _ahead, _behind);
            _path.Forget(_path.CarrierAt(_behind));
        }

        /// <summary>A member died: the body has one crystal fewer and closes ranks round the hole.</summary>
        public void HandleMemberDeath(ShapeshifterMember member, string killerName = "")
        {
            int at = _slots.FindIndex(s => s.Member == member);
            if (at < 0) return;
            _lastDeathStyle = (byte)member.DeathStyleForReplication;
            if (member.IsCarried && _born) _dead.Add(_slots[at]);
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
            if (member.IsCarried) PublishTopology();    // its crystal was taken: the body keeps its shape and carries it
            else CloseRanks();
        }

        readonly List<int> _open = new();
        readonly List<Slot> _loose = new();

        /// <summary>
        /// Take the layout for the crystals the body has now. With the recipe table (Garrett, 2026-12-13: "splits only
        /// form into what they can"), the body is the largest count of its own colony whose recipe its members still
        /// hold; below its bracket, the largest colony its members make (a split, largest first). Without the table, the
        /// count it has, and below its bracket the smaller colony the ladder names. A member whose station the layout
        /// still has keeps it; the others take the open stations of their own crystal, nearest first, change into those
        /// stations' parts and swim there; a member with no station left goes free as a shapeshifter of its crystal.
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
            LayDownTheDead();       // the body is about to take another shape: its dead stay where they are
            int crystals = _slots.Count;
            int now;
            if (_recipes != null)
            {
                System.Array.Clear(s_have, 0, s_have.Length);
                CountTokens(s_have);
                now = -1;
                var own = _lib.Colonies[_colony];
                for (int c = Mathf.Min(own.Hi, crystals); c >= own.HurtTo; c--)
                    if (_recipes.Holds(_colony, c, s_have)) { now = _colony; crystals = c; break; }
                if (now < 0 && !_recipes.Converge(s_have, out now, out crystals))
                {
                    // they make no colony at all: every member goes free
                    for (int i = _slots.Count - 1; i >= 0; i--) GoFree(_slots[i]);
                    _slots.Clear();
                    FreeColonyHeart();
                    StopAllCoroutines();
                    Destroy(gameObject);
                    return;
                }
            }
            else
            {
                now = _lib.ColonyAt(_colony, crystals);
                if (now < 0) return;                        // the ladder's end: the last members keep their places
            }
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
            for (int i = 0; i < _loose.Count; i++)
            {
                var slot = _loose[i];
                int best = -1;
                float bestSq = float.MaxValue;
                for (int k = 0; k < _open.Count; k++)
                {
                    // with the table a member takes only a station of its own crystal
                    if (_recipes != null && _recipes.TokenOfRecord(now, _open[k]) != slot.Token) continue;
                    var st = colony.Records[_open[k]];
                    float sq = (new Vector3(st.Px, st.Py, st.Pz) - slot.At).sqrMagnitude;
                    if (sq < bestSq) { bestSq = sq; best = k; }
                }
                if (best < 0)
                {
                    if (_recipes != null) GoFree(slot);
                    continue;
                }
                MoveSlot(slot, _open[best], t, colony);
                _open.RemoveAt(best);
            }
            if (_recipes != null) _slots.RemoveAll(sl => sl.Freed);

            _colony = now;
            _layoutCount = crystals;
            _lastMovedAt = ShapeshifterNetClock.Now;
            _wantRadius = OrbitRadius(colony, crystals);
            RetargetPath(colony, crystals);
        }

        /// <summary>A serpent's body changed (the host closed ranks; a puppet took the host's new layout): the head
        /// starts drawing the shorter body's S (or the plain circle, for a colony that is not a serpent) and the body
        /// swims on into it: nothing behind the head moves.</summary>
        void RetargetPath(ShapeshifterLibrary.Colony colony, int crystals)
        {
            if (_path == null) return;
            var shape = colony.IsSerpent ? colony.ShapeAt(crystals) : default;
            _path.Retarget(shape, colony.IsSerpent ? colony.SwellRise : 0f, colony.IsSerpent ? colony.SwellOut : 0f, _sigma);
            Reach(colony, crystals);
        }

        static readonly int[] s_have = new int[ShapeshifterRecipes.Tokens];
        readonly List<HealthPrism> _given = new();

        /// <summary>
        /// A member the body has no station for goes free: a free shapeshifter of its crystal (its element's config,
        /// its domain) is born where it is, from its prisms, and its heart passes into it. When the cell has no room for
        /// one more (or the configs are missing) the member dies its own way instead, freeing its heart.
        /// </summary>
        void GoFree(Slot slot)
        {
            slot.Freed = true;
            var member = slot.Member;
            if (!member || member.IsDead) return;
            var host = HostCell;
            var config = slot.Token >= 0 ? shapes.FreeConfig((Element)ShapeshifterRecipes.ElementOf(slot.Token)) : null;
            if (host && config && config.FaunaPrefab is ShapeshifterFauna prefab && !host.IsFaunaAtCap(config))
            {
                _given.Clear();
                // a colony still growing into its size goes free with the share of its prisms its mass has paid for:
                // the prisms it still owed go with the member, so a break makes no prism from nothing
                int most = Mathf.Max(1, Mathf.CeilToInt(member.PrismCount * PaidShare));
                if (member.GiveUpPrisms(host.transform, _given, most) > 0)
                {
                    var tr = member.transform;
                    ShapeshifterFauna.BornFrom(prefab, config, host, tr.position, tr.rotation,
                        WornDomain(slot.Token), new List<HealthPrism>(_given), host.transform.position);
                    member.Depart();
                    _left.Add(slot.Id);     // every guest's copy goes the same way: no death, no crystal (the topology's Left)
                    return;
                }
            }
            // it dies its own way, so on a guest it dies too (the topology no longer names it and does not list it as left)
            member.Disband();
        }

        /// <summary>A Kaiju born of a merge has left its cell: every member goes with it, each with its heart (none drops
        /// in the cell), and so does the anchor.</summary>
        void Depart()
        {
            for (int i = 0; i < _slots.Count; i++)
                if (_slots[i].Member) _slots[i].Member.Depart();
            _slots.Clear();
            TakeTheDeadAlong();
            StopAllCoroutines();
            Destroy(gameObject);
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
            if (!Stream) { _left.Clear(); return; }                        // not streamed: no puppet holds a member to let go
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

            // who left alive since the last word (went free, a daughter's): told once, to the puppets that hold them. A
            // colony that is not streamed has no puppet to tell, and a late joiner bears only the members named.
            var left = _left.Count > 0 && _left.Count + members.Length <= KaijuTopologyState.MostMembers ? _left.ToArray() : System.Array.Empty<byte>();
            _left.Clear();

            var state = new KaijuTopologyState
            {
                Epoch = ++_epoch,
                Colony = (ushort)_colony,
                Tilt = _tilt,
                Heading = _heading,
                // a serpent's place is its head's carrier length along its path (it does not wrap); the others' their angle
                Theta = _path != null ? _sigma / Mathf.Max(1f, _orbit.Radius) : _theta,
                Radius = _orbit.Radius,
                Clock = _clock,
                Time = ShapeshifterNetClock.Now,
                MovedAt = _lastMovedAt,
                DeathStyle = _lastDeathStyle,
                Flags = (byte)((_inside ? KaijuTopologyState.FlagInside : 0) | (_departing ? KaijuTopologyState.FlagDeparting : 0) |
                               (_path != null ? KaijuTopologyState.FlagPath : 0)),
                WantRadius = _wantRadius,
                Members = members,
                Left = left,
                // a merged colony growing into its size: the size it shows now, the size its mass has paid for, and the
                // share it was born at (its easing rate); all 1 once it is its own size
                GrowShown = _shown,
                GrowTo = _growTo,
                GrowFrom = _growFrom,
            };
            _growToSent = _growTo;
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
                _inside = state.Inside;
                _departing = state.Departing;
                float elapsed = ShapeshifterNetClock.Since(state.Time);
                Vector3 centre = HostCell ? HostCell.transform.position : transform.position;
                transform.position = centre;
                _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, Mathf.Max(1f, state.Radius), _tilt, _heading);
                _theta = state.Theta + swimSpeed / Mathf.Max(1f, state.Radius) * elapsed;
                _clock = state.Clock + elapsed;
                _wantRadius = state.WantRadius;
                TakeGrowth(state);
                // a colony born a serpent swims its path from the host's place on it (BeginPath reads _theta as the head's
                // carrier angle); one that has since become a colony that is not a serpent swims the plain circle, as
                // the host's path does by then
                if (state.SwimsPath && colony.IsSerpent) BeginPath(colony, _layoutCount);
                if (isActiveAndEnabled) StartCoroutine(Bear(layout, state.Members));
                return;
            }
            if (!_born)
            {
                // still bearing what the host named: the newest is applied once every member exists, with everyone who
                // left meanwhile (a topology lists its leavers once)
                if (_hasPendingTopology && _pendingTopology.Left is { Length: > 0 } earlier)
                {
                    var all = new byte[earlier.Length + state.Left.Length];
                    earlier.CopyTo(all, 0);
                    state.Left.CopyTo(all, earlier.Length);
                    state.Left = all;
                }
                _pendingTopology = state;
                _hasPendingTopology = true;
                return;
            }
            ApplyTopology(state);
        }

        /// <summary>
        /// A puppet takes the host's topology. The members it no longer names are gone: one it lists as having LEFT goes
        /// without a death (it went free, or a daughter took it: the host's new creature arrives on the stream as
        /// itself), any other dies the host's death, in its style. A member id this puppet does not hold is one the
        /// host took in: it is born at its station. The rest take the stations it names (the host's closing of ranks),
        /// and the swim follows its orbit.
        /// </summary>
        void ApplyTopology(in KaijuTopologyState state)
        {
            var colony = _lib.Colonies[state.Colony];
            var layout = colony.Layout(state.Members.Length);
            if (layout.Length != state.Members.Length) return;

            for (int i = _slots.Count - 1; i >= 0; i--)
            {
                var slot = _slots[i];
                if (System.Array.IndexOf(state.Members, slot.Id) >= 0) continue;
                if (slot.Member && !slot.Member.IsDead)
                {
                    if (state.Left != null && System.Array.IndexOf(state.Left, slot.Id) >= 0) slot.Member.Depart();
                    else slot.Member.ApplyReplicatedDeath((LifeformDeathStyle)state.DeathStyle);   // HandleMemberDeath takes its slot
                }
                _slots.Remove(slot);
            }

            bool reshaped = state.Colony != _colony || state.Members.Length != _layoutCount;
            // the host's body took another shape, or nobody lives in it: it laid its dead down
            if (reshaped || System.Array.TrueForAll(state.Members, id => id == KaijuTopologyState.NoMember)) LayDownTheDead();
            // before a member is born or moved: its crystal is its station's in THIS colony (BearMember reads _colony)
            _colony = state.Colony;
            _layoutCount = state.Members.Length;

            float movedAt = Time.time - ShapeshifterNetClock.Since(state.MovedAt);
            int live = 0;
            for (int k = 0; k < layout.Length; k++)
            {
                byte id = state.Members[k];
                if (id == KaijuTopologyState.NoMember) continue;
                live++;
                var slot = _slots.Find(s => s.Id == id);
                if (slot == null) _slots.Add(BearMember(colony, layout[k], id));     // the host took a free shapeshifter in
                else if (slot.Member && slot.Record != layout[k]) MoveSlot(slot, layout[k], movedAt, colony);
            }
            // the host's colony came apart (every member went free) or its last member died: its heart is freed here too
            if (live == 0) FreeColonyHeart();

            _inside = state.Inside;
            _departing = state.Departing;
            _wantRadius = state.WantRadius;
            TakeGrowth(state);
            if (reshaped) RetargetPath(colony, _layoutCount);

            // the swim: where the host is on the circle now, eased into; the wave clock and the radius are taken as sent
            float elapsed = ShapeshifterNetClock.Since(state.Time);
            float radius = Mathf.Max(1f, state.Radius);
            float predicted = state.Theta + swimSpeed / radius * elapsed;
            if (_path != null)
            {
                // a serpent's path is not a closed circle: its place is the carrier length itself, and the path keeps
                // its angles when the circle's radius changes (as SwimThePath widens it)
                if (!Mathf.Approximately(radius, _orbit.Radius))
                {
                    float g = radius / Mathf.Max(1f, _orbit.Radius);
                    _sigma *= g;
                    _path.Rescale(g);
                    _orbit.Radius = radius;
                    _path.Orbit = _orbit;
                }
                _thetaCorrection = predicted - _sigma / radius;
            }
            else
            {
                _orbit.Radius = radius;
                _thetaCorrection = Mathf.DeltaAngle(_theta * Mathf.Rad2Deg, predicted * Mathf.Rad2Deg) * Mathf.Deg2Rad;
            }
            _clock = state.Clock + elapsed;
        }

        /// <summary>
        /// A puppet takes the host's growth into its size (ShapeshifterColony.Growth): the size the host shows, moved on
        /// by the time since it was sent at the host's own rate, and the size its mass has paid for. GrowIntoSize then
        /// eases it there as the host's does; a puppet never weighs or grazes (it holds no <c>_brought</c>), so its target
        /// is the host's alone. Without it a guest drew the colony full size at once while the host's was a fraction of
        /// it, with every member, and every prism a vessel can hit, elsewhere.
        /// </summary>
        void TakeGrowth(in KaijuTopologyState state)
        {
            if (state.Grown)
            {
                _shown = _growTo = _growFrom = 1f;
                return;
            }
            _growFrom = Mathf.Clamp(state.GrowFrom > 0f ? state.GrowFrom : state.GrowShown, ShapeshifterGrowth.MinSize, 4f);
            _growTo = Mathf.Clamp(state.GrowTo > 0f ? state.GrowTo : 1f, ShapeshifterGrowth.MinSize, 4f);
            // moved on by the time since it was sent, by the host's own step (ShapeshifterGrowth, the same arithmetic)
            _shown = ShapeshifterGrowth.Step(Mathf.Clamp(state.GrowShown, ShapeshifterGrowth.MinSize, 4f), _growTo, _growFrom,
                                             growSeconds, ShapeshifterNetClock.Since(state.Time));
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
            var slot = _slots.Find(s => s.Id == id) ?? _dead.Find(s => s.Id == id);
            if (slot != null && slot.Member) slot.Member.ApplyColonyPrismLoss(prism, killerName);
        }

        protected override void OnDestroy()
        {
            // A puppet's members cannot outlive it: nothing else would ever decide what becomes of them.
            if (!IsSimAuthority)
            {
                for (int i = 0; i < _slots.Count; i++)
                    if (_slots[i].Member) Destroy(_slots[i].Member.gameObject);
                TakeTheDeadAlong();
            }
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

        /// <summary>Every member has gone its own way (each through its own sealed death, dropping its own heart). The
        /// body it carries (every crystal jousted out) is left standing, and the anchor, which has no crystal by design,
        /// is removed.</summary>
        protected override void OnDeath(string killerName = "")
        {
            LayDownTheDead();
            FreeColonyHeart();
            StopAllCoroutines();
            Destroy(gameObject);
        }

        /// <summary>How many colonies a swarm made are alive in <paramref name="cell"/>, inside its membrane.</summary>
        public static int MergedIn(Cell cell)
        {
            int n = 0;
            for (int i = s_merged.Count - 1; i >= 0; i--)
            {
                var c = s_merged[i];
                if (!c) { s_merged.RemoveAt(i); continue; }
                if (c.HostCell == cell && !c._departing) n++;
            }
            return n;
        }

        /// <summary>The oldest colony a swarm made in <paramref name="cell"/> that has lived <paramref name="seconds"/>, or null.</summary>
        public static ShapeshifterColony OldestMergedIn(Cell cell, float seconds)
        {
            ShapeshifterColony best = null;
            for (int i = s_merged.Count - 1; i >= 0; i--)
            {
                var c = s_merged[i];
                if (!c) { s_merged.RemoveAt(i); continue; }
                if (c.HostCell != cell || c._departing || !c._born || Time.time - c._bornAt < seconds) continue;
                if (!best || c._bornAt < best._bornAt) best = c;
            }
            return best;
        }

        /// <summary>
        /// The cell's ecology asks for more mouths (ShapeshifterEcology): the colony breaks apart. Every member goes free
        /// as a shapeshifter of its crystal, from its own prisms, its heart passing into it (or, with no room in the cell,
        /// dies its own way and frees its heart); a Giant's omni heart is freed into the cell. Nothing pops: the members
        /// keep their bodies and swim off from where they are. False when it is not a colony a swarm made, or is busy
        /// being born or leaving.
        /// </summary>
        public bool BreakApart()
        {
            if (!_born || _departing || !s_merged.Contains(this)) return false;
            LayDownTheDead();
            for (int i = _slots.Count - 1; i >= 0; i--) GoFree(_slots[i]);
            _slots.Clear();
            // every guest's copy lets its freed members go (the topology's Left) before the colony is gone (S4), as the
            // last member's death does
            PublishTopology();
            s_merged.Remove(this);
            FreeColonyHeart();
            StopAllCoroutines();
            Destroy(gameObject);
            return true;
        }

        // ── The heart of a Giant and a Kaiju (Garrett, 2026-12-13) ──────────────────────────────────────────────────
        // "Giant fauna should have an omni crystal as their heart, where a small fauna would have a crystal. the ark is
        // mimicking giant fauna. kaiju should have a little cell with its own omnicrystal in place of their heartcrystal."
        // "it should be inactive (blue) and activate upon death consistent with other fauna". It is a living heart (blue)
        // that rides sealed at the core like the Ark's (no collider: it cannot be taken out of a living body); when the
        // colony dies, or falls out of its tier, it activates into the cell as a collectible omni crystal and the little
        // cell's membrane goes. A Kaiju that leaves its cell takes its little cell with it.

        void KeepHeart(ShapeshifterLibrary.Colony colony)
        {
            int want = colony.Tier >= (int)ShapeshifterColonyTier.Giant ? colony.Tier : 0;
            if (want != _heartTier)
            {
                FreeColonyHeart();
                if (want != 0) GrowHeart(want == (int)ShapeshifterColonyTier.Kaiju);
                _heartTier = want;
            }
            if (!_heart || _slots.Count == 0) return;
            // at the body's middle: its centre when that is inside the body, else its middle member (a long body)
            var c = Vector3.zero;
            for (int i = 0; i < _slots.Count; i++) c += _slots[i].Member.transform.position;
            for (int i = 0; i < _dead.Count; i++) c += _dead[i].Member.transform.position;     // the whole body, dead stations too
            c /= _slots.Count + _dead.Count;
            float nearestSq = float.MaxValue;
            for (int i = 0; i < _slots.Count; i++) nearestSq = Mathf.Min(nearestSq, (_slots[i].Member.transform.position - c).sqrMagnitude);
            float within = 2f * shapes.SeedCellRadius + 100f;
            _heart.position = nearestSq <= within * within ? c : _slots[_slots.Count / 2].Member.transform.position;
        }

        void GrowHeart(bool cell)
        {
            var omni = shapes.OmniCrystal;
            if (!omni) return;
            _heart = new GameObject(cell ? "Kaiju heart cell" : "Giant omni heart").transform;
            _heart.SetParent(transform, false);
            if (cell)
            {
                float r = shapes.SeedCellRadius;
                if (shapes.SeedMembrane) Instantiate(shapes.SeedMembrane, _heart).transform.localScale = Vector3.one * r;
                if (shapes.SeedNucleus) Instantiate(shapes.SeedNucleus, _heart).transform.localScale = Vector3.one * (0.3f * r);
            }
            _omni = Instantiate(omni, _heart);
            _omni.transform.localPosition = Vector3.zero;
            _omni.gameObject.SetActive(true);
            // a living heart, as every fauna's is: inactive (blue) until the body dies (Garrett, 2026-12-13); sealed at
            // the core (no collider), as the Ark's is
            _omni.SetEmbeddedIn(this);
            if (_omni.TryGetComponent<SphereCollider>(out var col)) col.enabled = false;
        }

        /// <summary>Free the omni crystal into the cell as a collectible and let the little cell's membrane go.</summary>
        void FreeColonyHeart()
        {
            _heartTier = 0;
            if (!_heart) return;
            var host = HostCell;
            if (_omni && host && gameObject.scene.isLoaded)
            {
                _omni.transform.SetParent(host.transform, true);
                _omni.ActivateCrystal();
            }
            _omni = null;
            Destroy(_heart.gameObject);
            _heart = null;
        }

        // ── Growing: a colony takes in the free shapeshifter its recipe asks for next ───────────────────────────────
        // A colony at c crystals whose recipe at c + 1 asks one more crystal of a token takes in a free shapeshifter
        // whose heart is that token: its heart passes into the new member, its prisms implode into it, and the body
        // closes ranks at c + 1. This is how forms grow toward Large, Giant and Kaiju once their swarm has merged.

        void TryAbsorb(ShapeshifterLibrary.Colony colony)
        {
            if (wearsItsTeam) return;        // a free shapeshifter of its recipe wears another team's colour than its seat's
            if (_dead.Count > 0) return;     // its dead hold their stations: it cannot take another shape and keep them
            int c = _slots.Count;
            if (c >= colony.Hi || !_recipes.Has(_colony, c) || !_recipes.Has(_colony, c + 1)) return;
            var now = _recipes.Recipe(_colony, c);
            var next = _recipes.Recipe(_colony, c + 1);
            int token = -1;
            for (int t = 0; t < ShapeshifterRecipes.Tokens && token < 0; t++)
                if (next[t] > now[t]) token = t;
            if (token < 0) return;
            ShapeshifterFauna free = null;
            float bestSq = absorbReach * absorbReach;
            for (int i = 0; i < _slots.Count; i++)
            {
                var near = ShapeshifterFauna.NearestFree(_slots[i].Member.transform.position, token, HostCell, out float sq);
                if (near && sq < bestSq) { bestSq = sq; free = near; }
            }
            if (!free) return;

            // the station it takes: the one of its crystal that the body at c + 1 has and this body's members do not hold
            int record = -1;
            var layout = colony.Layout(c + 1);
            for (int i = 0; i < layout.Length && record < 0; i++)
            {
                if (_recipes.TokenOfRecord(_colony, layout[i]) != token) continue;
                int id = colony.Records[layout[i]].Id;
                bool held = false;
                for (int k = 0; k < _slots.Count && !held; k++) held = colony.Records[_slots[k].Record].Id == id;
                if (!held) record = layout[i];
            }
            if (record < 0) return;

            byte memberId = NextMemberId();
            if (memberId == KaijuTopologyState.NoMember) return;

            var from = free.transform;
            var slot = BearMember(colony, record, memberId);
            slot.FromWorld = from.position;
            slot.FromWorldFacing = from.rotation;
            slot.JoinedAt = Time.time;
            _slots.Add(slot);
            // its heart is the new member's (3B: it passes in, none drops); its body implodes into the new member
            free.PassInto(slot.Member.name, slot.Member.transform);
            CloseRanks();
        }

        // ── Budding: a Volvox reproduces like a real Volvox ────────────────────────────────────────────────────────
        // A real Volvox carries juvenile spheres inside her that are freed when her wall breaks down. Here a colony the
        // recipe table marks as budding (the Volvox) holds its full count for ripenSeconds, then its wall breaks: its
        // crystals become two colonies of its kind, each the largest its share of crystals holds (the members on the
        // side of its second daughter go with her), and any crystal neither has room for goes free. No crystal is made.

        void Bud(ShapeshifterLibrary.Colony colony)
        {
            _ripeAt = float.PositiveInfinity;
            var config = shapes.ColonyConfig;
            var host = HostCell;
            if (!host || !config || config.FaunaPrefab is not ShapeshifterColony prefab) return;
            System.Array.Clear(s_have, 0, s_have.Length);
            CountTokens(s_have);
            int n = _slots.Count, first = -1, second = -1;
            for (int c = n - colony.Lo; c >= colony.Lo && first < 0; c--)
                if (_recipes.Holds(_colony, c, s_have)) first = c;
            if (first < 0) return;
            var share = _recipes.Recipe(_colony, first);
            for (int t = 0; t < s_have.Length; t++) s_have[t] -= share[t];
            for (int c = n - first; c >= colony.Lo && second < 0; c--)
                if (_recipes.Holds(_colony, c, s_have)) second = c;
            if (second < 0) return;

            // her members: the crystals her recipe asks for, from the side of the body she buds from (its -y half first)
            var need = (int[])_recipes.Recipe(_colony, second).Clone();
            _loose.Clear();
            _loose.AddRange(_slots);
            _loose.Sort((a, b) => a.At.y.CompareTo(b.At.y));
            var hers = new List<(ShapeshifterMember, int)>();
            var meet = Vector3.zero;
            for (int i = 0; i < _loose.Count; i++)
            {
                var slot = _loose[i];
                if (slot.Token < 0 || need[slot.Token] <= 0) continue;
                need[slot.Token]--;
                hers.Add((slot.Member, slot.Token));
                meet += slot.Member.transform.position;
                _slots.Remove(slot);
                _left.Add(slot.Id);         // a guest's copy of the mother lets it go; its copy of the daughter bears her own
            }
            if (hers.Count == 0) return;
            meet /= hers.Count;

            var born = Instantiate(prefab, meet, transform.rotation);
            born.domain = domain;
            born.Prepare(_colony, second, meet);
            born._adopted = hers;
            born.Initialize(host);
            born.AssignLineage(host, config);
            host.RegisterSpawnedObject(born.gameObject);
            FaunaNetworkSync.ServerSpawn(born);
            // the mother keeps the rest: the largest of her kind they hold, and what has no station goes free
            CloseRanks();
        }

        /// <summary>A budded daughter takes over the members it was given: each to a station of its own crystal, swimming
        /// there from where it is.</summary>
        void TakeOver(ShapeshifterLibrary.Colony colony, int crystals)
        {
            var layout = colony.Layout(crystals);
            _open.Clear();
            for (int i = 0; i < layout.Length; i++) _open.Add(layout[i]);
            float t = Time.time;
            for (int i = 0; i < _adopted.Count; i++)
            {
                var (member, token) = _adopted[i];
                if (!member || member.IsDead) continue;
                int at = -1;
                for (int k = 0; k < _open.Count && at < 0; k++)
                    if (_recipes == null || _recipes.TokenOfRecord(_colony, _open[k]) == token) at = k;
                if (at < 0) continue;
                var station = colony.Records[_open[at]];
                // its member id in THIS colony, in the order she takes them (its prism losses travel under it, S4)
                byte id = (byte)_slots.Count;
                var slot = new Slot
                {
                    Member = member, Id = id, Record = _open[at], Token = token, Scale = station.S, FromScale = station.S,
                    FromWorld = member.transform.position, FromWorldFacing = member.transform.rotation, JoinedAt = t,
                };
                _open.RemoveAt(at);
                member.Colony = this;
                member.ColonyId = id;
                member.BecomePart(station.Form);
                _slots.Add(slot);
            }
            _adopted = null;
            _born = true;
            _nextMemberId = (byte)(_slots.Count % (ColonyMemberPrism.MostMember + 1));
            if (_slots.Count < crystals) CloseRanks();     // one of hers died on the way: the body closes ranks
        }
    }
}
