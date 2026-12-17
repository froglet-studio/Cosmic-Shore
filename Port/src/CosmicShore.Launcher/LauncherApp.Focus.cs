using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Net.Sockets;
using System.Numerics;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using ImGuiNET;
using Silk.NET.OpenGL;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// FOCUS: Amoebius the way Koto (Before the Sky's engine) is worked on - one Claude prompt beside the live game,
    /// nothing else on screen, and Claude doing the whole development (the game and the engine, <see cref="ClaudeChat.Scope.Focus"/>).
    /// The game runs hidden (<c>--hidden --control-port N</c>); this page pulls its frames through the control port
    /// (<c>screenshot X.rgba</c>, the raw read-back), forwards clicks, drags, the wheel and keys to it as <c>do</c> verbs,
    /// and rebuilds and reloads it by itself after every Claude turn that changed files.
    /// </summary>
    public sealed partial class LauncherApp
    {
        const string FocusSize = "1280x720";
        static readonly HttpClient FocusHttp = new() { Timeout = TimeSpan.FromSeconds(20) };

        int _focusPort;
        bool _focusAtStart;
        bool _focusWanted;          // the page asked for a game; START is pending until the job runner is free
        bool _focusReload;          // a Claude turn changed files: stop, rebuild and start again
        bool _focusBusyWas;
        bool _focusKeys;            // the game view has the keyboard (clicked last), not the prompt
        uint _focusTex;
        int _focusW, _focusH;       // the game's frame size, in the pixels the control port's verbs use
        int _focusPolling;          // 1 while the frame loop runs
        DateTime _focusFrameAt;
        Vector2? _focusPress;       // where a left press started on the view (a click, or a drag when it moves)
        readonly object _focusLock = new();
        byte[]? _focusFrame;
        int _focusFrameW, _focusFrameH;
        int _focusSeen;

        /// <summary>Opens FOCUS: its own chat (reused across visits), and the game started hidden if it is not running yet.</summary>
        void EnterFocus()
        {
            _page = Page.Focus;
            var chat = _chats.All.FirstOrDefault(c => c.CurrentScope == ClaudeChat.Scope.Focus) ?? _chats.New(ClaudeChat.Scope.Focus);
            _chats.Show(chat);
            if (!_chatDetected) { _chatDetected = true; Task.Run(() => { chat.Detect(); chat.RefreshAuth(); }); }
            if (!_jobs.GameRunning || _focusPort == 0) _focusWanted = true;
        }

        void ExitFocus()
        {
            _page = Page.Play;
            _chats.Show(_chats.All.FirstOrDefault(c => c.CurrentScope == ClaudeChat.Scope.Game) ?? _chats.New());
        }

        static int FreePort()
        {
            var l = new TcpListener(IPAddress.Loopback, 0);
            l.Start();
            int port = ((IPEndPoint)l.LocalEndpoint).Port;
            l.Stop();
            return port;
        }

        /// <summary>Starts (or restarts) the hidden game when the job runner is free: PLAY's own build and launch, with the view's arguments.</summary>
        void FocusTick()
        {
            // A turn that changed files is reloaded once it ends: the engine and the game's scripts are both rebuilt by PLAY.
            bool busy = _chat.Busy;
            if (_focusBusyWas && !busy && _chat.CurrentScope == ClaudeChat.Scope.Focus && _chat.LastRunEdits > 0) _focusReload = true;
            _focusBusyWas = busy;
            if (_focusReload && !_jobs.Busy && !busy)
            {
                _focusReload = false;
                _jobs.StopGame();
                _focusWanted = true;
            }
            if (_focusWanted && !_jobs.Busy && !_jobs.GameRunning)
            {
                _focusWanted = false;
                _focusPort = FreePort();
                _chat.GamePort = _focusPort;
                _focusW = _focusH = 0;
                _focusSeen = 0;
                _jobs.Play(new[] { "--hidden", "--size", FocusSize, "--control-port", _focusPort.ToString(CultureInfo.InvariantCulture) });
            }
            if (_jobs.GameRunning && _focusPort > 0 && Interlocked.CompareExchange(ref _focusPolling, 1, 0) == 0)
                Task.Run(FocusPoll);
            UploadFocusFrame();
        }

        /// <summary>Pulls frames while the page is open and the game runs: one request at a time, about ten a second.</summary>
        async Task FocusPoll()
        {
            var path = Path.Combine(LauncherSettings.DataDir, $"focus-{_focusPort}.rgba");
            int port = _focusPort;
            try
            {
                while (_page == Page.Focus && _jobs.GameRunning && port == _focusPort)
                {
                    var reply = await FocusCommand("screenshot", path);
                    if (reply is { } r && r.TryGetProperty("width", out var w) && r.TryGetProperty("height", out var h) && File.Exists(path))
                    {
                        var bytes = await File.ReadAllBytesAsync(path);
                        int fw = w.GetInt32(), fh = h.GetInt32();
                        if (bytes.Length == fw * fh * 4)
                            lock (_focusLock) { _focusFrame = bytes; _focusFrameW = fw; _focusFrameH = fh; }
                    }
                    else await Task.Delay(500);   // still booting: the port opens a moment after the process starts
                    await Task.Delay(80);
                }
            }
            catch (Exception) { /* the game closed between frames */ }
            finally { Interlocked.Exchange(ref _focusPolling, 0); }
        }

        /// <summary>One control-port command; null when the game is not answering (not up yet, or closed).</summary>
        async Task<JsonElement?> FocusCommand(string cmd, string arg)
        {
            if (_focusPort == 0) return null;
            try
            {
                var body = new StringContent(JsonSerializer.Serialize(new { cmd, arg }), Encoding.UTF8, "application/json");
                using var resp = await FocusHttp.PostAsync($"http://127.0.0.1:{_focusPort}/", body);
                using var doc = JsonDocument.Parse(await resp.Content.ReadAsStringAsync());
                return doc.RootElement.TryGetProperty("ok", out var ok) && ok.GetBoolean() ? doc.RootElement.Clone() : null;
            }
            catch (Exception) { return null; }
        }

        void FocusDo(string verb) => _ = FocusCommand("do", verb);

        unsafe void UploadFocusFrame()
        {
            byte[]? frame; int w, h;
            lock (_focusLock) { frame = _focusFrame; w = _focusFrameW; h = _focusFrameH; _focusFrame = null; }
            if (frame == null) return;
            if (_focusTex == 0)
            {
                _focusTex = _gl.GenTexture();
                _gl.BindTexture(TextureTarget.Texture2D, _focusTex);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter, (int)TextureMinFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMagFilter, (int)TextureMagFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapS, (int)TextureWrapMode.ClampToEdge);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapT, (int)TextureWrapMode.ClampToEdge);
            }
            _gl.BindTexture(TextureTarget.Texture2D, _focusTex);
            fixed (byte* p = frame)
                _gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgba, (uint)w, (uint)h, 0, PixelFormat.Rgba, PixelType.UnsignedByte, p);
            _focusW = w; _focusH = h;
            _focusFrameAt = DateTime.UtcNow;
            _focusSeen++;
        }

        // ---------------------------------------------------------------- the page

        void DrawFocus(Vector2 size)
        {
            FocusTick();
            var dl = ImGui.GetWindowDrawList();
            const float barH = 48, pad = 16;
            DrawFocusBar(new Vector2(0, 0), new Vector2(size.X, barH));

            float chatW = Math.Clamp(size.X * 0.36f, 420, 640);
            var ca = new Vector2(pad, barH + pad);
            var cb = new Vector2(pad + chatW, size.Y - pad);
            DrawFocusChat(ca, cb);

            var ga = new Vector2(cb.X + pad, barH + pad);
            var gb = new Vector2(size.X - pad, size.Y - pad);
            DrawFocusGame(dl, ga, gb);
        }

        void DrawFocusBar(Vector2 a, Vector2 b)
        {
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(a, b, Neon.U(Neon.Space0, 0.8f));
            dl.AddLine(new Vector2(a.X, b.Y), b, Neon.U(Neon.Ink, 0.08f));
            Neon.PrismIcon(dl, new Vector2(18, 10), 26, 1f, Neon.Time);
            Neon.GlowText(dl, Neon.Heading, 22, new Vector2(56, 12), Neon.Cyan, "AMOEBIUS", 0.6f);
            dl.AddText(Neon.Small, 14, new Vector2(196, 18), Neon.U(Neon.Dim), $"FOCUS  ·  {_s.Branch}  ·  {FocusGameStatus()}");

            float x = b.X - 16;
            void Right(string id, string label, float w, Action act, bool enabled = true, string? tip = null)
            {
                x -= w;
                ImGui.SetCursorScreenPos(new Vector2(x, 9));
                if (SmallButton(label, w, enabled)) act();
                if (tip != null) Neon.Tooltip(tip);
                x -= 8;
            }
            Right("exit", "EXIT FOCUS", 120, ExitFocus, tip: "Back to the full launcher. The game and the chat keep running.");
            Right("restart", _jobs.GameRunning ? "RELOAD" : "START", 96, () => { _jobs.StopGame(); _focusWanted = true; }, !_jobs.Busy,
                "Rebuild the game and the engine from the workspace and start it again in the view.");
            bool auto = _chat.AutoAllowed;
            Right("auto", auto ? "AUTO ON" : "AUTO OFF", 104, () => { if (auto) _chat.AutoAllowed = false; else AskAuto(); }, true,
                "AUTO lets Claude run commands (git, scripts) without asking. Off, it still edits files and uses the engine's tools.");
        }

        string FocusGameStatus()
        {
            if (_jobs.Busy) return _jobs.Stage;
            if (_focusReload || _focusWanted) return "reloading";
            if (!_jobs.GameRunning) return _jobs.LastOk == false ? "build failed - see the chat or press START" : "game stopped";
            if (_focusSeen == 0) return "game starting";
            return "game live";
        }

        void DrawFocusChat(Vector2 a, Vector2 b)
        {
            var dl = ImGui.GetWindowDrawList();
            if (_chat.Cli == null) { DrawChatInstall(dl, a, b); return; }
            float inputH = 84, statusH = 24;
            var ta = a;
            var tb = new Vector2(b.X, b.Y - inputH - statusH - 14);
            Neon.ChamferFill(dl, ta, tb, 10, Neon.U(Neon.Space0, 0.74f));
            ImGui.SetCursorScreenPos(ta + new Vector2(16, 12));
            ImGui.BeginChild("##focuschat", tb - ta - new Vector2(32, 24));
            _chat.Snapshot(_chatSnap);
            float wrap = tb.X - ta.X - 90;
            if (_chatSnap.Count == 0) DrawFocusWelcome();
            foreach (var it in _chatSnap) DrawChatItem(it, wrap);
            if (_chat.Busy) DrawWorking();
            if (_chatSnap.Count != _chatSeen || _chat.Busy != _chatBusyWas) { ImGui.SetScrollHereY(1f); _chatSeen = _chatSnap.Count; _chatBusyWas = _chat.Busy; }
            ImGui.EndChild();
            DrawChatStatus(new Vector2(a.X + 4, tb.Y + 6), b.X);
            DrawFocusInput(a, b, inputH);
            if (ImGui.IsMouseClicked(ImGuiMouseButton.Left) && ImGui.IsMouseHoveringRect(a, b)) _focusKeys = false;
        }

        /// <summary>The prompt: one box and SEND (STOP while Claude works). Enter sends, Ctrl+Enter is a new line.</summary>
        void DrawFocusInput(Vector2 a, Vector2 b, float inputH)
        {
            var ia = new Vector2(a.X, b.Y - inputH);
            const float sendW = 104;
            ImGui.SetCursorScreenPos(ia);
            bool send = ImGui.InputTextMultiline("##focusin", ref _chatInput, 8000, new Vector2(b.X - a.X - sendW - 10, inputH),
                ImGuiInputTextFlags.CtrlEnterForNewLine | ImGuiInputTextFlags.EnterReturnsTrue);
            if (ImGui.IsItemActivated()) _focusKeys = false;
            if (_chatInput.Length == 0 && !ImGui.IsItemActive())
                ImGui.GetWindowDrawList().AddText(Neon.Small, 15, ia + new Vector2(10, 8), Neon.U(Neon.Dim, 0.8f), "Tell Claude what to change");
            ImGui.SetCursorScreenPos(new Vector2(b.X - sendW, ia.Y));
            bool can = !_chat.Busy && _chatInput.Trim().Length > 0;
            if (_chat.Busy)
            {
                if (Neon.Button("focusstop", "STOP", new Vector2(sendW, inputH), Neon.Red, Neon.Heading, 22)) _chat.Stop();
            }
            else if (Neon.Button("focussend", "SEND", new Vector2(sendW, inputH), Neon.Magenta, Neon.Heading, 22, can) || (send && can))
            {
                SendChat(_chatInput, ChatModeNow);
                _chatInput = "";
            }
        }

        void DrawFocusWelcome()
        {
            ImGui.Dummy(new Vector2(0, 6));
            ImGui.PushFont(Neon.Heading); ImGui.TextColored(Neon.Ink, "What should change?"); ImGui.PopFont();
            ImGui.PushFont(Neon.Small);
            foreach (var l in new[]
            {
                "Describe it here. Claude does the work - the game and the engine both -",
                "and the game on the right rebuilds and reloads when it is done.",
                "Click the game to play it; its keys go to it until you click back here.",
                "Edits stay in Amoebius's workspace until you save them on the GIT page (EXIT FOCUS).",
            })
            {
                ImGui.PushStyleColor(ImGuiCol.Text, Neon.Dim);
                ImGui.TextWrapped(l);
                ImGui.PopStyleColor();
            }
            ImGui.PopFont();
        }

        void DrawFocusGame(ImDrawListPtr dl, Vector2 a, Vector2 b)
        {
            Neon.ChamferFill(dl, a, b, 10, Neon.U(Neon.Space0, 0.9f));
            if (_focusTex == 0 || _focusW == 0)
            {
                string msg = FocusGameStatus();
                ImGui.PushFont(Neon.Heading);
                var ts = ImGui.CalcTextSize(msg);
                ImGui.PopFont();
                dl.AddText(Neon.Heading, 22, (a + b) * 0.5f - ts * 0.5f, Neon.U(Neon.Dim), msg);
                return;
            }
            // The frame keeps the game's aspect, centred; its rows arrive bottom first, so the V coordinates flip.
            float scale = Math.Min((b.X - a.X) / _focusW, (b.Y - a.Y) / _focusH);
            var sz = new Vector2(_focusW, _focusH) * scale;
            var ia = (a + b) * 0.5f - sz * 0.5f;
            var ib = ia + sz;
            dl.AddImage((IntPtr)_focusTex, ia, ib, new Vector2(0, 1), new Vector2(1, 0));
            bool stale = !_jobs.GameRunning || _jobs.Busy || (DateTime.UtcNow - _focusFrameAt).TotalSeconds > 3;
            if (stale)
            {
                dl.AddRectFilled(ia, ib, Neon.U(Neon.Space0, 0.55f));
                dl.AddText(Neon.Heading, 22, ia + new Vector2(24, 20), Neon.U(Neon.Amber), FocusGameStatus());
            }
            dl.AddRect(ia, ib, Neon.U(_focusKeys ? Neon.Cyan : Neon.Ink, _focusKeys ? 0.6f : 0.12f), 0, ImDrawFlags.None, _focusKeys ? 2f : 1f);

            ImGui.SetCursorScreenPos(ia);
            ImGui.InvisibleButton("##focusgame", sz);
            if (stale) return;
            var io = ImGui.GetIO();
            Vector2 ToGame(Vector2 m) => Vector2.Clamp((m - ia) / scale, Vector2.Zero, new Vector2(_focusW - 1, _focusH - 1));
            static string P(Vector2 p) => $"{(int)p.X},{(int)p.Y}";
            if (ImGui.IsItemHovered())
            {
                if (ImGui.IsMouseClicked(ImGuiMouseButton.Left)) { _focusPress = ToGame(io.MousePos); _focusKeys = true; }
                if (io.MouseWheel != 0) FocusDo($"scroll {P(ToGame(io.MousePos))} {(int)Math.Round(-io.MouseWheel)}");
            }
            if (_focusPress is { } from && ImGui.IsMouseReleased(ImGuiMouseButton.Left))
            {
                var to = ToGame(io.MousePos);
                FocusDo(Vector2.Distance(from, to) > 6 ? $"drag {P(from)} {P(to)} 8" : $"click {P(from)}");
                _focusPress = null;
            }
            if (_focusKeys) ForwardFocusKeys(io);
        }

        static readonly (ImGuiKey key, string name)[] FocusKeyMap =
        {
            (ImGuiKey.Enter, "Enter"), (ImGuiKey.KeypadEnter, "Enter"), (ImGuiKey.Escape, "Escape"), (ImGuiKey.Backspace, "Backspace"),
            (ImGuiKey.Tab, "Tab"), (ImGuiKey.Delete, "Delete"), (ImGuiKey.UpArrow, "UpArrow"), (ImGuiKey.DownArrow, "DownArrow"),
            (ImGuiKey.LeftArrow, "LeftArrow"), (ImGuiKey.RightArrow, "RightArrow"),
            (ImGuiKey.F1, "F1"), (ImGuiKey.F2, "F2"), (ImGuiKey.F3, "F3"), (ImGuiKey.F4, "F4"), (ImGuiKey.F5, "F5"), (ImGuiKey.F6, "F6"),
            (ImGuiKey.F7, "F7"), (ImGuiKey.F8, "F8"), (ImGuiKey.F9, "F9"), (ImGuiKey.F10, "F10"), (ImGuiKey.F11, "F11"), (ImGuiKey.F12, "F12"),
        };

        /// <summary>While the view has the keyboard: typed text as <c>type</c>, the named keys as <c>key</c> (the game's Key names).</summary>
        unsafe void ForwardFocusKeys(ImGuiIOPtr io)
        {
            if (ImGui.GetIO().WantTextInput && ImGui.IsAnyItemActive() && !ImGui.IsItemActive()) return; // the prompt has it
            var text = new StringBuilder();
            var q = io.NativePtr->InputQueueCharacters;
            for (int i = 0; i < q.Size; i++)
            {
                char c = (char)((ushort*)q.Data)[i];
                if (!char.IsControl(c)) text.Append(c);
            }
            if (text.Length > 0) FocusDo("type " + text);
            foreach (var (key, name) in FocusKeyMap)
                if (ImGui.IsKeyPressed(key, false)) FocusDo("key " + name);
        }
    }
}
