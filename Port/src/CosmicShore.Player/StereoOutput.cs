using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json;
using CosmicShore.Engine;
using CosmicShore.Gameplay;
using Silk.NET.Windowing;

namespace CosmicShore.Player
{
    /// <summary>The Xwayland surface and the depth limits Stereo KWin resolves for its output.</summary>
    sealed class StereoOutput
    {
        const string DeclareLib = "libstereo-declare.so.1";
        const string X11Lib = "libX11.so.6";
        const int FullSideBySide = 3, Game = 3, Game3D = 2;

        [StructLayout(LayoutKind.Sequential)]
        struct Limits { public double Sunk, Popped; }

        [DllImport(DeclareLib)] static extern uint stereo_supported_x11(nint display);
        [DllImport(DeclareLib)] static extern int stereo_declare_x11(nint display, nuint window, int layout, int kind, uint subkind);
        [DllImport(DeclareLib)] static extern int stereo_remove_x11(nint display, nuint window);
        [DllImport(DeclareLib)] static extern int stereo_depth_x11_get_buffer_limits(nint display, nuint window, double bufferWidth, double shownWidth, out Limits limits);
        [DllImport(X11Lib)] static extern nint XOpenDisplay(nint name);
        [DllImport(X11Lib)] static extern int XCloseDisplay(nint display);
        [DllImport(X11Lib)] static extern int XFlush(nint display);
        [DllImport(X11Lib)] static extern int XGetGeometry(nint display, nuint drawable, out nuint root,
            out int x, out int y, out uint width, out uint height, out uint border, out uint depth);

        nint _display;
        nuint _window;
        int _monoWidth;
        int _pendingFrames;
        bool _warnedDepth;
        bool _reportedLimits;

        public bool Active { get; private set; }
        public bool Enabled { get; set; } = true;

        public static bool DesktopHasStereo((int x, int y)? center)
        {
            if (!OperatingSystem.IsLinux()) return false;
            try
            {
                var start = new ProcessStartInfo("kscreen-doctor", "-j")
                    { UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true };
                if (!string.IsNullOrEmpty(Environment.GetEnvironmentVariable("WAYLAND_DISPLAY")))
                    start.Environment["QT_QPA_PLATFORM"] = "wayland";
                using var command = Process.Start(start);
                if (command == null) return false;
                var data = command.StandardOutput.ReadToEndAsync();
                var errors = command.StandardError.ReadToEndAsync();
                if (!command.WaitForExit(1500))
                {
                    command.Kill();
                    return false;
                }
                if (command.ExitCode != 0) return false;
                using var json = JsonDocument.Parse(data.GetAwaiter().GetResult());
                bool anyStereo = false;
                foreach (var output in json.RootElement.GetProperty("outputs").EnumerateArray())
                {
                    if (!output.GetProperty("connected").GetBoolean() || !output.GetProperty("enabled").GetBoolean())
                        continue;
                    string modeId = output.GetProperty("currentModeId").GetString();
                    foreach (var mode in output.GetProperty("modes").EnumerateArray())
                    {
                        if (mode.GetProperty("id").GetString() != modeId) continue;
                        bool stereo = Flag(output, "anaglyph") || Flag(output, "otherStereoFormats")
                            || mode.TryGetProperty("stereo3D", out var layout) && layout.GetInt32() != 0;
                        if (center is { } p)
                        {
                            var pos = output.GetProperty("pos");
                            var size = mode.TryGetProperty("viewSize", out var view) ? view : mode.GetProperty("size");
                            double scale = output.GetProperty("scale").GetDouble();
                            int x = pos.GetProperty("x").GetInt32(), y = pos.GetProperty("y").GetInt32();
                            double width = size.GetProperty("width").GetInt32() / scale;
                            double height = size.GetProperty("height").GetInt32() / scale;
                            if (output.TryGetProperty("rotation", out var rotation) && rotation.GetInt32() is 2 or 8)
                                (width, height) = (height, width);
                            if (p.x >= x && p.x < x + width && p.y >= y && p.y < y + height) return stereo;
                        }
                        anyStereo |= stereo;
                    }
                }
                return anyStereo;
            }
            catch (Exception e) when (e is System.ComponentModel.Win32Exception or InvalidOperationException
                or System.IO.IOException or JsonException or System.Collections.Generic.KeyNotFoundException) { return false; }
        }

        static bool Flag(JsonElement output, string name) =>
            output.TryGetProperty(name, out var value) && value.ValueKind == JsonValueKind.True;

