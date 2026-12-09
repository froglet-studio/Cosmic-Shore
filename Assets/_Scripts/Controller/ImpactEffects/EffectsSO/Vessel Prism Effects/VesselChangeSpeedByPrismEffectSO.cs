using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.Data;
using CosmicShore.Utility;
using System.Linq;
namespace CosmicShore.Gameplay
{
    [CreateAssetMenu(fileName = "VesselChangeSpeedByPrismEffect", menuName = "ScriptableObjects/Impact Effects/Vessel - Prism/VesselChangeSpeedByPrismEffectSO")]
    public class VesselChangeSpeedByPrismEffectSO : VesselPrismEffectSO
    {
        [Tooltip("Seconds the slow takes to ease back to full speed. The vessel runs at the reduced speed immediately on impact and recovers linearly over this window.")]
        [SerializeField] float speedModifierDuration = .03f;

        [Tooltip("Slow strength per unit of prism volume (strength = volume * massScaling, before the cap)")]
        [SerializeField] float massScaling = .01f;

        [Tooltip("Maximum slow strength from a normal prism (fraction of speed removed, 0..1)")]
        [SerializeField] float maxSlowStrength = 0.8f;

        [Tooltip("Danger prisms always slow at maxSlowStrength times this multiplier - volume-independent, so even small danger prisms hit at the danger max (clamps at a full stop)")]
        [SerializeField] float dangerSlowMultiplier = 3f;

        [Tooltip("Multiplies the recovery duration when the impacted prism is dangerous (1 = same window as normal prisms)")]
        [SerializeField] float dangerSlowDurationMultiplier = 1f;

        [Tooltip("Share of the hull's built-up speed (its tracked speed, boost included) a full-strength hit leaves it, " +
                 "0..1. 1 = the slow only dips the output and the hull's momentum is untouched (every hull before 2026-12-09). " +
                 "Below 1 the hit also bleeds the momentum, scaled by the hit's strength against maxSlowStrength, never below " +
                 "the hull's unboosted cruise, and the hull winds it back up at its own rate: on the Manta, a hit costs Soar.")]
        [SerializeField, Range(0f, 1f)] float momentumRetained = 1f;

        public override void Execute(VesselImpactor impactor, PrismImpactor prismImpactee)
        {
            var shipStatus = impactor.Vessel.VesselStatus;
            var trailBlockProperties = prismImpactee.Prism.prismProperties;

            // Don't brake the vessel on its OWN trail - you skim your own mass, you don't plow through it.
            // Without this, flying into your own large (volume-scaled → up to maxSlowStrength) prism -
            // e.g. one the Astro League ball shielded, which makes own trail collidable - hard-brakes you,
            // and oscillating at its edge re-triggers the slow into a stutter. DANGER prisms are exempt:
            // they slow everyone regardless of domain (locked design - danger is not safe to its own domain).
            if (!trailBlockProperties.IsDangerous && prismImpactee.Prism.Domain == shipStatus.Domain)
                return;

            // Normal prisms: larger volume slows more, up to maxSlowStrength.
            // Danger prisms: always the danger max (maxSlowStrength * dangerSlowMultiplier),
            // independent of volume - danger is a prism state, not a function of its mass -
            // with a longer recovery window.
            float slowStrength;
            float duration;

            if (trailBlockProperties.IsDangerous)
            {
                slowStrength = maxSlowStrength * dangerSlowMultiplier;
                duration = speedModifierDuration * dangerSlowDurationMultiplier;
            }
            else
            {
                slowStrength = Mathf.Min(trailBlockProperties.volume * massScaling, maxSlowStrength);
                duration = speedModifierDuration;
            }

            var transformer = shipStatus.VesselTransformer;
            transformer.ModifyThrottle(Mathf.Clamp01(1f - slowStrength), duration);

            if (momentumRetained < 1f && maxSlowStrength > 0f)
                transformer.BleedSpeed(MomentumKept(slowStrength), transformer.UnboostedCruise);
        }

        /// <summary>The share of its tracked speed a hit of <paramref name="slowStrength"/> leaves the hull: all of
        /// <see cref="momentumRetained"/>'s bite at <see cref="maxSlowStrength"/> or more (a danger prism), in proportion below it.</summary>
        public float MomentumKept(float slowStrength)
        {
            float share = maxSlowStrength > 0f ? Mathf.Clamp01(slowStrength / maxSlowStrength) : 0f;
            return 1f - (1f - momentumRetained) * share;
        }
    }
}
