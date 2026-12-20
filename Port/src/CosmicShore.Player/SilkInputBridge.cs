using System;
using System.Collections.Generic;
using System.Numerics;
using CosmicShore.Engine.InputSystem;
using CosmicShore.Engine.InputSystem.Controls;
using Silk.NET.Input;
using Silk.NET.Windowing;
using EKey = CosmicShore.Engine.InputSystem.Key;
using SKey = Silk.NET.Input.Key;
using EVector2 = CosmicShore.Engine.Vector2;

namespace CosmicShore.Player
{
    /// <summary>
    /// The player's input backend: turns Silk.NET (GLFW) window input into Input System device
    /// state — one <see cref="Keyboard"/>, one <see cref="Mouse"/> and one <see cref="Gamepad"/>
    /// per connected pad — the way Unity's native backend feeds its devices. Everything is a
    /// raw write that the engine's per-frame <c>InputSystem.Update</c> commits, so a script
    /// reads the same frame edges it would in a Unity player.
    ///
    /// A press that is released before the engine's next frame would be lost to a
    /// level-sampled device, so releases are deferred until the press has been committed
    /// (<see cref="AfterTick"/>) — a tap is always at least one frame long, as in Unity.
    /// </summary>
    public sealed class SilkInputBridge : IDisposable
    {
        readonly IView _window;
        readonly IInputContext _input;
        readonly Keyboard _keyboard;
        readonly Mouse _mouse;
        readonly Dictionary<IGamepad, Gamepad> _pads = new();

        readonly List<ButtonControl> _pendingRelease = new();
        readonly HashSet<ButtonControl> _pressedSinceTick = new();
        System.Numerics.Vector2 _delta, _scroll;
        readonly HashSet<ButtonControl> _down = new();
        bool _touched;

        /// <summary>
        /// True when a person (or a script holding a control) gave input since the last tick: a key or button
        /// pressed or still held, the mouse moved or scrolled, a stick or trigger off its rest. Set in
        /// <see cref="BeforeTick"/>; <see cref="IdleAutopilot"/> reads it.
        /// </summary>
        public bool InputActive { get; private set; }

        const float StickRest = 0.25f, TriggerRest = 0.15f, MouseRest = 2f;

        public SilkInputBridge(IView window)
        {
            _window = window;
            _input = window.CreateInput();
            _keyboard = InputSystem.AddDevice<Keyboard>();
            _mouse = InputSystem.AddDevice<Mouse>();

            foreach (var kb in _input.Keyboards) Hook(kb);
            foreach (var m in _input.Mice) Hook(m);
            foreach (var g in _input.Gamepads) Hook(g);
            _input.ConnectionChanged += OnConnectionChanged;
        }

        void OnConnectionChanged(IInputDevice device, bool connected)
        {
            if (device is IGamepad g)
            {
                if (connected) Hook(g);
                else if (_pads.Remove(g, out var pad))
                {
                    pad.ResetHaptics();
                    InputSystem.RemoveDevice(pad);
                }
                MapXInputSlots();
            }
        }

        // ── keyboard ─────────────────────────────────────────────────────

        void Hook(IKeyboard kb)
        {
            kb.KeyDown += (_, k, _) => { if (Map(k) is { } key) Press(_keyboard[key]); };
            kb.KeyUp += (_, k, _) => { if (Map(k) is { } key) Release(_keyboard[key]); };
            kb.KeyChar += (_, c) => { if (!char.IsControl(c)) _keyboard.RaiseTextInput(c); };
        }

