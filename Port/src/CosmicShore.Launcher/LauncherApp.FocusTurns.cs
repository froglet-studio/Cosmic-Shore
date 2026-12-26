using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using ImGuiNET;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The new window's requests and what they leave behind: the level the engines open, a request sent with its
    /// picture of the game, the turn it becomes (snapshots before and after, <see cref="TurnStore"/>), undo and redo,
    /// Ship, the point-and-ask card (Alt+click or right-click a thing in the game) and Reel's two takes.
    /// </summary>
    public sealed partial class LauncherApp
    {
        // ---------------------------------------------------------------- the level

        List<ArcadeCards.Card?> _levels = new() { null };
        List<ArcadeCards.Card?> Levels => _levels;
        int _level, _intensity = 1;
        double _levelsTriedAt = -100;

        ArcadeCards.Card? CurrentLevel => _level > 0 && _level < _levels.Count ? _levels[_level] : null;

        static int LevelIntensityOf(ArcadeCards.Card? c, int intensity) => c == null ? 0 : Math.Clamp(intensity + 1, c.Lo, c.Hi);
        int LevelIntensity(ArcadeCards.Card? c) => LevelIntensityOf(c, _intensity);

        void LoadLevels()
        {
            _levelsTriedAt = ImGui.GetTime();
            if (!_ws.Exists) return;
            var list = new List<ArcadeCards.Card?> { null };
            list.AddRange(ArcadeCards.Load(_ws.Dir));
            _levels = list;
            _level = Math.Max(0, list.FindIndex(c => c != null && c.Mode == _s.AmoebiusLevel));
            _intensity = Math.Clamp(_s.AmoebiusIntensity, 0, 3);
            // opened from a link: its level is the one picked, for this window only (the person's own pick stays saved)
            if (_linkScene is not { } scene) return;
            _level = Math.Max(0, list.FindIndex(c => c != null && c.Mode == scene.Mode));
            if (scene.Intensity > 0) _intensity = scene.Intensity - 1;
        }

        void SetLevel(int i)
        {
            _level = Math.Clamp(i, 0, _levels.Count - 1);
            _s.AmoebiusLevel = CurrentLevel?.Mode ?? "";
            _dirty = true;
        }

        // ---------------------------------------------------------------- requests and turns

        TurnStore? _turnStore;
        bool _turnBusy;                 // a snapshot, an undo or a redo is running
        bool _turnSent;                 // a request from this window is with Claude
        string? _turnBefore;            // the workspace before that request
        string _turnPrompt = "";
        string _turnStoreDir = "";

        TurnStore? Turns
        {
            get
            {
                if (!_ws.Exists || _tools.Git == null) return null;
                if (_turnStore == null || _turnStoreDir != _ws.Dir) { _turnStore = new TurnStore(_tools.Git, _ws.Dir); _turnStoreDir = _ws.Dir; }
                return _turnStore;
            }
        }

        int TurnHead => _turnStore?.Head ?? 0;
        int TurnCount => _turnStore?.Turns.Count ?? 0;

        /// <summary>
        /// Sends a request from the window: the workspace is snapshotted first (the turn's "before"), a picture of the game
        /// goes with it when Frame is on, and in Reel it asks for two takes instead of an edit.
        /// </summary>
        void FocusSend(string text, bool takes, string? shown = null)
        {
            text = text.Trim();
            if (text.Length == 0 || _chat.Busy || _turnBusy) return;
            if (text.StartsWith('/')) { SendChat(text, ChatModeNow); return; }   // Claude Code's slash commands, as on the AGENT page
            if (takes) RestoreTakes();
            _chatHistory.Add(shown ?? text);
            _historyAt = -1;
            _turnBusy = true;
            var turns = Turns;
            bool frame = _s.AmoebiusSendFrame;
            int portA = _engA.Port, portB = _engB.Port;
            var chat = _chat;
            Task.Run(async () =>
            {
                string? before = null, shot = null;
                try { before = turns?.Snapshot(); } catch (Exception) { }
                try { if (frame) shot = await FrameForClaude(); } catch (Exception) { }
                _ui.Enqueue(() =>
                {
                    _turnBusy = false;
                    _turnBefore = before;
                    _turnPrompt = shown ?? text;
                    string full = takes ? ReelTakes.Prompt(text, portA, portB) : text;
                    if (shot != null) full += $"\n\n(A picture of the game as I see it now: {shot})";
                    if (takes) { _takeState = TakeState.Asking; _takeA = _takeB = null; }
                    chat.Send(full, ChatDir, ChatModeNow, LauncherJobs.SessionsDir, shown: shown ?? text);
                    _turnSent = true;
                });
            });
        }

        /// <summary>Every frame: a request that ended becomes a turn when it changed the workspace, and the engines reload.</summary>
        void TurnsTick()
        {
            if (_turnSent && !_chat.Busy)
            {
                _turnSent = false;
                _takeEndedAt = ImGui.GetTime();
                EndTurn();
            }
            if (_takeState == TakeState.Asking && !_turnSent && !_chat.Busy && ImGui.GetTime() - _takeEndedAt > 4) _takeState = TakeState.Failed;
            if (_levels.Count <= 1 && _ws.Exists && ImGui.GetTime() - _levelsTriedAt > 10) LoadLevels();
        }

        void EndTurn()
        {
            string? before = _turnBefore;
            string prompt = _turnPrompt;
            _turnBefore = null;
            var turns = Turns;
            if (before == null || turns == null)
            {
                if (_chat.LastRunEdits > 0) _engineReload = true;   // no git to keep turns with: reload as before
                return;
            }
            _turnBusy = true;
            Task.Run(() =>
            {
                TurnStore.Turn? t = null;
                try { if (turns.Snapshot() is { } after) t = turns.Add(TurnTitle(prompt), prompt, before, after); } catch (Exception) { }
                _ui.Enqueue(() =>
                {
                    _turnBusy = false;
                    if (t != null) _engineReload = true;
                });
            });
        }

        static string TurnTitle(string prompt)
        {
            var line = prompt.Split('\n').Select(l => l.Trim()).FirstOrDefault(l => l.Length > 0) ?? "A change";
            if (line.StartsWith('[') && line.IndexOf(']') is var close and > 0 && close + 1 < line.Length) line = line[(close + 1)..].Trim();
            line = line.TrimEnd('.', '!', '?');
            if (line.Length > 64) line = line[..61].TrimEnd() + "...";
            return line.Length == 0 ? "A change" : char.ToUpperInvariant(line[0]) + line[1..];
        }

        /// <summary>Undo or redo to a turn (0 = before the first): the files go back or forward, then the engines reload.</summary>
        void TurnGo(int head)
        {
            var turns = _turnStore;
            if (turns == null || _chat.Busy || _turnBusy || head < 0 || head > turns.Turns.Count || head == turns.Head) return;
            _turnBusy = true;
            Task.Run(() =>
            {
                bool ok = false;
                try { ok = turns.GoTo(head); } catch (Exception) { }
                _ui.Enqueue(() =>
                {
                    _turnBusy = false;
                    if (ok) _engineReload = true;
                    else Notify("That turn could not be restored", turns.LastError ?? "git refused the change.", NoteKind.Error);
                });
            });
        }

        /// <summary>The applied turns go to the GIT page with the commit message written from their titles.</summary>
        void Ship()
        {
            var turns = _turnStore;
            if (turns == null || turns.Head == 0) return;
            var applied = turns.Turns.Take(turns.Head).ToList();
            string head = applied.Count == 1 ? applied[0].Title : $"{applied.Count} changes made in Amoebius";
            _gitMessage = head + "\n\n" + string.Join("\n", applied.Select(t => "- " + t.Title));
            _playing = null;
            StopEngineB();
            _page = Page.Git;
            RefreshGit();
        }

        /// <summary>The bar's turn controls (Undo, the count, Redo), right-aligned to end at <paramref name="r"/>; returns the new right edge.</summary>
        float DrawTurnChip(float r)
        {
            bool idle = !_chat.Busy && !_turnBusy;
            int head = TurnHead, count = TurnCount;
            bool roomy = ImGui.GetIO().DisplaySize.X >= 1240;
            if (roomy)
            {
                r -= 58;
                if (Membrane.Pill("redo", "Redo", new Vector2(r, 10), 58, 32, enabled: idle && head < count)) TurnGo(head + 1);
                if (ImGui.IsItemHovered()) ImGui.SetTooltip("Redo the next turn (Ctrl+Shift+Z)");
                r -= 4;
            }
            string label = count == 0 ? "No turns" : head == count ? $"Turn {head}" : $"Turn {head} of {count}";
            float w = Membrane.TextW(Neon.Small, 14, label) + 26;
            r -= w;
            if (Membrane.Pill("turns", label, new Vector2(r, 10), w, 32, on: _turnsOpen)) _turnsOpen = !_turnsOpen;
            if (ImGui.IsItemHovered()) ImGui.SetTooltip("Every change Claude made here is a turn: open the list to go back to any of them");
            if (roomy)
            {
                r -= 62;
                if (Membrane.Pill("undo", "Undo", new Vector2(r, 10), 58, 32, enabled: idle && head > 0)) TurnGo(head - 1);
                if (ImGui.IsItemHovered()) ImGui.SetTooltip("Undo the last turn (Ctrl+Z)");
            }
            return r;
        }

        /// <summary>The turns as a list over the game (the bar's turn chip opens it).</summary>
        void DrawTurnList(Vector2 at, float w, float maxH)
        {
            var turns = _turnStore?.Turns ?? new List<TurnStore.Turn>();
            var dl = ImGui.GetWindowDrawList();
            float rowH = 34, h = Math.Min(maxH, 54 + (turns.Count + 1) * rowH);
            if (h < 90) return;
            dl.AddRectFilled(at, at + new Vector2(w, h), Membrane.U(Membrane.Cell, 0.96f), 14);
            dl.AddRect(at, at + new Vector2(w, h), Membrane.U(Membrane.Line), 14);
            dl.AddText(Neon.Small, 12, at + new Vector2(16, 12), Membrane.U(Membrane.Mute), "TURNS  ·  click one to go back to it");
            ImGui.SetCursorScreenPos(at + new Vector2(8, 36));
            ImGui.BeginChild("##turnlist", new Vector2(w - 16, h - 44));
            for (int n = turns.Count; n >= 0; n--)
            {
                var p = ImGui.GetCursorScreenPos();
                bool on = n == TurnHead, undone = n > TurnHead;
                if (ImGui.InvisibleButton("##t" + n, new Vector2(w - 24, rowH - 2))) TurnGo(n);
                var cdl = ImGui.GetWindowDrawList();
                if (ImGui.IsItemHovered()) cdl.AddRectFilled(p, p + new Vector2(w - 24, rowH - 2), Membrane.U(Membrane.Panel), 8);
                cdl.AddCircleFilled(p + new Vector2(14, rowH * 0.5f - 1), 4, Membrane.U(on ? Membrane.Plasma : Membrane.Line));
                string title = n == 0 ? "Start: before the first turn" : $"{n}.  {turns[n - 1].Title}";
                cdl.AddText(Neon.Small, 14, p + new Vector2(28, 8), Membrane.U(on ? Membrane.Plasma : undone ? Membrane.DimC : Membrane.Text), title);
                if (n > 0) cdl.AddText(Neon.Small, 12, p + new Vector2(w - 74, 10), Membrane.U(Membrane.DimC), turns[n - 1].At.ToString("HH:mm"));
            }
            ImGui.EndChild();
            if (ImGui.IsMouseClicked(ImGuiMouseButton.Left) && !ImGui.IsMouseHoveringRect(at, at + new Vector2(w, h)) && ImGui.GetMousePos().Y > BarH)
                _turnsOpen = false;
        }

        /// <summary>DUET: the turns under the game, oldest first, the newest that fit.</summary>
        void DrawTurnStrip(Vector2 a, Vector2 b)
        {
            var dl = ImGui.GetWindowDrawList();
            var turns = _turnStore?.Turns ?? new List<TurnStore.Turn>();
            if (turns.Count == 0)
            {
                dl.AddText(Neon.Small, 14, a + new Vector2(4, 11), Membrane.U(Membrane.DimC),
                    "Every change you ask for becomes a turn here. Undo any of them, then Ship.");
                return;
            }
            float x = b.X;
            var pills = new List<(int n, string label, float w)>();
            for (int n = turns.Count; n >= 0; n--)
            {
                string label = n == 0 ? "Start" : $"{n}  {Short(turns[n - 1].Title, 26)}";
                float w = Membrane.TextW(Neon.Small, 14, label) + 26;
                if (x - w < a.X) break;
                x -= w + 6;
                pills.Add((n, label, w));
            }
            x = a.X;
            for (int i = pills.Count - 1; i >= 0; i--)
            {
                var (n, label, w) = pills[i];
                if (Membrane.Pill("ts" + n, label, new Vector2(x, a.Y + 4), w, 32, on: n == TurnHead, enabled: !_chat.Busy && !_turnBusy)) TurnGo(n);
                if (n > TurnHead) dl.AddRectFilled(new Vector2(x, a.Y + 4), new Vector2(x + w, a.Y + 36), Membrane.U(Membrane.Ink, 0.45f), 16);
                if (ImGui.IsItemHovered() && n > 0) ImGui.SetTooltip(turns[n - 1].Prompt);
                x += w + 6;
            }
        }

        static string Short(string s, int n) => s.Length <= n ? s : s[..(n - 3)].TrimEnd() + "...";

        // ---------------------------------------------------------------- point and ask

        sealed class AskCard
        {
            public FocusEngine E = null!;
            public Vector2 Frame, Screen;
            public string What = "Looking ...", Detail = "";
            public string Input = "";
            public bool FocusInput = true;
        }

        AskCard? _ask;

        /// <summary>Alt+click (or right-click) in a view: what is under the pointer (the UI first, else the 3D object), then a card to ask about it.</summary>
        void PointAsk(FocusEngine e, Vector2 frame, Vector2 screen)
        {
            _playing = null;
            var card = _ask = new AskCard { E = e, Frame = frame, Screen = screen };
            string xy = $"{(int)frame.X},{(int)frame.Y}";
            Task.Run(async () =>
            {
                string ui = Output(await Command(e, "ui_at", xy));
                string pick = Output(await Command(e, "pick", xy));
                var (what, detail) = DescribePoint(ui, pick);
                _ui.Enqueue(() => { card.What = what; card.Detail = detail; });
            });
        }

        /// <summary>A short name for the card and the detail Claude gets: the topmost UI element under the point, else the object the ray hit.</summary>
        internal static (string what, string detail) DescribePoint(string uiAt, string pick)
        {
            // UI first, skipping what is not really there to point at: invisible graphics and full-screen layers (a viewport, a fader).
            var head = Regex.Match(uiAt, @" on (\d+)x(\d+)");
            float screen = head.Success ? float.Parse(head.Groups[1].Value, CultureInfo.InvariantCulture) * float.Parse(head.Groups[2].Value, CultureInfo.InvariantCulture) : 0;
            bool Shown(string l)
            {
                var al = Regex.Match(l, @"alpha=([\d.]+)");
                if (al.Success && float.Parse(al.Groups[1].Value, CultureInfo.InvariantCulture) < 0.05f) return false;
                var r = Regex.Match(l, @"rect=\((-?[\d.]+),(-?[\d.]+)\)-\((-?[\d.]+),(-?[\d.]+)\)");
                if (!r.Success || screen <= 0) return true;
                float F(int i) => float.Parse(r.Groups[i].Value, CultureInfo.InvariantCulture);
                return Math.Abs((F(3) - F(1)) * (F(4) - F(2))) < screen * 0.6f;
            }
            var ui = uiAt.Split('\n').Where(l => l.StartsWith("  ", StringComparison.Ordinal)).Select(l => l.Trim()).FirstOrDefault(Shown);
            if (ui != null)
            {
                int cut = ui.IndexOf(" color=", StringComparison.Ordinal);
                string line = cut > 0 ? ui[..cut] : ui;
                string path = line.Split("  ")[0];
                return (Short(path.Split('/').Last(), 40) + " (UI)", "UI element: " + line);
            }
            var hit = pick.Split('\n').Select(l => l.Trim()).FirstOrDefault(l => l.StartsWith("hit ", StringComparison.Ordinal) || l.StartsWith("near ", StringComparison.Ordinal));
            if (hit != null)
            {
                string path = hit[(hit.IndexOf(' ') + 1)..].Split("  ")[0];
                string rest = string.Join("; ", pick.Split('\n').Select(l => l.Trim()).Where(l => l.Length > 0));
                return (Short(path.Split('/').Last(), 40), "3D object: " + rest);
            }
            return ("Nothing here", "Nothing under the pointer (no UI element, no collider): the person points at empty space or a background.");
        }

        static readonly (string label, string prompt, bool question)[] AskChips =
        {
            ("Slower", "Make this slower.", false),
            ("Bigger", "Make this bigger.", false),
            ("Recolour", "Recolour this, with colours from the game's colour set.", false),
            ("Why does it do that?", "Why does this do what it does? Explain in a few lines, and change nothing.", true),
        };

        void DrawPointAsk(Vector2 size)
        {
            if (_ask is not { } c) return;
            var dl = ImGui.GetWindowDrawList();
            const float w = 360, h = 206;
            var at = c.Screen + new Vector2(28, 18);
            if (at.X + w > size.X - 12) at.X = c.Screen.X - 28 - w;
            at.Y = Math.Clamp(at.Y, BarH + 12, size.Y - h - 12);
            at.X = Math.Clamp(at.X, 12, size.X - w - 12);
            var b = at + new Vector2(w, h);

            // the aim: a ring on the point and a line to the card
            dl.AddCircle(c.Screen, 9, Membrane.U(Membrane.Plasma), 24, 2f);
            dl.AddCircleFilled(c.Screen, 3, Membrane.U(Membrane.Plasma));
            var corner = new Vector2(c.Screen.X < at.X ? at.X : b.X, Math.Clamp(c.Screen.Y, at.Y + 16, b.Y - 16));
            dl.AddLine(c.Screen, corner, Membrane.U(Membrane.Plasma, 0.7f), 1.5f);

            dl.AddRectFilled(at + new Vector2(0, 6), b + new Vector2(0, 8), Membrane.U(Membrane.Ink, 0.5f), 16);
            dl.AddRectFilled(at, b, Membrane.U(Membrane.Cell, 0.97f), 16);
            dl.AddRect(at, b, Membrane.U(Membrane.Plasma, 0.55f), 16);
            dl.AddText(Neon.Small, 12, at + new Vector2(16, 12), Membrane.U(Membrane.Mute), "ASK ABOUT THIS");
            dl.AddText(Neon.Strong, 16, at + new Vector2(16, 30), Membrane.U(Membrane.Text), c.What);
            if (Membrane.Pill("askx", "Close", at + new Vector2(w - 70, 10), 58, 26)) { _ask = null; return; }

            bool idle = !_chat.Busy && !_turnBusy;
            float x = at.X + 16, cy = at.Y + 62;
            foreach (var (label, prompt, question) in AskChips)
            {
                float cw = Membrane.TextW(Neon.Small, 14, label) + 22;
                if (x + cw > b.X - 12) { x = at.X + 16; cy += 34; }
                if (Membrane.Pill("ask" + label, label, new Vector2(x, cy), cw, 28, enabled: idle && c.Detail.Length > 0))
                    AskSend(c, prompt, question);
                x += cw + 6;
            }

            ImGui.SetCursorScreenPos(at + new Vector2(14, 138));
            if (c.FocusInput) { ImGui.SetKeyboardFocusHere(); c.FocusInput = false; }
            ImGui.SetNextItemWidth(w - 28 - 70);
            bool enter = ImGui.InputTextWithHint("##askin", "Or say what to do with it", ref c.Input, 2000, ImGuiInputTextFlags.EnterReturnsTrue);
            if (Membrane.Pill("asksend", "Ask", new Vector2(b.X - 14 - 62, at.Y + 138), 62, 38, primary: true, enabled: idle && c.Input.Trim().Length > 0)
                || (enter && idle && c.Input.Trim().Length > 0))
                AskSend(c, c.Input, question: false);
            if (ImGui.IsKeyPressed(ImGuiKey.Escape, false)) _ask = null;
            else if (ImGui.IsMouseClicked(ImGuiMouseButton.Left) && !ImGui.IsMouseHoveringRect(at, b)) _ask = null;
        }

        void AskSend(AskCard c, string text, bool question)
        {
            string full = $"About one thing in the game that the person pointed at (pixel {(int)c.Frame.X},{(int)c.Frame.Y} of view {c.E.Name}, " +
                          $"top-left origin, a {c.E.W}x{c.E.H} frame). {c.Detail}\n\nTheir words: {text.Trim()}";
            FocusSend(full, takes: _layout == FocusLayout.Reel && !question, shown: $"[{c.What}] {text.Trim()}");
            _ask = null;
        }

        // ---------------------------------------------------------------- Reel's takes

        enum TakeState { None, Asking, Ready, Failed }
        TakeState _takeState;
        ReelTakes.Take? _takeA, _takeB;
        double _takeEndedAt;

        /// <summary>Claude finished a reply in this window's chat: in Reel, its two takes go onto the two engines.</summary>
        void OnFocusReply(ClaudeChat chat, string text)
        {
            if (!ReferenceEquals(chat, _chat) || _takeState != TakeState.Asking) return;
            if (ReelTakes.Parse(text) is not { } takes) { _takeState = TakeState.Failed; return; }
            _takeA = takes.A; _takeB = takes.B;
            _takeState = TakeState.Ready;
            Task.Run(async () =>
            {
                await ApplyTake(_engA, takes.A);
                await ApplyTake(_engB, takes.B);
            });
        }

        async Task ApplyTake(FocusEngine e, ReelTakes.Take take)
        {
            foreach (var s in take.Sets)
            {
                string target = $"{ReelTakes.Word(s.Obj)} {s.Comp} {s.Member}";
                s.Original ??= ReelTakes.ValueOf(Output(await Command(e, "get", target)));
                var r = await Command(e, "set", $"{target} {s.Value}");
                s.Ok = r is { } j && j.TryGetProperty("ok", out var ok) && ok.ValueKind == JsonValueKind.True;
            }
        }

        /// <summary>Neither (or a new request over open takes): the old values go back on both engines.</summary>
        void RestoreTakes()
        {
            var a = _takeA; var b = _takeB;
            _takeA = _takeB = null;
            _takeState = TakeState.None;
            if (a == null && b == null) return;
            Task.Run(async () =>
            {
                foreach (var (e, take) in new[] { (_engA, a), (_engB, b) })
                    foreach (var s in take?.Sets ?? new List<ReelTakes.Set>())
                        if (s.Original != null) await Command(e, "set", $"{ReelTakes.Word(s.Obj)} {s.Comp} {s.Member} {s.Original}");
            });
        }

        /// <summary>Keep A or B: Claude writes the kept values into the project's files, as an ordinary turn.</summary>
        void KeepTake(bool a)
        {
            var keep = a ? _takeA : _takeB;
            if (keep == null) return;
            string name = a ? "A" : "B";
            string lines = string.Join("\n", keep.Sets.Select(s => $"- {s.Obj} {s.Comp}.{s.Member} = {s.Value}"));
            _takeA = _takeB = null;
            _takeState = TakeState.None;
            FocusSend($"Keep take {name} ({keep.Title}): make it last. Write these values into the project's own files (the asset, prefab or " +
                      $"config that sets them; never a runtime-only change), so the game starts with them:\n{lines}",
                takes: false, shown: $"Keep take {name}: {keep.Title}");
        }

        /// <summary>REEL's row under the two views: what the takes are and the choice between them.</summary>
        void DrawTakesRow(Vector2 a, Vector2 b)
        {
            var dl = ImGui.GetWindowDrawList();
            switch (_takeState)
            {
                case TakeState.Asking:
                    dl.AddText(Neon.Small, 15, a + new Vector2(4, 12), Membrane.U(Membrane.Amber), "Claude is making two takes, A and B ...");
                    return;
                case TakeState.Failed:
                    dl.AddText(Neon.Small, 15, a + new Vector2(4, 12), Membrane.U(Membrane.Bad),
                        "No takes came back. Ask again, or open Duet to read Claude's answer.");
                    return;
                case TakeState.None:
                    dl.AddText(Neon.Small, 14, a + new Vector2(4, 12), Membrane.U(Membrane.DimC),
                        "Say what should change: Claude sets one take on A and another on B. Play both, then keep one.");
                    return;
            }
            float bw = 84, gap = 8;
            float tw = (b.X - a.X - 3 * bw - 3 * gap - 12) * 0.5f;
            void Take(string tag, ReelTakes.Take? t, float x)
            {
                var ta = new Vector2(x, a.Y);
                var tb = new Vector2(x + tw, b.Y);
                dl.AddRectFilled(ta, tb, Membrane.U(Membrane.Cell), 12);
                dl.AddRect(ta, tb, Membrane.U(Membrane.Line), 12);
                dl.AddRectFilled(ta + new Vector2(8, 9), ta + new Vector2(34, 35), Membrane.U(Membrane.Plasma), 8);
                Membrane.Centered(dl, Neon.Strong, 14, ta + new Vector2(8, 9), ta + new Vector2(34, 35), Membrane.U(Membrane.On), tag);
                int bad = t?.Sets.Count(s => !s.Ok) ?? 0;
                string title = Short(t?.Title ?? "", 40);
                string why = Short(t?.Why ?? "", (int)Math.Max(10, (tw - 60) / 7.2f) - title.Length);
                dl.AddText(Neon.Strong, 14, ta + new Vector2(44, 6), Membrane.U(Membrane.Text), title);
                dl.AddText(Neon.Small, 13, ta + new Vector2(44, 24), Membrane.U(bad > 0 ? Membrane.Bad : Membrane.Mute),
                    bad > 0 ? $"{bad} value{(bad == 1 ? "" : "s")} not taken yet" : why);
                if (ImGui.IsMouseHoveringRect(ta, tb) && t != null)
                    ImGui.SetTooltip(string.Join("\n", t.Sets.Select(s => $"{s.Obj} {s.Comp}.{s.Member}: {s.Original ?? "?"} -> {s.Value}{(s.Ok ? "" : "  (not taken)")}")));
            }
            Take("A", _takeA, a.X);
            Take("B", _takeB, a.X + tw + 12);
            float x = b.X - 3 * bw - 2 * gap;
            bool idle = !_chat.Busy && !_turnBusy;
            if (Membrane.Pill("keepa", "Keep A", new Vector2(x, a.Y + 4), bw, 36, primary: true, enabled: idle)) KeepTake(true);
            x += bw + gap;
            if (Membrane.Pill("keepb", "Keep B", new Vector2(x, a.Y + 4), bw, 36, primary: true, enabled: idle)) KeepTake(false);
            x += bw + gap;
            if (Membrane.Pill("neither", "Neither", new Vector2(x, a.Y + 4), bw, 36, enabled: idle)) RestoreTakes();
        }
    }
}
