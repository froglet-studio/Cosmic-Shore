using System;
using System.Collections.Generic;
using System.Threading;
using UnityEngine;
using CosmicShore.Core;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
namespace CosmicShore.Gameplay
{
    public class Projectile : MonoBehaviour
    {
        [Inject] AudioSystem audioSystem;
        public Vector3 Velocity { get; set; }
        public Vector3 InitialScale { get; private set; }

        [SerializeField] private ProjectileImpactor projectileImpactor;

        [Header("Projectile Settings")]
        [SerializeField] private bool spike = false;
        [SerializeField] private bool friendlyFire = false;

        [Tooltip("Test the SEGMENT this projectile crossed each frame for prism contact, " +
                 "instead of relying on the PhysX trigger at the point it landed on.\n\n" +
                 "A projectile is a TELEPORT, not a sweep: the mover writes " +
                 "position += Velocity·Δt and PhysX samples the trigger once per physics " +
                 "step. A Sparrow round at its base 375 u/s crosses 6.25 u per frame behind " +
                 "a 1.65-diameter hit sphere, so ~74% of its path is never tested for " +
                 "collision at all — and at high SPACE it is ~97%. That reads in play as a " +
                 "gun that cannot clear a small area no matter how much you shoot, and it is " +
                 "why oversizing the collider 'fixed' the feel: a big enough ball closes the " +
                 "per-frame gap.\n\n" +
                 "With this on, prism contact comes from the swept query ONLY (the trigger " +
                 "path is suppressed for prisms, so nothing double-dispatches) and the hit " +
                 "volume can be the size the projectile actually looks.")]
        [SerializeField] private bool sweptPrismDetection = false;

        /// <summary>True when prism contact for this projectile is owned by the swept
        /// segment query rather than the PhysX trigger — read by
        /// <c>ProjectileImpactor</c> to suppress the trigger's prism case.</summary>
        public bool UsesSweptPrismDetection => sweptPrismDetection;

        [Tooltip("Test the SEGMENT this projectile crossed each frame for VESSEL contact, " +
                 "instead of relying on the PhysX trigger at the point it landed on.\n\n" +
                 "The same defect the prism flag above fixes, on the other kind of target - and " +
                 "worse, because the sampling interval is not the frame but the FIXED " +
                 "TIMESTEP (0.04 s here). A Sparrow round at its base 375 u/s therefore jumps " +
                 "15 u between trigger samples, and an enemy hull is 4.38 u deep along the " +
                 "flight axis behind a 1.65-diameter hit sphere - a ~6 u window - so roughly " +
                 "60% of otherwise-perfect shots pass straight through an enemy without PhysX " +
                 "ever sampling inside them. At SPACE 10 the round reaches 4875 u/s (195 u per " +
                 "step) and it is ~97%.\n\n" +
                 "That reads in play as a gun that damages the arena reliably (prisms ARE " +
                 "swept) and cannot hit a pilot - which is exactly how it was reported. With " +
                 "this on, vessel contact comes from the swept query ONLY and the trigger path " +
                 "is suppressed for vessels, so nothing double-dispatches.")]
        [SerializeField] private bool sweptVesselDetection = false;

        /// <summary>True when VESSEL contact for this projectile is owned by the swept segment
        /// query rather than the PhysX trigger — read by <c>ProjectileImpactor</c> to suppress
        /// the trigger's vessel case.</summary>
        public bool UsesSweptVesselDetection => sweptVesselDetection;

        [Header("In-flight Growth (MASS)")]
        [Tooltip("A see-through shell that DRAWS this round's hit volume while MASS in-flight " +
                 "growth swells it (Shader Graphs/ProjectileChargeField).\n\n" +
                 "Growth is a HIT VOLUME, not a size. The tracer MODEL is the size it left the " +
                 "muzzle for the whole flight — swelling it turned a small ship firing needles " +
                 "into a small ship firing cannonballs — so this shell is what the player " +
                 "actually reads the growth off, and it is additive and mostly empty so an " +
                 "enormous round never hides the arena behind it.\n\n" +
                 "Sized every frame to exactly the swept hit radius, so the shell IS the hit " +
                 "volume rather than an impression of it. Leave empty on a round that does not " +
                 "grow, or on one whose transform IS its hit volume (the turret's carried " +
                 "collider) — an unassigned shell is simply never shown.")]
        [SerializeField] private Transform chargeField;

        [Tooltip("The SECOND way to satisfy \"the size you see is the size that hits\": instead of " +
                 "a fixed model and a shell drawing the growing hit volume, the MODEL grows and " +
                 "the round's sphere collider is FITTED to it every frame — same radius as the " +
                 "model at its widest, front surface exactly on the model's tip.\n\n" +
                 "Empty (every round but the skyburst) = the shell path above. Point it at a " +
                 "VISUAL CHILD and that child grows while the collider tracks it.\n\n" +
                 "Use it where the round has a READABLE BODY worth growing, and the shell would " +
                 "have nothing to draw. The skyburst is that case: it launches at bay size " +
                 "(~1.7 u long) and swells into the warhead that detonates, so the missile IS " +
                 "the hit volume. A round whose model is a 20-long tracer streak is not — the " +
                 "streak is a smear, not a body, and growing it draws a cannonball.")]
        [SerializeField] private Transform flightGrowthTarget;

        [Tooltip("On: grow every axis, keeping the round's proportions — for a compact round " +
                 "whose length is not a streak.\n\n" +
                 "Off (default): grow the CROSS-SECTION only (the target's local x/y, with " +
                 "flight along +z). The tracer mesh is a 20-long dart, so scaling it " +
                 "uniformly at 6x would draw a 120-unit needle across a ~72-unit range: " +
                 "width is what a hit volume is made of, length is just the streak.")]
        [SerializeField] private bool flightGrowthUniform = false;

        [Tooltip("What FRACTION of the flight the swell takes. 1 (default) = the round is " +
                 "still growing when it arrives, so its size reports how far it has come — " +
                 "the full-auto tracer.\n\n" +
                 "Below 1 it reaches full size that early and HOLDS for the rest of the " +
                 "flight. The skyburst missile is 0.2: it swells over the first fifth (~0.6 s, " +
                 "~70 u from the bay) and then flies as the thing it will arrive as, so what " +
                 "you are looking at from the moment it clears the hull is the real round.")]
        [SerializeField, Range(0.01f, 1f)] private float flightGrowthCompleteAt01 = 1f;

        [Header("Tail")]
        [Tooltip("This round's TAIL — the long streak that lets OTHER pilots see it coming " +
                 "(Docs/VESSEL_TAIL_AND_JETS.md).\n\n" +
                 "It is one of three things the platform keeps distinct and does NOT " +
                 "interchange:\n" +
                 "  • TRAIL — conserved prism mass, gameplay-bearing. Nothing here touches it.\n" +
                 "  • TAIL — this. Pure photons, long-lived, legible across a cell, wearing " +
                 "the firing pilot's DOMAIN exactly as their trail does.\n" +
                 "  • JET — a short plume on an engine node, tuned for its own pilot.\n\n" +
                 "A missile is the one projectile that wants a tail: it crosses a whole arena " +
                 "over three seconds and everyone in that arena has a reason to know it is " +
                 "coming. A bullet does not — it is a streak already.\n\n" +
                 "Point it at the TrailRenderer of a nested VesselTail.prefab instance so the " +
                 "look stays one shared asset. Leave empty on every round that has no tail.")]
        [SerializeField] private TrailRenderer tail;

        [Tooltip("The tail's ribbon width as a fraction of THIS ROUND'S OWN BODY DIAMETER, " +
                 "measured per flight from the growth target's geometry.\n\n" +
                 "A TrailRenderer's width is world-space and ignores transform scale, so a " +
                 "round that swells 14x-38x with MASS would otherwise fly a constant thread. " +
                 "The fleet's vessels solve the same problem with an authored widthScale " +
                 "derived from their camera distance; a round has no camera, but it does have a " +
                 "measured body, so its tail is sized by the thing it is streaming off.\n\n" +
                 "0.4 is not a guess: it is the ratio the one hull the fleet actually tuned a " +
                 "tail against already flies at (the Sparrow's widthScale 2.5 on a ~6.4 u hull), " +
                 "so a missile's tail reads as the same KIND of streak as the ship's rather " +
                 "than a fatter one.\n\n" +
                 "This is the FIRST DIAL if the tail reads too heavy or too thin. Ignored on a " +
                 "round with no measured body, which keeps the prefab's authored width.")]
        [SerializeField, Range(0f, 3f)] private float tailWidthPerBodyDiameter = 0.4f;

        [Header("Proximity Fuze")]
        [Tooltip("Detonate EARLY when something worth detonating on comes within this many " +
                 "times the round's own hit radius. 0 (every round but the skyburst) = no fuze; " +
                 "the round detonates only on contact or at the end of its life.\n\n" +
                 "It trips on TWO things and nothing else: an opposing VESSEL, and a living " +
                 "FAUNA's heart. Never on a prism — a fuze that tripped on mass would detonate " +
                 "the instant a rocket left a hull inside any trail — and never on flora, whose " +
                 "hearts stand in their thousands in a seeded cell.\n\n" +
                 "The radius is a multiple of the round's LIVE hit radius, so a missile that " +
                 "swells 14x-38x with MASS carries a fuze that grows with it, and a round still " +
                 "leaving the bay is barely armed at all - the fuze reaches full size exactly " +
                 "when the model does (Flight Growth Complete At), which is an arming delay " +
                 "nobody had to author.")]
        [SerializeField, Min(0f)] private float proximityFuzeRadiusMultiplier = 0f;

        [Header("Warhead Blast")]
        [Tooltip("A blast this round spawns on EVERY detonation, sized off the round's own body " +
                 "rather than off an authored effect scale. Empty on every round but the " +
                 "skyburst.\n\n" +
                 "It is spawned by ProjectileDetonatorSO, which is the ONE place every " +
                 "detonation path funnels through - the timeout, the proximity fuze, a prism " +
                 "hit, a vessel hit and a mine all call it - so the warhead cannot fire on some " +
                 "of them and not others. The effect assets' own aoePrefabs stay exactly as they " +
                 "are: this is the blast aimed at LIVING things, alongside the one aimed at the " +
                 "arena, not a replacement for it.")]
        [SerializeField] private AOEExplosion warheadBlast;

        [Tooltip("The warhead's radius as a multiple of the round's own hit radius - the SAME " +
                 "base the proximity fuze multiplies, so the two numbers are one scale and the " +
                 "blast can be read against the trigger at a glance. Above the fuze multiplier " +
                 "means the blast OUTREACHES the trigger distance - but reach is not capture: " +
                 "the sphere GROWS over the blast's ExplosionDuration, so a target already " +
                 "running can outpace it. Catching a target receding at v needs the margin " +
                 "(warhead - fuze) x hitRadius to be closed within that duration; at the shipped " +
                 "25/20 and 0.15s that is ~130 u/s, so ordinary flight is caught and a boosting " +
                 "escape is not. Raise this OR shorten the blast to catch faster targets.")]
        [SerializeField, Min(0f)] private float warheadBlastRadiusMultiplier = 0f;

        [Header("Flight Prism Trail")]
        [Tooltip("Pooled-prism spawn channel (EventOnSpawnPrismAndReturn) - the SAME asset the " +
                 "vessel trail and every boost ring use. Empty (every round but the Sparrow's " +
                 "heavy skyburst) = this round can lay nothing, whatever a shot asks for.")]
        [SerializeField] private PrismEventChannelWithReturnSO prismTrailChannel;

        [Tooltip("World units between prisms laid along the flight. 0 = no trail.\n\n" +
                 "This is a DISTANCE, not a period: a round's speed varies with SPACE, with the " +
                 "vessel's inherited velocity and with the cosine falloff of its own flight, so " +
                 "a per-second lay would space the ribbon differently on every shot.")]
        [SerializeField, Min(0f)] private float prismTrailSpacing = 0f;

        [Tooltip("The size of ONE prism in that trail. Small on purpose - the trail is a line a " +
                 "rocket drew, not a second vessel trail; the Sparrow's own trail prism is " +
                 "(2, 2, 5) and this reads as a thinner, shorter version of it.")]
        [SerializeField] private Vector3 prismTrailScale = new Vector3(1f, 1f, 3f);

        [Tooltip("HARD CAP on prisms laid by one flight - the COLLIDER BUDGET line, and the " +
                 "number to quote when asked what a missile costs the arena.\n\n" +
                 "Spacing alone does not bound the count, because the count is range/spacing " +
                 "and RANGE is derived: speed x 2T/pi, where both terms are authored per shot " +
                 "and per variant. At the shipped 240 u/s and 3 s that is 458 u = 15 prisms, so " +
                 "the cap is headroom rather than a limiter - and it is what keeps a future " +
                 "speed or lifetime retune from silently multiplying the budget.")]
        [SerializeField, Min(0)] private int prismTrailMaxPrisms = 24;

        [Tooltip("What the laid prisms ARE. Plain is ordinary conserved mass in the shooter's " +
                 "domain - grazeable by fauna, stealable, destroyable. Anything else is a " +
                 "balance decision: Danger bites its own pilot (locked law) and the shield " +
                 "tiers make the trail food the ecology can never remove.")]
        [SerializeField] private PrismKind prismTrailKind = PrismKind.Plain;

