using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using System.Linq;

namespace CosmicShore.Gameplay
{
    public enum BoidCollisionEffects
    {
        Attach = 0,
        Explode = 1,
    }

    public class Boid : Fauna
    {
        [Header("Detection Settings")]
        [SerializeField] float cohesionRadius = 10.0f;
        [SerializeField] float behaviorUpdateRate = 1.5f;
        [SerializeField] float separationRadius = 5f;
        [SerializeField] float trailBlockInteractionRadius = 10f;

        [Header("Behavior Weights")]
        [SerializeField] float separationWeight = 1.5f;
        [SerializeField] float alignmentWeight = 1.0f;
        [SerializeField] float cohesionWeight = 1.0f;
        [SerializeField] float goalWeight = 1.0f;

        [Header("Speed Settings")]
        [SerializeField] float minSpeed = 2.0f;
        [SerializeField] float maxSpeed = 5.0f;
        [Tooltip("Speed multiplier applied to a FORAGER while it is hunting mass (the cell has " +
                 "registered prisms to clear). Lets the swarm dash between concentrations and " +
                 "clear them quickly. Drops back to 1x when there's no mass (idling at the crystal).")]
        [SerializeField] float huntSpeedMultiplier = 10f;

        [Header("Goal Settings")]
        public Transform DefaultGoal;
        public Vector3 target = Vector3.zero;

        public float normalizedIndex;

        [Header("Mound Settings")]
        public Transform Mound;

        [SerializeField]
        Prism healthPrism;

        Vector3 currentVelocity;
        Vector3 desiredDirection;
        Quaternion desiredRotation;

        /// <summary>Live travel speed - the joust's "must be moving faster" comparison reads this.</summary>
        public override float CurrentSpeed => currentVelocity.magnitude;

        /// <summary>
        /// Layer the Boid flocking/feeding numbers of the config's variant expression on top of
        /// the base (scale / material / starvation / audio). Sentinel -1 keeps the prefab value;
        /// Forager is a tri-state. This is what lets ONE tadpole prefab express the authored
        /// Mass/Space/Time behavior differences as data (see FaunaVariantTuning).
        /// </summary>
        // The spacing and the reach as READ: a Space school spreads out and feeds from further (FaunaElementalForm).
        float SeparationR => separationRadius * ElementSpread;
        float CohesionR => cohesionRadius * ElementSpread;
        float FeedReach => trailBlockInteractionRadius * ElementReach;

        public override void ApplyVariantTuning(FaunaVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            if (tuning == null) return;

            if (tuning.CohesionRadius >= 0f) cohesionRadius = tuning.CohesionRadius;
            if (tuning.BehaviorUpdateRate >= 0f) behaviorUpdateRate = tuning.BehaviorUpdateRate;
            if (tuning.TrailBlockInteractionRadius >= 0f) trailBlockInteractionRadius = tuning.TrailBlockInteractionRadius;
            if (tuning.SeparationRadius >= 0f) separationRadius = tuning.SeparationRadius;
            if (tuning.FeedingClusterRadius >= 0f) feedingClusterRadius = tuning.FeedingClusterRadius;
            if (tuning.GoalWeight >= 0f) goalWeight = tuning.GoalWeight;
            if (tuning.MinSpeed >= 0f) minSpeed = tuning.MinSpeed;
            if (tuning.MaxSpeed >= 0f) maxSpeed = Mathf.Max(tuning.MaxSpeed, minSpeed);
            if (tuning.Forager != FaunaVariantTuning.TriState.KeepPrefab)
                forager = tuning.Forager == FaunaVariantTuning.TriState.On;
        }

        public bool isKilled = false;
        bool isTraveling = false;
        bool isAttached = false;

        [SerializeField] List<BoidCollisionEffects> collisionEffects;

        [Header("Forager")]
        [Tooltip("ON = this boid is a food-web FORAGER (tadpole): it feeds when it grazes " +
                 "opposing mass (Explode effect) and starves (despawns) after starvationSeconds " +
                 "without feeding, so the swarm self-limits to available trail/flora prey. " +
                 "OFF (default) = drone/mound boid (BoidController) - never feeds or starves.")]
        [SerializeField] bool forager = false;

        [Header("Intentional Feeding (forager)")]
        [Tooltip("A forager must be facing its meal within this many degrees before the " +
                 "suction (Consume) starts — it turns toward the prism it is about to eat " +
                 "instead of grazing everything in radius. trailBlockInteractionRadius is " +
                 "the minimum approach distance (it never needs to touch the prisms).")]
        [SerializeField] float feedingFacingAngle = 30f;
        [Tooltip("Seconds the boid stays facing the spot it is consuming after the suction " +
                 "starts — match the suction shader's travel time (PrismImplosion, 2s) so " +
                 "it watches the prisms all the way in.")]
        [SerializeField] float consumeHoldSeconds = 2f;
        [Tooltip("One mouthful = the faced prism plus edible prisms within this radius of " +
                 "it — keeps swarm cleanup throughput while reading as deliberate bites.")]
        [SerializeField] float feedingClusterRadius = 10f;
        [Tooltip("Cap on prisms consumed per mouthful — bounds the implosion-VFX burst.")]
        [SerializeField] int maxClusterBites = 6;
        [Tooltip("Armour points this species wears off a SHIELDED prism per bite (a shield cracks at 1). 0 = never " +
                 "gnaws shields. Only in a cell that lets armour be food (Cell.ArmourIsFood: the Ark escort's worlds).")]
        [SerializeField, Min(0f)] float shieldBite;
        [Tooltip("Armour points this species wears off a SUPER-SHIELDED prism per bite (cracks at " +
                 "Prism.SuperArmourPoints). 0 = never gnaws super-shields. Only where Cell.ArmourIsFood is set.")]
        [SerializeField, Min(0f)] float superShieldBite;
        [Tooltip("Rotation-speed multiplier while feeding, so the slow boid turn can " +
                 "actually reach the facing angle before the swarm drifts it away.")]
        [SerializeField] float feedingTurnBoost = 4f;
        [Tooltip("How sharply the boid brakes to a hover while feeding (per-second " +
                 "exponential damping of velocity).")]
        [SerializeField] float feedingBrakeSharpness = 4f;

        // Intentional-feeding state: the behavior tick picks the nearest edible prism;
        // per-frame code turns to FACE it before the suction starts and holds facing
        // until the suction shader has pulled the mouthful in.
        Prism _feedTarget;
        Vector3 _feedFocusPoint;
        float _feedHoldUntil = -1f;
        // Where the feed target was when the tick chose it: a target that has moved by the time
        // the mouth reaches it is MOVING mass, which a plate-latching forager hangs on to.
        Vector3 _feedTargetChosenAt;

