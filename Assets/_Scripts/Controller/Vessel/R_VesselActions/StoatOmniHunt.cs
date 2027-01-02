using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's omni crystal ability, the LOOKOUT (Yash, 2026-12-10; plan: <c>Docs/Stoat/OMNI_HUNT_PLAN.md</c>; as
    /// built: <c>R_VesselActions/STOAT_OMNI_HUNT.md</c>). Taking an omni crystal:
    /// <list type="number">
    /// <item>leaves one SUPER-SHIELDED prism of the Stoat's domain where the crystal was (<see cref="StoatStone.Lay"/>);</item>
    /// <item>pulls the pilot's camera back to show the scene round the Stoat for up to
    /// <see cref="StoatOmniHuntConfigSO.ViewSeconds"/>, while the Stoat's own autopilot flies and presses nothing;</item>
    /// <item>lets the pilot move a reticle over anything the Neck Bite may hunt and press LT to start that bite, from any
    /// range in view;</item>
    /// <item>returns to the flight view when the seconds are over or LT starts the bite.</item>
    /// </list>
    ///
    /// <para><b>Nothing here decides what is hunted or what a bite does.</b> The prey rules, the lunge and the bite are
    /// the neck latch's (<see cref="StoatLatchExecutor"/>, its <c>Hunt</c> part): a creature dies by predation, a giant
    /// loses a bite at Charge 5, a rival only loses petals (PvP is petals only, LOCKED).</para>
    ///
    /// <para><b>Who does what.</b> The omni dispatch reaches every peer: every peer lays its own copy of the prism (as it
    /// lays the hole's stone) and lets go of the swing. Only the machine that simulates the hull goes further. For the
    /// person flying it there, the view goes up; nobody else's camera moves. For an AI seat there is no screen: it gets
    /// one bite on the best allowed prey ahead of it, through the same LT its latch presses.</para>
    ///
    /// <para><b>The pilot's input during the view is read from the devices directly</b> (the stick, LT, the pointer):
    /// the game's own input is paused for the autopilot, exactly as it is when a hull is handed to the AI anywhere else
    /// (<c>PilotControl.TrySetAIFlies</c>), so nothing the pilot does reaches the flight controls or the abilities.</para>
    ///
    /// <para>Added to the hull by <see cref="StoatOmniHuntByCrystalEffectSO"/> the first time the Stoat takes an omni
    /// crystal, beside the latch executor. It holds no serialized state: every number is the effect's config.</para>
    /// </summary>
    public sealed class StoatOmniHunt : MonoBehaviour
    {
        static readonly InputEvents[] s_inputEvents = (InputEvents[])System.Enum.GetValues(typeof(InputEvents));
        static readonly List<ShipActionSO> s_bindScratch = new();
        // The one view this machine can have up: its own pilot's.
        static StoatOmniHunt s_localView;

        /// <summary>True while the Lookout's view is up on this machine for <paramref name="status"/>'s hull. The swing
        /// reads it so its autopilot places no hole while the view's autopilot flies.</summary>
        public static bool ViewUpFor(IVesselStatus status) =>
            s_localView && s_localView._viewUp && status != null && ReferenceEquals(s_localView._status, status);

        StoatOmniHuntConfigSO _config;
        IVesselStatus _status;
        StoatLatchExecutor _latch;
        StoatSlingExecutor _sling;

        // the view (the pilot's machine)
        bool _viewUp;
        float _viewStartedAt;
        Vector3 _heldForward, _heldUp;
        Vector2 _reticle;
        Vector2 _reticleVelocity;
        bool _pointerAims;
        CustomCameraController _cam;
        float _camBlendBefore;
        float _restoreBlendAt = float.PositiveInfinity;
        bool _hadPick;

        // the autopilot hand-over
        bool _handedOver, _pilotWasEnabled, _inputWasPaused;
        readonly List<ShipActionSO> _suppressed = new();

        // an AI Stoat's one bite
        float _aiBiteAt = float.PositiveInfinity;

        // the rings
        readonly List<StoatLatchExecutor.HuntMark> _marks = new();
        readonly List<StoatLatchRing> _markRings = new();
        StoatLatchRing _pickRing;
        StoatOmniHuntReticle _reticleRing;

        /// <summary>True while the pulled-back view is up (the pilot's machine).</summary>
        public bool IsViewUp => _viewUp;
        /// <summary>The view's time left, 1 at the pickup to 0 at the end; 0 with no view.</summary>
        public float Left01 => _viewUp && _config ? StoatOmniHuntMath.Left01(Time.time - _viewStartedAt, _config.ViewSeconds) : 0f;

        bool SimulatesHull => _status != null && MantaStingActionExecutor.IsSimAuthority(_status);

        /// <summary>The person flying this hull on this machine. The view's own autopilot does not count against them.</summary>
        bool IsLocalHumanPilot => _status != null && _status.Player != null && _status.IsLocalUser && !_status.IsInitializedAsAI &&
                                  (_handedOver || !(_status.AIPilot && _status.AutoPilotEnabled));

        // ------------------------------------------------------------------ the crystal (every peer)

        /// <summary>
        /// An omni crystal was taken at <paramref name="at"/>. Every peer runs it (the omni dispatch): the prism is laid
        /// and the swing lets go everywhere; the view, or an AI's one bite, starts only where the hull is simulated.
        /// </summary>
        public void OnOmniCrystal(StoatOmniHuntConfigSO config, IVesselStatus status, StoatLatchExecutor latch, Vector3 at)
        {
            if (!config || status == null || !latch) return;
            if (!ReferenceEquals(_status, status)) CloseView(bite: false);
            _config = config;
            _status = status;
            _latch = latch;
            if (!_sling && latch.TryGetComponent<ActionExecutorRegistry>(out var registry)) _sling = registry.Get<StoatSlingExecutor>();

            LayPrism(at);
            latch.LetGoOfSwingForHunt();
            if (status.Player == null || !SimulatesHull) return;

            if (_viewUp)
            {
                if (config.RestartOnSecondCrystal) _viewStartedAt = Time.time;
                return;
            }
            // A lunge in flight keeps the hull: this crystal's prism is laid and that is all.
            if (latch.IsLunging) return;
            if (IsLocalHumanPilot) OpenView();
            else if (config.AiBites && latch.Config) _aiBiteAt = Time.time + latch.Config.AiNoticeSeconds;
        }

        /// <summary>One super-shielded prism where the crystal was: the hole's stone, by the hole's size rule, with the
        /// top shield at every Mass level.</summary>
        void LayPrism(Vector3 at)
        {
            var hull = _status.Transform;
            var slingConfig = _sling ? _sling.Config : null;
            float scale = _config.PrismUsesStoneScale && slingConfig
                ? StoatSlingMath.StoneScale(slingConfig.MassPetals(_status), slingConfig.StoneScaleAtZero, slingConfig.StoneScalePerPetal,
                    slingConfig.StoneScaleMin, slingConfig.StoneScaleMax)
                : _config.PrismScale;
            // It is always super-shielded, so the stone rule's size takes the super stone's own scale (the hole's Mass 5 stone does too).
            if (_config.PrismUsesStoneScale && slingConfig) scale *= slingConfig.SuperStoneScale;
            // The stone's base size from the sling; a hull with no sling falls back to its trail prism.
            Vector3 baseScale = slingConfig ? slingConfig.StoneBaseScale : _status.VesselPrismController.TrailBaseScale;
            var prism = StoatStone.Lay(_status, at, hull ? hull.rotation : Quaternion.identity, baseScale, scale,
                SeedWallActionSO.ShieldMode.SuperShield);
            CSDebug.LogVerbose(CSLogChannel.BlackHole, prism ? $"[Stoat] lookout: prism laid x{scale:F1}" : "[Stoat] lookout: the prism spawn was refused");
        }

        // ------------------------------------------------------------------ the view (the pilot's machine)

        void OpenView()
        {
            var manager = CameraManager.Instance;
            _cam = manager ? manager.GetActiveController() as CustomCameraController : null;
            var hull = _status.Transform;
            if (!_cam || !_cam.Camera || !hull) return;   // no camera to pull back: the prism is the whole effect

            _viewUp = true;
            s_localView = this;
            _viewStartedAt = Time.time;
            _reticle = Vector2.zero;
            _reticleVelocity = Vector2.zero;
            _pointerAims = false;
            _hadPick = false;
            var camT = _cam.Camera.transform;
            _heldForward = camT.forward;
            _heldUp = camT.up;
            if (!float.IsPositiveInfinity(_restoreBlendAt)) _restoreBlendAt = float.PositiveInfinity;
            else _camBlendBefore = _cam.SpectateBlendSeconds;
            _cam.SpectateBlendSeconds = _config.ZoomOutSeconds;

            _latch.SetHuntView(true);
            HandToAutopilot();
            PlayOneShot(_config.OpenEvent, hull.position);
            CSDebug.LogVerbose(CSLogChannel.BlackHole, "[Stoat] lookout: view up");
        }

        /// <summary>The view comes down: the camera eases back, the rings go, the pilot has the controls again.</summary>
        void CloseView(bool bite)
        {
            if (!_viewUp) return;
            _viewUp = false;
            if (s_localView == this) s_localView = null;
            HideRings();
            if (_cam)
            {
                _cam.SpectateBlendSeconds = _config ? _config.ZoomInSeconds : _camBlendBefore;
                _cam.Spectate = null;
                _restoreBlendAt = Time.time + (_config ? _config.ZoomInSeconds : 0f);
            }
            ReturnFromAutopilot();
            if (_latch) _latch.SetHuntView(false);
            var hull = _status?.Transform;
            if (_config && hull) PlayOneShot(_config.CloseEvent, hull.position);
            CSDebug.LogVerbose(CSLogChannel.BlackHole, bite ? "[Stoat] lookout: view down, the bite starts" : "[Stoat] lookout: view down");
        }

        /// <summary>
        /// The Stoat's own autopilot takes the stick for the view, the way a hull is handed to the AI everywhere else:
        /// the pilot's input is paused and the autopilot started. It presses nothing: every bound ability is off its
        /// cycler for the view (the latch and the swing hold back their own autopilot presses themselves).
        /// </summary>
        void HandToAutopilot()
        {
            var pilot = _status.AIPilot;
            if (!pilot) return;   // no autopilot on this hull: the pilot keeps flying and still gets the view
            _handedOver = true;
            _pilotWasEnabled = pilot.enabled;
            pilot.enabled = true;
            _suppressed.Clear();
            var handler = _status.ActionHandler;
            if (handler)
            {
                for (int i = 0; i < s_inputEvents.Length; i++)
                {
                    s_bindScratch.Clear();
                    handler.CollectBoundActions(s_inputEvents[i], s_bindScratch);
                    for (int k = 0; k < s_bindScratch.Count; k++)
                    {
                        var action = s_bindScratch[k];
                        if (!action || _suppressed.Contains(action)) continue;
                        _suppressed.Add(action);
                        pilot.SetAbilityCycleSuppressed(action, true);
                    }
                }
                s_bindScratch.Clear();
                handler.ReleaseHeldInputs();
            }
            var input = _status.InputStatus;
            _inputWasPaused = input != null && input.Paused;
            var controller = _status.InputController;
            if (controller) controller.SetPause(true);
            _status.Vessel?.ToggleAIPilot(true);
        }

        void ReturnFromAutopilot()
        {
            if (!_handedOver) return;
            _handedOver = false;
            if (_status == null) return;
            var pilot = _status.AIPilot;
            if (pilot)
            {
                _status.Vessel?.ToggleAIPilot(false);
                for (int i = 0; i < _suppressed.Count; i++) pilot.SetAbilityCycleSuppressed(_suppressed[i], false);
                pilot.enabled = _pilotWasEnabled;
            }
            _suppressed.Clear();
            var handler = _status.ActionHandler;
            if (handler) handler.ReleaseHeldInputs();
            if (_status.Player == null) return;
            var controller = _status.InputController;
            if (controller && !_inputWasPaused) controller.SetPause(false);
        }

        // ------------------------------------------------------------------ the frame

        void Update()
        {
            if (_cam && Time.time >= _restoreBlendAt)
            {
                _cam.SpectateBlendSeconds = _camBlendBefore;
                _restoreBlendAt = float.PositiveInfinity;
            }
            if (_config == null || _status == null) return;
            if (_viewUp) StepView();
            else if (Time.time >= _aiBiteAt) AiBite();
        }

        void StepView()
        {
            var hull = _status.Transform;
            if (_status.Player == null || !hull || !_latch || !_cam || !_cam.Camera || !_cam.isActiveAndEnabled ||
                !SimulatesHull || StoatOmniHuntMath.ViewOver(Time.time - _viewStartedAt, _config.ViewSeconds))
            {
                CloseView(bite: false);
                return;
            }

            // The camera: behind and above the Stoat on the heading it held at the pickup, looking at the Stoat.
            if (!_config.HoldHeading)
            {
                _heldForward = hull.forward;
                _heldUp = hull.up;
            }
            StoatOmniHuntMath.CameraPose(hull.position, _heldForward, _heldUp, _config.ViewDistance, _config.ViewPitchDegrees,
                out var pose, out var lookAt);
            _cam.Spectate = new CustomCameraController.SpectateView { Position = pose, LookAt = lookAt, Up = _heldUp };

            // The reticle, and the ray it points along from where the camera really is this frame.
            var cam = _cam.Camera;
            var camT = cam.transform;
            float tanHalf = Mathf.Tan(0.5f * cam.fieldOfView * Mathf.Deg2Rad), aspect = cam.aspect;
            Vector3 eye = camT.position;
            Quaternion look = camT.rotation;
            bool bitePressed = ReadPilot(aspect, eye, look, tanHalf);
            Vector3 aim = StoatOmniHuntMath.ReticleDirection(_reticle, look, tanHalf);

            // Everything the hunt offers on screen, then the one under the reticle (the latch's aim is the second pass).
            _marks.Clear();
            _latch.HuntAim(eye, camT.forward, StoatOmniHuntMath.CosScreenCorner(tanHalf, aspect), _config.HuntMaxRange, _marks);
            StoatLatchExecutor.HuntMark pick = default;
            bool picked = _latch.HuntAim(eye, aim, _config.CosReticleCone, _config.HuntMaxRange, null) &&
                          _latch.TryGetHuntLock(out pick) &&
                          StoatOmniHuntMath.OnScreen(eye, look, tanHalf, aspect, pick.Point);
            if (!picked) pick = default;
            DrawRings(eye, look, camT.forward, camT.up, tanHalf, aspect, aim, picked, pick);
            if (picked && !_hadPick) PlayOneShot(_config.PickEvent, pick.Point);
            _hadPick = picked;

            if (!bitePressed || !picked) return;
            float seconds = StoatOmniHuntMath.LungeSeconds((pick.Point - hull.position).magnitude, _latch.Config.JumpSpeed,
                _config.HuntJumpSlackSeconds, _config.HuntJumpMaxSeconds);
            CloseView(bite: true);
            // The view's second pass left the latch's aim on the pick; the lunge and the bite are the latch's own.
            _latch.HuntAim(eye, aim, _config.CosReticleCone, _config.HuntMaxRange, null);
            _latch.HuntLunge(seconds, _config.IgnoreLatchCooldown);
        }

        /// <summary>
        /// The pilot's hands during the view, read from the devices (the game's input is paused for the autopilot): the
        /// aiming stick moves the reticle, a pointer that moves or touches places it, and LT (Left Shift on a keyboard, a
        /// click, the end of a touch) is the bite. Returns true on the frame the bite is pressed.
        /// </summary>
        bool ReadPilot(float aspect, Vector3 eye, Quaternion look, float tanHalf)
        {
            Vector2 stick = Vector2.zero;
            bool bite = false;
            var pad = Gamepad.current;
            if (pad != null)
            {
                stick += (_config.LeftStickAims ? pad.leftStick : pad.rightStick).ReadValue();
                bite |= pad.leftTrigger.wasPressedThisFrame;
            }
            var keys = Keyboard.current;
            if (keys != null)
            {
                if (keys.leftArrowKey.isPressed) stick.x -= 1f;
                if (keys.rightArrowKey.isPressed) stick.x += 1f;
                if (keys.downArrowKey.isPressed) stick.y -= 1f;
                if (keys.upArrowKey.isPressed) stick.y += 1f;
                bite |= keys.leftShiftKey.wasPressedThisFrame;
            }
            StepReticle(stick, aspect, eye, look, tanHalf);

            var touch = Touchscreen.current;
            bool touching = touch != null && touch.primaryTouch.press.isPressed;
            if (touching)
                PlaceReticle(touch.primaryTouch.position.ReadValue(), aspect);
            else if (touch != null && touch.primaryTouch.press.wasReleasedThisFrame)
                bite = true;
            var mouse = Mouse.current;
            if (mouse != null && !touching)
            {
                if (mouse.delta.ReadValue().sqrMagnitude > 0f) PlaceReticle(mouse.position.ReadValue(), aspect);
                bite |= mouse.leftButton.wasPressedThisFrame;
            }
            return bite;
        }

        void PlaceReticle(Vector2 pixel, float aspect)
        {
            _reticle = StoatOmniHuntMath.ClampReticle(StoatOmniHuntMath.PixelToReticle(pixel, Screen.width, Screen.height),
                aspect, _config.ReticleMargin);
            _reticleVelocity = Vector2.zero;
            _pointerAims = true;   // a pointer points by itself: the aim help would pull the reticle off it
        }

        /// <summary>
        /// The stick's (or the arrow keys') move of the reticle: a dead zone, a curve so a small tilt is slow, a speed that
        /// eases in and out, and the aim help. Near the nearest allowed prey on screen (last frame's marks, placed where
        /// they are on screen now) the reticle slows; with the stick at rest or pushed toward that prey it eases onto it
        /// and follows it; pushed across or away it is let go.
        /// </summary>
        void StepReticle(Vector2 stick, float aspect, Vector3 eye, Quaternion look, float tanHalf)
        {
            float dt = Time.unscaledDeltaTime;
            Vector2 wanted = StoatOmniHuntMath.ReticleVelocity(stick, _config.AimDeadZone, _config.AimCurve, _config.ReticleSpeed);
            if (wanted.sqrMagnitude > 0f) _pointerAims = false;

            bool near = false;
            Vector2 prey = default;
            float hold = 0f, share = 1f;
            if (_config.AimAssist && !_pointerAims)
            {
                float best = _config.AssistRadius;
                for (int i = 0; i < _marks.Count; i++)
                {
                    if (!StoatOmniHuntMath.WorldToReticle(eye, look, tanHalf, _marks[i].Point, out var at)) continue;
                    float distance = (at - _reticle).magnitude;
                    if (distance > best) continue;
                    best = distance;
                    prey = at;
                    near = true;
                }
                if (near)
                {
                    hold = StoatOmniHuntMath.AssistHold(prey - _reticle, wanted, _config.AssistRadius);
                    share = StoatOmniHuntMath.AssistSpeedShare(best, _config.AssistRadius, _config.AssistSlow, hold);
                }
            }

            _reticleVelocity = StoatOmniHuntMath.SmoothVelocity(_reticleVelocity, wanted * share, dt, _config.ReticleSmoothSeconds);
            _reticle = StoatOmniHuntMath.MoveReticle(_reticle, _reticleVelocity, dt, aspect, _config.ReticleMargin);
            if (near)
                _reticle = StoatOmniHuntMath.ClampReticle(
                    StoatOmniHuntMath.AssistPull(_reticle, prey, hold, dt, _config.AssistEaseSeconds), aspect, _config.ReticleMargin);
        }

        // ------------------------------------------------------------------ an AI Stoat's one bite

        /// <summary>
        /// An AI seat has no screen: after the notice time its latch already uses, it bites the best allowed prey ahead
        /// of its nose inside the hunt's range, through the same replicated LT its latch presses. Belief only; nothing
        /// here touches its stick. The hull's simulating machine only.
        /// </summary>
        void AiBite()
        {
            _aiBiteAt = float.PositiveInfinity;
            var hull = _status.Transform;
            if (_status.Player == null || !hull || !_latch || !SimulatesHull || _latch.IsLunging) return;
            if (!_latch.HuntAim(hull.position, hull.forward, _config.CosAiCone, _config.HuntMaxRange, null)) return;
            if (!_latch.TryGetHuntLock(out var prey)) return;
            float seconds = StoatOmniHuntMath.LungeSeconds((prey.Point - hull.position).magnitude, _latch.Config.JumpSpeed,
                _config.HuntJumpSlackSeconds, _config.HuntJumpMaxSeconds);
            _latch.HuntPressReplicated(seconds, _config.IgnoreLatchCooldown);
        }

        // ------------------------------------------------------------------ the rings (the pilot's machine)

        /// <summary>
        /// A faint ring on every allowed prey the screen shows, a bright turning ring on the one under the reticle, and
        /// the reticle itself with its draining arc. Domain colour on a creature or a giant, the danger colour on a
        /// rival, both from the worn colour set (LOCKED). No ring is drawn smaller than the config's least screen size,
        /// so a small creature a long way off can still be found.
        /// </summary>
        void DrawRings(Vector3 eye, Quaternion look, Vector3 viewForward, Vector3 viewUp, float tanHalf, float aspect,
                       Vector3 aim, bool picked, StoatLatchExecutor.HuntMark pick)
        {
            var latchConfig = _latch.Config;
            var material = latchConfig ? latchConfig.RingMaterial : null;
            if (!material) return;
            var set = PrismLit.ColorSet;
            Color own = set ? set.GetDomainSignalColor(_status.Domain) : Color.white;
            Color danger = set ? set.GetDangerSignalColor() : Color.white;
            float tube = latchConfig.RingTube, dt = Time.unscaledDeltaTime;

            int used = 0;
            for (int i = 0; i < _marks.Count; i++)
            {
                var mark = _marks[i];
                if (picked && mark.Prey == pick.Prey && (mark.Point - pick.Point).sqrMagnitude < 1f) continue;
                if (!StoatOmniHuntMath.OnScreen(eye, look, tanHalf, aspect, mark.Point)) continue;
                if (used == _markRings.Count) _markRings.Add(new StoatLatchRing(material));
                Color colour = mark.Prey == StoatLatchMath.Prey.Rival ? danger : own;
                colour.a = _config.MarkAlpha;
                float radius = StoatOmniHuntMath.SeenRadius(mark.Radius, (mark.Point - eye).magnitude, tanHalf, _config.MarkMinScreenRadius);
                _markRings[used++].Show(mark.Point, viewForward, viewUp, radius, tube, colour, false, latchConfig.RingDashes, 0f, dt);
            }
            for (int i = used; i < _markRings.Count; i++) _markRings[i].Hide();

            float reticleDistance = _config.ViewDistance;
            if (picked)
            {
                _pickRing ??= new StoatLatchRing(material);
                Color colour = pick.Prey == StoatLatchMath.Prey.Rival ? danger : own;
                colour.a = latchConfig.RingAlpha;
                reticleDistance = (pick.Point - eye).magnitude;
                float radius = StoatOmniHuntMath.SeenRadius(pick.Radius, reticleDistance, tanHalf, _config.MarkMinScreenRadius) * _config.PickScale;
                _pickRing.Show(pick.Point, viewForward, viewUp, radius, tube, colour, false, latchConfig.RingDashes, _config.PickSpinDegrees, dt);
            }
            else _pickRing?.Hide();

            _reticleRing ??= new StoatOmniHuntReticle(material);
            Color reticleColour = own;
            reticleColour.a = _config.ReticleAlpha;
            _reticleRing.Show(eye + aim * reticleDistance, viewForward, viewUp,
                StoatOmniHuntMath.ScreenRadius(reticleDistance, tanHalf, _config.ReticleScreenRadius), _config.ReticleTube,
                reticleColour, StoatOmniHuntMath.Left01(Time.time - _viewStartedAt, _config.ViewSeconds));
        }

        void HideRings()
        {
            for (int i = 0; i < _markRings.Count; i++) _markRings[i].Hide();
            _pickRing?.Hide();
            _reticleRing?.Hide();
        }

        void PlayOneShot(EventReference reference, Vector3 at)
        {
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlayVesselSFXEvent(reference, at, _status);
        }

        // A vessel swap, a despawn or the round's end brings the view down and gives the pilot the controls back.
        void OnDisable()
        {
            CloseView(bite: false);
            _aiBiteAt = float.PositiveInfinity;
            if (_cam && !float.IsPositiveInfinity(_restoreBlendAt))
            {
                _cam.SpectateBlendSeconds = _camBlendBefore;
                _restoreBlendAt = float.PositiveInfinity;
            }
        }

        void OnDestroy()
        {
            for (int i = 0; i < _markRings.Count; i++) _markRings[i].Dispose();
            _markRings.Clear();
            _pickRing?.Dispose();
            _reticleRing?.Dispose();
            _pickRing = null;
            _reticleRing = null;
        }
    }
}