        [Tooltip("Seconds a freshly-laid trail prism is immune to EVERY projectile, using the " +
                 "same Prism.ProjectileImmuneUntil window the turret stance's placed prisms use " +
                 "(\"a spray does not erase its own freshest output\").\n\n" +
                 "It exists for the SECOND rocket: a bay that holds two heavy missiles fires " +
                 "them down nearly the same line, and without it rocket 2 detonates on rocket " +
                 "1's ribbon a few units out of the bay. The round's own contact with its own " +
                 "ribbon is handled separately and PERMANENTLY, by trail identity - a window " +
                 "cannot answer that, because a round that curls back should still not blow up " +
                 "on mass it laid itself.")]
        [SerializeField, Min(0f)] private float prismTrailImmunitySeconds = 1f;

        [Header("Data Containers")]
        [SerializeField] private ThemeManagerDataContainerSO _themeManagerData;

        public float Charge { get; private set; }
        public ProjectileType Type { get; private set; }
        public float ProjectileTime { get; private set; }

        /// <summary>
        /// This round's hit sphere radius in WORLD units, at its CURRENT growth — the one
        /// measurement the proximity fuze and the warhead blast are both sized from, so "how big
        /// is this round right now" has a single answer.
        ///
        /// Maintained wherever the hit volume can move: at launch (after the parent chain, the
        /// intended world scale and the model fit are all final) and on every growth frame. It is
        /// deliberately CACHED rather than read live, because the detonator reads it after the
        /// collider has been switched off.
        /// </summary>
        public float HitRadiusWorld { get; private set; }

        /// <summary>The blast this round spawns on every detonation, sized to its own body; null
        /// on a round with no warhead. See the serialized field.</summary>
        public AOEExplosion WarheadBlast => warheadBlast;

        /// <summary>
        /// The warhead's radius as a multiple of <see cref="HitRadiusWorld"/> — zero when this
        /// flight is not carrying one, which is what makes the detonator need no new condition:
        /// it already refuses to spawn a warhead at a non-positive radius.
        /// </summary>
        public float WarheadBlastRadiusMultiplier =>
            Payload.ArmWarhead ? warheadBlastRadiusMultiplier : 0f;

        /// <summary>
        /// True once this flight has committed to a detonation. Per-FLIGHT — cleared by
        /// <see cref="Initialize"/>, so a pooled reissue starts live again.
        /// </summary>
        public bool IsDetonating { get; private set; }

        /// <summary>
        /// Claims this flight's FIRST detonation, returning false for every later one.
        ///
        /// Two impact paths can commit a detonation in the same frame — a prism trigger and a
        /// vessel trigger both fire inside one physics step — and each spawns its own authored
        /// explosion, which is long-standing behaviour and not this method's business. What it
        /// does own is the once-per-flight things: the WARHEAD blast, which is sized off the
        /// round's own body and must not be doubled, and the proximity fuze, which must not set
        /// off a round that has already gone off.
        /// </summary>
        internal bool TryBeginDetonation()
        {
            if (IsDetonating) return false;
            IsDetonating = true;
            return true;
        }

        public Domains OwnDomain { get; private set; }
        public IVesselStatus VesselStatus { get; private set; }

        /// Incremented on every launch. Delayed continuations (e.g. the detonator's
        /// post-explosion pool return) must capture this and bail if it has moved on,
        /// so a stale callback can't act on a pooled-and-reissued instance.
        public int FlightGeneration { get; private set; }

        /// Per-shot: destroyed on its first prism impact (the sub-level-5 SPACE default;
        /// the 'Piercing Bullets' upgrade clears it at fire time). Detonating projectiles
        /// manage their own return through the detonator and leave this false.
        public bool StopOnFirstPrismImpact { get; private set; }

        /// Per-shot: the CHARGE level-5 'Domain-Safe Skybursts' upgrade — direct-hit
        /// damage spares prisms of the shooter's own domain. Snapshot at fire time.
        public bool SpareOwnDomain { get; private set; }

        /// <summary>
        /// Per-flight: the round CRUISES - it flies at its launch velocity for as long as it is
        /// alive, with no <c>cos(pi t / 2T)</c> ease-out and no lifetime, so its range is
        /// unbounded. It ends only when its owner stops it (<see cref="Freeze"/>) or retires it
        /// (<see cref="ReturnToFactory"/>), or when something else ends the flight (a proximity
        /// fuze, a stopping impact). The Grizzly trigger bomb is the one user: it flies until the
        /// trigger or another vessel stops it, and goes off only on the trigger.
        /// Read every frame by the move loop and cleared by <see cref="Initialize"/>, so set it
        /// AFTER the gun fires - the loop's first step runs inside the fire call, and a cruise
        /// step and an eased step are identical there (<c>cos 0 = 1</c>).
        /// </summary>
        public bool Cruises { get; set; }

        /// <summary>
        /// Raised for every HULL this flight touches - the shooter's own included: the domain
        /// rule in <c>ProjectileImpactor</c> decides what the round's EFFECTS may hit, not what a
        /// listener may hear about, so a listener filters for itself. Fired before the effects
        /// run, once per hull per dispatch. Per-FLIGHT, cleared by <see cref="Initialize"/>.
        /// A listener may <see cref="Freeze"/> the round from inside the handler: the sweep then
        /// leaves it at the contact point rather than at the end of the frame's step.
        /// </summary>
        public event Action<Projectile, VesselImpactor> VesselStruck;

        internal void RaiseVesselStruck(VesselImpactor vessel) => VesselStruck?.Invoke(this, vessel);

        /// <summary>
        /// What THIS flight is carrying. Reset to <see cref="ProjectilePayload.Default"/> by
        /// <see cref="Initialize"/>, so a pooled reissue can never inherit the previous shot's
        /// payload and a caller that says nothing gets the prefab's own authoring.
        /// </summary>
        public ProjectilePayload Payload { get; private set; } = ProjectilePayload.Default;

        /// <summary>Hands this flight its payload set. Called by the gun at fire time, after
        /// <see cref="Initialize"/> and before launch.</summary>
        public void SetPayload(in ProjectilePayload payload) => Payload = payload;

        /// <summary>
        /// The fuze radius this flight actually carries, as a multiple of
        /// <see cref="HitRadiusWorld"/>. Zero when the flight is not carrying its warhead: the
        /// fuze and the blast it triggers are ONE weapon, so disarming collapses both here
        /// rather than at each of the three places that read the fuze.
        /// </summary>
        float FuzeRadiusMultiplier => Payload.ArmWarhead ? proximityFuzeRadiusMultiplier : 0f;

        /// Per-shot: this projectile is a PART of a pooled host object (the Sparrow's
        /// turret prism carries one), not an instance of the projectile pool. Its
        /// lifetime belongs to the host, so <see cref="ReturnToFactory"/> stops the
        /// flight and returns nothing — without this the null-factory branch would
        /// Destroy the host's child on the first stopping impact.
        public bool IsCarriedByHost { get; private set; }

        /// <summary>
        /// How many further generations of the chain reaction this round may still seed —
        /// the Urchin's spike cascade (<c>ProjectileChainFirePrismEffectSO</c>). It is the
        /// same quantity the gun calls <c>energy</c>: it picks the projectile TIER from
        /// <see cref="ProjectileFactory.GetProjectile"/> and it is the recursion depth, so the
        /// two can never drift apart.
        ///
        /// **Zero is TERMINAL and that is load-bearing.** The 2023 original had no depth cap
        /// at all: its base tier fired a volley whose children were also base tier, so the
        /// only thing that ever stopped the cascade was territory conversion (a prism already
        /// yours is skipped by <see cref="DisallowImpactOnPrism"/>). That emergent brake is
        /// still the PRIMARY one and is deliberately kept — this counter is the second,
        /// authored brake that bounds the worst case, and the per-frame volley budget in
        /// <see cref="ChainReactionBudget"/> is the third.
        ///
        /// Per-FLIGHT: cleared by <see cref="Initialize"/> so a pooled reissue never inherits
        /// the previous shot's remaining depth.
        /// </summary>
        public int ChainGeneration { get; private set; }

        /// <summary>Stamped by <see cref="Gun.FireSingle"/> from the volley's energy.</summary>
        public void SetChainGeneration(int generation) => ChainGeneration = Mathf.Max(0, generation);

        /// <summary>
        /// The firing vessel's SPACE reach, carried DOWN the cascade so every generation
        /// inherits the range the pilot paid for. The vessel's gun stamps it on the first
        /// volley; each spike hands it to its own <see cref="LoadedGun"/>, which stamps it on
        /// the volley it fires — so one authored multiplier reaches the last generation
        /// without any generation having to look back up at the vessel (which, by then, may be
        /// dead, respawned, or on the other side of the cell). 1 = unscaled.
        /// </summary>
        public float ChainRangeScale { get; private set; } = 1f;

        public void SetChainRangeScale(float scale) => ChainRangeScale = Mathf.Max(0.01f, scale);

        /// <summary>
        /// Spikes this projectile's chain volley sprays when it lands (<see cref="Gun.ChainVolleySize"/>);
        /// its children carry one fewer. 0 = the legacy energy-derived count. Per-flight, cleared
        /// by <see cref="Initialize"/>.
        /// </summary>
        public int ChainVolleySize { get; private set; }

        public void SetChainVolleySize(int size) => ChainVolleySize = Mathf.Max(0, size);

        /// <summary>
        /// How much of its reach each generation hands to the next: the children of this spike
        /// launch at <see cref="ChainRangeScale"/> × this. Below 1 the cascade visibly runs out
        /// of steam as it spreads, which is what makes a deep chain feel like a wave rather
        /// than an expanding sphere.
        ///
        /// The Urchin's SPACE level-5 upgrade ("Deep Cascade") sets it to 1 so the wavefront
        /// keeps its full reach to the last generation. Propagated unchanged down the chain, so
        /// the pilot's upgrade state at FIRE time governs the whole cascade even if their level
        /// moves while it is still running.
        /// </summary>
        public float ChainRangeFalloff { get; private set; } = 1f;

        public void SetChainRangeFalloff(float falloff) => ChainRangeFalloff = Mathf.Clamp(falloff, 0.05f, 1f);


        /// <summary>
        /// Raised the instant this flight ends — at BOTH death points: the lifetime
        /// expiring in <see cref="MoveProjectileAsync"/>, and a stopping prism impact
        /// in <c>ProjectileImpactor</c>. The bool is true when a prism stopped it.
        ///
        /// This is "wherever the bullet would be destroyed" made addressable: the
        /// Sparrow's Turret Stance anchors its prism here instead of the shot simply
        /// vanishing. Per-FLIGHT — cleared by <see cref="Initialize"/>, so a pooled
        /// reissue never carries the previous shooter's handler.
        /// </summary>
        public event Action<Projectile, bool> FlightEnded;

        /// <summary>Raises <see cref="FlightEnded"/> exactly once per flight.</summary>
        internal void RaiseFlightEnded(bool stoppedByImpact)
        {
            if (_flightEndRaised) return;
            _flightEndRaised = true;
            FlightEnded?.Invoke(this, stoppedByImpact);
        }

        bool _flightEndRaised;

        private MeshRenderer meshRenderer;
        private Collider _rootCollider;

        // NEW: remember pooled parent so we can restore it
        private Transform _pooledParent;

        // Replaces Coroutine
        private CancellationTokenSource _moveCts;

        // Factory reference
        private ProjectileFactory _factory;

        private bool _poolParentCaptured;
        private bool _detachOnLaunch;
        private bool _detachedThisFlight;

        private void OnEnable()
        {
            if (!_poolParentCaptured)
            {
                _pooledParent = transform.parent;
                _poolParentCaptured = true;
            }

            // The detonator disables the root collider on detonation (DisableColliderNow) and
            // pool reuse must undo that, or every detonated missile is reissued as a
            // fly-through-everything dud.
            if (_rootCollider) _rootCollider.enabled = true;

            // Proximity collider-LOD: a projectile in flight is a focus, so the prism
            // colliders along its path (including distant structures it was fired at)
            // are awake by the time it arrives. Unregistered on pool return.
            //
            // ONLY a round that meets prisms through PhysX needs that. A SWEPT round reads
            // prisms out of PrismSpatialIndex (SweepPrismsAlong) and its trigger's prism case is
            // suppressed (ProjectileImpactor), so a prism collider near it does nothing for it -
            // while every focus is paid for by the LOD manager PER PRISM (the cull drain's
            // re-validation, NotifyPrismActivated and the Burst classification all loop the
            // foci). The Sparrow's full-auto keeps ~60 rounds in the air and the Brittle Star's
            // five guns up to ~2000 (its pool prewarms 1400), which turned the focus list - meant
            // for the handful of vessels - into the largest term of the LOD cost the moment
            // either gun was held.
            if (NeedsPrismColliders) PrismColliderLodManager.RegisterFocus(transform);
        }

        /// <summary>True when this round meets prisms through their PhysX colliders and so must
        /// keep the collider-LOD bubble awake around itself (see OnEnable).</summary>
        bool NeedsPrismColliders => !sweptPrismDetection;

