using UnityEngine;

namespace CosmicShore.Gameplay
{
    // The vector flight model's seams: what one hull may take over, and the end of the step every hull shares.
    public partial class VesselTransformer
    {
        /// <summary>A danger prism just bit this hull (once per contact, on every machine that settles it). Nothing by
        /// default: the debuff is the effect's. A hull with a streak to lose overrides it (the Scarab's roll chain).</summary>
        public virtual void OnDangerContact() { }

        /// <summary>
        /// A hull whose velocity is not "grip, then thrust along the nose, then a speed policy" steps it here and returns
        /// true; the rest of the vector model (the external-write sync, the Speed / Course publish, the modifier channels
        /// and the position step) runs on what it leaves. False, the default, is the shared model, unchanged. The Scarab's
        /// Tumble is the one user: a half roll runs its velocity down through zero and a back roll flies it backward,
        /// neither of which thrust along the nose can say (<see cref="ScarabTumble"/>).
        /// </summary>
        protected virtual bool StepOwnVelocity(ref Vector3 velocity, float dt) => false;

        /// <summary>The end of every vector step: publish the speed and the course, and move the hull.</summary>
        void PublishVectorStep(float speedNow, float dt)
        {
            // `speed` stays the fleet's API — the rotation scalers read it — so it tracks the
            // vector's magnitude exactly.
            speed = speedNow;
            _lastPublishedSpeed = speedNow;

            // Modifier channels are UNCHANGED by the flight model and must stay live during a
            // drift: throttleMultiplier is how a danger prism slows you and velocityShift is how
            // knockback moves you. Freezing either while drifting would make a drifting vessel
            // immune to danger prisms — a locked-design violation wearing a feel change's costume.
            float effectiveSpeed = speedNow * throttleMultiplier;

            if (toggleManualThrottle)
                effectiveSpeed = Mathf.Lerp(0, effectiveSpeed, InputStatus.Throttle);

            // Warp field: see MoveShipScalar.
            float warp = WarpFieldRuntime.ScaleAt(transform.position);
            effectiveSpeed *= warp;

            // The REAL speed: what the hull covers per second of the world's clock.
            VesselStatus.Speed = effectiveSpeed * Mathf.Max(0f, FlightTimeScale);
            VesselStatus.Course = speedNow > 1e-4f ? _velocity / speedNow : transform.forward;
            _lastPublishedCourse = VesselStatus.Course;

            transform.position += (effectiveSpeed * VesselStatus.Course + velocityShift * warp) * dt;
        }
    }
}