        public static bool TryPreferX11()
        {
            if (string.IsNullOrEmpty(Environment.GetEnvironmentVariable("DISPLAY"))) return false;
            try
            {
                nint display = XOpenDisplay(0);
                if (display == 0) return false;
                XCloseDisplay(display);
                Silk.NET.GLFW.GlfwProvider.UninitializedGLFW.Value.InitHint(
                    (Silk.NET.GLFW.InitHint)0x00050003, 0x00060004);
                return true;
            }
            catch (Exception e) when (e is DllNotFoundException or EntryPointNotFoundException) { return false; }
        }

        public void SetEnabled(IView view, bool enabled)
        {
            Enabled = enabled;
            if (!enabled) { Remove(); return; }
            if (Active) return;
            if (view.Native?.X11 is not { } native)
            {
                Refused("The window has no Xwayland surface");
                return;
            }

            _display = native.Display;
            _window = native.Window;
            try
            {
                if (stereo_supported_x11(_display) < 3)
                {
                    Refused("The compositor does not advertise stereo window sizing");
                    return;
                }
                var mono = DrawableSize();
                int result = stereo_declare_x11(_display, _window, FullSideBySide, Game, Game3D);
                if (result != 0)
                {
                    Refused($"The compositor refused the 3D declaration ({result})");
                    return;
                }
                _monoWidth = mono.width;
                _pendingFrames = 0;
                _warnedDepth = _reportedLimits = false;
                Active = Camera.StereoOutput = true;
                XFlush(_display);
            }
            catch (Exception e) when (e is DllNotFoundException or EntryPointNotFoundException)
            {
                Remove();
                Refused("No compatible libstereo-declare or X11 library is available");
            }
        }

        public (int width, int height) DrawableSize()
        {
            // Xwayland sends a synthetic ConfigureNotify at one eye's size so input and UI
            // retain their logical coordinates. Query the backing drawable for the GL viewport.
            int found = XGetGeometry(_display, _window, out _, out _, out _, out uint width, out uint height, out _, out _);
            return found == 0 ? (0, 0) : ((int)width, (int)height);
        }

        public bool AwaitFrameBuffer(int width)
        {
            if (!Active || _monoWidth == 0) return false;
            if (width >= 2 * _monoWidth)
            {
                _monoWidth = 0;
                return false;
            }
            if (++_pendingFrames < 120) return true;
            Remove();
            Refused("The compositor did not size the window for both eyes");
            return false;
        }

        public void Remove()
        {
            if (!Active) return;
            Active = Camera.StereoOutput = false;
            stereo_remove_x11(_display, _window);
            XFlush(_display);
        }

        void Refused(string reason)
        {
            Enabled = false;
            Console.Error.WriteLine($"[stereo] {reason}. The picture stays 2D.");
        }

        public void Fit(Camera camera, int eyeWidth, float paniniScale)
        {
            var target = camera.GetComponent<CustomCameraController>()?.FollowTarget;
            float near = camera.nearClipPlane;
            float distance = target == null ? camera.stereoConvergence
                : Vector3.Dot(camera.transform.forward, target.position - camera.transform.position);
            float plane = Math.Max(distance, 2f * near);
            camera.stereoConvergence = plane;
            camera.stereoSeparation = 0f;
            if (camera.orthographic || near <= 0) return;

            // The buffer and shown widths are equal here. The library selects the actual output
            // and applies its scale; this window's size changes only the projection's focal length.
            int status;
            Limits limits = default;
            try { status = stereo_depth_x11_get_buffer_limits(_display, _window, eyeWidth, eyeWidth, out limits); }
            catch (EntryPointNotFoundException) { status = -95; }
            if (status != 0)
            {
                if (!_warnedDepth && _pendingFrames++ >= 12)
                {
                    _warnedDepth = true;
                    Console.Error.WriteLine($"[stereo] The desktop did not deliver depth limits ({status}). Both eyes show the same view.");
                }
                return;
            }
            if (!_reportedLimits)
            {
                _reportedLimits = true;
                Console.WriteLine($"[stereo] Desktop depth limits in eye pixels, sunk {limits.Sunk:0.###}, popped {limits.Popped:0.###}.");
            }

            // Infinity is the far bound. The clipping plane bounds every finite point in front
            // of the screen, including animated geometry that enters during this frame.
            double focal = Math.Abs(camera.projectionMatrix.m00) * eyeWidth * 0.5 * paniniScale;
            if (focal <= 0) return;
            double sunk = limits.Sunk * plane / focal;
            double popped = limits.Popped / (focal * (1d / near - 1d / plane));
            camera.stereoSeparation = (float)Math.Max(0d, Math.Min(sunk, popped));
        }
    }
}