        private void OnDisable()
        {
            if (NeedsPrismColliders) PrismColliderLodManager.UnregisterFocus(transform);
            ProjectileSweepBatch.Remove(this);

            // A pooled round is reissued to a different pilot at a different MASS level, so it
            // must not carry the last flight's shell back out with it. LaunchProjectile decides
            // the state again from that shot's own growth factor.
            if (chargeField) chargeField.gameObject.SetActive(false);
        }

        private void Awake()
        {
            InitialScale = transform.localScale;
            // A growth target that is NOT the root is never re-sized by
            // ApplyIntendedWorldScale, so the size it was authored at is the only baseline it
            // has — and a pooled reissue must start from it rather than from where the last
            // flight's growth left it.
            _growthTargetAuthoredScale = GrowthTarget.localScale;
            _rootCollider = GetComponent<Collider>();
            _loadedGun = GetComponent<LoadedGun>();   // only chain spikes carry one

            // cache whatever parent it has in the pool (ship container or pool root)
            _pooledParent = transform.parent;

            CacheTransformRole();
            CaptureTailRest();

            if (chargeField) chargeField.gameObject.SetActive(false);
        }

        /// <summary>
        /// Decides — once, from the prefab itself — whether MASS growth may scale this
        /// projectile's TRANSFORM, and the rule is exactly "does this transform draw a model?"
        ///
        /// Two structurally different things call themselves a projectile here. The bullets'
        /// <c>SparrowProjectile</c> puts its tracer mesh on its own root, so its transform IS
        /// the model and scaling it is what made growth look wrong. The Turret Stance's carried
        /// <c>ProjectileCollider</c> (a child of the fired prism) has no renderer at all — it is
        /// a bare hit sphere, its transform IS the hit volume, and scaling it is the only way
        /// its growth reaches PhysX.
        ///
        /// Derived rather than authored so it cannot be mis-set: a projectile that grows a
        /// visible body is a bug in any prefab, present or future, and this answers it from the
        /// prefab's own contents. Two renderers are excluded because neither draws the ROUND:
        /// the charge shell (it draws the hit volume) and the TAIL (it draws the round's path).
        /// </summary>
        void CacheTransformRole()
        {
            _transformIsHitVolume = true;

            var renderers = GetComponentsInChildren<Renderer>(true);
            for (int i = 0; i < renderers.Length; i++)
            {
                var r = renderers[i];
                if (!r) continue;
                if (chargeField && r.transform.IsChildOf(chargeField)) continue;
                // The TAIL is a Renderer too, and it draws the round's PATH rather than the
                // round. Counting it would tell a bare hit sphere (the turret's carried
                // collider) that it draws a model, and silently switch its growth off the
                // moment somebody gave it a tail.
                if (tail && r.transform.IsChildOf(tail.transform)) continue;
                _transformIsHitVolume = false;
                return;
            }
        }

        /// <summary>True when nothing visible hangs off this transform, so growth may scale
        /// it. See <see cref="CacheTransformRole"/>.</summary>
        bool _transformIsHitVolume = true;

        /// The gun a chain spike fires its next generation from; null on every ordinary round.
        private LoadedGun _loadedGun;

        /// <summary>
        /// Paints a spike in its firing domain's colours. Called from
        /// <see cref="LaunchProjectile"/> — NOT from <c>Start</c>, where it used to live.
        ///
        /// <c>Start</c> runs once per INSTANCE: on a fresh object it runs before
        /// <see cref="Initialize"/> has supplied <see cref="OwnDomain"/> (so the spike wore
        /// whatever <c>Domains.Blue</c> maps to), and on every subsequent pull from the pool
        /// it does not run at all (so a spike recycled from a Ruby pilot stayed Ruby in a Jade
        /// player's hands). Domain is re-read per flight for the same reason the gun re-reads
        /// it at fire time: domains re-pick at runtime and must never be snapshotted.
        ///
        /// The material is assigned as <c>sharedMaterial</c> — the theme's own asset, one per
        /// domain — so spikes of a domain still batch; the per-instance opacity that the
        /// launch and the embed fade animate rides a MaterialPropertyBlock instead of the
        /// per-renderer clone `.material` would mint.
        /// </summary>
        void ApplySpikeAppearance()
        {
            if (!spike) return;
            if (!meshRenderer) meshRenderer = GetComponent<MeshRenderer>();
            if (!meshRenderer || _themeManagerData == null) return;

            var domainMaterial = _themeManagerData.GetTeamSpikeMaterial(OwnDomain);
            if (domainMaterial) meshRenderer.sharedMaterial = domainMaterial;

            SetSpikeOpacity(0.5f);
        }

        Renderer[] _domainRenderers;

        /// <summary>
        /// Every renderer of this round that is authored with the domain placeholder (the base set's ship material)
        /// wears the firing domain's ship material, per flight like the spike's paint (a pooled round changes hands).
        /// </summary>
        void PaintDomainPlaceholders()
        {
            if (_themeManagerData == null) return;
            _domainRenderers ??= GetComponentsInChildren<Renderer>(true);
            for (int i = 0; i < _domainRenderers.Length; i++)
                _themeManagerData.PaintDomainPlaceholders(_domainRenderers[i], OwnDomain);
        }

        /// <summary>Per-instance opacity via MPB — never <c>renderer.material</c>.</summary>
        internal void SetSpikeOpacity(float opacity)
        {
            if (!meshRenderer) return;
            _mpb ??= new MaterialPropertyBlock();
            meshRenderer.GetPropertyBlock(_mpb);
            _mpb.SetFloat(OpacityId, opacity);
            meshRenderer.SetPropertyBlock(_mpb);
        }

        MaterialPropertyBlock _mpb;

        /*private void OnDestroy()
        {
            CSDebug.LogError("Projectile destroyed! Should not happen! Should return to pool!");
        }*/

        #region Initialization
        public virtual void Initialize(ProjectileFactory factory, Domains ownDomain, IVesselStatus vesselStatus, float charge, bool detachOnLaunch = false,
            bool stopOnFirstPrismImpact = false, bool spareOwnDomain = false, bool carriedByHost = false)
        {
            _factory = factory;
            OwnDomain = ownDomain;
            VesselStatus = vesselStatus;
            Charge = charge;
            _detachOnLaunch = detachOnLaunch;
            StopOnFirstPrismImpact = stopOnFirstPrismImpact;
            SpareOwnDomain = spareOwnDomain;
            IsCarriedByHost = carriedByHost;
            Cruises = false;
            _frozen = false;

            // Per-flight: a pooled reissue must not inherit the previous shooter's
            // end-of-flight handler, and the once-only latches must re-arm.
            FlightEnded = null;
            VesselStruck = null;
            _flightEndRaised = false;
            IsDetonating = false;

            // Likewise the previous shot's MASS growth — a caller that does not set it gets
            // the un-grown default rather than whoever fired this instance last.
            _flightGrowthFactor = 1f;
            _intendedWorldScale = Vector3.zero;

            // Per-flight payload. A pooled reissue must not inherit the previous shot's
            // warhead, its cairn, or a half-laid prism trail: a base rocket handed a heavy
            // rocket's instance would arrive carrying a fuze nobody armed.
            Payload = ProjectilePayload.Default;
            _prismTrail = null;
            _prismTrailLaid = 0;
            _sinceLastTrailPrism = 0f;

            // Per-flight chain state. Without these two an instance recycled out of the pool
            // would carry the previous cascade's remaining depth (deepening the chain for
            // free) and its spent embed latch (making the round un-embeddable for life).
            ChainGeneration = 0;
            ChainRangeScale = 1f;
            ChainRangeFalloff = 1f;
            ChainVolleySize = 0;
            _embedded = false;

            // A chain spike carries its own gun. It is a pooled prefab, so it cannot be
            // authored with the scene's factory or with a pilot — both arrive here, per
            // flight, from whoever fired this round. Re-supplied every flight rather than
            // once, because a pooled instance changes hands between pilots and domains.
            if (_loadedGun)
            {
                _loadedGun.SetProjectileFactory(factory);
                _loadedGun.Initialize(vesselStatus);
            }
        }

        public void SetType(ProjectileType type) => Type = type;

        /// <summary>
        /// The size this round should be IN THE WORLD, handed over by the gun at fire time and
        /// applied by <see cref="ApplyIntendedWorldScale"/> at launch.
        ///
        /// It is deliberately NOT applied by the gun. A round spawns parented to its fire
        /// container so it inherits that container's motion for the spawn frame, and a
        /// container is a POSE source, never a size source - its scale must not reach the
        /// round's mesh, collider or sweep radius. Cancelling it from the gun works only while
        /// the container's scale is UNIFORM: a local scale cannot undo a non-uniform parent
        /// that is also rotated (the product shears). A CHAIN hop's container is the previous
        /// spike itself, non-uniform at (0.4, 0.4, 2) and rotated to its own flight direction,
        /// so that error compounded once per generation.
        /// </summary>
        Vector3 _intendedWorldScale = Vector3.zero;

        public void SetIntendedWorldScale(Vector3 worldScale) => _intendedWorldScale = worldScale;

        /// <summary>
        /// Resolve <see cref="_intendedWorldScale"/> against whatever parent the round has
        /// AFTER the launch-time detach. Unparented (every spike, and every detachOnLaunch
        /// round) is the exact case: local scale IS world scale, so no compensation is needed
        /// and none can go wrong. A round that stays parented divides its parent's lossy scale
        /// out, which is exact for the uniform containers those rounds actually use.
        /// </summary>
        void ApplyIntendedWorldScale()
        {
            if (_intendedWorldScale == Vector3.zero) return;

            var parent = transform.parent;
            if (!parent)
            {
                transform.localScale = _intendedWorldScale;
                return;
            }

            var lossy = parent.lossyScale;
            transform.localScale = new Vector3(
                _intendedWorldScale.x / Mathf.Max(Mathf.Abs(lossy.x), 1e-4f),
                _intendedWorldScale.y / Mathf.Max(Mathf.Abs(lossy.y), 1e-4f),
                _intendedWorldScale.z / Mathf.Max(Mathf.Abs(lossy.z), 1e-4f));
        }
        #endregion

        #region Impact Checks
        /// <summary>
        /// Two independent reasons a projectile ignores a prism:
        /// (1) authored friendly-fire off for this projectile family (domain gate), unless the prism sits in a
        ///     Frenzy cell that turns friendly fire back on (<see cref="FrenzyVesselRules"/>);
        /// (2) the prism's PLACEMENT-IMMUNITY window (<see cref="Prism.ProjectileImmuneUntil"/>)
        ///     is still open. The Sparrow turret stamps a window on each fired prism spanning
        ///     its flight (it is parked live at the anchor from fire time) plus a short settle
        ///     after placement — a shot cannot destroy its own delivery, and a spray cannot
        ///     erase its own freshest output. One TIME rule instead of identity/owner special
        ///     cases; once the window closes the prism is ordinary friendly-fire mass.
        /// </summary>
        public bool DisallowImpactOnPrism(Prism prism) =>
            (!friendlyFire && prism.Domain == OwnDomain && !FrenzyVesselRules.ForcesFriendlyFire(prism.transform.position))
            || Time.time < prism.ProjectileImmuneUntil
            // A round never detonates on the ribbon IT laid. An IDENTITY test, not a window:
            // the mass is directly behind the round and inside its own hit sphere on the very
            // frame it appears, and a round that curls back onto its own line should still
            // pass through. Pool reuse clears trail membership (Prism.ResetState) and every
            // layer re-stamps its own, so "is this prism still in the ribbon I laid" is exactly
            // what this asks - the same identity test the Urchin's track teardown uses.
            || (_prismTrail != null && prism.Trail == _prismTrail);
        public bool DisallowImpactOnVessel(Domains vesselDomain) => vesselDomain == OwnDomain;
        #endregion

