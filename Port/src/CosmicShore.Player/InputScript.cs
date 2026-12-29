using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using CosmicShore.Engine;
using CosmicShore.Engine.InputSystem;
using CosmicShore.Engine.InputSystem.Controls;
using EKey = CosmicShore.Engine.InputSystem.Key;

namespace CosmicShore.Player
{
    /// <summary>
    /// Scripted input for unattended runs: <c>--do FRAME:ACTION</c>, written through the same
    /// Input System devices the window backend feeds, so a script exercises exactly the path a
    /// player's hands do. Coordinates are screenshot pixels (top-left origin).
    ///
    ///   click X,Y      press + release the left mouse button at a point
    ///   move X,Y       move the pointer
    ///   type TEXT      text input, one character per call (as a keyboard's KeyChar stream)
    ///   key NAME       tap a key (Input System Key name: Enter, Escape, Tab, UpArrow…)
    ///   hold NAME N    hold a key for N frames
    ///   pad BUTTON     tap a gamepad button (buttonSouth, startButton, dpad.up…)
    ///   padhold BUTTON N [V]  hold a gamepad button or trigger for N frames, pressed V deep (0-1, default 1)
    ///   stick SIDE X,Y N      hold the left or right gamepad stick at X,Y (each -1..1, y up) for N frames
    ///   scroll X,Y N   turn the mouse wheel N notches at a point (negative: towards the user)
    ///   drag X,Y X,Y F press at the first point, move to the second over F frames, release
    ///   camera MODE[:k=v,...]  the film camera from now on (FilmCamera: follow, side, orbit, wide, front, rise, arena, cell, game)
    ///   toybox QUERY           sets up the menu's Toy Box as an amoebius://toybox link asks (vessel=Squirrel&mass=5&cell=Lotus)
    ///   levels ELEMENT=N ...    the local pilot's element levels, 0 to 15 (a level 5 upgrade, in a match)
    ///   bring omni|rival N [S]  the nearest omni crystal, or rival vessel, N units ahead of the local pilot's nose, S to its right
    ///   straight pilot|rival N [V]  its AI holds the heading it has for N frames, at V units a second or more
    ///   ability NAME [N]       the local pilot's vessel fires an ability (rt, lt, a, b, x, y, rb, lb) and holds it N
    ///                          frames (default 45), straight to its actions: the AI pilot flying it keeps flying
    /// </summary>
    public sealed class InputScript
    {
        readonly SortedDictionary<int, List<string>> _steps = new();
        readonly List<(int frame, Action release)> _releases = new();
        Keyboard _kb;
        Mouse _mouse;
        Gamepad _pad;

        /// <summary>
        /// The sticks and triggers a script is holding now. A connected real pad is polled every frame and
        /// would write its rest value over them, so the poll leaves these alone until the hold ends.
        /// </summary>
        internal static readonly HashSet<object> ScriptHeld = new();

        public bool IsEmpty => _steps.Count == 0;
        public int LastFrame => _steps.Count == 0 ? 0 : _steps.Keys.Max() + 4;

        public void Add(string spec)
        {
            int colon = spec.IndexOf(':');
            if (colon <= 0 || !int.TryParse(spec[..colon], out int frame))
                throw new ArgumentException($"--do expects FRAME:ACTION, got '{spec}'");
            if (!_steps.TryGetValue(frame, out var list)) _steps[frame] = list = new List<string>();
            list.Add(spec[(colon + 1)..].Trim());
        }

        /// <summary>
        /// Ensures a keyboard and mouse exist (headless has no window backend to add them). The pad is added only when a
        /// step first uses one (<see cref="Pad"/>): a Gamepad that is always there made every screen that asks
        /// <c>Gamepad.current</c> show pad hints (LT, A, "Right stick to turn") on a PC with no pad, where Unity shows keys.
        /// </summary>
        public void EnsureDevices()
        {
            _kb = Keyboard.current ?? InputSystem.AddDevice<Keyboard>();
            _mouse = Mouse.current ?? InputSystem.AddDevice<Mouse>();
        }

        /// <summary>The pad a step drives: the player's own when one is plugged in, else a script pad added now.</summary>
        Gamepad Pad => _pad ??= Gamepad.current ?? InputSystem.AddDevice<Gamepad>("ScriptPad");