        // --- Plate latch (FaunaConfigurationSO.PlateLatchSeconds; Scarab Reef's piranha) -----
        // Added at runtime from the config, so no prefab carries it and every other deployment
        // of this prefab is untouched. See PlateLatch.
        PlateLatch _latch;
        bool _latchResolved;
        public bool IsLatched => _latch && _latch.IsLatched;

        [Header("Grazing Pacing (drone combat path)")]
        [Tooltip("Upper bound on prisms a DRONE boid (non-forager) damages per FRAME. The " +
                 "behavior tick still finds every edible prism in range, but the death cascade " +
                 "each hit triggers (implosion VFX, cell volume updates, flora reactions) drains " +
                 "at this rate over the following frames instead of landing in one. Pacing only - " +
                 "every queued prism is hit well inside one behavior tick. Foragers do NOT use " +
                 "this path: they feed through the intentional mouthful sequence above, which is " +
                 "already frame-bounded by maxClusterBites + the facing hold. 0 = unpaced legacy " +
                 "burst.")]
        [SerializeField] int maxConsumesPerFrame = 8;

        // Drone Damage cascade, drained at maxConsumesPerFrame. Entries are re-validated
        // at drain time (destroyed / shielded / fauna-body can all change inside the
        // pacing window). Foragers never enqueue here.
        readonly Queue<Prism> _pendingMeals = new();

        BoxCollider blockCollider;

        HealthPrism embeddedHealthPrism;

        // Attribution strings for Consume/Damage, cached once - the inline
        // concat was per-eaten-prism garbage during grazing bursts.
        string _consumerName;
        string _damagerName;

        public BoidManager BoidManager { get; set; }
        public BoidController BoidController { get; set; }

        public override void Initialize(Cell cell)
        {
            base.Initialize(cell); // record the explicit host cell (multi-cell correctness)

            embeddedHealthPrism = GetComponentInChildren<HealthPrism>(true);
            if (!embeddedHealthPrism)
            {
                CSDebug.LogError($"{nameof(Boid)} on {name} has no embedded HealthPrism in children. Scaling cannot work.");
                return;
            }

            blockCollider = embeddedHealthPrism.GetComponent<BoxCollider>();
            if (!blockCollider)
                CSDebug.LogWarning($"{nameof(Boid)} on {name}: embedded HealthPrism has no BoxCollider.");

            // Initialize the body health prism(s) so they actually render and become a real
            // (consumable) health prism. Like LightFauna's body prisms, they start at local
            // scale 0 and only grow once Prism.Initialize fires the scale animator - without
            // this the tadpole has no visible/active health prism. (LightFauna does the same
            // for the brittlestar/shark body.) The cache also powers NotifyBodyPrismsMoved -
            // the per-frame spatial-index position sync for a moving body.
            var bodyPrisms = CacheBodyPrisms();
            for (int i = 0; i < bodyPrisms.Length; i++)
            {
                var hp = bodyPrisms[i];
                if (!hp) continue;
                hp.ChangeTeam(domain);
                hp.Initialize("tadpole");
                SeatAuthoredSize(hp);
            }

            _consumerName = embeddedHealthPrism.PlayerName + " tadpole";
            _damagerName = embeddedHealthPrism.PlayerName + " boid";

            // Locked invariant: every lifeform carries one elemental crystal it drops as
            // a powerup on death (mass conserved). EnsureElementalCrystal uses the prefab's
            // authored crystal if present (validator-enforced fast path) or provisions one;
            // the sealed Fauna.Die drops it on any death path (predation / forager starvation).
            crystal = LifeFormCrystal.EnsureElementalCrystal(this);
            // The crystal is this creature's HEART while it lives: joustable by vessels
            // (Squirrel Space-5 withers via Predated) but never skim-collectable until
            // death drops it. Cleared by ActivateCrystal in the sealed Die path.
            if (crystal) crystal.SetEmbeddedIn(this);
            // The element's armour on the body (Docs/ECOSYSTEM.md §65): Mass shielded, Charge all danger.
            ArmourBody();

            currentVelocity = transform.forward * Random.Range(minSpeed, Mathf.Max(minSpeed, maxSpeed));
            // Update turns toward desiredRotation from the first frame, but the first steering tick waits
            // initialDelay. Left at default it is the zero quaternion, and Quaternion.Lerp toward it asserts
            // ('!CompareApproximately(aScalar, 0.0F)') once the turn step nears 1 (a fast clock or a feeding boost).
            desiredRotation = transform.rotation;
            float initialDelay = normalizedIndex * behaviorUpdateRate;
            StartCoroutine(CalculateBehaviorCoroutine(initialDelay));
        }

        /// <summary>
        /// Foragers (tadpoles) actively HUNT the biggest mass concentration the cell senses
        /// - the densest region of environment prisms across the whole density grid -
        /// regardless of aggression level, so they roam to the trail/flora buildup and clean
        /// it instead of sitting at the crystal/spawn. Emergent (reads the density grid),
        /// NOT track-following. `GetDensestRegionAnyDomain` falls back to the cell anchor
        /// (crystal) when the grid is empty, so an idle swarm gathers at the centre.
        /// Non-foragers (drones) keep the aggression-tiered base goal.
        /// </summary>
        protected override Vector3 ResolveGoal()
        {
            if (forager && cell != null)
            {
                Vector3 goal = cell.GetDensestRegionAnyDomain();
                // Centre focus (per-deployment, FaunaConfigurationSO.CenterFocusBias):
                // pull the forager's roaming goal toward the cell centre so the swarm
                // lingers on the central canopy. One lerp per goal update; 0 = off
                // (keep 0 for far-ranging deployments like the Skim Race cleanup swarm).
                float bias = SourceConfig ? SourceConfig.CenterFocusBias : 0f;
                return bias > 0f ? Vector3.Lerp(goal, cell.transform.position, bias) : goal;
            }
            return base.ResolveGoal();
        }