        public void LaunchProjectile(float projectileTime)
        {
            // A carried projectile has no factory BY DESIGN — its lifetime belongs to the
            // pooled host it is part of — so only shout about a missing one when there
            // should have been one.
            if (!_factory && !IsCarriedByHost)
            {
                CSDebug.LogError("No factory for this projectile found. Can't return to pool!");
            }

            FlightGeneration++;
            _frozen = false;   // a new flight is never frozen, whatever the last one ended as
            if (audioSystem)
                audioSystem.PlayGameplaySFX(GameplaySFXCategory.ProjectileLaunch, transform.position);
            ProjectileTime = projectileTime;

            if (_detachOnLaunch && transform.parent)
            {
                transform.SetParent(null, true);
                _detachedThisFlight = true;
            }
            else
            {
                _detachedThisFlight = false;
            }

            // === DETACH when spawned if it's a spike ===
            // A chain spike outlives the muzzle that fired it — its parent is very often
            // ANOTHER SPIKE that is about to retire into the pool — so it must fly in world
            // space or it would be dragged (and deactivated) with its parent.
            if (spike)
            {
                transform.SetParent(null, true);   // keep world position/rotation
                _detachedThisFlight = true;
                ApplySpikeAppearance();
            }
            PaintDomainPlaceholders();

            Stop(); // Stop any running movement before starting a new one

            // Size the round now that its parent chain is FINAL (both detach paths above have
            // run). Must precede CacheSweepRadius and the _launchScale capture below, or the
            // hit radius and the MASS growth baseline are taken from the pre-correction scale.
            ApplyIntendedWorldScale();

            // After every scale/parent change above — the carried turret collider is sized
            // per shot, so this cannot be cached at Awake.
            if (sweptPrismDetection) CacheSweepRadius();
            else _memberSweepRadius = MeasureHitRadius();

            // The growth baseline is whatever this shot actually launched at (the gun applies
            // projectileScale, the turret sizes its carried collider per shot), never the
            // prefab's InitialScale.
            //
            // A CHILD target has no such per-shot sizing pass, so last flight's growth would
            // still be sitting on it: restore the authored scale first, or a pooled missile
            // launches at the size the previous one died at and compounds every reuse.
            var growthTarget = GrowthTarget;
            if (growthTarget != transform)
                growthTarget.localScale = _growthTargetAuthoredScale;

            _flightGrowthSettled = false;
            _launchScale = growthTarget.localScale;
            _launchSweepRadius = _sweepRadius;

            // A model that IS the hit volume needs its sphere measured from the model, at the
            // authored scale restored just above. Re-measured per flight rather than at Awake
            // because the parent chain (and so the root-local matrix) is only final here.
            CaptureModelHitSphere();
            FitColliderToModel(1f);
            RefreshHitRadiusWorld();

            // The TAIL, for the same reason and at the same point as the hit sphere: the
            // round's parent chain, scale and position are all final here, and its body has
            // just been measured. Re-done per flight rather than once, because a pooled round
            // changes pilots, domains and MASS levels between shots.
            ReclaimTail();
            PaintTail();
            PlaceAndSizeTail(1f);

            // The charge shell only exists to sell growth, so a round that does not grow never
            // shows one. Sized here as well as in the flight loop: the loop's first tick lands a
            // frame later, and until then the shell would render at whatever scale the prefab
            // happened to author.
            if (chargeField)
            {
                bool grows = _flightGrowthFactor != 1f;
                if (grows)
                {
                    SizeChargeField();
                    StampChargeFieldSeed();
                }
                if (chargeField.gameObject.activeSelf != grows)
                    chargeField.gameObject.SetActive(grows);
            }

            _moveCts = CancellationTokenSource.CreateLinkedTokenSource(
                this.GetCancellationTokenOnDestroy());
            MoveProjectileAsync(projectileTime, _moveCts.Token).Forget();
        }

        public void ReturnToFactory()
        {
            Stop();

            // Carried by a pooled HOST (the turret prism): the host owns the lifetime
            // and its own end-of-flight handler does the reattach. Returning here would
            // fall through to the no-factory branch and Destroy the host's child.
            if (IsCarriedByHost) return;

            // Everything below deactivates this object, which would take a live ribbon with
            // it. Cut the tail loose FIRST so it fades on its own clock.
            ReleaseTailToFade();

            // Only reattach if we had detached for this flight
            if (_detachedThisFlight && _pooledParent != null && transform.parent == null)
            {
                transform.SetParent(_pooledParent, false);
                transform.localPosition = Vector3.zero;
                transform.localRotation = Quaternion.identity;
                transform.localScale    = Vector3.one; // or InitialScale
            }

            switch (ProjectileHome.Read(_factory))
            {
                case ProjectileHome.State.Pool:
                    _factory.ReturnProjectile(this);
                    break;

                // The shooter went while this round was in the air and its pools went with it
                // (see ProjectileHome): nothing is wrong and nothing is reported.
                case ProjectileHome.State.ShooterGone:
                    Retire();
                    break;

                // No factory was ever handed to this round: a wiring fault, which stays loud.
                default:
                    CSDebug.LogWarning("No projectile factory found to release projectile!");
                    Retire();
                    break;
            }
        }

        /// <summary>A round with no pool to go back to leaves the scene.</summary>
        void Retire()
        {
            if (Application.isPlaying) Destroy(gameObject);
            else DestroyImmediate(gameObject);
        }

        #region Embed (the Urchin spike's landing)

        bool _embedded;

        /// <summary>
        /// The sweep loops' one exit test. A FROZEN round (<see cref="Freeze"/>, possibly from
        /// inside a <see cref="VesselStruck"/> handler mid-sweep) has stopped too, and must stay at
        /// the point it was stopped rather than step on to the segment's end. An EMBEDDED round
        /// has stopped where it struck but has not raised <c>FlightEnded</c> yet (<see cref="EmbedAndRetire"/> defers that by the
        /// dwell), so <c>_flightEndRaised</c> alone let a spike that had visibly stopped keep
        /// dispatching the rest of that frame's hits - stealing and chain-firing from inside the
        /// prism it stuck in - then step on to the segment's end and run the fuze test
        /// (URCHIN_BACKLOG U4).
        /// </summary>
        bool FlightHalted => _flightEndRaised || _embedded || _frozen;

        /// <summary>
        /// Halts this round where it struck and leaves it standing in the prism for
        /// <paramref name="dwellSeconds"/>, then fades it out and returns it to the pool.
        /// This is the modern <c>TrailBlockImpactEffects.Stop</c> — the Urchin spike sticking
        /// into the mass it just converted.
        ///
        /// **It owns the pool return, and that is the whole point.** The 2023 original
        /// implemented Stop as a bare <c>StopCoroutine(moveCoroutine)</c>, which killed the
        /// coroutine whose terminal statement was the only <c>Destroy</c>/<c>ReturnToPool</c>
        /// call — so every spike that actually hit something (i.e. every spike that mattered)
        /// was immortal, and after the pool port it permanently drained a 1,500-deep pool.
        /// Cancelling <see cref="_moveCts"/> here has exactly that shape —
        /// <see cref="MoveProjectileAsync"/> swallows the cancellation and never reaches its
        /// tail — so the retirement must be, and is, explicit.
        ///
        /// Fading rather than vanishing is the continuity-of-existence law: nothing the player
        /// can see may pop out of existence.
        /// </summary>
        public void EmbedAndRetire(float dwellSeconds, float fadeSeconds = 0.35f)
        {
            if (_embedded) return;
            _embedded = true;

            Stop();                     // halt the mover; its tail will NOT run
            Velocity = Vector3.zero;

            EmbedAndRetireAsync(dwellSeconds, fadeSeconds, FlightGeneration,
                                this.GetCancellationTokenOnDestroy()).Forget();
        }

        async UniTaskVoid EmbedAndRetireAsync(float dwellSeconds, float fadeSeconds,
                                              int generation, CancellationToken token)
        {
            try
            {
                if (dwellSeconds > 0f)
                    await UniTask.Delay(System.TimeSpan.FromSeconds(dwellSeconds),
                                        DelayType.DeltaTime, PlayerLoopTiming.Update, token);

                // The instance may have been reissued while we waited (an embed dwell easily
                // outlives a pool round-trip). Acting on it now would retire someone else's
                // shot mid-flight.
                if (generation != FlightGeneration) return;

                if (spike && meshRenderer && fadeSeconds > 0f)
                {
                    const float from = 0.5f;      // the opacity a spike flies at
                    float t = 0f;
                    while (t < fadeSeconds && !token.IsCancellationRequested)
                    {
                        t += Time.deltaTime;
                        SetSpikeOpacity(Mathf.Lerp(from, 0f, t / fadeSeconds));
                        await UniTask.Yield(PlayerLoopTiming.Update, token);
                        if (generation != FlightGeneration) return;
                    }
                }

                if (generation != FlightGeneration) return;

                RaiseFlightEnded(stoppedByImpact: true);
                ReturnToFactory();
            }
            catch (OperationCanceledException) { }
            catch (Exception ex)
            {
                CSDebug.LogError($"[Projectile] Embed retire error: {ex}");
            }
        }

        static readonly int OpacityId = Shader.PropertyToID("_Opacity");

        #endregion

        // The per-frame flight step, split into its named parts so a Profiler capture can say
        // which one a heavy gunfight is paying for (PERFORMANCE_OPTIMIZATION.md §1, S5). The
        // step itself runs as a UniTask continuation, which the Profiler otherwise reports only
        // as the self time of UniTaskLoopRunnerPreLateUpdate.
        static readonly Unity.Profiling.ProfilerMarker s_GrowthMarker = new("Projectile.Growth");
        static readonly Unity.Profiling.ProfilerMarker s_SweepVesselsMarker = new("Projectile.SweepVessels");
        static readonly Unity.Profiling.ProfilerMarker s_SweepPrismsMarker = new("Projectile.SweepPrisms");
        static readonly Unity.Profiling.ProfilerMarker s_FuzeMarker = new("Projectile.Fuze");

        private async UniTaskVoid MoveProjectileAsync(float projectileTime, CancellationToken token)
        {
            float elapsedTime = 0f;
            var t = transform; // cache
            var useSpike = spike && meshRenderer;
            bool fuzed = false;
            int generation = FlightGeneration;
            bool batched = sweptPrismDetection || sweptVesselDetection;

            try
            {
                // A CRUISING round (Cruises) has no lifetime and no ease-out: it holds its
                // launch velocity until its owner freezes or retires it. Read per frame, because
                // the owner sets it after the first step has already run inside the fire call.
                while ((Cruises || elapsedTime < projectileTime) && !token.IsCancellationRequested)
                {
                    float deltaTime = Time.deltaTime;
                    float factor = Cruises ? 1f : Mathf.Cos(elapsedTime * Mathf.PI / (2f * projectileTime));

                    // The batched broad phase (ProjectileSweepBatch): join it, and if this is the frame's first
                    // swept step, build it for every round in flight - before any of them moves.
                    if (batched)
                    {
                        ProjectileSweepBatch.Add(this);
                        ProjectileSweepBatch.EnsureBuilt();
                    }

                    // Grow BEFORE the step is swept, so this frame's hit volume is the size the
                    // round has actually reached rather than the one it left the muzzle at.
                    // Latched: a round that finished swelling early holds a size that will not
                    // change again, and re-writing that transform every frame for the rest of
                    // the flight would dirty its hierarchy for nothing.
                    if (_flightGrowthFactor != 1f && !_flightGrowthSettled)
                    {
                        using (s_GrowthMarker.Auto())
                            ApplyFlightGrowth(Mathf.Min(1f, elapsedTime / projectileTime));
                    }

                    Vector3 sweepFrom = t.position;
                    t.position += Velocity * (deltaTime * factor);

                    // The prism trail. Laid off the DISTANCE actually covered by this step, so
                    // the ribbon's spacing is the authored one whatever the round's speed, its
                    // SPACE level or the cosine falloff of its own flight are doing.
                    LayFlightTrail(sweepFrom, t.position);

                    // Vessels FIRST: a round that would have struck a hull mid-step must not
                    // be consumed by a prism it reached later along the same segment. The two
                    // sweeps are separate queries because their target sets live in different
                    // places - prisms in PrismSpatialIndex, vessels in PhysX - and merging
                    // them would mean putting one of those populations in the other's store.
                    if (sweptVesselDetection)
                    {
                        using (s_SweepVesselsMarker.Auto())
                            SweepVesselsAlong(sweepFrom, t.position);
                        // FlightHalted, not _flightEndRaised: it also covers _embedded, so a
                        // projectile that lodged mid-sweep stops sweeping too.
                        if (FlightHalted) return;
                    }

                    if (!sweptPrismDetection && HasVirtualPrisms())
                    {
                        // a trigger round reaches every PRISM with a GameObject through PhysX; a VIRTUAL entry (a
                        // creature that is only data, Docs/SWARM_FAUNA.md §19) has no collider, so the index's own
                        // virtual entries are swept for (and join the same dispatch) explicitly
                        SweepPrismsAlong(sweepFrom, t.position, virtualOnly: true);
                        if (FlightHalted) return;
                    }

                    if (sweptPrismDetection)
                    {
                        using (s_SweepPrismsMarker.Auto())
                            SweepPrismsAlong(sweepFrom, t.position);

                        // A stopping impact has already run the whole end-of-flight path
                        // (RaiseFlightEnded + ReturnToFactory). Returning rather than
                        // breaking is deliberate: the loop's tail would otherwise fire the
                        // end effects a second time on an instance already back in the pool.
                        // An embedded round has stopped too, and owns its own retirement.
                        if (FlightHalted)
                            return;
                    }

                    // LIT: the sphere this round would detonate inside, drawn on the mass it
                    // covers in the shooter's domain colour, so a warhead's threat volume is
                    // something the arena can READ rather than something only the shooter knows.
                    // Published from inside the flight loop off the same radius the fuze itself
                    // tests, so the light and the trigger are one number - a fuze that armed at a
                    // radius the light did not draw would be worse than no light. The bank fades
                    // it out by itself when the round is retired or detonates.
                    bool fuzeTripped;
                    using (s_FuzeMarker.Auto())
                    {
                        PublishFuzeLit(t.position);

                        // The PROXIMITY FUZE. Checked after the step so it reads the position the
                        // round actually reached this frame, and after the swept prism dispatch so a
                        // direct hit - which ends the flight from inside that call - always wins.
                        fuzeTripped = FuzeRadiusMultiplier > 0f && !IsDetonating
                            && ProximityFuzeTripped(t.position);
                    }

                    if (fuzeTripped)
                    {
                        // The round stops here, and its DIRECT-hit collider goes with it: the
                        // detonation's return delay leaves this object parked and live for a
                        // quarter second, and a pilot brushing it in that window would run the
                        // whole direct-strike chain on a rocket that has already gone off.
                        // OnEnable re-enables it on the next pull from the pool.
                        if (_rootCollider) _rootCollider.enabled = false;
                        fuzed = true;
                        break;
                    }

                    if (useSpike)
                    {
                        float percentRemaining = elapsedTime / projectileTime;
                        if (percentRemaining > 0.9f)
                            SetSpikeOpacity(1f - Mathf.Pow(percentRemaining, 4f));
                    }

                    elapsedTime += deltaTime;
                    await UniTask.Yield(PlayerLoopTiming.PreLateUpdate, token);
                }

                // Death point #1: the lifetime expired, or the proximity fuze tripped. Signal
                // before the end effects, so a host that leaves something behind (the turret
                // prism's anchor) acts on the position the shot actually reached rather than a
                // pooled instance that has already been reset.
                //
                // A fuzed round reports stoppedByImpact: it did not run out of life, something
                // came close enough to set it off.
                RaiseFlightEnded(stoppedByImpact: fuzed);

                projectileImpactor.ExecuteEndEffects();
                // ReturnToFactory(); // handled by end effects (delayed)
            }
            catch (OperationCanceledException) { }
            catch (Exception ex)
            {
                CSDebug.LogError($"[Projectile] Move loop error: {ex}");
            }
            finally
            {
                // Only THIS flight's registration: a relaunch has already bumped the generation and joined
                // the batch again, and this (cancelled) loop must not take that away.
                if (batched && generation == FlightGeneration) ProjectileSweepBatch.Remove(this);
            }
        }

