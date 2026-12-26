using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using System.Linq;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Lightweight boid-like creature with separation, cohesion, and goal-seeking behaviors.
    /// Consumes enemy health prisms within range.
    /// </summary>
    public class LightFauna : Fauna, ISpeciesDataOverride
    {
        const string PLAYER_NAME = "light FaunaPrefab";

        [Header("Data")]
        [SerializeField] private LightFaunaDataSO data;

        // The prefab's own data, kept so a per-world override can be undone on a body that lives
        // again under a config without one (every Instantiate copies the prefab field, so this is
        // belt-and-braces for anything that re-binds a live creature).
        LightFaunaDataSO _prefabData;
        bool _speciesDataResolved;

        // Variant speed / mouthful overrides (FaunaVariantTuning.MinSpeed / MaxSpeed /
        // FeedingClusterRadius), -1 = the data asset's. Boid has honoured these since the
        // elemental contract landed; LightFauna read only Body / Starvation / Material until the
        // escort worlds needed a per-config speed without a prefab variant.
        float _minSpeedOverride = -1f, _maxSpeedOverride = -1f, _clusterRadiusOverride = -1f;

        float MinSpeed => Mathf.Max(0f, _minSpeedOverride >= 0f ? _minSpeedOverride : data.minSpeed);
        float MaxSpeed => Mathf.Max(MinSpeed, _maxSpeedOverride >= 0f ? _maxSpeedOverride : data.maxSpeed);

        /// <summary>
        /// Swap the prefab's <see cref="LightFaunaDataSO"/> for the one this creature's config names
        /// (<see cref="FaunaConfigurationSO.SpeciesDataOverride"/>). Called by the spawner before
        /// Initialize, and again from AssignLineage (through <see cref="ApplyVariantTuning"/> and the
        /// first behaviour tick) so an offspring, which is born straight into Initialize, inherits
        /// its lineage's world data too. Speeds and senses are world units; the body-relative
        /// dials still ride <see cref="_bodyRatio"/>.
        /// </summary>
        public void BindSpeciesData(FaunaConfigurationSO cfg)
        {
            if (!_prefabData) _prefabData = data;
            data = cfg && cfg.SpeciesDataOverride is LightFaunaDataSO worldData ? worldData : _prefabData;
            _speciesDataResolved = true;

            // A run's fauna.* overrides (FaunaRuntimeTuning) win over the world's data: re-derive the run copy from
            // the world data when this bind lands after the tuning did (an offspring's lineage, after its Initialize).
            var runTuning = cell ? cell.RuntimeFaunaTuning : null;
            if (runTuning is { HasAny: true } && runTuning.Touches(SpeciesKey))
                data = runTuning.ResolveLightData(data, SpeciesKey);
        }

        void ResolveSpeciesData()
        {
            if (_speciesDataResolved) return;
            var cfg = SourceConfig;
            if (!cfg) return;
            BindSpeciesData(cfg);
        }

        // NOTE: bleeding-edge's frame-paced grazing queue (maxConsumesPerFrame /
        // _pendingMeals / EatPrism / DrainPendingMeals) is intentionally NOT carried
        // here. The intentional-feeding model below supersedes it for both diets: the
        // herbivore eats bounded mouthfuls (maxClusterBites) spaced by the facing hold,
        // and the predator devours prey at the mouth — both already frame-bounded, so
        // the burst-pacer had nothing left to pace. (Boid's drone path keeps the queue
        // for its combat Damage cascade.)

        private Vector3 currentVelocity;

        /// <summary>Live travel speed - the joust's "must be moving faster" comparison reads this.</summary>
        public override float CurrentSpeed => currentVelocity.magnitude;
        private Vector3 desiredDirection;
        private Quaternion desiredRotation;

        // LightFaunaDataSO.steeringSmoothingSeconds: the steering the body actually swims and faces, low-passed
        Vector3 _steer;
        bool _steerLive;

        // True once death has begun the wither animation. Freezes movement/behavior so the
        // husk withers in place instead of drifting, and makes the death path idempotent.
        bool _withering;

        // This variant's body against the prefab's (by its GIRTH, so Space's spine stretch is 1). A variant that
        // sizes its body (FaunaVariantTuning.BaseBodyScale - a Mass creature grown to hold its heart's swing,
        // Docs/ECOSYSTEM.md 64.8) carries the data's BODY-relative dials with it: separation, consume, the feeding
        // cluster and the attack are authored for the prefab's body. Speeds stay in world units; Space spreads its
        // spacing and reaches further (ElementSpread, ElementReach - FaunaElementalForm).
        float _bodyRatio = 1f;

        float SeparationRadius => Mathf.Max(0f, data.separationRadius) * _bodyRatio * ElementSpread;
        float ConsumeRadius => Mathf.Max(0f, data.consumeRadius) * _bodyRatio;
        float FeedingClusterRadius => (_clusterRadiusOverride >= 0f ? _clusterRadiusOverride : data.feedingClusterRadius) * _bodyRatio;
        float AttackRange => data.attackRange * _bodyRatio * ElementReach;
        /// <summary>Food is sensed in world units (further for Space), but never less far than the mouth reaches.</summary>
        float DetectionRadius => Mathf.Max(Mathf.Max(0f, data.detectionRadius) * ElementReach, ConsumeRadius);

        static float Girth(Vector3 s) => Mathf.Sqrt(Mathf.Abs(s.x * s.y));

        // --- Intentional feeding (herbivore) -------------------------------
        // The behavior tick picks the nearest edible prism; per-frame code then
        // approaches to consumeRadius, turns to FACE it before the suction starts,
        // and holds facing until the suction shader has pulled the mouthful in.
        Prism _feedTarget;          // meal chosen by the behavior tick
        Vector3 _feedFocusPoint;    // where the creature keeps looking while consuming
        float _feedHoldUntil = -1f; // facing hold until the suction completes
        float _consumeRadius;       // cached each tick (aggression-scaled) for mouthful chaining
        float _consumeRadiusSqr;    // squared companion for the per-frame gate

        // --- Hunting (predator) ---------------------------------------------
        Fauna _targetPrey;          // prey being pursued (refreshed each behavior tick)
        Transform _mouth;           // suction sink at the danger-prism centroid
        Vector3 _territoryAnchor;   // this predator's den — fixed at spawn (tiger-shark territoriality)
        bool _hasTerritory;
        float _huntCycleAnchor;     // hunt-pulse clock zero — set at Initialize so the cycle starts RESTING

        /// <summary>
        /// True while this predator is alive and inside its hunt window — the
        /// aggression state, exposed for presentation (the jaw rig opens the mouth
        /// while hunting). False for herbivores, withering bodies, and rest stretches.
        /// </summary>
        public bool IsActivelyHunting =>
            diet == FaunaDiet.Predator && !_withering && data && IsHuntWindow;

        /// <summary>
        /// Hunt pulses: true while this predator's periodic hunt window is open.
        /// Pure clock math (one Mathf.Repeat), no state, no coroutine. The anchor is
        /// set at Initialize so the cycle opens with the REST stretch — a freshly
        /// spawned predator cruises before its first attack (layered on the prey's
        /// own spawn immunity). interval 0 = always hunting (legacy).
        /// </summary>
        bool IsHuntWindow
        {
            get
            {
                float interval = data.huntIntervalSeconds;
                if (interval <= 0f) return true;
                float duration = Mathf.Min(data.huntDurationSeconds, interval);
                return Mathf.Repeat(Time.time - _huntCycleAnchor, interval) < duration;
            }
        }

        [HideInInspector] public float Phase;

        public LightFaunaManager LightFaunaManager { get; set; }

        /// <summary>
        /// True when the host cell's phase is <see cref="CellPhase.Frenzy"/>: aggression-2
        /// fauna ignore danger-prism damage. Read by impactor pipelines that would
        /// otherwise debuff/damage the fauna on dangerous-prism contact. Centralizing
        /// the rule here keeps the impact code path from re-deriving phase semantics.
        /// </summary>
        public bool IsDangerImmune => cell && cell.Phase >= CellPhase.Frenzy;

        /// <summary>A light creature's whole body re-reads its domain (<see cref="OnTeamChanged"/>), so it can be stolen.</summary>
        public override bool CanBeStolen => true;

        /// <summary>A live domain change (a steal, or a mode's recolour): every live body prism takes the new team.</summary>
        public override void ApplyVariantTuning(FaunaVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            float authored = Girth(AuthoredRootScale);
            _bodyRatio = authored > 1e-9f ? Girth(transform.localScale) / authored * BodyGirthFactor : 1f;

            // Runs at AssignLineage: the lineage's world data (offspring never see the spawner hook).
            ResolveSpeciesData();

            if (tuning == null) return;
            _minSpeedOverride = tuning.MinSpeed;
            _maxSpeedOverride = tuning.MaxSpeed;
            _clusterRadiusOverride = tuning.FeedingClusterRadius;
        }

        protected override void OnTeamChanged() => RecolourBodyPrisms();

        public override void Initialize(Cell cell)
        {
            base.Initialize(cell); // record the explicit host cell (multi-cell correctness)
            _steerLive = false;

            if (!data)
            {
                CSDebug.LogError($"{nameof(LightFauna)} on {name} is missing {nameof(LightFaunaDataSO)}.");
                return;
            }

            // The fauna body is composed of nested HealthPrism prefab instances
            // (e.g. MassBrittlestarFauna embeds DynamicHealthBlock children). They
            // start at local scale 0 and only grow to their authored target scale
            // when Prism.Initialize fires the scale animator. LifeForm does this
            // automatically via BindEmbeddedParts, but LightFauna does NOT extend
            // LifeForm - without this step the brittlestar / shark renders as a
            // cluster of invisible prisms. Recolor to the fauna's domain first,
            // then kick off the growth animation. LifeForm is intentionally not
            // assigned so these body prisms don't register with Cell as
            // consumable targets. The cache also powers NotifyBodyPrismsMoved -
            // the per-frame spatial-index position sync for a moving body.
            var bodyPrisms = CacheBodyPrisms();
            for (int i = 0; i < bodyPrisms.Length; i++)
            {
                var hp = bodyPrisms[i];
                if (!hp) continue;
                hp.ChangeTeam(domain);
                hp.Initialize("FaunaPrefab");
                SeatAuthoredSize(hp);
            }

            // Locked invariant: every lifeform carries one elemental crystal it drops as
            // a powerup on death (mass conserved). EnsureElementalCrystal uses the prefab's
            // authored crystal if present (validator-enforced fast path) or provisions one;
            // the sealed Fauna.Die drops it on any death path.
            crystal = LifeFormCrystal.EnsureElementalCrystal(this);
            // The crystal is this creature's HEART while it lives: joustable by vessels
            // (Squirrel Space-5 withers via Predated) but never skim-collectable until
            // death drops it. Cleared by ActivateCrystal in the sealed Die path.
            if (crystal) crystal.SetEmbeddedIn(this);
            // The element's armour on the body (Docs/ECOSYSTEM.md §65): Mass shielded, Charge all danger.
            ArmourBody();

            if (diet == FaunaDiet.Predator)
            {
                InitializeMouth();

                // Start the hunt-pulse cycle in its REST stretch: with the anchor set
                // one hunt-duration in the past, the clock sits just past the window,
                // so the first hunt opens (interval - duration) seconds from now.
                _huntCycleAnchor = Time.time - Mathf.Min(data.huntDurationSeconds, data.huntIntervalSeconds);

                // Tiger-shark territoriality: roll the den once, at spawn. Random
                // direction from the cell centre spreads concurrent predators apart
                // (the species caps at 2-3 per cell) with zero coordination cost.
                // The den stays in the HEMISPHERE the predator spawned in (each pole
                // of the predator spawn ring owns a hemisphere): mirror the random
                // direction if it points into the opposite half. A centre spawn
                // (legacy, no ring) has no hemisphere — the direction stands as-is.
                if (data.territoryRadius > 0f)
                {
                    Vector3 centre = cell ? cell.transform.position : transform.position;
                    Vector3 denDirection = Random.onUnitSphere;
                    Vector3 spawnDirection = transform.position - centre;
                    if (Vector3.Dot(denDirection, spawnDirection) < 0f)
                        denDirection = -denDirection;
                    _territoryAnchor = centre + denDirection * data.territoryAnchorDistance;
                    _hasTerritory = true;
                }
            }

            currentVelocity = transform.forward * Random.Range(MinSpeed, MaxSpeed);
            StartCoroutine(UpdateBehaviorCoroutine());
        }

        /// <summary>
        /// Death = wither (or devour), never a pop. Starvation and a joust both WITHER — the
        /// soft tissue evaporates spindle by spindle and the body prisms are left behind as a
        /// skeleton (mass conserved) — differing only in the direction the wither travels; a
        /// predation death with a devour target instead BREAKS the body apart and suctions it
        /// into the predator's mouth, because there the mass transfers to the eater. Every
        /// exit FADES out of existence rather than vanishing (the platform-wide continuity
        /// rule). Only the husk is removed, after the body is gone.
        /// </summary>
        protected override void OnDeath(string killerName = "")
        {
            if (_withering) return;
            _withering = true;
            currentVelocity = Vector3.zero;

            if (isActiveAndEnabled && gameObject.activeInHierarchy)
                StartCoroutine(DevourTarget ? DevouredCoroutine(DevourTarget, killerName) : WitherCoroutine());
            else
                RemoveHusk(); // can't animate while inactive (scene teardown) - remove directly
        }

        /// <summary>
        /// This creature's heart waits for its wither: an outside-in death spends the body
        /// from the extremities and the heart is the LAST thing standing, so it only becomes
        /// collectable once the wither reaches it. <see cref="Fauna.Die"/> still releases it
        /// outright for every other style, and <see cref="RemoveHusk"/> is the terminal that
        /// guarantees it either way.
        /// </summary>
        protected override bool DefersHeartRelease => true;

        protected override float AuthoredArmourBite(bool superShielded) =>
            data ? (superShielded ? data.superShieldBite : data.shieldBite) : 0f;

        protected override void ApplyRuntimeTuning(FaunaRuntimeTuning tuning, string species)
        {
            base.ApplyRuntimeTuning(tuning, species);
            data = tuning.ResolveLightData(data, species);   // the run's copy of the species data, never the asset
        }

        void RemoveHusk()
        {
            // Terminal for every LightFauna death path — the guaranteed release point for a
            // deferred heart (an interrupted wither must not swallow the crystal). Idempotent.
            ReleaseHeart();

            // Every peer removes its own husk after its own wither, a streamed creature included:
            // it carries no NetworkObject, so there is no despawn to wait for (FaunaPopulationSync).
            if (LightFaunaManager)
                LightFaunaManager.RemoveFauna(this);
            else
                Destroy(gameObject);
        }

        /// <summary>
        /// Withers the soft tissue one spindle ring at a time and leaves the body prisms
        /// standing as a skeleton (Docs/ECOSYSTEM.md §26). The DIRECTION is the death itself,
        /// and the two are exact mirrors around the heart, both read off the spindle tree:
        ///
        ///   • starvation (and any ordinary death) travels OUTSIDE-IN
        ///     (<see cref="Spindle.OrderOutsideIn"/>) — a shark's fins / a brittlestar's arms
        ///     evaporate before the core body, and no limb ever stands after the limb joining it
        ///     to the heart — and the heart, the last thing left, becomes collectable by ANY
        ///     vessel when the wither finally reaches it.
        ///   • a crystal joust is the one sanctioned exception (§26.10): it travels FROM THE
        ///     MISSING CRYSTAL TO THE LEAVES (<see cref="Spindle.OrderHeartOutward"/>) — the
        ///     jouster already took the heart, so the body comes apart around the hole it left.
        ///
        /// Both reuse the same <see cref="Spindle.ForceWither"/> evaporation flora use, and
        /// both honor the continuity rule — the tissue fades, the frame stays.
        /// </summary>
        IEnumerator WitherCoroutine()
        {
            float interval = data && data.witherRingInterval > 0f ? data.witherRingInterval : 0.25f;
            bool fromHeartOutward = DeathStyle == LifeformDeathStyle.Jousted;

            // Where the wither is measured from. Captured NOW: a jousted heart has already
            // been freed and is flying to the pilot who took it, so reading it later would
            // sort the rings against a moving point.
            Vector3 heart = crystal ? crystal.transform.position : transform.position;

            // Ordered BEFORE isolation: the order is read off the spindle tree, and isolation
            // is what severs it.
            var limbs = GetComponentsInChildren<Spindle>(true);
            var spindles = fromHeartOutward
                ? Spindle.OrderHeartOutward(limbs, heart)
                : Spindle.OrderOutsideIn(limbs, heart);

            // Isolate before anything else — withering one spindle must not cascade into its
            // children or destroy them with its GameObject, and handing its prisms to the
            // skeleton must not evaporate it out of turn. See Spindle.IsolateForOrderedWither.
            for (int i = 0; i < spindles.Count; i++)
                spindles[i].IsolateForOrderedWither(transform);

            // The frame stays in the world. Must precede the wither: a body prism is parented
            // to a spindle, so evaporating spindles first would destroy the skeleton's mass.
            LeaveSkeleton();

            // Stamp every spindle in this one pass. The tree order above is the
            // ecology-LOCKED order; the offset is when that spindle's fade STARTS.
            // Do not WaitForSeconds between ForceWither calls — that was the per-frame
            // cascade C11 retires.
            for (int i = 0; i < spindles.Count; i++)
                if (spindles[i]) spindles[i].ForceWither(i * interval);

            // Heart stays uncollectable until the wither has reached the core — same
            // instant as the old path (count * interval after the first stamp, including
            // the wait that used to follow the LAST ForceWither).
            float coreDelay = spindles.Count * interval;
            if (coreDelay > 0f) yield return new WaitForSeconds(coreDelay);
            ReleaseHeart();

            // Let the last ring finish evaporating before the husk goes — destroying the root
            // takes any still-fading spindle with it, which is a pop. Spindles destroy
            // themselves when their fade completes; the deadline means a stalled fade can
            // never leak an immortal husk (same guard the worm colony uses).
            float deadline = Time.time + 5f;
            while (Time.time < deadline && GetComponentInChildren<Spindle>(true))
                yield return null;

            RemoveHusk();
        }

        /// <summary>
        /// Predation exit: the body BREAKS APART — every live body prism detaches and
        /// suctions (implodes) into the predator's mouth, nearest-to-mouth first — while
        /// the residual structure (spindles) evaporates via their CheckForLife as the
        /// prisms leave. Continuity rule: pulled into the mouth, never popped. The sealed
        /// <see cref="Fauna.Die"/> has already dropped the elemental crystal (mass conserved).
        /// </summary>
        IEnumerator DevouredCoroutine(Transform mouth, string predatorName)
        {
            if (string.IsNullOrEmpty(predatorName)) predatorName = "predator";
            Vector3 mouthPos = mouth ? mouth.position : transform.position;

            var prisms = GetComponentsInChildren<HealthPrism>(true)
                .Where(p => p && !p.destroyed)
                .OrderBy(p => (p.transform.position - mouthPos).sqrMagnitude)
                .ToList();

            // A few bites per frame: fast enough to read as a strike, staggered enough
            // to smooth the implosion-VFX burst for large bodies.
            const int BitesPerFrame = 4;
            for (int i = 0; i < prisms.Count; i++)
            {
                var p = prisms[i];
                if (p && !p.destroyed)
                    p.Consume(mouth ? mouth : transform, domain, predatorName, true, true);
                if ((i + 1) % BitesPerFrame == 0) yield return null;
            }

            // Give the spindle evaporation kicked off by the prism removals a beat to
            // play before the husk goes (mirrors WitherCoroutine's trailing interval).
            yield return new WaitForSeconds(0.35f);
            RemoveHusk();
        }

        // The behaviour tick, split into the three things it does, so a Profiler capture can say
        // which one a heavy fauna cell is paying for (PERFORMANCE_OPTIMIZATION.md §1, S5).
        static readonly Unity.Profiling.ProfilerMarker s_TickGoalMarker = new("LightFauna.Tick.Goal");
        static readonly Unity.Profiling.ProfilerMarker s_TickVesselsMarker = new("LightFauna.Tick.Vessels");
        static readonly Unity.Profiling.ProfilerMarker s_TickPrismScanMarker = new("LightFauna.Tick.PrismScan");
        static readonly Unity.Profiling.ProfilerMarker s_FeedMarker = new("LightFauna.Feed");
        static readonly Unity.Profiling.ProfilerMarker s_HuntMarker = new("LightFauna.Hunt");

        IEnumerator UpdateBehaviorCoroutine()
        {
            while (true)
            {
                if (!data)
                    yield break;

                ResolveSpeciesData(); // an offspring's lineage lands after its Initialize
                float cadence = Mathf.Max(0.05f, data.behaviorUpdateRate + Phase) * GetAggressionCadenceMultiplier();
                yield return CosmicShore.Utility.WaitCache.About(cadence);
                UpdateBehavior();
            }
        }

        // Cleanup urgency multipliers indexed by CellAggressionLevel (3 levels).
        // Level0 = baseline (world feels alive), Level1 = tighter, Level2 = berserk.
        static readonly float[] CadenceByAggression       = { 1f,   0.55f, 0.25f };
        static readonly float[] ConsumeRadiusByAggression = { 1f,   1.4f,  1.8f  };
        static readonly float[] SpeedByAggression         = { 1f,   1.25f, 1.6f  };

        float GetAggressionCadenceMultiplier()
        {
            if (cell == null) return 1f;
            int idx = Mathf.Clamp((int)cell.AggressionLevel, 0, CadenceByAggression.Length - 1);
            return CadenceByAggression[idx];
        }

        float GetAggressionConsumeRadiusMultiplier()
        {
            if (cell == null) return 1f;
            int idx = Mathf.Clamp((int)cell.AggressionLevel, 0, ConsumeRadiusByAggression.Length - 1);
            return ConsumeRadiusByAggression[idx];
        }

        float GetAggressionSpeedMultiplier()
        {
            if (cell == null) return 1f;
            int idx = Mathf.Clamp((int)cell.AggressionLevel, 0, SpeedByAggression.Length - 1);
            return SpeedByAggression[idx];
        }

        bool IsBerserk => cell != null && cell.AggressionLevel == CellAggressionLevel.Level2;

        /// <summary>
        /// Live, non-immune herbivore from the host cell's fauna registry. Territorial
        /// (tiger-shark) mode: only prey inside the territory counts, and the pick is the
        /// one closest to the DEN — the predator works its own patch instead of racing
        /// other predators to the same school. Non-territorial: nearest to self (legacy).
        /// O(live fauna) per behavior tick either way — the registry is small (bounded by
        /// the per-species MaxLivePopulation caps) and this is one sqrMagnitude per entry.
        /// </summary>
        Fauna FindNearestPreyFauna()
        {
            var host = cell;
            if (host == null) return null;

            Vector3 origin = _hasTerritory ? _territoryAnchor : transform.position;
            float maxSqr = _hasTerritory
                ? data.territoryRadius * data.territoryRadius
                : float.PositiveInfinity;

            var fauna = host.LiveFauna;
            Fauna best = null;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < fauna.Count; i++)
            {
                var f = fauna[i];
                if (!f || f == this) continue;
                if (!FaunaDiets.IsPrey(f.Diet) || !f.IsAlivePrey || f.IsPredationImmune) continue;

                float d = (f.transform.position - origin).sqrMagnitude;
                if (d < bestSqr && d <= maxSqr) { bestSqr = d; best = f; }
            }

            // Virtual-population creatures (swarm members) are herbivores too, but most of them are DATA with no
            // GameObject (Docs/SWARM_FAUNA.md §16.3, §19): ask for one nearer than the registry's best. The winner
            // comes back as a real creature (materialised), held alive while this predator hunts it.
            if (VirtualFauna.Any)
            {
                var member = VirtualFauna.NearestPrey(origin, Mathf.Min(bestSqr, maxSqr), this, true);
                if (member) best = member;
            }

            return best;
        }

        /// <summary>
        /// Creates the mouth — a lightweight transform at the centroid of the AUTHORED danger prisms (the teeth;
        /// a Charge body is dangerous all over, which is no mouth - <see cref="Fauna.IsAuthoredDanger"/>).
        /// The mouth is deliberately NOT a danger prism's own transform: the suction
        /// sink must keep tracking the swimming predator even if players destroy the
        /// mouth prisms mid-devour (danger prisms stay fully vulnerable to normal
        /// prism destruction).
        /// </summary>
        void InitializeMouth()
        {
            var body = BodyPrisms;
            int dangerCount = 0;
            Vector3 centroid = Vector3.zero;

            if (body != null)
            {
                for (int i = 0; i < body.Length; i++)
                {
                    var hp = body[i];
                    if (!IsAuthoredDanger(hp)) continue;
                    centroid += hp.transform.position;
                    dangerCount++;
                }
            }

            var mouthGO = new GameObject("Mouth");
            mouthGO.transform.SetParent(transform, false);
            if (dangerCount > 0)
                mouthGO.transform.position = centroid / dangerCount;
            _mouth = mouthGO.transform;
        }

        void UpdateBehavior()
        {
            if (!data || _withering)
                return;

            // A replicated puppet takes the GRAZING half of this tick and none of the
            // deciding half: no starvation, no steering, no goal, no predation. Grazing is
            // kept deliberately — fauna consumption is the only legal down-force on mass
            // (mass is conserved, nothing decays), so a client whose creatures ate nothing
            // would accumulate prisms with no sink at all, and the perf win fauna exist for
            // would land on the host alone.
            if (!IsSimAuthority)
            {
                UpdatePuppetGraze();
                return;
            }

            // Prey-linked population control: a fauna that hasn't fed in starvationSeconds
            // despawns, so the live population self-bounds to available prey (Docs/ECOSYSTEM.md §6).
            if (IsStarving)
            {
                Die(StarvationKiller);
                return;
            }

            // POSSESSED (Fauna.Possession): the rider steers every frame (Update) and decides every meal; the tick decides
            // nothing. The starvation test above still runs: a host its rider never feeds starves.
            if (IsPossessed) return;

            Vector3 separation = Vector3.zero;

            // Phase-driven goal. Each phase swaps the goal source rather than killing/spawning
            // systems, so the same fauna instance can transition through aggression levels
            // as the cell's phase changes around it.
            //   Calm:     aggression 0 - head toward crystal
            //   Restless: aggression 1 - head toward nearest opposing-color centroid
            //   Frenzy:   aggression 2 - head toward nearest centroid (any domain)
            // GoalOrbitOffset at Calm/Restless, none at Frenzy — the same split
            // Fauna.ResolveGoal uses. This tick RECOMPUTES Goal on its own cadence, so
            // omitting the offset here silently clobbered the one the goal coroutine
            // applied: every creature then sought the identical centroid (or the
            // crystal), arrived, and its goal direction degenerated to zero — see the
            // degenerate-steering guard below.
            var phase = cell ? cell.Phase : CellPhase.Calm;
            using (s_TickGoalMarker.Auto())
            {
                // Resolve the crystal ONCE per tick. The accessor walks the cell's crystal list
                // and a cell may hold none at all (a satellite, a bare canvas), so reading it
                // twice in one expression pays that walk twice for one answer.
                Transform crystal = cellData ? cellData.CrystalTransform : null;
                Goal = phase switch
                {
                    CellPhase.Restless => cell.GetExplosionTarget(domain) + GoalOrbitOffset,
                    CellPhase.Frenzy => cell.GetDensestRegionAnyDomain(),
                    _ => (crystal ? crystal.position
                                  : (cell ? cell.transform.position : transform.position)) + GoalOrbitOffset,
                };

                // Voracious exterior: with a nucleus control zone, mass outside the
                // nucleus is prey at EVERY phase - even a Calm herbivore hunts the
                // densest sensed exterior region instead of idling at the crystal
                // (the grids only hold exterior mass in such cells; aggression still
                // scales cadence/radius/speed).
                if (phase == CellPhase.Calm && cell != null &&
                    cell.HasNucleusControlZone && cell.HasSensedExteriorMass)
                    Goal = cell.GetDensestRegionAnyDomain() + GoalOrbitOffset;

                // Centre focus (per-deployment, FaunaConfigurationSO.CenterFocusBias): pull
                // the herbivore's roaming goal toward the cell centre so it lingers on the
                // central canopy (the gyroids around the nucleus). Edibility is untouched —
                // a nucleus claim stays protected. One lerp per tick; 0 = off.
                if (diet == FaunaDiet.Herbivore && cell != null &&
                    SourceConfig && SourceConfig.CenterFocusBias > 0f)
                    Goal = Vector3.Lerp(Goal, cell.transform.position, SourceConfig.CenterFocusBias);

                // Predators hunt PREY, not mass: seek the nearest live herbivore the cell
                // senses (Cell.LiveFauna - the fauna analogue of the prism density grid).
                // Replaces the v1 approximation where predators converged on prism-density
                // centroids and only met herbivores incidentally. Skips predation-immune
                // newborns so a shark doesn't camp a fresh birth; with no herbivores alive
                // the phase-based goal above stands (roam plausibly, then starve). The
                // target is HELD as a reference: UpdateHunting homes on its live position
                // every frame between ticks, and the mouth check devours it in range.
                if (diet == FaunaDiet.Predator)
                {
                    // Hunt pulses: outside the window the predator carries no target — it
                    // cruises its territory without pursuing or feeding, guaranteeing the
                    // herbivores grazing time between attacks.
                    _targetPrey = IsHuntWindow ? FindNearestPreyFauna() : null;
                    if (_targetPrey) Goal = _targetPrey.transform.position;
                    // Empty patch (or resting): patrol the den instead of roaming the shared
                    // density goal — a territorial predator stays out of other predators'
                    // territories, so a distant herbivore group faces at most the one shark
                    // whose patch it's in.
                    else if (_hasTerritory) Goal = _territoryAnchor;
                }

                if (!IsFinite(Goal) || Goal.sqrMagnitude < 0.001f)
                {
                    // Offset here too: this fallback fires when the resolved goal lands on the
                    // world ORIGIN, which in an origin-centred cell is exactly where the whole
                    // pack would otherwise pile up.
                    Goal = (crystal ? crystal.position : cell.transform.position) + GoalOrbitOffset;
                }
            }

            // The leash (Fauna.Leash): a leashed creature heads where its holder says. Written through Goal's setter,
            // so the cell's pens still clamp it.
            if (Leash != null && Leash.TrySteer(this, out var leashGoal, out _, out _))
                Goal = leashGoal;

            Vector3 goalDirection = (Goal - transform.position).normalized;

            int neighborCount = 0;
            float averageSpeed = 0f;

            float detectionRadius = DetectionRadius;
            float separationRadius = SeparationRadius;
            float consumeRadius = ConsumeRadius * GetAggressionConsumeRadiusMultiplier();

            // Squared-distance space for the neighbor loops below: every `distance` use is a
            // radius threshold or the inverse-square weight diff.normalized/distance
            // (== diff/diff.sqrMagnitude), so no per-neighbor sqrt is needed. Both radii are
            // loop-invariant here, squared once.
            float separationRadiusSqr = separationRadius * separationRadius;
            float consumeRadiusSqr = consumeRadius * consumeRadius;
            _consumeRadius = consumeRadius;       // per-frame feeding gate + mouthful
            _consumeRadiusSqr = consumeRadiusSqr; // chaining read the tick's values

            // Intentional feeding: the tick SELECTS the nearest edible prism; the actual
            // approach → face → suction sequence runs per-frame in UpdateFeeding.
            Prism feedCandidate = null;
            float bestFeedSqr = float.PositiveInfinity;

            // Aggression 2 drops friendly avoidance (same-domain ships, fauna, and
            // health prisms stop contributing to separation). Cross-domain entities
            // still push us away so we don't clip through enemy mass.
            bool dropFriendlyAvoidance = phase >= CellPhase.Frenzy;

            // --- Non-prism populations (vessels) via physics --------------------
            // Prism layers are masked out: that whole population - trail/flora
            // prisms AND other fauna's body HealthPrisms - comes from the spatial
            // index below, so the broadphase no longer wades through thousands of
            // prism colliders (which also used to truncate ships out of the
            // 256-slot scratch in dense fields).
            using (s_TickVesselsMarker.Auto())
            {
                int hitCount = Physics.OverlapSphereNonAlloc(transform.position, detectionRadius, OverlapScratch, NonPrismOverlapMask);

                for (int ci = 0; ci < hitCount; ci++)
                {
                    var collider = OverlapScratch[ci];
                    if (!collider || collider.gameObject == gameObject) continue;

                    if (!collider.TryGetComponent(out IVesselStatus vessel)) continue;

                    Vector3 diff = transform.position - collider.transform.position;
                    float sqr = diff.sqrMagnitude;
                    if (sqr <= 0f) continue;

                    neighborCount++;
                    // Level 2: skip separation from same-domain ships.
                    if (!(dropFriendlyAvoidance && vessel.Domain == domain))
                        separation -= diff / sqr;
                }
            }

            // --- Prism populations via the spatial index -------------------------
            // Snapshot of live prisms in range (Fauna.PrismScratch). Entries can be
            // consumed/predated by our own side effects mid-loop, so each is
            // re-checked - the same contract collider snapshots had.
            using (s_TickPrismScanMarker.Auto())
            {
                // A full cell puts hundreds to thousands of prisms inside the detection radius and this loop visits
                // every one of them for every creature, so each position is read ONCE: this creature's before the
                // loop (it does not move during its own tick) and each prism's once per visit. Not the spatial
                // index's copy: for about 9% of the prisms sensed in the menu cell it is more than 1 cm off the
                // transform (up to 34 m, measured 2026-11-26), which would move the meal and the separation push.
                Vector3 myPosition = transform.position;
                var spatialIndex = PrismSpatialIndex.EnsureInstance();
                int prismCount = spatialIndex != null && spatialIndex.IsAvailable
                    ? spatialIndex.QuerySphere(myPosition, detectionRadius, PrismScratch)
                    : 0;

                for (int pi = 0; pi < prismCount; pi++)
                {
                    var prism = PrismScratch[pi];
                    if (!prism || prism.destroyed) continue;

                    Vector3 prismPosition = prism.transform.position;
                    Vector3 diff = myPosition - prismPosition;
                    float sqr = diff.sqrMagnitude;
                    if (sqr <= 0f) continue;

                    // Predator diet: hunt herbivore fauna. Another creature's body shows up
                    // here as its child HealthPrisms, so walk up to the owning Fauna (only
                    // HealthPrisms can be fauna bodies - plain prisms skip the walk). We match
                    // the Fauna BASE (not LightFauna) so a predator eats ANY herbivore species
                    // - LightFauna (brittlestar) and Boid (tadpole) alike. The creature is the
                    // nearest Fauna ancestor of its body prisms, so managers (also Fauna,
                    // but with no body in the scene) are never returned. A predator's own body
                    // resolves to `this` and is skipped; other predators (FaunaDiets.IsPrey false)
                    // are neighbors, not prey, so predators don't cannibalize. Predation
                    // ignores domain - it is a diet relationship, not a team fight - so
                    // predators always have prey even in a single-domain cell.
                    if (diet == FaunaDiet.Predator && prism is HealthPrism preyBody)
                    {
                        // Stamped owner (field read) instead of a GetComponentInParent walk
                        // per neighbor per tick; the walk-and-backfill fallback preserves
                        // the nearest-Fauna-ancestor semantics for unstamped species.
                        var prey = preyBody.ResolveOwnerFauna();
                        if (prey && prey != this && FaunaDiets.IsPrey(prey.Diet))
                        {
                            // Prey bodies never repel a hunting predator — a shark doesn't
                            // avoid its dinner. Environment prisms (flora / trails / other
                            // predators) keep their separation push below, so the predator
                            // still maneuvers around obstacles to reach its prey. The actual
                            // kill is mouth-driven: TryDevourPreyAtMouth (per-frame) devours
                            // prey within a danger-prism length of the mouth.
                            neighborCount++;
                            continue;
                        }
                        // Not prey (flora / another predator's body): predators don't eat
                        // prism mass, so fall through for separation only - the consume
                        // calls below are gated to Herbivore.
                    }

                    // Handle other fauna/health prisms
                    if (prism is HealthPrism otherHealthBlock)
                    {
                        neighborCount++;

                        // Herbivore: one edibility check per prism decides BOTH roles —
                        // FOOD ATTRACTS AND NEVER REPELS (edible prisms are feed candidates,
                        // exempt from separation), while non-edible mass (own canopy, the
                        // nucleus claim, fauna bodies) keeps pushing us away. Flora are
                        // HealthPrisms, so before this split a brittlestar's own food
                        // repelled it from separationRadius (70) out while feeding needed
                        // consumeRadius (40) — approach geometry decided whether it ever ate,
                        // which read as "swims past a lot of mass before feeding".
                        // (The diet rule is spatialized through Cell.IsPreyForHerbivore —
                        // see IsEdibleForHerbivore. Intentional feeding: don't vacuum;
                        // remember the NEAREST edible prism, UpdateFeeding approaches it,
                        // turns to face it, and only then starts the suction.)
                        if (diet == FaunaDiet.Herbivore && IsEdibleForHerbivore(prism, prismPosition))
                        {
                            // A painted prism ranks closer (PaintedPrey: an Angler's paint is preferred, never forced).
                            float rank = PaintedPrey.Rank(prism, sqr);
                            if (rank < bestFeedSqr)
                            {
                                bestFeedSqr = rank;
                                feedCandidate = prism;
                            }
                            continue;
                        }

                        bool sameDomain = otherHealthBlock.LifeForm && otherHealthBlock.LifeForm.domain == domain;

                        if (sqr < separationRadiusSqr && !(dropFriendlyAvoidance && sameDomain))
                            separation += diff / sqr;

                        continue;
                    }

                    // Handle blocks (trail prisms) — same spatialized diet rule as above
                    // (plain prisms never contributed separation here, so only the
                    // feed-candidate role applies).
                    if (diet == FaunaDiet.Herbivore)
                    {
                        float rank = PaintedPrey.Rank(prism, sqr);
                        if (rank < bestFeedSqr && IsEdibleForHerbivore(prism, prismPosition))
                        {
                            bestFeedSqr = rank;
                            feedCandidate = prism;
                        }
                    }
                }
            }

            // Herbivore intent: adopt the tick's nearest edible prism as the feed target
            // (unless mid-suction-hold) and beeline for it — the visible approach is what
            // makes the grazing read as deliberate.
            if (diet == FaunaDiet.Herbivore)
            {
                // A leashed creature eats only what its holder orders (re-checked by its own diet); unordered, it follows
                // and does not graze.
                if (Leash != null) feedCandidate = LeashedMeal();
                if (!IsFeedingHold)
                    _feedTarget = feedCandidate;
                if (_feedTarget && !_feedTarget.destroyed)
                    goalDirection = (_feedTarget.transform.position - transform.position).normalized;
            }

            averageSpeed = neighborCount > 0
                ? (averageSpeed > 0 ? averageSpeed / neighborCount : currentVelocity.magnitude)
                : currentVelocity.magnitude;

            float separationWeight = Mathf.Max(0f, data.separationWeight);
            float goalWeight = Mathf.Max(0f, data.goalWeight);

            // While feeding owns the body (hovering at the meal, turning to face it,
            // holding through the suction), don't overwrite its velocity/rotation with
            // the steering result — steering resumes when the mouthful is gone.
            if (IsFeedingEngaged)
                return;

            // Degenerate steering is a PERMANENT stall, so it must never reach the
            // velocity. `Vector3.normalized` returns ZERO for a ~zero vector, which zeroes
            // currentVelocity; the creature then stops moving, so the next tick recomputes
            // the identical zero from the identical position and it is frozen for life
            // (it just hangs there until it starves). Two ways in: the creature reaches
            // its goal exactly (goalDirection → zero), or separation cancels the goal pull.
            // This is what parked brittlestars against Skim Race's track — the crystal they
            // seek at Calm sits on the track, and once shielded prisms stopped being valid
            // feed targets there was no _feedTarget left to override goalDirection. Keep
            // the last heading instead: swimming on always re-acquires a goal.
            Vector3 steering = (separation * separationWeight) + (goalDirection * goalWeight);
            if (steering.sqrMagnitude > DegenerateSteeringSqr)
                desiredDirection = steering.normalized;
            else if (desiredDirection.sqrMagnitude <= DegenerateSteeringSqr)
                desiredDirection = transform.forward;

            float speedMult = GetAggressionSpeedMultiplier();
            // Active pursuit: a predator with live prey in its sights closes noticeably
            // faster than it cruises.
            if (diet == FaunaDiet.Predator && _targetPrey)
                speedMult *= Mathf.Max(1f, data.pursuitSpeedMultiplier);
            float minSpeed = MinSpeed * speedMult;
            float maxSpeed = Mathf.Max(minSpeed, MaxSpeed * speedMult);

            // A THROW: the leash asks for more than this creature's own top speed (the Angler's 150 u/s sling), so the
            // leash owns the motion until the throw ends. Clamping it to the wild maxSpeed here cut every throw to
            // ~30 u/s each tick (ANGLER.md follow-up 11). Ordinary leash orders (follow, gather, eat, hunt) ask for no
            // more than the creature's own top speed and keep the flock's steering as before.
            if (LeashOwnsSpeed(maxSpeed)) return;

            currentVelocity = desiredDirection * Mathf.Clamp(averageSpeed, minSpeed, maxSpeed);

            if (currentVelocity != Vector3.zero && SafeLookRotation.TryGet(currentVelocity, out var rotation, this))
                desiredRotation = rotation;
            else
                desiredRotation = transform.rotation;
        }

        // --- Intentional feeding (herbivore, per-frame) ----------------------

        /// <summary>True while holding position/facing until the current mouthful's suction completes.</summary>
        bool IsFeedingHold => Time.time < _feedHoldUntil;

        /// <summary>
        /// True while feeding owns movement: either mid-suction-hold, or hovering inside
        /// the minimum feeding distance of a live target while turning to face it.
        /// </summary>
        bool IsFeedingEngaged =>
            IsFeedingHold ||
            (_feedTarget && !_feedTarget.destroyed &&
             (_feedTarget.transform.position - transform.position).sqrMagnitude <= _consumeRadiusSqr);

        /// <summary>True while feeding owns movement (a species' own swim holds steady through it).</summary>
        protected bool FeedingEngaged => IsFeedingEngaged;

        /// <summary>
        /// Same edibility rule the old inline consume used: HealthPrisms must belong to a
        /// LifeForm (fauna bodies carry none — herbivores never eat creatures), and the
        /// diet is spatialized through Cell.IsPreyForHerbivore (nucleus interior = the
        /// territorial claim, never consumed; exterior = voracious any-domain; no nucleus
        /// = legacy opposing-domain rule). Shielded mass is food only in a Frenzy cell or for a
        /// herd whose holder allows it, and super-shielded mass never (Fauna.IsInedibleShield) —
        /// targeting an inedible one is a feed-hold the creature can never finish, which is what
        /// stuck brittlestars on Skim Race's track prisms.
        /// </summary>
        bool IsEdibleForHerbivore(Prism prism) =>
            prism && !prism.destroyed && IsEdibleForHerbivore(prism, prism.transform.position);

        /// <summary>The same rule for a caller that already holds the prism's position (the behaviour tick's scan
        /// reads it once per prism).</summary>
        bool IsEdibleForHerbivore(Prism prism, Vector3 prismPosition)
        {
            if (!prism || prism.destroyed) return false;
            if (IsInedibleShield(prism)) return false;
            if (prism is HealthPrism hp)
            {
                var lifeForm = hp.LifeForm;
                if (!lifeForm) return false;
                return cell != null
                    ? IsPreyForMe(prismPosition, lifeForm.domain)
                    : lifeForm.domain != domain;
            }
            return cell != null
                ? IsPreyForMe(prismPosition, prism.Domain)
                : prism.Domain != domain;
        }

        /// <summary>
        /// Per-frame feeding sequence: approach (steering) → arrive inside consumeRadius
        /// (the minimum feeding distance — the creature never needs to be right on the
        /// prisms) → brake to a hover and TURN toward the meal → once facing it, start
        /// the suction (ConsumeMouthful) → hold facing until the suction shader has
        /// pulled the prisms entirely in.
        /// </summary>
        void UpdateFeeding()
        {
            if (IsFeedingHold)
            {
                FaceFeedFocus();
                BrakeToHover();
                return;
            }

            // A suction hold just finished: CHAIN straight to the next edible prism
            // still inside feeding range (one small index query per completed
            // mouthful), so a creature parked at a buildup keeps eating mouthful
            // after mouthful instead of drifting until the next behavior tick
            // re-targets — it feeds more than it swims. Resumes roaming only when
            // the local patch is actually clear.
            if (_feedHoldUntil > 0f)
            {
                _feedHoldUntil = -1f;
                if (!_feedTarget || _feedTarget.destroyed)
                    _feedTarget = Leash != null ? LeashedMeal() : FindNearestEdibleInFeedingRange();
            }

            // Leashed: the order IS the meal, re-read every frame so a new order (a throw, a recall) takes over at once.
            if (Leash != null) _feedTarget = LeashedMeal();

            var target = _feedTarget;
            if (!target || target.destroyed)
            {
                _feedTarget = null;
                return;
            }

            Vector3 toTarget = target.transform.position - transform.position;
            if (toTarget.sqrMagnitude > _consumeRadiusSqr)
                return; // still approaching — the behavior tick's steering owns movement

            _feedFocusPoint = target.transform.position;
            FaceFeedFocus();
            BrakeToHover();
            if (Vector3.Angle(transform.forward, toTarget) <= data.feedingFacingAngle)
                ConsumeMouthful(target);
        }

        /// <summary>
        /// The client puppet's whole behavior: eat what is already within reach on THIS peer.
        /// It reuses the authority path's own mouthful — same diet predicates, same cluster
        /// query, same suction — so there is no second copy of the diet rules to drift.
        /// A PREDATOR puppet does nothing: which creature gets eaten is a decision, and the
        /// server's <see cref="Fauna.Predated"/> already replicates the result.
        /// </summary>
        void UpdatePuppetGraze()
        {
            if (diet != FaunaDiet.Herbivore) return;

            // UpdateBehavior normally publishes these; the puppet skips it, so set the same
            // aggression-scaled radius here rather than feeding against a stale zero.
            _consumeRadius = ConsumeRadius * GetAggressionConsumeRadiusMultiplier();
            _consumeRadiusSqr = _consumeRadius * _consumeRadius;

            if (_feedHoldUntil > Time.time) return;

            var target = FindNearestEdibleInFeedingRange();
            if (target) ConsumeMouthful(target);
        }

        /// <summary>
        /// One deliberate bite: suction the faced target plus edible prisms clustered
        /// around it toward this creature (the suction sink tracks us), then hold facing
        /// for consumeHoldSeconds so the creature watches its meal all the way in. One
        /// small index query per BITE — not per behavior tick.
        /// </summary>
        void ConsumeMouthful(Prism target)
        {
            _feedFocusPoint = target.transform.position;
            _feedHoldUntil = Time.time + data.consumeHoldSeconds;
            _feedTarget = null;

            int bites = 0;
            Prism gnawed = null;
            if (IsEdibleForHerbivore(target))
            {
                float meal = Mathf.Max(0f, target.Volume);   // read before the consume (round 11f: the stomach is conserved)
                var result = BiteMass(target, transform, domain, PLAYER_NAME, true);
                if (result == BiteResult.Ate) NotifyFed(meal);
                else if (result == BiteResult.Gnawed) gnawed = target;
                if (result != BiteResult.None) bites++;
            }

            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            int found = spatialIndex != null && spatialIndex.IsAvailable && FeedingClusterRadius > 0f
                ? spatialIndex.QuerySphere(_feedFocusPoint, FeedingClusterRadius, FeedScratch)
                : 0;
            for (int i = 0; i < found && bites < data.maxClusterBites; i++)
            {
                var prism = FeedScratch[i];
                if (prism == target || !IsEdibleForHerbivore(prism)) continue;
                float meal = Mathf.Max(0f, prism.Volume);
                var result = BiteMass(prism, transform, domain, PLAYER_NAME, true);
                if (result == BiteResult.Ate) NotifyFed(meal);
                if (result != BiteResult.None) bites++;
            }

            // Armour still standing after a bite of wear: come back to it once this hold ends.
            if (gnawed && !gnawed.destroyed) _feedTarget = gnawed;

            // Someone else got the whole mouthful first — nothing to watch, resume roaming.
            if (bites == 0)
                _feedHoldUntil = 0f;
        }

        /// <summary>
        /// Nearest edible prism within the (aggression-scaled) consume radius — the
        /// mouthful-chaining query. Bounded and infrequent: one QuerySphere per
        /// COMPLETED mouthful (every consumeHoldSeconds at most), never per frame.
        /// </summary>
        Prism FindNearestEdibleInFeedingRange()
        {
            if (_consumeRadius <= 0f) return null;
            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            if (spatialIndex == null || !spatialIndex.IsAvailable) return null;

            int found = spatialIndex.QuerySphere(transform.position, _consumeRadius, FeedScratch);
            Prism best = null;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < found; i++)
            {
                var prism = FeedScratch[i];
                if (!IsEdibleForHerbivore(prism)) continue;
                float d = (prism.transform.position - transform.position).sqrMagnitude;
                if (d < bestSqr) { bestSqr = d; best = prism; }
            }
            return best;
        }

        void FaceFeedFocus()
        {
            if (SafeLookRotation.TryGet(_feedFocusPoint - transform.position, out var rotation, this))
                desiredRotation = rotation;
        }

        void BrakeToHover()
        {
            currentVelocity = Vector3.Lerp(currentVelocity, Vector3.zero,
                Mathf.Clamp01(Time.deltaTime * data.feedingBrakeSharpness));
        }

        // --- The leash (Fauna.Leash, per-frame) ------------------------------

        /// <summary>The holder's ordered meal if THIS creature may eat it (its own diet decides), else null.</summary>
        Prism LeashedMeal()
        {
            var meal = Leash?.OrderedMeal(this);
            return meal && IsEdibleForHerbivore(meal) ? meal : null;
        }

        /// <summary>
        /// Per-frame steer toward the holder's goal, the predator's homing (<see cref="UpdateHunting"/>) generalised: the
        /// heading slerps toward the goal at the holder's turn rate (or this creature's own rotationLerpSpeed) and the
        /// speed eases to the holder's at 2.5/s. The behaviour tick's separation still applies on its own cadence.
        /// A species may answer more slowly (<see cref="LeashTurnScale"/>, <see cref="LeashSpeedEase"/>) and choose
        /// its own up (<see cref="LeashUp"/>).
        /// </summary>
        void SteerOnLeash()
        {
            if (!Leash.TrySteer(this, out var goal, out float speed, out float turnRate)) return;
            Vector3 to = goal - transform.position;
            if (to.sqrMagnitude < 1e-4f) return;
            float current = currentVelocity.magnitude;
            Vector3 heading = current > 1e-3f ? currentVelocity / current : transform.forward;
            float turn = (turnRate > 0f ? turnRate : Mathf.Max(0.01f, data.rotationLerpSpeed)) * LeashTurnScale;
            heading = Vector3.Slerp(heading, to.normalized, Mathf.Clamp01(Time.deltaTime * turn));
            current = Mathf.Lerp(current, Mathf.Max(0f, speed) * LeashSpeedScale, Mathf.Clamp01(Time.deltaTime * LeashSpeedEase));
            currentVelocity = heading * current;
            if (current > 1e-3f && SafeLookRotation.TryGet(currentVelocity, LeashUp(heading), out var rotation, this))
                desiredRotation = rotation;
        }

        /// <summary>How sharply this species answers its holder's turn rate: 1 for every creature, less for one that
        /// banks slowly (the Ray's glide).</summary>
        protected virtual float LeashTurnScale => 1f;

        /// <summary>How fast this species' speed eases to its holder's, per second: 2.5 for every creature, less for
        /// one that is slow to gain speed and slow to lose it.</summary>
        protected virtual float LeashSpeedEase => 2.5f;

        /// <summary>The share of its holder's speed this species swims at right now: 1 for every creature, more and
        /// then less for one that swims in pulses (a kick, then a glide).</summary>
        protected virtual float LeashSpeedScale => 1f;

        /// <summary>The up a leashed creature flies with on <paramref name="heading"/>: the world's, for every creature
        /// with a belly. A body with no up (two identical faces) may take its rider's instead.</summary>
        protected virtual Vector3 LeashUp(Vector3 heading) => Vector3.up;

        public override void LeashLaunch(Vector3 velocity)
        {
            if (!IsSimAuthority || !IsFinite(velocity)) return;
            currentVelocity = velocity;
            if (velocity.sqrMagnitude > 1e-6f && SafeLookRotation.TryGet(velocity, out var rotation, this))
                desiredRotation = rotation;
        }

        public override float LeashTopSpeed => data ? MaxSpeed * GetAggressionSpeedMultiplier() : 0f;
        public override float LeashMinSpeed => data ? MinSpeed : 0f;
        public override float LeashMouthReach => data ? ConsumeRadius * GetAggressionConsumeRadiusMultiplier() : 0f;
        public override bool LeashCanEat(Prism prism) => IsEdibleForHerbivore(prism);

        // --- Possession (Fauna.Possession) -------------------------------------

        /// <summary>A predator's suction sink sits at its danger-prism centroid (its jaws); a grazer eats at its root.</summary>
        public override Transform PossessionMouth => _mouth ? _mouth : transform;

        /// <summary>The creature's own feeding reach: the mouthful's cluster, or a predator's attack range.</summary>
        public override float PossessionMouthReach => data
            ? Mathf.Max(6f, CosmicShore.Utility.MathfNoAlloc.Max(ConsumeRadius, FeedingClusterRadius, AttackRange))
            : base.PossessionMouthReach;

        public override float PossessionTopSpeed => data ? MaxSpeed : base.PossessionTopSpeed;

        protected override void OnPossessionChanged(bool possessed)
        {
            // drop whatever meal or prey the creature had picked for itself: the rider decides now (or, leaving, it
            // picks again on its next tick)
            _feedTarget = null;
            _feedHoldUntil = -1f;
            _targetPrey = null;
        }

        // --- Hunting (predator, per-frame) -----------------------------------

        /// <summary>
        /// Per-frame pursuit: home the velocity onto the LIVE prey position between
        /// behavior ticks so the chase tracks a fleeing target (the tick's full steering
        /// — separation from environment prisms, i.e. obstacle avoidance — still applies
        /// each tick), then devour any prey within a danger-prism length of the mouth.
        /// </summary>
        void UpdateHunting()
        {
            // Hunt pulses: the window can close mid-chase — break off immediately.
            // While resting the predator neither homes nor devours, so even prey
            // swimming straight into its jaws survives until the next window.
            if (!IsHuntWindow)
            {
                _targetPrey = null;
                return;
            }

            if (_targetPrey && !_targetPrey.IsAlivePrey)
                _targetPrey = null;

            var prey = _targetPrey;
            if (prey)
            {
                prey.NotifyHunted();   // a swarm member's proxy must not be retired mid-chase (§16.3)
                Goal = prey.transform.position;
                Vector3 toPrey = Goal - transform.position;
                float speed = currentVelocity.magnitude;
                if (speed > 0.01f && toPrey.sqrMagnitude > 0.01f)
                {
                    currentVelocity = Vector3.Slerp(currentVelocity / speed, toPrey.normalized,
                        Mathf.Clamp01(Time.deltaTime * data.pursuitAgility)) * speed;
                    if (SafeLookRotation.TryGet(currentVelocity, out var rotation, this))
                        desiredRotation = rotation;
                }
            }

            TryDevourPreyAtMouth();
        }

        /// <summary>
        /// The attack: any live, non-immune herbivore whose root comes within
        /// <see cref="AttackRange"/> of the mouth (danger-prism centroid) is devoured — it breaks
        /// apart and its prisms suction into the mouth (Predated with a devour target).
        /// Pure math against the cell's small fauna registry, every frame: no physics,
        /// no contact — so the kill is deterministic ("flawless") and the danger prisms
        /// are never disturbed by the prey being eaten, while staying fully vulnerable
        /// to vessels and projectiles. Handles a whole school swimming into the mouth.
        /// </summary>
        void TryDevourPreyAtMouth()
        {
            float attackRangeSqr = AttackRange * AttackRange;
            if (!_mouth || attackRangeSqr <= 0f) return;
            var host = cell;
            if (host == null) return;

            Vector3 mouthPos = _mouth.position;
            var fauna = host.LiveFauna;
            for (int i = 0; i < fauna.Count; i++)
            {
                var f = fauna[i];
                if (!f || f == this || !FaunaDiets.IsPrey(f.Diet)) continue;
                if (!f.IsAlivePrey || f.IsPredationImmune) continue;
                if ((f.transform.position - mouthPos).sqrMagnitude > attackRangeSqr) continue;

                // Predated() respects the prey's post-spawn immunity window and returns
                // false if the prey couldn't be eaten — only feed on a real kill.
                if (f.Predated(PLAYER_NAME, _mouth))
                    NotifyFed(f.SurrenderedMeal);
            }

            // A school of swarm members swimming into the mouth: most are DATA, so the registry cannot see them
            // (Docs/SWARM_FAUNA.md §16.3, §19). The ones in reach come back as real creatures.
            if (VirtualFauna.Any)
            {
                s_swarmPrey.Clear();
                VirtualFauna.PreyInReach(mouthPos, AttackRange, this, true, s_swarmPrey);
                for (int i = 0; i < s_swarmPrey.Count; i++)
                {
                    var f = s_swarmPrey[i];
                    if (f && f.Predated(PLAYER_NAME, _mouth))
                        NotifyFed(f.SurrenderedMeal);
                }
            }
        }

        static readonly List<Fauna> s_swarmPrey = new(16);

        static readonly Unity.Profiling.ProfilerMarker s_pmUpdate = new("Fauna.Light.Update");
        void Update()
        {
            using var __pm = s_pmUpdate.Auto();
            // A puppet's pose belongs to its cell's stream (FaunaPopulationSync interpolates it in,
            // earlier in the frame): integrating a local velocity on top would fight it. The MOVERS
            // CONTRACT still applies on every peer though — the body prisms are registered, moving
            // mass, so their index entries must follow the replicated pose or this peer's AOE and
            // fauna senses would target the spawn point forever.
            if (!IsSimAuthority)
            {
                NotifyBodyPrismsMoved();
                return;
            }

            // A species may swim its own way between flock ticks (SwimThisFrame: the shapeshifters' school by size). The
            // tick's velocity stays its intent; the rider, the leash and the wither keep the motion as it was.
            Vector3 swim = currentVelocity;
            // A murmuration species (MurmurationDataSO: Spindle Swifts, Kite Tail, Hourglass Swarm, Flashburst) flies
            // its flock's rule instead; feeding, a rider, a leash and the wither keep the motion as it was, and a hungry
            // member leaves the flock to forage on the tick's steering, then rejoins fed.
            if (data is MurmurationDataSO flockData && !_withering && !IsPossessed && Leash == null && !IsFeedingEngaged &&
                FlockStomachShare > flockData.ForageBelow &&
                MurmurationFlock.TrySwim(this, flockData, cell ? cell.transform.position : Vector3.zero, currentVelocity,
                                         Time.deltaTime, out swim))
            {
                currentVelocity = swim;
                if (swim.sqrMagnitude > 1e-4f && SafeLookRotation.TryGet(swim, out var flockHeading, this))
                    desiredRotation = flockHeading;
            }
            else if (!_withering && data && !IsPossessed && Leash == null &&
                SwimThisFrame(currentVelocity, Time.deltaTime, out swim) &&
                !IsFeedingEngaged && swim.sqrMagnitude > 1e-4f && SafeLookRotation.TryGet(SwimForward(swim), SwimUp(swim), out var heading, this))
                desiredRotation = heading;

            swim = SmoothSteering(swim, flockData: data is MurmurationDataSO);

            transform.position += swim * Time.deltaTime;
            // Movers contract: the body prisms are registered mass - keep their
            // stored index positions tracking the swimming creature.
            NotifyBodyPrismsMoved();

            if (!_withering && data)
            {
                if (IsPossessed)
                {
                    // the rider's sticks steer any diet (Fauna.Possession); a predator's jaws still close on prey in reach
                    SteerOnLeash();
                    if (diet == FaunaDiet.Predator) TryDevourPreyAtMouth();
                }
                else if (diet == FaunaDiet.Herbivore)
                {
                    using (s_FeedMarker.Auto()) UpdateFeeding();
                    if (Leash != null && !IsFeedingEngaged) SteerOnLeash();
                }
                else if (diet == FaunaDiet.Predator)
                {
                    using (s_HuntMarker.Auto()) UpdateHunting();
                }
            }

            float lerpSpeed = data ? Mathf.Max(0f, data.rotationLerpSpeed) : 5f;
            var t = Mathf.Clamp(Time.deltaTime * lerpSpeed, 0f, 0.99f);

            transform.rotation = Quaternion.Lerp(transform.rotation, desiredRotation, t);
        }

        /// <summary>
        /// Optional steering smoothing (<see cref="LightFaunaDataSO.steeringSmoothingSeconds"/>, 0 = off, today's
        /// behaviour). A school or flock tick sets the velocity in steps and nudges; the body swims and faces a low-passed
        /// copy of it, so its path and heading stay one smooth line and the learned turn field (GrownLimbDriver) bends
        /// the body for real turns instead of shivering with every nudge. Bench (vertex-turns REPORT Part 5, 9 unseen
        /// bodies, jostled swimming, balanced field): 0.2 s cuts the field's wobble 44% and its slip 29%. A rider, a
        /// leash, feeding and murmuration species are left exactly as they were. Heading follows the smoothed steering
        /// only while nothing else (a meal, the hunt's aim) is choosing it.
        /// </summary>
        Vector3 SmoothSteering(Vector3 swim, bool flockData)
        {
            float tau = data ? data.steeringSmoothingSeconds : 0f;
            if (tau <= 0f || _withering || IsPossessed || Leash != null || flockData)
            {
                _steerLive = false;
                return swim;
            }
            if (!_steerLive) { _steer = swim; _steerLive = true; }
            _steer = Vector3.Lerp(_steer, swim, 1f - Mathf.Exp(-Time.deltaTime / tau));
            if (!IsFeedingEngaged && _steer.sqrMagnitude > 1e-4f && SafeLookRotation.TryGet(_steer, out var heading, this))
                desiredRotation = heading;
            return _steer;
        }

        /// <summary>How full the stomach is, 0..1 (1 for a creature that never starves): a murmuration member emptier
        /// than its flock's <see cref="MurmurationDataSO.ForageBelow"/> leaves the flock to forage.</summary>
        float FlockStomachShare => starvationSeconds > 0f
            ? Mathf.Clamp01(StomachVolume / (stomachCapacity > 0f ? stomachCapacity : CellPhaseThresholds.NominalPrismVolume))
            : 1f;

        /// <summary>The up a creature swimming its own way (<see cref="SwimThisFrame"/>) faces with along
        /// <paramref name="swim"/>: the world's, unless a species rolls (a shapeshifter in a mimic lies along the shape's
        /// surface).</summary>
        protected virtual Vector3 SwimUp(Vector3 swim) => Vector3.up;

        /// <summary>The way a creature swimming its own way faces: along <paramref name="swim"/>, unless a species draws
        /// its body along another line (a folded shapeshifter leans along the spine it patrols).</summary>
        protected virtual Vector3 SwimForward(Vector3 swim) => swim;

        /// <summary>
        /// A species' own swimming between flock ticks: given the tick's velocity (its <paramref name="intent"/>: goal,
        /// meal and the push of prisms), the velocity it moves at this frame. True when it swims its own way (it then
        /// faces where it swims); false, the default, keeps the tick's velocity. Not called while possessed, leashed or
        /// withering. The shapeshifters school by size here (<see cref="ShapeshifterFauna"/>).
        /// </summary>
        protected virtual bool SwimThisFrame(Vector3 intent, float dt, out Vector3 velocity)
        {
            velocity = intent;
            return false;
        }

        static bool IsFinite(Vector3 v) =>
            float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z);
    }
}