        IEnumerator CalculateBehaviorCoroutine(float initialDelay)
        {
            if (initialDelay > 0f)
                yield return new WaitForSeconds(initialDelay);
            else
                // Never run the first behavior tick synchronously inside StartCoroutine:
                // reproduction spawns offspring from a parent that is mid-iteration over
                // the shared Fauna.OverlapScratch, and an immediate OverlapSphereNonAlloc
                // here would clobber the parent's snapshot.
                yield return null;

            while (true)
            {
                // Forager swarms (tadpoles) self-limit to available prey: a boid that hasn't
                // grazed in starvationSeconds despawns, so the swarm thins out when there's no
                // opposing mass left to eat (and its per-boid CPU cost drops with it). Gated
                // on `forager` so drone/mound boids (BoidController) never starve.
                if (forager && IsStarving && IsSimAuthority)
                {
                    Die(StarvationKiller);
                    yield break;
                }

                // POSSESSED (Fauna.Possession): the rider steers every frame (Update) and decides every meal, so the tick
                // flocks, attaches and grazes nothing. The starvation test above still runs.
                if (IsPossessed && IsSimAuthority)
                {
                    yield return CosmicShore.Utility.WaitCache.About(behaviorUpdateRate);
                    continue;
                }

                if (!isAttached)
                {
                    target = Goal;      // Check it later
                    // The leash (Fauna.Leash): a leashed forager's target is its holder's goal (through Goal's pens).
                    if (Leash != null && Leash.TrySteer(this, out var leashGoal, out _, out _))
                    {
                        Goal = leashGoal;
                        target = Goal;
                    }
                }

                // A replicated puppet takes the GRAZING half of the tick and none of the
                // deciding half: no flocking, no steering, no starvation, no attach. Grazing is
                // kept deliberately — fauna consumption is the only legal down-force on mass
                // (mass is conserved, nothing decays), so a client whose swarm ate nothing would
                // accumulate prisms with no sink and the perf win would land on the host alone.
                if (IsSimAuthority)
                    CalculateBehavior();
                else
                    UpdatePuppetGraze();
                // Jitter the cadence ±10% so boids spawned in the same burst drift
                // out of phase instead of ticking (and paying their consume
                // cascades) in the same frame forever - a phase-locked swarm lands
                // several full behavior ticks on one frame at a regular beat.
                yield return CosmicShore.Utility.WaitCache.About(behaviorUpdateRate * Random.Range(0.9f, 1.1f));
            }
        }

        /// <summary>The up a turn toward <paramref name="forward"/> keeps. A boid rights itself to the world's +y; a celestial
        /// species with no sense of up (the /fauna-creation skill, law L6) overrides this with an up it carries
        /// (<see cref="CelestialFrame"/>, <see cref="BeeFauna"/>). Every rotation this class writes asks it.</summary>
        protected virtual Vector3 SteeringUpFor(Vector3 forward) => Vector3.up;

