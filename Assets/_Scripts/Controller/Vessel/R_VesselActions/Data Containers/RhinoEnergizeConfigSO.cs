using CosmicShore.Data;
using CosmicShore.Gameplay;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Rhino's CHARGE since the 2026-12-14 rework (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c> section 4):
    /// <b>Energize Prisms</b>. Every prism the plough moves is energized and bursts where it stops, a spherical wave
    /// that knocks petals off rival vessels (<see cref="RhinoEnergizeExecutor"/>). Charge scales the wave's radius.
    /// With Charge's level-5 <b>Recharge</b> a wave also breaks the plain and shielded prisms it touches, and each
    /// broken prism sends out its own wave one generation later.
    /// </summary>
    [CreateAssetMenu(fileName = "RhinoEnergizeConfig", menuName = "ScriptableObjects/Vessel Actions/Rhino Energize Config")]
    public sealed class RhinoEnergizeConfigSO : ScriptableObject
    {
        [Header("Wave (Charge)")]
        [Tooltip("CHARGE: the wave's full radius, world units. 12 at rest (about one hull length: it punishes a rival riding " +
                 "the furrow), 40 at Charge 10 (a lane), floored at 6 in the deficit band. Read at the replicated level.")]
        [SerializeField] ElementalFloat radius = ElementalFloat.Multiplier(12f, 40f, Element.Charge, 6f);

        [Tooltip("Seconds the wave's front takes to reach its full radius, so it reads as a ring, not a flash.")]
        [SerializeField, Range(0.02f, 2f)] float expandSeconds = 0.15f;

        [Tooltip("Seconds between a plough landing a prism and that prism bursting. 0 = the plough's own slide time.")]
        [SerializeField, Range(0f, 2f)] float burstDelaySeconds;

        [Header("Petals")]
        [Tooltip("Least seconds between two waves of this Rhino scoring on the same rival: a chain is not a shredder on one hull.")]
        [SerializeField, Range(0f, 5f)] float hitCooldownSeconds = 1f;

        [Tooltip("Speed the shed crystals are thrown outward from the wave's centre, world units per second.")]
        [SerializeField, Range(0f, 200f)] float shedSpeed = 30f;

        [Tooltip("Raised on the Rhino's owner for every rival a wave scores on (StatsManager scores it; a mode may pay it).")]
        [SerializeField] ScriptableEventCombatHitStats onCombatHitLanded;

        [Header("Recharge (Charge level 5)")]
        [Tooltip("The element whose level-5 upgrade turns on Recharge. None = never.")]
        [SerializeField] Element rechargeUpgradeElement = Element.Charge;

        [Tooltip("Generations a chain may run, the first wave included.")]
        [SerializeField, Range(1, 10)] int maxGenerations = 5;

        [Tooltip("Seconds each generation waits before it bursts, so a chain reads as a ripple running across the field.")]
        [SerializeField, Range(0f, 1f)] float generationDelaySeconds = 0.12f;

        [Tooltip("Most prisms one wave may break. A cap on a new effect, not fewer prisms than the design asks for.")]
        [SerializeField, Range(1, 256)] int maxBrokenPerWave = 32;

        [Tooltip("Most prisms one chain may break, over all its generations.")]
        [SerializeField, Range(1, 1024)] int maxBrokenPerChain = 160;

        [Tooltip("Speed of the impact a wave hands a prism it breaks (throws its debris outward), world units per second.")]
        [SerializeField, Range(0f, 400f)] float breakImpactSpeed = 60f;

        [Header("Look and sound")]
        [Tooltip("The drawn ring: a space-time ripple look (the Stoat's renderer), tuned short for the Rhino.")]
        [SerializeField] StoatRippleConfigSO look;

        [Tooltip("Played where a wave bursts. Empty = silent (a listed placeholder until the sound pass).")]
        [SerializeField] EventReference burstEvent;

        public float ExpandSeconds => Mathf.Max(0.02f, expandSeconds);
        public float BurstDelaySeconds => Mathf.Max(0f, burstDelaySeconds);
        public float HitCooldownSeconds => Mathf.Max(0f, hitCooldownSeconds);
        public float ShedSpeed => Mathf.Max(0f, shedSpeed);
        public ScriptableEventCombatHitStats OnCombatHitLanded => onCombatHitLanded;
        public int MaxGenerations => Mathf.Max(1, maxGenerations);
        public float GenerationDelaySeconds => Mathf.Max(0f, generationDelaySeconds);
        public int MaxBrokenPerWave => Mathf.Max(1, maxBrokenPerWave);
        public int MaxBrokenPerChain => Mathf.Max(1, maxBrokenPerChain);
        public float BreakImpactSpeed => Mathf.Max(0f, breakImpactSpeed);
        public StoatRippleConfigSO Look => look;
        public EventReference BurstEvent => burstEvent;
        public ElementalFloat Radius => radius;

        /// <summary>The wave's full radius for <paramref name="status"/> (Charge at the replicated level).</summary>
        public float RadiusFor(IVesselStatus status) => Mathf.Max(0.5f, radius.EvaluateReplicated(status));

        /// <summary>Whether Recharge is live for <paramref name="status"/> (the replicated level-5 bit).</summary>
        public bool Recharges(IVesselStatus status)
        {
            if (rechargeUpgradeElement == Element.None) return false;
            var abilities = status?.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(rechargeUpgradeElement);
        }
    }
}