        #region Flight prism trail

        // ONE Trail per flight, created lazily at the first prism. It is what makes the ribbon a
        // 1D PRISMSCAPE rather than a line of loose Singletons - the dimension the topology
        // ladder reads, and the membership stamp rule 30's identity test needs. Cleared per
        // flight in Initialize, so a pooled reissue starts a new ribbon rather than extending
        // whoever fired this instance last.
        Trail _prismTrail;
        int _prismTrailLaid;
        float _sinceLastTrailPrism;

        /// <summary>
        /// Lays this step's share of the round's prism trail.
        ///
        /// <para><b>It is CONSERVED MASS, placed by an active force.</b> Nothing here removes a
        /// prism, and nothing ages one out: once laid, a trail prism is ordinary mass in the
        /// shooter's domain that the food web grazes, a rival steals, and any weapon destroys —
        /// which is also what returns it to the pool. There is no teardown for the same reason a
        /// vessel's own trail has none.</para>
        ///
        /// <para><b>Per-peer, like the flight that lays it.</b> A projectile is a local,
        /// unreplicated object simulated on every peer off a replicated press at a replicated
        /// pose, exactly as a vessel's trail is laid locally off replicated motion. The ribbon
        /// therefore agrees across peers to the same extent the flight does, and needs no
        /// networking of its own.</para>
        ///
        /// <para>The CAP is the collider-budget statement and is checked before the spacing: a
        /// round's range is a function of its SPACE level, so spacing alone bounds nothing.</para>
        /// </summary>
        void LayFlightTrail(Vector3 from, Vector3 to)
        {
            if (!Payload.LayPrismTrail) return;
            if (prismTrailSpacing <= 0f || !prismTrailChannel) return;
            if (_prismTrailLaid >= prismTrailMaxPrisms) return;

            _sinceLastTrailPrism += Vector3.Distance(from, to);
            if (_sinceLastTrailPrism < prismTrailSpacing) return;
            _sinceLastTrailPrism = 0f;

            // Aim the prism down the round's own flight so the ribbon reads as a line the rocket
            // drew. A round is never stationary in this loop, but guard anyway: SafeLookRotation
            // refuses a zero direction rather than inventing a pose.
            if (!SafeLookRotation.TryGet(Velocity, out var rotation, this, logError: false))
                rotation = transform.rotation;

            _prismTrail ??= new Trail();

            var playerName = VesselStatus?.Player != null ? VesselStatus.PlayerName : null;

            var laid = BoostRingBuilder.LayOne(
                prismTrailChannel, to, rotation, prismTrailScale, prismTrailKind,
                OwnDomain, playerName, $"{playerName}::missiletrail::{GetInstanceID()}::{_prismTrailLaid}",
                _prismTrail);

            if (!laid) return;   // pool exhausted - lay the next one at the next interval

            if (prismTrailImmunitySeconds > 0f)
                laid.ProjectileImmuneUntil = Time.time + prismTrailImmunitySeconds;

            _prismTrailLaid++;
        }

        #endregion

        #region Swept contact detection
        //
        // TWO sweeps, one shape. A projectile's mover TELEPORTS (position += Velocity*dt),
        // so the only thing PhysX ever sees is where a step LANDED - and it sees even that
        // once per FIXED timestep, not once per frame. Both target populations therefore
        // need the segment testing explicitly; they stay separate queries only because the
        // two populations live in different stores (prisms in PrismSpatialIndex, vessels in
        // PhysX), and merging them would mean putting one inside the other.

        /// <summary>
        /// Extra radius added when GATHERING candidates, on top of the projectile's own hit
        /// radius. <see cref="PrismSpatialIndex.QuerySegment"/> tests a prism's CENTRE, so
        /// without an allowance a prism whose body crosses the path but whose centre sits
        /// beside it would be missed. Sized to comfortably exceed the bounding radius of the
        /// largest prism the guns meet (a 0.8×0.5×5 turret prism is ~2.5, stretched by MASS);
        /// every candidate is then re-tested precisely against its own bounds, so a generous
        /// value costs a few extra distance checks, never a false hit.
        /// </summary>
        const float SweepCandidateExtent = 8f;

        /// <summary>
        /// One ordered contact along this frame's segment. The impactor is held as
        /// <see cref="ImpactorBase"/> rather than as a concrete type because BOTH sweeps —
        /// prisms and vessels — order and dispatch identically; the base is a MonoBehaviour,
        /// so the destroyed-since-gathered null check below still reads correctly.
        /// </summary>
        readonly struct SweepHit
        {
            public readonly float T;                 // parameter along this frame's segment
            public readonly ImpactorBase Impactor;
            /// <summary>A VIRTUAL index entry (Docs/SWARM_FAUNA.md §19), or -1. Its impactor is null until its turn in
            /// the nearest-first dispatch, when the index materialises it into a real prism.</summary>
            public readonly int VirtualId;
            public SweepHit(float t, ImpactorBase impactor) { T = t; Impactor = impactor; VirtualId = -1; }
            public SweepHit(float t, int virtualId) { T = t; Impactor = null; VirtualId = virtualId; }
        }

        // Shared scratch, RENTED BY DEPTH. The sweep is main-thread but it is NOT
        // non-reentrant, which an earlier comment here asserted and the Urchin disproved:
        // dispatching a swept hit runs the effect list synchronously, ProjectileChainFire
        // fires the next generation from inside it, and that child's MoveProjectileAsync runs
        // synchronously up to its first await - which is PAST its own first SweepPrismsAlong.
        // So a child clears and refills the very list its parent is mid-iteration over,
        // dropping the parent's remaining hits and re-dispatching converted prisms. Depth is
        // bounded by ChainGeneration (<= 4) and the per-frame volley budget, so a small stack
        // of buffers covers it; the lists grow on demand and are never freed.
        static readonly List<List<Prism>> s_candidatePool = new();
        static readonly List<List<SweepHit>> s_hitPool = new();
        static int s_sweepDepth;

        static (List<Prism> candidates, List<SweepHit> hits) RentSweepBuffers(int depth)
        {
            while (s_candidatePool.Count <= depth)
            {
                s_candidatePool.Add(new List<Prism>(64));
                s_hitPool.Add(new List<SweepHit>(16));
                s_virtualPool.Add(new List<int>(8));
            }
            return (s_candidatePool[depth], s_hitPool[depth]);
        }
        // rented by depth with the other two, for the same re-entrancy reason
        static readonly List<List<int>> s_virtualPool = new();
        static readonly Comparison<SweepHit> s_nearestFirst = (x, y) => x.T.CompareTo(y.T);

        float _sweepRadius = 0.5f;

        static bool HasVirtualPrisms()
        {
            var index = PrismSpatialIndex.Instance;
            return index && index.IsAvailable && index.VirtualCount > 0;
        }

        // ---- in-flight growth (MASS) ----
        float _flightGrowthFactor = 1f;
        Vector3 _launchScale = Vector3.one;
        Vector3 _growthTargetAuthoredScale = Vector3.one;
        bool _flightGrowthSettled;
        float _launchSweepRadius = 0.5f;

        /// <summary>
        /// How many times its launch size this round swells to by the end of its flight. Set
        /// per shot from the vessel's live MASS level; 1 = no growth (every projectile that
        /// does not opt in). WHAT grows — the root's hit volume or a visual child, on the
        /// cross-section or on every axis — is the prefab's business, not the shooter's; see
        /// <see cref="ApplyFlightGrowth"/>.
        /// </summary>
        public void SetFlightGrowth(float factor) => _flightGrowthFactor = Mathf.Max(0.01f, factor);

        /// <summary>
        /// Grows the round's HIT VOLUME toward its full factor across the flight, and draws
        /// that volume with the charge shell — the size you see is the size that hits.
        ///
        /// **Growth is a hit volume, not a size.** The tracer mesh is a unit sphere at
        /// (0.75, 0.75, 20) — a 20-long dart — and swelling its cross-section 6× drew a fat
        /// lozenge: mechanically right, and it read as a small ship firing cannonballs, which
        /// is the exact silliness the growth pass set out to avoid. So the MODEL now stays the
        /// size it left the muzzle for the whole flight and <see cref="chargeField"/> — a
        /// see-through, additive, mostly-empty shell — is what carries the read. It is sized to
        /// exactly <see cref="_sweepRadius"/>, so it is not an impression of the hit volume, it
        /// IS the hit volume, and a pilot can still see the arena through their own enormous
        /// round.
        ///
        /// The transform is scaled only when it is not drawing anything
        /// (<see cref="CacheTransformRole"/>) — the Turret Stance's carried collider, where the
        /// transform IS the hit volume and scaling it is the only way growth reaches PhysX.
        ///
        /// The hit radius is scaled EXPLICITLY rather than re-derived from lossyScale, because
        /// a SphereCollider takes the largest lossy component: with the dart's length left
        /// alone, that stays the z-stretch and the derived radius would never move. (Consequence,
        /// and a deliberate scope line kept from the growth pass: the swept PRISM radius grows,
        /// while the PhysX radius the vessel/mine path uses is unchanged for the dart. Growing
        /// bullets against vessels is a Dog Fight balance change, not a prism-clearing one.)
        ///
        /// **<see cref="flightGrowthTarget"/> is the one exception, and it is a narrow one.**
        /// A round whose MODEL was authored far smaller than the hit volume it already had has
        /// no growing hit volume to draw — a shell would show a sphere that never moves — and
        /// growing that model walks it INTO its own reach rather than out past it. The skyburst
        /// missile is the only one: ~1.7 u long inside an 8.5 u-RADIUS sphere. Its collider and
        /// its launch scale are untouched, so its reach does not move either.
        ///
        /// **When it grows is <see cref="flightGrowthCompleteAt01"/>** — the whole flight
        /// (the tracer, whose size therefore reports how far it has come) or an early window
        /// it then holds (the missile). See <see cref="RoundGrowthRamp"/>.
        /// </summary>
        void ApplyFlightGrowth(float progress01)
        {
            float g = RoundGrowthRamp.At(progress01, _flightGrowthFactor, flightGrowthCompleteAt01);

            // A settled round stops re-writing its transform — but a charge shell has to keep
            // tracking whatever its parent's scale is doing, so a round that draws one never
            // latches. Rounds on the full-flight shape never settle mid-flight anyway (the
            // mover's progress only reaches 1 at the end), so this costs the tracer nothing.
            _flightGrowthSettled = !chargeField
                && RoundGrowthRamp.IsComplete(progress01, flightGrowthCompleteAt01);

            _sweepRadius = _launchSweepRadius * g;

            if (flightGrowthTarget)
            {
                flightGrowthTarget.localScale = flightGrowthUniform
                    ? _launchScale * g
                    : new Vector3(_launchScale.x * g, _launchScale.y * g, _launchScale.z);
                FitColliderToModel(g);
                PlaceAndSizeTail(g);
            }
            else if (_transformIsHitVolume)
                transform.localScale = new Vector3(_launchScale.x * g, _launchScale.y * g, _launchScale.z);

            RefreshHitRadiusWorld();
            SizeChargeField();
        }

        /// <summary>
        /// Re-reads <see cref="HitRadiusWorld"/> off the live collider and the live scale — the
        /// same "largest lossy component" rule <see cref="CacheSweepRadius"/> uses, because that
        /// is the rule PhysX itself applies to a SphereCollider.
        ///
        /// Rounds whose hit volume is not a sphere fall back to a conservative half-extent; the
        /// fuze and the warhead are opt-in and every round that uses them is a sphere.
        /// </summary>
        void RefreshHitRadiusWorld()
        {
            if (_rootCollider is SphereCollider sphere)
            {
                Vector3 lossy = _rootCollider.transform.lossyScale;
                HitRadiusWorld = sphere.radius * Mathf.Max(Mathf.Abs(lossy.x),
                    Mathf.Max(Mathf.Abs(lossy.y), Mathf.Abs(lossy.z)));
                return;
            }

            HitRadiusWorld = _rootCollider
                ? Mathf.Min(_rootCollider.bounds.extents.x,
                    Mathf.Min(_rootCollider.bounds.extents.y, _rootCollider.bounds.extents.z))
                : 0f;
        }