        void CalculateBehavior()
        {
            // A rider holds its plate between ticks: no flocking, no new meal. The tick's one job
            // for it is the scare check (one physics overlap, never per frame).
            if (IsLatched)
            {
                if (_latch.IsScared(transform.position) || Leash != null) ReleaseLatch();
                return;
            }

            // The cell's fauna path corridor (Cell.SetFaunaPathCorridor): a flock target (a prism it is drawn to, its
            // DefaultGoal, a mound) is written straight to `target`, past Goal's pens, so the corridor is applied here
            // too - the target moves to the corridor wall, and a boid inside it heads out. Steering only, never a wall.
            if (cell && cell.FaunaPathCorridor.IsActive)
                target = cell.FaunaPathCorridor.PushOut(target, transform.position);

            if (isAttached)
            {
                Vector3 toTarget = target - transform.position;
                if (toTarget.sqrMagnitude > DegenerateSteeringSqr)
                    desiredDirection = toTarget.normalized;
                else if (desiredDirection.sqrMagnitude <= DegenerateSteeringSqr)
                    desiredDirection = transform.forward;
                currentVelocity = desiredDirection * Mathf.Clamp(currentVelocity.magnitude, minSpeed, maxSpeed);

                if (SafeLookRotation.TryGet(currentVelocity, SteeringUpFor(currentVelocity), out var rotation, this))
                    desiredRotation = rotation;
                else
                    desiredRotation = transform.rotation;

                return;
            }

            Vector3 separation = Vector3.zero;
            Vector3 alignment = Vector3.zero;
            Vector3 cohesion = Vector3.zero;
            Vector3 goalDirection = target - transform.position;
            Vector3 blockAttraction = Vector3.zero;

            // Squared-distance space: every per-neighbor use of `distance` below is either a
            // radius threshold or the inverse-square weight diff.normalized/distance - and
            // diff.normalized/distance == (diff/|diff|)/|diff| == diff/diff.sqrMagnitude - so
            // no per-neighbor sqrt is needed. Radii are squared once per behavior tick here.
            float separationRadiusSqr = SeparationR * SeparationR;
            float trailBlockInteractionRadiusSqr = FeedReach * FeedReach;

            float averageSpeed = 0.0f;
            int separatedBoidCount = 0;

            // Intentional feeding: the tick SELECTS the nearest edible prism; the actual
            // face-then-suction sequence runs per-frame in UpdateFeeding.
            Prism feedCandidate = null;
            float bestFeedSqr = float.PositiveInfinity;

            // Everything this scan inspects is a registered prism — neighbor boids are
            // sensed through their body HealthPrisms, attraction/grazing targets ARE
            // prisms - so the whole neighborhood comes from the spatial index
            // (Fauna.PrismScratch snapshot): no physics broadphase, no per-collider
            // GetComponent, no 256-slot truncation in dense fields. Entries can be
            // consumed by our own side effects mid-loop, so each is re-checked.
            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            int prismCount = spatialIndex != null && spatialIndex.IsAvailable
                ? spatialIndex.QuerySphere(transform.position, CohesionR, PrismScratch)
                : 0;

            // The path corridor is a diet pen too (FaunaCorridor: "mass inside it is not prey"): a non-boid prism inside
            // it neither attracts nor feeds this boid, or the race trail would pull the flock straight back onto the path.
            // Only checked when the boid is within CohesionR of the tube, so far flocks pay one ClosestSqr per tick.
            FaunaCorridor corridor = cell && cell.FaunaPathCorridor.IsActive ? cell.FaunaPathCorridor : null;
            if (corridor != null)
            {
                float reach = corridor.Radius + CohesionR;
                if (corridor.ClosestSqr(transform.position, out _) > reach * reach) corridor = null;
            }

            for (int i = 0; i < prismCount; i++)
            {
                Prism otherPrism = PrismScratch[i];
                if (!otherPrism || otherPrism.destroyed) continue;

                // Ignore our own body prism (if present)
                if (blockCollider && otherPrism.gameObject == blockCollider.gameObject) continue;

                // Only HealthPrisms can be fauna bodies. Resolve the owner ONCE per
                // neighbor via the stamped HealthPrism.OwnerFauna (a field read; the
                // walk-and-backfill fallback covers species that never stamp) - the
                // old per-neighbor GetComponentInParent<Boid> + <Fauna> walks were
                // the bulk of this method's self-time in a swarm.
                Fauna ownerFauna = otherPrism is HealthPrism bodyPrism ? bodyPrism.ResolveOwnerFauna() : null;
                Boid otherBoid = ownerFauna as Boid;

                Vector3 diff = transform.position - otherPrism.transform.position;
                float sqr = diff.sqrMagnitude;
                if (sqr == 0f) continue;

                if (otherBoid)
                {
                    cohesion += -diff / sqr;
                    alignment += otherPrism.transform.forward;

                    if (sqr < separationRadiusSqr)
                    {
                        separatedBoidCount++;
                        separation += diff / sqr;
                        averageSpeed += currentVelocity.magnitude;
                    }
                }
                else
                {
                    if (corridor != null && corridor.Contains(otherPrism.transform.position)) continue;
                    blockAttraction += -diff / sqr;

                    // Drones eat OPPOSING-domain mass (combat). Foragers (tadpoles) are cleanup
                    // grazers: they eat prisms of ANY domain — so the dominant trail gets grazed
                    // too, not just the minority — but they must NOT eat shielded prisms
                    // (protected structure like the Skim Race track), other fauna's BODY prisms
                    // (herbivores eating fauna is the predator's job — this also keeps a
                    // predator's danger prisms untouchable by its prey), or nucleus-interior
                    // mass (the territorial claim). One rule, shared with the per-frame
                    // mouthful path and the drone EatPrism recheck: IsEdibleForForager.
                    bool edible = forager
                        ? IsEdibleForForager(otherPrism)
                        : embeddedHealthPrism && otherPrism.Domain != embeddedHealthPrism.Domain;

                    if (sqr < trailBlockInteractionRadiusSqr && embeddedHealthPrism && edible)
                    {
                        foreach (var effect in collisionEffects)
                        {
                            switch (effect)
                            {
                                case BoidCollisionEffects.Attach:
                                    if (!isTraveling)
                                    {
                                        if (!otherPrism.IsSmallest)
                                        {
                                            isAttached = true;
                                            target = otherPrism.transform.position;
                                            otherPrism.Grow(-1);
                                            embeddedHealthPrism.Grow(1);
                                            if (embeddedHealthPrism.IsLargest) StartCoroutine(AddToMoundCoroutine());
                                        }
                                        else if (DefaultGoal) target = DefaultGoal.position;
                                    }
                                    break;

                                case BoidCollisionEffects.Explode:
                                    if (embeddedHealthPrism)
                                    {
                                        if (forager)
                                        {
                                            // Foragers no longer graze inline: remember the
                                            // NEAREST edible prism; UpdateFeeding (per-frame)
                                            // turns to face it BEFORE the suction starts and
                                            // holds facing until it's pulled all the way in.
                                            // A painted prism ranks closer (PaintedPrey: preferred, never forced).
                                            float rank = PaintedPrey.Rank(otherPrism, sqr);
                                            if (rank < bestFeedSqr)
                                            {
                                                bestFeedSqr = rank;
                                                feedCandidate = otherPrism;
                                            }
                                        }
                                        // Drone combat: frame-paced Damage cascade (foragers
                                        // never reach here — they feed through mouthfuls).
                                        else if (maxConsumesPerFrame > 0)
                                            _pendingMeals.Enqueue(otherPrism);
                                        else
                                            EatPrism(otherPrism); // unpaced legacy burst
                                    }
                                    break;
                            }
                        }
                    }
                }
            }

            // Eat the first slice in the tick frame itself so single-prey grazing is
            // frame-identical to the old inline path; Update() drains the rest.
            DrainPendingMeals();

            int totalBoids = prismCount - 1;

            if (totalBoids > 0)
            {
                cohesion /= totalBoids;
                cohesion = (cohesion - transform.position).normalized;
            }

            // Forager intent: adopt the tick's nearest edible prism as the feed target
            // (unless mid-suction-hold). While feeding owns the body (hovering + facing
            // the meal), don't overwrite its velocity/rotation with the flock steering.
            if (forager)
            {
                // Leashed: only the holder's order, re-checked by this forager's own diet; unordered, it does not graze.
                if (Leash != null) feedCandidate = LeashedMeal();
                if (!IsFeedingHold)
                {
                    _feedTarget = feedCandidate;
                    if (feedCandidate) _feedTargetChosenAt = feedCandidate.transform.position;
                }
                if (IsFeedingEngaged)
                    return;
            }

            averageSpeed = separatedBoidCount > 0 ? averageSpeed / separatedBoidCount : currentVelocity.magnitude;

            // Same permanent-stall guard as LightFauna: a steering sum that cancels to
            // ~zero normalizes to Vector3.zero, which zeroes currentVelocity - and a
            // motionless boid recomputes the identical zero from the identical position
            // every tick, so it never recovers. Hold the last heading instead.
            Vector3 steering = (separation * separationWeight)
                               + (alignment * alignmentWeight)
                               + (cohesion * cohesionWeight)
                               + (goalDirection * goalWeight)
                               + blockAttraction;
            if (steering.sqrMagnitude > DegenerateSteeringSqr)
                desiredDirection = steering.normalized;
            else if (desiredDirection.sqrMagnitude <= DegenerateSteeringSqr)
                desiredDirection = transform.forward;

            // Foragers DASH (huntSpeedMultiplier, e.g. 10x) toward a mass concentration so
            // the swarm covers the arena quickly. The dash is ARRIVAL-CAPPED: never faster
            // than "reach the goal around the next behavior tick". The old binary 10x dash
            // covered ~200+ units per 1.5s tick — far past the interaction radius — so a
            // boid overshot the goal between ticks, reversed at 10x, overshot again: a
            // rapid back-and-forth oscillation across a distant goal point that never
            // settled into feeding range. The cap decelerates the approach smoothly (one
            // sqrt per tick). 1x when within range, when the cell is empty, or not a forager.
            float speedMult = 1f;
            if (forager && cell != null && cell.LiveBlockCount > 0)
            {
                float distToGoal = Vector3.Distance(target, transform.position);
                if (distToGoal > FeedReach)
                {
                    float arrivalMult = distToGoal / Mathf.Max(0.05f, maxSpeed * behaviorUpdateRate);
                    speedMult = Mathf.Clamp(arrivalMult, 1f, Mathf.Max(1f, huntSpeedMultiplier));
                }
            }
            // A THROW (the leash asks for more than this boid's own top speed): the leash owns the motion (ANGLER.md
            // follow-up 11, the same guard as LightFauna's).
            if (LeashOwnsSpeed(maxSpeed * speedMult)) return;
            currentVelocity = desiredDirection * Mathf.Clamp(averageSpeed, minSpeed * speedMult, maxSpeed * speedMult);

            desiredRotation = SafeLookRotation.TryGet(currentVelocity, SteeringUpFor(currentVelocity), out var desiredRot, this) ? desiredRot : transform.rotation;
        }

