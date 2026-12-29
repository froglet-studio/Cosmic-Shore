using Unity.Profiling;
using UnityEngine;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The path light (Garrett 2026-12-14: "predict a path along the faces of the prisms further ahead ... and light
    /// up those prisms ... light up to 100 or until moving off an edge"). Each frame a ghost of the ride runs forward
    /// with the controls held as they are now: the same rail, half-pipe and guided-flight steps the hull rides on,
    /// on copies of their state, so nothing it does reaches the hull, the trail or a prism. It stops at
    /// <see cref="pathLightPrisms"/> prisms or where the ride would leave the prismscape (off the end of a rail, over
    /// the half-pipe's rim, out of a volume's reach). <see cref="PrismPathLight"/> lights the faces under it.
    ///
    /// A held stick on a rail carves and rolls the ghost round it, so the lit faces wind round the rail as a helix;
    /// on a half-pipe the swing traces a contour across the floor. Change the stick and the path changes the same
    /// frame. Only the local human pilot's ride is predicted and drawn; the Urchin Controls Lab (round 5) is where
    /// the rule was tried first (<c>Docs/Studios/URCHIN_CONTROLS_LAB.md</c>).
    /// </summary>
    public partial class GunVesselTransformer
    {
        [Header("Path light (Urchin Controls Lab round 5)")]
        [Tooltip("Light the faces of the prismscape the ride will carry you over, controls held as they are. Local " +
                 "pilot only.")]
        [SerializeField] bool pathLight = true;

        [Tooltip("Light at most this many prisms ahead; the path also ends where the ride would leave the prismscape.")]
        [SerializeField] int pathLightPrisms = 100;

        [Tooltip("And look at most this far ahead (s), so a slow or parked ride costs no more than a fast one.")]
        [SerializeField] float pathLightMaxSeconds = 4f;

        [Tooltip("The ghost ride's time step (s). Smaller follows the ride more exactly and costs more: on a " +
                 "half-pipe or in a volume each step is one spatial query.")]
        [SerializeField] float pathLightStep = 1f / 30f;

        [Tooltip("A face lights when the path runs within this height above it (u). The rail ride sits about 1.5 " +
                 "above its face, the half-pipe 3.")]
        [SerializeField] float pathLightAbove = 7f;

        [Tooltip("Soft edge past a face's rim (u), so the light slides from face to face instead of popping.")]
        [SerializeField] float pathLightMargin = 1.5f;

        [Tooltip("How much dimmer the far end of the path is than the near end (0 = even).")]
        [Range(0f, 1f)] [SerializeField] float pathLightFade = 0.65f;

        [Tooltip("How fast the light fades in on starting a ride and out on leaving one (1/s).")]
        [SerializeField] float pathLightEase = 6f;

        static readonly ProfilerMarker s_pathLightMarker = new("GunVesselTransformer.PathLight");

        Vector3[] _pathPoints;
        int _pathCount;
        float _pathStrength;
        bool _pathPublishing;
        PrismscapeHalfPipe _ghostPipe;
        PrismscapeCurrent _ghostCurrent;

        void TickPathLight()
        {
            using (s_pathLightMarker.Auto())
            {
                bool local = pathLight && OneThumb && IsLocalPilotCamera && !VesselStatus.IsInitializedAsAI;
                if (!local && !_pathPublishing) return;

                int n = local ? PredictPath() : 0;
                if (n >= 2) _pathCount = n;
                float target = n >= 2 ? 1f : 0f;
                _pathStrength += (target - _pathStrength) * (1f - Mathf.Exp(-pathLightEase * Time.deltaTime));

                // Leaving the ride fades the last path out rather than dropping it.
                if (_pathCount >= 2 && _pathStrength > 0.01f)
                {
                    PrismPathLight.Publish(_pathPoints, _pathCount, pathLightAbove, pathLightMargin, _pathStrength,
                                           pathLightFade);
                    _pathPublishing = true;
                }
                else PathLightOff();
            }
        }

        /// <summary>Turns the light off if this hull is the one lighting it.</summary>
        void PathLightOff()
        {
            if (!_pathPublishing) return;
            PrismPathLight.PublishOff();
            _pathPublishing = false;
            _pathStrength = 0f;
            _pathCount = 0;
        }

        /// <summary>The ghost ride for whichever prismscape the hull is on; the point count (0 = none).</summary>
        int PredictPath()
        {
            float dt = Mathf.Max(1f / 240f, pathLightStep);
            int steps = Mathf.Clamp(Mathf.CeilToInt(pathLightMaxSeconds / dt), 1, 600);
            if (_pathPoints == null || _pathPoints.Length < steps + 1) _pathPoints = new Vector3[steps + 1];

            if (attached && _rideMode == RideMode.Trail && railControl == RailControl.SameAsFlying)
                return PredictRail(dt, steps);
            if (attached && _rideMode == RideMode.Surface && _halfPipeOn)
                return PredictHalfPipe(dt, steps);
            if (!attached && guidedFlight.Active)
                return PredictVolume(dt, steps);
            return 0;
        }

        Vector2 PathStick => InputStatus != null ? InputStatus.EasedLeftJoystickPosition : Vector2.zero;

        /// <summary>The one-thumb stick's turn, as <see cref="Pitch"/> and <see cref="Yaw"/> make it in flight.</summary>
        Quaternion FlightTurn(Quaternion q, Vector2 stick, float atSpeed, float dt)
        {
            q = Quaternion.AngleAxis(-stick.y * (atSpeed * RotationThrottleScaler + PitchScaler) * TurnScalar * dt,
                                     q * Vector3.right) * q;
            return Quaternion.AngleAxis(stick.x * (atSpeed * RotationThrottleScaler + YawScaler) * TurnScalar * dt,
                                        q * Vector3.up) * q;
        }

        /// <summary><see cref="RibbonAxis"/> for a ghost: its travel heading in index order, the ribbon's own heading
        /// at its block when the two disagree.</summary>
        static Vector3 GhostRibbonAxis(Trail trail, in TrailFollower.Ghost g, Vector3 course)
        {
            Vector3 discrete = trail.HeadingAt(g.Index);
            if (discrete.sqrMagnitude <= 1e-6f) discrete = Vector3.forward;
            if (course.sqrMagnitude <= 1e-6f) return discrete;
            Vector3 continuous = course.normalized * (int)g.Direction;
            return Vector3.Dot(continuous, discrete) > 0f ? continuous : discrete;
        }

        /// <summary>The rail ride (<see cref="Slide"/>, same as flying), frame by frame, on a ghost.</summary>
        int PredictRail(float dt, int steps)
        {
            var tf = trailFollower;
            var trail = tf ? tf.AttachedTrail : null;
            if (trail == null) return 0;

            Vector2 stick = PathStick;
            float throttle = ReadThrottle();
            var g = tf.GhostNow;
            Quaternion q = accumulatedRotation;
            Vector3 lastAxis = _lastRailAxis;
            bool hasLastAxis = _hasLastRailAxis;
            int rollSide = _railRollSide;
            int facing = _facingSign;
            float grind = _grindThrottle;
            Vector3 centre = tf.CenterlinePoint;
            Vector3 course = tf.TravelHeading;
            Vector3 offset = _railOffset;
            int blocks = trail.TrailList.Count;
            int prisms = 0, n = 0;

            _pathPoints[n++] = transform.position;
            for (int i = 0; i < steps && prisms < pathLightPrisms; i++)
            {
                q = FlightTurn(q, stick, g.Speed, dt);
                grind = Mathf.Lerp(grind, throttle, 1f - Mathf.Exp(-trailInertiaRate * dt));

                // Which way is forward: the same facing hysteresis Slide runs.
                Vector3 axis = GhostRibbonAxis(trail, g, course);
                float facingDot = Vector3.Dot(q * Vector3.forward, axis);
                if (facing > 0 ? facingDot < -facingFlipThreshold : facingDot > facingFlipThreshold)
                    facing = -facing;
                if (Mathf.Abs(grind) > throttleDeadband)
                {
                    int travelSign = grind > 0f ? facing : -facing;
                    tf.SetGhostDirection(ref g, travelSign > 0 ? TrailFollowerDirection.Forward
                                                               : TrailFollowerDirection.Backward);
                }

                int before = g.Index;
                if (!tf.StepGhost(ref g, Mathf.Abs(grind), dt, ref centre, ref course)) break; // off the end: launch
                prisms += PrismPathLightMath.IndexSteps(before, g.Index, blocks, trail.IsLoop);

                RailAssistStep(ref q, ref lastAxis, ref hasLastAxis, ref rollSide, axis, grind, dt);
                offset = Vector3.Lerp(offset, Vector3.zero, 1f - Mathf.Exp(-railSettleRate * dt));
                _pathPoints[n++] = centre + offset +
                                   RideSurfaceOffsetFor(tf.GhostPrism(g), q * Vector3.up, GhostRibbonAxis(trail, g, course));
            }
            return n;
        }

        /// <summary>The half-pipe (<see cref="HalfPipeStep"/>), step by step, on a copy of its state.</summary>
        int PredictHalfPipe(float dt, int steps)
        {
            _ghostPipe ??= new PrismscapeHalfPipe();
            _ghostPipe.CopyFrom(halfPipe);

            Vector2 stick = PathStick;
            float throttle = ReadThrottle();
            if (Mathf.Abs(throttle) <= throttleDeadband) throttle = 0f;
            var ground = halfPipe.Ground ? halfPipe.Ground : VesselStatus.AttachedPrism;
            bool owned = ground && ground.Domain == VesselStatus.Domain;
            Vector3 position = transform.position;
            int prisms = 0, n = 0;

            _pathPoints[n++] = position;
            for (int i = 0; i < steps && prisms < pathLightPrisms; i++)
            {
                var outcome = _ghostPipe.Step(dt, stick, throttle, owned, YawScaler * TurnScalar,
                                              PitchScaler * TurnScalar, ref position, out _);
                if (outcome == PrismscapeHalfPipe.Outcome.FlewOff) break; // over the rim: off the prismscape
                if (outcome == PrismscapeHalfPipe.Outcome.Crossed)
                {
                    prisms++;
                    owned = true; // the real ride's payoff takes every prism it rolls onto
                }
                _pathPoints[n++] = position;
            }
            return n;
        }

        /// <summary>Guided flight (<see cref="TickGuidedFlight"/>, then flight's own move), on a copy of the current.
        /// The ghost holds today's speed.</summary>
        int PredictVolume(float dt, int steps)
        {
            _ghostCurrent ??= new PrismscapeCurrent();
            _ghostCurrent.CopyFrom(guidedFlight);

            Vector2 stick = PathStick;
            float stickAmount = Mathf.Max(Mathf.Abs(stick.x), Mathf.Abs(stick.y));
            float atSpeed = speed;
            float ratio = Mathf.Abs(atSpeed) / Mathf.Max(1f, DefaultThrottleScaler);
            float spacing = Mathf.Max(0.5f, _ghostCurrent.Spacing);
            Quaternion q = accumulatedRotation;
            Vector3 position = transform.position;
            float travelled = 0f;
            int n = 0;

            _pathPoints[n++] = position;
            for (int i = 0; i < steps && travelled / spacing < pathLightPrisms; i++)
            {
                q = FlightTurn(q, stick, atSpeed, dt);
                Vector3 course = q * Vector3.forward * (atSpeed < 0f ? -1f : 1f);
                if (!_ghostCurrent.Step(dt, position, course, atSpeed, ratio, stickAmount,
                                        out Quaternion turn, out Vector3 nudge))
                    break; // out of the volume's reach
                q = turn * q;
                if (!BankIntoTurnSuppressed)
                {
                    Vector3 f = q * Vector3.forward;
                    float roll = _ghostCurrent.RollToClear(f, q * Vector3.up, dt);
                    if (roll != 0f) q = Quaternion.AngleAxis(roll * Mathf.Rad2Deg, f) * q;
                }
                Vector3 move = nudge + q * Vector3.forward * (atSpeed * dt);
                position += move;
                travelled += move.magnitude;
                _pathPoints[n++] = position;
            }
            return n;
        }
    }
}