        /// <summary>
        /// Puts the charge shell at exactly <paramref name="worldRadius"/> in the WORLD, given
        /// whatever the parent's scale happens to be.
        ///
        /// The dart's own transform is non-uniform — (0.75, 0.75, 20) — so a uniform world sphere
        /// under it needs a per-axis divide. That is only safe because the shell is authored
        /// with identity rotation: a non-uniform parent above a ROTATED child is a shear, and no
        /// local scale can undo one. Keep the shell unrotated.
        ///
        /// The mesh is Unity's built-in sphere, whose object-space radius is 0.5 — hence the
        /// diameter, not the radius, is what the scale has to produce.
        /// </summary>
        public static Vector3 ChargeFieldLocalScale(float worldRadius, Vector3 parentLossyScale)
        {
            float diameter = 2f * Mathf.Max(worldRadius, 0f);
            return new Vector3(
                diameter / Mathf.Max(Mathf.Abs(parentLossyScale.x), 1e-4f),
                diameter / Mathf.Max(Mathf.Abs(parentLossyScale.y), 1e-4f),
                diameter / Mathf.Max(Mathf.Abs(parentLossyScale.z), 1e-4f));
        }

        static readonly int RoundSeedId = Shader.PropertyToID("_RoundSeed");
        Renderer _chargeFieldRenderer;
        MaterialPropertyBlock _chargeFieldProps;

        /// <summary>
        /// Gives this shot's charge shell its own identity — one random number, written ONCE per
        /// launch, read by <c>Shader Graphs/ProjectileChargeField</c> out of the GPU-instancing
        /// buffer.
        ///
        /// It exists because the shell has no implicit signal that can tell two rounds apart, and
        /// that is arithmetic rather than taste. At 90 volleys/s over a 0.3 s flight, consecutive
        /// volleys differ in world radius by <b>0.0183 units</b>; turning that into half a
        /// discharge cycle needs a per-round discharge rate of ~159 Hz, i.e. thirty bolts inside
        /// one round's own flight. The other two candidates are worse: TIME is identical for every
        /// round alive at an instant, and LATERAL POSITION is identical for every round from one
        /// muzzle while the ship flies straight — which is most of the time it is firing. So every
        /// round in the stream drew the same stroke, and the twin muzzles were only the most
        /// obvious symptom of it.
        ///
        /// The cost is one <see cref="Renderer.SetPropertyBlock"/> per SHOT — never per frame,
        /// which is the thing the shell was designed to avoid (see <see cref="SizeChargeField"/>).
        /// It moves the material off the SRP Batcher and onto GPU instancing, which is the right
        /// trade for ~54 identical spheres that must all look different: they still batch into one
        /// instanced draw, and now they can differ.
        /// </summary>
        void StampChargeFieldSeed()
        {
            if (!_chargeFieldRenderer)
            {
                if (!chargeField) return;
                _chargeFieldRenderer = chargeField.GetComponentInChildren<Renderer>();
                if (!_chargeFieldRenderer) return;
            }

            _chargeFieldProps ??= new MaterialPropertyBlock();
            _chargeFieldRenderer.GetPropertyBlock(_chargeFieldProps);
            _chargeFieldProps.SetFloat(RoundSeedId, UnityEngine.Random.value);
            _chargeFieldRenderer.SetPropertyBlock(_chargeFieldProps);
        }

        /// <summary>
        /// One transform write per live round per frame — and that is the ONLY per-frame cost
        /// the shell has. At 90 volleys/s over a 0.3 s flight a single Sparrow keeps ~54 of
        /// these in the air, so the skimmer crackle's driver (a per-renderer
        /// MaterialPropertyBlock carrying two 16-element vector arrays, pushed EVERY FRAME)
        /// would be ruinous here. Growth needs no stamp at all: the shader reads the shell's
        /// own world radius back off the model matrix, which the CPU had to write anyway.
        ///
        /// Note this is not an argument against <see cref="StampChargeFieldSeed"/>, which
        /// writes one float ONCE PER SHOT. Per-frame is the cost that scales with 54 live
        /// rounds; per-shot does not.
        /// </summary>
        void SizeChargeField()
        {
            if (!chargeField) return;
            var parent = chargeField.parent;
            chargeField.localScale = ChargeFieldLocalScale(
                _sweepRadius, parent ? parent.lossyScale : Vector3.one);
        }

        // ---- the model-IS-the-hit-volume path (flightGrowthTarget) ----
        Vector3 _modelHitCentre;      // root-local, at growth 1
        Vector3 _modelHitExtents;     // root-local half-extents, at growth 1
        bool _fitsColliderToModel;

        /// <summary>
        /// Measures the growth target's drawn geometry in THIS projectile's local space, so the
        /// hit sphere can be fitted to the model rather than authored beside it.
        ///
        /// Read from the renderer's own local bounds through the renderer→root matrix, so it is
        /// correct for any nesting, rotation or child scale and hardcodes nothing about the one
        /// prefab that uses it. Mesh bounds need no Read/Write enabled.
        /// </summary>
        void CaptureModelHitSphere()
        {
            _fitsColliderToModel = false;
            if (!flightGrowthTarget || _rootCollider is not SphereCollider) return;

            var renderer = flightGrowthTarget.GetComponentInChildren<Renderer>();
            if (!renderer) return;

            var toRoot = transform.worldToLocalMatrix * renderer.transform.localToWorldMatrix;
            var local = renderer.localBounds;
            Vector3 c = local.center, e = local.extents;

            var min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue);
            var max = new Vector3(float.MinValue, float.MinValue, float.MinValue);
            for (int i = 0; i < 8; i++)
            {
                var corner = toRoot.MultiplyPoint3x4(new Vector3(
                    c.x + ((i & 1) == 0 ? -e.x : e.x),
                    c.y + ((i & 2) == 0 ? -e.y : e.y),
                    c.z + ((i & 4) == 0 ? -e.z : e.z)));
                min = Vector3.Min(min, corner);
                max = Vector3.Max(max, corner);
            }

            _modelHitCentre  = (min + max) * 0.5f;
            _modelHitExtents = (max - min) * 0.5f;
            _fitsColliderToModel = true;
        }

        /// <summary>
        /// The hit sphere's radius: the model at its WIDEST across the flight axis. For a body
        /// of revolution that is its radius; the box DIAGONAL would overstate a round missile by
        /// √2, which is the mistake to avoid here.
        /// </summary>
        public static float ModelHitRadius(Vector3 halfExtents, float growth)
            => Mathf.Max(halfExtents.x, halfExtents.y) * growth;

        /// <summary>
        /// The hit sphere's centre, placed so its FRONT surface sits exactly on the model's tip.
        ///
        /// That is the whole contract: a projectile model may stick out the BACK of its collider
        /// — a tail that has already passed you cannot cause a false read — but never out the
        /// FRONT, where the nose would visibly reach a target before the hit registers. Both this
        /// and the radius are linear in growth, because the model scales about the root origin.
        /// </summary>
        public static Vector3 ModelHitCentre(Vector3 centre, Vector3 halfExtents, float growth)
        {
            float radius = ModelHitRadius(halfExtents, 1f);
            return new Vector3(centre.x, centre.y, centre.z + halfExtents.z - radius) * growth;
        }

        /// <summary>
        /// Re-fits the sphere collider to the grown model. Runs only while the round is still
        /// swelling — the settle latch stops the growth pass once the size is final, and a held
        /// size needs no further write.
        /// </summary>
        void FitColliderToModel(float growth)
        {
            if (!_fitsColliderToModel || _rootCollider is not SphereCollider sphere) return;
            sphere.radius = ModelHitRadius(_modelHitExtents, growth);
            sphere.center = ModelHitCentre(_modelHitCentre, _modelHitExtents, growth);
        }

        /// <summary>
        /// What the in-flight growth scales — the authored <see cref="flightGrowthTarget"/>,
        /// or this projectile's own root when none is wired (every round that already grew).
        /// </summary>
        Transform GrowthTarget => flightGrowthTarget ? flightGrowthTarget : transform;

        #region Proximity fuze

        // The fuze asks TWO questions of two very differently-populated layers, so it runs two
        // queries with two buffers rather than one query over a combined mask.
        //
        // WHY (this replaced a single 24-slot Collider[] over Ships|Crystals, and the reasoning
        // that justified it was inverted): OverlapSphereNonAlloc fills its buffer in unspecified
        // broadphase order and silently discards the rest, and EVERY discriminating test here
        // runs AFTER the fill. "It takes the first qualifying hit and stops" is therefore not a
        // defence - the query cannot be asked for only qualifying hits. Layer 9 (Crystals) is
        // dominated by things this fuze REJECTS: every flora heart (one always-on collider per
        // plant - a lattice colony or a Hesperides garden stands hundreds), every own-domain
        // creature's heart, and every free crystal drop. Any of those can fill the buffer and
        // push the one opposing hull out of the result, so an armed rocket flies straight
        // through a pilot, order-dependently and with nothing logged.
        //
        // Splitting the query makes the VESSEL half exact: a Ships-only buffer can only ever
        // hold vessels, so with a lobby of at most a handful it cannot truncate at all. The
        // crowded layer gets a bigger buffer plus grow-and-retry.
        static Collider[] s_fuzeVesselHits = new Collider[16];
        static Collider[] s_fuzeHeartHits = new Collider[128];

        // A saturated query is a POSSIBLY-TRUNCATED query, so grow and re-ask instead of
        // accepting an arbitrary subset. Capped so a pathological cell cannot allocate without
        // bound; at the cap we take what we got, which is still strictly more than before.
        const int FuzeBufferCap = 1024;

        // Ships and Crystals, resolved once each. 0 = not looked up yet, -1 = this project has
        // no such layer (in which case that half of the fuze stands down rather than querying
        // everything).
        static int s_fuzeVesselMask;
        static int s_fuzeHeartMask;

        static int ResolveLayerMaskOnce(ref int cache, string layerName)
        {
            if (cache != 0) return cache;
            int layer = LayerMask.NameToLayer(layerName);
            cache = layer >= 0 ? 1 << layer : -1;
            return cache;
        }

        /// <summary>
        /// Overlap that never silently truncates: if the buffer came back full the result may be
        /// a subset, so grow and re-ask. Returns the hit count and leaves the (possibly
        /// reallocated) buffer in <paramref name="buffer"/>.
        /// </summary>
        static int OverlapGrowing(Vector3 position, float radius, int mask, ref Collider[] buffer)
        {
            while (true)
            {
                int found = Physics.OverlapSphereNonAlloc(position, radius, buffer, mask,
                                                          QueryTriggerInteraction.Collide);
                if (found < buffer.Length || buffer.Length >= FuzeBufferCap) return found;
                buffer = new Collider[buffer.Length * 2];
            }
        }

        /// <summary>
        /// Publish this round's armed fuze volume as a LIT sphere. A no-op on every round in the
        /// game but the skyburst: <c>proximityFuzeRadiusMultiplier</c> is 0 elsewhere, so there
        /// is no fuze to draw and nothing is published.
        ///
        /// The radius is <see cref="HitRadiusWorld"/> x the fuze multiplier - the exact expression
        /// <see cref="ProximityFuzeTripped"/> tests - which means it GROWS with MASS along with
        /// the round it belongs to, and a round still leaving the bay draws the small volume it
        /// actually has.
        /// </summary>
        void PublishFuzeLit(Vector3 position)
        {
            float radius = HitRadiusWorld * FuzeRadiusMultiplier;
            if (radius <= 0f || IsDetonating) return;

            // Domains.Blue for an unrostered round (the anonymous-explosion case) rather than a
            // guessed team: PrismLit.DomainTint answers white for the sentinel, which reads as a
            // neutral threat rather than as somebody else's.
            var domain = VesselStatus?.Player != null ? VesselStatus.Domain : Domains.Blue;
            PrismLit.PublishLight(GetInstanceID(), LitVolume.Sphere(position, radius), 1f, domain);
        }

