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
    /// its last member does. Nothing is added: a colony only ever closes ranks.</para>
    ///
    /// <para>Colliders: a member's prisms are ordinary body prisms, so the platform's proximity collider LOD
    /// (<c>PrismColliderLodManager</c>) keeps only those near a vessel or a shot live; a kaiju of 1,500 prisms costs
    /// the cell the colliders within its LOD radius, not 1,500.</para>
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

        [Header("A rider's triggers (the Jewel Wasp)")]
        [Tooltip("Share of a trigger's seconds its ripple takes to run from the head to the tail: the members play it in turn, head first.")]
        [SerializeField, Range(0f, 1f)] float triggerRippleShare = 0.35f;

        [Tooltip("How many members strike at an attack: the head and the members nearest the target.")]
        [SerializeField, Min(1)] int attackStrikers = 6;

        // One row a live member.
        sealed class Slot
        {
            public ShapeshifterMember Member;
            public int Record;                    // its station in the colony it is part of
            public Vector3 At, FromAt;            // where it is in the body's frame, and where it was when it was last moved
            public Quaternion Facing, FromFacing;
            public float Scale, FromScale;
            public float MovedAt = float.NegativeInfinity;
            public bool Owed, Strikes;           // a rider's trigger has yet to reach it; it is one of the attack's strikers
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
            _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, _wantRadius,
                Random.Range(orbitTiltDegrees.x, orbitTiltDegrees.y) * Mathf.Deg2Rad, Random.Range(0f, Mathf.PI * 2f));
            _theta = Random.Range(0f, Mathf.PI * 2f);
            if (colony.IsSerpent)
            {
                _path = new ShapeshifterSerpent { Orbit = _orbit };
                _path.Set(colony.ShapeAt(crystals), colony.SwellWave, colony.SwellRise, colony.SwellOut);
                _sigma = _theta * _orbit.Radius;
                Reach(colony, crystals);
                _path.Trace(_sigma, _ahead, _behind);
            }

            if (isActiveAndEnabled) StartCoroutine(Bear(colony.Layout(crystals)));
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

        IEnumerator Bear(int[] layout)
        {
            var colony = _lib.Colonies[_colony];
            for (int i = 0; i < layout.Length; i++)
            {
                // head first: the body grows back along its own length
                var station = colony.Records[layout[i]];
                var slot = new Slot { Record = layout[i], Scale = station.S, FromScale = station.S };
                Pose(colony, slot, out Vector3 at, out Quaternion facing);
                var member = Instantiate(memberPrefab, at, facing);
                member.name = $"{colony.Name} {station.Id}";
                member.domain = domain;
                member.Colony = this;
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

            float wx, wy, wz, fx, fy, fz, fw;
            if (_path != null) _path.Place(p.x, p.y, p.z, out wx, out wy, out wz, out fx, out fy, out fz, out fw);
            else _orbit.Place(_theta, p.x, p.y, p.z, out wx, out wy, out wz, out fx, out fy, out fz, out fw);
            at = new Vector3(wx, wy, wz);
            facing = new Quaternion(fx, fy, fz, fw) * q;
        }

        void Update()
        {
            if (_colony < 0) return;
            // a member destroyed outside its death path (teardown, a cell reset) leaves no hole in the list
            if (_slots.RemoveAll(s => !s.Member) > 0 && _slots.Count == 0 && _born)
            {
                Die();
                return;
            }

            float dt = Time.deltaTime;
            _clock += dt;
            if (_path != null) SwimThePath(dt);
            else
            {
                _orbit.Radius = Mathf.MoveTowards(_orbit.Radius, _wantRadius, orbitRadiusRate * dt);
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
            if (_triggerAt >= 0f) RippleTrigger();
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

        /// <summary>
        /// A serpent's head swims along its path at <see cref="swimSpeed"/> (path length, not circle length), and the path
        /// is walked so every member finds its place. The circle only ever widens (a body that lost crystals needs no
        /// more room, and a fixed circle keeps the path where it is in space); when it widens the head keeps its angle.
        /// </summary>
        void SwimThePath(float dt)
        {
            if (_wantRadius > _orbit.Radius)
            {
                float r = Mathf.MoveTowards(_orbit.Radius, _wantRadius, orbitRadiusRate * dt), g = r / _orbit.Radius;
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
            _slots.RemoveAt(at);
            if (!_born)
            {
                _closeRanksOwed = true;     // still being born: close ranks once every member exists
                return;
            }
            if (_slots.Count == 0)
            {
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
            _closeRanksOwed = false;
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
                slot.FromAt = slot.At;
                slot.FromFacing = slot.Facing;
                slot.FromScale = slot.Scale;
                slot.MovedAt = t;
                slot.Record = _open[best];
                _open.RemoveAt(best);
                slot.Member.BecomePart(colony.Records[slot.Record].Form);
            }

            _colony = now;
            _wantRadius = OrbitRadius(colony, crystals);
            if (_path != null)
            {
                // the head starts drawing the shorter body's S (or the plain circle, for a colony that is not a serpent)
                // and the body swims on into it: nothing behind the head moves
                var shape = colony.IsSerpent ? colony.ShapeAt(crystals) : default;
                _path.Retarget(shape, colony.IsSerpent ? colony.SwellRise : 0f, colony.IsSerpent ? colony.SwellOut : 0f, _sigma);
                Reach(colony, crystals);
            }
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
