using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One member of a shapeshifter colony (<see cref="ShapeshifterColony"/>): a fauna of its own, with its own heart
    /// and its own prisms, whose body is one PART of the colony's body plan (a dragon's vertebra, a kraken's arm
    /// segment) and can change into any other part when the colony needs it somewhere else.
    ///
    /// <para>A colony is a population and a member is an individual in it (Docs/ECOSYSTEM.md §23.3): every member
    /// carries and drops its own elemental crystal, dies when its last prism does, and withers as a worm's segment
    /// does. The colony places it; it never moves itself. When its crystal is JOUSTED its prisms are not consumed: they
    /// ride on at its station until the colony lays them down as a skeleton (<see cref="LayDown"/>,
    /// Docs/ECOSYSTEM.md section 26.11).</para>
    ///
    /// <para>The body is built at run time from the library, as <see cref="ShapeshifterFauna"/>'s is. When a member
    /// changes part, a prism the new part has no seat for is freed into the cell as ordinary mass and a seat it has no
    /// prism for stays empty: a change never mints mass.</para>
    ///
    /// <para>Networked through its colony (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): in a guest's world a member is a
    /// puppet of the host's. A prism shot here is reported through the colony, the host applies it and every guest
    /// drops the same prism, and the member dies when the host's colony topology no longer names it.</para>
    /// </summary>
    public class ShapeshifterMember : Fauna
    {
        [Header("Shapeshifter member")]
        [Tooltip("The library of forms and the prism a body is made of.")]
        [SerializeField] ShapeshifterLibraryAsset shapes;

        [Tooltip("The body's spindle: its mesh is the skin, and the prisms are made under it so they sway with it.")]
        [SerializeField] Spindle body;

        [Tooltip("The skin's mesh filter (on the spindle's rendered object).")]
        [SerializeField] MeshFilter skin;

        [Tooltip("The element of the heart this member carries when its colony's config names none.")]
        [SerializeField] Element heartElement = Element.Mass;

        [Tooltip("The least seconds a change of part takes (the pace rule's own time is used when it is longer).")]
        [SerializeField, Min(0.1f)] float leastChangeSeconds = 1.5f;

        public ShapeshifterColony Colony { get; set; }

        /// <summary>Its member id in its colony on the wire (its birth order; <see cref="ColonyMemberPrism"/>).</summary>
        public byte ColonyId { get; set; }

        /// <summary>How it died, for its colony's topology (every guest's copy dies the same way).</summary>
        public LifeformDeathStyle DeathStyleForReplication => DeathStyle;

        bool _applyingColonyLoss;
        bool _limbLongGone;     // carried since before this peer joined: there is no limb left to wither here

        ShapeshifterBody _body;
        ShapeshifterLibrary _lib;
        readonly List<HealthPrism> _freed = new();
        int _part = -1, _wanted = -1;
        bool _dead;

        public bool IsDead => _dead;

        /// <summary>Its crystal was jousted out and its prisms still stand: carried by its colony, not yet laid down.</summary>
        public bool IsCarried { get; private set; }

        /// <summary>The part it rests at or is leaving (an index into the library).</summary>
        public int Part => _body != null ? _body.Form : _part;

        public bool IsChanging => _body is { Changing: true };

        public override float CurrentSpeed => Colony ? Colony.CurrentSpeed : 0f;

        public override Fauna PossessionHost => Colony ? Colony : this;

        protected override void OnTeamChanged() => RecolourBodyPrisms();

        // The colony is the population's anchor: it steers, a member has no goal of its own.
        protected override void Start() { }

        /// <summary>What this member is born as. Call before <see cref="Initialize"/>.</summary>
        public void Configure(int part, Element element)
        {
            _part = part;
            _wanted = part;
            if (element != Element.None) heartElement = element;
        }

        public override void Initialize(Cell cell)
        {
            base.Initialize(cell);
            _lib = shapes ? shapes.Library : null;
            if (_lib == null || !body || !skin || !shapes.Prism || _part < 0 || _part >= _lib.Forms.Length)
            {
                CSDebug.LogError($"{nameof(ShapeshifterMember)} on {name} is missing its library, body spindle, skin, prism prefab or part.");
                return;
            }

            _body = new ShapeshifterBody(shapes, skin, body);
            _body.Rest(_part);
            int seats = _lib.Forms[_part].Prisms.Length;
            for (int i = 0; i < seats; i++)
                _body.AddPrism(_body.SeatAt(_part, i));
            _body.SeatAtRest();

            var prisms = CacheBodyPrisms();
            for (int i = 0; i < prisms.Length; i++)
            {
                var hp = prisms[i];
                if (!hp) continue;
                hp.ChangeTeam(domain);
                hp.Initialize("ShapeshifterColony");
            }

            // Every member carries its own heart, at the centre of its part (the crystal a part is grown round).
            crystal = LifeFormCrystal.EnsureElementalCrystal(this, heartElement);
            if (crystal)
            {
                crystal.SetEmbeddedIn(this);
                crystal.transform.localPosition = Vector3.zero;
            }
            ArmourBody();
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
        }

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
            if (_body.SeatIsSting(prism) && hp.prismProperties is { IsDangerous: false } props)
            {
                if (props.IsShielded || props.IsSuperShielded) hp.DeactivateShields();
                props.IsDangerous = true;
                hp.MakeDangerous();
            }
        }

        /// <summary>Become another part of the colony's body (when the body next rests: a change is never interrupted).</summary>
        public void BecomePart(int part)
        {
            if (!_dead && part >= 0) _wanted = part;
        }

        /// <summary>The colony's element reaches a member through its colony (a member is never given a lineage).</summary>
        public void ReprovisionHeart(Element element)
        {
            if (_dead || element == Element.None) return;
            heartElement = element;
            if (_body == null) return;      // not born yet: Initialize reads heartElement
            ApplyHeartSize();
            crystal = LifeFormCrystal.EnsureElementalCrystal(this, element);
            if (crystal)
            {
                crystal.SetEmbeddedIn(this);
                crystal.transform.localPosition = Vector3.zero;
            }
            ArmourBody();
        }

        /// <summary>The colony moved this member: its prisms' places in the spatial index follow.</summary>
        public void SyncBodyPrismsToIndex() => NotifyBodyPrismsMoved();

        /// <summary>Its live body prisms.</summary>
        public int PrismCount => _body?.PrismCount ?? 0;

        /// <summary>What its body weighs (world volume, every prism at its size) with its root at
        /// <paramref name="scale"/>: a growing colony's measure of what it owes.</summary>
        public float VolumeAt(float scale) => _body?.VolumeAt(transform, scale) ?? 0f;

        /// <summary>Its live prisms leave its body (as a split's do: no longer its tissue) into <paramref name="into"/>,
        /// at most <paramref name="most"/> (and twenty), for a free shapeshifter to be born from; how many. A prism it
        /// does not give up stays its own, and goes with it.</summary>
        public int GiveUpPrisms(Transform parent, List<HealthPrism> into, int most = 20)
        {
            if (_body == null || _dead) return 0;
            int n = 0;
            most = Mathf.Min(most, 20);
            for (int i = _body.PrismCount - 1; i >= 0 && n < most; i--)
            {
                var hp = _body.PrismAt(i);
                _body.Remove(hp);
                if (!hp || hp.destroyed) continue;
                hp.LeaveAsSkeleton(parent);
                into.Add(hp);
                n++;
            }
            CacheBodyPrisms();
            return n;
        }

        /// <summary>It leaves with its heart (into the free shapeshifter it became, or out of the cell with its
        /// Kaiju): nothing drops. Its colony has already let it go.</summary>
        public void Depart()
        {
            if (_dead) return;
            _dead = true;
            Colony = null;
            if (crystal) crystal.gameObject.SetActive(false);
            Destroy(gameObject);
        }

        /// <summary>It dies its own way (its heart freed, its body withering), with no colony to close ranks round it.</summary>
        public void Disband()
        {
            if (_dead) return;
            Colony = null;
            Die();
        }

        /// <summary>
        /// A puppet just born for a member the host's body only CARRIES (a guest that joined after the joust): be what
        /// the joust left. Its crystal was taken before this peer was here, so none is freed; its limb had withered, so
        /// none is shown; its prisms ride the station. The rest is the ordinary jousted death. Its colony must hold it
        /// already (<see cref="ShapeshifterColony.HandleMemberDeath"/> is what takes it up as carried).
        /// </summary>
        public void ArriveCarried()
        {
            if (_dead || IsSimAuthority) return;
            _limbLongGone = true;
            PassHeartOn();      // a death frees only a heart that is still active
            ApplyReplicatedDeath(LifeformDeathStyle.Jousted);
        }

        void LateUpdate()
        {
            if (_body == null || _dead) return;
            _body.StrandWidth = shapes.StrandWidth(heartElement);      // a Space member is thinned (decision 4B)
            if (_body.Changing)
            {
                _body.Tick(Time.deltaTime);
                return;
            }
            if (_wanted < 0 || _wanted == _body.Form) return;

            // The pace rule, for a line the library does not list (any part to any other part).
            _freed.Clear();
            if (!_body.Begin(_wanted, Mathf.Max(leastChangeSeconds, Colony ? Colony.PartChangeSeconds(_body.Form, _wanted) : 0f), _freed)) return;
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            for (int i = 0; i < _freed.Count; i++)
                if (_freed[i] && !_freed[i].destroyed)
                    _freed[i].LeaveAsSkeleton(HostCell ? HostCell.transform : null, recycleWhenDestroyed: true);
            if (_freed.Count > 0) CacheBodyPrisms();
        }

        public override void OnBodyPrismExploded(HealthPrism prism, string killerName)
        {
            if (_dead && !IsCarried) return;
            int index = IndexOfBodyPrism(prism);
            if (_body != null) _body.Remove(prism);
            if (!IsSimAuthority)
            {
                // A guest's member: a shot here goes to the host (the loss it just applied from the host does not), and
                // its death is the host's to declare, through its colony's topology.
                if (!_applyingColonyLoss && Colony && index >= 0) Colony.ReportMemberPrismLoss(this, index, killerName);
                return;
            }
            if (Colony && index >= 0) Colony.MemberPrismLost(this, index, killerName);
            if (IsCarried)
            {
                // it is dead already; once nothing of it stands there is nothing left to carry
                if (HasLiveBodyPrisms) return;
                if (Colony) Colony.ForgetCarried(this);
                LayDown();
                return;
            }
            base.OnBodyPrismExploded(prism, killerName);
        }

        /// <summary>A prism loss the host resolved (or, on the host, a guest reported), routed here by the colony.</summary>
        public void ApplyColonyPrismLoss(int prismIndex, string killerName)
        {
            _applyingColonyLoss = true;
            try { ApplyReplicatedBodyPrismLoss(prismIndex, killerName); }
            finally { _applyingColonyLoss = false; }
        }

        protected override void OnDeath(string killerName = "")
        {
            if (_dead) return;
            _dead = true;
            bool animates = isActiveAndEnabled && gameObject.activeInHierarchy;
            if (animates && body && DeathStyle == LifeformDeathStyle.Jousted && HasLiveBodyPrisms) LetTheLimbGo();
            // the colony closes ranks while this husk is still in place, or carries it when its crystal was taken
            if (Colony) Colony.HandleMemberDeath(this, killerName);
            if (IsCarried)
            {
                if (!Colony || !Colony.Carries(this)) LayDown();
                return;
            }
            if (_laidDown) return;

            if (animates)
                StartCoroutine(WitherHusk(killerName));
            else
                Destroy(gameObject);      // teardown: nothing can animate while inactive
        }

        bool _laidDown;

        /// <summary>Its crystal was taken: the limb withers and the prisms stay, off the spindle (which would take them
        /// with it) and on this root, still this body's tissue until it is laid down.</summary>
        void LetTheLimbGo()
        {
            IsCarried = true;
            StopAllCoroutines();                        // a dead Mass body grows no shield back
            body.IsolateForOrderedWither(transform);    // losing its prisms must not evaporate it out of turn
            var prisms = BodyPrisms;
            for (int i = 0; i < prisms.Length; i++)
            {
                var hp = prisms[i];
                if (!hp || hp.destroyed) continue;
                body.RemoveHealthBlock(hp);
                hp.transform.SetParent(transform, true);
                PrismSway.Clear(hp);
            }
            if (!_limbLongGone)
            {
                body.ForceWither();
                return;
            }
            body.gameObject.SetActive(false);
            Destroy(body.gameObject);
        }

        /// <summary>The body it was part of has stopped, or has taken another shape: its prisms stay where they are as
        /// the cell's mass, a sting still a sting, and the empty root goes once its limb has faded.</summary>
        public void LayDown()
        {
            if (!IsCarried) return;
            IsCarried = false;
            _laidDown = true;
            Colony = null;
            LeaveSkeleton();
            // it was filed where it was born and has swum since: file it where it lies, so grazers find it there
            var prisms = BodyPrisms;
            for (int i = 0; i < prisms.Length; i++)
                if (prisms[i] && !prisms[i].destroyed && prisms[i].SpatialIndexId >= 0)
                    PrismSpatialIndex.Instance?.NotifyCellChanged(prisms[i].SpatialIndexId);
            if (isActiveAndEnabled && gameObject.activeInHierarchy) StartCoroutine(RemoveHusk());
            else Destroy(gameObject);
        }

        IEnumerator WitherHusk(string killerName)
        {
            string by = string.IsNullOrEmpty(killerName) ? nameof(ShapeshifterColony) : killerName;
            var prisms = BodyPrisms;
            if (prisms != null)
                for (int i = 0; i < prisms.Length; i++)
                {
                    var hp = prisms[i];
                    if (hp && !hp.destroyed) hp.Consume(transform, domain, by, true, true);
                }

            // The spindle evaporates when its last prism has gone (or at once, when it had none left to lose);
            // a bounded wait, so a stalled fade never leaves a husk standing.
            if (body && !HasLiveBodyPrisms) body.ForceWither();
            yield return RemoveHusk();
        }

        IEnumerator RemoveHusk()
        {
            float deadline = Time.time + 5f;
            while (Time.time < deadline && GetComponentInChildren<Spindle>(true))
                yield return null;
            Destroy(gameObject);
        }

        protected override void OnDestroy()
        {
            _body?.Dispose();
            base.OnDestroy();
        }
    }
}