        /// <summary>
        /// Is there anything within the fuze radius worth detonating on?
        ///
        /// <para>An explicit overlap rather than a second trigger collider, for three reasons.
        /// A 150-unit trigger dragged through a cell would mint thousands of PhysX pairs per
        /// frame that all get discarded (the problem <c>AOEExplosion.ApplyPrismExclusion</c>
        /// exists to solve). A trigger would arrive through <c>AcceptImpactee</c> and run the
        /// round's DIRECT-hit effect list - spinning a pilot and scoring a missile strike on a
        /// near miss. And the overlap ignores the collision matrix, which is what lets one query
        /// see both vessels and crystals. It is the same reasoning
        /// <c>ExplosionImpactor.SweepCrystals</c> records.</para>
        ///
        /// <para><b>Own-domain things never trip it</b>, vessels and creatures alike. Detonating
        /// on a teammate is pure grief, and detonating on your own domain's wildlife wastes the
        /// rocket - so the rule is one rule, and it does not depend on an upgrade state that
        /// would make the fuze behave differently at different element levels.</para>
        /// </summary>
        bool ProximityFuzeTripped(Vector3 position)
        {
            float radius = HitRadiusWorld * FuzeRadiusMultiplier;
            if (radius <= 0f) return false;

            // A VESSEL - identified the way every other impact path identifies one, through the
            // ImpactCollider its hull carries. Asked first: it is the cheap query, it is the
            // case the weapon exists for, and it is the one that must never be crowded out.
            int vesselMask = ResolveLayerMaskOnce(ref s_fuzeVesselMask, "Ships");
            if (vesselMask > 0)
            {
                int found = OverlapGrowing(position, radius, vesselMask, ref s_fuzeVesselHits);
                for (int i = 0; i < found; i++)
                {
                    var col = s_fuzeVesselHits[i];
                    if (!col) continue;
                    if (!col.TryGetComponent(out ImpactCollider impactCollider)) continue;
                    if (impactCollider.Impactor is not VesselImpactor vesselImpactor) continue;

                    var status = vesselImpactor.Vessel?.VesselStatus;
                    if (status != null && !DisallowImpactOnVessel(status.Domain)) return true;
                }
            }

            // A living CREATURE, reached through its heart - the same surface the Squirrel
            // jousts, and the only part of a creature that is on the Crystals layer.
            int heartMask = ResolveLayerMaskOnce(ref s_fuzeHeartMask, "Crystals");
            if (heartMask > 0)
            {
                int found = OverlapGrowing(position, radius, heartMask, ref s_fuzeHeartHits);
                for (int i = 0; i < found; i++)
                {
                    var col = s_fuzeHeartHits[i];
                    if (!col) continue;
                    if (col.TryGetComponent(out Crystal crystal) && TripsOnLifeform(crystal)) return true;
                }
            }

            return false;
        }

        /// <summary>
        /// True for a LIVING fauna's heart of a domain this round is willing to detonate on.
        ///
        /// <para>Flora are excluded deliberately: a seeded cell stands a thousand plant hearts
        /// and a rocket that armed on scenery could not cross a forest.</para>
        ///
        /// <para><b>Liveness is asked explicitly</b>, because <c>IsEmbedded</c> does not answer
        /// it: a creature with a progressive wither re-homes its heart onto the cell at the TOP
        /// of its death and leaves it embedded for the whole animation, so a corpse's heart
        /// looks exactly like a living one for seconds (Docs/ECOSYSTEM.md §26). Without this a
        /// Sparrow that guns a shark and then fires through the same volume has the rocket armed
        /// and spent by the corpse it just made.</para>
        /// </summary>
        bool TripsOnLifeform(Crystal crystal)
        {
            if (!crystal || !crystal.IsEmbedded) return false;

            var lifeform = crystal.EmbeddedIn;
            if (lifeform is not Fauna fauna) return false;
            if (fauna.IsDying) return false;

            return fauna.Domain != OwnDomain;
        }

        #endregion

        #region Tail

        // The tail's authored mount on this prefab, captured once. Everything else about it is
        // per FLIGHT: a pooled round changes pilots, domains and MASS levels between shots.
        Transform _tailParent;
        Vector3 _tailRestPosition;
        Quaternion _tailRestRotation;
        GradientAlphaKey[] _tailAlphaKeys;
        bool _tailDetached;
        CancellationTokenSource _tailFadeCts;

        /// <summary>
        /// Captures what the prefab authored, before any flight has moved or repainted it.
        ///
        /// The ALPHA keys in particular: <see cref="TailGradient"/> rebuilds only the colour
        /// keys, so the ribbon's authored fade-out has to be read once here — read it after a
        /// repaint and every subsequent domain change re-applies the keys of the previous one.
        /// </summary>
        void CaptureTailRest()
        {
            if (!tail) return;

            var tailTransform = tail.transform;
            _tailParent = tailTransform.parent;
            _tailRestPosition = tailTransform.localPosition;
            _tailRestRotation = tailTransform.localRotation;
            _tailAlphaKeys = tail.colorGradient.alphaKeys;
        }

        /// <summary>
        /// Puts the tail back on this round and wipes the last flight's ribbon.
        ///
        /// <b><see cref="TrailRenderer.Clear"/> is the load-bearing line.</b> A TrailRenderer
        /// records world-space points and a pooled round is reissued somewhere else entirely,
        /// so without it the first frame of every reissue draws one straight ribbon from
        /// wherever the previous missile detonated to this one's launch bay — the classic
        /// pooled-trail streak across the arena.
        ///
        /// It also cancels a fade still in progress (<see cref="ReleaseTailToFade"/>): a
        /// 20-deep pool cycles faster than a 4-second ribbon, so a round can absolutely be
        /// fired again while its last tail is still fading, and the live round outranks it.
        /// </summary>
        void ReclaimTail()
        {
            if (!tail) return;

            _tailFadeCts?.Cancel();
            _tailFadeCts?.Dispose();
            _tailFadeCts = null;

            if (_tailDetached)
            {
                var tailTransform = tail.transform;
                tailTransform.SetParent(_tailParent, false);
                tailTransform.localPosition = _tailRestPosition;
                tailTransform.localRotation = _tailRestRotation;
                _tailDetached = false;
            }

            tail.Clear();
            tail.emitting = true;
        }

        /// <summary>
        /// Paints the tail in the FIRING PILOT'S domain, from the same trail pair a vessel's
        /// own tail and its prism trail read — so a missile crossing a cell says whose it is
        /// exactly the way everything else that pilot puts in the world does.
        ///
        /// Per flight, never snapshotted, for the same reason
        /// <see cref="ApplySpikeAppearance"/> is: domains re-pick at runtime, and a pooled
        /// round recycled out of a Ruby pilot's hands would otherwise stay Ruby in a Jade
        /// pilot's.
        /// </summary>
        void PaintTail()
        {
            if (!tail || _themeManagerData == null || _themeManagerData.ColorSet == null) return;
            if (!_themeManagerData.ColorSet.TryGetColorSetByDomain(OwnDomain, out var colorSet)) return;

            TailGradient.Apply(tail, colorSet.TrailHighlightColor, colorSet.TrailCoreColor, _tailAlphaKeys);
        }

        /// <summary>
        /// Hangs the tail off the BACK of the round's body and sizes its ribbon to that body,
        /// at the given growth.
        ///
        /// Both come out of the measurement <see cref="CaptureModelHitSphere"/> already took
        /// for the hit sphere, so nothing here is authored per MASS level and nothing hardcodes
        /// the missile:
        ///
        /// <list type="bullet">
        /// <item><b>Where</b> — the model's rear face in root-local space. The model scales
        /// about the root origin, so the rear is linear in growth exactly as the sphere's
        /// centre is, and the emitter stays pinned to the exhaust end while the round swells
        /// from 1.7 u to 33 u.</item>
        /// <item><b>How wide</b> — a fraction of the body's own diameter. A TrailRenderer's
        /// width is WORLD-space and ignores transform scale (the reason
        /// <see cref="VesselFXWidth"/> exists at all), so a round that grows 14x-38x with MASS
        /// would otherwise fly a constant thread. Multiplied out to world by the largest lossy
        /// component, matching <see cref="CacheSweepRadius"/>'s convention.</item>
        /// </list>
        ///
        /// A round with no measured body keeps whatever width and mount the prefab authored —
        /// there is nothing to derive from, and inventing a number would be worse than the
        /// authored one.
        /// </summary>
        void PlaceAndSizeTail(float growth)
        {
            if (!tail || !_fitsColliderToModel) return;

            Vector3 lossy = transform.lossyScale;
            float toWorld = Mathf.Max(Mathf.Abs(lossy.x), Mathf.Max(Mathf.Abs(lossy.y), Mathf.Abs(lossy.z)));

            tail.transform.localPosition = TailMount(_modelHitCentre, _modelHitExtents, growth);
            tail.widthMultiplier = TailWidth(_modelHitExtents, growth, toWorld, tailWidthPerBodyDiameter);
        }

        /// <summary>
        /// Where a tail hangs off a round: the model's REAR face, root-local. The exact mirror
        /// of <see cref="ModelHitCentre"/>'s nose, and linear in growth for the same reason —
        /// the model scales about the root origin.
        /// </summary>
        public static Vector3 TailMount(Vector3 centre, Vector3 halfExtents, float growth)
            => new Vector3(centre.x, centre.y, centre.z - halfExtents.z) * growth;

        /// <summary>
        /// A tail's WORLD ribbon width: a fraction of the round's own body diameter, where the
        /// body's radius is the same measurement the hit sphere is fitted to.
        ///
        /// <paramref name="toWorld"/> is the round's largest lossy-scale component, matching
        /// <see cref="CacheSweepRadius"/>'s convention, because a TrailRenderer's width is a
        /// world-space quantity that transform scale does not reach.
        /// </summary>
        public static float TailWidth(Vector3 halfExtents, float growth, float toWorld,
                                      float widthPerBodyDiameter)
            => widthPerBodyDiameter * 2f * ModelHitRadius(halfExtents, growth) * toWorld;

        /// <summary>
        /// Cuts the tail loose at the end of a flight so its ribbon fades out where it was laid
        /// instead of vanishing with the round.
        ///
        /// <b>This is continuity of existence, not polish.</b> The round is about to be
        /// deactivated into the pool — 0.025 s after it detonates — and a tail is authored to
        /// outlive four seconds of travel, so at 120 u/s several hundred units of ribbon would
        /// blink out in one frame. The blast covers the head of it; the rest of it is nowhere
        /// near the explosion.
        ///
        /// Detached in WORLD space, still emitting nothing: a TrailRenderer's points age out on
        /// their own, so "fade" needs no animation — only for the ribbon to stop being a child
        /// of something that is about to be switched off. It comes home either when the fade
        /// runs out or when the round is fired again, whichever is first
        /// (<see cref="ReclaimTail"/>).
        /// </summary>
        void ReleaseTailToFade()
        {
            if (!tail || _tailDetached || tail.positionCount == 0) return;

            tail.transform.SetParent(null, true);
            tail.emitting = false;
            _tailDetached = true;

            _tailFadeCts = CancellationTokenSource.CreateLinkedTokenSource(
                this.GetCancellationTokenOnDestroy());
            FadeTailAsync(tail.time, _tailFadeCts.Token).Forget();
        }

        async UniTaskVoid FadeTailAsync(float seconds, CancellationToken token)
        {
            try
            {
                await UniTask.Delay(TimeSpan.FromSeconds(seconds),
                                    DelayType.DeltaTime, PlayerLoopTiming.Update, token);
                ReclaimTail();
            }
            catch (OperationCanceledException) { }
            catch (Exception ex)
            {
                CSDebug.LogError($"[Projectile] Tail fade error: {ex}");
            }
        }

        /// <summary>
        /// A round destroyed mid-fade (pool overflow, scene teardown) would leave its detached
        /// tail behind with nothing owning it. It is invisible by then and scene-scoped, but an
        /// orphan is still an orphan.
        /// </summary>
        void OnDestroy()
        {
            _tailFadeCts?.Cancel();
            _tailFadeCts?.Dispose();
            _tailFadeCts = null;

            if (_tailDetached && tail) Destroy(tail.gameObject);
        }

        #endregion

        /// <summary>
        /// The projectile's hit radius in world units, cached per launch (the Sparrow's
        /// carried turret collider is re-scaled per shot, so it cannot be cached earlier).
        /// A SphereCollider takes the LARGEST lossy-scale component — the same rule that once
        /// turned a 0.3 radius on a ×20-stretched tracer into a 6.0 world radius.
        /// </summary>
        void CacheSweepRadius() => _sweepRadius = MeasureHitRadius();

        #region Batched broad phase (ProjectileSweepBatch)

        /// <summary>This round's place in <see cref="ProjectileSweepBatch"/>; -1 when not in it.</summary>
        internal int SweepBatchSlot = -1;

        // This frame's batched answer, valid only for the step it was taken for (see BatchClear).
        int _batchFrame = -1;
        int _batchStamp;
        Vector3 _batchFrom;
        Vector3 _batchVelocity;
        float _batchVesselRadius;
        float _batchPrismRadius;
        bool _batchVesselsClear;
        bool _batchPrismsClear;

        /// <summary>The most this flight's sweep radius can reach: in-flight growth moves it between the launch
        /// radius and launch x growth factor (<see cref="RoundGrowthRamp"/>), never past either end.</summary>
        internal float MaxSweepRadius =>
            Mathf.Max(_sweepRadius, _launchSweepRadius * Mathf.Max(1f, _flightGrowthFactor));

        /// <summary>
        /// The capsule this frame's step can at most cover: from here to <c>here + Velocity * dt</c> (the real step is
        /// that times the flight's cosine factor, in (0, 1]), at the largest radius the sweeps can use. The prism
        /// radius carries <see cref="SweepCandidateExtent"/>, as <see cref="SweepPrismsAlong"/> asks the index with it.
        /// </summary>
        internal void SweepEnvelope(float dt, out Vector3 from, out Vector3 to, out float vesselRadius, out float prismRadius)
        {
            from = transform.position;
            to = from + Velocity * dt;
            vesselRadius = MaxSweepRadius + BatchRadiusSlack;
            prismRadius = vesselRadius + SweepCandidateExtent;
            _batchFrom = from;
            _batchVelocity = Velocity;
            _batchVesselRadius = vesselRadius;
            _batchPrismRadius = prismRadius;
        }

