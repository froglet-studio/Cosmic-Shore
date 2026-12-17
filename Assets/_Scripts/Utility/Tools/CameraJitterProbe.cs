using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Tells the causes of a play-camera JITTER apart, read-only, with one console line per window:
    /// <c>[CameraJitter] t=… fps=… dt=… hitches=… wobble cam/clean/hull=… dist=… -&gt; VERDICT</c>.
    ///
    /// <para>Why it exists: "after a little while the Manta's view jitters, even on the bare skybox" (Caleb,
    /// 2026-12-16). A skybox moves only with the camera's ROTATION, so the probe measures rotation wobble: the
    /// frame-to-frame change of the angular velocity (deg/s), which a smooth turn at any frame rate keeps near
    /// zero and a shake does not. It measures it three times - the camera as drawn, the camera with the camera
    /// feel taken off (<see cref="FeelTilt"/>), and the followed hull - and
    /// alongside that the frame-time hitches, the distance from the world origin (float precision) and the
    /// clock. The first <see cref="baselineSeconds"/> are the baseline every later window is compared with,
    /// so "it got worse after a while" shows as a number.</para>
    ///
    /// <para>Verdicts, first match wins: HULL (the hull's own rotation shakes: input or the transformer),
    /// FEEL (the camera feel adds it), HITCH (frame-time spikes carry most of it), FAR (far from the origin:
    /// float precision), FOLLOW (the follow smoothing itself), STEADY (nothing above the threshold).</para>
    ///
    /// <para>Usage: in play mode select the Main Camera, Add Component, CameraJitterProbe (or put it on any
    /// object: it finds the play camera). Fly until the jitter shows and read the lines; nothing else changes.
    /// Console output is this tool's deliverable (<c>check_console_logging.py</c> TOOL_PATHS).</para>
    /// </summary>
    [DisallowMultipleComponent]
    [DefaultExecutionOrder(10000)]   // after the camera's LateUpdate has settled the pose and added the feel
    public sealed class CameraJitterProbe : MonoBehaviour
    {
        [Header("Window")]
        [Tooltip("Seconds per console line. Every number on a line is over this window.")]
        [Min(0.25f)] [SerializeField] float logIntervalSeconds = 1f;

        [Tooltip("Seconds of flight measured as the baseline that later windows are compared with (the 'xN' figure).")]
        [Min(1f)] [SerializeField] float baselineSeconds = 10f;

        [Header("Thresholds")]
        [Tooltip("RMS rotation wobble (deg/s, frame-to-frame change of angular velocity) below which a window reads STEADY.")]
        [Min(0f)] [SerializeField] float wobbleThreshold = 5f;

        [Tooltip("A frame is a hitch when its time is this many times the running mean frame time.")]
        [Min(1.1f)] [SerializeField] float hitchFactor = 1.8f;

        [Tooltip("Distance from the world origin (units) from which a FOLLOW verdict reads FAR instead.")]
        [Min(0f)] [SerializeField] float farDistance = 5000f;

        [Header("Readout")]
        [Tooltip("Also draw the last line top-left on screen.")]
        [SerializeField] bool onScreenReadout = true;

        [Tooltip("Write each line to the Console. Off: the on-screen readout only, and no console write can cost a frame.")]
        [SerializeField] bool logToConsole = true;

        CustomCameraController _camera;
        bool _primed;
        Quaternion _lastCam, _lastClean, _lastHull;
        Vector3 _lastHullPos;
        Vector3 _lastCamRate, _lastCleanRate, _lastHullRate;
        Transform _lastHullTransform;
        float _meanDt;
        bool _afterOwnLog;   // the frame after this probe's own console write: its cost is the probe's, not the game's
        float _ownLogMs;

        // This window.
        int _frames, _hitches;
        float _elapsed, _maxDt, _speedSum;
        double _camSq, _cleanSq, _hullSq, _camHitchSq, _feelDegSum;

        // The baseline.
        float _baselineElapsed;
        double _baselineCamSq;
        int _baselineFrames;

        string _lastLine = "";
        GUIStyle _style;

        void OnEnable()
        {
            _primed = false;
            ResetWindow();
        }

        void LateUpdate()
        {
            if (!FindCamera()) return;
            Transform hull = _camera.FollowTarget;
            float dt = Time.unscaledDeltaTime;
            if (!hull || !(dt > 0f)) { _primed = false; return; }

            Quaternion cam = _camera.transform.rotation;
            Quaternion feel = FeelTilt();
            Quaternion clean = cam * Quaternion.Inverse(feel);
            Quaternion hullRot = hull.rotation;
            Vector3 hullPos = hull.position;

            if (!_primed || hull != _lastHullTransform)
            {
                _lastCam = cam; _lastClean = clean; _lastHull = hullRot; _lastHullPos = hullPos;
                _lastCamRate = _lastCleanRate = _lastHullRate = Vector3.zero;
                _lastHullTransform = hull;
                _meanDt = dt;
                _primed = true;
                return;
            }

            Vector3 camRate = AngularStep(_lastCam, cam) / dt;
            Vector3 cleanRate = AngularStep(_lastClean, clean) / dt;
            Vector3 hullRate = AngularStep(_lastHull, hullRot) / dt;
            float camSq = (camRate - _lastCamRate).sqrMagnitude;

            // The frame after this probe's own console write carries that write's cost (in the Editor a
            // stack-traced Debug.Log measured ~70 ms, 2026-12-17): report it apart, never as the game's hitch.
            bool ownLog = _afterOwnLog;
            _afterOwnLog = false;
            if (ownLog) _ownLogMs = dt * 1000f;
            bool hitch = !ownLog && dt > _meanDt * hitchFactor;
            if (!ownLog) _meanDt = Mathf.Lerp(_meanDt, dt, 0.05f);

            _frames++;
            _elapsed += dt;
            if (!ownLog) _maxDt = Mathf.Max(_maxDt, dt);
            _camSq += camSq;
            _cleanSq += (cleanRate - _lastCleanRate).sqrMagnitude;
            _hullSq += (hullRate - _lastHullRate).sqrMagnitude;
            _speedSum += (hullPos - _lastHullPos).magnitude / dt;
            _feelDegSum += Quaternion.Angle(Quaternion.identity, feel);
            if (hitch) { _hitches++; _camHitchSq += camSq; }

            if (_baselineElapsed < baselineSeconds)
            {
                _baselineElapsed += dt;
                _baselineCamSq += camSq;
                _baselineFrames++;
            }

            _lastCam = cam; _lastClean = clean; _lastHull = hullRot; _lastHullPos = hullPos;
            _lastCamRate = camRate; _lastCleanRate = cleanRate; _lastHullRate = hullRate;

            if (_elapsed >= logIntervalSeconds) Report(hullPos);
        }

        void Report(Vector3 hullPos)
        {
            int n = Mathf.Max(1, _frames);
            float cam = Rms(_camSq, n), clean = Rms(_cleanSq, n), hull = Rms(_hullSq, n);
            float hitchShare = _camSq > 0d ? (float)(_camHitchSq / _camSq) : 0f;
            float dist = Mathf.Max(_camera.transform.position.magnitude, hullPos.magnitude);
            float ulp = dist * Mathf.Pow(2f, -23f);
            bool baselineDone = _baselineElapsed >= baselineSeconds && _baselineFrames > 0;
            float baseline = baselineDone ? Rms(_baselineCamSq, _baselineFrames) : 0f;
            string vsBaseline = baselineDone && baseline > 1e-3f ? $"x{cam / baseline:F1} baseline" : "baseline pending";

            _lastLine =
                $"[CameraJitter] t={Time.timeSinceLevelLoad:F0}s fps={_frames / Mathf.Max(1e-4f, _elapsed):F0} " +
                $"dt mean/max={_elapsed / n * 1000f:F1}/{_maxDt * 1000f:F1}ms hitches={_hitches} (share {hitchShare * 100f:F0}%) " +
                $"wobble cam/clean/hull={cam:F1}/{clean:F1}/{hull:F1}deg/s ({vsBaseline}) " +
                $"feelTilt={_feelDegSum / n:F2}deg dist={dist:F0} ulp={ulp:F4} speed={_speedSum / n:F0} probeLog={_ownLogMs:F0}ms " +
                $"-> {Verdict(cam, clean, hull, hitchShare, dist)}";
            if (logToConsole)
            {
                Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "{0}", _lastLine);
                _afterOwnLog = true;
            }
            ResetWindow();
        }

        string Verdict(float cam, float clean, float hull, float hitchShare, float dist)
        {
            if (cam < wobbleThreshold) return "STEADY";
            if (clean < 0.5f * cam) return "FEEL: the camera feel adds most of it (CameraFeelConfig)";
            if (hull >= wobbleThreshold && hull >= 0.7f * clean)
                return "HULL: the hull's own rotation shakes (input or the transformer)";
            if (_hitches > 0 && hitchShare > 0.5f) return "HITCH: frame-time spikes carry most of it (Profiler)";
            if (dist > farDistance) return "FAR: far from the origin, float precision";
            return "FOLLOW: the camera follow itself";
        }

        /// <summary>
        /// The feel tilt the camera added this frame, rebuilt as <c>CustomCameraController.ApplyFeel</c> builds it
        /// (the feel's angles x the config strength x the player's camera-shake setting) without touching the camera.
        /// Off during a placement, as the camera's is. Only a spectate blend (a Thresher vantage) fades the camera's
        /// own tilt in a way this does not follow.
        /// </summary>
        Quaternion FeelTilt()
        {
            var config = CameraFeelConfigSO.Instance;
            if (!config || !config.Enabled || _camera.PlacementAnchor.HasValue) return Quaternion.identity;
            float scale = config.Strength * VesselCameraFeel.AccessibilityScale;
            return scale > 0f ? Quaternion.Euler(_camera.Feel.LocalAngles * scale) : Quaternion.identity;
        }

        bool FindCamera()
        {
            if (_camera) return true;
            if (!TryGetComponent(out _camera))
            {
                var main = Camera.main;
                if (main) main.TryGetComponent(out _camera);
            }
            if (!_camera) _camera = FindAnyObjectByType<CustomCameraController>();
            return _camera;
        }

        void ResetWindow()
        {
            _frames = _hitches = 0;
            _elapsed = _maxDt = _speedSum = 0f;
            _camSq = _cleanSq = _hullSq = _camHitchSq = _feelDegSum = 0d;
        }

        static float Rms(double sumSq, int n) => Mathf.Sqrt((float)(sumSq / n));

        /// <summary>
        /// The rotation from <paramref name="from"/> to <paramref name="to"/> as axis x degrees, the short way. Read
        /// from the vector part with atan2, not <c>ToAngleAxis</c>: its acos(w) cannot resolve a step under ~0.04
        /// degrees in float, which is the size of the jitter being measured.
        /// </summary>
        static Vector3 AngularStep(Quaternion from, Quaternion to)
        {
            Quaternion d = to * Quaternion.Inverse(from);
            if (d.w < 0f) d = new Quaternion(-d.x, -d.y, -d.z, -d.w);
            var v = new Vector3(d.x, d.y, d.z);
            float s = v.magnitude;
            if (!(s > 1e-12f)) return Vector3.zero;
            return v * (2f * Mathf.Atan2(s, d.w) * Mathf.Rad2Deg / s);
        }

        void OnGUI()
        {
            if (!onScreenReadout || string.IsNullOrEmpty(_lastLine)) return;
            _style ??= new GUIStyle(GUI.skin.label) { fontSize = 14, wordWrap = true };
            GUI.Label(new Rect(10, 10, Screen.width - 20, 60), _lastLine, _style);
        }
    }
}