        /// <summary>Runs the steps due this frame (call before the engine tick).</summary>
        public void BeforeTick(int frame)
        {
            for (int i = _releases.Count - 1; i >= 0; i--)
                if (_releases[i].frame <= frame) { _releases[i].release(); _releases.RemoveAt(i); }

            // Every step due at or before this frame: the window's update and render callbacks are
            // not 1:1, so a frame index can pass without an update ever seeing it.
            if (_steps.Count == 0 || _steps.Keys.First() > frame) return;
            var due = new List<string>();
            while (_steps.Count > 0 && _steps.Keys.First() <= frame)
            {
                int key = _steps.Keys.First();
                due.AddRange(_steps[key]);
                _steps.Remove(key);
            }
            foreach (var step in due)
            {
                Console.WriteLine($"[input] frame {frame}: {step}");
                Run(step, frame);
            }
        }

        /// <summary>Runs one action now (the control port's path; a script runs it when its frame is due).</summary>
        public void Run(string step, int frame)
        {
            {
                int sp = step.IndexOf(' ');
                string verb = sp < 0 ? step : step[..sp];
                string arg = sp < 0 ? string.Empty : step[(sp + 1)..];
                switch (verb)
                {
                    case "move": _mouse.position.SetRaw(Point(arg)); break;
                    case "click":
                        _mouse.position.SetRaw(Point(arg));
                        _mouse.leftButton.SetRaw(true);
                        _releases.Add((frame + 2, () => _mouse.leftButton.SetRaw(false)));
                        break;
                    case "type":
                        foreach (char c in arg) _kb.RaiseTextInput(c);
                        break;
                    case "key":
                        Tap(_kb[Enum.Parse<EKey>(arg, ignoreCase: true)], frame, 2);
                        break;
                    case "hold":
                    {
                        var parts = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        Tap(_kb[Enum.Parse<EKey>(parts[0], ignoreCase: true)], frame, int.Parse(parts[1], CultureInfo.InvariantCulture));
                        break;
                    }
                    case "pad":
                        Tap(PadButton(arg), frame, 2);
                        break;
                    case "padhold":
                    {
                        // A trigger the game reads as held (the Stoat's swing), at a squeeze depth.
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        var button = PadButton(a[0]);
                        float depth = a.Length > 2 ? float.Parse(a[2], CultureInfo.InvariantCulture) : 1f;
                        button.SetRaw(depth);
                        ScriptHeld.Add(button);
                        _releases.Add((frame + Math.Max(1, int.Parse(a[1], CultureInfo.InvariantCulture)), () => { ScriptHeld.Remove(button); button.SetRaw(false); }));
                        break;
                    }
                    case "stick":
                    {
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        var stick = a[0].StartsWith("r", StringComparison.OrdinalIgnoreCase) ? Pad.rightStick : Pad.leftStick;
                        var xy = a[1].Split(',');
                        var tilt = new Vector2(float.Parse(xy[0], CultureInfo.InvariantCulture), float.Parse(xy[1], CultureInfo.InvariantCulture));
                        stick.SetRaw(tilt);
                        ScriptHeld.Add(stick);
                        _releases.Add((frame + Math.Max(1, int.Parse(a[2], CultureInfo.InvariantCulture)), () => { ScriptHeld.Remove(stick); stick.SetRaw(Vector2.zero); }));
                        break;
                    }
                    case "scroll":
                    {
                        // One frame of wheel at the point, in the units the window reports (a notch is 120).
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        _mouse.position.SetRaw(Point(a[0]));
                        _mouse.scroll.SetRaw(new Vector2(0f, float.Parse(a[1], CultureInfo.InvariantCulture) * 120f));
                        break;
                    }
                    case "drag":
                    {
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        Vector2 from = Point(a[0]), to = Point(a[1]);
                        int frames = a.Length > 2 ? Math.Max(1, int.Parse(a[2], CultureInfo.InvariantCulture)) : 10;
                        _mouse.position.SetRaw(from);
                        _mouse.leftButton.SetRaw(true);
                        for (int i = 1; i <= frames; i++)
                        {
                            var p = Vector2.Lerp(from, to, i / (float)frames);
                            _releases.Add((frame + i, () => _mouse.position.SetRaw(p)));
                        }
                        _releases.Add((frame + frames + 1, () => _mouse.leftButton.SetRaw(false)));
                        break;
                    }
                    case "inspect":
                    {
                        // inspect OBJECT COMPONENT — every field of that component, this frame.
                        var parts = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        Inspector.Print(parts[0], parts.Length > 1 ? parts[1] : null);
                        break;
                    }
                    case "buttons":
                        Inspector.Buttons(arg.Trim());
                        break;
                    case "ancestry":
                        Inspector.Ancestry(arg.Trim());
                        break;
                    case "trails":
                        Inspector.Trails();
                        break;
                    case "renderers":
                        Inspector.Renderers(arg.Trim());
                        break;
                    case "lit":
                    {
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        float radius = float.Parse(a[0], CultureInfo.InvariantCulture);
                        int frames = a.Length > 1 ? int.Parse(a[1], CultureInfo.InvariantCulture) : 60;
                        var light = Inspector.LitSphere(radius);
                        if (light != null) ScriptTicker.Run("lit", light, frames);
                        break;
                    }
                    case "cradle":
                    {
                        var a = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        float radius = float.Parse(a[0], CultureInfo.InvariantCulture);
                        int frames = a.Length > 1 ? int.Parse(a[1], CultureInfo.InvariantCulture) : 60;
                        var hull = Inspector.CradleHull(radius);
                        if (hull != null) ScriptTicker.Run("cradle", hull, frames);
                        break;
                    }
                    case "timescale": Time.timeScale = float.Parse(arg.Trim(), CultureInfo.InvariantCulture); Console.WriteLine($"[input] timeScale {Time.timeScale}"); break;
                    // sky _Name=1.5 _Direction=0.1,1,0 ...: other numbers in a copy of the sky now drawn, to judge a new one
                    // without a rebuild (Tools/Build/cell_kit/sky.py). Alone: the game's own back.
                    case "sky": SkyTrial.Apply(arg); break;
                    case "lookat": Inspector.LookAt(float.Parse(arg.Trim(), CultureInfo.InvariantCulture)); break;
                    case "vessels": Inspector.Vessels(); break;
                    case "autopilot": Inspector.Autopilot(arg.Trim()); break;
                    case "party": Inspector.Party(arg.Trim()); break;
                    // netsim SPEC: the network simulator (docs/MULTIPLAYER.md §6.2), e.g. "4g", "latency=80", "down", "off".
                    case "netsim": Console.WriteLine(CosmicShore.Engine.Networking.NetSimulator.Apply(arg)); break;
                    // net [reset|json|capture N [PATH]]: the netcode's traffic and RTT (docs/MULTIPLAYER.md §6.4).
                    case "net": Console.WriteLine(CosmicShore.Engine.Networking.NetStats.Command(arg)); break;
                    // netfault SPEC: session-service faults (docs/MULTIPLAYER.md §6.3), e.g. "full", "ratelimit=3", "down", "off".
                    case "netfault": Console.WriteLine(CosmicShore.Engine.Networking.NetFaults.Apply(arg)); break;
                    case "domain": Inspector.Domain(arg.Trim()); break;
                    case "arcade": Inspector.Arcade(arg.Trim()); break;
                    case "score": Inspector.Score(arg.Trim()); break;
                    case "stage": Inspector.Stage(float.Parse(arg.Trim(), CultureInfo.InvariantCulture)); break;
                    case "animators":
                        foreach (var an in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Engine.Animator>(CosmicShore.Engine.FindObjectsSortMode.None))
                            if (an.isActiveAndEnabled && (arg.Length == 0 || an.name.Contains(arg.Trim(), StringComparison.OrdinalIgnoreCase)))
                                Console.WriteLine("[animator] " + an.DebugSummary());
                        break;
                    case "slice": Inspector.Slice(int.Parse(arg.Trim(), CultureInfo.InvariantCulture)); break;
                    case "blast":
                        Inspector.Blast(int.Parse(arg.Trim(), CultureInfo.InvariantCulture));
                        break;
                    case "markers": MarkerReport.Run(arg); break;
                    case "console": Inspector.HudCommand(arg.Trim()); break;
                    case "camera":
                        if (!FilmCamera.Set(arg)) Console.WriteLine($"[input] camera expects follow, side, orbit, wide, front, rise, arena, cell or game, with optional :key=value,..., got '{arg}'");
                        break;
                    // toybox QUERY: the menu's Toy Box, set up as the control port's own toybox does it (ToyBoxRun), on a known frame
                    case "toybox":
                        if (!ToyBoxRun.Begin(arg.Trim())) Console.WriteLine($"[input] toybox did not start with '{arg}'");
                        break;
                    case "levels": Inspector.Levels(arg); break;
                    case "bring": Inspector.Bring(arg); break;
                    case "straight":
                        if (Inspector.Straight(arg, out int straight) is { } release) _releases.Add((frame + straight, release));
                        break;
                    case "ability": Ability(arg, frame); break;
                    case "eval":
                        // eval Type.StaticMember[.member…] — read a static chain, this frame.
                        Inspector.PrintStatic(arg);
                        break;
                    default:
                        Console.WriteLine($"[input] unknown action '{verb}'");
                        break;
                }
            }
        }

