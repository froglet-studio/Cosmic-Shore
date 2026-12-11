using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Desktop mouse + keyboard flight for the fleet's ONE-THUMB vessels — the hulls whose
    /// transformer sets <c>IsSingleStickControls</c> and therefore steers off
    /// <c>EasedLeftJoystickPosition</c> alone: Sparrow, Serpent, Grizzly, Termite, Falcon,
    /// Shrike (<see cref="SingleStickVesselTransformer"/>) and Scarab
    /// (<see cref="ScarabVesselTransformer"/>).
    ///
    /// <para><b>Why these vessels need their own desktop scheme.</b> The desktop default,
    /// <see cref="KeyboardInputStrategy"/>, is a DUAL-stick layout: two digital sticks mixed
    /// through <see cref="DualStickMix"/> into yaw / pitch / speed / roll. A one-thumb vessel
    /// reads none of that mix — it reads the left stick's raw deflection — so on those hulls the
    /// entire right hand (P / ; / L / ') is dead keys, and the only steering left is four digital
    /// WASD directions with no magnitude between "centred" and "hard over". That is playable and
    /// it is not aiming, which is a problem on the vessel the shooter genre is built on.</para>
    ///
    /// <para><b>The mouse is the thumb.</b> The mouse hands us a DELTA and the vessel wants a
    /// POSITION, so the delta is integrated into a virtual stick clamped to the unit circle
    /// (<see cref="MouseVirtualStick"/>). Near centre a spring stands in for the one a physical
    /// stick has and a mouse does not, so mouse SPEED is turn rate and letting go straightens the
    /// vessel out; out at the rim the spring is dead, so a committed sweep parks the stick in the
    /// HOLD ANNULUS and the vessel keeps turning with the mouse dead still. That second regime is
    /// the whole reason this is flyable: under a pure spring, holding a hard turn costs
    /// <c>spring / gain</c> px/s forever, which is hundreds of pixels of desk per 180°. Feel lives
    /// entirely in <see cref="MouseFlightConfigSO"/> (<c>Resources/MouseFlightConfig</c>) — never
    /// in code and never per-vessel.</para>
    ///
    /// <para>Because those two regimes fly completely differently and nothing else on screen
    /// distinguishes them, the stick is DRAWN: <see cref="MouseFlightWidget"/> is reported to
    /// every frame this strategy owns the input, and stops being reported to the moment it does
    /// not.</para>
    ///
    /// <para><b>The buttons mirror the PAD, not the keyboard</b>, because a one-thumb vessel's
    /// abilities are authored against the pad and the pad's naming is what
    /// <c>InputHintBindingMap</c> and the ability lockup's control chips already speak:
    /// <list type="table">
    /// <item><term>Mouse move</term><description>the single stick — pitch, yaw, and the bank into
    /// the turn the transformer derives from it</description></item>
    /// <item><term>WASD</term><description>the same stick, digitally, added to the mouse's
    /// deflection - see <see cref="KeyboardStick"/></description></item>
    /// <item><term>LMB <i>or</i> Right Shift</term><description>the RIGHT trigger side
    /// (<c>RightStickAction</c> / <c>OnlyRightStickAction</c> / <c>BothSticksAction</c> +
    /// <c>RightTriggerAnalog</c>) — the Sparrow's guns, the Scarab's throttle</description></item>
    /// <item><term>RMB <i>or</i> Left Shift</term><description>the LEFT trigger side — the
    /// Sparrow's skybursts, the Scarab's drift</description></item>
    /// <item><term>Space</term><description><c>Button1Action</c> (pad A)</description></item>
    /// <item><term>T</term><description><c>Button2Action</c> (pad B; R until 2026-10-14, now the studio's reset)</description></item>
    /// <item><term>Q <i>or</i> MMB</term><description><c>Button3Action</c> (pad X)</description></item>
    /// <item><term>E</term><description><c>PayloadAction</c> (pad RB) + the manual-throttle channel</description></item>
    /// </list>
    /// The keys sit in the <b>QWERT + Space</b> cluster so one resting left hand reaches every one
    /// of them without leaving the mouse, and they are assigned in REVERSE priority order: the two
    /// mouse buttons carry the highest-priority abilities, Space the next, T the one after. Q is
    /// last and no one-thumb vessel binds it today. <c>KeyboardInputStrategy</c> was moved to the
    /// same three keys rather than left on B/N — there is ONE <c>keyboardLabel</c> per control, so
    /// two desktop schemes binding different keys would make the chip confidently wrong for one of
    /// them, which is the failure the derived-chip design exists to prevent.
    /// The shift keys are kept alongside the mouse buttons on purpose. They cost nothing (this
    /// scheme frees the whole right hand), they preserve the muscle memory of the keyboard
    /// scheme, and — the load-bearing reason — <c>InputHintBindingMap</c> maps the trigger sides
    /// to <c>KeyLeftShift</c>/<c>KeyRightShift</c> on keyboard, so every ability lockup chip on a
    /// one-thumb HUD keeps naming a control that genuinely fires it. A mouse-button glyph would
    /// need that map to answer "which of two controls do I label", which it has no way to decide
    /// today; a truthful label now beats an ambiguous one later.</para>
    ///
    /// <para>Both sources per side are OR'd into ONE boolean before edge detection. Two
    /// independent edge detectors on one logical trigger raise a release the moment either source
    /// lets go while the other is still held, which reads as the ability dropping out under your
    /// finger.</para>
    ///
    /// <para><b>There is no opt-out gesture</b>, and the first version's Escape-to-disengage was
    /// removed rather than kept: Escape is already the fullscreen toggle in
    /// <c>InputController.Update</c> and the reflexive "give me my cursor back" key in the
    /// Editor, so one press turned the scheme off for the whole session with nothing on screen to
    /// say so. It was redundant anyway — the cursor is released on pause and on every strategy
    /// hand-over. Every reason the scheme declines to engage is reported by
    /// <see cref="MouseFlightDiagnostics"/>, because its failure mode is silence: a one-thumb
    /// vessel still flies on WASD and still fires every ability off the same keys, so "not
    /// engaged" and "broken" look the same to a playtester.</para>
    /// </summary>
    public sealed class SingleStickMouseInputStrategy : BaseInputStrategy
    {
        /// <summary>
        /// What this scheme publishes for the two axes it does not have. A one-thumb vessel reads
        /// neither — <c>SingleStickVesselTransformer.ComputeThrottleTarget</c> ignores
        /// XDiff entirely (full throttle is implicit) and roll is the bank the transformer derives
        /// from the stick's own x — so the honest value is the NEUTRAL one every other strategy
        /// publishes with no throttle or roll axis deflected. Publishing full throttle (1) instead
        /// would make this scheme raise <c>FullSpeedStraightAction</c> on a hull where the pad
        /// never does, and a gesture that fires on one device and not another for the same vessel
        /// is worse than a gesture that fires on neither.
        ///
        /// <para>It also makes the InvertThrottle setting a genuine no-op here rather than a
        /// silently broken one: 0.5 is its own mirror image, so there is nothing to invert and
        /// nothing that can disagree with what the vessel actually does.</para>
        /// </summary>
        const float NeutralThrottle = 0.5f;

        Vector2 stick;

        /// <summary>The flown hull AIMS with its right stick (<c>IVesselStatus.AimsWithRightStick</c>, the Stoat's hole
        /// reticle): the mouse then drives the RIGHT stick and WASD alone flies, because a mouse is far better at placing
        /// a point than four keys are. Every other one-thumb hull leaves this off and the mouse is the flight stick.</summary>
        public bool MouseAims { get; set; }

        /// <summary>Seconds the stick has been continuously out past the hold band's inner edge —
        /// the dwell that separates a flick from a committed hold. Owned here, advanced by
        /// <see cref="MouseVirtualStick.Step"/>.</summary>
        float holdDwell;

        bool prevLeftActive;
        bool prevRightActive;
        bool prevButton1;
        bool prevButton2;
        bool prevButton3;
        bool prevButton4;
        bool prevPayload;

        bool fullSpeedStraightEffectsStarted;
        bool minimumSpeedStraightEffectsStarted;

        // Engaged-but-deaf detection - see ReportIfMouseIsSilent.
        float activeSince;
        bool sawMouseMovement;

        static MouseFlightConfigSO Config => MouseFlightConfigSO.Instance;

        public override void Initialize(IInputStatus inputStatus)
        {
            base.Initialize(inputStatus);
            ResetInput();
            ResetStrategyState();
        }

        public override void OnStrategyActivated()
        {
            base.OnStrategyActivated();
            inputStatus.ActiveInputDevice = InputDeviceType.MouseKeyboard;
            ResetInput();
            ResetStrategyState();
            LockCursor(true);
            activeSince = Time.unscaledTime;
            sawMouseMovement = false;

            // No delta to drain here, unlike DualMouseInputStrategy: Mouse.delta is reset by the
            // Input System every update, so it only ever holds THIS frame's movement. The stick
            // itself starts centred (ResetStrategyState above), so nothing the pointer did while
            // another strategy owned it can carry in.

            // Snapshot the live button state so a control already held at hand-over cannot raise a
            // press edge for something the player did before they were flying. (The engagement
            // gesture itself is a click RELEASE — see InputController — so this is belt and
            // braces rather than the primary guard: snapshotting a HELD button would otherwise
            // arm a release with no matching press, which is the same asymmetry it exists to
            // prevent.)
            SnapshotButtons();
        }

        public override void OnStrategyDeactivated()
        {
            ReleaseHeldControls();
            LockCursor(false);
            ResetInput();
            ResetStrategyState();
            MouseFlightWidget.Hide();
        }

        public override void OnPaused()
        {
            ReleaseHeldControls();
            LockCursor(false);
            stick = Vector2.zero;
            holdDwell = 0f;
            MouseFlightWidget.Hide();
            inputStatus.LeftTriggerAnalog = 0f;
            inputStatus.RightTriggerAnalog = 0f;
        }

        public override void OnResumed()
        {
            base.OnResumed();
            LockCursor(true);
            SnapshotButtons();
        }

        public override void ProcessInput()
        {
            var mouse = Mouse.current;
            var keyboard = Keyboard.current;
            if (mouse == null) return;

            var pixelDelta = mouse.delta.ReadValue();
            ReportIfMouseIsSilent(pixelDelta);

            UpdateStick(pixelDelta);
            ProcessButtons(mouse, keyboard);
            Publish(KeyboardStick(keyboard), KeyboardRightStick(keyboard));
            PerformSpeedAndDirectionalEffects();

            // DEAD LAST, and isolated. Everything above is flight input; everything here is a
            // picture OF that input, and a picture must never be able to take down the thing it
            // draws - the same doctrine ImpactorBase.RunEffectIsolated applies to effect
            // dispatch. It was originally called from the middle of Publish(), where any throw
            // would have silently skipped every remaining input write and left the vessel dead
            // with the widget still on screen.
            DrawWidget();
            WatchForDeadFlight(pixelDelta);
            ReportFlightState(pixelDelta);
        }

        /// <summary>
        /// The scheme has three ways to read as "the mouse does nothing" and they are
        /// indistinguishable from the cockpit - no delta arriving, a stick that will not
        /// accumulate, or a deflection too small to leave the dead zone. This walks the chain and
        /// says which link is dead, ONCE, as a WARNING with no channel to enable first.
        ///
        /// <para>Channel-gating it was the mistake: a diagnostic that has to be switched on
        /// before it will describe a fault is a diagnostic nobody has when the fault happens. The
        /// scheme's refusals (<see cref="MouseFlightDiagnostics"/>) are warnings for the same
        /// reason. It reports at most once per activation and goes permanently quiet the moment
        /// the vessel receives a non-zero stick, so a working scheme is silent.</para>
        ///
        /// <para>The mouse BUTTONS are read from a different control than the delta, so "the
        /// buttons work but the ship will not turn" is a real and specific state rather than a
        /// contradiction - and it is the one this exists to name.</para>
        /// </summary>
        void WatchForDeadFlight(Vector2 pixelDelta)
        {
            if (deadFlightReported) return;

            deltaPixelsSinceActive += pixelDelta.magnitude;

            // The MOUSE's deflection, not the published one: WASD steering the vessel says nothing
            // about whether the mouse can, and a dead mouse is still worth naming.
            if (mouseDeflection.sqrMagnitude > 0f)
            {
                deadFlightReported = true;      // the mouse is steering - say nothing, ever
                return;
            }

            if (Time.unscaledTime - activeSince < DeadFlightWatchSeconds) return;
            deadFlightReported = true;

            var config = Config;
            float deadZonePixels = config.DeadZone / config.StickUnitsPerPixel;

            if (deltaPixelsSinceActive <= 0f)
            {
                CSDebug.LogWarning(
                    $"[MouseFlight] Active for {DeadFlightWatchSeconds:F0}s and " +
                    "Mouse.current.delta has read EXACTLY ZERO the whole time, so the virtual " +
                    "stick cannot deflect and the vessel cannot turn. Mouse BUTTONS come from " +
                    "different controls and are unaffected, which is why this reads as the mouse " +
                    "half-working. Check the Input System's Update Mode (a project set to " +
                    "'Process Events In Fixed Update' delivers no delta to Update - this project " +
                    "ships NO InputSystem settings asset, so it is on the package default) and " +
                    "that the Game view has focus with the cursor captured.");
            }
            else if (deltaPixelsSinceActive < deadZonePixels)
            {
                CSDebug.LogWarning(
                    $"[MouseFlight] Only {deltaPixelsSinceActive:F1} px of mouse movement reached " +
                    $"the scheme in {DeadFlightWatchSeconds:F0}s, under the {deadZonePixels:F1} px " +
                    "dead zone, so the published stick is still exactly centred. The delta is " +
                    "arriving but at a tiny fraction of the real movement - suspect a pointer " +
                    "scale/DPI issue rather than the flight model.");
            }
            else
            {
                CSDebug.LogWarning(
                    $"[MouseFlight] {deltaPixelsSinceActive:F0} px of mouse movement reached the " +
                    $"scheme in {DeadFlightWatchSeconds:F0}s - far past the {deadZonePixels:F1} px " +
                    "dead zone - and the published stick is STILL exactly centred, so the " +
                    "integrator is not accumulating. Live config: gain " +
                    $"{config.StickUnitsPerPixel}, spring {config.SpringPerSecond}, dead zone " +
                    $"{config.DeadZone}, annulus [{config.HoldInnerRadius}, " +
                    $"{config.HoldOuterRadius}]. A holdOuterRadius of 0 kills the spring " +
                    "everywhere and a gain of 0.0001 is the clamp floor - either means " +
                    "Resources/MouseFlightConfig did not deserialize.");
            }
        }

        const float DeadFlightWatchSeconds = 3f;
        bool deadFlightReported;
        float deltaPixelsSinceActive;

        /// <summary>The deflection <see cref="Publish"/> last handed the vessel — what the widget
        /// draws and what the diagnostic reports, so all three can never disagree.</summary>
        Vector2 publishedDeflection;

        /// <summary>The mouse's share of <see cref="publishedDeflection"/>, before WASD is added -
        /// what <see cref="WatchForDeadFlight"/> asks about.</summary>
        Vector2 mouseDeflection;

        static bool widgetFaulted;

        /// <summary>
        /// The widget draws the stick BEFORE InvertY, so it always agrees with the hand on the
        /// mouse rather than with the pitch convention: pushing the mouse up moves the knob up
        /// whichever way the vessel then pitches.
        ///
        /// <para>One fault retires it for the session rather than throwing once per frame. The
        /// scheme has to keep flying without it: a HUD that cannot draw is a cosmetic bug, and a
        /// vessel that cannot turn is not.</para>
        /// </summary>
        void DrawWidget()
        {
            if (widgetFaulted) return;
            try
            {
                MouseFlightWidget.Report(publishedDeflection, Config);
            }
            catch (System.Exception e)
            {
                widgetFaulted = true;
                CSDebug.LogError(
                    "[MouseFlight] The stick widget faulted and has been switched off for this " +
                    "session; flight is unaffected. Set showWidget = false on " +
                    $"Resources/MouseFlightConfig to silence this permanently.\n{e}");
            }
        }

        /// <summary>
        /// One line a second on <see cref="CSLogChannel.MouseFlight"/> carrying every quantity
        /// between the device and the vessel. The scheme has three ways to read as "the mouse
        /// does nothing" - no delta arriving, a stick that will not accumulate, and a deflection
        /// the vessel ignores - and they are indistinguishable from the cockpit, so the numbers
        /// have to be askable rather than guessable. Toggle the channel in
        /// FrogletTools > Toolbox > Logging.
        /// </summary>
        void ReportFlightState(Vector2 pixelDelta)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.MouseFlight)) return;

            deltaPixelsThisSecond += pixelDelta.magnitude;
            if (Time.unscaledTime - lastFlightReport < 1f) return;

            float rate = deltaPixelsThisSecond / Mathf.Max(0.0001f, Time.unscaledTime - lastFlightReport);
            lastFlightReport = Time.unscaledTime;
            deltaPixelsThisSecond = 0f;

            var config = Config;
            float r = stick.magnitude;
            CSDebug.LogVerbose(CSLogChannel.MouseFlight,
                $"[MouseFlight] mouse {rate:F0} px/s | stick r={r:F3}" +
                (r >= config.HoldOuterRadius ? " (HELD)" : string.Empty) +
                $" | published r={publishedDeflection.magnitude:F3}" +
                $" | eased ({inputStatus.EasedLeftJoystickPosition.x:F3}, " +
                $"{inputStatus.EasedLeftJoystickPosition.y:F3})" +
                $" | gain {config.StickUnitsPerPixel} spring {config.SpringPerSecond} " +
                $"dead {config.DeadZone} annulus {config.HoldOuterRadius}");
        }

        float deltaPixelsThisSecond;
        float lastFlightReport;

        /// <summary>
        /// The scheme can fail in two ways that look identical on screen — never selected, or
        /// selected and reading nothing — and the first playtest could not tell them apart.
        /// <see cref="MouseFlightDiagnostics"/> reports the first; this reports the second, once,
        /// if the strategy has owned the input for a few seconds without a single non-zero mouse
        /// delta. A player who is flying necessarily moves the mouse, so silence that long means
        /// the device is not reaching us rather than that they sat still.
        /// </summary>
        void ReportIfMouseIsSilent(Vector2 pixelDelta)
        {
            if (sawMouseMovement) return;

            if (pixelDelta.sqrMagnitude > 0f)
            {
                sawMouseMovement = true;
                return;
            }

            if (Time.unscaledTime - activeSince < SilentMouseWarningSeconds) return;

            sawMouseMovement = true;   // report once, then stop asking
            CSDebug.LogWarning(
                "[MouseFlight] Engaged, but Mouse.current.delta has read exactly zero for " +
                $"{SilentMouseWarningSeconds:F0}s. The stick cannot deflect, so the vessel will " +
                "not turn. Check the Input System's Update Mode (a project set to " +
                "'Process Events In Fixed Update' delivers no delta to Update), and that the " +
                "Game view has focus with the cursor captured.");
        }

        const float SilentMouseWarningSeconds = 4f;

        // ------------------------------------------------------------------
        // The stick

        void UpdateStick(Vector2 pixelDelta)
        {
            var config = Config;
            // The STATE is kept un-snapped and the dead zone is applied at publish time - see
            // MouseVirtualStick's class doc on why zeroing the accumulator is a ratchet that
            // blocks slow mouse movement outright.
            stick = MouseVirtualStick.Step(stick, ref holdDwell, pixelDelta,
                                           config.StickUnitsPerPixel,
                                           config.SpringPerSecond,
                                           config.HoldInnerRadius,
                                           config.HoldOuterRadius,
                                           config.HoldEngageSeconds,
                                           Time.deltaTime);
        }

        // ------------------------------------------------------------------
        // Buttons

        void ProcessButtons(Mouse mouse, Keyboard keyboard)
        {
            bool space = keyboard != null && keyboard.spaceKey.isPressed;
            bool tKey = keyboard != null && keyboard.tKey.isPressed;
            bool qKey = keyboard != null && keyboard.qKey.isPressed;
            bool fKey = keyboard != null && keyboard.fKey.isPressed;
            bool eKey = keyboard != null && keyboard.eKey.isPressed;

            EdgeFire(space, ref prevButton1, InputEvents.Button1Action);
            EdgeFire(tKey, ref prevButton2, InputEvents.Button2Action);
            EdgeFire(qKey || mouse.middleButton.isPressed, ref prevButton3, InputEvents.Button3Action);
            EdgeFire(fKey, ref prevButton4, InputEvents.Button4Action);   // the pad's Y, as in KeyboardInputStrategy

            // E is the payload (the pad's RB), edge-detected like every other key so a release lost
            // to a device switch or pause is still sent; the manual-throttle channel rides the same
            // key, exactly as KeyboardInputStrategy wires it.
            EdgeFire(eKey, ref prevPayload, InputEvents.PayloadAction);
            inputStatus.Throttle = eKey ? 1f : 0f;

            // ONE boolean per side from BOTH sources — see the class doc on why two edge
            // detectors would drop an ability the moment either source released.
            bool leftActive = mouse.rightButton.isPressed
                              || (keyboard != null && keyboard.leftShiftKey.isPressed);
            bool rightActive = mouse.leftButton.isPressed
                               || (keyboard != null && keyboard.rightShiftKey.isPressed);

            DispatchTriggers(leftActive, rightActive);
        }

        void EdgeFire(bool isPressed, ref bool prev, InputEvents evt)
        {
            if (isPressed && !prev) inputStatus.OnButtonPressed.Raise(evt);
            if (!isPressed && prev) inputStatus.OnButtonReleased.Raise(evt);
            prev = isPressed;
        }

        /// <summary>
        /// The per-side trigger events and their Only/Both composites. This is deliberately a
        /// transcription of <see cref="KeyboardInputStrategy"/>'s dispatch rather than a fresh
        /// derivation: every vessel's drift stack, the Squirrel tube, and the Scarab's
        /// double-tap detector are all written against these exact edges, and a scheme that
        /// raises a subtly different set is a scheme those abilities misbehave on.
        /// </summary>
        void DispatchTriggers(bool leftActive, bool rightActive)
        {
            inputStatus.LeftTriggerAnalog = leftActive ? 1f : 0f;
            inputStatus.RightTriggerAnalog = rightActive ? 1f : 0f;

            bool leftJustPressed = leftActive && !prevLeftActive;
            bool leftJustReleased = !leftActive && prevLeftActive;
            bool leftHeld = leftActive;

            bool rightJustPressed = rightActive && !prevRightActive;
            bool rightJustReleased = !rightActive && prevRightActive;
            bool rightHeld = rightActive;

            prevLeftActive = leftActive;
            prevRightActive = rightActive;

            if (leftJustPressed)
                inputStatus.OnButtonPressed.Raise(InputEvents.LeftStickAction);
            if (leftJustReleased)
                inputStatus.OnButtonReleased.Raise(InputEvents.LeftStickAction);
            if (rightJustPressed)
                inputStatus.OnButtonPressed.Raise(InputEvents.RightStickAction);
            if (rightJustReleased)
                inputStatus.OnButtonReleased.Raise(InputEvents.RightStickAction);

            if ((leftJustReleased && rightJustReleased)
                || (leftJustReleased && rightHeld)
                || (rightJustReleased && leftHeld))
                inputStatus.OnButtonReleased.Raise(InputEvents.BothSticksAction);

            if ((leftJustReleased && !rightHeld)
                || (rightJustPressed && leftHeld))
                inputStatus.OnButtonReleased.Raise(InputEvents.OnlyLeftStickAction);

            if ((rightJustReleased && !leftHeld)
                || (leftJustPressed && rightHeld))
                inputStatus.OnButtonReleased.Raise(InputEvents.OnlyRightStickAction);

            if ((leftJustPressed && !rightHeld)
                || (rightJustReleased && leftHeld))
                inputStatus.OnButtonPressed.Raise(InputEvents.OnlyLeftStickAction);

            if ((rightJustPressed && !leftHeld)
                || (leftJustReleased && rightHeld))
                inputStatus.OnButtonPressed.Raise(InputEvents.OnlyRightStickAction);

            if ((leftJustPressed && rightJustPressed)
                || (leftJustPressed && rightHeld)
                || (rightJustPressed && leftHeld))
                inputStatus.OnButtonPressed.Raise(InputEvents.BothSticksAction);
        }

        // ------------------------------------------------------------------
        // Publish

        /// <summary>
        /// WASD as a second source for the ONE stick, read exactly as <see cref="KeyboardInputStrategy"/>
        /// reads its left stick: D/A is x, W/S is y, each digital.
        ///
        /// <para><b>Why the keyboard steers here at all.</b> This scheme originally read no
        /// movement keys, so engaging it - which happens the moment a one-thumb hull is flown on a
        /// desktop - silently killed the WASD steering the same hull had on
        /// <see cref="KeyboardInputStrategy"/>. A player who reached for the keys got a ship that
        /// fired (the buttons are shared) and would not turn, which is indistinguishable from
        /// broken flight, and it held the Breakwater microgame's forced Lesson on its steer step.
        /// The mouse remains the precise control; the keys are the one every desktop player tries
        /// first.</para>
        /// </summary>
        static Vector2 KeyboardStick(Keyboard keyboard)
        {
            if (keyboard == null) return Vector2.zero;
            return new Vector2(
                (keyboard.dKey.isPressed ? 1f : 0f) - (keyboard.aKey.isPressed ? 1f : 0f),
                (keyboard.wKey.isPressed ? 1f : 0f) - (keyboard.sKey.isPressed ? 1f : 0f));
        }

        /// <summary>
        /// P ; L ' as the one-thumb hull's RIGHT stick, read exactly as <see cref="KeyboardInputStrategy"/>
        /// reads its right stick (' / L is x, P / ; is y, each digital), so a key does the same thing
        /// on both desktop schemes. The mouse only flies the left stick; the right stick is what the
        /// Sparrow's barrel roll (BarrelRollController) and the Scarab's juke read, so without these
        /// keys neither exists for a mouse pilot. Clamped to the unit circle like every stick.
        /// </summary>
        static Vector2 KeyboardRightStick(Keyboard keyboard)
        {
            if (keyboard == null) return Vector2.zero;
            return Vector2.ClampMagnitude(new Vector2(
                (keyboard.quoteKey.isPressed ? 1f : 0f) - (keyboard.lKey.isPressed ? 1f : 0f),
                (keyboard.pKey.isPressed ? 1f : 0f) - (keyboard.semicolonKey.isPressed ? 1f : 0f)), 1f);
        }

        void Publish(Vector2 keys, Vector2 rightKeys)
        {
            // InvertY is applied HERE, at the source, rather than to YSum the way DualStickMix
            // does it — because a one-thumb vessel never reads YSum. Its pitch, its hull puppetry
            // (VesselAnimation) and its strafing roll (BarrelRollController) all read this one
            // stick, so inverting the stick is what makes every consumer agree about which way the
            // player just pushed. YSum below is derived from the already-inverted value for the
            // same reason: one truth, published once.
            // The two sources are SUMMED and clamped to the unit circle the mouse stick already
            // lives on, so a key adds to a mouse deflection rather than replacing it, and holding
            // both can never publish past full lock. The keys never touch the mouse stick's STATE:
            // releasing them leaves the mouse exactly where it was.
            mouseDeflection = MouseVirtualStick.Deflection(stick, Config.DeadZone);
            // MouseAims: the mouse is the right stick (the aim) and the keys alone fly.
            Vector2 reported = MouseAims ? Vector2.ClampMagnitude(keys, 1f) : Vector2.ClampMagnitude(mouseDeflection + keys, 1f);
            if (MouseAims) rightKeys = Vector2.ClampMagnitude(mouseDeflection + rightKeys, 1f);
            publishedDeflection = reported;

            Vector2 aimed = inputStatus.InvertYEnabled ? new Vector2(reported.x, -reported.y) : reported;

            inputStatus.EasedLeftJoystickPosition = new Vector2(Ease(2f * aimed.x), Ease(2f * aimed.y));
            inputStatus.LeftNormalizedJoystickPosition = aimed;

            // The right stick is the P ; L ' keys only (the mouse never drives it), published every
            // frame - centred when no key is held - rather than left at whatever the previous
            // strategy wrote. A stale right stick would keep the Scarab's juke armed and roll the
            // Sparrow with no control behind it. It feeds no flight term below: a one-thumb hull
            // steers off the left stick alone.
            inputStatus.EasedRightJoystickPosition = new Vector2(Ease(2f * rightKeys.x), Ease(2f * rightKeys.y));
            inputStatus.RightNormalizedJoystickPosition = rightKeys;

            inputStatus.XSum = Ease(aimed.x);   // yaw
            inputStatus.YSum = -Ease(aimed.y);  // pitch
            inputStatus.XDiff = NeutralThrottle;
            inputStatus.YDiff = 0f;             // roll: the transformer banks into the turn itself
        }

        /// <summary>
        /// The straight-line gestures, kept in the same shape as the other four strategies so
        /// this one is not the odd one out and so a throttle axis added here later gets them for
        /// free. With <see cref="NeutralThrottle"/> constant at 0.5 neither deviation can fall
        /// under the 0.3 threshold, so as shipped neither gesture fires — which is exactly what a
        /// one-thumb vessel sees on a pad.
        /// </summary>
        void PerformSpeedAndDirectionalEffects()
        {
            const float threshold = StraightLineGesture.EngageThreshold;
            float deviationFromFullSpeedStraight = StraightLineGesture.DeviationFromFullSpeedStraight(inputStatus);
            float deviationFromMinimumSpeedStraight = StraightLineGesture.DeviationFromMinimumSpeedStraight(inputStatus);

            if (deviationFromFullSpeedStraight < threshold && !fullSpeedStraightEffectsStarted)
            {
                fullSpeedStraightEffectsStarted = true;
                inputStatus.OnButtonPressed.Raise(InputEvents.FullSpeedStraightAction);
            }
            else if (deviationFromMinimumSpeedStraight < threshold && !minimumSpeedStraightEffectsStarted)
            {
                minimumSpeedStraightEffectsStarted = true;
                inputStatus.OnButtonPressed.Raise(InputEvents.MinimumSpeedStraightAction);
            }
            else
            {
                if (fullSpeedStraightEffectsStarted && deviationFromFullSpeedStraight > threshold)
                {
                    fullSpeedStraightEffectsStarted = false;
                    inputStatus.OnButtonReleased.Raise(InputEvents.FullSpeedStraightAction);
                }
                if (minimumSpeedStraightEffectsStarted && deviationFromMinimumSpeedStraight > threshold)
                {
                    minimumSpeedStraightEffectsStarted = false;
                    inputStatus.OnButtonReleased.Raise(InputEvents.MinimumSpeedStraightAction);
                }
            }
        }

        // ------------------------------------------------------------------
        // Housekeeping

        /// <summary>
        /// Hand every held control back before this strategy stops running. A trigger or button
        /// still latched when the player alt-tabs, pauses, or drops to the keyboard scheme would
        /// leave its ability running with nothing left to release it.
        /// </summary>
        void ReleaseHeldControls()
        {
            if (prevLeftActive || prevRightActive)
                DispatchTriggers(false, false);

            EdgeFire(false, ref prevButton1, InputEvents.Button1Action);
            EdgeFire(false, ref prevButton2, InputEvents.Button2Action);
            EdgeFire(false, ref prevButton3, InputEvents.Button3Action);
            EdgeFire(false, ref prevButton4, InputEvents.Button4Action);
            EdgeFire(false, ref prevPayload, InputEvents.PayloadAction);

            if (fullSpeedStraightEffectsStarted)
            {
                fullSpeedStraightEffectsStarted = false;
                inputStatus.OnButtonReleased.Raise(InputEvents.FullSpeedStraightAction);
            }
            if (minimumSpeedStraightEffectsStarted)
            {
                minimumSpeedStraightEffectsStarted = false;
                inputStatus.OnButtonReleased.Raise(InputEvents.MinimumSpeedStraightAction);
            }
        }

        void SnapshotButtons()
        {
            var mouse = Mouse.current;
            var keyboard = Keyboard.current;

            prevLeftActive = (mouse != null && mouse.rightButton.isPressed)
                             || (keyboard != null && keyboard.leftShiftKey.isPressed);
            prevRightActive = (mouse != null && mouse.leftButton.isPressed)
                              || (keyboard != null && keyboard.rightShiftKey.isPressed);
            prevButton1 = keyboard != null && keyboard.spaceKey.isPressed;
            prevButton2 = keyboard != null && keyboard.tKey.isPressed;
            prevButton3 = (keyboard != null && keyboard.qKey.isPressed)
                          || (mouse != null && mouse.middleButton.isPressed);
            prevButton4 = keyboard != null && keyboard.fKey.isPressed;
        }

        static void LockCursor(bool locked)
        {
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }

        void ResetStrategyState()
        {
            stick = Vector2.zero;
            holdDwell = 0f;
            prevLeftActive = false;
            prevRightActive = false;
            prevButton1 = false;
            prevButton2 = false;
            prevButton3 = false;
            prevButton4 = false;
            fullSpeedStraightEffectsStarted = false;
            minimumSpeedStraightEffectsStarted = false;
            publishedDeflection = Vector2.zero;
            mouseDeflection = Vector2.zero;
            deadFlightReported = false;
            deltaPixelsSinceActive = 0f;
        }

        public override void SetPortrait(bool portrait) { }
    }
}