        // Float slack so the batched capsule strictly contains the real one (bucket edges, rounding).
        const float BatchRadiusSlack = 0.01f;

        internal void StampSweepBatch(int frame, int indexStamp, bool vesselsClear, bool prismsClear)
        {
            _batchFrame = frame;
            _batchStamp = indexStamp;
            _batchVesselsClear = vesselsClear;
            _batchPrismsClear = prismsClear;
        }

        /// <summary>
        /// True only when this frame's batch said the step from <paramref name="from"/> touches nothing of that kind
        /// AND the step is still the one it was asked about: same frame, same start, same velocity, a radius it
        /// covered, and (prisms) no index write since. Anything else answers false and the caller queries as before.
        /// </summary>
        bool BatchClear(Vector3 from, bool prisms)
        {
            if (_batchFrame != Time.frameCount) return false;
            if (from != _batchFrom || Velocity != _batchVelocity) return false;
            if (!prisms) return _batchVesselsClear && _sweepRadius <= _batchVesselRadius;
            if (!_batchPrismsClear || _sweepRadius + SweepCandidateExtent > _batchPrismRadius) return false;
            var index = PrismSpatialIndex.Instance;
            return index && index.WriteStamp == _batchStamp;
        }

        #endregion

        float MeasureHitRadius()
        {
            if (_rootCollider is SphereCollider sphere)
            {
                Vector3 s = _rootCollider.transform.lossyScale;
                return sphere.radius *
                    Mathf.Max(Mathf.Abs(s.x), Mathf.Max(Mathf.Abs(s.y), Mathf.Abs(s.z)));
            }

            // Non-sphere colliders: the smallest half-extent is the conservative read (a long
            // dart's AABB diagonal would massively overstate its cross-section). Swept
            // detection is opt-in and every current user is a sphere.
            return _rootCollider
                ? Mathf.Min(_rootCollider.bounds.extents.x,
                    Mathf.Min(_rootCollider.bounds.extents.y, _rootCollider.bounds.extents.z))
                : 0.5f;
        }

        // The hit radius a NON-swept round tests VIRTUAL index entries with (its trigger reaches prisms with a
        // GameObject; a virtual entry has no collider, so it is swept for explicitly - Docs/SWARM_FAUNA.md §19).
        // Measured at launch.
        float _memberSweepRadius = 0.5f;

        /// <summary>
        /// Tests the segment this projectile crossed THIS FRAME for prism contact and
        /// dispatches the hits **nearest-first**, which is what makes the sub-SPACE-5
        /// "destroyed on its first prism impact" rule mean the first prism along the path
        /// rather than an arbitrary one.
        ///
        /// The projectile is moved to each contact point before its impact is dispatched, so
        /// an effect reading the shot's position — and the Turret Stance's anchor, which puts
        /// its prism "wherever the bullet would be destroyed" — sees where the shot actually
        /// met the prism, not where the frame's step happened to end.
        /// </summary>
        void SweepPrismsAlong(Vector3 from, Vector3 to, bool virtualOnly = false)
        {
            if (!projectileImpactor) return;

            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable) return;

            int depth = s_sweepDepth++;
            try
            {
            var (s_sweepCandidates, s_sweepHits) = RentSweepBuffers(depth);
            var virtuals = s_virtualPool[depth];
            float radius = virtualOnly ? _memberSweepRadius : _sweepRadius;

            s_sweepCandidates.Clear();
            if (!virtualOnly && !BatchClear(from, prisms: true))
                index.QuerySegment(from, to, _sweepRadius + SweepCandidateExtent, s_sweepCandidates);

            // VIRTUAL entries (Docs/SWARM_FAUNA.md §19) - QuerySegment returns only prisms with a GameObject - on the
            // same segment with the same allowance, refined below by the same bounding-sphere contact a prism gets.
            virtuals.Clear();
            if (index.VirtualCount > 0)
                index.QuerySegmentVirtualIds(from, to, radius + SweepCandidateExtent, virtuals);

            if (s_sweepCandidates.Count == 0 && virtuals.Count == 0)
                return;

            Vector3 ab = to - from;
            float abLenSq = ab.sqrMagnitude;

            s_sweepHits.Clear();
            for (int i = 0; i < virtuals.Count; i++)
            {
                if (!index.TryGetVirtualEntry(virtuals[i], out var point, out _, out float bodyRadius)) continue;
                float t = abLenSq > 1e-8f ? Mathf.Clamp01(Vector3.Dot(point - from, ab) / abLenSq) : 0f;
                float contact = radius + bodyRadius;
                if ((point - (from + ab * t)).sqrMagnitude > contact * contact) continue;
                s_sweepHits.Add(new SweepHit(t, virtuals[i]));
            }
            for (int i = 0; i < s_sweepCandidates.Count; i++)
            {
                var prism = s_sweepCandidates[i];
                if (!prism || prism.destroyed) continue;
                if (!prism.TryGetComponent(out PrismImpactor prismImpactor)) continue;

                Vector3 centre = prism.transform.position;
                float t = abLenSq > 1e-8f
                    ? Mathf.Clamp01(Vector3.Dot(centre - from, ab) / abLenSq)
                    : 0f;

                // Bounding-SPHERE contact rather than an exact capsule-vs-OBB test: it is a
                // few instructions instead of a narrowphase, and its error is a slightly
                // generous corner hit — the right direction to err for a saturation weapon,
                // and still far tighter than the oversized collider this replaces.
                float contact = _sweepRadius + 0.5f * prism.transform.lossyScale.magnitude;
                if ((centre - (from + ab * t)).sqrMagnitude > contact * contact) continue;

                s_sweepHits.Add(new SweepHit(t, prismImpactor));
            }

            if (s_sweepHits.Count == 0) return;
            if (s_sweepHits.Count > 1) s_sweepHits.Sort(s_nearestFirst);

            for (int i = 0; i < s_sweepHits.Count; i++)
            {
                var hit = s_sweepHits[i];
                ImpactorBase impactor = hit.Impactor;
                if (!impactor && hit.VirtualId >= 0)
                {
                    // the entry becomes a real prism at its turn (its owner materialises it; the index suspends the
                    // entry), which this round's own prism effects then act on exactly as on any prism. A round's
                    // handful of virtual hits is never deferred.
                    var real = index.ResolvePrism(hit.VirtualId, materialise: true);
                    if (real && !real.destroyed && real.TryGetComponent(out PrismImpactor bodyImpactor)) impactor = bodyImpactor;
                }
                if (!impactor) continue;

                transform.position = from + ab * hit.T;
                projectileImpactor.AcceptImpacteeFromSweep(impactor);

                // A stopping impact ran the whole end-of-flight path from inside that call;
                // the shot rests here. So does one that EMBEDDED in this prism.
                if (FlightHalted) return;
            }

            // Pierced everything it met — finish the frame's step.
            transform.position = to;
            }
            finally { s_sweepDepth--; }
        }

        // Bounded scratch for the vessel sweep. A hull is several colliders and an arena holds
        // at most a handful of vessels, so 32 is generous; grown on saturation by the same rule
        // the fuze uses - see OverlapCapsuleGrowing.
        //
        // DEPTH-RENTED like the prism buffers, even though no vessel effect fires another
        // projectile mid-sweep today. That is true only because ProjectileChainFire is authored
        // as a projectile-PRISM effect, so the ship arm cannot reach it - an absence guarded by
        // which container someone dropped an asset into, not by anything in this file. The prism
        // sweep asserted the same non-reentrancy in a comment and the Urchin disproved it; the
        // rent costs six lines and removes the class rather than the instance.
        static readonly List<Collider[]> s_vesselHitPool = new();
        static readonly List<List<SweepHit>> s_vesselOrderedPool = new();
        static int s_vesselSweepDepth;

        static List<SweepHit> RentVesselBuffers(int depth)
        {
            while (s_vesselHitPool.Count <= depth)
            {
                s_vesselHitPool.Add(new Collider[32]);
                s_vesselOrderedPool.Add(new List<SweepHit>(8));
            }
            return s_vesselOrderedPool[depth];
        }

        // Ships, resolved once through the fuze's own cache: both readers want the same layer,
        // and a second copy is a second thing to keep in step.
        static int s_sweepVesselMask;

        /// <summary>
        /// The capsule twin of <see cref="OverlapGrowing"/> — a saturated query is a
        /// POSSIBLY-TRUNCATED query, and truncating here would silently drop the nearest hull.
        /// </summary>
        static int OverlapCapsuleGrowing(Vector3 a, Vector3 b, float radius, int mask,
                                         ref Collider[] buffer)
        {
            while (true)
            {
                int found = Physics.OverlapCapsuleNonAlloc(a, b, radius, buffer, mask,
                                                           QueryTriggerInteraction.Collide);
                if (found < buffer.Length || buffer.Length >= FuzeBufferCap) return found;
                buffer = new Collider[buffer.Length * 2];
            }
        }

        /// <summary>
        /// Test the segment this projectile crossed for VESSEL contact — the exact analogue of
        /// <see cref="SweepPrismsAlong"/>, against the other target population.
        ///
        /// <para>A capsule OVERLAP rather than a sphere CAST, deliberately: a cast ignores
        /// colliders it starts already inside, which is precisely the case a round that is
        /// mid-hull at the frame boundary presents. The overlap also needs no separate
        /// start-point test.</para>
        ///
        /// <para>Contacts are ordered nearest-first along the segment and the projectile is
        /// moved to each before dispatch, so an effect reading the shot's position sees where
        /// it met the hull rather than where the step happened to end — same contract the prism
        /// sweep holds.</para>
        ///
        /// <para>One hull is MANY colliders, so contacts are deduplicated per impactor here.
        /// The combat-hit latch would collapse the duplicates for scoring anyway, but every
        /// other effect in the container (spin, debuff, detonation) would still have run once
        /// per collider.</para>
        /// </summary>
        void SweepVesselsAlong(Vector3 from, Vector3 to)
        {
            if (!projectileImpactor) return;

            int vesselMask = ResolveLayerMaskOnce(ref s_sweepVesselMask, "Ships");
            if (vesselMask <= 0) return;

            // The batched broad phase found no Ships collider anywhere along this frame's step envelope.
            if (BatchClear(from, prisms: false)) return;

            int depth = s_vesselSweepDepth++;
            try
            {
                var ordered = RentVesselBuffers(depth);
                var buffer = s_vesselHitPool[depth];

                int found = OverlapCapsuleGrowing(from, to, _sweepRadius, vesselMask, ref buffer);
                s_vesselHitPool[depth] = buffer;   // OverlapCapsuleGrowing may have replaced it
                if (found == 0) return;

                Vector3 ab = to - from;
                float abLenSq = ab.sqrMagnitude;

                ordered.Clear();
                for (int i = 0; i < found; i++)
                {
                    var col = buffer[i];
                    if (!col) continue;
                    if (!col.TryGetComponent(out ImpactCollider impactCollider)) continue;
                    if (impactCollider.Impactor is not VesselImpactor vesselImpactor) continue;

                    // One entry per HULL, not per collider.
                    bool already = false;
                    for (int j = 0; j < ordered.Count && !already; j++)
                        already = ReferenceEquals(ordered[j].Impactor, vesselImpactor);
                    if (already) continue;

                    Vector3 centre = col.bounds.center;
                    float t = abLenSq > 1e-8f
                        ? Mathf.Clamp01(Vector3.Dot(centre - from, ab) / abLenSq)
                        : 0f;

                    ordered.Add(new SweepHit(t, vesselImpactor));
                }

                if (ordered.Count == 0) return;
                if (ordered.Count > 1) ordered.Sort(s_nearestFirst);

                for (int i = 0; i < ordered.Count; i++)
                {
                    var hit = ordered[i];
                    if (!hit.Impactor) continue;

                    transform.position = from + ab * hit.T;
                    projectileImpactor.AcceptImpacteeFromSweep(hit.Impactor);

                    // A vessel impact can end the flight (the skyburst detonates on its direct
                    // hit); the shot rests where it landed.
                    if (FlightHalted) return;
                }

                transform.position = to;
            }
            finally { s_vesselSweepDepth--; }
        }

        #endregion

        void Stop()
        {
            if (_moveCts == null) return;

            _moveCts.Cancel();
            _moveCts.Dispose();
            _moveCts = null;
        }

        /// <summary>
        /// Halts the projectile in place while keeping it alive, rendered, and detonatable
        /// (the cancelled move loop skips FlightEnded / end effects / pool return).
        /// Velocity is zeroed so a later FaceExitVelocity detonation cannot read stale motion.
        /// Latched until the next <see cref="Initialize"/>, so a freeze issued from inside this
        /// frame's sweep (a <see cref="VesselStruck"/> handler) halts the rest of that sweep too.
        /// </summary>
        public void Freeze()
        {
            _frozen = true;
            Stop();
            Velocity = Vector3.zero;
        }

        bool _frozen;
    }
}
