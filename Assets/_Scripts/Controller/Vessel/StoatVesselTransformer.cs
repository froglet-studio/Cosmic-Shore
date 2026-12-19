using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's flight model since 2026-12-09 (Yash, <c>Docs/Stoat/CONTROLS_PLAN.md</c> §2): a ONE-THUMB flier. The left
    /// stick pitches, yaws and banks into the turn, exactly as the fleet's <see cref="SingleStickVesselTransformer"/> reads
    /// it; the right stick is never read here (it aims the black-hole reticle, <c>StoatSlingExecutor</c>); full throttle is
    /// implicit, and the Stoat's speed comes from the swing.
    ///
    /// <para><b>Why it is not a <see cref="SingleStickVesselTransformer"/>.</b> That class replaces <c>RotateShip</c> and
    /// <c>MoveShip</c> with its own scalar flight on the real clock. The Stoat flies the base class's VECTOR model on its own
    /// FLIGHT CLOCK (<see cref="VesselTransformer.FlightTimeScale"/>, the warp that is its Time ability, written by
    /// <c>StoatPathfinderExecutor</c>), and the swing turns it through <c>ApplyRotation</c> / <c>SetCourseVelocity</c>. So
    /// this class keeps all of the base flight and changes only which stick the three turns read.</para>
    /// </summary>
    public class StoatVesselTransformer : VesselTransformer
    {
        public override void Initialize(IVessel vessel)
        {
            base.Initialize(vessel);
            Vessel.VesselStatus.IsSingleStickControls = true;
        }

        // One thumb has no throttle axis: full throttle is implicit (SingleStickVesselTransformer's rule). Reading XDiff
        // here would let the right stick, which aims, change the speed.
        protected override float ThrottleAxis => 1f;

        protected override void Pitch()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.y * (speed * RotationThrottleScaler + PitchScaler) * TurnScalar * FlightDeltaTime,
                transform.right) * accumulatedRotation;
        }

        protected override void Yaw()
        {
            if (InputStatus == null) return;
            accumulatedRotation = Quaternion.AngleAxis(
                InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + YawScaler) * TurnScalar * FlightDeltaTime,
                transform.up) * accumulatedRotation;
        }

        // The bank INTO the turn, from the same stick's x (no roll the pilot decouples).
        protected override void Roll()
        {
            if (InputStatus == null || BankIntoTurnSuppressed) return;
            accumulatedRotation = Quaternion.AngleAxis(
                -InputStatus.EasedLeftJoystickPosition.x * (speed * RotationThrottleScaler + RollScaler) * RollScalar * FlightDeltaTime,
                transform.forward) * accumulatedRotation;
        }
    }
}
