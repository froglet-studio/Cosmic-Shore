using CosmicShore.Data;
using CosmicShore.Gameplay;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Every number of the Stoat's NECK LATCH, its Charge ability (<c>R_VesselActions/STOAT_LATCH.md</c>; plans:
    /// <c>Docs/Stoat/LATCH_HUNT_PLAN.md</c>, <c>CHARGE_L5_PLAN.md</c>, decided by Yash 2026-12-10). Left trigger: the Stoat
    /// lunges at the prey nearest the middle of the screen and bites it. A creature dies into the Stoat's mouth and
    /// leaves its heart; a rival loses <see cref="PetalsPerElement"/> petals of every element (a scored hit, never a
    /// kill: PvP is petals only). <b>Charge 5, Big Game</b>: small creatures are passed over and the latch bites giants
    /// (<see cref="IGiantBody"/>).
    ///
    /// <para>Charge has one dial here: the latch's range (<see cref="Reach"/>, read at the REPLICATED level so the
    /// machine that checks a bite agrees with the one that aimed it). The bite does not scale with Charge.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "StoatLatchConfig", menuName = "ScriptableObjects/Vessel Actions/Stoat Latch Config")]
    public sealed class StoatLatchConfigSO : ScriptableObject
    {
        [Header("The aim: nearest the reticle's line (the middle of the screen with the right stick at rest)")]
        [Tooltip("Half-angle of the aim cone a prey must be inside to be locked, degrees. The cone is round the middle of " +
                 "the screen, turned toward the black hole reticle (latchReticleShare).")]
        [SerializeField, Range(1f, 45f)] float latchConeDegrees = 12f;

        [Tooltip("How much the angle off the aim outweighs the distance when two prey are in the cone: the score is " +
                 "(1 - cos angle) x this + distance, lowest wins (the Jewel Wasp's score).")]
        [SerializeField, Min(0f)] float latchAngleWeight = 4000f;

        [Tooltip("How far the Stoat can latch at rest, world units, measured from the hull.")]
        [SerializeField, Min(1f)] float latchRange = 300f;

        [Tooltip("How far the aim cone follows the black hole reticle (Garrett via Yash, 2026-12-19: one reticle aims " +
                 "the hole and the bite). The cone turns from the middle of the screen toward the line from the camera " +
                 "through the reticle, by how far the right stick is pushed times this: 1 = through the reticle at full " +
                 "tilt; 0 = the middle of the screen only. With the right stick at rest the reticle is on the " +
                 "nose and the cone is the middle of the screen at any value. The person flying only; an AI aims with its nose.")]
        [SerializeField, Range(0f, 1f)] float latchReticleShare = 1f;

        [Tooltip("CHARGE's one dial: a multiplier on the latch's range - x1 at rest, x2 at level 10, never below x1. Read at " +
                 "the REPLICATED level.")]
        [SerializeField] ElementalFloat reach = ElementalFloat.Multiplier(1f, 2f, Element.Charge, 1f);

        [Header("The lunge")]
        [Tooltip("The lunge's speed, u/s (the Jewel Wasp's sting). 300 u takes about 0.21 s.")]
        [SerializeField, Min(1f)] float jumpSpeed = 1400f;

        [Tooltip("Seconds after which a lunge that has not arrived gives up (its prey fled or died). The Stoat flies on " +
                 "along the lunge's line and the latch cools as if it had bitten.")]
        [SerializeField, Range(0.05f, 3f)] float jumpMaxSeconds = 0.5f;

        [Tooltip("How near the prey's heart (a rival's hull, a giant's body) the lunge must come to bite, world units.")]
        [SerializeField, Min(0.1f)] float biteDistance = 8f;

        [Tooltip("Seconds from the bite (or the give-up) until LT will jump again.")]
        [SerializeField, Min(0f)] float latchCooldown = 1.2f;

        [Header("A rival: a scored petal hit (PvP is petals only)")]
        [Tooltip("Whole petals taken from EVERY element a rival holds, shed round it as crystals.")]
        [SerializeField, Range(0, 10)] int petalsPerElement = 1;

        [Tooltip("How fast a taken petal is thrown off the rival, u/s (it settles as a crystal round them).")]
        [SerializeField, Range(0f, 60f)] float shedSpeed = 8f;

        [Tooltip("The shared window between two latch hits on the same rival, seconds (the combat-hit dedupe).")]
        [SerializeField, Range(0f, 5f)] float hitCooldownSeconds = 0.5f;

        [Tooltip("Drag Event_CombatHitStats.asset - the channel StatsManager scores combat hits on. Fail-loud.")]
        [SerializeField] ScriptableEventCombatHitStats onCombatHitLanded;

        [Header("Charge 5 - Big Game")]
        [Tooltip("CHARGE level 5 - Big Game: the latch hunts giants (a swarm's body, the leviathan, a worm colony). Gated on " +
                 "the replicated unlock bit.")]
        [SerializeField] bool bigGameOnChargeUpgrade = true;

        [Tooltip("At Charge 5 small creatures are passed over (not ringed, not latched). Off = level 5 hunts both.")]
        [SerializeField] bool spareSmallFaunaOnBigGame = true;

        [Tooltip("The share of a giant's live members one latch kills: 0.125 = about 8 latches fell any giant.")]
        [SerializeField, Range(0f, 1f)] float giantBiteShare = 0.125f;

        [Tooltip("The fewest members a latch kills, so a nearly felled giant can still be finished.")]
        [SerializeField, Range(1, GiantBite.MaxBite)] int giantBiteMin = 1;

        [Tooltip("The most members one latch kills. Each is a forced proxy and its own heart.")]
        [SerializeField, Range(1, GiantBite.MaxBite)] int giantBiteMax = 24;

        [Tooltip("The most SEGMENTS a latch takes from a worm colony (segments are big: two splits a latch at most).")]
        [SerializeField, Range(1, GiantBite.MaxBite)] int wormBiteMax = 2;

        [Header("The bite across the network")]
        [Tooltip("The machine that simulates the prey accepts a bite only when it sees the Stoat within this distance of the " +
                 "bite point, world units (the lunge's last stretch plus latency).")]
        [SerializeField, Min(1f)] float biteTolerance = 160f;

        [Tooltip("That machine bites the prey of the right kind nearest the bite point, within this distance, world units.")]
        [SerializeField, Min(1f)] float biteSnap = 40f;

        [Header("The lock ring (world space, the pilot flying this Stoat only)")]
        [Tooltip("The material the ring is drawn with (StoatLatchRing.shader: vertex colour, lit, faceted). Its colour is " +
                 "the worn colour set's: the pilot's domain signal for a creature, the danger signal for a rival.")]
        [SerializeField] Material ringMaterial;

        [Tooltip("The ring's radius as a multiple of the prey's body radius.")]
        [SerializeField, Range(0.5f, 6f)] float ringBodyScale = 1.6f;

        [Tooltip("The smallest ring, world units (a tadpole's heart is small; the ring must read at 300 u).")]
        [SerializeField, Min(0.5f)] float ringMinRadius = 7f;

        [Tooltip("The ring's radius on a rival's hull and on a giant's body, world units.")]
        [SerializeField, Min(0.5f)] float ringHullRadius = 12f;

        [Tooltip("The ring's radius at the cone's edge as a multiple of its radius dead centre: it tightens as the prey " +
                 "nears the middle of the screen.")]
        [SerializeField, Range(1f, 4f)] float ringLooseScale = 1.7f;

        [Tooltip("The ring's tube thickness as a share of its radius (a tube, never a flat line).")]
        [SerializeField, Range(0.01f, 0.3f)] float ringTube = 0.06f;

        [Tooltip("Dashes the ring breaks into while the latch cools.")]
        [SerializeField, Range(2, 24)] int ringDashes = 8;

        [Tooltip("The ring's opacity.")]
        [SerializeField, Range(0f, 1f)] float ringAlpha = 0.85f;

        [Tooltip("Degrees a second the ring turns about the line of sight.")]
        [SerializeField, Range(0f, 360f)] float ringSpinDegrees = 40f;

        [Header("The autopilot (belief only: it presses the same LT)")]
        [Tooltip("Seconds a prey must stay in the autopilot's cone before it presses (how soon it notices).")]
        [SerializeField, Min(0f)] float aiNoticeSeconds = 0.5f;

        [Tooltip("Half-angle off its NOSE inside which the autopilot accepts a prey and presses, degrees (its aim is its nose).")]
        [SerializeField, Range(1f, 45f)] float aiAcceptConeDegrees = 9f;

        [Tooltip("The least seconds between two autopilot latches, on top of the cooldown.")]
        [SerializeField, Min(0f)] float aiLatchIntervalSeconds = 2.5f;

        [Header("Audio (FMOD) - slots shipped EMPTY, wire in the inspector")]
        [Tooltip("Played for the pilot when the ring takes a new prey. Empty = silent.")]
        [SerializeField] EventReference ringEvent;

        [Tooltip("Played at the Stoat when the lunge starts. Empty = silent.")]
        [SerializeField] EventReference lungeEvent;

        [Tooltip("Played at the prey when the bite lands. Empty = silent.")]
        [SerializeField] EventReference biteEvent;

        [Tooltip("Played at the Stoat when a lunge gives up. Empty = silent.")]
        [SerializeField] EventReference missEvent;

        public float CosCone => Mathf.Cos(latchConeDegrees * Mathf.Deg2Rad);
        public float AngleWeight => Mathf.Max(0f, latchAngleWeight);
        public float BaseRange => Mathf.Max(1f, latchRange);
        public float ReticleShare => Mathf.Clamp01(latchReticleShare);
        public ElementalFloat Reach => reach;
        public float JumpSpeed => Mathf.Max(1f, jumpSpeed);
        public float JumpMaxSeconds => Mathf.Max(0.05f, jumpMaxSeconds);
        public float BiteDistance => Mathf.Max(0.1f, biteDistance);
        public float Cooldown => Mathf.Max(0f, latchCooldown);
        public int PetalsPerElement => Mathf.Max(0, petalsPerElement);
        public float ShedSpeed => Mathf.Max(0f, shedSpeed);
        public float HitCooldownSeconds => Mathf.Max(0f, hitCooldownSeconds);
        public ScriptableEventCombatHitStats OnCombatHitLanded => onCombatHitLanded;
        public bool SpareSmallFaunaOnBigGame => spareSmallFaunaOnBigGame;
        public float BiteTolerance => Mathf.Max(1f, biteTolerance);
        public float BiteSnap => Mathf.Max(1f, biteSnap);
        public Material RingMaterial => ringMaterial;
        public float RingBodyScale => ringBodyScale;
        public float RingMinRadius => Mathf.Max(0.5f, ringMinRadius);
        public float RingHullRadius => Mathf.Max(0.5f, ringHullRadius);
        public float RingLooseScale => Mathf.Max(1f, ringLooseScale);
        public float RingTube => Mathf.Clamp(ringTube, 0.01f, 0.3f);
        public int RingDashes => Mathf.Clamp(ringDashes, 2, 24);
        public float RingAlpha => Mathf.Clamp01(ringAlpha);
        public float RingSpinDegrees => ringSpinDegrees;
        public float AiNoticeSeconds => Mathf.Max(0f, aiNoticeSeconds);
        public float AiCosAccept => Mathf.Cos(aiAcceptConeDegrees * Mathf.Deg2Rad);
        public float AiLatchIntervalSeconds => Mathf.Max(0f, aiLatchIntervalSeconds);
        public EventReference RingEvent => ringEvent;
        public EventReference LungeEvent => lungeEvent;
        public EventReference BiteEvent => biteEvent;
        public EventReference MissEvent => missEvent;

        /// <summary>The latch's range for <paramref name="status"/>'s Stoat (Charge at the replicated level).</summary>
        public float Range(IVesselStatus status) => StoatLatchMath.Range(BaseRange, reach.EvaluateReplicated(status));

        /// <summary>Whether Charge-5 Big Game is live for <paramref name="status"/> (the replicated unlock bit).</summary>
        public bool BigGame(IVesselStatus status)
        {
            if (!bigGameOnChargeUpgrade) return false;
            var abilities = status?.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(Element.Charge);
        }

        /// <summary>Members one latch takes from <paramref name="giant"/> (a worm: segments, at most <c>wormBiteMax</c>).</summary>
        public int BiteCount(IGiantBody giant)
        {
            if (giant == null) return 0;
            int max = giant.MembersAreSegments ? Mathf.Min(wormBiteMax, giantBiteMax) : giantBiteMax;
            return GiantBite.Count(giant.LiveMembers, giantBiteShare, giantBiteMin, max);
        }
    }
}
