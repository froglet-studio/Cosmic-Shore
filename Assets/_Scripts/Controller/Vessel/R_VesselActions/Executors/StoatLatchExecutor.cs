using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's NECK LATCH, its Charge ability (Yash, 2026-12-09/10; tuning: <see cref="StoatLatchConfigSO"/>; record:
    /// <c>R_VesselActions/STOAT_LATCH.md</c>). Left trigger: the Stoat lunges at the prey nearest the line of the black
    /// hole reticle (the middle of the screen with the right stick at rest; Garrett via Yash, 2026-12-19), bites and lets go. A creature dies into the Stoat's mouth and leaves its heart
    /// (<see cref="Fauna.Predated(string, Transform)"/>). A rival loses one petal of every element, a scored
    /// <see cref="CombatHitClass.Debuff"/> hit under <see cref="ElementalDebuffSources.VesselContact"/>: it is never
    /// killed, moved, held or slowed (PvP is petals only, LOCKED). <b>Charge 5, Big Game</b>: small creatures are passed
    /// over and the latch takes a bite out of a giant (<see cref="IGiantBody"/>).
    ///
    /// <para><b>Who does what.</b> The press reaches every peer (the action handler's replicated path). Every peer lets go
    /// of the swing. Only the machine that simulates this hull (its owner; the server for an AI seat) aims and flies the
    /// lunge: the aim is the middle of ITS screen (an autopilot's nose), which no other machine has. On arrival that
    /// machine resolves the bite, itself when it also simulates the prey, otherwise through
    /// <see cref="StoatLatchNetworkRelay"/>.</para>
    ///
    /// <para><b>The lunge moves only the Stoat.</b> The hull is flown straight at where the prey is now, its ribbon laid
    /// all the way, and leaves along the lunge's line at the speed it had before. Nothing about it touches the prey.</para>
    /// </summary>
    public sealed partial class StoatLatchExecutor : ShipActionExecutorBase
    {
        [Header("Config")]
        [Tooltip("Every number of the latch: the aim, the lunge, the rival's price, Big Game, the ring, the autopilot, the audio slots.")]
        [SerializeField] StoatLatchConfigSO config;

        [Tooltip("The relay on the hull's root that carries a bite to the machine that simulates the prey, and a rival's " +
                 "bite to every peer. Found on the hull's root when unset.")]
        [SerializeField] StoatLatchNetworkRelay relay;

        static readonly Element[] BiteElements = { Element.Charge, Element.Mass, Element.Space, Element.Time };
        static readonly List<ShipActionSO> s_bindScratch = new();

        /// <summary>What the aim holds: one prey and the point on it the lunge flies at.</summary>
        struct Lock
        {
            public StoatLatchMath.Prey Prey;
            public Fauna Creature;          // Creature: the creature; Giant: the giant's anchor
            public IGiantBody Giant;
            public VesselStatus Rival;
            public Vector3 Point;           // world, this frame
            public Vector3 GiantOffset;     // Giant: Point - BodyCentre, held through the lunge
            public float Cos;               // how near the aim ray, for the ring
            public float BodyRadius;

            public Object Identity => Prey == StoatLatchMath.Prey.Rival ? Rival : Creature;
        }

        IVesselStatus _status;
        StoatSlingExecutor _sling;
        bool _resolvedSiblings;
        StoatLatchRing _ring;

        Lock _aim;
        Object _ringOn;
        float _aimSince;

        bool _lunging;
        Lock _prey;
        Vector3 _flightPosition, _heading;
        float _lungeStartedAt, _engineSpeedBefore;
        bool _wasStationary;
        float _cooledAt = float.NegativeInfinity;
        float _aiLastLatchAt = float.NegativeInfinity;
        InputEvents? _boundInput;

        public StoatLatchConfigSO Config => config;
        /// <summary>True while the lunge is flying (the hull's simulating machine).</summary>
        public bool IsLunging => _lunging;
        /// <summary>True while a prey is in the cone (the hull's simulating machine).</summary>
        public bool HasLock => _aim.Prey != StoatLatchMath.Prey.None;
        /// <summary>The cooldown as a fill for the HUD: 0 at the bite, 1 when LT will jump again.</summary>
        public float Ready01 => config ? StoatLatchMath.Ready01(Time.time, _cooledAt, config.Cooldown) : 1f;
        bool Cooling => Time.time < _cooledAt;

        public override void Initialize(IVesselStatus shipStatus)
        {
            EndLunge(bit: false, cool: false);
            _status = shipStatus;
            _aim = default;
            _cooledAt = float.NegativeInfinity;
            _aiLastLatchAt = float.NegativeInfinity;
            _boundInput = null;
            _resolvedSiblings = false;
            if (!relay && shipStatus is Component root) relay = root.GetComponentInChildren<StoatLatchNetworkRelay>(true);
            if (config == null)
                CSDebug.LogError($"[Stoat] {name}: StoatLatchExecutor has no StoatLatchConfig - LT will latch nothing. " +
                                 "Wire Assets/_SO_Assets/VesselActions/Stoat/StoatLatchConfig.asset on the prefab.");
            else if (_ring == null && config.RingMaterial) _ring = new StoatLatchRing(config.RingMaterial);
        }

        /// <summary>The person flying this hull on this machine: no AI seat, no autopilot, the local owner.</summary>
        bool IsLocalHumanPilot => _status != null && _status.Player != null && _status.IsLocalUser &&
                                  !_status.IsInitializedAsAI && !Autopilot;

        bool Autopilot => _status != null && _status.AIPilot && _status.AutoPilotEnabled;

        // ------------------------------------------------------------------ the press

        /// <summary>LT pressed. Every peer runs it (the replicated press): each lets go of the swing; the hull's simulating
        /// machine lunges at what its aim holds. Nothing in the cone, the latch cooling or a lunge already flying: nothing.</summary>
        public void Press()
        {
            if (config == null || _status == null || _status.Player == null) return;
            bool simulatesHull = MantaStingActionExecutor.IsSimAuthority(_status);
            if (simulatesHull)
            {
                // The Lookout's view is up on this machine: its own press starts the bite (StoatLatchExecutor.Hunt.cs).
                if (_huntViewUp) return;
                bool hunt = HuntPressArmed;
                if (_lunging || (Cooling && !(hunt && _huntIgnoresCooldown))) return;
                // The aim is one frame old at most; an autopilot's press and a person's both read it here. A hunt's
                // press keeps the aim the hunt just took.
                if (!HasLock && !hunt) UpdateAim();
                if (!HasLock) return;
                if (!hunt) _huntLungeSeconds = 0f;
            }
            LetGoOfSwing();
            if (simulatesHull) BeginLunge();
        }

        /// <summary>
        /// LT during a swing lets go of the swing first (Yash, 2026-12-10). The ONE call into the swing: its own public
        /// <see cref="StoatSlingExecutor.ReleaseAll"/> (the trigger lets go and the holes collapse without a fling), on
        /// every peer. Nothing else of the swing's is read or written here.
        /// </summary>
        void LetGoOfSwing()
        {
            ResolveSling();
            if (!_sling || !_sling.IsSwingUp) return;
            _sling.ReleaseAll();
        }

        /// <summary>The sibling swing, found once on the registry (the swing's own reticle and its let-go).</summary>
        void ResolveSling()
        {
            if (_resolvedSiblings) return;
            _resolvedSiblings = true;
            if (TryGetComponent<ActionExecutorRegistry>(out var registry)) _sling = registry.Get<StoatSlingExecutor>();
        }

        // ------------------------------------------------------------------ the frame

        void Update()
        {
            if (config == null || _status == null || _status.Player == null) return;
            if (!MantaStingActionExecutor.IsSimAuthority(_status))
            {
                HideRing();
                return;
            }
            if (_lunging)
            {
                StepLunge(Time.deltaTime);
                HideRing();
                return;
            }
            // The Lookout's view is up: the hunt aims and draws its own rings, and the autopilot presses nothing.
            if (_huntViewUp)
            {
                HideRing();
                return;
            }
            bool human = IsLocalHumanPilot, autopilot = Autopilot;
            if (!human && !autopilot)
            {
                _aim = default;
                HideRing();
                return;
            }
            UpdateAim();
            if (human) TickRing();
            else HideRing();
            if (autopilot) AutopilotLatch();
        }

        // ------------------------------------------------------------------ the aim

        /// <summary>
        /// The aim ray: from the pilot's camera, along the middle of the screen turned toward the black hole reticle, by how
        /// far the stick is pushed (at full tilt it passes through the reticle even while the camera trails a swing)
        /// (Garrett via Yash, 2026-12-19: one reticle aims the hole and the bite; <see cref="StoatLatchMath.ReticleAxis"/>,
        /// <see cref="StoatLatchConfigSO.ReticleShare"/>). With the right stick at rest the reticle is on the nose and the
        /// ray is the middle of the screen, as before. An autopilot has no reticle: its nose.
        /// </summary>
        void AimRay(out Vector3 origin, out Vector3 forward, out Vector3 up)
        {
            var hull = _status.Transform;
            if (IsLocalHumanPilot)
            {
                var cam = ResolveCamera();
                if (cam)
                {
                    var t = cam.transform;
                    origin = t.position;
                    forward = t.forward;
                    up = t.up;
                    ResolveSling();
                    if (_sling && _sling.TryGetPilotAim(out var reticle, out float tilt))
                        forward = StoatLatchMath.ReticleAxis(origin, forward, reticle, tilt, config.ReticleShare);
                    return;
                }
            }
            origin = hull.position;
            forward = hull.forward;
            up = hull.up;
        }

        static Camera ResolveCamera()
        {
            var manager = CameraManager.Instance;
            if (manager && manager.GetActiveController() is CustomCameraController controller && controller.Camera)
                return controller.Camera;
            return Camera.main;
        }

        /// <summary>
        /// One pass, no allocation, no physics query: the nearest cell's creatures (or, at Charge 5, its giants' body
        /// spheres, never their members) and the rival hulls, each scored against the aim; the lowest score is the lock.
        /// </summary>
        void UpdateAim()
        {
            var hull = _status.Transform;
            if (!hull) { _aim = default; return; }
            AimRay(out var origin, out var forward, out _);
            SetAim(Sweep(origin, forward, hull.position, config.Range(_status), config.CosCone, null));
        }

        void SetAim(in Lock best)
        {
            if (best.Identity != _aim.Identity) _aimSince = Time.time;
            _aim = best;
        }

        /// <summary>
        /// The pass itself, for any ray, range and cone (the latch's own aim; the Lookout's reticle and its whole-screen
        /// pass). Returns the lowest score; every candidate that passed is also added to <paramref name="marks"/> when a
        /// list is given.
        /// </summary>
        Lock Sweep(Vector3 origin, Vector3 forward, Vector3 at, float range, float cosCone, List<HuntMark> marks)
        {
            float weight = config.AngleWeight;
            bool bigGame = config.BigGame(_status), spare = config.SpareSmallFaunaOnBigGame;
            bool creatures = StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, bigGame, spare);
            bool giants = StoatLatchMath.Hunts(StoatLatchMath.Prey.Giant, bigGame, spare);

            Lock best = default;
            float bestScore = float.PositiveInfinity;

            var cell = Cell.FindNearestActiveCell(at);
            if (cell)
            {
                var live = cell.LiveFauna;
                for (int i = 0; i < live.Count; i++)
                {
                    var f = live[i];
                    if (!f || !f.isActiveAndEnabled || f.IsDying) continue;
                    if (f is IGiantBody body)
                    {
                        if (!giants || !body.IsGiant || body.LiveMembers <= 0) continue;
                        Vector3 centre = body.BodyCentre;
                        if (!StoatLatchMath.Score(origin, forward, at, centre, body.BodyRadius, range, cosCone, weight,
                                out float gs, out var gp, out float gc)) continue;
                        marks?.Add(new HuntMark { Prey = StoatLatchMath.Prey.Giant, Point = centre, Radius = body.BodyRadius });
                        if (gs >= bestScore) continue;
                        bestScore = gs;
                        best = new Lock
                        {
                            Prey = StoatLatchMath.Prey.Giant, Creature = f, Giant = body, Point = gp, GiantOffset = gp - centre,
                            Cos = gc, BodyRadius = config.RingHullRadius,
                        };
                        continue;
                    }
                    if (!creatures || !IsSmallPrey(f)) continue;
                    if (!StoatLatchMath.Score(origin, forward, at, f.PossessionNestPoint, 0f, range, cosCone, weight,
                            out float s, out var p, out float c)) continue;
                    marks?.Add(new HuntMark
                    {
                        Prey = StoatLatchMath.Prey.Creature, Point = p,
                        Radius = Mathf.Max(config.RingMinRadius, f.PossessionBodyRadius * config.RingBodyScale),
                    });
                    if (s >= bestScore) continue;
                    bestScore = s;
                    best = new Lock { Prey = StoatLatchMath.Prey.Creature, Creature = f, Point = p, Cos = c, BodyRadius = f.PossessionBodyRadius };
                }
            }

            var vessels = VesselStatus.Live;
            for (int i = 0; i < vessels.Count; i++)
            {
                var v = vessels[i];
                if (!v || !IsRival(v)) continue;
                if (!StoatLatchMath.Score(origin, forward, at, v.transform.position, 0f, range, cosCone, weight,
                        out float s, out var p, out float c)) continue;
                marks?.Add(new HuntMark { Prey = StoatLatchMath.Prey.Rival, Point = p, Radius = config.RingHullRadius });
                if (s >= bestScore) continue;
                bestScore = s;
                best = new Lock { Prey = StoatLatchMath.Prey.Rival, Rival = v, Point = p, Cos = c, BodyRadius = config.RingHullRadius };
            }
            return best;
        }

        /// <summary>One creature with its own heart that the latch can kill: alive, past its spawn grace, and not the
        /// heartless anchor of a population (a swarm, a substrate school, a builder colony), which nothing eats whole.</summary>
        static bool IsSmallPrey(Fauna f) =>
            !f.IsPredationImmune && f is not IMacroPopulation && f is not BuilderColonyFauna;

        bool IsRival(VesselStatus other)
        {
            IVesselStatus theirs = other;
            bool isSelf = _status is Component self && self && self.transform == other.transform;
            bool known = theirs.Player != null && _status.Player != null;
            return StoatLatchMath.IsRival(isSelf, known, known ? theirs.Domain : Domains.Blue, known ? _status.Domain : Domains.Blue);
        }

        // ------------------------------------------------------------------ the lock ring

        void TickRing()
        {
            if (_ring == null) return;
            if (!HasLock)
            {
                HideRing();
                return;
            }
            var set = PrismLit.ColorSet;
            Color colour = !set ? Color.white
                : _aim.Prey == StoatLatchMath.Prey.Rival ? set.GetDangerSignalColor() : set.GetDomainSignalColor(_status.Domain);
            colour.a = config.RingAlpha;
            float radius = _aim.Prey == StoatLatchMath.Prey.Creature
                ? Mathf.Max(config.RingMinRadius, _aim.BodyRadius * config.RingBodyScale)
                : config.RingHullRadius;
            radius *= Mathf.Lerp(config.RingLooseScale, 1f, StoatLatchMath.Centred01(_aim.Cos, config.CosCone));
            AimRay(out _, out var forward, out var up);
            _ring.Show(_aim.Point, forward, up, radius, config.RingTube, colour, Cooling, config.RingDashes,
                       config.RingSpinDegrees, Time.deltaTime);
            if (_aim.Identity != _ringOn)
            {
                _ringOn = _aim.Identity;
                PlayOneShot(config.RingEvent, _aim.Point);
            }
        }

        void HideRing()
        {
            _ring?.Hide();
            _ringOn = null;
        }

        // ------------------------------------------------------------------ the lunge (the hull's simulating machine)

        void BeginLunge()
        {
            var hull = _status.Transform;
            var transformer = _status.VesselTransformer;
            if (!hull || !transformer) return;
            _prey = _aim;
            _lunging = true;
            _lungeStartedAt = Time.time;
            // A hunt's lunge may fly longer than a latch's (the Lookout bites from any range in view).
            _lungeMaxSeconds = _huntLungeSeconds > 0f ? _huntLungeSeconds : config.JumpMaxSeconds;
            _huntLungeSeconds = 0f;
            _huntArmedUntil = float.NegativeInfinity;
            _flightPosition = hull.position;
            _heading = hull.forward;
            // The engine's own speed (the flight-clock warp taken out), so the Stoat leaves at what it flew before.
            _engineSpeedBefore = Mathf.Max(0f, _status.Speed / Mathf.Max(1f, transformer.FlightTimeScale));
            _wasStationary = _status.IsStationary;
            _status.IsStationary = true;   // the transformer stands down; this flies the hull until the bite
            PlayOneShot(config.LungeEvent, hull.position);
            CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] latch: lunge at a {_prey.Prey}, {(_prey.Point - hull.position).magnitude:F0} u");
        }

        /// <summary>Where the prey is NOW, or false when it is gone (dead, despawned).</summary>
        bool PreyPoint(ref Lock prey)
        {
            switch (prey.Prey)
            {
                case StoatLatchMath.Prey.Creature:
                    if (!prey.Creature || prey.Creature.IsDying) return false;
                    prey.Point = prey.Creature.PossessionNestPoint;
                    return true;
                case StoatLatchMath.Prey.Giant:
                    if (!prey.Creature || prey.Giant == null || !prey.Giant.IsGiant || prey.Giant.LiveMembers <= 0) return false;
                    prey.Point = prey.Giant.BodyCentre + prey.GiantOffset;
                    return true;
                case StoatLatchMath.Prey.Rival:
                    if (!prey.Rival) return false;
                    prey.Point = prey.Rival.transform.position;
                    return true;
                default:
                    return false;
            }
        }

        void StepLunge(float dt)
        {
            var hull = _status.Transform;
            var transformer = _status.VesselTransformer;
            if (!hull || !transformer)
            {
                EndLunge(bit: false, cool: true);
                return;
            }
            bool gone = !PreyPoint(ref _prey);
            if (StoatLatchMath.GivesUp(gone, Time.time - _lungeStartedAt, _lungeMaxSeconds))
            {
                PlayOneShot(config.MissEvent, hull.position);
                EndLunge(bit: false, cool: true);
                return;
            }
            bool arrived = StoatLatchMath.StepLunge(ref _flightPosition, _prey.Point, config.JumpSpeed, dt, config.BiteDistance, ref _heading);
            hull.position = _flightPosition;
            if (SafeLookRotation.TryGet(_heading, out var look, this)) transformer.SetRotationImmediate(look);
            // What the ribbon and every reader of the hull's motion see while the transformer stands down.
            _status.Speed = config.JumpSpeed;
            _status.Course = _heading;
            if (!arrived) return;
            var bitten = _prey;
            EndLunge(bit: true, cool: true);
            Bite(bitten);
        }

        /// <summary>The lunge is over: the transformer takes the hull back on the lunge's line at the speed it had before.</summary>
        void EndLunge(bool bit, bool cool)
        {
            if (!_lunging) return;
            _lunging = false;
            _prey = default;
            if (_status == null) return;
            _status.IsStationary = _wasStationary;
            var transformer = _status.VesselTransformer;
            if (transformer)
            {
                if (SafeLookRotation.TryGet(_heading, out var look, this)) transformer.SetRotationImmediate(look);
                transformer.SetInitialSpeed(_engineSpeedBefore);
            }
            _status.Speed = _engineSpeedBefore;
            if (cool && config) _cooledAt = Time.time + config.Cooldown;
            CSDebug.LogVerbose(CSLogChannel.BlackHole, bit ? "[Stoat] latch: bit" : "[Stoat] latch: gave up");
        }

        // ------------------------------------------------------------------ the bite

        /// <summary>The lunge arrived (the hull's simulating machine): resolve the bite here when this machine also
        /// decides it, otherwise hand it to the relay.</summary>
        void Bite(Lock prey)
        {
            PlayOneShot(config.BiteEvent, prey.Point);
            bool networked = relay && relay.IsNetworked;
            if (prey.Prey == StoatLatchMath.Prey.Rival)
            {
                var victimObject = networked && prey.Rival ? prey.Rival.GetComponentInParent<NetworkObject>() : null;
                if (victimObject && victimObject.IsSpawned) relay.SendRivalBite(victimObject);
                else if (prey.Rival) ApplyRivalBite(prey.Rival);
                return;
            }
            if (FaunaNetworkSync.IsSimAuthority) ResolveFaunaBite(prey.Prey, prey.Point, checkStoatIsNear: false);
            else if (networked) relay.SendFaunaBite(prey.Prey, prey.Point);
        }

        /// <summary>
        /// The bite on a creature or a giant, on the machine that simulates fauna. It bites the prey of that kind nearest
        /// <paramref name="point"/> (within the config's snap), so no creature id crosses the network (a giant's members
        /// have none). A bite that arrived from another machine is checked first: this machine must see the Stoat near the
        /// point, and the kind must be one this Stoat hunts at its replicated Charge. A silenced Stoat kills nothing
        /// (<see cref="Fauna.Predated(string, Transform)"/> refuses it).
        /// </summary>
        public void ResolveFaunaBite(StoatLatchMath.Prey prey, Vector3 point, bool checkStoatIsNear)
        {
            if (config == null || _status == null || _status.Player == null || !FaunaNetworkSync.IsSimAuthority) return;
            var hull = _status.Transform;
            if (!hull) return;
            if (!StoatLatchMath.Hunts(prey, config.BigGame(_status), config.SpareSmallFaunaOnBigGame)) return;
            float tolerance = checkStoatIsNear ? config.BiteTolerance : float.PositiveInfinity;
            float snapSqr = config.BiteSnap * config.BiteSnap;
            var cell = Cell.FindNearestActiveCell(point);
            if (!cell) return;
            string killer = _status.PlayerName;
            var live = cell.LiveFauna;
            Fauna best = null;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < live.Count; i++)
            {
                var f = live[i];
                if (!f || !f.isActiveAndEnabled || f.IsDying) continue;
                float sqr;
                if (prey == StoatLatchMath.Prey.Giant)
                {
                    if (f is not IGiantBody body || !body.IsGiant) continue;
                    float outside = Mathf.Max(0f, (body.BodyCentre - point).magnitude - body.BodyRadius);
                    sqr = outside * outside;
                }
                else
                {
                    if (f is IGiantBody || !IsSmallPrey(f)) continue;
                    sqr = (f.PossessionNestPoint - point).sqrMagnitude;
                }
                if (sqr < bestSqr) { bestSqr = sqr; best = f; }
            }
            if (!best || bestSqr > snapSqr) return;
            if (!StoatLatchMath.BiteAccepted(hull.position, point, point, tolerance, config.BiteSnap)) return;
            if (prey == StoatLatchMath.Prey.Giant)
            {
                var giant = (IGiantBody)best;
                int killed = giant.Bite(point, config.BiteCount(giant), killer, hull);
                CSDebug.LogVerbose(CSLogChannel.BlackHole, $"[Stoat] latch: a bite of {killed} out of {best.name}");
            }
            else best.Predated(killer, hull);
        }

        /// <summary>
        /// The bite on a rival, on EVERY peer (each from the relay; off the network, here): this peer's copy of the rival
        /// loses <see cref="StoatLatchConfigSO.PetalsPerElement"/> whole petals of every element it holds, shed round it
        /// as crystals. Conserved (<see cref="ResourceSystem.AccrueElementalLoss"/> settles whole petals and honours a ward
        /// against <see cref="ElementalDebuffSources.VesselContact"/>). The scored hit is decided once
        /// (<see cref="ReportHit"/>). A silenced Stoat takes nothing and scores nothing.
        /// </summary>
        public void ApplyRivalBite(VesselStatus victimComponent)
        {
            if (config == null || _status == null || !victimComponent || !IsRival(victimComponent)) return;
            if (VesselSilence.IsSilenced(_status)) return;
            IVesselStatus victim = victimComponent;
            var resources = victim.ResourceSystem;
            if (!resources || config.PetalsPerElement <= 0) return;
            ReportHit(victim);
            var at = victimComponent.transform.position;
            var hull = _status.Transform;
            Vector3 away = hull ? at + (at - hull.position) : at + Vector3.up;
            for (int i = 0; i < BiteElements.Length; i++)
            {
                var element = BiteElements[i];
                int petals = resources.AccrueElementalLoss(element, config.PetalsPerElement * ResourceSystem.PetalNormalized,
                    ElementalDebuffSources.VesselContact);
                if (petals > 0)
                    ElementalCrystalEjector.ShedOntoSphere(at, 4f, away, 80f, element, petals, config.ShedSpeed, victim.PlayerName);
            }
        }

        /// <summary>
        /// The rival bite as a SCORED HIT (SILENCE.md: a scored hit and a petal theft are one event), decided on exactly one
        /// machine, the one that owns this Stoat: admitted through <see cref="CombatHitDrain.TryAdmitPetals"/> as a
        /// <see cref="CombatHitClass.Debuff"/> priced in the petals the bite takes, then raised on the channel StatsManager
        /// scores. A warded rival is neither scored on nor robbed.
        /// </summary>
        void ReportHit(IVesselStatus victim)
        {
            if (!ElementalTransfer.IsDecidedHere(_status)) return;
            if (_status.Player is { IsNetworkOwner: false }) return;
            float petals = config.PetalsPerElement * BiteElements.Length;
            if (!CombatHitDrain.TryAdmitPetals(victim, _status, CombatHitClass.Debuff, config.HitCooldownSeconds,
                    ElementalDebuffSources.VesselContact, petals))
                return;
            config.OnCombatHitLanded.Raise(new CombatHitStats
            {
                ShooterName = _status.PlayerName,
                VictimName = victim.PlayerName,
                HitClass = CombatHitClass.Debuff,
            });
        }

        // ------------------------------------------------------------------ the autopilot

        /// <summary>
        /// The latch an autopilot presses (input only, the same LT through the replicated path). Its aim ray is its nose:
        /// it presses once a prey has stayed in the cone for <c>aiNoticeSeconds</c> and sits inside the tighter cone it
        /// accepts. Belief only; nothing here touches its stick. The hull's simulating machine only.
        /// </summary>
        void AutopilotLatch()
        {
            if (!HasLock || Cooling || Time.time - _aiLastLatchAt < config.AiLatchIntervalSeconds) return;
            if (!StoatLatchMath.AutopilotPresses(Time.time - _aimSince, config.AiNoticeSeconds, _aim.Cos, config.AiCosAccept)) return;
            var handler = _status.ActionHandler;
            if (!handler || !ResolveBoundInput(handler, out var ie)) return;
            _aiLastLatchAt = Time.time;
            handler.PerformShipControllerActionsReplicated(ie);
            handler.StopShipControllerActionsReplicated(ie);
        }

        /// <summary>Which input event the latch is bound to on THIS vessel, read off the binding maps and retried until it
        /// succeeds (they fill after executors initialize, vessel rule 6).</summary>
        bool ResolveBoundInput(R_VesselActionHandler handler, out InputEvents ie)
        {
            if (_boundInput.HasValue) { ie = _boundInput.Value; return true; }
            foreach (InputEvents candidate in System.Enum.GetValues(typeof(InputEvents)))
            {
                s_bindScratch.Clear();
                handler.CollectBoundActions(candidate, s_bindScratch);
                foreach (var action in s_bindScratch)
                    if (action is StoatLatchActionSO)
                    {
                        _boundInput = candidate;
                        s_bindScratch.Clear();
                        ie = candidate;
                        return true;
                    }
            }
            s_bindScratch.Clear();
            ie = default;
            return false;
        }

        void PlayOneShot(EventReference reference, Vector3 at)
        {
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlayVesselSFXEvent(reference, at, _status);
        }

        // A vessel swap or despawn ends a lunge in flight (the hull is handed back un-held) and hides the ring.
        void OnDisable()
        {
            EndLunge(bit: false, cool: false);
            _aim = default;
            HideRing();
            _boundInput = null;
        }

        void OnDestroy()
        {
            _ring?.Dispose();
            _ring = null;
        }
    }
}