        /// <summary>
        /// Consumes up to maxConsumesPerFrame queued meals. Called once from the
        /// behavior tick (first slice lands in the tick frame) and then from
        /// Update() until the queue empties - always well inside one behavior
        /// cycle, so pacing never reduces what the boid actually eats.
        /// </summary>
        void DrainPendingMeals()
        {
            int budget = maxConsumesPerFrame;
            while (budget-- > 0 && _pendingMeals.Count > 0)
                EatPrism(_pendingMeals.Dequeue());
        }

        /// <summary>
        /// The consume/damage half of the old inline Explode effect, with the
        /// scan's edibility predicate re-checked - inside the pacing window a
        /// flockmate may have eaten the prism (destroyed), a shield may have
        /// engaged, or its owner may have changed.
        /// </summary>
        void EatPrism(Prism prism)
        {
            if (!prism || prism.destroyed || !embeddedHealthPrism) return;

            if (forager)
            {
                bool isFaunaBody = prism is HealthPrism bodyPrism && bodyPrism.ResolveOwnerFauna() != null;
                if (IsInedibleShield(prism) || isFaunaBody) return;
                // Nucleus-interior mass is the territorial claim, never forager food -
                // same check as the scan, re-applied in case the nucleus radius
                // refreshed inside the pacing window.
                if (cell != null && cell.IsInsideNucleus(prism.transform.position)) return;

                // Foragers CONSUME (implode toward the tadpole → the suction
                // shader), matching how LightFauna grazes. devastate only for a shield the diet let
                // through (IsInedibleShield: a Frenzy, or a herd upgrade), so that shield is eaten
                // with its prism rather than shed.
                float meal = Mathf.Max(0f, prism.Volume);   // read before the consume (round 11f: the stomach is conserved)
                if (BiteMass(prism, transform, embeddedHealthPrism.Domain, _consumerName, IsShieldedMass(prism)) == BiteResult.Ate)
                    NotifyFed(meal);
            }
            else
            {
                if (prism.Domain == embeddedHealthPrism.Domain) return;
                // The debris leaves at the creature's own speed. This used to be scaled by
                // embeddedHealthPrism.Volume to cancel Prism.Explode's divide, but that divide
                // was always a no-op (pinned to 1; deleted outright in 2026-09)
                // AND the factor was the volume of the BOID's health prism, not the victim's -
                // so it survived as a straight, unrelated multiplier on the debris speed.
                prism.Damage(currentVelocity, embeddedHealthPrism.Domain, _damagerName, true, true);
            }
        }

        protected override void OnDeath(string killerName = "")
        {
            if (isKilled) return;
            isKilled = true;
            // A rider shot off its plate just lets go where it is (its skeleton stays on the hull).
            if (_latch && _latch.IsLatched) _latch.Drop();
            // Uneaten queued prey stays in the world (mass conserved) - a dead
            // boid just stops being its eater.
            _pendingMeals.Clear();
            StopAllCoroutines();
            // Continuity rule — nothing pops out of existence. The sealed Fauna.Die already
            // dropped this boid's elemental crystal (mass conserved). A predation death with
            // a devour target breaks the body prisms off and suctions them into the
            // predator's mouth; every other death leaves the body prism standing as this
            // creature's skeleton (Docs/ECOSYSTEM.md §26) and only the husk fades out — so
            // the detach must happen BEFORE the fade, or the shrink would take the frame
            // with it.
            if (isActiveAndEnabled && gameObject.activeInHierarchy)
            {
                if (DevourTarget)
                {
                    StartCoroutine(DevouredCoroutine(DevourTarget, killerName));
                }
                else
                {
                    currentVelocity = Vector3.zero; // wither in place, beside the frame it leaves
                    LeaveSkeleton();
                    StartCoroutine(FadeOutAndRemove());
                }
            }
            else
            {
                Destroy(gameObject);
            }
        }

        /// <summary>
        /// Predation exit: the body prism(s) break off and suction (implode) into the
        /// predator's mouth — the same suction shader, sinking to the mouth transform —
        /// then any residual structure fades out. Continuity rule: pulled into the mouth,
        /// never popped.
        /// </summary>
        IEnumerator DevouredCoroutine(Transform mouth, string predatorName)
        {
            if (string.IsNullOrEmpty(predatorName)) predatorName = "predator";
            currentVelocity = Vector3.zero; // break apart where it was caught

            var prisms = BodyPrisms;
            if (prisms != null)
            {
                for (int i = 0; i < prisms.Length; i++)
                {
                    var p = prisms[i];
                    if (p && !p.destroyed)
                        p.Consume(mouth ? mouth : transform, domain, predatorName, true, true);
                }
            }

            // The prisms ARE the visible body; fade any residual structure out.
            yield return FadeOutAndRemove();
        }

        IEnumerator FadeOutAndRemove()
        {
            Vector3 from = transform.localScale;
            float t = 0f;
            const float dur = 0.4f;
            while (t < dur)
            {
                t += Time.deltaTime;
                transform.localScale = Vector3.Lerp(from, Vector3.zero, t / dur);
                yield return null;
            }

            // A REPLICATED creature is removed by its owner: the server despawns after a grace
            // covering clients whose fade started ~RTT later, and a client does nothing (a
            // client destroying a replicated NetworkObject is an NGO error). Unnetworked boids
            // fall through to the legacy Destroy exactly as before.
            if (DespawnOrDestroy()) yield break;

            Destroy(gameObject);
        }

