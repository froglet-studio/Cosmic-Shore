using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What an impact does to a hull's MOMENTUM, beside <see cref="VesselTransformer.ModifyThrottle"/>, which only dips the
    /// output for a moment (2026-12-09, Garrett: "manta needs to be slowed more from collisions"). Kept in its own file
    /// because VesselTransformer.cs is at its size budget (check_agent_first.py).
    /// </summary>
    public partial class VesselTransformer
    {
        /// <summary>
        /// The cruise this hull flies at with the throttle buried and no boost: <c>ThrottleScaler x its live multiplier +
        /// MinimumSpeed</c>. The floor an impact gives <see cref="BleedSpeed"/>, so a hit takes a hull's boost away and
        /// never its cruise.
        /// </summary>
        public float UnboostedCruise =>
            ThrottleScaler * ThrottleScalerMultiplier.EvaluateLive(VesselStatus) + MinimumSpeed;

        /// <summary>
        /// Keep <paramref name="retained"/> (0..1) of the hull's TRACKED speed, never taking it below <paramref name="floor"/>
        /// (and never raising a speed already under it). <see cref="KickSpeed"/>'s mirror: the speed then climbs back toward
        /// the throttle target at whatever tracking rate is live, so a hit costs the hull its built-up momentum (on the
        /// Manta, the Soar it has to wind back up), where <see cref="ModifyThrottle"/> only dips the output for a moment.
        /// </summary>
        public void BleedSpeed(float retained, float floor)
        {
            float keep = Mathf.Clamp01(retained);
            if (keep >= 1f || speed <= floor) return;
            float next = Mathf.Max(speed * keep, floor);
            if (next >= speed) return;
            if (vectorFlightModel)
            {
                Vector3 dir = _velocity.sqrMagnitude > 1e-6f ? _velocity.normalized : transform.forward;
                _velocity = dir * next;
                _lastPublishedSpeed = next;
            }
            speed = next;
        }
    }
}
