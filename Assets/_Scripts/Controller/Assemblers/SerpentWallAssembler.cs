using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using Unity.Profiling;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Serpent's seed wall: the MASS ability (design: R_VesselActions/SERPENT_SEED_WALL.md).
    ///
    /// Lives on the SEED, a trail prism left behind by the cloak or by the stopped stance. For as
    /// long as the wall is ACTIVE (<see cref="IsActive"/>) it STEALS FROM ITS EDGE: every
    /// <see cref="SeedWallActionSO.StealSweepInterval"/> it runs one sweep
    /// (<see cref="SerpentWallStealPlanner"/>) that pairs the open sites next to its bricks with
    /// the loose prisms in reach of them and pulls each into its site, reshaping it into a 2:1
    /// brick. So the wall grows toward the mass around it, along a trail it is eating, rather
    /// than as a uniform disc. It never finishes: a brick that is shot out reopens its site. An
    /// opponent's prism is stolen when it lands. Destroying the seed ends the wall: a seed shot the
    /// moment it is laid grows nothing.
    ///
    /// <para><b>Two kinds of wall, one rule for ending.</b> The CLOAK's seed is super-shielded and
    /// its wall outlives the cloak: it is active until that super-shield is broken. The STANCE's
    /// seed is never super-shielded (Garrett, 2026-10-13: the super-shield is the cloak's alone);
    /// its wall is HELD, active while the Serpent stays stopped, and <see cref="ReleaseHold"/>
    /// ends it when the Serpent flies again. Either way an ended wall stands where it is, stops
    /// stealing and stops answering crystals.</para>
    ///
    /// <para><b>Eating its own trail refuels the Serpent.</b> Each of the owner's own trail prisms
    /// that lands is reported to the owner's <see cref="ConsumeBoostActionExecutor"/>
    /// (<see cref="Snapshot.Fuel"/>), which turns the building time into fuel pellets - the only
    /// refill the tank has (R_VesselActions/SERPENT_FUEL_PELLETS.md).</para>
    ///
    /// <para><b>Space is the wall's reach</b>, read live each sweep: the steal radius scales with
    /// the owner's Space multiplier, and the Space upgrade lets the wall take an opponent's
    /// SHIELDED prisms (without it they are left alone; super-shielded prisms never move).</para>
    ///
    /// <para><b>Cost: constant batches, whatever the wall's size</b> (2026-12-08). The filled sites, the edge,
    /// the edge's chunks and Lockdown's closed holes are kept incrementally by <see cref="SerpentWallEdgePool"/>.
    /// A sweep visits a few CHUNKS of the edge (<see cref="SeedWallActionSO.EdgeChunkSites"/> sites a side), one
    /// spatial query each, sized by the chunk and the steal radius: the hot chunks first (where the wall just grew,
    /// lost a brick, or the Serpent's skimmer passed: <see cref="WakeWallsOf"/>), then a few round-robin. Per frame:
    /// the prisms still in flight, a few standing bricks checked for loss, and the shared budgets of the shield
    /// ripple and the panels. (Until 2026-12-08 one query covered the whole wall, its edge was rebuilt from every
    /// brick each sweep and Lockdown re-scanned every brick on each landing, so a big wall broke the frame.)</para>
    ///
    /// <para><b>The wall's SIZE is snapshotted at placement</b> (<see cref="Snapshot"/>): brick
    /// size and spacing from the Mass level. A wall keeps the size it was born with even if the
    /// pilot's Mass moves afterwards.</para>
    ///
    /// <para><b>Omni crystals</b> (<see cref="SerpentWallShieldByCrystalEffectSO"/>, omni only since
    /// 2026-12-09; elemental crystals no longer shield) draw a beam from the crystal to the seed of every active wall the collecting
    /// Serpent owns and ripple a shield through each wall, ring by ring, in slow motion: ring r
    /// comes due r x <see cref="SeedWallActionSO.ShieldRippleStep"/> after the crystal, and at most
    /// <see cref="SeedWallActionSO.ShieldsPerFrame"/> bricks go up in a frame across every wall. That
    /// is all a crystal does.</para>
    ///
    /// <para><b>Lockdown</b> (the Mass upgrade, Garrett 2026-10-29): while it is active, every
    /// square hole whose four surrounding bricks have all closed is sealed with a flat danger
    /// panel, a crack's width short of the shields around it. Whether a hole is closed is decided
    /// once, as its fourth brick lands (taken from the edge pool); when the upgrade comes on every
    /// hole already closed is queued once, and the queue is sealed over time, at most
    /// <see cref="SeedWallActionSO.PanelsPerFrame"/> panels a frame across every wall. A panel that
    /// is shot out is found by a round-robin check and its hole queued again.</para>
    ///
    /// <para><b>Multiplayer.</b> Like the legacy wall and the Scarab switch, the wall is rebuilt
    /// independently on every peer from replicated inputs: the cloak press (an AI's too:
    /// <see cref="ShipActionSO.AutopilotPressTravels"/>), the stance's replicated flag, the broadcast
    /// crystal effect, and the owner's REPLICATED Mass and Space levels for its size and reach.
    /// Recruitment reads each peer's own prism set, so two peers can pull different loose prisms
    /// into the same site, exactly as the legacy wall could.</para>
    /// </summary>
    public sealed class SerpentWallAssembler : Assembler
    {
        /// <summary>The shape a wall is born with. Built by SeedAssemblerActionExecutor from the
        /// placing vessel's elemental state, then never changed. Lockdown is NOT part of it: it is
        /// read from the owner's replicated unlock bit at each steal sweep.</summary>
        public struct Snapshot
        {
            public SeedWallActionSO Config;
            public IVesselStatus Owner;
            public Domains Domain;
            public string PlayerName;
            public float ShortSide;
            public float Depth;
            public float MassMultiplier;
            /// <summary>The stopped stance's wall: active, without a super-shield, until
            /// <see cref="ReleaseHold"/>.</summary>
            public bool HeldByStance;
            /// <summary>The owner's fuel pellets. Each of the owner's own trail prisms that lands
            /// in the wall is reported to it: the wall eating the trail is the only thing that
            /// refills the tank (R_VesselActions/SERPENT_FUEL_PELLETS.md). Null = no refill.</summary>
            public ConsumeBoostActionExecutor Fuel;
            /// <summary>The owner's cloak. While it runs, no wall takes a trail prism the owner laid
            /// under it (see <see cref="HiddenUnderCloak"/>). Null = no such rule (a hull without a cloak).</summary>
            public CloakSeedWallActionExecutor Cloak;
        }

        sealed class Member
        {
            public Prism Prism;
            public float BornAt;
            public Vector2Int Site;
            public bool Landed;
            /// <summary>Index in <see cref="_landed"/> while standing, else -1.</summary>
            public int Slot = -1;
        }

        sealed class Panel
        {
            public Prism Prism;
            public float BornAt;
        }

        /// <summary>Every wall whose seed is alive, for the omni-crystal re-shield and the skimmer's wake.</summary>
        public static readonly List<SerpentWallAssembler> Live = new();

        // A prism can belong to one wall at a time; a second wall must not pull it out of the first. A wall's own
        // Lockdown panels are claimed too, so no wall (its own included) eats a panel back as a brick.
        static readonly HashSet<Prism> s_claimed = new();
        static readonly List<Prism> s_scratch = new(64);

        // Per-frame budgets shared by every wall, refilled on the first wall's Update of each frame: the crystal's
        // shield ripple and Lockdown's panels cost the same in a frame however many walls are answering.
        static int s_budgetFrame = -1;
        static int s_shieldBudget;
        static int s_panelBudget;

        static readonly Comparison<Member> ByRing = (a, b) =>
            SerpentWallLattice.Ring(a.Site).CompareTo(SerpentWallLattice.Ring(b.Site));

        Snapshot _shape;
        bool _configured;
        float _pitch;
        float _seedBornAt;
        Vector3 _origin;
        Quaternion _frame;

        Quaternion _toWall;
        float _nextSweepAt;
        bool _growing;
        /// <summary>The steal radius the last sweep used: how near the wall a skimmed prism must be to wake it.</summary>
        float _reach;

        // Members by site: only bricks the wall still holds (a lost brick is removed, its site reopened).
        readonly Dictionary<Vector2Int, Member> _members = new();
        // Filled, edge, edge chunks and Lockdown closure, all kept incrementally.
        readonly SerpentWallEdgePool _pool = new();
        // Members still flying to their site: the only bricks touched every frame.
        readonly List<Member> _inFlight = new();
        // Standing members, checked round-robin for having been shot out.
        readonly List<Member> _landed = new();
        int _lostCursor;

        readonly SerpentWallStealPlanner _planner = new();
        readonly List<Prism> _candidates = new();
        readonly List<Vector3> _candidateLocal = new();
        readonly List<SerpentWallStealPlanner.Claim> _claims = new();
        readonly List<Vector2Int> _batch = new();
        readonly List<Vector2Int> _edgeBatch = new();

        readonly Dictionary<Vector2Int, Panel> _panels = new();
        readonly List<Vector2Int> _panelCells = new();
        int _panelCursor;
        bool _warnedNoChannel;

        // The crystal's shield ripple: every brick in ring order, shielded a few a frame as each ring comes due.
        readonly List<Member> _ripple = new();
        int _rippleCursor;
        float _rippleStartAt;
        bool _rippling;

        bool _locked;
        bool _held;

        public override Prism Prism { get; set; }
        public override Spindle Spindle { get; set; }
        public override int Depth { get; set; }

        public IVesselStatus Owner => _shape.Owner;
        public Snapshot Shape => _shape;

        /// <summary>The seed is alive (not destroyed, not sitting in the pool), the vessel that
        /// laid it still exists, and the seed is either still super-shielded (the cloak's wall) or
        /// still held by the stopped stance. Only an active wall grows and answers a crystal.</summary>
        public bool IsActive => IsSeedAlive && IsOwnerAlive &&
                                (_held || Prism.prismProperties is { IsSuperShielded: true });

        /// <summary>A sweep reads the owner's Space level and upgrade, and a destroyed vessel's
        /// getters throw; <c>?.</c> does not see a destroyed Unity object. A wall whose pilot
        /// left (despawn, disconnect) stops growing and stands, like any ended wall.</summary>
        bool IsOwnerAlive => _shape.Owner is UnityEngine.Object o ? o != null : _shape.Owner != null;

        bool IsSeedAlive =>
            Prism && !Prism.destroyed && Prism.gameObject.activeInHierarchy &&
            Prism.prismProperties != null && Mathf.Approximately(Prism.prismProperties.TimeCreated, _seedBornAt);

        /// <summary>Never: the wall grows for as long as its seed lives.</summary>
        public override bool IsFullyBonded() => false;

        public override GrowthInfo GetGrowthInfo() => new GrowthInfo { CanGrow = false };

        /// <summary>
        /// Fix the wall's shape. Called once, after the seed is chosen and shielded and before
        /// <see cref="StartBonding"/>. A seed that is already a live wall keeps its first shape.
        /// </summary>
        public void Configure(Snapshot shape)
        {
            if (_configured && IsSeedAlive)
            {
                // The stance stopping on a live wall's seed holds that wall too. A wall that comes back to life
                // re-queues its closed holes once: the ones at the seed were skipped while it stood ended.
                bool wasHeld = _held;
                _held |= shape.HeldByStance;
                if (_held && !wasHeld) _pool.QueueAllClosed();
                return;
            }

            Prism = GetComponent<Prism>();
            if (!Prism || shape.Config == null) return;

            _shape = shape;
            _configured = true;
            _pitch = SerpentWallLattice.Pitch(shape.ShortSide);
            _seedBornAt = Prism.prismProperties != null ? Prism.prismProperties.TimeCreated : 0f;
            _origin = Prism.transform.position;
            // The plane the wall is laid in, from the heading the seed was laid on. The seed turns into it: it is
            // site (0, 0) and keeps its long axis on wall y, so a Keel wall's seed stands edge-on to the heading.
            // The cloak's illusion collapses into the seed's pose, whatever it is, so the decoy still ends there.
            _frame = SerpentWallLattice.WallFrame(Prism.transform.rotation, shape.Config.Plane);
            _toWall = Quaternion.Inverse(_frame);
            Prism.transform.rotation = _frame;
            Prism.NotifyPositionChanged();
            ClearState();
            _pool.Reset(shape.Config.EdgeChunkSites);
            _reach = shape.Config.StealRadius * shape.MassMultiplier;
            _held = shape.HeldByStance;

            // The seed is site (0, 0) and keeps its own long axis up; it takes the brick shape too.
            var brick = SerpentWallLattice.BrickScale(shape.ShortSide, shape.Depth);
            Prism.AdmitTargetScale(brick);
            Prism.TargetScale = brick;

            if (!Live.Contains(this)) Live.Add(this);
        }

        public override void StartBonding()
        {
            if (!_configured || !IsActive) return;
            _growing = true;
            _nextSweepAt = Time.time;
        }

        /// <summary>Deliberately nothing. The executor calls this when the cloak ends, and a cloak
        /// wall outlives it: it grows, and answers crystals, until its seed's super-shield is
        /// broken (Garrett, 2026-10-10: "prism walls should continue growing indefinitely"). The
        /// stance's wall ends through <see cref="ReleaseHold"/> instead, so the cloak finishing
        /// while the stance is held cannot end the stance's wall.</summary>
        public override void StopBonding() { }

        /// <summary>The Serpent flies again: a stance wall stops stealing and answering crystals
        /// and stands as it is, exactly like a cloak wall whose super-shield was broken. Bricks
        /// already in flight still land.</summary>
        public void ReleaseHold() => _held = false;

        void OnDisable() => Dissolve();

        void OnDestroy() => Dissolve();

        /// <summary>The seed is gone: release every brick and panel back to the world and leave the roster.
        /// The bricks and panels stay where they are as ordinary prisms.</summary>
        void Dissolve()
        {
            Live.Remove(this);
            foreach (var m in _members.Values)
                if (HasRef(m.Prism)) s_claimed.Remove(m.Prism);
            foreach (var panel in _panels.Values)
                if (HasRef(panel.Prism)) s_claimed.Remove(panel.Prism);
            ClearState();
            _growing = false;
            _configured = false;
            _held = false;
        }

        void ClearState()
        {
            _members.Clear();
            _inFlight.Clear();
            _landed.Clear();
            _lostCursor = 0;
            _panels.Clear();
            _panelCells.Clear();
            _panelCursor = 0;
            _ripple.Clear();
            _rippleCursor = 0;
            _rippling = false;
            _locked = false;
        }

        // Diagnostic markers only (2026-10-31: SerpentWallAssembler.Update was the top self-time in a Serpent Time capture,
        // 4.1 ms avg / 37 ms max over five walls); they change nothing the wall does.
        static readonly ProfilerMarker s_sweepMarker = new("SerpentWall.Sweep");
        static readonly ProfilerMarker s_steerMarker = new("SerpentWall.SteerMembers");
        static readonly ProfilerMarker s_lostMarker = new("SerpentWall.CheckLostBricks");
        static readonly ProfilerMarker s_panelsMarker = new("SerpentWall.LayPanels");
        static readonly ProfilerMarker s_rippleMarker = new("SerpentWall.ShieldRipple");

        void Update()
        {
            if (!_configured) return;

            if (!IsSeedAlive)
            {
                Dissolve();
                Destroy(this);
                return;
            }

            var cfg = _shape.Config;
            if (s_budgetFrame != Time.frameCount)
            {
                s_budgetFrame = Time.frameCount;
                s_shieldBudget = cfg.ShieldsPerFrame;
                s_panelBudget = cfg.PanelsPerFrame;
            }

            bool active = IsActive;
            if (_growing && !active) _growing = false;

            if (Time.time >= _nextSweepAt)
            {
                _nextSweepAt = Time.time + cfg.StealSweepInterval;
                // Lockdown follows the owner's upgrade: on, every closed hole is queued once and sealed over
                // time; off, no new panels (the ones laid stay as ordinary prisms).
                bool lockdown = LockdownActive();
                if (lockdown != _locked)
                {
                    _locked = lockdown;
                    _pool.SetSealing(lockdown);
                }
                using (s_sweepMarker.Auto())
                {
                    if (_growing) Sweep();
                    CheckLostPanels();
                }
            }

            // An ended wall steals nothing, but still lets go of bricks that were shot out, so they do not stay
            // claimed (and out of every other wall's reach) until its seed dies.
            using (s_lostMarker.Auto()) CheckLostBricks();

            if (_locked)
                using (s_panelsMarker.Auto()) LayQueuedPanels(active);

            if (_rippling)
                using (s_rippleMarker.Auto()) AdvanceRipple(active);

            using (s_steerMarker.Auto()) SteerMembers();
        }

        // ---------------- Growth ----------------

        /// <summary>
        /// One steal sweep over a constant batch of the edge: the hot chunks first (where the wall just grew, lost
        /// a brick, or was skimmed past), then a few more round-robin. Each chunk is one spatial query, sized by the
        /// chunk and the steal radius, never by the wall; the planner pairs that chunk's edge sites with the loose
        /// prisms in reach and creeps on from the bricks it places, as many waves as before.
        /// </summary>
        void Sweep()
        {
            var index = PrismSpatialIndex.EnsureInstance();
            if (index == null || !index.IsAvailable) return;

            var cfg = _shape.Config;
            // The REPLICATED level: every peer grows its own copy of this wall, and the owner's local level is
            // known on the owner alone, so a remote copy reached as far as its replica's level said.
            float space = ElementalScaling.ReplicatedMultiplier(_shape.Owner, Element.Space,
                atFull: cfg.SpaceStealRadiusMultiplierAtFull, minMul: cfg.MinSpaceStealRadiusMultiplier);
            float radius = cfg.StealRadius * _shape.MassMultiplier * space;
            _reach = radius;
            var abilities = IsOwnerAlive ? _shape.Owner.ElementalAbilityHandler : null;   // a destroyed owner is not null to ?.
            bool takeShielded = abilities && abilities.IsUpgradeActive(Element.Space);

            // Every edge site of a chunk lies within its half-diagonal of the chunk's centre.
            float queryRadius = _pool.ChunkSites * 0.5f * _pitch * 1.4143f + radius;
            int claimsLeft = cfg.MaxStealsPerSweep;

            _pool.NextBatch(cfg.HotChunksPerSweep, cfg.ColdChunksPerSweep, _batch);
            foreach (var chunk in _batch)
            {
                if (claimsLeft <= 0) break;
                if (_pool.EdgesIn(chunk, _edgeBatch) == 0) continue;

                Vector2 c = _pool.ChunkCentreSites(chunk) * _pitch;
                Vector3 centre = _origin + _frame * new Vector3(c.x, c.y, 0f);
                int n = index.QuerySphere(centre, queryRadius, s_scratch);
                _candidates.Clear();
                _candidateLocal.Clear();
                for (int i = 0; i < n; i++)
                {
                    var p = s_scratch[i];
                    // Claimed first: the wall's own bricks and panels fill most of every query, and a hash lookup
                    // costs less than the transform read the plane test needs.
                    if (!p || s_claimed.Contains(p)) continue;
                    // The plane test next: most other hits lie off the wall's slab, and IsRecruitable's component
                    // lookups were the sweep's cost (4.1 ms a frame, Serpent Time 2026-10-29).
                    Vector3 local = _toWall * (p.transform.position - _origin);
                    if (Mathf.Abs(local.z) > radius) continue;
                    if (!IsRecruitable(p, takeShielded)) continue;
                    _candidates.Add(p);
                    _candidateLocal.Add(local);
                }
                if (_candidates.Count == 0) continue;

                _planner.PlanFromEdge(_pool.Filled, _edgeBatch, _candidateLocal, _pitch, radius,
                    claimsLeft, cfg.StealWavesPerSweep, _claims);
                foreach (var claim in _claims)
                    Recruit(claim.Site, _candidates[claim.Candidate]);
                claimsLeft -= _claims.Count;
            }
        }

        void Recruit(Vector2Int site, Prism prism)
        {
            if (!_pool.Fill(site)) return;
            s_claimed.Add(prism);
            var brick = SerpentWallLattice.BrickScale(_shape.ShortSide, _shape.Depth);
            prism.AdmitTargetScale(brick);
            prism.TargetScale = brick;

            var member = new Member
            {
                Prism = prism,
                BornAt = prism.prismProperties != null ? prism.prismProperties.TimeCreated : 0f,
                Site = site,
                Landed = false,
            };
            _members[site] = member;
            _inFlight.Add(member);
        }

        /// <summary>A constant number of standing bricks a frame, round-robin: one that was shot out (destroyed,
        /// or returned to the pool) reopens its site as edge, which wakes its chunk. A pooled prism REUSED before
        /// its turn comes is not caught: <c>TimeCreated</c> is stamped in <c>Prism.Awake</c> only
        /// (BACKLOG.md, Seed Wall rows).</summary>
        void CheckLostBricks()
        {
            int checks = Mathf.Min(_shape.Config.LostBrickChecksPerFrame, _landed.Count);
            for (int k = 0; k < checks && _landed.Count > 0; k++)
            {
                if (_lostCursor >= _landed.Count) _lostCursor = 0;
                var m = _landed[_lostCursor];
                if (IsAlive(m.Prism, m.BornAt)) _lostCursor++;
                else Release(m);   // swap-removes: the next brick takes this slot
            }
        }

        /// <summary>The member still holds a reference, even to a destroyed prism: Unity's
        /// <c>if (prism)</c> is false for a destroyed object, which used to skip its release and
        /// leave its site filled.</summary>
        static bool HasRef(Prism p) => (object)p != null;

        void Release(Member m)
        {
            if (HasRef(m.Prism)) s_claimed.Remove(m.Prism);
            if (_members.TryGetValue(m.Site, out var held) && held == m) _members.Remove(m.Site);
            _pool.Unfill(m.Site);
            if (m.Slot >= 0)
            {
                int last = _landed.Count - 1;
                var moved = _landed[last];
                _landed[m.Slot] = moved;
                moved.Slot = m.Slot;
                _landed.RemoveAt(last);
                m.Slot = -1;
            }
            m.Prism = null;
            m.Landed = false;
        }

        /// <summary>
        /// Loose mass the wall may take: not a seed or anyone's super-shielded armour, not a
        /// creature, not already another wall's. An opponent's SHIELDED prism only with the Space
        /// upgrade (<paramref name="takeShielded"/>); the Serpent's own shielded prisms are its own.
        /// Cheap field tests first, the component lookups last: this runs on every prism a sweep's query finds.
        /// </summary>
        bool IsRecruitable(Prism p, bool takeShielded)
        {
            if (!p || p == Prism || p.destroyed || !p.IsCreationComplete) return false;
            if (s_claimed.Contains(p)) return false;
            // A creature's body is not loose mass: pulling it into a wall would dismember a
            // lifeform, which the ecology law forbids a vessel to do by accident.
            if (p is HealthPrism) return false;
            var props = p.prismProperties;
            if (props == null || props.IsSuperShielded) return false;   // seeds and armour stay put
            if (props.IsShielded && !takeShielded && p.Domain != _shape.Domain) return false;
            // An Ark's hull is a ship, not loose mass: a wall seeded beside one would strip its plating (the hull is
            // own-domain, unshielded prism mass, which is exactly what the wall recruits). Hull prisms ride the Ark's
            // transform (or its model's), so the parent chain names it. No Ark enabled, no walk: Ark.Live holds
            // every enabled one.
            if (Ark.Live.Count > 0 && p.transform.parent && p.GetComponentInParent<Ark>()) return false;
            if (p.TryGetComponent<SerpentWallAssembler>(out var wall) && wall.IsActive) return false;
            if (HiddenUnderCloak(p)) return false;
            return true;
        }

        /// <summary>
        /// A trail prism the owner laid under a cloak that is still running. The wall stands along the heading
        /// (Keel / Wings), so the cloaked Serpent flying straight on lays its hidden trail in the wall's plane;
        /// taking it would grow the decoy's wall forward toward the real Serpent and show an opponent both that
        /// the "stopped" Serpent is a decoy and where the real one went. Held back, the cloak's wall grows only
        /// along the trail behind the seed, exactly as a stopped Serpent's stance wall does, until the cloak ends
        /// and the real hull is back in sight; then the wall takes that trail like any other.
        /// </summary>
        bool HiddenUnderCloak(Prism p)
        {
            var cloak = _shape.Cloak;
            return cloak && cloak.LaidUnderCloak(p);
        }

        void SteerMembers()
        {
            if (_inFlight.Count == 0) return;
            float dt = Time.deltaTime;
            var cfg = _shape.Config;

            for (int i = _inFlight.Count - 1; i >= 0; i--)
            {
                var m = _inFlight[i];
                if (!m.Prism || !IsAlive(m.Prism, m.BornAt))
                {
                    // Shot down in flight, or returned to the pool: the site is edge again.
                    Release(m);
                    RemoveInFlight(i);
                    continue;
                }

                var t = m.Prism.transform;
                Vector3 target = SitePosition(m.Site);
                Quaternion rot = SiteRotation(m.Site);
                bool own = m.Prism.Domain == _shape.Domain;
                float speed = own ? cfg.OwnPullSpeed : cfg.OpponentPullSpeed;
                t.position = Vector3.MoveTowards(t.position, target, speed * dt);
                t.rotation = Quaternion.Slerp(t.rotation, rot, Mathf.Clamp01(cfg.PullRotateRate * dt));

                if ((t.position - target).sqrMagnitude < 0.01f)
                {
                    t.SetPositionAndRotation(target, rot);
                    m.Landed = true;
                    m.Slot = _landed.Count;
                    _landed.Add(m);
                    RemoveInFlight(i);
                    // Taken from the edge pool and standing: decide, once, whether the holes it closes are closed.
                    _pool.Land(m.Site);
                    if (!own) m.Prism.Steal(_shape.PlayerName, _shape.Domain, true);
                    // The wall ate the owner's own trail: that building refills its fuel pellets.
                    else if (_shape.Fuel && m.Prism.PlayerName == _shape.PlayerName)
                        _shape.Fuel.CreditWallBuilding();
                }
                m.Prism.NotifyPositionChanged();
            }
        }

        void RemoveInFlight(int i)
        {
            int last = _inFlight.Count - 1;
            _inFlight[i] = _inFlight[last];
            _inFlight.RemoveAt(last);
        }

        // ---------------- The skimmer ----------------

        /// <summary>
        /// The owner's skimmer met <paramref name="prism"/> (<see cref="SkimmerWakesSerpentWallPrismEffectSO"/>):
        /// every active wall of that owner with an edge in reach of it looks there first on its next sweep. A few
        /// lookups per wall, whatever the wall's size; the prism itself is judged by the sweep, as any other.
        /// </summary>
        public static int WakeWallsOf(IVesselStatus owner, Prism prism)
        {
            if (owner == null || Live.Count == 0 || !prism) return 0;
            int woken = 0;
            bool read = false;
            Vector3 world = default;
            for (int i = Live.Count - 1; i >= 0; i--)
            {
                var wall = Live[i];
                if (!wall || !wall._growing || wall.Owner != owner) continue;
                if (!read) { world = prism.transform.position; read = true; }
                if (wall.Wake(world)) woken++;
            }
            return woken;
        }

        bool Wake(Vector3 world)
        {
            Vector3 local = _toWall * (world - _origin);
            if (Mathf.Abs(local.z) > _reach) return false;
            _pool.WakeNear(new Vector2(local.x / _pitch, local.y / _pitch), _reach / _pitch);
            return true;
        }

        // ---------------- Crystals ----------------

        /// <summary>
        /// Every active wall seeded by <paramref name="owner"/> (a super-shielded cloak wall, or the
        /// stance's wall while the Serpent stays stopped) draws a beam from the crystal and ripples
        /// a shield through its bricks. Returns how many walls answered.
        /// </summary>
        public static int ReshieldWallsOf(IVesselStatus owner, Vector3 crystalPosition, Color beamColour)
        {
            if (owner == null) return 0;
            int answered = 0;
            for (int i = Live.Count - 1; i >= 0; i--)
            {
                var wall = Live[i];
                if (!wall || wall.Owner != owner || !wall.IsActive) continue;
                wall.Reshield(crystalPosition, beamColour);
                answered++;
            }
            return answered;
        }

        void Reshield(Vector3 crystalPosition, Color beamColour)
        {
            // The crystal "morphs into beams": the sniper's own pooled, fading tracer, one per
            // seed, with its flare landing on the seed.
            var cfg = _shape.Config;
            SniperBeam.Fire(crystalPosition, Prism.transform.position,
                startWidth: cfg.BeamWidth, endWidth: cfg.BeamWidth * 0.5f, colour: beamColour,
                beamSeconds: cfg.BeamSeconds, flareRadius: _shape.ShortSide,
                flareSeconds: cfg.BeamSeconds, hit: true);

            // A new crystal restarts the wave from the seed. The order is taken once, here (one sort); every frame
            // after that shields at most the shared budget. Bricks still in flight are in it: each is shielded
            // when its ring comes due if it has landed by then, as the ring-by-ring ripple always did.
            _ripple.Clear();
            _ripple.AddRange(_landed);
            _ripple.AddRange(_inFlight);
            _ripple.Sort(ByRing);
            _rippleCursor = 0;
            _rippleStartAt = Time.time;
            _rippling = _ripple.Count > 0;
        }

        /// <summary>
        /// The shield wave, in slow motion: ring r comes due <c>r x shieldRippleStep</c> after the crystal, and the
        /// bricks of the rings that are due are shielded in order, at most the shared per-frame budget across every
        /// wall, so a big ring spreads over frames instead of landing in one. A brick that already holds an
        /// untimed shield is passed over at no cost (it would only replay the shield's sound and material swap).
        /// </summary>
        void AdvanceRipple(bool active)
        {
            if (!active)
            {
                _ripple.Clear();
                _rippling = false;
                return;
            }

            float step = _shape.Config.ShieldRippleStep;
            int dueRing = step > 0f ? Mathf.FloorToInt((Time.time - _rippleStartAt) / step) : int.MaxValue;
            // Passing over shielded or lost bricks is cheap but not free: bound it too.
            int looks = Mathf.Max(32, _shape.Config.ShieldsPerFrame * 8);

            while (_rippleCursor < _ripple.Count && looks-- > 0 && s_shieldBudget > 0)
            {
                var m = _ripple[_rippleCursor];
                if (SerpentWallLattice.Ring(m.Site) > dueRing) return;
                _rippleCursor++;
                if (!m.Landed || !IsAlive(m.Prism, m.BornAt) || m.Prism.Domain != _shape.Domain) continue;
                if (m.Prism.prismProperties is { IsSuperShielded: true }) continue;
                if (m.Prism.HoldsUntimedShield) continue;
                m.Prism.ActivateShield();
                s_shieldBudget--;
            }

            if (_rippleCursor >= _ripple.Count)
            {
                _ripple.Clear();
                _rippling = false;
            }
        }

        // ---------------- Lockdown ----------------

        /// <summary>The owner's Mass upgrade (Lockdown), read from the REPLICATED unlock bit, so
        /// every peer decides the same way and a wall laid before the upgrade still locks once it
        /// comes on.</summary>
        bool LockdownActive()
        {
            var abilities = IsOwnerAlive ? _shape.Owner.ElementalAbilityHandler : null;   // a destroyed owner is not null to ?.
            return abilities && abilities.IsUpgradeActive(Element.Mass);
        }

        /// <summary>
        /// Seal the holes the pool has queued, at most the shared per-frame budget: closure was decided once, as
        /// each hole's fourth brick landed (or once for all, when Lockdown came on), so this never walks the wall.
        /// Each hole's four corners are confirmed alive before its panel is laid; a dead corner is released on the
        /// spot, which reopens its site and its holes.
        /// </summary>
        void LayQueuedPanels(bool active)
        {
            if (s_panelBudget <= 0 || _pool.PendingSeals == 0) return;
            var channel = _shape.Config.PrismSpawnChannel;
            if (channel == null)
            {
                if (!_warnedNoChannel)
                {
                    _warnedNoChannel = true;
                    Debug.LogWarning("[SerpentWallAssembler] SeedWallActionSO has no Prism Spawn Channel, " +
                                     "so a Mass-5 wall cannot lay its danger panels.", _shape.Config);
                }
                return;
            }

            while (s_panelBudget > 0 && _pool.TryNextSeal(out var cell))
            {
                // An ended wall lays no panel at its seed; the hole is queued again if the wall is held again.
                if (!active && SerpentWallEdgePool.TouchesSeed(cell)) continue;
                if (_panels.TryGetValue(cell, out var existing) && IsAlive(existing.Prism, existing.BornAt)) continue;
                if (!CornersAlive(cell)) continue;

                var panel = LayPanel(channel, cell);
                s_panelBudget--;
                if (!panel) continue;
                if (existing == null) _panelCells.Add(cell);
                else if (HasRef(existing.Prism)) s_claimed.Remove(existing.Prism);
                _panels[cell] = new Panel
                {
                    Prism = panel,
                    BornAt = panel.prismProperties != null ? panel.prismProperties.TimeCreated : 0f,
                };
                s_claimed.Add(panel);
            }
        }

        bool CornersAlive(Vector2Int cell) =>
            CornerAlive(cell.x, cell.y) && CornerAlive(cell.x + 1, cell.y) &&
            CornerAlive(cell.x + 1, cell.y + 1) && CornerAlive(cell.x, cell.y + 1);

        bool CornerAlive(int i, int j)
        {
            if (i == 0 && j == 0) return true;   // the seed: Update has just confirmed it alive
            if (!_members.TryGetValue(new Vector2Int(i, j), out var m) || !m.Landed) return false;
            if (IsAlive(m.Prism, m.BornAt)) return true;
            Release(m);
            return false;
        }

        /// <summary>A few panels a sweep, round-robin: one that was shot out is forgotten, and its hole, if still
        /// closed, is queued to be sealed again.</summary>
        void CheckLostPanels()
        {
            int checks = Mathf.Min(_shape.Config.PanelChecksPerSweep, _panelCells.Count);
            for (int k = 0; k < checks && _panelCells.Count > 0; k++)
            {
                if (_panelCursor >= _panelCells.Count) _panelCursor = 0;
                var cell = _panelCells[_panelCursor];
                var panel = _panels[cell];
                if (IsAlive(panel.Prism, panel.BornAt)) { _panelCursor++; continue; }

                if (HasRef(panel.Prism)) s_claimed.Remove(panel.Prism);
                _panels.Remove(cell);
                int last = _panelCells.Count - 1;
                _panelCells[_panelCursor] = _panelCells[last];
                _panelCells.RemoveAt(last);
                _pool.QueueSeal(cell);
            }
        }

        /// <summary>Same ordering contract as ScarabSwitch.TryLay: ChangeTeam (never the Domain
        /// setter), clear stale tier flags, Initialize, THEN admit the authored scale, THEN apply
        /// the tier.</summary>
        Prism LayPanel(PrismEventChannelWithReturnSO channel, Vector2Int cell)
        {
            Vector2 c = SerpentWallLattice.CellCenter(cell.x, cell.y, _pitch);
            var (side, angle) = SerpentWallLattice.CellPanel(cell.x, cell.y, _shape.ShortSide,
                _shape.Config.LockPanelClearance * _shape.ShortSide);
            if (side <= 0f) return null;
            Vector3 pos = _origin + _frame * new Vector3(c.x, c.y, 0f);
            Quaternion rot = SerpentWallLattice.PanelRotation(_frame, angle);
            var scale = new Vector3(side, side, _shape.Config.LockPanelThickness);

            var ret = channel.RaiseEvent(new PrismEventData
            {
                ownDomain = _shape.Domain,
                Rotation = rot,
                SpawnPosition = pos,
                Scale = scale,
                Velocity = Vector3.zero,
                PrismType = PrismType.Interactive,
                TargetTransform = null,
                OnGrowCompleted = null,
            });
            if (!ret.SpawnedObject || !ret.SpawnedObject.TryGetComponent(out Prism prism)) return null;

            prism.ChangeTeam(_shape.Domain);
            prism.ownerID = $"{_shape.PlayerName}::SeedWall::{GetInstanceID()}";
            if (prism.prismProperties != null)
            {
                prism.prismProperties.IsShielded = false;
                prism.prismProperties.IsDangerous = false;
                prism.prismProperties.speedDebuffAmount = 0f;
            }
            prism.Initialize(_shape.PlayerName);
            prism.AdmitTargetScale(scale);
            prism.TargetScale = scale;
            PrismKinds.Apply(prism, PrismKind.Danger);
            return prism;
        }

        // ---------------- Geometry ----------------

        Vector3 SitePosition(Vector2Int site)
        {
            Vector2 c = SerpentWallLattice.SiteCenter(site.x, site.y, _pitch);
            return _origin + _frame * new Vector3(c.x, c.y, 0f);
        }

        Quaternion SiteRotation(Vector2Int site) =>
            SerpentWallLattice.BrickRotation(_frame, site.x, site.y);

        static bool IsAlive(Prism p, float bornAt) =>
            p && !p.destroyed && p.gameObject.activeInHierarchy &&
            p.prismProperties != null && Mathf.Approximately(p.prismProperties.TimeCreated, bornAt);
    }
}
