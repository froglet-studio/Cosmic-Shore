using System.Collections;
using UnityEngine;
using CosmicShore.Utility;
using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    public enum FiringPatterns
    {
        Default = 0,
        Spherical = 1,
        /// <summary>Shotgun blast: concentric rings of projectiles around the aim axis
        /// (<see cref="Gun.FireRingBlast"/>). Ring geometry is the CALLER's config - a caller
        /// selecting this pattern invokes FireRingBlast directly with its authored ring shape;
        /// FireGun itself falls back to a single aimed shot for this value.</summary>
        ConcentricRings = 2,
    }

    public class Gun : MonoBehaviour
    {
        [Header("Gun Settings")]
        [SerializeField] private float firePeriod = 0.2f;
        [SerializeField] private float sideLength = 2f;

        [Header("Dependencies")]
        [SerializeField] private ProjectileFactory projectileFactory;

        private IVesselStatus _vesselStatus;
        private Projectile _lastProjectile;

        /// <summary>Most recently fired projectile — may be despawned; callers must guard with FlightGeneration.</summary>
        public Projectile LastProjectile => _lastProjectile;

        private bool _onCooldown;

        /// <summary>
        /// Reach multiplier stamped onto every projectile this gun fires, so a chain reaction
        /// can carry the firing vessel's SPACE level all the way down its generations. Set by
        /// the action executor at fire time (never cached from a level read at Initialize);
        /// 1 = unscaled, which is every gun that does not chain.
        /// </summary>
        public float ChainRangeScale { get; set; } = 1f;

        /// <summary>
        /// Companion of <see cref="ChainRangeScale"/>: the fraction of its reach each chain
        /// generation hands to the next. 1 = no decay (the SPACE level-5 upgrade).
        /// </summary>
        public float ChainRangeFalloff { get; set; } = 1f;

        /// <summary>
        /// Spikes in the NEXT chain volley a projectile this gun fires will spray, carried down the
        /// cascade and one fewer each generation (the reworked Urchin's Burst: "the number of spikes
        /// decays by 1 each chain reactive generation"). 0 = the legacy energy-derived count.
        /// </summary>
        public int ChainVolleySize { get; set; }

        #region Initialization
        public void Initialize(IVesselStatus vesselStatus)
        {
            _vesselStatus = vesselStatus;
            PaintOwnDomain();
        }

        Renderer _renderer;
        bool _rendererResolved;

        /// <summary>
        /// A gun that draws a body of its own (the AI Gunner's) is authored with the domain placeholder: it wears its
        /// vessel's domain ship material, read live like the domain a round is fired in (ThemeManagerDataContainerSO
        /// .PaintDomainPlaceholders).
        /// </summary>
        void PaintOwnDomain()
        {
            if (_vesselStatus == null || !ThemeManager.Data) return;
            if (!_rendererResolved)
            {
                TryGetComponent(out _renderer);
                _rendererResolved = true;
            }
            if (_renderer) ThemeManager.Data.PaintDomainPlaceholders(_renderer, _vesselStatus.Domain);
        }

        /// <summary>
        /// Supplies the pool at runtime instead of from the inspector. A gun mounted on a
        /// VESSEL is authored with its factory, but a <see cref="LoadedGun"/> riding a POOLED
        /// PROJECTILE cannot be — the factory is a scene object and the spike is a prefab
        /// asset — so the host projectile hands its own factory down when it launches. Without
        /// this every chain volley dies on a null factory, silently, one generation in.
        /// </summary>
        public void SetProjectileFactory(ProjectileFactory factory)
        {
            if (factory) projectileFactory = factory;
        }

        /// <summary>Whether this gun's factory, and the pool a round of this energy comes from, still
        /// exist. A question: it reports nothing (see <see cref="ProjectileFactory.CanSupply"/>).</summary>
        protected bool FactoryCanSupply(int energy) => projectileFactory && projectileFactory.CanSupply(energy);
        #endregion

        #region Public API
        public void FireGun(
            Transform containerTransform,
            float speed,
            Vector3 inheritedVelocity,
            float projectileScale,
            bool ignoreCooldown = false,
            float projectileTime = 3,
            float charge = 0,
            FiringPatterns firingPattern = FiringPatterns.Default,
            int energy = 0, bool detachAfterSpawn = false,
            bool stopOnFirstPrismImpact = false, bool spareOwnDomain = false,
            Vector3? aimDirection = null, float flightGrowthFactor = 1f,
            int sphericalPoints = 0, ProjectilePayload? payload = null)
        {
            if (_onCooldown && !ignoreCooldown) return;

            switch (firingPattern)
            {
                case FiringPatterns.Spherical:
                    // NOTE: payload is deliberately NOT forwarded here. A spherical burst is a
                    // fan of many rounds and no caller carries a per-shot payload onto one (the
                    // Urchin's spikes are its only user and pass none), so plumbing it through
                    // FireSpherical would add surface for a case that does not exist. If a
                    // spherical weapon ever needs one, forward it rather than discovering that a
                    // payload handed to this pattern is silently ignored.
                    FireSpherical(containerTransform, speed, inheritedVelocity,
                        projectileScale, projectileTime, charge, energy, sphericalPoints);
                    break;

                default:
                    // aimDirection lets a caller deflect the shot off the muzzle's forward —
                    // the accuracy-decay cone (GunSprayAccuracy) is the only user today. The gun
                    // itself owns no spread policy and rolls no dice: it is handed a direction.
                    FireSingle(containerTransform, speed, inheritedVelocity,
                        projectileScale, Vector3.zero, projectileTime, charge, energy, aimDirection, detachAfterSpawn,
                        stopOnFirstPrismImpact, spareOwnDomain, flightGrowthFactor, payload);
                    break;
            }

            // The camera following the shooter recoils (Docs/CAMERA_FEEL.md); it rate-limits a held trigger itself.
            VesselCameraFeel.Shot(_vesselStatus);

            if (!ignoreCooldown)
            {
                _onCooldown = true;
                StartCoroutine(CooldownCoroutine());
            }
        }

        public void StopProjectile()
        {
            if (!_lastProjectile)
            {
                CSDebug.LogError("Last projectile not found!");
                return;
            }
            _lastProjectile.ReturnToFactory();
        }

        public void DetonateProjectile()
        {
            // Example: if (_lastProjectile is ExplodableProjectile ep) ep.Detonate();
        }
        #endregion

        /// <summary>
        /// Shotgun blast: concentric rings of projectiles around the aim axis (the
        /// container's forward), plus an optional spike straight down the middle. Ring r of
        /// <paramref name="rings"/> sits at cone angle <c>coneHalfAngleDegrees * r / rings</c>
        /// and carries <c>spikesPerFirstRing * r</c> projectiles, with alternate rings phase-
        /// staggered so the blast fills its own gaps. Fully deterministic by construction
        /// (no RNG draw at all), so every peer fires the identical fan.
        /// <paramref name="phaseOffsetDegrees"/> spins the whole fan about the aim axis - what a
        /// caller firing one blast per muzzle uses to keep two overlapping fans from drawing
        /// the same spokes twice.
        /// Rate limiting is the CALLER's (the Urchin executor owns an owed-seconds loop), so
        /// the gun's own cooldown is bypassed exactly as the executor's other calls do.
        /// </summary>
        public void FireRingBlast(
            Transform containerTransform,
            float speed,
            Vector3 inheritedVelocity,
            float projectileScale,
            float projectileTime,
            float charge,
            int energy,
            int rings,
            int spikesPerFirstRing,
            float coneHalfAngleDegrees,
            bool centerSpike,
            float phaseOffsetDegrees = 0f)
        {
            Vector3 aim = containerTransform.forward;
            Vector3 perp = Vector3.Cross(aim, Vector3.up);
            if (perp.sqrMagnitude < 1e-4f) perp = Vector3.Cross(aim, Vector3.right);
            perp.Normalize();

            if (centerSpike)
                FireSingle(containerTransform, speed, inheritedVelocity,
                    projectileScale, aim * sideLength, projectileTime, charge, energy, aim);

            for (int r = 1; r <= rings; r++)
            {
                float coneAngle = coneHalfAngleDegrees * r / rings;
                int count = Mathf.Max(1, spikesPerFirstRing * r);
                // Stagger alternate rings, then rotate the whole fan by the caller's offset so
                // a multi-muzzle blast interleaves instead of two guns drawing the same spokes.
                float phase = (r % 2) * (180f / count) + phaseOffsetDegrees;

                Vector3 rim = Quaternion.AngleAxis(coneAngle, perp) * aim;
                for (int i = 0; i < count; i++)
                {
                    Vector3 dir = Quaternion.AngleAxis(360f * i / count + phase, aim) * rim;
                    FireSingle(containerTransform, speed, inheritedVelocity,
                        projectileScale, dir * sideLength, projectileTime, charge, energy, dir);
                }
            }

            VesselCameraFeel.Shot(_vesselStatus);   // one recoil per blast, not per spike
        }

        #region Firing Implementations
        private void FireSpherical(
            Transform containerTransform,
            float speed,
            Vector3 inheritedVelocity,
            float projectileScale,
            float projectileTime,
            float charge,
            int energy,
            int pointsOverride = 0)
        {
            if (energy == 0 && pointsOverride <= 0) // tetrahedral pattern
            {
                Vector3[] tetrahedralVertices =
                {
                    new(1, 1, 1),
                    new(-1, -1, 1),
                    new(-1, 1, -1),
                    new(1, -1, -1)
                };

                foreach (var dir in tetrahedralVertices)
                {
                    var n = dir.normalized;
                    var offset = n * sideLength;
                    FireSingle(containerTransform, speed, inheritedVelocity,
                        projectileScale, offset, projectileTime, charge, 0, n);
                }
            }
            else // Golden Spiral method
            {
                // pointsOverride: the TOP-LEVEL barrage's density is the caller's to author
                // (the Urchin fires a dense sphere with no gaps - historically 18 authored
                // ShootPoint ports mirrored across the hull; the spiral supersedes them).
                // Chain children keep the energy-derived budget so a cascade's population
                // stays bounded by depth.
                // Floor of 2: the spiral divides by (points - 1), so a caller authoring a
                // single point (barrageSpikeCount is [Range(0,64)], and 1 is inside it) would
                // divide by zero and launch a NaN-direction round at a NaN position.
                int points = Mathf.Max(2, pointsOverride > 0 ? pointsOverride : 2 * (energy + 3));
                float phi = Mathf.PI * (3 - Mathf.Sqrt(5)); // golden angle

                // DETERMINISTIC, not Random.rotation. Every peer runs this volley (button
                // presses round-trip through R_VesselActionHandler, and a chain spike fires on
                // each machine independently), so a global RNG draw would orient the spiral
                // differently per peer and the prismscape would diverge on the very first
                // cascade. It would also perturb UnityEngine.Random's shared stream, which
                // deterministic systems seed - a gun firing dozens of times a second must not
                // be able to change what the SkimRace track looks like.
                //
                // Seeded from the volley's ORIGIN and depth: two peers whose spike reached the
                // same prism fire the same pattern, so the cascade re-converges rather than
                // drifting further apart with every generation.
                var randomRotation = DeterministicOrientation(containerTransform.position, energy);

                // A CHAIN HOP spends a generation here - that decrement is the cascade's depth
                // ladder. The SHIP'S OWN volley must not: `energy` is already the depth the
                // pilot's CHARGE resolved, and spending one on the muzzle burst left the omni
                // barrage one tier shallower than the ring volley from the same authored
                // number - at the shipped resting depth that meant its spikes landed terminal
                // and the barrage never chain-reacted at all. The ship's volley is exactly the
                // call that authors a point count (`pointsOverride`); a hop never does, so the
                // override is the honest discriminator and no new argument is needed.
                if (pointsOverride <= 0) energy--;

                for (int i = 0; i < points; i++)
                {
                    float y = 1 - (i / (float)(points - 1)) * 2; // y from 1 to -1
                    float radius = Mathf.Sqrt(1 - y * y);

                    float theta = phi * i;
                    float x = Mathf.Cos(theta) * radius;
                    float z = Mathf.Sin(theta) * radius;

                    var dir = randomRotation * new Vector3(x, y, z);
                    var offset = dir * sideLength;

                    FireSingle(containerTransform, speed, inheritedVelocity,
                        projectileScale, offset, projectileTime, charge, energy, dir);
                }
            }
        }

        private void FireSingle(
            Transform containerTransform,
            float speed,
            Vector3 inheritedVelocity,
            float projectileScale,
            Vector3 offset,
            float projectileTime,
            float charge,
            int energy,
            Vector3? customDirection = null,
            bool detachAfterSpawn = false,
            bool stopOnFirstPrismImpact = false,
            bool spareOwnDomain = false,
            float flightGrowthFactor = 1f,
            ProjectilePayload? payload = null)
        {
            if (_vesselStatus == null)
            {
                CSDebug.LogError("Gun.FireSingle - VesselStatus is null!");
                return;
            }
            PaintOwnDomain();   // domains re-pick at runtime: the body follows, as the round's colour does

            Vector3 direction = customDirection ?? containerTransform.forward;
            Vector3 spawnPos  = containerTransform.position;   // using container for spawn point

            SafeLookRotation.TryGet(direction, out var rotation, this);

            // keep existing behavior: spawn under container
            var projectile = projectileFactory.GetProjectile(energy, spawnPos, rotation, containerTransform);

            if (!projectile)
            {
                CSDebug.LogError($"Gun.FireSingle - Failed to spawn projectile of charge {energy}");
                return;
            }

            // tell the projectile how to parent THIS flight.
            // Domain is read live at fire time — never snapshot at Initialize
            // (locked rule: domains re-pick at runtime).
            projectile.Initialize(projectileFactory, _vesselStatus.Domain, _vesselStatus, charge, detachAfterSpawn,
                stopOnFirstPrismImpact, spareOwnDomain);

            // `energy` is BOTH the pool tier and the chain-reaction depth — one number, so a
            // spike's tier and how far it may still propagate can never disagree. Zero is
            // terminal (see Projectile.ChainGeneration).
            projectile.SetChainGeneration(energy);
            projectile.SetChainRangeScale(ChainRangeScale);
            projectile.SetChainRangeFalloff(ChainRangeFalloff);
            projectile.SetChainVolleySize(ChainVolleySize);

            // The round's size is authored in WORLD terms and applied by the projectile itself
            // at launch (Projectile.ApplyIntendedWorldScale), AFTER any detach - never here.
            //
            // Here is too early, and dividing the container's lossy scale out here was WRONG:
            // it cancels a UNIFORM container exactly (the Urchin's muzzles sit under guns at
            // 1.75, which is what the compensation was written for), but a CHAIN hop's
            // container is the parent spike ITSELF at a non-uniform (0.4, 0.4, 2), and a local
            // scale cannot cancel a non-uniform parent that is also ROTATED - the product
            // shears, Unity bakes an approximation at SetParent(null, true), and because every
            // generation fires from the previous spike the error COMPOUNDS once per hop.
            projectile.SetIntendedWorldScale(projectileScale * projectile.InitialScale);

            // MASS in-flight growth: set BEFORE launch, which is where the round captures the
            // scale it will grow from. The gun owns no growth policy - it is handed a factor.
            projectile.SetFlightGrowth(flightGrowthFactor);

            // What this FLIGHT is carrying, as distinct from what the prefab authors. Null =
            // the prefab's own payloads and no flight trail, which Initialize has already
            // restored - so every caller that does not opt in is byte-identical to before.
            if (payload.HasValue) projectile.SetPayload(payload.Value);

            projectile.Velocity = direction * speed + inheritedVelocity;
            projectile.LaunchProjectile(projectileTime);

            _lastProjectile = projectile;
        }
        #endregion

        #region Helpers

        /// <summary>
        /// A repeatable orientation for a spherical volley, derived from where it was fired and
        /// how deep into a chain it is — never from <c>UnityEngine.Random</c>.
        ///
        /// The position is quantized before hashing so two peers that agree about the volley to
        /// within a fraction of a unit agree exactly about its pattern. <see cref="QuantumSize"/>
        /// is the tolerance: large enough to absorb the small positional disagreement between
        /// peers simulating the same spike, small enough that two genuinely different volleys
        /// do not collide onto one pattern.
        /// </summary>
        /// <remarks>Public rather than internal so the edit-mode suite can bind it: tests
        /// compile into Assembly-CSharp-Editor, which is a different assembly and cannot see
        /// Assembly-CSharp's internals.</remarks>
        public static Quaternion DeterministicOrientation(Vector3 origin, int depth)
        {
            const float QuantumSize = 0.5f;

            unchecked
            {
                int h = 17;
                h = h * 31 + Mathf.RoundToInt(origin.x / QuantumSize);
                h = h * 31 + Mathf.RoundToInt(origin.y / QuantumSize);
                h = h * 31 + Mathf.RoundToInt(origin.z / QuantumSize);
                h = h * 31 + depth;

                // Three decorrelated angles out of one hash, via a cheap integer scramble.
                float yaw   = Scramble(h, 0) * 360f;
                float pitch = Scramble(h, 1) * 360f;
                float roll  = Scramble(h, 2) * 360f;
                return Quaternion.Euler(pitch, yaw, roll);
            }
        }

        /// <summary>Hash -> [0,1). Integer-only, so it is identical on every platform.</summary>
        static float Scramble(int hash, int salt)
        {
            unchecked
            {
                uint x = (uint)(hash + salt * 0x9E3779B9);
                x ^= x >> 16; x *= 0x7FEB352D;
                x ^= x >> 15; x *= 0x846CA68B;
                x ^= x >> 16;
                return (x & 0x00FFFFFF) / (float)0x01000000;
            }
        }

        private IEnumerator CooldownCoroutine()
        {
            yield return new WaitForSeconds(firePeriod);
            _onCooldown = false;
        }

        #endregion
    }
}