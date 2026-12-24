using System;
using System.Globalization;
using System.Runtime.InteropServices;
using Silk.NET.Maths;
using Silk.NET.Windowing;

namespace CosmicShore.Player
{
    /// <summary>
    /// A player kept by a host app (<c>--owner HWND</c>, the Froglet Hub's warm engine): while shown, the game's window
    /// belongs to the host's window, so it stays in front of the host and only the host, hides and comes back with it, has
    /// no taskbar button of its own, and the player closes when the host is gone. The host starts it
    /// <c>--hidden --borderless</c> with a control port and tells it where to be: <c>window place X,Y,WxH</c>,
    /// <c>window show</c>, <c>window hide</c> (<see cref="ControlServer"/>). While hidden with nothing asked of it,
    /// the player idles (a few ticks a second, nothing drawn) so a warm engine costs the PC next to nothing. While it is
    /// hidden it also runs below normal priority, and its boot draws only a few frames a second
    /// (<see cref="Foreground"/>, PlayerWindow.HostBooting), so the host stays quick while the engine starts.
    /// <para>Ownership is Windows only (user32). On other systems the window commands still work; the window is
    /// then an ordinary top-level one.</para>
    /// </summary>
    internal static class HostWindow
    {
        /// <summary>--owner: the host window's handle as a decimal number (0 = no host).</summary>
        public static long Owner;

        const int GWL_EXSTYLE = -20, GWLP_HWNDPARENT = -8;
        const long WS_EX_TOOLWINDOW = 0x80, WS_EX_APPWINDOW = 0x40000;

        [DllImport("user32.dll", EntryPoint = "GetWindowLongPtrW")] static extern IntPtr GetWindowLongPtr(IntPtr hWnd, int index);
        [DllImport("user32.dll", EntryPoint = "SetWindowLongPtrW")] static extern IntPtr SetWindowLongPtr(IntPtr hWnd, int index, IntPtr value);
        [DllImport("user32.dll")] static extern bool IsWindow(IntPtr hWnd);
        [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr hWnd);

        static long _checkedAt;

        /// <summary>
        /// Priority follows the window (Shombith, 2026-12-21: the Atlas was slow while the engine started): normal while the
        /// level is shown and played, below normal while hidden, so a warm engine never takes time the host needs. An AI
        /// seat plays while hidden and keeps normal priority. Windows only: elsewhere raising it again needs a privilege.
        /// </summary>
        public static void Foreground(bool shown)
        {
            if (Owner == 0 || !OperatingSystem.IsWindows()) return;
            var want = shown || AiSeat.On ? System.Diagnostics.ProcessPriorityClass.Normal : System.Diagnostics.ProcessPriorityClass.BelowNormal;
            try
            {
                using var me = System.Diagnostics.Process.GetCurrentProcess();
                if (me.PriorityClass != want) me.PriorityClass = want;
            }
            catch (Exception e) { Console.WriteLine("[host] priority: " + e.Message); }
        }

