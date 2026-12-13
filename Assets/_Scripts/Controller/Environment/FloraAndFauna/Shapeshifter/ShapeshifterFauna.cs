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
    /// <item><b>Drift.</b> Left alone it rests at a form for a while, then changes to a neighbour with the same
    /// number of prisms.</item>
    /// <item><b>Step down.</b> When a prism of its body is destroyed it becomes the body that has that many prisms
    /// (the size ladder: "as prisms are killed, a fauna morphs into the fauna that matches its prism count"). It dies
    /// when its last prism does, as every fauna does: nothing here survives the loss of its whole body.</item>
    /// <item><b>Step up.</b> What it eats is banked, and each <see cref="growthVolume"/> of it grows a prism and takes
    /// the body one rung up.</item>
    /// <item><b>Convert.</b> Held at a form that is a fauna of the game, it can be made that fauna
    /// (<see cref="TryConvert"/>): the species is born where it is and the shapeshifter is devoured into it.</item>
    /// </list>
    ///
    /// <para>The body is built at run time from the library (<see cref="ShapeshifterLibraryAsset"/>): the prefab holds
    /// a spindle with an empty mesh and no prism. Every number of the body (the skin, the prisms' seats and sizes, how
    /// long each change takes) comes from the library, which is generated from the repository's mesh genomes; nothing
    /// about a form is typed here. A change is never interrupted: what happens during one is queued.</para>
    ///
    /// <para><b>Networked</b> (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): on the fauna stream, the authority decides
    /// every drift, step down, step up and convert exactly as alone, and publishes each decision as a form event
    /// (<see cref="ShapeshifterFormState"/>, <see cref="FaunaExtraChannel.ShapeshifterForm"/>). A puppet applies each
    /// event through the same change code (<see cref="ApplyChange"/>, <see cref="AddGrownPrism"/>); no timer, rest or meal
    /// decides a puppet's form (<see cref="ShapeshifterFormReplica.MayDecide"/>). Every peer decodes the same genome
    /// from the same library, so no vertex crosses the wire.</para>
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
        [SerializeField] Vector2 restSeconds = new(6f, 14f);

        [Tooltip("The least seconds any change takes. The library gives each change its own least time (no vertex " +
                 "crosses more than 6% of the body in a thirtieth of a second); this is the floor under it.")]
        [SerializeField, Min(0.1f)] float leastChangeSeconds = 0.8f;

        [Tooltip("The prism volume it must eat to grow one prism and step up a rung (16 is one nominal prism).")]
        [SerializeField, Min(1f)] float growthVolume = 16f;

        ShapeshifterBody _body;
        ShapeshifterLibrary _lib;
        readonly List<HealthPrism> _freed = new();
        readonly ShapeshifterFormReplica _replica = new();
        readonly byte[] _formBytes = new byte[ShapeshifterFormState.Size];
        float _restUntil, _bank;
        bool _leaving, _built, _published;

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
        }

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

        /// <summary>The authority's decision: the change to <paramref name="to"/>, then its form event.</summary>
        bool Change(int to, float librarySeconds)
        {
            float seconds = ChangeSeconds(to, librarySeconds);
            int from = _body.Form;
            if (!ApplyChange(to, seconds)) return false;
            _changeSeconds = seconds;
            Publish(from, to, ShapeshifterNetClock.Now, seconds);
            return true;
        }

        /// <summary>
        /// Start the change to <paramref name="to"/> over <paramref name="seconds"/>: the ONE code path a change takes,
        /// on the authority (its own decision) and on a puppet (the authority's, from a form event).
        /// </summary>
        bool ApplyChange(int to, float seconds)
        {
            _freed.Clear();
            if (!_body.Begin(to, seconds, _freed)) return false;
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            // a body's own lines never leave a prism over; the nearest-body fallback can
            for (int i = 0; i < _freed.Count; i++)
                if (_freed[i] && !_freed[i].destroyed)
                    _freed[i].LeaveAsSkeleton(cell ? cell.transform : null, recycleWhenDestroyed: true);
            // Re-index the body at every change, on every peer: a prism loss names an index of the body as the last
            // form event left it (the stream's PrismLoss, guarded by AcceptsReplicatedPrismLoss).
            CacheBodyPrisms();
            return true;
        }

        // ── The form on the stream (ECOLOGY_SYNC_PLAN S4; Docs/ECOSYSTEM_NETWORK_SYNC.md §3.7) ──────────────────────

        /// <summary>The authority's form event (sends nothing when this shapeshifter is not streamed).</summary>
        void Publish(int from, int to, float startTime, float seconds)
        {
            if (!_replica.MayDecide) return;
            // the live prisms of the body for this form: a puppet grows to it, and a loss indexed past it is dropped
            var state = _replica.Decide(from, to, _body.PrismCount, startTime, seconds);
            state.Write(_formBytes);
            _published |= PublishExtraState(FaunaExtraChannel.ShapeshifterForm, _formBytes);
        }

        /// <summary>The authority's first event, once the stream holds it (it is put on the stream after its birth).</summary>
        void PublishCurrent()
        {
            if (_body.Changing)
                Publish(_body.Form, _body.Target, ShapeshifterNetClock.Now - _body.Progress * _changeSeconds, _changeSeconds);
            else
                Publish(_body.Form, _body.Form, ShapeshifterNetClock.Now, 0f);
        }

        float _changeSeconds;

        /// <summary>Taken onto a stream (again): its form is published again on the next tick (<see cref="PublishCurrent"/>).</summary>
        protected internal override void OnStreamBound()
        {
            _published = false;
            base.OnStreamBound();
        }

        protected override void OnEnteredPuppetMode()
        {
            base.OnEnteredPuppetMode();
            _replica.EnterPuppet();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel != FaunaExtraChannel.ShapeshifterForm)
            {
                base.OnReplicatedExtraState(channel, payload);
                return;
            }
            if (_body == null || _leaving || !ShapeshifterFormState.TryRead(payload, out var state)) return;
            Settle(_replica.Receive(state, _body.Changing, _body.Form), state);
        }

        /// <summary>A puppet carries out what the form event says (<see cref="ShapeshifterFormReplica"/> decided which).</summary>
        void Settle(ShapeshifterFormAction action, in ShapeshifterFormState state)
        {
            if (!IsValidForm(state.Form) || !IsValidForm(state.Target)) return;
            switch (action)
            {
                case ShapeshifterFormAction.Reseat:
                    Reseat(state.Form, state.Prisms);
                    if (state.IsChanging) JoinChange(state);
                    break;
                case ShapeshifterFormAction.Rest:
                    MatchPrismCount(state.Prisms);
                    CacheBodyPrisms();
                    break;
                case ShapeshifterFormAction.Begin:
                    MatchPrismCount(state.Prisms);
                    JoinChange(state);
                    break;
            }
        }

        bool IsValidForm(int form) => _lib != null && form >= 0 && form < _lib.Forms.Length;

        /// <summary>Start the event's change, as far along its turning line as the host is now.</summary>
        void JoinChange(in ShapeshifterFormState state)
        {
            float progress = state.ProgressAt(ShapeshifterNetClock.Now);
            if (!ApplyChange(state.Target, state.Seconds)) return;
            _changeSeconds = state.Seconds;
            if (progress > 0f) _body.Advance(progress);
        }

        /// <summary>
        /// Grow prisms at the heart until the body has <paramref name="prisms"/> (the host stepped up: its new prism was
        /// born at the heart before the change began). A puppet never sheds one here: a prism the host lost reached it
        /// as a PrismLoss, and the change's own seat assignment frees any the new form has no place for.
        /// </summary>
        void MatchPrismCount(int prisms)
        {
            int want = Mathf.Clamp(prisms, 0, 20);
            bool grew = false;
            while (_body.PrismCount < want) { AddGrownPrism(); grew = true; }
            if (grew) ArmourBody();
        }

        /// <summary>
        /// Become <paramref name="form"/> at rest with <paramref name="prisms"/> prisms, at once. Only for a puppet's
        /// FIRST event (it is born on the frame its event arrives, or one frame before it: the body it rolled for itself
        /// is replaced before it is seen) or a body that no longer matches the host's. Surplus prisms are removed
        /// outright: they were never the host's.
        /// </summary>
        void Reseat(int form, int prisms)
        {
            int want = Mathf.Clamp(prisms, 1, 20);
            while (_body.PrismCount > want)
            {
                var hp = _body.PrismAt(_body.PrismCount - 1);
                _body.Remove(hp);
                if (hp) Destroy(hp.gameObject);
            }
            while (_body.PrismCount < want) AddGrownPrism();
            _body.Rest(form);
            _body.SeatAtRest();
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            CacheBodyPrisms();
            ArmourBody();
            ApplyElementScale();
        }

        /// <summary>A loss aimed at an older body (an index past the last form event's prisms) is dropped (S2's warning).</summary>
        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            if (!_replica.AcceptsPrismLoss(prismIndex)) return;
            base.ApplyReplicatedBodyPrismLoss(prismIndex, killerName);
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
            if (_replica.MayDecide && !_published && Stream) PublishCurrent();
            if (_body.Changing)
            {
                if (_body.Tick(Time.deltaTime))
                {
                    _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
                    // a puppet: the event that came during the change is applied now (a change is never interrupted)
                    if (!_replica.MayDecide)
                    {
                        var action = _replica.TakePending(_body.Form, out var pending);
                        if (action != ShapeshifterFormAction.Ignore) Settle(action, pending);
                    }
                }
                return;
            }
            // A puppet decides nothing: no rest timer, no meal and no prism count moves its form. The host's events do.
            if (!IsSimAuthority || !_replica.MayDecide) return;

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
            AddGrownPrism();
            Change(up, LineSeconds(up));
            ArmourBody();       // the element's law reaches the new prism (Mass shielded, Charge dangerous)
        }

        /// <summary>A new prism, born at the heart from nothing (continuity: it grows in, it does not pop); the next
        /// change carries it to its seat. The host's step up, and a puppet's copy of it.</summary>
        void AddGrownPrism()
        {
            var hp = _body.AddPrism(crystal ? body.transform.InverseTransformPoint(crystal.transform.position) : Vector3.zero);
            hp.ChangeTeam(domain);
            hp.Initialize("FaunaPrefab");
            CacheBodyPrisms();
        }

        protected override void OnFed(float volume)
        {
            // a puppet still grazes its own peer's mass (the movers contract), but its meals decide nothing: the host's do
            if (_leaving || !_replica.MayDecide) return;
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
            base.OnDeath(killerName);
        }

        protected override void OnDestroy()
        {
            _body?.Dispose();
            base.OnDestroy();
        }
    }
}