        IEnumerator AddToMoundCoroutine()
        {
            isAttached = false;
            isTraveling = true;

            if (Mound) target = Mound.position;

            float scanRadius = 30f;

            // Intentionally a physics query: the mound blocks this hunts for are built
            // by NewBlock WITHOUT Prism.Initialize, so they never register with the
            // spatial index - their colliders on the dedicated Mound layer are the
            // only way to find them (tiny population, narrow layer; physics is fine).
            // Per frame per boid until it bonds, so no allocation (perf hunt 2026-12-01): the layer
            // mask is resolved once and the query fills a shared growable buffer, so no hit is cut off.
            // A non-empty result whose LAST visited assembler is non-null ends the hunt; otherwise retry
            // next frame. That is decided BEFORE the yield, as the old loop did: an assembler destroyed
            // during the yielded frame must not restart the hunt.
            if (s_moundMask == 0) s_moundMask = 1 << LayerMask.NameToLayer("Mound");
            bool done;
            do
            {
                int found = OverlapMound(transform.position, scanRadius);

                GyroidAssembler nakedEdge = null;
                for (int i = 0; i < found; i++)
                {
                    nakedEdge = s_moundHits[i].GetComponent<GyroidAssembler>();
                    if (nakedEdge && !nakedEdge.IsFullyBonded() && nakedEdge.preferedBlocks.Count == 0 && (nakedEdge.IsBonded() || nakedEdge.isSeed))
                    {
                        (var newBlock1, var gyroidBlock1) = NewBlock();
                        nakedEdge.preferedBlocks.Enqueue(gyroidBlock1);
                        gyroidBlock1.Prism = newBlock1;

                        nakedEdge.Depth = 1;
                        nakedEdge.StartBonding();
                        break;
                    }
                }

                done = found > 0 && nakedEdge;
                yield return null;
            }
            while (!done);

            isTraveling = false;

            if (!embeddedHealthPrism) yield break;
            embeddedHealthPrism.IsLargest = false;
            embeddedHealthPrism.DeactivateShields();
            embeddedHealthPrism.Grow(-3);
        }

        static int s_moundMask;
        static Collider[] s_moundHits = new Collider[32];

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetMoundQueryStatics()
        {
            s_moundMask = 0;
            s_moundHits = new Collider[32];
        }

        /// <summary>OverlapSphere on the Mound layer into the shared buffer, grown until it holds every hit.</summary>
        static int OverlapMound(Vector3 position, float radius)
        {
            while (true)
            {
                int n = Physics.OverlapSphereNonAlloc(position, radius, s_moundHits, s_moundMask);
                if (n < s_moundHits.Length) return n;
                s_moundHits = new Collider[s_moundHits.Length * 2];
            }
        }

        private (Prism, GyroidAssembler) NewBlock()
        {
            var newBlock = Instantiate(healthPrism, transform.position, transform.rotation, transform);
            newBlock.ChangeTeam(domain);
            newBlock.gameObject.layer = LayerMask.NameToLayer("Mound");
            newBlock.prismProperties = new() { prism = newBlock };
            var gyroidBlock = newBlock.gameObject.AddComponent<GyroidAssembler>();
            return (newBlock, gyroidBlock);
        }

        // --- Intentional feeding (forager, per-frame) -------------------------

        /// <summary>True while holding position/facing until the current mouthful's suction completes.</summary>
        bool IsFeedingHold => Time.time < _feedHoldUntil;

        /// <summary>
        /// True while feeding owns movement: mid-suction-hold, or hovering inside the
        /// interaction radius of a live target while turning to face it.
        /// </summary>
        bool IsFeedingEngaged =>
            IsFeedingHold ||
            (_feedTarget && !_feedTarget.destroyed &&
             (_feedTarget.transform.position - transform.position).sqrMagnitude
                 <= FeedReach * FeedReach);

        /// <summary>
        /// Same forager edibility rule the inline graze used: unshielded prisms of ANY
        /// domain that are not our own body, not another fauna's body, and not inside
        /// the nucleus (the territorial claim is never eaten).
        /// </summary>
        bool IsEdibleForForager(Prism prism)
        {
            if (!prism || prism.destroyed) return false;
            if (blockCollider && prism.gameObject == blockCollider.gameObject) return false;
            if (IsInedibleShield(prism)) return false;
            if (prism is HealthPrism && prism.GetComponentInParent<Fauna>() != null) return false;
            if (cell == null) return true;
            // A pacified world's fauna leave their own domain's mass alone (Cell.SparedDomain).
            if (cell.SparesOwnMass(domain, prism.Domain)) return false;
            // Band + cell pen: mass outside this creature's own annulus is unreachable, so it
            // is not food (Fauna.IsInsideBand). A forager's diet is otherwise any-domain, so
            // it does not go through IsPreyForMe's domain leg.
            if (!IsInsideBand(prism.transform.position)) return false;
            if (!cell.IsInsideFaunaContainment(prism.transform.position)) return false;
            return !cell.IsInsideNucleus(prism.transform.position);
        }

        /// <summary>
        /// Per-frame feeding: once the tick-selected target is inside the interaction
        /// radius (the minimum feeding distance), brake to a hover and TURN toward it;
        /// only when actually facing it does the suction start, and the boid holds
        /// facing until the suction shader has pulled the mouthful in. Returns true
        /// while feeding owns the body, so Update can boost the turn rate.
        /// </summary>
        bool UpdateFeeding()
        {
            if (IsFeedingHold)
            {
                FaceFeedFocus();
                BrakeToHover();
                return true;
            }

            // Leashed: the order IS the meal, re-read every frame so a new order takes over at once.
            if (Leash != null) _feedTarget = LeashedMeal();

            var feedTarget = _feedTarget;
            if (!feedTarget || feedTarget.destroyed)
            {
                _feedTarget = null;
                return false;
            }

            Vector3 toTarget = feedTarget.transform.position - transform.position;
            if (toTarget.sqrMagnitude > FeedReach * FeedReach)
                return false; // still approaching — flock steering owns movement

            _feedFocusPoint = feedTarget.transform.position;
            FaceFeedFocus();
            BrakeToHover();
            if (Vector3.Angle(transform.forward, toTarget) <= feedingFacingAngle)
            {
                // A plate that moved since the tick chose it is riding something: a latcher
                // takes hold of it and eats the plates AROUND it instead of this one bite.
                if (_latch && _latch.CanLatch(feedTarget, _feedTargetChosenAt))
                {
                    _latch.Latch(feedTarget, transform);
                    _feedTarget = null;
                    currentVelocity = Vector3.zero;
                    _feedHoldUntil = Time.time + consumeHoldSeconds; // first mouthful after it is seated
                }
                else
                    ConsumeMouthful(feedTarget);
            }
            return true;
        }

        // --- Plate latch (per-frame while riding) ---------------------------

        void ResolveLatch()
        {
            if (_latchResolved) return;
            var cfg = SourceConfig;
            if (!cfg) return;
            _latchResolved = true;
            if (!forager || cfg.PlateLatchSeconds <= 0f) return;
            if (!TryGetComponent(out _latch)) _latch = gameObject.AddComponent<PlateLatch>();
            _latch.Configure(cfg.PlateLatchSeconds, cfg.PlateLatchFlingSpeed, cfg.PlateLatchScareRadius);
        }

