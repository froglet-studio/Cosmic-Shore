using System;
using CosmicShore.Core;
using CosmicShore.Data;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What a Scarab's rolls LOOK and SOUND like, on every machine (SCARAB.md §3.12). The somersault turns the model under
    /// the hull, never the vessel's root: the camera and the flight read the root, and the juke's own roll turns the hull
    /// above it, so the two compose.
    ///
    /// The machine that flies the hull shows its own <see cref="ScarabVesselTransformer.Tumble"/>. Everywhere else the
    /// transformer is switched off, so this replays a second one from the pilot's triggers, which already replicate
    /// (<c>InputStatus</c>): no message of its own, no wire change. The replay turns the hull and says which way it is
    /// rolling (<see cref="RollDirection"/>, which the server's ball strike reads); it decides nothing about flight.
    /// </summary>
    [RequireComponent(typeof(ScarabVesselTransformer))]
    public sealed class ScarabTumbleVisual : MonoBehaviour
    {
        const float ReplaySpeedFloor = 0.5f;     // a parked hull whose pilot is squeezing a trigger does not roll

        [Header("Wiring")]
        [Tooltip("What somersaults: the model under ScarabHull, never ScarabHull itself (the juke turns that) and never the root.")]
        [SerializeField] Transform spinTarget;

        [Header("Audio")]
        [Tooltip("A forward roll starts. Empty = silent.")]
        [SerializeField] EventReference forwardRollEvent;
        [Tooltip("A back roll starts: the hull digs in. Empty = silent.")]
        [SerializeField] EventReference backRollEvent;
        [Tooltip("A clean landing: a link is added. One short tick. Empty = silent.")]
        [SerializeField] EventReference cleanLandingEvent;
        [Tooltip("A press too early for the landing window. Empty = silent.")]
        [SerializeField] EventReference tooEarlyEvent;
        [Tooltip("The stored wind lets go. Empty = silent.")]
        [SerializeField] EventReference launchEvent;
        [Tooltip("The half roll: the hull turns round. Empty = silent.")]
        [SerializeField] EventReference halfRollEvent;

        ScarabVesselTransformer _transformer;
        IVesselStatus _status;
        readonly ScarabTumble _replay = new();
        Quaternion _restRotation = Quaternion.identity;
        Vector3 _restPosition;
        bool _turned;
        CustomCameraController _cappedCamera;
        float _cameraCapUntil;

        /// <summary>A roll, a landing, a launch, on this machine's copy of the hull.</summary>
        public event Action<ScarabTumbleCue> Cued;

        /// <summary>The tumble this machine shows: the flown one where the hull is flown, the replay elsewhere.</summary>
        public ScarabTumble Shown => _transformer.IsActive ? _transformer.Tumble : _replay;

        public ScarabTumbleConfigSO Config => _transformer ? _transformer.TumbleConfig : null;

        /// <summary>The triggers are rolls (the config's style is a tumble).</summary>
        public bool Tumbling => _transformer && _transformer.Tumbles;

        /// <summary>+1 rolling forward, -1 rolling backward, 0 not rolling. Valid on every machine.</summary>
        public int RollDirection => _transformer && _transformer.Tumbles ? Shown.RollDirection : 0;

        /// <summary>0..1: the wing cases crack open while the landing window is.</summary>
        public float WingCrack01 { get; private set; }

        /// <summary>0..1: how charged the hull looks, from the wind and the chain.</summary>
        public float Glow01 { get; private set; }

        void Awake()
        {
            _transformer = GetComponent<ScarabVesselTransformer>();
            _status = GetComponent<IVesselStatus>();
            if (!spinTarget) return;
            _restRotation = spinTarget.localRotation;
            _restPosition = spinTarget.localPosition;
        }

        void OnEnable()
        {
            _transformer.Tumble.Cue += HandleCue;
            _replay.Cue += HandleCue;
        }

        void OnDisable()
        {
            _transformer.Tumble.Cue -= HandleCue;
            _replay.Cue -= HandleCue;
            _replay.Reset();
            WingCrack01 = Glow01 = 0f;
            Turn(0f);
            ReleaseCamera();
        }

        void LateUpdate()
        {
            var config = Config;
            if (!_transformer.Tumbles || _status == null)
            {
                WingCrack01 = Glow01 = 0f;
                Turn(0f);
                ReleaseCamera();
                return;
            }

            float dt = Time.deltaTime;
            if (!_transformer.IsActive && dt > 0f)
            {
                _replay.SetStyle(config.Style);
                _replay.K = config.Tuning(_transformer.CoastDragPerSecond);
                float rt = 0f, lt = 0f;
                if (_status.Speed > ReplaySpeedFloor)
                    ScarabVesselTransformer.PilotTriggers(_status.InputStatus, _status.IsInitializedAsAI,
                                                          _status.IsDrifting ? 1f : 0f, out rt, out lt);
                _replay.Replay(rt, lt, dt);
            }

            var shown = Shown;
            Turn(shown.SpinDegrees);
            WingCrack01 = Mathf.MoveTowards(WingCrack01, shown.WindowOpen ? 1f : 0f, dt * 14f);
            Glow01 = Mathf.Clamp01(Mathf.Max(shown.Wind01 * config.WindGlow, shown.Chain01 * config.ChainGlow));
            HoldCamera(config);
        }

        void Turn(float degrees)
        {
            if (!spinTarget || (degrees == 0f && !_turned)) return;
            _turned = degrees != 0f;
            var spin = Quaternion.AngleAxis(degrees, Vector3.right);   // the hull's own right: nose down, a forward roll
            spinTarget.localRotation = spin * _restRotation;
            spinTarget.localPosition = spin * _restPosition;
        }

        // The half roll turns the ROOT, which the chase camera is bolted to: cap how fast this pilot's camera may follow
        // it round, and hand the camera back once it has caught up. Nobody else's camera is touched.
        void HoldCamera(ScarabTumbleConfigSO config)
        {
            bool mine = _transformer.IsActive && _status.Player is { IsLocalPilot: true };
            if (mine && _transformer.Tumble.Flipping) _cameraCapUntil = Time.time + config.CameraSettleSeconds;
            if (!mine || config.CameraMaxFollowTurnRate <= 0f || Time.time >= _cameraCapUntil) { ReleaseCamera(); return; }

            var camera = CameraManager.Instance ? CameraManager.Instance.GetActiveController() as CustomCameraController : null;
            if (camera != _cappedCamera) ReleaseCamera();
            _cappedCamera = camera;
            if (_cappedCamera) _cappedCamera.MaxFollowTurnRate = config.CameraMaxFollowTurnRate;
        }

        void ReleaseCamera()
        {
            if (_cappedCamera) _cappedCamera.MaxFollowTurnRate = 0f;
            _cappedCamera = null;
        }

        void HandleCue(ScarabTumbleCue cue)
        {
            Cued?.Invoke(cue);
            var sound = cue switch
            {
                ScarabTumbleCue.RollForward => forwardRollEvent,
                ScarabTumbleCue.RollBack => backRollEvent,
                ScarabTumbleCue.CleanLanding => cleanLandingEvent,
                ScarabTumbleCue.TooEarly => tooEarlyEvent,
                ScarabTumbleCue.Launch => launchEvent,
                ScarabTumbleCue.HalfRoll => halfRollEvent,
                _ => default,
            };
            if (!sound.IsNull && AudioSystem.Instance) AudioSystem.Instance.PlaySFXEvent(sound, transform.position);
        }
    }
}