        static EKey? Map(SKey k) => k switch
        {
            >= SKey.A and <= SKey.Z => EKey.A + (k - SKey.A),
            >= SKey.Number1 and <= SKey.Number9 => EKey.Digit1 + (k - SKey.Number1),
            SKey.Number0 => EKey.Digit0,
            >= SKey.F1 and <= SKey.F12 => EKey.F1 + (k - SKey.F1),
            >= SKey.Keypad0 and <= SKey.Keypad9 => EKey.Numpad0 + (k - SKey.Keypad0),
            SKey.Space => EKey.Space,
            SKey.Enter => EKey.Enter,
            SKey.Tab => EKey.Tab,
            SKey.GraveAccent => EKey.Backquote,
            SKey.Apostrophe => EKey.Quote,
            SKey.Semicolon => EKey.Semicolon,
            SKey.Comma => EKey.Comma,
            SKey.Period => EKey.Period,
            SKey.Slash => EKey.Slash,
            SKey.BackSlash => EKey.Backslash,
            SKey.LeftBracket => EKey.LeftBracket,
            SKey.RightBracket => EKey.RightBracket,
            SKey.Minus => EKey.Minus,
            SKey.Equal => EKey.Equals,
            SKey.ShiftLeft => EKey.LeftShift,
            SKey.ShiftRight => EKey.RightShift,
            SKey.AltLeft => EKey.LeftAlt,
            SKey.AltRight => EKey.RightAlt,
            SKey.ControlLeft => EKey.LeftCtrl,
            SKey.ControlRight => EKey.RightCtrl,
            SKey.SuperLeft => EKey.LeftMeta,
            SKey.SuperRight => EKey.RightMeta,
            SKey.Menu => EKey.ContextMenu,
            SKey.Escape => EKey.Escape,
            SKey.Left => EKey.LeftArrow,
            SKey.Right => EKey.RightArrow,
            SKey.Up => EKey.UpArrow,
            SKey.Down => EKey.DownArrow,
            SKey.Backspace => EKey.Backspace,
            SKey.PageDown => EKey.PageDown,
            SKey.PageUp => EKey.PageUp,
            SKey.Home => EKey.Home,
            SKey.End => EKey.End,
            SKey.Insert => EKey.Insert,
            SKey.Delete => EKey.Delete,
            SKey.CapsLock => EKey.CapsLock,
            SKey.NumLock => EKey.NumLock,
            SKey.PrintScreen => EKey.PrintScreen,
            SKey.ScrollLock => EKey.ScrollLock,
            SKey.Pause => EKey.Pause,
            SKey.KeypadEnter => EKey.NumpadEnter,
            SKey.KeypadDivide => EKey.NumpadDivide,
            SKey.KeypadMultiply => EKey.NumpadMultiply,
            SKey.KeypadAdd => EKey.NumpadPlus,
            SKey.KeypadSubtract => EKey.NumpadMinus,
            SKey.KeypadDecimal => EKey.NumpadPeriod,
            SKey.KeypadEqual => EKey.NumpadEquals,
            _ => null,
        };

        // ── mouse ────────────────────────────────────────────────────────

        void Hook(IMouse m)
        {
            m.MouseMove += (_, p) => MoveTo(p);
            m.MouseDown += (_, b) => { if (Button(b) is { } c) Press(c); };
            m.MouseUp += (_, b) => { if (Button(b) is { } c) Release(c); };
            m.Scroll += (_, w) => _scroll += new System.Numerics.Vector2(w.X, w.Y) * 120f; // Unity reports wheel notches ×120
        }

        System.Numerics.Vector2? _lastWindowPos;

        void MoveTo(System.Numerics.Vector2 windowPos)
        {
            // Window coordinates (top-left origin, logical pixels) → Unity screen space
            // (bottom-left origin, Screen pixels: the framebuffer, or the control port's
            // virtual resolution, which the window shows scaled).
            float fw = CosmicShore.Engine.Screen.width > 0 ? CosmicShore.Engine.Screen.width : _window.FramebufferSize.X;
            float fh = CosmicShore.Engine.Screen.height > 0 ? CosmicShore.Engine.Screen.height : _window.FramebufferSize.Y;
            float sx = _window.Size.X > 0 ? fw / _window.Size.X : 1f;
            float sy = _window.Size.Y > 0 ? fh / _window.Size.Y : 1f;
            var screen = new EVector2(windowPos.X * sx, fh - windowPos.Y * sy);
            _mouse.position.SetRaw(screen);
            if (_lastWindowPos is { } last)
                _delta += new System.Numerics.Vector2((windowPos.X - last.X) * sx, -(windowPos.Y - last.Y) * sy);
            _lastWindowPos = windowPos;
        }