        /// <summary>
        /// One frame of riding: seat the body on its grip, face it, and between holds take a mouthful of
        /// the plates around the grip. Returns false once the rider has let go (ride over, grip gone,
        /// ring stripped) - the release flings it and ordinary flocking resumes next tick.
        /// </summary>
        bool UpdateLatched()
        {
            if (!_latch.Ride(transform, Time.deltaTime, out var facing))
            {
                ReleaseLatch();
                return false;
            }
            desiredRotation = facing;
            currentVelocity = Vector3.zero;
            if (!IsFeedingHold && !LatchedMouthful())
            {
                ReleaseLatch(); // nothing edible left around the grip: the ring is stripped, move on
                return false;
            }
            return true;
        }

        /// <summary>A mouthful of the edible plates around the grip, never the grip itself. False = nothing to eat.</summary>
        bool LatchedMouthful()
        {
            var grip = _latch.Grip;
            if (!grip) return false;
            _feedFocusPoint = grip.transform.position;
            _feedHoldUntil = Time.time + consumeHoldSeconds;

            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            if (spatialIndex == null || !spatialIndex.IsAvailable || feedingClusterRadius <= 0f) return false;

            Domains eaterDomain = embeddedHealthPrism ? embeddedHealthPrism.Domain : domain;
            int found = spatialIndex.QuerySphere(_feedFocusPoint, feedingClusterRadius, FeedScratch);
            int bites = 0;
            for (int i = 0; i < found && bites < maxClusterBites; i++)
            {
                var prism = FeedScratch[i];
                if (prism == grip || !IsEdibleForForager(prism)) continue;
                float bite = Mathf.Max(0f, prism.Volume);
                // Through the plate-eating path: an armoured plate takes a bite of wear (a gnaw keeps the rider on),
                // a plain or cracked one is eaten.
                var result = BiteMass(prism, transform, eaterDomain, _consumerName, IsShieldedMass(prism));
                if (result == BiteResult.Ate) NotifyFed(bite);
                if (result != BiteResult.None) bites++;
            }
            return bites > 0;
        }

        void ReleaseLatch()
        {
            if (!_latch || !_latch.IsLatched) return;
            var fling = _latch.Release(transform);
            _feedHoldUntil = 0f;
            _feedTarget = null;
            if (fling.sqrMagnitude > 1e-6f)
            {
                currentVelocity = fling;
                if (SafeLookRotation.TryGet(fling, out var rotation, this)) desiredRotation = rotation;
            }
        }

        /// <summary>
        /// The client puppet's whole behavior: eat what is already within reach on THIS peer,
        /// through the authority path's own mouthful — same diet predicate
        /// (<c>IsEdibleForForager</c>), same cluster query, same suction — so there is no second
        /// copy of the diet rules to drift. A non-forager (drone/mound) puppet does nothing:
        /// drone combat is a decision and its outcome already replicates.
        /// </summary>
        void UpdatePuppetGraze()
        {
            if (!forager || isKilled) return;
            if (_feedHoldUntil > Time.time) return;

            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            if (spatialIndex == null || !spatialIndex.IsAvailable) return;

            int found = spatialIndex.QuerySphere(transform.position, FeedReach, PrismScratch);
            Prism best = null;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < found; i++)
            {
                var prism = PrismScratch[i];
                if (!IsEdibleForForager(prism)) continue;
                float sqr = (prism.transform.position - transform.position).sqrMagnitude;
                if (sqr < bestSqr) { bestSqr = sqr; best = prism; }
            }

            if (best) ConsumeMouthful(best);
        }

        /// <summary>
        /// One deliberate bite: suction the faced prism plus edible prisms clustered
        /// around it toward this boid (devastate:false — a shielded prism that somehow
        /// reaches here only loses its shield, never gets eaten), then hold facing for
        /// consumeHoldSeconds. One small index query per BITE, not per behavior tick.
        /// </summary>
        void ConsumeMouthful(Prism feedTarget)
        {
            _feedFocusPoint = feedTarget.transform.position;
            _feedHoldUntil = Time.time + consumeHoldSeconds;
            _feedTarget = null;

            Domains eaterDomain = embeddedHealthPrism ? embeddedHealthPrism.Domain : domain;
            string eaterName = _consumerName; // cached at Initialize (no per-mouthful concat garbage)

            int bites = 0;
            Prism gnawed = null;
            if (IsEdibleForForager(feedTarget))
            {
                float meal = Mathf.Max(0f, feedTarget.Volume);
                var result = BiteMass(feedTarget, transform, eaterDomain, eaterName, IsShieldedMass(feedTarget));
                if (result == BiteResult.Ate) NotifyFed(meal);
                else if (result == BiteResult.Gnawed) gnawed = feedTarget;
                if (result != BiteResult.None) bites++;
            }

            var spatialIndex = PrismSpatialIndex.EnsureInstance();
            int found = spatialIndex != null && spatialIndex.IsAvailable && feedingClusterRadius > 0f
                ? spatialIndex.QuerySphere(_feedFocusPoint, feedingClusterRadius, FeedScratch)
                : 0;
            for (int i = 0; i < found && bites < maxClusterBites; i++)
            {
                var prism = FeedScratch[i];
                if (prism == feedTarget || !IsEdibleForForager(prism)) continue;
                float bite = Mathf.Max(0f, prism.Volume);
                var result = BiteMass(prism, transform, eaterDomain, eaterName, IsShieldedMass(prism));
                if (result == BiteResult.Ate) NotifyFed(bite);
                if (result != BiteResult.None) bites++;
            }

            // Armour still standing after a bite of wear: come back to it once this hold ends.
            if (gnawed && !gnawed.destroyed) _feedTarget = gnawed;

            // Someone else got the whole mouthful first — nothing to watch, resume roaming.
            if (bites == 0)
                _feedHoldUntil = 0f;
        }

        // --- The leash (Fauna.Leash, per-frame) ------------------------------

        protected override bool CanBeLeashed => forager && base.CanBeLeashed;

        float _scaledMinSpeed = float.NaN, _scaledMaxSpeed = float.NaN;

        protected override float AuthoredArmourBite(bool superShielded) =>
            forager ? (superShielded ? superShieldBite : shieldBite) : 0f;

