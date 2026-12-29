using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Net.Sockets;
using System.Numerics;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using ImGuiNET;
using Silk.NET.OpenGL;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The new window's engines: A (PLAY's own game, rebuilt and reloaded after every turn) and, in Reel, B (a second
    /// engine from the same build, for the second take). Each runs hidden with <c>--link</c>: its frames arrive over
    /// shared memory at the engine's own rate (<see cref="EngineLinkClient"/>), the person's input goes back the same
    /// way while they play a view, and commands (a level, a value, what is under a pixel) go through its control port.
    /// </summary>
    public sealed partial class LauncherApp
    {
        sealed class FocusEngine
        {
            public readonly string Name;
            public FocusEngine(string name) { Name = name; }
            public int Port;
            public EngineLinkClient? Link;
            public Process? Proc;                 // B only: A is the job runner's game
            public uint Tex;
            public int W, H;                      // the last frame's size
            public byte[]? Buf;
            public int Seen;                      // frames shown since it started
            public DateTime StartedAt;
            public (int w, int h) Asked;          // the render size last sent with `resize`
            public (int w, int h) Want;
            public DateTime WantAt;
            public Vector2 ImgA, ImgB;            // where the frame was drawn this frame
            public float Scale = 1;               // screen pixels per frame pixel
            public float Fps, SimMs;
            public bool Running(LauncherApp app) => Name == "A" ? app._jobs.GameRunning : Proc is { HasExited: false };
        }

        static readonly HttpClient FocusHttp = new() { Timeout = TimeSpan.FromSeconds(20) };
        readonly FocusEngine _engA = new("A"), _engB = new("B");
        FocusEngine? _playing;                    // the view that has the person's keys and mouse
        bool _engineWanted, _engineReload;
        TestSceneLink.Scene? _linkScene;          // the link this window was opened from: its level is picked, and A's first start is its own
        bool _linkStarted;

        static int FreePort()
        {
            var l = new TcpListener(IPAddress.Loopback, 0);
            l.Start();
            int port = ((IPEndPoint)l.LocalEndpoint).Port;
            l.Stop();
            return port;
        }

        static string LinkBase(FocusEngine e) => Path.Combine(LauncherSettings.DataDir, "link", $"{e.Name.ToLowerInvariant()}-{e.Port}");

        /// <summary>The level arguments the engines start with: the picked arcade card at the picked intensity, or the menu.</summary>
        string[] LevelArgs() => CurrentLevel is not { } card ? Array.Empty<string>()
            : new[] { "--arcade", card.Mode, "--arcade-intensity", LevelIntensity(card).ToString(CultureInfo.InvariantCulture) };

        string[] EngineArgs(FocusEngine e)
        {
            (int w, int h) size = e.Want.w > 0 ? e.Want : (1280, 720);
            var args = new System.Collections.Generic.List<string>
            {
                "--hidden", "--size", $"{size.w}x{size.h}", "--control-port", e.Port.ToString(CultureInfo.InvariantCulture), "--link", LinkBase(e),
            };
            // where a link wanted its window means nothing here: the level is in this window's view
            args.AddRange(e == _engA && _linkScene is { } scene && !_linkStarted ? (scene with { At = null }).PlayerArgs() : LevelArgs());
            e.Asked = size;
            return args.ToArray();
        }

        void ResetEngine(FocusEngine e)
        {
            e.Link?.Dispose();
            e.Link = null;
            e.Seen = 0; e.W = e.H = 0; e.Fps = 0;
            if (_playing == e) _playing = null;
        }

        /// <summary>Every frame on the page: start, reload or stop the engines as the page needs, and pull their newest frames.</summary>
        void EnginesTick()
        {
            if (_engineReload && !_jobs.Busy && !_chat.Busy && !_turnBusy)
            {
                _engineReload = false;
                _jobs.StopGame();
                StopEngineB();
                _engineWanted = true;
            }
            if (_engineWanted && !_jobs.Busy && !_jobs.GameRunning)
            {
                _engineWanted = false;
                ResetEngine(_engA);
                _engA.Port = FreePort();
                _engA.Link = new EngineLinkClient(LinkBase(_engA));
                _engA.StartedAt = DateTime.UtcNow;
                _chat.GamePort = _engA.Port;
                // a link's game has its sound, as it has when it opens with no window of Amoebius; the window's own is silent
                bool link = _linkScene != null && !_linkStarted;
                _jobs.Play(EngineArgs(_engA), silent: !link);
                _linkStarted = true;
            }
            bool reel = _layout == FocusLayout.Reel;
            if (reel && _engB.Proc == null && _jobs.GameRunning && !_jobs.Busy && File.Exists(_jobs.PlayerExe)) StartEngineB();
            if (!reel && _engB.Proc != null) StopEngineB();
            Pull(_engA);
            Pull(_engB);
        }

        void StartEngineB()
        {
            ResetEngine(_engB);
            _engB.Port = FreePort();
            _engB.Link = new EngineLinkClient(LinkBase(_engB));
            _engB.Want = _engA.Want;
            _engB.StartedAt = DateTime.UtcNow;
            string profile = (string.IsNullOrWhiteSpace(_s.Profile) ? "amoebius" : _s.Profile.Trim()) + "-reel";
            _engB.Proc = _jobs.StartEngine(EngineArgs(_engB), profile);
        }

        /// <summary>The window closes: its engines go with it. They are hidden, so nobody could close them afterwards. A
        /// game PLAY opened in a window of its own stays (it has no link).</summary>
        void CloseEngines()
        {
            if (_engA.Link != null) _jobs.StopGame();
            StopEngineB();
        }

        void StopEngineB()
        {
            try { if (_engB.Proc is { HasExited: false } p) p.Kill(entireProcessTree: true); } catch (InvalidOperationException) { }
            _engB.Proc?.Dispose();
            _engB.Proc = null;
            ResetEngine(_engB);
        }

        unsafe void Pull(FocusEngine e)
        {
            if (e.Link == null || !e.Link.TryFrame(ref e.Buf)) return;
            int w = e.Link.Width, h = e.Link.Height;
            if (e.Tex == 0)
            {
                e.Tex = _gl.GenTexture();
                _gl.BindTexture(TextureTarget.Texture2D, e.Tex);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter, (int)TextureMinFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMagFilter, (int)TextureMagFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapS, (int)TextureWrapMode.ClampToEdge);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapT, (int)TextureWrapMode.ClampToEdge);
            }
            _gl.BindTexture(TextureTarget.Texture2D, e.Tex);
            fixed (byte* p = e.Buf)
            {
                if (w == e.W && h == e.H) _gl.TexSubImage2D(TextureTarget.Texture2D, 0, 0, 0, (uint)w, (uint)h, PixelFormat.Rgba, PixelType.UnsignedByte, p);
                else _gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgba, (uint)w, (uint)h, 0, PixelFormat.Rgba, PixelType.UnsignedByte, p);
            }
            e.W = w; e.H = h;
            e.Seen++;
            if (e.Link.FrameMs > 0) e.Fps = e.Fps <= 0 ? 1000f / e.Link.FrameMs : e.Fps * 0.9f + 100f / e.Link.FrameMs;
            e.SimMs = e.Link.SimMs;
        }

        string EngineStatus(FocusEngine e)
        {
            if (e.Name == "A")
            {
                if (_jobs.Busy) return _jobs.Stage;
                if (_jobs.GameRunning && _engA.Link == null) return "the game PLAY started is still open: close it, or press Reload";
                if (_engineReload || _engineWanted) return "reloading";
                if (!_jobs.GameRunning) return _jobs.LastOk == false ? "build failed - see Claude's steps, or press Reload" : "engine stopped";
            }
            else if (e.Proc == null) return _jobs.GameRunning ? "starting take B" : "take B starts when A is up";
            if (e.Seen == 0) return (DateTime.UtcNow - e.StartedAt).TotalSeconds > 4 ? "engine booting" : "engine starting";
            return "live";
        }

        bool Live(FocusEngine e) => e.Seen > 0 && e.Running(this) && (e.Name != "A" || !_jobs.Busy)
                                    && e.Link != null && (DateTime.UtcNow - e.Link.LastFrameAt).TotalSeconds < 3;

        /// <summary>
        /// Draws an engine's frame in a slot, keeps the engine rendering at the slot's own pixel size, and passes the
        /// person's input to it while this view has it. Alt+click asks about what is under the pointer instead.
        /// </summary>
        void DrawEngineView(FocusEngine e, Vector2 a, Vector2 b, string? tag)
        {
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(a, b, Membrane.U(new Vector4(0.016f, 0.024f, 0.043f, 1f)));
            var px = (b - a) * ImGui.GetIO().DisplayFramebufferScale;
            int ww = Math.Clamp((int)px.X & ~1, 320, 2560), wh = Math.Clamp((int)px.Y & ~1, 180, 1600);
            if ((ww, wh) != e.Want) { e.Want = (ww, wh); e.WantAt = DateTime.UtcNow; }
            if (e.Want != e.Asked && e.Port > 0 && e.Seen > 0 && (DateTime.UtcNow - e.WantAt).TotalMilliseconds > 300)
            {
                e.Asked = e.Want;
                _ = Command(e, "resize", $"{e.Want.w}x{e.Want.h}");
            }

            bool live = Live(e);
            if (e.Tex != 0 && e.W > 0)
            {
                float scale = Math.Min((b.X - a.X) / e.W, (b.Y - a.Y) / e.H);
                var sz = new Vector2(e.W, e.H) * scale;
                e.ImgA = (a + b) * 0.5f - sz * 0.5f;
                e.ImgB = e.ImgA + sz;
                e.Scale = scale;
                dl.AddImage((IntPtr)e.Tex, e.ImgA, e.ImgB, new Vector2(0, 1), new Vector2(1, 0));
                if (!live) dl.AddRectFilled(e.ImgA, e.ImgB, Membrane.U(Membrane.Ink, 0.6f));
            }
            else { e.ImgA = a; e.ImgB = b; e.Scale = 1; }
            if (!live)
                Membrane.Centered(dl, Neon.Strong, 16, a, b, Membrane.U(_jobs.Busy || EngineStatus(e) != "live" ? Membrane.Amber : Membrane.Mute), EngineStatus(e));
            if (tag != null)
            {
                var ta = a + new Vector2(12, 12);
                dl.AddRectFilled(ta, ta + new Vector2(28, 28), Membrane.U(Membrane.Plasma), 8);
                Membrane.Centered(dl, Neon.Strong, 15, ta, ta + new Vector2(28, 28), Membrane.U(Membrane.On), tag);
            }
            if (_playing == e) dl.AddRect(a, b, Membrane.U(Membrane.Plasma, 0.75f), 0, ImDrawFlags.None, 2f);

            ImGui.SetCursorScreenPos(a);
            ImGui.InvisibleButton("##view" + e.Name, b - a);
            if (!live) return;
            var io = ImGui.GetIO();
            bool hovered = ImGui.IsItemHovered();
            if (hovered && ImGui.IsMouseClicked(ImGuiMouseButton.Left))
            {
                if (io.KeyAlt) { PointAsk(e, ToFrame(e, io.MousePos), io.MousePos); return; }
                _playing = e;
            }
            // Right-click asks too, while the view is not being played (when it is, the right button is the game's).
            if (hovered && _playing != e && ImGui.IsMouseClicked(ImGuiMouseButton.Right)) { PointAsk(e, ToFrame(e, io.MousePos), io.MousePos); return; }
            if (_playing != e) { e.Link?.SendInput(false, default, 0, default, default); return; }
            Span<bool> keys = stackalloc bool[EngineLinkClient.KeyCount];
            foreach (var (key, engine) in EngineLinkClient.Keys) if (ImGui.IsKeyDown(key)) keys[engine] = true;
            int buttons = (io.MouseDown[0] && !io.KeyAlt ? 1 : 0) | (io.MouseDown[1] ? 2 : 0) | (io.MouseDown[2] ? 4 : 0);
            var wheel = hovered ? new Vector2(io.MouseWheelH, io.MouseWheel) : default;
            e.Link!.SendInput(true, ToFrame(e, io.MousePos), buttons, wheel, keys);
        }

        static Vector2 ToFrame(FocusEngine e, Vector2 screen) =>
            e.W == 0 ? default : Vector2.Clamp((screen - e.ImgA) / e.Scale, Vector2.Zero, new Vector2(e.W - 1, e.H - 1));

        /// <summary>One control-port command; the reply's JSON, or null when the engine is not answering.</summary>
        async Task<JsonElement?> Command(FocusEngine e, string cmd, string arg = "")
        {
            if (e.Port == 0) return null;
            try
            {
                var body = new StringContent(JsonSerializer.Serialize(new { cmd, arg }), Encoding.UTF8, "application/json");
                using var resp = await FocusHttp.PostAsync($"http://127.0.0.1:{e.Port}/", body);
                using var doc = JsonDocument.Parse(await resp.Content.ReadAsStringAsync());
                return doc.RootElement.Clone();
            }
            catch (Exception) { return null; }
        }

        static string Output(JsonElement? r) => r is { } j && j.TryGetProperty("output", out var o) ? o.GetString() ?? "" : "";

        /// <summary>The picked level on every running engine: the arcade card at the intensity, or back to the menu.</summary>
        void PlayLevelNow()
        {
            foreach (var e in new[] { _engA, _engB })
            {
                if (!e.Running(this) || e.Port == 0) continue;
                _ = CurrentLevel is not { } card ? Command(e, "menu") : Command(e, "play", $"{card.Mode} {LevelIntensity(card)}");
            }
        }

        /// <summary>A picture of A as the person sees it, for Claude to look at (the dock's Frame toggle): the engine writes the PNG.</summary>
        async Task<string?> FrameForClaude()
        {
            if (!Live(_engA)) return null;
            // Under the sessions folder, which every chat may read (its --add-dir); only the newest twenty are kept.
            var dir = Path.Combine(LauncherJobs.SessionsDir, "frames");
            Directory.CreateDirectory(dir);
            foreach (var old in new DirectoryInfo(dir).GetFiles("frame-*.png").OrderByDescending(f => f.Name).Skip(20))
                try { old.Delete(); } catch (IOException) { }
            string path = Path.Combine(dir, $"frame-{DateTime.Now:yyyyMMdd-HHmmss}.png");
            var r = await Command(_engA, "screenshot", path);
            return r != null && File.Exists(path) ? path : null;
        }
    }
}