        ButtonControl Button(MouseButton b) => b switch
        {
            MouseButton.Left => _mouse.leftButton,
            MouseButton.Right => _mouse.rightButton,
            MouseButton.Middle => _mouse.middleButton,
            MouseButton.Button4 => _mouse.backButton,
            MouseButton.Button5 => _mouse.forwardButton,
            _ => null,
        };

        // ── gamepads ─────────────────────────────────────────────────────

        void Hook(IGamepad g)
        {
            if (_pads.ContainsKey(g)) return;
            var pad = InputSystem.AddDevice<Gamepad>(g.Name);
            _pads[g] = pad;
            // The pad a player presses becomes Gamepad.current, as in Unity: the game rumbles that one.
            g.ButtonDown += (_, b) => { pad.MakeCurrent(); if (PadButton(pad, b.Name) is { } c) Press(c); };
            g.ButtonUp += (_, b) => { if (PadButton(pad, b.Name) is { } c) Release(c); };
            pad.MotorOutput = (low, high) => Rumble(g, low, high);
            MapXInputSlots();
        }

        // ── rumble ───────────────────────────────────────────────────────

        /// <summary>GLFW joystick id → XInput slot (Windows); see <see cref="XInputSlots"/>.</summary>
        Dictionary<int, int> _xinputSlots = new();

        void MapXInputSlots()
        {
            if (!XInputRumble.Available) return;
            _lastMap = Environment.TickCount64;
            var glfw = Silk.NET.GLFW.Glfw.GetApi();
            var joysticks = new List<(int, string)>();
            foreach (var g in _pads.Keys) joysticks.Add((g.Index, glfw.GetJoystickGUID(g.Index)));
            _xinputSlots = XInputSlots.Assign(joysticks, XInputRumble.ConnectedSlots());
        }

        /// <summary>
        /// The game's motor speeds to the device. A backend that exposes the pad's motors (SDL's, on
        /// phones) takes them directly; GLFW exposes none, so on Windows they go to the pad's XInput slot.
        /// </summary>
        void Rumble(IGamepad g, float low, float high)
        {
            var motors = g.VibrationMotors;
            if (motors.Count >= 2) { motors[0].Speed = low; motors[1].Speed = high; return; }
            if (motors.Count == 1) { motors[0].Speed = Math.Max(low, high); return; }
            if (!_xinputSlots.TryGetValue(g.Index, out var slot) && (low > 0f || high > 0f) && Environment.TickCount64 - _lastMap > 2000)
            {
                // XInput can report a slot a moment after GLFW reports the pad: match again, at most every 2 s.
                MapXInputSlots();
                _xinputSlots.TryGetValue(g.Index, out slot);
            }
            if (_xinputSlots.ContainsKey(g.Index)) XInputRumble.Set(slot, low, high);
        }

        long _lastMap;

        static ButtonControl PadButton(Gamepad pad, ButtonName b) => b switch
        {
            ButtonName.A => pad.buttonSouth,
            ButtonName.B => pad.buttonEast,
            ButtonName.X => pad.buttonWest,
            ButtonName.Y => pad.buttonNorth,
            ButtonName.LeftBumper => pad.leftShoulder,
            ButtonName.RightBumper => pad.rightShoulder,
            ButtonName.Back => pad.selectButton,
            ButtonName.Start => pad.startButton,
            ButtonName.LeftStick => pad.leftStickButton,
            ButtonName.RightStick => pad.rightStickButton,
            ButtonName.DPadUp => pad.dpad.up,
            ButtonName.DPadDown => pad.dpad.down,
            ButtonName.DPadLeft => pad.dpad.left,
            ButtonName.DPadRight => pad.dpad.right,
            _ => null,
        };