        /// <summary>
        /// Presses an ability on the local pilot's vessel the way the AI pilots do (its action handler), not through a
        /// device: a device press counts as the person's input and ends the idle autopilot that flies a filmed match.
        /// </summary>
        void Ability(string arg, int frame)
        {
            var p = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            int frames = p.Length > 1 && int.TryParse(p[1], out int n) ? Math.Max(1, n) : 45;
            CosmicShore.Data.InputEvents? ev = (p.Length > 0 ? p[0].ToLowerInvariant() : "") switch
            {
                "rt" => CosmicShore.Data.InputEvents.RightStickAction,
                "lt" => CosmicShore.Data.InputEvents.LeftStickAction,
                "x" => CosmicShore.Data.InputEvents.Button1Action,
                "a" => CosmicShore.Data.InputEvents.Button2Action,
                "b" => CosmicShore.Data.InputEvents.Button3Action,
                "y" => CosmicShore.Data.InputEvents.Button4Action,
                "rb" => CosmicShore.Data.InputEvents.PayloadAction,
                "lb" => CosmicShore.Data.InputEvents.LeftShoulderAction,
                _ => null,
            };
            if (ev == null) { Console.WriteLine($"[input] ability expects rt, lt, a, b, x, y, rb or lb, got '{arg}'"); return; }
            foreach (var v in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.VesselController>(FindObjectsSortMode.None))
            {
                var status = v.VesselStatus;
                if (status?.Player == null || !status.Player.IsLocalPilot || status.ActionHandler == null) continue;
                var handler = status.ActionHandler;
                var e = ev.Value;
                handler.PerformShipControllerActions(e);
                _releases.Add((frame + frames, () => { if (handler) handler.StopShipControllerActions(e); }));
                Console.WriteLine($"[input] {v.name} fires {e} for {frames} frames");
                return;
            }
            Console.WriteLine("[input] ability: no local pilot's vessel yet");
        }

        void Tap(ButtonControl c, int frame, int frames)
        {
            c.SetRaw(true);
            ScriptHeld.Add(c);   // a tapped trigger must outlive the real pad's poll (it reads 0 at rest)
            _releases.Add((frame + Math.Max(1, frames), () => { ScriptHeld.Remove(c); c.SetRaw(false); }));
        }

        ButtonControl PadButton(string name)
        {
            object cur = Pad;
            foreach (var part in name.Split('.'))
                cur = cur.GetType().GetProperty(part)?.GetValue(cur) ?? throw new ArgumentException($"no gamepad control '{name}'");
            return (ButtonControl)cur;
        }

        static Vector2 Point(string arg)
        {
            var p = arg.Split(',');
            float x = float.Parse(p[0], CultureInfo.InvariantCulture);
            float y = float.Parse(p[1], CultureInfo.InvariantCulture);
            return new Vector2(x, Screen.height - y); // screenshot pixels → Unity screen space
        }
    }
}
