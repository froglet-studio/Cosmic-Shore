using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A SHAPESHIFTER: one crystal, one to twenty prisms and a skin that is, at any moment, one body of the fauna
    /// ladder or on its way to another (Garrett, 2026-12-12; Docs/Studios/SHAPESHIFTERS.md). It swims, senses and
    /// eats as every <see cref="LightFauna"/> does; what is its own is that its BODY is a state:
    /// <list type="bullet">
    /// <item><b>Drift.</b> Left alone it rests at a form for a while (20 to 47 s: Garrett, 2026-12-13, "shift about 30%
    /// as often"), then changes to a neighbour with the same number of prisms.</item>
    /// <item><b>Step down.</b> When a prism of its body is destroyed it becomes the body that has that many prisms
    /// (the size ladder: "as prisms are killed, a fauna morphs into the fauna that matches its prism count"). It dies
    /// when its last prism does, as every fauna does: nothing here survives the loss of its whole body.</item>
    /// <item><b>Step up.</b> What it eats is banked, and each <see cref="growthVolume"/> of it grows a prism and takes
    /// the body one rung up.</item>
    /// <item><b>Convert.</b> Held at a form that is a fauna of the game, it can be made that fauna
    /// (<see cref="TryConvert"/>): the species is born where it is and the shapeshifter is devoured into it.</item>
    /// <item><b>School.</b> Free shapeshifters swim together by their size, read every frame (Garrett, 2026-12-13: "know
    /// their size and follow appropriate swarm dynamics"): small bodies school tight and quick, large ones pod loose and
    /// slow, each keeps company with bodies near its size, and every pair keeps the larger one's room, so big bodies no
    /// longer shove into each other (<see cref="ShapeshifterSchool"/>).</item>
    /// </list>
    ///
    /// <para>The body is built at run time from the library (<see cref="ShapeshifterLibraryAsset"/>): the prefab holds
    /// a spindle with an empty mesh and no prism. Every number of the body (the skin, the prisms' seats and sizes, how
    /// long each change takes) comes from the library, which is generated from the repository's mesh genomes; nothing
    /// about a form is typed here. A change is never interrupted: what happens during one is queued.</para>
    ///
    /// <para>Not replicated (no fauna species of this kind is): every peer would run its own, so a shapeshifter is for
    /// worlds one simulation owns.</para>
    /// </summary>
    public class ShapeshifterFauna : LightFauna
    {
        [Header("Shapeshifter")]
        [Tooltip("The library of forms, the prism a body is made of and the species it can become.")]
        [SerializeField] ShapeshifterLibraryAsset shapes;

        [Tooltip("The body's spindle: its mesh is the skin, and the prisms are made under it so they sway with it.")]
        [SerializeField] Spindle body;

        [Tooltip("The skin's mesh filter (on the spindle's rendered object).")]
        [SerializeField] MeshFilter skin;

        [Tooltip("How many prisms a newborn has: a body of the ladder with a count in this range, at random.")]
        [SerializeField] Vector2Int bornWithPrisms = new(1, 20);

        [Tooltip("Seconds it rests at a form before drifting to a neighbour of the same prism count (a range, rolled each rest).")]
        [SerializeField] Vector2 restSeconds = new(20f, 47f);

        [Tooltip("The least seconds any change takes. The library gives each change its own least time (no vertex " +
                 "crosses more than 6% of the body in a thirtieth of a second); this is the floor under it.")]
        [SerializeField, Min(0.1f)] float leastChangeSeconds = 0.8f;

        [Tooltip("The prism volume it must eat to grow one prism and step up a rung (16 is one nominal prism).")]
        [SerializeField, Min(1f)] float growthVolume = 16f;

        ShapeshifterBody _body;
        ShapeshifterLibrary _lib;

        // The school: every free shapeshifter alive, the swimmers' snapshot one frame shares, and the school's size range
        // (from the library: every free body in every element).
        static readonly List<ShapeshifterFauna> s_school = new();
        static ShapeshifterSchool.Swimmer[] s_swimmers = new ShapeshifterSchool.Swimmer[32];
        static int s_snapshotFrame = -1, s_count;
        static ShapeshifterLibrary s_sizedFor;
        static float s_small, s_large;
        int _seat = -1;
        Vector3 _swim;
        bool _schooling;
        readonly List<HealthPrism> _freed = new();
        float _restUntil, _bank;
        bool _leaving, _built;

        /// <summary>The form it rests at or is leaving (an index into the library), -1 before it is built.</summary>
        public int Form => _body != null ? _body.Form : -1;

        /// <summary>The form it rests at or is going to.</summary>
        public int TargetForm => _body != null ? _body.Target : -1;

        public bool IsChanging => _body is { Changing: true };

        /// <summary>The library's name for the form it rests at or is leaving (for tools and tests; never shown to a player).</summary>
        public string FormName => _body != null && _lib != null ? _lib.Forms[_body.Form].Name : string.Empty;

        /// <summary>How near its state is to <paramref name="form"/> (1 at the form): the lab's match.</summary>
        public float Match(int form) => _body != null ? _body.Match(form) : 0f;

        /// <summary>The species it could be converted to right now (null unless it rests at a form that is a fauna of
        /// the game, its match is at least the library's bar and that species' config is authored for its element).</summary>
        public FaunaConfigurationSO ConvertibleTo =>
            _body == null || _leaving || _body.Changing || _body.Match(_body.Form) < _lib.MatchMin
                ? null
                : shapes.SpeciesFor(_body.Form, Element);

        public override void Initialize(Cell cell)
        {
            // The body exists before the base class looks for it: LightFauna.Initialize colours, initialises and
            // armours whatever HealthPrisms it finds under the root.
            if (!_built && !Build()) return;
            base.Initialize(cell);
            // The base seated each prism at its PREFAB's size (HealthBlock is one size); a seat has its own.
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
            JoinSchool();
        }

        /// <summary>How far its body reaches from its heart right now, in world units: the form's reach at its
        /// element's size, eased with the skin during a change (<see cref="ShapeshifterLibrary.Form.Reach"/>).</summary>
        public float Reach
        {
            get
            {
                if (_body == null) return 0f;
                float r = _lib.Forms[_body.Form].Reach * _lib.Forms[_body.Form].ElementScale((int)Element);
                if (_body.Changing)
                {
                    float p = _body.Progress, e = p * p * (3f - 2f * p);
                    float to = _lib.Forms[_body.Target].Reach * _lib.Forms[_body.Target].ElementScale((int)Element);
                    if (r > 0f && to > 0f) r *= Mathf.Pow(to / r, e);
                }
                return r;
            }
        }

        public override float CurrentSpeed => _schooling ? _swim.magnitude : base.CurrentSpeed;

        void JoinSchool()
        {
            if (_schooling) return;
            s_school.Add(this);
            _schooling = true;
            _swim = transform.forward * Mathf.Max(0f, base.CurrentSpeed);
            if (s_sizedFor != _lib)
            {
                ShapeshifterSchool.SizeRange(_lib, out s_small, out s_large);
                s_sizedFor = _lib;
            }
        }

        void LeaveSchool()
        {
            if (!_schooling) return;
            s_school.Remove(this);
            _schooling = false;
            s_snapshotFrame = -1;
        }

        /// <summary>Every schooling shapeshifter's place, velocity and reach, read once a frame (the first to swim reads
        /// it), so each one steers against the same picture.</summary>
        static void Snapshot()
        {
            if (s_snapshotFrame == Time.frameCount) return;
            s_snapshotFrame = Time.frameCount;
            s_count = s_school.Count;
            if (s_swimmers.Length < s_count) s_swimmers = new ShapeshifterSchool.Swimmer[Mathf.NextPowerOfTwo(s_count)];
            for (int i = 0; i < s_count; i++)
            {
                var f = s_school[i];
                var p = f.transform.position;
                var v = f._swim;
                var host = f.HostCell;
                s_swimmers[i] = new ShapeshifterSchool.Swimmer
                {
                    X = p.x, Y = p.y, Z = p.z, Vx = v.x, Vy = v.y, Vz = v.z, Reach = f.Reach,
                    School = host ? host.GetInstanceID() : 0,
                };
                f._seat = i;
            }
        }

        protected override bool SwimThisFrame(Vector3 intent, float dt, out Vector3 velocity)
        {
            velocity = intent;
            if (!_schooling || _leaving || _body == null || !IsSimAuthority) return false;
            Snapshot();
            if (_seat < 0 || _seat >= s_count || s_school[_seat] != this) return false;
            // the flock's speeds; an intent slower than the least is a brake (it hovers to eat), and a hover is not stalling
            float top = Mathf.Max(LeashTopSpeed, intent.magnitude), least = LeashMinSpeed;
            if (intent.magnitude < 0.99f * least) least = 0f;
            ShapeshifterSchool.Steer(s_swimmers, s_count, _seat, s_small, s_large, intent.x, intent.y, intent.z,
                top, least, dt, out float vx, out float vy, out float vz);
            _swim = new Vector3(vx, vy, vz);
            if (!IsFinite(_swim)) _swim = intent;
            velocity = _swim;
            return true;
        }

        static bool IsFinite(Vector3 v) => float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z);

        bool Build()
        {
            _lib = shapes ? shapes.Library : null;
            if (_lib == null || !body || !skin || !shapes.Prism)
            {
                CSDebug.LogError($"{nameof(ShapeshifterFauna)} on {name} is missing its library, body spindle, skin or prism prefab.");
                return false;
            }

            int lo = Mathf.Clamp(Mathf.Min(bornWithPrisms.x, bornWithPrisms.y), 1, 20);
            int hi = Mathf.Clamp(Mathf.Max(bornWithPrisms.x, bornWithPrisms.y), lo, 20);
            int form = RandomBody(Random.Range(lo, hi + 1));
            if (form < 0)
            {
                CSDebug.LogError($"{nameof(ShapeshifterFauna)} on {name}: the library has no body of {lo} to {hi} prisms.");
                return false;
            }

            _body = new ShapeshifterBody(shapes, skin, body);
            _body.Rest(form);
            var seats = _lib.Forms[form].Prisms;
            for (int i = 0; i < seats.Length; i++)
                _body.AddPrism(_body.SeatAt(form, i));
            _body.SeatAtRest();
            _built = true;
            return true;
        }

        int RandomBody(int prisms)
        {
            int n = 0, pick = -1;
            for (int i = 0; i < _lib.Forms.Length; i++)
            {
                var f = _lib.Forms[i];
                if (f.IsPart || f.PrismCount != prisms) continue;
                n++;
                if (Random.Range(0, n) == 0) pick = i;      // reservoir: every body of the count is as likely
            }
            return pick;
        }

        /// <summary>A prism takes its seat's size and, on a sting seat, becomes dangerous.</summary>
        void Size(int prism)
        {
            var hp = _body.PrismAt(prism);
            if (!hp || hp.destroyed) return;
            var size = _body.SeatSize(prism);
            if (size.x > 0f && size.y > 0f && size.z > 0f)
            {
                hp.AdmitTargetScale(size);
                hp.TargetScale = size;
            }
            // A sting: danger and shield are exclusive, and the element's armour (Mass) may have shielded it first.
            // Once it is dangerous the armour and its regen leave it alone (they skip a dangerous prism).
            if (_body.SeatIsSting(prism) && hp.prismProperties is { IsDangerous: false } props)
            {
                if (props.IsShielded || props.IsSuperShielded) hp.DeactivateShields();
                props.IsDangerous = true;
                hp.MakeDangerous();
            }
        }

        /// <summary>The lab's pace rule (no point of the body crosses more than 6% of its length in a thirtieth of a
        /// second, under a smoothstep ease whose peak speed is 1.5 times its mean) applied to a change of SIZE: the
        /// seconds one e-fold of size must take.</summary>
        const float SizePaceSeconds = 1.5f / (30f * 0.06f);

        /// <summary>The seconds a change to <paramref name="to"/> takes: the library's pace for the skin, never less
        /// than the floor, and never less than the same rule asks of the change of size between the two forms in
        /// this body's element (a Mass tadpole is 7.5 times the body one rung up).</summary>
        float ChangeSeconds(int to, float librarySeconds)
        {
            int element = (int)Element;
            float ratio = _lib.Forms[to].ElementScale(element) / _lib.Forms[_body.Form].ElementScale(element);
            float sizeSeconds = ratio > 0f ? SizePaceSeconds * Mathf.Abs(Mathf.Log(ratio)) : 0f;
            return Mathf.Max(leastChangeSeconds, librarySeconds, sizeSeconds);
        }

        bool Change(int to, float librarySeconds)
        {
            _freed.Clear();
            if (!_body.Begin(to, ChangeSeconds(to, librarySeconds), _freed)) return false;
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            // a body's own lines never leave a prism over; the nearest-body fallback can
            for (int i = 0; i < _freed.Count; i++)
                if (_freed[i] && !_freed[i].destroyed)
                    _freed[i].LeaveAsSkeleton(cell ? cell.transform : null, recycleWhenDestroyed: true);
            if (_freed.Count > 0) CacheBodyPrisms();
            return true;
        }

        /// <summary>The seconds the library gives the line from the body's form to <paramref name="to"/>, or 0 when it
        /// lists none (the floor applies).</summary>
        float LineSeconds(int to)
        {
            var f = _lib.Forms[_body.Form];
            if (f.Down == to) return f.DownSeconds;
            if (f.Up == to) return f.UpSeconds;
            for (int i = 0; i < f.Side.Length; i++)
                if (f.Side[i] == to) return f.SideSeconds[i];
            return 0f;
        }

        /// <summary>
        /// The element's law on a body that has no one size: each form is the size its species is in this element
        /// (the library's <see cref="ShapeshifterLibrary.Form.ElementScale"/>: Mass grown to hold its heart's swing,
        /// Space larger again), and during a change the size eases from one to the other with the skin. The root is
        /// scaled uniformly and the heart is given its one world size again after every step (it divides its
        /// parent's scale out). Read every frame, because the element is rolled after <see cref="Initialize"/>.
        /// </summary>
        void ApplyElementScale()
        {
            int element = (int)Element;
            float s = _lib.Forms[_body.Form].ElementScale(element);
            if (_body.Changing)
            {
                float p = _body.Progress;
                s *= Mathf.Pow(_lib.Forms[_body.Target].ElementScale(element) / s, p * p * (3f - 2f * p));
            }
            if (s <= 0f || Mathf.Abs(transform.localScale.x - s) <= 1e-4f * s) return;
            transform.localScale = Vector3.one * s;
            ApplyHeartSize();
        }

        void LateUpdate()
        {
            if (_body == null || _leaving) return;
            ApplyElementScale();
            if (_body.Changing)
            {
                if (_body.Tick(Time.deltaTime))
                    _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
                return;
            }
            if (!IsSimAuthority) return;

            // At rest. What happened during the last change comes first: the body must match its prism count.
            int live = _body.PrismCount;
            int form = _body.Form;
            if (_lib.Forms[form].PrismCount != live && live > 0)
            {
                int to = _lib.BodyOfCount(form, live);
                if (to >= 0 && to != form) Change(to, LineSeconds(to));
                return;
            }

            // Grow: a banked meal is a new prism, and the body steps up a rung.
            if (_bank >= growthVolume && live < 20)
            {
                int up = _lib.BodyOfCount(form, live + 1);
                if (up >= 0)
                {
                    _bank -= growthVolume;
                    Grow(up);
                    return;
                }
            }

            // Drift to a neighbour of the same count.
            if (Time.time >= _restUntil)
            {
                var f = _lib.Forms[form];
                if (f.Side.Length > 0)
                {
                    int k = Random.Range(0, f.Side.Length);
                    Change(f.Side[k], f.SideSeconds[k]);
                }
                else
                    _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
            }
        }

        void Grow(int up)
        {
            // born at the heart, from nothing (continuity: it grows in, it does not pop), then rides to its seat
            var hp = _body.AddPrism(crystal ? body.transform.InverseTransformPoint(crystal.transform.position) : Vector3.zero);
            hp.ChangeTeam(domain);
            hp.Initialize("FaunaPrefab");
            CacheBodyPrisms();
            Change(up, LineSeconds(up));
            ArmourBody();       // the element's law reaches the new prism (Mass shielded, Charge dangerous)
        }

        protected override void OnFed(float volume)
        {
            if (_leaving) return;
            // no more than a full ladder's worth is ever banked
            _bank = Mathf.Min(_bank + Mathf.Max(0f, volume), growthVolume * 20f);
        }

        public override void OnBodyPrismExploded(HealthPrism prism, string killerName)
        {
            if (_body != null) _body.Remove(prism);
            // the platform's rule first: with no live prism left this dies, here as everywhere
            base.OnBodyPrismExploded(prism, killerName);
            // otherwise the body steps down when it next rests (LateUpdate): a change is never interrupted
        }

        /// <summary>
        /// Make this shapeshifter the fauna it is holding the form of (<see cref="ConvertibleTo"/>): the species is
        /// born where it is, in its domain, through the calls every birth makes, and the shapeshifter is devoured into
        /// it. False when it is not in the right state, the species is at its cap in this cell, or it is dying.
        /// </summary>
        public bool TryConvert()
        {
            var species = ConvertibleTo;
            var host = HostCell;
            if (!species || !species.FaunaPrefab || !host || !IsSimAuthority || IsPredationImmune || host.IsFaunaAtCap(species)) return false;

            var born = Instantiate(species.FaunaPrefab, transform.position, transform.rotation);
            born.domain = domain;
            born.Goal = Goal;
            if (born is ISpeciesDataOverride worldData) worldData.BindSpeciesData(species);
            born.Initialize(host);
            born.AssignLineage(host, species);
            host.RegisterSpawnedObject(born.gameObject);
            FaunaNetworkSync.ServerSpawn(born);
            // the shapeshifter's mass goes into the species it became; its heart is left for whoever restored it
            return Predated(born.name, born.transform);
        }

        protected override void OnDeath(string killerName = "")
        {
            _leaving = true;
            LeaveSchool();
            base.OnDeath(killerName);
        }

        protected override void OnDestroy()
        {
            LeaveSchool();
            _body?.Dispose();
            base.OnDestroy();
        }
    }
}
