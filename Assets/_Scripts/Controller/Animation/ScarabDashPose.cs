using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What the Scarab's hull does on a dash that goes UP or DOWN. A sideways dash always rolls; any angle between
    /// blends the two by the thumb's own angle. The names are the Vessel Studio's ("Up / down dash").</summary>
    public enum ScarabUpDownDash
    {
        /// <summary>Every dash rolls sideways, whichever way it goes (the Scarab before 2027-01-01).</summary>
        Roll = 0,
        /// <summary>Nose over tail.</summary>
        Flip = 1,
        /// <summary>A flat spin, like a plate.</summary>
        FlatSpin = 2,
    }

    /// <summary>
    /// How far each of the Scarab's own parts moves in a dash, in degrees. Names and values are the Vessel Studio's
    /// (Docs/Studios/VesselStudio/scarab-parts.js, DASH); <see cref="ScarabAnimation.dashPartsAmount"/> scales all of them.
    /// </summary>
    [Serializable]
    public class ScarabDashParts
    {
        [Tooltip("Flip: the legs curl this far under the belly, into a ball.")]
        public float legCurl = 100f;
        [Tooltip("Flip: the front legs reach this far back and the rear legs this far forward while curled.")]
        public float legReach = 38f;
        [Tooltip("Flip: the legs throw open this far to land.")]
        public float legThrow = 50f;
        [Tooltip("Roll: the legs drag this far behind the turn, then swing past it.")]
        public float legDrag = 42f;
        [Tooltip("Flip: the seam between the wing cases opens this far on each side.")]
        public float wingOpen = 38f;
        [Tooltip("The tail of an opening wing case lifts this far, so it clears the legs and shows from the chase camera.")]
        public float wingLift = 34f;
        [Tooltip("The tail of an opening wing case swings this far outward.")]
        public float wingSpread = 16f;
        [Tooltip("Roll: one wing case opens this far to drive the roll, then the other to stop it.")]
        public float wingAileron = 42f;
        [Tooltip("The horn points this far toward where the hull is about to go, then looks back to level.")]
        public float hornLead = 42f;
        [Tooltip("The antennae are dragged back this far by the turn, then whip over.")]
        public float antennaDrag = 60f;
        [Tooltip("Flip: the antennae spread this far apart, so both read.")]
        public float antennaSpread = 24f;
        [Tooltip("The engine nozzles swivel this far to push the turn round, then back to stop it.")]
        public float nozzle = 28f;
        [Tooltip("Spring speed of the legs while a dash holds them (rad/s). Their own spring is too slow to follow a half-second dash.")]
        [Min(0f)] public float legStiffness = 32f;
        [Tooltip("Spring speed of the wing cases while a dash holds them (rad/s).")]
        [Min(0f)] public float wingStiffness = 34f;
    }

    /// <summary>
    /// The Scarab's dash as a picture: how the whole hull turns (<see cref="Turn"/>) and what each part does meanwhile
    /// (<see cref="Parts"/>). Cloned line for line from the Vessel Studio's Scarab page (scarab-sim.js <c>dashTurn</c>,
    /// scarab-parts.js <c>dash</c>; decided there by Yash on 2027-01-01) and held to that page's own numbers by
    /// <c>ScarabDashPoseTests</c>. Pure: no state, no scene, no allocation. It never touches the dash's path, speed or Shove.
    ///
    /// Everything is in the HULL frame (x right, y up, z to the nose): a part's Vector3 is (pitch, yaw, roll) in degrees as
    /// <c>Quaternion.Euler</c> takes them, pitch + nose down, yaw + nose right, roll + right side up.
    /// </summary>
    public static class ScarabDashPose
    {
        // Slots of the array Parts fills. Legs run rear to front, as leg.1 to leg.3 do on the model.
        public const int LeftWing = 0, RightWing = 1, Horn = 2, LeftAntenna = 3, RightAntenna = 4,
                         LeftLeg = 5, RightLeg = 8, LeftJet = 11, RightJet = 12, PartCount = 13;

        /// <summary>The dash's direction across the hull as a unit vector (x right, y up). Anything that is not a direction
        /// (zero, or a bad number off the network) reads as a dash to the right.</summary>
        public static Vector2 Direction(Vector2 dash)
        {
            float length = Mathf.Sqrt(dash.x * dash.x + dash.y * dash.y);
            return length > 1e-4f && length < 1e4f ? new Vector2(dash.x / length, dash.y / length) : new Vector2(1f, 0f);
        }

        /// <summary>
        /// The axis of the hull one dash turns about: sideways rolls about z, up and down flips about x (or spins flat about y),
        /// and any angle between tilts the axis by exactly the thumb's angle. Right rolls the right side down, up lifts the nose
        /// over. Its z is the dash's signed sideways share, which is also the share of the real root bank it earns.
        /// </summary>
        public static Vector3 TurnAxis(Vector2 dash, ScarabUpDownDash upDown, bool invertRoll)
        {
            Vector2 d = Direction(dash);
            float flip = invertRoll ? -1f : 1f;
            switch (upDown)
            {
                case ScarabUpDownDash.Roll: return new Vector3(0f, 0f, d.x >= 0f ? -flip : flip);
                case ScarabUpDownDash.FlatSpin: return new Vector3(0f, -d.y, -d.x * flip);
                default: return new Vector3(-d.y, 0f, -d.x * flip);
            }
        }

        /// <summary>Degrees about <see cref="TurnAxis"/> at <paramref name="q"/> (0..1 through the dash): a committed dash goes
        /// all the way round, a partial one leans out and back.</summary>
        public static float TurnDegrees(float q, bool committed, float strength01, float partialLeanDegrees)
        {
            q = Mathf.Clamp01(q);
            return committed ? 360f * q * q * (3f - 2f * q) : partialLeanDegrees * strength01 * Mathf.Sin(Mathf.PI * q);
        }

        /// <summary>How firmly the dash holds the parts, 0..1: the blend from each part's own spring to the stiff one.</summary>
        public static float Firmness(float q, bool committed, float strength01, float amount) =>
            Smooth(0f, 0.06f, q) * (1f - Smooth(0.86f, 1f, q)) * Mathf.Min(1f, amount) * (committed ? 1f : strength01);

        /// <summary>
        /// What every part adds to its flight pose at <paramref name="q"/>, in three beats: GATHER (to 15%), TURN (to 60%),
        /// THROW OPEN and settle (from 55%).
        /// </summary>
        public static void Parts(Vector2 dash, float q, bool committed, float strength01, float amount, ScarabDashParts tuning, Vector3[] into)
        {
            for (int i = 0; i < PartCount; i++) into[i] = Vector3.zero;
            if (amount <= 0f) return;

            q = Mathf.Clamp01(q);
            Vector2 d = Direction(dash);
            float k = amount * (committed ? 1f : 0.5f * strength01);
            float roll = d.x * d.x * k, flip = d.y * d.y * k;
            float sx = Sign(d.x), sy = Sign(d.y);

            float flipOpen = (d.y >= 0f ? Window(q, 0.06f, 0.28f, 0.62f, 0.9f) : Window(q, 0.3f, 0.52f, 0.8f, 1f)) * flip;
            float drag = Window(q, 0f, 0.12f, 0.42f, 0.58f), whip = Window(q, 0.56f, 0.7f, 0.86f, 1f);
            float push = Window(q, 0f, 0.1f, 0.4f, 0.55f) - 0.7f * Window(q, 0.6f, 0.74f, 0.88f, 1f);

            for (int side = 0; side < 2; side++)
            {
                float m = side == 0 ? 1f : -1f;   // left, right

                // Wing cases. Flip up: open early, like a beetle taking off; flip down: shut through the dive, then open to
                // brake. Roll: the case on the rising side drives it, the other opens to stop it. Opening lifts the case's
                // tail as well as splitting the seam.
                bool rising = side == (sx > 0f ? 0 : 1);
                float drive = (rising ? Window(q, 0.02f, 0.2f, 0.42f, 0.62f) : Window(q, 0.5f, 0.68f, 0.84f, 1f)) * roll;
                float wide = flipOpen + drive;
                into[LeftWing + side] = new Vector3(tuning.wingLift * wide, m * tuning.wingSpread * wide,
                                                    m * (tuning.wingOpen * flipOpen + tuning.wingAileron * drive));

                // Legs. The front pair moves first and the rest follow in a wave. Flip: curl into a ball, then throw wide to
                // land. Roll: drag behind the turn, then swing past it.
                for (int i = 0; i < 3; i++)
                {
                    float lag = (2 - i) * 0.055f;
                    float curl = Window(q, lag, 0.14f + lag, 0.48f + lag, 0.64f + lag);
                    float outward = Window(q, 0.56f + lag, 0.7f + lag, 0.84f, 1f);
                    into[(side == 0 ? LeftLeg : RightLeg) + i] = new Vector3(
                        (i - 1) * tuning.legReach * curl * flip, 0f,
                        m * (tuning.legCurl * curl - tuning.legThrow * outward) * flip + sx * tuning.legDrag * (curl - 0.7f * outward) * roll);
                }

                into[LeftAntenna + side] = new Vector3(sy * tuning.antennaDrag * (drag - whip) * flip,
                                                       -m * tuning.antennaSpread * (drag + whip) * flip,
                                                       sx * tuning.antennaDrag * (drag - 0.8f * whip) * roll);

                into[LeftJet + side] = new Vector3(sy * tuning.nozzle * push * flip + m * sx * tuning.nozzle * push * roll, 0f, 0f);
            }

            float lead = Window(q, 0f, 0.1f, 0.36f, 0.52f) - 0.5f * Window(q, 0.6f, 0.74f, 0.88f, 1f);
            into[Horn] = new Vector3(-sy * tuning.hornLead * lead * flip, sx * tuning.hornLead * 0.8f * lead * roll, 0f);
        }

        static float Sign(float v) => v > 0f ? 1f : v < 0f ? -1f : 0f;   // Mathf.Sign(0) is 1

        static float Smooth(float a, float b, float v)
        {
            float t = Mathf.Clamp01((v - a) / (b - a));
            return t * t * (3f - 2f * t);
        }

        /// <summary>Rises from a to b, holds, falls from c to d.</summary>
        static float Window(float q, float a, float b, float c, float d) => Smooth(a, b, q) * (1f - Smooth(c, d, q));
    }
}
