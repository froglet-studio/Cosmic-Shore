using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's chase camera (Yash, 2026-12-12; <c>Docs/Stoat/CONTROLS_PLAN.md</c> decision 18): three distances, eased
    /// between, for the LOCAL PLAYER'S own Stoat only (<see cref="CameraManager.ActiveRigFollowing"/>: an AI seat, a remote
    /// copy or the menu's lava lamp never moves anyone's camera).
    /// <list type="bullet">
    /// <item><b>Default</b>: the Stoat's own <c>CameraSettingsSO</c>, untouched.</item>
    /// <item><b>Turning</b> (<see cref="CustomCameraController.VesselDistanceScale"/>): pulled back by how far the turn goes -
    /// the swing's PLANNED turn while a hole swings the hull (<see cref="StoatSlingExecutor.PlannedTurnDegrees"/>, so the
    /// camera opens as the swing starts rather than once the hull is already round), or the hull's own turn rate times a
    /// look-ahead for any other turn - shaped so a small correction barely moves it and a 180 degree swing opens wide.</item>
    /// <item><b>Straight slingshot</b> (<see cref="CustomCameraController.VesselFieldOfViewAdd"/> and a small pull-in): as
    /// the hull closes on a hole aimed straight (<see cref="StoatSlingExecutor.StraightPassBonus"/>), the view widens.</item>
    /// </list>
    /// Each channel eases toward its target, quicker away from the default than back to it, so nothing snaps or pumps.
    /// Both writes are point-of-use multipliers on the camera, so the Lookout's spectate view still wins while it is up
    /// (its pose replaces the chase pose, and the camera fades the widening out under it). Owned and ticked by
    /// <see cref="StoatSlingExecutor"/>.
    /// </summary>
    public sealed class StoatChaseCamera
    {
        float _turn01;       // eased: 0 = default chase, 1 = pulled all the way back
        float _straight01;   // eased: 0 = default chase, 1 = the straight slingshot's full push-in
        Vector3 _lastForward;
        bool _hasForward;
        bool _written;
        CustomCameraController _camera;

        /// <summary>How far a turn of <paramref name="degrees"/> pulls the camera back, 0..1: nothing inside the dead zone,
        /// all of it at <paramref name="fullDegrees"/>, shaped by <paramref name="curve"/> between. Pure.</summary>
        public static float TurnPull01(float degrees, float deadZone, float fullDegrees, float curve)
        {
            float span = Mathf.Max(1e-3f, fullDegrees - deadZone);
            float t = Mathf.Clamp01((Mathf.Abs(degrees) - deadZone) / span);
            return Mathf.Pow(t, Mathf.Max(0.1f, curve));
        }

        /// <summary>The turn the camera frames, degrees: the swing's planned turn, or the hull's turn rate (degrees a second)
        /// times the look-ahead, whichever is larger. Pure.</summary>
        public static float FramedTurnDegrees(float plannedDegrees, float turnRateDegrees, float lookSeconds) =>
            Mathf.Max(Mathf.Max(0f, plannedDegrees), Mathf.Max(0f, turnRateDegrees) * Mathf.Max(0f, lookSeconds));

        /// <summary>One frame of an eased channel: toward <paramref name="target"/>, 95% of the way in
        /// <paramref name="openSeconds"/> when moving away from 0 (the default chase), in <paramref name="settleSeconds"/>
        /// when coming back. Frame-rate independent. Pure.</summary>
        public static float Ease(float current, float target, float dt, float openSeconds, float settleSeconds)
        {
            float seconds = target > current ? openSeconds : settleSeconds;
            float k = 1f - Mathf.Exp(-3f * Mathf.Max(0f, dt) / Mathf.Max(1e-3f, seconds));
            return Mathf.Lerp(current, target, k);
        }

        /// <summary>The camera distance multiplier for the two eased channels. Pure.</summary>
        public static float DistanceScale(float turn01, float straight01, StoatChaseCameraConfigSO config) =>
            Mathf.Lerp(1f, config.TurnDistanceScale, Mathf.Clamp01(turn01)) *
            Mathf.Lerp(1f, config.StraightDistanceScale, Mathf.Clamp01(straight01));

        /// <summary>The field of view the straight channel adds, degrees. Pure.</summary>
        public static float FieldOfViewAdd(float straight01, StoatChaseCameraConfigSO config) =>
            config.StraightFieldOfViewAdd * Mathf.Clamp01(straight01);

        /// <param name="plannedTurnDegrees">The swing's planned turn now (0 when no single hole swings the hull).</param>
        /// <param name="straight01">How far into the straight slingshot's push the hull is, 0..1.</param>
        public void Tick(IVesselStatus status, StoatChaseCameraConfigSO config, float plannedTurnDegrees, float straight01, float dt)
        {
            bool pilot = status?.Player != null && status.IsLocalUser && !status.IsInitializedAsAI && status.Transform;
            if (!pilot || config == null || dt <= 0f)
            {
                if (!pilot || config == null) Release();
                return;
            }

            // The hull's own turn rate, from how far its nose moved this frame.
            Vector3 forward = status.Transform.forward;
            float rate = _hasForward ? Vector3.Angle(_lastForward, forward) / dt : 0f;
            _lastForward = forward;
            _hasForward = true;

            float turn = FramedTurnDegrees(plannedTurnDegrees, rate, config.TurnRateLookSeconds);
            float turnTarget = TurnPull01(turn, config.TurnDeadZoneDegrees, config.TurnFullDegrees, config.TurnCurve);
            _turn01 = Ease(_turn01, turnTarget, dt, config.OpenSeconds, config.SettleSeconds);
            _straight01 = Ease(_straight01, Mathf.Clamp01(straight01), dt, config.OpenSeconds, config.SettleSeconds);
            if (_turn01 < 1e-4f) _turn01 = 0f;
            if (_straight01 < 1e-4f) _straight01 = 0f;
            if (_turn01 <= 0f && _straight01 <= 0f && !_written) return;

            var cam = Resolve(status);
            if (!cam) { Release(); return; }
            cam.VesselDistanceScale = DistanceScale(_turn01, _straight01, config);
            cam.VesselFieldOfViewAdd = FieldOfViewAdd(_straight01, config);
            _written = _turn01 > 0f || _straight01 > 0f;
        }

        /// <summary>Hand the camera back at once (pilot change, disable, destroy).</summary>
        public void Release()
        {
            _turn01 = 0f;
            _straight01 = 0f;
            _hasForward = false;
            if (!_written) { _camera = null; return; }
            _written = false;
            var cam = _camera;
            _camera = null;
            if (!cam) return;
            cam.VesselDistanceScale = 1f;
            cam.VesselFieldOfViewAdd = 0f;
        }

        // The camera on screen while it follows this hull; one pointed elsewhere (a cinematic, another hull) is not ours.
        CustomCameraController Resolve(IVesselStatus status)
        {
            var cam = CameraManager.ActiveRigFollowing(status.Transform);
            if (cam != _camera && _written) Release();
            _camera = cam;
            return cam;
        }
    }
}
