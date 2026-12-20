using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Threading.Tasks;
using ImGuiNET;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The new Amoebius window, "Say it. See it." (Shombith, 2026-12-20): Claude is the input, the engine is the output.
    /// One slim bar (the mark, the level, the layout, Ship) over three layouts the person switches between:
    /// THEATER (the game fills the window, the prompt floats over it, Claude's steps fade in and out),
    /// DUET (the conversation beside the game, turns under it) and REEL (two engines side by side: Claude makes two
    /// takes, the person keeps one). The dock is Claude Code's controls: the project, the model, the effort, the mic
    /// and a picture of the game sent with the words. Every request that changes the workspace is a turn that can be
    /// undone (<see cref="TurnStore"/>, LauncherApp.FocusTurns.cs); the engines (LauncherApp.FocusEngines.cs) stream
    /// their frames in and reload after each turn. The engine runs silent: no audio, no menus of its own beyond the game's.
    /// </summary>
    public sealed partial class LauncherApp
    {
        enum FocusLayout { Theater = 0, Duet = 1, Reel = 2 }

        static readonly string[] LayoutNames = { "Theater", "Duet", "Reel" };
        static readonly string[] Projects = { "Cosmic Shore", "Windrift", "Before the Sky", "Slipstream" };
        static readonly string[] IntensityNames = { "I1", "I2", "I3", "I4" };
        const float BarH = 52;

        bool _focusAtStart;
        bool _focusChatHooked;
        bool _turnsOpen;                    // Theater: the turns list over the game
        double _stepsUntil;                 // Theater and Reel: Claude's steps show until then (seconds, ImGui time)
        int _stepsSeen;
        bool _dockFocus;                    // the prompt takes the keyboard next frame

        FocusLayout _layout
        {
            get => (FocusLayout)Math.Clamp(_s.AmoebiusLayout, 0, 2);
            set { if (_s.AmoebiusLayout != (int)value) { _s.AmoebiusLayout = (int)value; _dirty = true; } }
        }

        /// <summary>Opens the window: its own chat (reused across visits), the levels, the turns, and the engine started if it is not up.</summary>
        void EnterFocus()
        {
            _page = Page.Focus;
            var chat = _chats.All.FirstOrDefault(c => c.CurrentScope == ClaudeChat.Scope.Focus) ?? _chats.New(ClaudeChat.Scope.Focus);
            _chats.Show(chat);
            if (!_chatDetected) { _chatDetected = true; Task.Run(() => { chat.Detect(); chat.RefreshAuth(); }); }
            if (!_focusChatHooked)
            {
                _focusChatHooked = true;
                chat.ReplyFinished += text => _ui.Enqueue(() => OnFocusReply(chat, text));
            }
            LoadLevels();
            ClearOldLinks();
            if (!_jobs.GameRunning || _engA.Link == null) _engineWanted = true;
        }

        /// <summary>Link files an engine still held when its window closed (a few MB each) go once they are a day old.</summary>
        static void ClearOldLinks()
        {
            var dir = new DirectoryInfo(Path.Combine(LauncherSettings.DataDir, "link"));
            if (!dir.Exists) return;
            foreach (var f in dir.GetFiles())
                if (DateTime.UtcNow - f.LastWriteTimeUtc > TimeSpan.FromDays(1))
                    try { f.Delete(); } catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
        }

        void ExitFocus()
        {
            _playing = null;
            StopEngineB();
            _page = Page.Play;
            _chats.Show(_chats.All.FirstOrDefault(c => c.CurrentScope == ClaudeChat.Scope.Game) ?? _chats.New());
        }

        // ---------------------------------------------------------------- the page

        void DrawFocus(Vector2 size)
        {
            EnginesTick();
            TurnsTick();
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(Vector2.Zero, size, Membrane.U(Membrane.Ink));
            PushMembraneStyle();

            // A press outside every view gives the keys back to the window (the prompt, the shortcuts).
            if (ImGui.IsMouseClicked(ImGuiMouseButton.Left) && _playing != null &&
                !ImGui.IsMouseHoveringRect(_playing.ImgA, _playing.ImgB)) _playing = null;
            FocusShortcuts();

            switch (_layout)
            {
                case FocusLayout.Theater: DrawTheater(size); break;
                case FocusLayout.Duet: DrawDuet(size); break;
                default: DrawReel(size); break;
            }
            DrawFocusBar(size);
            DrawPointAsk(size);
            PopMembraneStyle();
        }

        void PushMembraneStyle()
        {
            ImGui.PushStyleColor(ImGuiCol.FrameBg, Membrane.Panel);
            ImGui.PushStyleColor(ImGuiCol.FrameBgHovered, Membrane.Panel);
            ImGui.PushStyleColor(ImGuiCol.FrameBgActive, Membrane.Panel);
            ImGui.PushStyleColor(ImGuiCol.Text, Membrane.Text);
            ImGui.PushStyleColor(ImGuiCol.ChildBg, Vector4.Zero);
            ImGui.PushStyleColor(ImGuiCol.ScrollbarBg, Vector4.Zero);
            ImGui.PushStyleColor(ImGuiCol.ScrollbarGrab, Membrane.Line);
            ImGui.PushStyleColor(ImGuiCol.TextSelectedBg, new Vector4(Membrane.Plasma.X, Membrane.Plasma.Y, Membrane.Plasma.Z, 0.3f));
            ImGui.PushStyleVar(ImGuiStyleVar.FrameRounding, 12f);
            ImGui.PushStyleVar(ImGuiStyleVar.FramePadding, new Vector2(12, 10));
            ImGui.PushStyleVar(ImGuiStyleVar.ScrollbarSize, 8f);
        }

        static void PopMembraneStyle()
        {
            ImGui.PopStyleVar(3);
            ImGui.PopStyleColor(8);
        }

        /// <summary>Ctrl+1/2/3 switch the layout; Ctrl+Z and Ctrl+Shift+Z (or Ctrl+Y) undo and redo a turn. Never while a view has the keys.</summary>
        void FocusShortcuts()
        {
            var io = ImGui.GetIO();
            // The window's ImGui backend reports Ctrl and Shift as keys, not always as io.KeyCtrl / io.KeyShift: ask both.
            bool ctrl = io.KeyCtrl || ImGui.IsKeyDown(ImGuiKey.LeftCtrl) || ImGui.IsKeyDown(ImGuiKey.RightCtrl);
            bool shift = io.KeyShift || ImGui.IsKeyDown(ImGuiKey.LeftShift) || ImGui.IsKeyDown(ImGuiKey.RightShift);
            if (_playing != null || io.WantTextInput || !ctrl) return;
            if (ImGui.IsKeyPressed(ImGuiKey._1, false) || ImGui.IsKeyPressed(ImGuiKey.Keypad1, false)) _layout = FocusLayout.Theater;
            if (ImGui.IsKeyPressed(ImGuiKey._2, false) || ImGui.IsKeyPressed(ImGuiKey.Keypad2, false)) _layout = FocusLayout.Duet;
            if (ImGui.IsKeyPressed(ImGuiKey._3, false) || ImGui.IsKeyPressed(ImGuiKey.Keypad3, false)) _layout = FocusLayout.Reel;
            if (ImGui.IsKeyPressed(ImGuiKey.Z, false)) TurnGo(shift ? TurnHead + 1 : TurnHead - 1);
            if (ImGui.IsKeyPressed(ImGuiKey.Y, false)) TurnGo(TurnHead + 1);
        }

        // ---------------------------------------------------------------- the bar

        void DrawFocusBar(Vector2 size)
        {
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(Vector2.Zero, new Vector2(size.X, BarH), Membrane.U(Membrane.Ink, 0.94f));
            dl.AddLine(new Vector2(0, BarH), new Vector2(size.X, BarH), Membrane.U(Membrane.Line2));
            bool working = _chat.Busy || _turnBusy;
            var live = working ? Membrane.Amber : Membrane.Plasma;
            if (working)
            {
                // Claude at work: a slow amber pulse runs along the bar's edge.
                float t = (float)(ImGui.GetTime() * 0.35 % 1.0);
                float x0 = (t * 1.4f - 0.2f) * size.X;
                dl.AddRectFilledMultiColor(new Vector2(Math.Max(0, x0 - 220), BarH - 1), new Vector2(Math.Min(size.X, x0 + 220), BarH + 1),
                    Membrane.U(Membrane.Amber, 0f), Membrane.U(Membrane.Amber, 0.9f), Membrane.U(Membrane.Amber, 0.9f), Membrane.U(Membrane.Amber, 0f));
            }

            // right side first (All pages, Ship, the layouts, the turns), so the left side knows its room
            float r = size.X - 14;
            r -= 92;
            if (Membrane.Pill("allpages", "All pages", new Vector2(r, 10), 92)) ExitFocus();
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("The classic launcher: PLAY, GIT, settings ... The engine and the chat keep running.");
            r -= 96;
            int n = TurnHead;
            if (Membrane.Pill("ship", n > 0 ? $"Ship {n}" : "Ship", new Vector2(r, 10), 88, 32, primary: true, enabled: n > 0 && !working)) Ship();
            if (ImGui.IsItemHovered()) ImGui.SetTooltip(n > 0 ? "Commit and push these turns on the GIT page (the message is written for you)" : "Nothing to ship yet");
            r -= 8;
            for (int i = 2; i >= 0; i--)
            {
                float w = i == 1 ? 64 : 76;
                r -= w + 4;
                if (Membrane.Pill("lay" + i, LayoutNames[i], new Vector2(r, 10), w, 32, on: (int)_layout == i)) _layout = (FocusLayout)i;
                if (ImGui.IsItemHovered()) ImGui.SetTooltip(i switch
                {
                    0 => "Theater: the game fills the window (Ctrl+1)",
                    1 => "Duet: the conversation beside the game (Ctrl+2)",
                    _ => "Reel: two takes side by side, keep one (Ctrl+3)",
                });
            }
            r -= 14;
            r = DrawTurnChip(r);
            float maxX = r - 12;

            // the mark (click: pick one of the four) and the word
            var mc = new Vector2(30, BarH * 0.5f);
            Membrane.Mark(dl, _s.AmoebiusMark, mc, 26, live);
            ImGui.SetCursorScreenPos(mc - new Vector2(16, 16));
            if (ImGui.InvisibleButton("##mark", new Vector2(32, 32))) ImGui.OpenPopup("##markpop");
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("The mark: pick the one you like");
            DrawMarkPicker();
            dl.AddText(Neon.Strong, 19, new Vector2(52, 15), Membrane.U(Membrane.Text), "amoebius");
            float x = 52 + Membrane.TextW(Neon.Strong, 19, "amoebius") + 14;
            const float levelMin = 130, intensW = 164 + 5, reloadW = 74;
            string br = _s.Branch;
            float bw = Membrane.TextW(Neon.Small, 13, br) + 22;
            if (x + bw + 18 + levelMin + 8 + intensW + reloadW <= maxX)
            {
                dl.AddRect(new Vector2(x, 16), new Vector2(x + bw, 36), Membrane.U(Membrane.Line), 10);
                dl.AddText(Neon.Small, 13, new Vector2(x + 11, 18.5f), Membrane.U(Membrane.Mute), br);
                x += bw + 18;
            }
            else x += 6;

            // the level: a card at an intensity (or the menu), switched at once on the running engines, and Reload
            var card = CurrentLevel;
            string label = card == null ? "Main menu" : card.Label;
            float lw = Math.Max(levelMin, Math.Min(Math.Clamp(Membrane.TextW(Neon.Small, 14, label) + 44, 150, 240), maxX - x - 8 - intensW - reloadW));
            int pick = Membrane.Select("lvl", label, new Vector2(x, 10), lw,
                Levels.Select(l => l == null ? "Main menu" : l.Arena ? l.Label + "   (arena)" : l.Label).ToArray(), _level);
            if (pick >= 0 && pick != _level) { SetLevel(pick); PlayLevelNow(); }
            x += lw + 8;
            for (int i = 0; i < 4; i++)
            {
                bool ok = card != null && i + 1 >= card.Lo && i + 1 <= card.Hi;
                if (Membrane.Pill("int" + i, IntensityNames[i], new Vector2(x, 10), 38, 32, on: ok && LevelIntensity(card) == i + 1, enabled: ok))
                {
                    _intensity = i; _s.AmoebiusIntensity = i; _dirty = true;
                    PlayLevelNow();
                }
                x += 41;
            }
            x += 5;
            if (Membrane.Pill("reload", "Reload", new Vector2(x, 10), 74, 32, enabled: !_jobs.Busy)) _engineReload = true;
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("Rebuild the engine and the game from the workspace and start the level again");

        }

        void DrawMarkPicker()
        {
            ImGui.SetNextWindowPos(new Vector2(12, BarH + 4));
            ImGui.PushStyleColor(ImGuiCol.PopupBg, Membrane.Cell);
            ImGui.PushStyleColor(ImGuiCol.Border, Membrane.Line);
            if (ImGui.BeginPopup("##markpop"))
            {
                var dl = ImGui.GetWindowDrawList();
                for (int i = 0; i < Membrane.Marks.Length; i++)
                {
                    var p = ImGui.GetCursorScreenPos();
                    if (ImGui.InvisibleButton("##m" + i, new Vector2(200, 40))) { _s.AmoebiusMark = i; _dirty = true; ImGui.CloseCurrentPopup(); }
                    bool on = _s.AmoebiusMark == i;
                    if (ImGui.IsItemHovered() || on) dl.AddRectFilled(p, p + new Vector2(200, 40), Membrane.U(Membrane.Panel), 8);
                    Membrane.Mark(dl, i, p + new Vector2(22, 20), 24, on ? Membrane.Plasma : Membrane.Sub);
                    dl.AddText(Neon.Small, 14, p + new Vector2(44, 12), Membrane.U(on ? Membrane.Plasma : Membrane.Text), Membrane.Marks[i]);
                }
                ImGui.EndPopup();
            }
            ImGui.PopStyleColor(2);
        }

        // ---------------------------------------------------------------- the layouts

        /// <summary>THEATER: the game is the window; the dock floats at the bottom, Claude's steps show while it works.</summary>
        void DrawTheater(Vector2 size)
        {
            var ga = new Vector2(0, BarH);
            DrawEngineView(_engA, ga, size, null);
            DrawViewStats(_engA, new Vector2(size.X - 12, BarH + 10));
            float dw = Math.Min(880, size.X - 48);
            float dh = DockHeight;
            var da = new Vector2((size.X - dw) * 0.5f, size.Y - dh - 20);
            DrawSteps(new Vector2(16, BarH + 16), Math.Min(400, size.X * 0.32f), da.Y - BarH - 40, fade: true);
            if (_turnsOpen) DrawTurnList(new Vector2(size.X - 16 - 340, BarH + 16), 340, da.Y - BarH - 40);
            DrawDock(da, da + new Vector2(dw, dh), floating: true);
        }

        /// <summary>DUET: the conversation and the dock on the left, the game on the right with its turns under it.</summary>
        void DrawDuet(Vector2 size)
        {
            const float pad = 14, stripH = 40;
            float cw = Math.Clamp(size.X * 0.36f, 420, 580);
            var ca = new Vector2(pad, BarH + pad);
            var cb = new Vector2(pad + cw, size.Y - pad);
            float dh = DockHeight;
            DrawConversation(ca, new Vector2(cb.X, cb.Y - dh - 10));
            DrawDock(new Vector2(ca.X, cb.Y - dh), cb, floating: false);

            var ga = new Vector2(cb.X + pad, BarH + pad);
            var gb = new Vector2(size.X - pad, size.Y - pad - stripH - 8);
            ImGui.GetWindowDrawList().AddRect(ga - Vector2.One, gb + Vector2.One, Membrane.U(Membrane.Line2), 4);
            DrawEngineView(_engA, ga, gb, null);
            DrawViewStats(_engA, new Vector2(gb.X - 10, ga.Y + 10));
            DrawTurnStrip(new Vector2(ga.X, gb.Y + 8), new Vector2(gb.X, gb.Y + 8 + stripH));
            if (_turnsOpen) DrawTurnList(new Vector2(gb.X - 16 - 340, ga.Y + 44), 340, gb.Y - ga.Y - 60);
        }

        /// <summary>REEL: two engines side by side, A and B; a request asks Claude for two takes, one per engine, and the person keeps one.</summary>
        void DrawReel(Vector2 size)
        {
            const float pad = 14, rowH = 44;
            float dh = DockHeight;
            float top = BarH + pad, bottom = size.Y - pad - dh - 10 - rowH - 8;
            float w = (size.X - pad * 3) * 0.5f;
            var aa = new Vector2(pad, top); var ab = new Vector2(pad + w, bottom);
            var ba = new Vector2(pad * 2 + w, top); var bb = new Vector2(size.X - pad, bottom);
            var dl = ImGui.GetWindowDrawList();
            dl.AddRect(aa - Vector2.One, ab + Vector2.One, Membrane.U(Membrane.Line2), 4);
            dl.AddRect(ba - Vector2.One, bb + Vector2.One, Membrane.U(Membrane.Line2), 4);
            DrawEngineView(_engA, aa, ab, "A");
            DrawEngineView(_engB, ba, bb, "B");
            DrawViewStats(_engA, new Vector2(ab.X - 10, aa.Y + 10));
            DrawViewStats(_engB, new Vector2(bb.X - 10, ba.Y + 10));
            DrawSteps(aa + new Vector2(12, 52), Math.Min(380, w * 0.6f), (bottom - top) - 70, fade: true);
            var ra = new Vector2(pad, bottom + 8);
            DrawTakesRow(ra, new Vector2(size.X - pad, ra.Y + rowH));
            if (_turnsOpen) DrawTurnList(new Vector2(bb.X - 16 - 340, ba.Y + 44), 340, bottom - top - 60);
            float dw = Math.Min(980, size.X - pad * 2);
            var da = new Vector2((size.X - dw) * 0.5f, size.Y - pad - dh);
            DrawDock(da, da + new Vector2(dw, dh), floating: false);
        }

        /// <summary>The engine's own numbers, top right of its view: its frame size, frames a second and simulation time.</summary>
        void DrawViewStats(FocusEngine e, Vector2 topRight)
        {
            if (!Live(e)) return;
            string s = $"{e.W}x{e.H}  ·  {e.Fps:0} fps  ·  sim {e.SimMs:0.0} ms";
            float w = Membrane.TextW(Neon.Small, 13, s) + 20;
            var a = new Vector2(topRight.X - w, topRight.Y);
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(a, a + new Vector2(w, 24), Membrane.U(Membrane.Ink, 0.72f), 12);
            dl.AddText(Neon.Small, 13, a + new Vector2(10, 4.5f), Membrane.U(Membrane.Sub), s);
        }

        // ---------------------------------------------------------------- Claude's side: the conversation and its steps

        void DrawConversation(Vector2 a, Vector2 b)
        {
            var dl = ImGui.GetWindowDrawList();
            dl.AddRectFilled(a, b, Membrane.U(Membrane.Cell), 14);
            dl.AddRect(a, b, Membrane.U(Membrane.Line2), 14);
            if (_chat.Cli == null) { DrawChatInstall(dl, a, b); return; }
            ImGui.SetCursorScreenPos(a + new Vector2(16, 14));
            ImGui.BeginChild("##duetchat", b - a - new Vector2(28, 28));
            _chat.Snapshot(_chatSnap);
            float wrap = b.X - a.X - 80;
            if (_chatSnap.Count == 0) DrawFocusWelcome();
            foreach (var it in _chatSnap) DrawChatItem(it, wrap);
            if (_chat.Busy) DrawWorking();
            if (_chatSnap.Count != _chatSeen || _chat.Busy != _chatBusyWas) { ImGui.SetScrollHereY(1f); _chatSeen = _chatSnap.Count; _chatBusyWas = _chat.Busy; }
            ImGui.EndChild();
        }

        void DrawFocusWelcome()
        {
            ImGui.Dummy(new Vector2(0, 10));
            ImGui.PushFont(Neon.Heading); ImGui.TextColored(Membrane.Text, "Say it. See it."); ImGui.PopFont();
            ImGui.Dummy(new Vector2(0, 4));
            ImGui.PushFont(Neon.Small);
            foreach (var l in new[]
            {
                "Say what should change. Claude does the work, the game and the engine both, and the game reloads when it is done.",
                "Click the game to play it; its keys stay with it until you click outside it.",
                "Alt+click (or right-click) anything in the game to ask about that one thing.",
                "Every change is a turn: undo and redo them under the game, then Ship.",
                "Reel shows two takes side by side, and you keep one.",
            })
            {
                ImGui.PushStyleColor(ImGuiCol.Text, Membrane.Mute);
                ImGui.TextWrapped(l);
                ImGui.PopStyleColor();
                ImGui.Dummy(new Vector2(0, 2));
            }
            ImGui.PopFont();
        }

        /// <summary>Theater and Reel: Claude's latest steps in a panel over the game, while it works and a few seconds after.</summary>
        void DrawSteps(Vector2 at, float w, float maxH, bool fade)
        {
            _chat.Snapshot(_chatSnap);
            double now = ImGui.GetTime();
            if (_chat.Busy || _chatSnap.Count != _stepsSeen) { _stepsUntil = now + 9; _stepsSeen = _chatSnap.Count; }
            float alpha = fade ? (float)Math.Clamp(_stepsUntil - now, 0, 1) : 1f;
            if (alpha <= 0.01f || _chatSnap.Count == 0 || maxH < 80) return;
            var items = _chatSnap.Skip(Math.Max(0, _chatSnap.Count - 6)).ToList();
            var dl = ImGui.GetWindowDrawList();
            float h = Math.Min(maxH, 60 + items.Count * 48);
            dl.AddRectFilled(at, at + new Vector2(w, h), Membrane.U(Membrane.Ink, 0.82f * alpha), 14);
            dl.AddRect(at, at + new Vector2(w, h), Membrane.U(_chat.Busy ? Membrane.Amber : Membrane.Line, 0.8f * alpha), 14);
            dl.AddText(Neon.Small, 12, at + new Vector2(14, 10), Membrane.U(_chat.Busy ? Membrane.Amber : Membrane.Mute, alpha),
                _chat.Busy ? $"CLAUDE IS WORKING  ·  {(int)(DateTime.UtcNow - _chat.BusySince).TotalSeconds} s" : "CLAUDE'S LAST STEPS");
            ImGui.PushStyleVar(ImGuiStyleVar.Alpha, alpha);
            ImGui.SetCursorScreenPos(at + new Vector2(12, 32));
            ImGui.BeginChild("##steps", new Vector2(w - 20, h - 42));
            foreach (var it in items) DrawChatItem(it, w - 70);
            ImGui.SetScrollHereY(1f);
            ImGui.EndChild();
            ImGui.PopStyleVar();
        }

        // ---------------------------------------------------------------- the dock: Claude Code's controls

        const float DockHeight = 112;

        void DrawDock(Vector2 a, Vector2 b, bool floating)
        {
            while (_heard.TryDequeue(out var said)) _chatInput = (_chatInput.TrimEnd() + " " + said).Trim();
            var dl = ImGui.GetWindowDrawList();
            bool working = _chat.Busy || _turnBusy;
            if (floating && _playing != null && !working && _chatInput.Length == 0)
            {
                // Theater while the game is played: the dock folds to one slim pill so the game's own buttons stay free.
                const float cw = 420, ch = 40;
                var ca = new Vector2((a.X + b.X - cw) * 0.5f, b.Y - ch);
                ImGui.SetCursorScreenPos(ca);
                if (ImGui.InvisibleButton("##dockfold", new Vector2(cw, ch))) { _playing = null; _dockFocus = true; }
                bool hov = ImGui.IsItemHovered();
                dl.AddRectFilled(ca, ca + new Vector2(cw, ch), Membrane.U(Membrane.Cell, hov ? 0.96f : 0.82f), ch * 0.5f);
                dl.AddRect(ca, ca + new Vector2(cw, ch), Membrane.U(hov ? Membrane.Mute : Membrane.Line), ch * 0.5f);
                Membrane.Mark(dl, _s.AmoebiusMark, ca + new Vector2(22, ch * 0.5f), 16, Membrane.Plasma);
                dl.AddText(Neon.Small, 14, ca + new Vector2(40, 11), Membrane.U(Membrane.Mute), "Say what should change   ·   the game has your keys");
                return;
            }
            if (floating) dl.AddRectFilled(a + new Vector2(0, 6), b + new Vector2(0, 10), Membrane.U(Membrane.Ink, 0.5f), 18);
            dl.AddRectFilled(a, b, Membrane.U(Membrane.Cell, floating ? 0.94f : 1f), 18);
            dl.AddRect(a, b, Membrane.U(working ? Membrane.Amber : Membrane.Line, working ? 0.85f : 1f), 18, ImDrawFlags.None, working ? 1.5f : 1f);

            if (_chat.Cli == null)
            {
                Membrane.Centered(dl, Neon.Small, 14, a, new Vector2(b.X, a.Y + 50), Membrane.U(Membrane.Mute), "Claude Code is not installed on this computer");
                if (Membrane.Pill("dockinstall", _chat.Installing ? "Installing ..." : "Install Claude Code", new Vector2((a.X + b.X) * 0.5f - 90, a.Y + 56), 180, 34,
                        primary: true, enabled: !_chat.Installing))
                    Task.Run(() => _chat.Install(_jobs.Log));
                return;
            }

            // the words
            var ia = a + new Vector2(10, 10);
            float iw = b.X - a.X - 20;
            ImGui.SetCursorScreenPos(ia);
            ImGui.PushStyleColor(ImGuiCol.FrameBg, Membrane.Cell);
            ImGui.PushStyleColor(ImGuiCol.FrameBgHovered, Membrane.Cell);
            ImGui.PushStyleColor(ImGuiCol.FrameBgActive, Membrane.Cell);
            ImGui.PushFont(Neon.Body);
            if (_dockFocus) { ImGui.SetKeyboardFocusHere(); _dockFocus = false; }
            bool send = ImGui.InputTextMultiline("##dockin", ref _chatInput, 8000, new Vector2(iw, 52),
                ImGuiInputTextFlags.CtrlEnterForNewLine | ImGuiInputTextFlags.EnterReturnsTrue);
            ImGui.PopFont();
            ImGui.PopStyleColor(3);
            if (ImGui.IsItemActivated()) _playing = null;
            if (ImGui.IsItemActive() && _chatHistory.Count > 0 && ImGui.IsKeyPressed(ImGuiKey.UpArrow) && (_chatInput.Length == 0 || _historyAt >= 0))
            {
                _historyAt = _historyAt < 0 ? _chatHistory.Count - 1 : Math.Max(0, _historyAt - 1);
                _chatInput = _chatHistory[_historyAt];
            }
            if (_chatInput.Length == 0 && !ImGui.IsItemActive())
            {
                string hint = working
                    ? (_turnBusy && !_chat.Busy ? "Keeping the turn ..." : $"Claude is working  ·  {(int)(DateTime.UtcNow - _chat.BusySince).TotalSeconds} s  ·  Stop to interrupt")
                    : _layout == FocusLayout.Reel ? "Say what should change: Claude makes two takes, A and B" : "Say what should change";
                dl.AddText(Neon.Body, 17, ia + new Vector2(12, 12), Membrane.U(working ? Membrane.Amber : Membrane.DimC), hint);
            }

            // the controls: project, model, effort, frame on the left; the mic and Send on the right; the selects share what is left
            float y = b.Y - 44, x = a.X + 10, right = b.X - 10;
            const float sendW = 84, micW = 44, gap = 6;
            bool frameRoom = b.X - a.X >= 600;
            float room = right - x - sendW - micW - 3 * gap - (frameRoom ? 70 + gap : 0);
            float pw = Math.Min(150, room * 0.4f), mw = Math.Min(112, (room - pw - 2 * gap) * 0.5f), ew = Math.Min(104, room - pw - mw - 2 * gap);
            int proj = Membrane.Select("proj", Projects[0], new Vector2(x, y), pw, Projects, 0);
            if (proj > 0) ProjectNotHere(Projects[proj]);
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("The project Claude works on and the engine runs");
            x += pw + gap;
            int model = Math.Max(0, Array.IndexOf(ClaudeChat.Models, string.IsNullOrWhiteSpace(_s.ClaudeModel) ? "default" : _s.ClaudeModel.Trim()));
            int pm = Membrane.Select("model", model == 0 ? "Model" : Cap(ClaudeChat.Models[model]), new Vector2(x, y), mw, ClaudeChat.Models.Select(Cap).ToArray(), model);
            if (pm >= 0) { _s.ClaudeModel = pm == 0 ? "" : ClaudeChat.Models[pm]; _dirty = true; }
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("The model Claude uses (Default = Claude Code's own choice)");
            x += mw + gap;
            int effort = Math.Max(0, Array.IndexOf(ClaudeChat.Efforts, string.IsNullOrWhiteSpace(_s.ClaudeEffort) ? "default" : _s.ClaudeEffort.Trim()));
            int pe = Membrane.Select("effort", effort == 0 ? "Effort" : Cap(ClaudeChat.Efforts[effort]), new Vector2(x, y), ew, ClaudeChat.Efforts.Select(Cap).ToArray(), effort);
            if (pe >= 0) { _s.ClaudeEffort = pe == 0 ? "" : ClaudeChat.Efforts[pe]; _dirty = true; }
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("How hard Claude thinks before it answers");
            x += ew + gap;
            if (frameRoom)
            {
                if (Membrane.Pill("frame", "Frame", new Vector2(x, y), 70, 32, on: _s.AmoebiusSendFrame)) { _s.AmoebiusSendFrame = !_s.AmoebiusSendFrame; _dirty = true; }
                if (ImGui.IsItemHovered()) ImGui.SetTooltip(_s.AmoebiusSendFrame ? "A picture of the game goes with your words (click to stop)" : "Send a picture of the game with your words");
            }

            _voice ??= new Voice(t => _heard.Enqueue(t));
            bool listening = _voice.Listening;
            var micAt = new Vector2(right - sendW - gap - micW, y);
            if (Membrane.Pill("mic", "", micAt, micW, 32, on: listening, enabled: _voice.Supported, live: listening ? Membrane.Bad : null))
            {
                if (listening) _voice.StopListening(); else _voice.StartListening();
            }
            IconMic(dl, micAt + new Vector2(micW * 0.5f, 17), Membrane.U(listening ? Membrane.Bad : _voice.Supported ? Membrane.Sub : Membrane.DimC));
            if (ImGui.IsItemHovered()) ImGui.SetTooltip(!_voice.Supported ? "Voice needs Windows (its built-in speech recognition)" : listening ? "Listening: click to stop" : _voice.Error ?? "Talk instead of typing");
            var sendAt = new Vector2(right - sendW, y);
            if (_chat.Busy)
            {
                if (Membrane.Pill("stop", "Stop", sendAt, sendW, 32, primary: true, live: Membrane.Amber)) _chat.Stop();
            }
            else
            {
                bool can = !_turnBusy && _chatInput.Trim().Length > 0;
                if (Membrane.Pill("send", "Send", sendAt, sendW, 32, primary: true, enabled: can) || (send && can))
                {
                    if (_voice.Listening) _voice.StopListening();
                    FocusSend(_chatInput, takes: _layout == FocusLayout.Reel);
                    _chatInput = "";
                }
            }
        }

        static string Cap(string s) => s.Length == 0 ? s : char.ToUpperInvariant(s[0]) + s[1..];

        /// <summary>Only Cosmic Shore runs in Amoebius today: another project says where it runs instead.</summary>
        void ProjectNotHere(string name) =>
            Notify($"{name} does not run in Amoebius yet",
                $"Amoebius runs Cosmic Shore. Open {name} from the Hub's Atlas (its circle plays it), or ask Claude here to bring {name} into Amoebius.",
                NoteKind.Info);
    }
}
