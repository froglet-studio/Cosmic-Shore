using System;
using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.DualShock;

namespace CosmicShore.UI
{
    /// <summary>
    /// Answers ONE question for the HUD: <b>which device is the player actually holding?</b> Xbox pad,
    /// PlayStation pad, keyboard/mouse, or touch. The ability lockup reads that answer and draws each
    /// card's control chip from the fleet's one glyph set.
    ///
    /// Detection is by LAST MEANINGFUL ACTUATION, not device presence: a connected-but-idle pad never
    /// steals the chips from the keyboard, and picking the pad back up switches within one input.
    /// That rule now lives in <see cref="CosmicShore.Gameplay.InputDeviceActuation"/> and is shared
    /// verbatim with <c>InputController</c>'s strategy selection. It had to be: this component
    /// followed actuation while the strategy keyed on PRESENCE, so a controller left plugged in gave
    /// the player chips that named their keyboard and a ship that ignored it. Two answers to one
    /// question is the bug; there is now one.
    ///
    /// <para><b>It draws nothing.</b> This component used to own the glyphs as well: three authored
    /// icon-set roots it toggled by device, a per-set list of hint visuals it lit and tinted, and a
    /// placement pass that moved each hint onto the ability icon its control drives. All of that is
    /// retired - the lockup draws the chip itself from <c>ControlGlyphSetSO</c>, so no vessel authors
    /// glyphs and there is nothing per-vessel left to place, light, or forget to wire. What remained
    /// was a second glyph display competing with the card's, on the three HUDs that still carried the
    /// roots, and it was kept alive by nothing but this component's own reference to it.</para>
    ///
    /// Lives on the vessel HUD (ensured by <c>VesselHUDController</c> when a vessel has none). It draws
    /// nothing and decides nothing about input: it maps the shared family answer onto glyph artwork.
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI/Input Device Icon Set Switcher")]
    public class InputDeviceIconSetSwitcher : MonoBehaviour
    {
        public enum IconSet { Xbox = 0, PlayStation = 1, KeyboardText = 2, None = 3 }

        /// <summary>
        /// A physical control. The fleet's vocabulary for "which button is this?", shared by
        /// <see cref="InputHintBindingMap"/> (control ↔ input event) and <c>ControlGlyphSetSO</c>
        /// (control → the picture or label that depicts it).
        /// </summary>
        public enum HintBinding
        {
            None = 0,
            // Gamepad
            PadButtonSouth = 1, PadButtonNorth = 2, PadButtonEast = 3, PadButtonWest = 4,
            PadLeftShoulder = 5, PadRightShoulder = 6, PadLeftTrigger = 7, PadRightTrigger = 8,
            PadDpadUp = 9, PadDpadDown = 10, PadDpadLeft = 11, PadDpadRight = 12,
            // Gamepad CHORDS and GESTURES (2026-10-17): both triggers held (BothSticksAction), and
            // the dual-stick throttle - both sticks pushed apart, which is full speed. The gesture
            // has no InputEvents button (FullSpeedStraightAction is the passive sentinel), so it is
            // reachable only through an explicit chip (VesselHUDView.SetAbilityControlGlyph).
            PadBothTriggers = 13, PadSticksOutward = 14,
            // The RIGHT STICK pushed to its rim (2026-12-27): the Scarab's dash and the shove that rides it
            // are polled off the stick (ScarabJukeController), so no InputEvents button names them and the
            // Charge card drew no control on any device. Explicit chip only, like the gesture above.
            PadRightStick = 15,
            // Keyboard / mouse (PC text set)
            KeyLeftShift = 20, KeyRightShift = 21, KeySpace = 22, KeyTab = 23,
            KeyQ = 24, KeyE = 25, KeyF = 26, KeyR = 27,
            KeyBothShifts = 28, KeySticksOutward = 29,
            // The right stick's four keys on both desktop schemes (P ; L ').
            KeyRightStick = 30,
            MouseLeft = 40, MouseRight = 41,
        }

        [Header("Behaviour")]
        [Tooltip("Stick deflection that counts as 'using the pad'.")]
        [SerializeField, Range(0.05f, 0.9f)] private float stickActuationThreshold = 0.25f;

        /// <summary>This component's own rolling mouse-motion window — see
        /// <see cref="MouseMotionActuation"/> on why it is not shared with InputController.</summary>
        private MouseMotionActuation mouseMotion;

        public IconSet Current { get; private set; } = IconSet.None;

        /// <summary>Raised whenever the device set changes, so the ability lockup can re-draw its
        /// control chips for the device the player is actually holding.</summary>
        public event Action<IconSet> OnSetChanged;

        /// <summary>True while the player is on keyboard/mouse rather than a pad.</summary>
        public bool IsKeyboard => Current == IconSet.KeyboardText;

        /// <summary>The current set expressed as a device family, so this component applies the
        /// SAME claim hysteresis as the strategy picker. §4.0's law is that one question has one
        /// answer; that has to include the tie-breaks, not just the detector.</summary>
        InputDeviceFamily CurrentFamily => Current switch
        {
            IconSet.KeyboardText => InputDeviceFamily.KeyboardMouse,
            IconSet.Xbox => InputDeviceFamily.Gamepad,
            IconSet.PlayStation => InputDeviceFamily.Gamepad,
            _ => InputDeviceFamily.None,
        };

        private bool _applied;

        void OnEnable()
        {
            ApplySet(DetectInitialSet());
        }

        void Update()
        {
            var actuated = DetectActuatedSet();
            if (actuated.HasValue) ApplySet(actuated.Value);
        }

        // WHICH family the player is using is answered by InputDeviceActuation, shared verbatim
        // with InputController's strategy selection - the two used to answer it separately, and a
        // connected-but-idle pad made them disagree: these chips correctly followed the player's
        // keyboard while the ship ignored it. This component now only decides how to DRAW the
        // answer, which is the one part that is genuinely presentational (Xbox vs PlayStation
        // artwork; touch draws no chips at all).
        IconSet SetForFamily(InputDeviceFamily family) => family switch
        {
            InputDeviceFamily.Gamepad => SetForGamepad(Gamepad.current),
            InputDeviceFamily.KeyboardMouse => IconSet.KeyboardText,
            InputDeviceFamily.Touch => IconSet.None,
            _ => IconSet.None,
        };

        IconSet DetectInitialSet() => SetForFamily(InputDeviceActuation.DetectInitial());

        IconSet? DetectActuatedSet()
        {
            // Its OWN motion window: sharing one with InputController would let whichever asked
            // first consume the evidence and leave the other reading None.
            var family = InputDeviceActuation.DetectActuatedThisFrame(
                ref mouseMotion, Time.unscaledDeltaTime, CurrentFamily, stickActuationThreshold);
            if (family == InputDeviceFamily.None)
                return null;   // nothing meaningful this frame - keep the current set

            // A pad can be actuated and then unplugged in the same breath; SetForGamepad needs a
            // live device to tell the two artwork families apart.
            if (family == InputDeviceFamily.Gamepad && Gamepad.current == null)
                return null;

            return SetForFamily(family);
        }

        static IconSet SetForGamepad(Gamepad pad) =>
            pad is DualShockGamepad ? IconSet.PlayStation : IconSet.Xbox;

        void ApplySet(IconSet set)
        {
            if (_applied && set == Current) return;
            Current = set;
            _applied = true;
            OnSetChanged?.Invoke(set);
        }
    }
}