        /// <summary>
        /// Called once, while ours is still hidden: no taskbar button (the level is part of the host's window, not an app
        /// of its own). The host's window becomes our owner only while ours is shown (<see cref="Own"/>): a cross-process
        /// owner joins the two windows' input queues, so while the player's thread was busy booting or loading a level
        /// the host could not be used at all (Shombith, 2026-12-21: "when the engine is starting, I cannot use the
        /// Froglet Hub application at all").
        /// </summary>
        public static void Attach(IView view)
        {
            if (Owner == 0) return;
            Foreground(view is IWindow { IsVisible: true });
            if (!OperatingSystem.IsWindows()) { Console.WriteLine("[host] --owner needs Windows: the window stays its own"); return; }
            try
            {
                IntPtr mine = view.Native?.Win32?.Hwnd ?? IntPtr.Zero;
                if (mine == IntPtr.Zero) return;
                long ex = GetWindowLongPtr(mine, GWL_EXSTYLE).ToInt64();
                SetWindowLongPtr(mine, GWL_EXSTYLE, new IntPtr((ex & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW));
            }
            catch (Exception e) { Console.WriteLine("[host] could not attach: " + e.Message); }
        }

        static bool _owned;

        /// <summary>The host's window owns ours while ours is shown (it stays in front of the host, and goes with it), and
        /// lets go of it when hidden, so the host never waits on a player that is busy behind it.</summary>
        static void Own(IView view, bool on)
        {
            if (Owner == 0 || !OperatingSystem.IsWindows() || on == _owned) return;
            try
            {
                IntPtr mine = view.Native?.Win32?.Hwnd ?? IntPtr.Zero, host = new IntPtr(Owner);
                if (mine == IntPtr.Zero || (on && !IsWindow(host))) return;
                SetWindowLongPtr(mine, GWLP_HWNDPARENT, on ? host : IntPtr.Zero);
                _owned = on;
                Console.WriteLine(on ? $"[host] window owned by {Owner}" : "[host] window let go of its owner");
            }
            catch (Exception e) { Console.WriteLine("[host] could not change the owner: " + e.Message); }
        }

        /// <summary>False once the host's window is gone (checked about once a second): the player then closes.</summary>
        public static bool HostAlive()
        {
            if (Owner == 0 || !OperatingSystem.IsWindows()) return true;
            long now = Environment.TickCount64;
            if (now - _checkedAt < 1000) return true;
            _checkedAt = now;
            try { return IsWindow(new IntPtr(Owner)); } catch (Exception) { return true; }
        }

        /// <summary>
        /// The control port's <c>window ARG</c>. Answers what it did; an answer that starts with "bad " is a refusal.
        /// <paramref name="shown"/> is called with true when the window is shown or placed (it then draws at its own
        /// size, not the hidden run's fixed one).
        /// </summary>
        public static string Command(IView view, string arg, Action shown)
        {
            if (view is not IWindow w) return "bad: this player has no desktop window";
            var words = (arg ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries);
            string verb = words.Length > 0 ? words[0] : "state";
            switch (verb)
            {
                case "show":
                    shown();
                    Foreground(true);
                    Own(view, true);
                    w.IsVisible = true;
                    w.Focus();
                    break;
                case "hide":
                    w.IsVisible = false;
                    Own(view, false);
                    Foreground(false);
                    GiveFocusBack();
                    break;
                case "place":
                    if (words.Length != 2 || !TryPlace(words[1], out var at, out var size)) return "bad place: window place X,Y,WxH";
                    shown();
                    w.Position = at;
                    w.Size = size;
                    Own(view, w.IsVisible);
                    Foreground(w.IsVisible); // a hidden window can be placed ahead of its show
                    break;
                case "state": break;
                default: return $"bad verb '{verb}': show, hide, place X,Y,WxH, state";
            }
            return string.Create(CultureInfo.InvariantCulture, $"{(w.IsVisible ? "shown" : "hidden")} at {w.Position.X},{w.Position.Y} size {w.Size.X}x{w.Size.Y}");
        }

        /// <summary>"X,Y,WxH" in desktop pixels, within what a desktop can hold.</summary>
        public static bool TryPlace(string s, out Vector2D<int> at, out Vector2D<int> size)
        {
            at = default; size = default;
            var p = s.Split(',');
            if (p.Length != 3) return false;
            var wh = p[2].Split('x');
            if (wh.Length != 2) return false;
            const NumberStyles n = NumberStyles.AllowLeadingSign;
            var inv = CultureInfo.InvariantCulture;
            if (!int.TryParse(p[0], n, inv, out int x) || !int.TryParse(p[1], n, inv, out int y)
                || !int.TryParse(wh[0], NumberStyles.None, inv, out int width) || !int.TryParse(wh[1], NumberStyles.None, inv, out int height)) return false;
            if (Math.Abs(x) > 32000 || Math.Abs(y) > 32000 || width < 160 || height < 120 || width > 16000 || height > 16000) return false;
            at = new Vector2D<int>(x, y);
            size = new Vector2D<int>(width, height);
            return true;
        }

        /// <summary>A hidden level must not keep the keyboard: the host's window is in front again.</summary>
        static void GiveFocusBack()
        {
            if (Owner == 0 || !OperatingSystem.IsWindows()) return;
            try { SetForegroundWindow(new IntPtr(Owner)); } catch (Exception) { }
        }
    }
}