        /// <summary>Samples the analogue pad state (GLFW polls these) — call before each engine tick.</summary>
        public void BeforeTick()
        {
            foreach (var (g, pad) in _pads)
            {
                // A control a script is holding (InputScript's stick / padhold) keeps the script's value.
                var held = InputScript.ScriptHeld;
                var sticks = g.Thumbsticks;
                if (sticks.Count > 0 && !held.Contains(pad.leftStick)) pad.leftStick.SetRaw(new EVector2(sticks[0].X, -sticks[0].Y));
                if (sticks.Count > 1 && !held.Contains(pad.rightStick)) pad.rightStick.SetRaw(new EVector2(sticks[1].X, -sticks[1].Y));
                var triggers = g.Triggers;
                foreach (var st in sticks) if (Math.Abs(st.X) > StickRest || Math.Abs(st.Y) > StickRest) _touched = true;
                foreach (var tr in triggers) if ((tr.Position + 1f) * 0.5f > TriggerRest) _touched = true;
                // GLFW reports triggers in [-1, 1] with -1 at rest; Unity's are [0, 1].
                if (triggers.Count > 0 && !held.Contains(pad.leftTrigger)) pad.leftTrigger.SetRaw(Math.Clamp((triggers[0].Position + 1f) * 0.5f, 0f, 1f));
                if (triggers.Count > 1 && !held.Contains(pad.rightTrigger)) pad.rightTrigger.SetRaw(Math.Clamp((triggers[1].Position + 1f) * 0.5f, 0f, 1f));
            }
            InputActive = _touched || _down.Count > 0 || InputScript.ScriptHeld.Count > 0
                || _delta.Length() > MouseRest || _scroll != default;
            _touched = false;
            _mouse.delta.SetRaw(new EVector2(_delta.X, _delta.Y));
            _mouse.scroll.SetRaw(new EVector2(_scroll.X, _scroll.Y));
            _delta = default;
            _scroll = default;
        }

        /// <summary>The engine has committed a frame: every press is now visible, so deferred releases may land.</summary>
        public void AfterTick()
        {
            _pressedSinceTick.Clear();
            foreach (var c in _pendingRelease) c.SetRaw(false);
            _pendingRelease.Clear();
        }

        // ── a host's link (EngineLink: the Amoebius window draws the frame and sends the person's input) ──

        System.Numerics.Vector2? _lastLinkPos;

        /// <summary>A key from the host's link, by the Input System's <see cref="EKey"/> value.</summary>
        public void LinkKey(int key, bool down)
        {
            if (key <= 0 || key > Keyboard.KeyCount) return;
            var c = _keyboard[(EKey)key];
            if (down) Press(c); else Release(c);
        }

        /// <summary>A mouse button from the host's link: 0 left, 1 right, 2 middle.</summary>
        public void LinkMouseButton(int button, bool down)
        {
            ButtonControl c = button switch { 0 => _mouse.leftButton, 1 => _mouse.rightButton, 2 => _mouse.middleButton, _ => null };
            if (c == null) return;
            if (down) Press(c); else Release(c);
        }

        /// <summary>The pointer from the host's link, in frame pixels with a top-left origin (the frame the link sends).</summary>
        public void LinkMouseAt(float x, float y, bool first)
        {
            float fh = CosmicShore.Engine.Screen.height > 0 ? CosmicShore.Engine.Screen.height : _window.FramebufferSize.Y;
            _mouse.position.SetRaw(new EVector2(x, fh - y));
            if (!first && _lastLinkPos is { } last) _delta += new System.Numerics.Vector2(x - last.X, -(y - last.Y));
            _lastLinkPos = new System.Numerics.Vector2(x, y);
        }

        /// <summary>Wheel notches from the host's link (Unity reports a notch as 120).</summary>
        public void LinkScroll(float dx, float dy) => _scroll += new System.Numerics.Vector2(dx, dy) * 120f;

        void Press(ButtonControl c)
        {
            _pendingRelease.Remove(c);
            _pressedSinceTick.Add(c);
            _down.Add(c);
            _touched = true;
            c.SetRaw(true);
        }

        void Release(ButtonControl c)
        {
            _down.Remove(c);
            if (_pressedSinceTick.Contains(c)) { if (!_pendingRelease.Contains(c)) _pendingRelease.Add(c); }
            else c.SetRaw(false);
        }

        public void Dispose()
        {
            _input.ConnectionChanged -= OnConnectionChanged;
            // A pad left rumbling when the game closes keeps rumbling.
            foreach (var pad in _pads.Values) pad.ResetHaptics();
            InputSystem.RemoveDevice(_keyboard);
            InputSystem.RemoveDevice(_mouse);
            foreach (var pad in _pads.Values) InputSystem.RemoveDevice(pad);
            _pads.Clear();
            _input.Dispose();
        }
    }
}