        protected override void ApplyRuntimeTuning(FaunaRuntimeTuning tuning, string species)
        {
            base.ApplyRuntimeTuning(tuning, species);
            if (tuning.TryGet(species, "minSpeed", out float v)) minSpeed = Mathf.Max(0f, v);
            if (tuning.TryGet(species, "maxSpeed", out v)) maxSpeed = Mathf.Max(minSpeed, v);
            if (tuning.TryGet(species, "huntSpeed", out v)) huntSpeedMultiplier = Mathf.Max(1f, v);
            // A multiplier, applied once to whatever the speeds are now (this runs again after the variant tuning, which
            // may rewrite them): values this method already scaled are recognised and left alone.
            if (tuning.TryGet(species, "speedScale", out v))
            {
                float k = Mathf.Max(0f, v);
                if (!Mathf.Approximately(minSpeed, _scaledMinSpeed)) _scaledMinSpeed = minSpeed *= k;
                if (!Mathf.Approximately(maxSpeed, _scaledMaxSpeed)) _scaledMaxSpeed = maxSpeed *= k;
            }
            if (tuning.TryGet(species, "feedingClusterRadius", out v)) feedingClusterRadius = Mathf.Max(0f, v);
        }

        public override bool LeashCanEat(Prism prism) => IsEdibleForForager(prism);

        // --- Possession (Fauna.Possession) -------------------------------------

        public override float PossessionTopSpeed => Mathf.Max(1f, maxSpeed);
        public override float PossessionMouthReach => CosmicShore.Utility.MathfNoAlloc.Max(base.PossessionMouthReach, FeedReach, feedingClusterRadius);

        /// <summary>A boid's body is its own prisms (and every block it lays takes its domain when laid), so it can be stolen.</summary>
        public override bool CanBeStolen => true;

        protected override void OnTeamChanged() => RecolourBodyPrisms();

        protected override void OnPossessionChanged(bool possessed)
        {
            _feedTarget = null;      // the rider decides every meal now (or, leaving, the boid picks again)
            _feedHoldUntil = -1f;
        }

        /// <summary>The holder's ordered meal if this forager may eat it (its own diet decides), else null.</summary>
        Prism LeashedMeal()
        {
            var meal = Leash?.OrderedMeal(this);
            return meal && IsEdibleForForager(meal) ? meal : null;
        }

        /// <summary>
        /// Per-frame steer toward the holder's goal: the velocity slerps toward it at the holder's turn rate and its speed
        /// eases to the holder's at 2.5/s. Returns the rotation rate Update turns the body at (the holder's, when it names
        /// one). The behaviour tick's flocking still applies on its own cadence.
        /// </summary>
        float SteerOnLeash(float ownTurnRate)
        {
            if (!Leash.TrySteer(this, out var goal, out float speed, out float turnRate)) return ownTurnRate;
            Vector3 to = goal - transform.position;
            if (to.sqrMagnitude < 1e-4f) return ownTurnRate;
            float turn = turnRate > 0f ? turnRate : ownTurnRate;
            float current = currentVelocity.magnitude;
            Vector3 heading = current > 1e-3f ? currentVelocity / current : transform.forward;
            heading = Vector3.Slerp(heading, to.normalized, Mathf.Clamp01(Time.deltaTime * turn));
            current = Mathf.Lerp(current, Mathf.Max(0f, speed), Mathf.Clamp01(Time.deltaTime * 2.5f));
            currentVelocity = heading * current;
            if (current > 1e-3f && SafeLookRotation.TryGet(currentVelocity, SteeringUpFor(currentVelocity), out var rotation, this))
                desiredRotation = rotation;
            return turn;
        }

        public override void LeashLaunch(Vector3 velocity)
        {
            if (!IsSimAuthority || !float.IsFinite(velocity.x) || !float.IsFinite(velocity.y) || !float.IsFinite(velocity.z)) return;
            currentVelocity = velocity;
            if (velocity.sqrMagnitude > 1e-6f && SafeLookRotation.TryGet(velocity, SteeringUpFor(velocity), out var rotation, this))
                desiredRotation = rotation;
        }

        public override float LeashTopSpeed => Mathf.Max(0f, maxSpeed);
        public override float LeashMinSpeed => Mathf.Max(0f, minSpeed);
        public override float LeashMouthReach => Mathf.Max(0f, FeedReach);

        public override bool TryGetLeashDash(out float dashMultiplier, out float tickSeconds)
        {
            dashMultiplier = Mathf.Max(1f, huntSpeedMultiplier);
            tickSeconds = Mathf.Max(0.05f, behaviorUpdateRate);
            return forager;
        }

        void FaceFeedFocus()
        {
            if (SafeLookRotation.TryGet(_feedFocusPoint - transform.position, SteeringUpFor(_feedFocusPoint - transform.position), out var rotation, this))
                desiredRotation = rotation;
        }

        void BrakeToHover()
        {
            currentVelocity = Vector3.Lerp(currentVelocity, Vector3.zero,
                Mathf.Clamp01(Time.deltaTime * feedingBrakeSharpness));
        }

        static readonly Unity.Profiling.ProfilerMarker s_pmUpdate = new("Fauna.Boid.Update");
        void Update()
        {
            using var __pm = s_pmUpdate.Auto();
            // A puppet's pose belongs to its server-authoritative NetworkTransform; integrating
            // a local velocity on top would fight the replicated stream. The MOVERS CONTRACT
            // still applies on every peer — the body prism is registered, moving mass, so its
            // index entry must follow the replicated transform or this peer's AOE and fauna
            // senses would target the spawn point forever.
            if (!IsSimAuthority)
            {
                NotifyBodyPrismsMoved();
                return;
            }

            if (IsPossessed && IsLatched) ReleaseLatch();   // a possessed boid swims where its rider says
            ResolveLatch();
            // A rider's position is its seat on the grip (PlateLatch writes this transform only;
            // the body prism follows its parent and the movers contract below still files it).
            bool riding = !isKilled && IsLatched && UpdateLatched();

            transform.position += currentVelocity * Time.deltaTime;
            // Movers contract: the body prism is registered mass - keep its stored
            // index position tracking the swimming boid.
            NotifyBodyPrismsMoved();

            // Forager: per-frame intentional-feeding driver (approach → face → mouthful →
            // hold), with a turn boost while it owns the body so the slow boid turn can
            // reach the facing angle. Drones skip it (they graze via the paced queue below).
            float turnRate = 1f;
            if (riding)
                turnRate = Mathf.Max(1f, feedingTurnBoost);
            else if (IsPossessed && !isKilled)
                turnRate = SteerOnLeash(Mathf.Max(1f, feedingTurnBoost));
            else if (forager && !isKilled && UpdateFeeding())
                turnRate = Mathf.Max(1f, feedingTurnBoost);
            else if (Leash != null && !isKilled)
                turnRate = SteerOnLeash(turnRate);

            transform.rotation = Quaternion.Lerp(transform.rotation, desiredRotation, Time.deltaTime * turnRate);

            // Drone combat: drain the frame-paced Damage cascade (foragers never enqueue).
            if (!isKilled && _pendingMeals.Count > 0)
                DrainPendingMeals();
        }
    }
}
