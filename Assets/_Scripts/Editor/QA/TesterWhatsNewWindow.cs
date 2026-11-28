using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>
    /// The tester's What's New window: what landed on bleeding-edge, newest first, one card per change with its time,
    /// who pushed it, what it changes and where (Frogma Rev 148 A, the Feed, picked by Shombith on 2026-11-28;
    /// Docs/MENU_REDESIGN_B.md section 238). Essentials (features and tuning) by default, the day's fixes folded into
    /// one line, tool-only changes only under Everything. Mark and Remove are the tester's own
    /// (<see cref="TesterWhatsNewState"/>).
    ///
    /// A READER: it writes nothing under Assets/ and nothing to git (it only fetches), so it carries no ship panel
    /// (Docs/TOOLING.md section 6).
    /// </summary>
    public class TesterWhatsNewWindow : EditorWindow
    {
        enum View { Essentials = 0, Everything = 1, Removed = 2 }

        const float ColumnMax = 1040f;
        const float Pad = 12f;

        TesterWhatsNewState _state;
        View _view;
        string _search = "";
        Vector2 _scroll;
        readonly HashSet<DateTime> _openFixDays = new();
        long _seenWhenOpened = -1;

        [MenuItem("FrogletTools/QA/What's New", false, 181)]
        [FrogletTool(FrogletToolCategory.Qa, Importance = 5,
            DisplayName = "What's New",
            Description = "What landed on bleeding-edge: time, who, what and where, with your own marks.",
            DocPath = "Docs/MENU_REDESIGN_B.md")]
        public static void Open()
        {
            var w = GetWindow<TesterWhatsNewWindow>();
            w.titleContent = new GUIContent("What's New", EditorGUIUtility.IconContent("console.infoicon.sml").image);
            w.minSize = new Vector2(640f, 420f);
            w.Show();
            if (TesterWhatsNewSource.Latest == null && !TesterWhatsNewSource.Busy) TesterWhatsNewSource.Refresh();
        }

        void OnEnable()
        {
            _state = TesterWhatsNewState.Load();
            _seenWhenOpened = _state.LastSeen;
            TesterWhatsNewSource.Changed += OnFeed;
            if (TesterWhatsNewSource.Latest == null && !TesterWhatsNewSource.Busy) TesterWhatsNewSource.Refresh();
        }

        void OnDisable() => TesterWhatsNewSource.Changed -= OnFeed;

        void OnDestroy()
        {
            // The dots stay while the window is open (a script reload disables it but keeps it open); closing it is the look.
            var feed = TesterWhatsNewSource.Latest?.Changes;
            if (feed != null && feed.Count > 0 && _state != null)
                _state.LastSeen = Math.Max(_state.LastSeen, feed.Max(c => c.Time));
        }

        void OnFeed()
        {
            var feed = TesterWhatsNewSource.Latest?.Changes;
            if (feed != null && feed.Count > 0) _state.Prune(new HashSet<string>(feed.Select(c => c.Sha)));
            Repaint();
        }

        // ── Drawing ─────────────────────────────────────────────────────────────

        void OnGUI()
        {
            _state ??= TesterWhatsNewState.Load();
            var result = TesterWhatsNewSource.Latest;
            var all = result?.Changes ?? new List<TesterChange>();
            long seen = _seenWhenOpened < 0 ? _state.LastSeen : _seenWhenOpened;

            DrawBanner(result, all, seen);
            DrawToolbar(all, seen);

            var foot = new Rect(0, position.height - 28f, position.width, 28f);
            var body = GUILayoutUtility.GetRect(0, 0, GUILayout.ExpandWidth(true), GUILayout.ExpandHeight(true));
            body.height = foot.y - body.y;
            FrogletEditorPalette.DrawRect(body, FrogletEditorPalette.Surface);

            if (result == null)
                Centered(body, TesterWhatsNewSource.Busy ? "Reading bleeding-edge..." : "Nothing read yet.");
            else if (!string.IsNullOrEmpty(result.Error))
                Centered(body, result.Error);
            else
                DrawFeed(body, all, seen, result.RepoUrl);

            DrawFooter(foot);
        }

        void DrawBanner(TesterWhatsNewSource.Result result, List<TesterChange> all, long seen)
        {
            string sub;
            if (result == null) sub = "Reading bleeding-edge...";
            else if (!string.IsNullOrEmpty(result.FetchProblem)) sub = result.FetchProblem;
            else
            {
                var live = all.Where(c => !_state.Removed.Contains(c.Sha)).ToList();
                int e = live.Count(c => c.IsEssential && TesterWhatsNewFeed.IsNew(c, seen, _state.Marked));
                int f = live.Count(c => c.Kind == TesterChangeKind.Fix && TesterWhatsNewFeed.IsNew(c, seen, _state.Marked));
                string since = seen > 0 ? DateTimeOffset.FromUnixTimeSeconds(seen).LocalDateTime.ToString("ddd d MMM, HH:mm") : "";
                sub = e + f == 0
                    ? (seen > 0 ? "You are up to date. Last looked " + since : "You are up to date.")
                    : e + (e == 1 ? " new essential and " : " new essentials and ") + f + (f == 1 ? " fix" : " fixes") +
                      (seen > 0 ? " since you last looked, " + since : " in the last " + TesterWhatsNewSource.Days + " days");
            }

            FrogletEditorPalette.Banner("What's new on bleeding-edge", sub, FrogletEditorPalette.Info, 56f);
            var b = GUILayoutUtility.GetLastRect();
            var btn = new Rect(b.xMax - 96f, b.y + 16f, 84f, 24f);
            if (FrogletEditorPalette.ColorButton(btn, TesterWhatsNewSource.Busy ? "Reading..." : "Refresh",
                    FrogletEditorPalette.Info, "Fetch bleeding-edge and read it again", !TesterWhatsNewSource.Busy, true))
                TesterWhatsNewSource.Refresh();
            if (result != null)
                GUI.Label(new Rect(btn.x - 170f, btn.y, 162f, 24f), "fetched " + Ago(result.ReadAt), Meta(TextAnchor.MiddleRight));
        }

        void DrawToolbar(List<TesterChange> all, long seen)
        {
            int removed = all.Count(c => _state.Removed.Contains(c.Sha));
            using (new EditorGUILayout.HorizontalScope(EditorStyles.toolbar, GUILayout.Height(30f)))
            {
                GUILayout.Space(6f);
                _view = (View)GUILayout.Toolbar((int)_view,
                    new[] { "Essentials", "Everything", removed > 0 ? "Removed (" + removed + ")" : "Removed" },
                    EditorStyles.toolbarButton, GUILayout.Width(300f));
                GUILayout.Space(10f);
                GUILayout.Label(CountLine(all, removed), Meta(TextAnchor.MiddleLeft));
                GUILayout.FlexibleSpace();
                _search = GUILayout.TextField(_search, EditorStyles.toolbarSearchField, GUILayout.Width(200f));
                var fresh = all.Where(c => TesterWhatsNewFeed.IsNew(c, seen, _state.Marked) && !_state.Removed.Contains(c.Sha))
                               .Select(c => c.Sha).ToList();
                using (new EditorGUI.DisabledScope(fresh.Count == 0))
                    if (GUILayout.Button("Mark all new", EditorStyles.toolbarButton, GUILayout.Width(90f)))
                        _state.SetMarked(fresh);
                GUILayout.Space(4f);
            }
        }

        string CountLine(List<TesterChange> all, int removed)
        {
            var live = all.Where(c => !_state.Removed.Contains(c.Sha)).ToList();
            return _view switch
            {
                View.Essentials => live.Count(c => c.IsEssential) + " essentials in " + TesterWhatsNewSource.Days +
                                   " days; " + live.Count(c => c.Kind == TesterChangeKind.Tools) + " tool changes hidden, fixes folded",
                View.Everything => live.Count + " changes in " + TesterWhatsNewSource.Days + " days, tools included",
                _ => removed == 0 ? "Nothing removed" : removed + " removed by you; Restore brings one back",
            };
        }

        void DrawFeed(Rect body, List<TesterChange> all, long seen, string repoUrl)
        {
            var shown = all.Where(c => Shown(c) && Matches(c)).ToList();
            var days = shown.GroupBy(c => c.LocalTime.Date).OrderByDescending(g => g.Key).ToList();

            float colW = Mathf.Min(ColumnMax, body.width - 40f);
            float x = body.x + (body.width - colW) * 0.5f;

            // Measure first, so the scroll view knows its height.
            var rows = new List<(float h, Action<Rect> draw)>();
            foreach (var day in days)
            {
                var big = day.Where(c => _view == View.Removed || c.Kind != TesterChangeKind.Fix).ToList();
                var fixes = _view == View.Removed ? new List<TesterChange>() : day.Where(c => c.Kind == TesterChangeKind.Fix).ToList();
                rows.Add((40f, r => DayHeader(r, day.Key, big.Count, fixes.Count)));
                foreach (var c in big)
                {
                    var ch = c;
                    rows.Add((CardHeight(c, colW) + 8f, r => Card(new Rect(r.x, r.y, r.width, r.height - 8f), ch, seen, repoUrl)));
                }
                if (fixes.Count == 0) continue;
                bool open = _openFixDays.Contains(day.Key);
                var key = day.Key;
                rows.Add((38f, r => FixFold(new Rect(r.x, r.y, r.width, 30f), key, fixes.Count, open)));
                if (open)
                    foreach (var c in fixes)
                    {
                        var ch = c;
                        rows.Add((34f, r => FixLine(new Rect(r.x, r.y, r.width, 30f), ch, seen)));
                    }
            }

            float total = rows.Sum(r => r.h) + 24f;
            _scroll = GUI.BeginScrollView(body, _scroll, new Rect(0, 0, body.width - 16f, total));
            if (rows.Count == 0)
                Centered(new Rect(0, 0, body.width, body.height),
                    _view == View.Removed ? "Nothing removed." : _search.Length > 0 ? "No change matches the search." : "Nothing landed in the last " + TesterWhatsNewSource.Days + " days.");
            float y = 6f;
            float left = x - body.x;
            foreach (var (h, draw) in rows)
            {
                var r = new Rect(left, y, colW, h);
                if (r.yMax >= _scroll.y && r.y <= _scroll.y + body.height) draw(r);
                y += h;
            }
            GUI.EndScrollView();
        }

        bool Shown(TesterChange c)
        {
            bool removed = _state.Removed.Contains(c.Sha);
            return _view switch
            {
                View.Removed => removed,
                View.Essentials => !removed && c.Kind != TesterChangeKind.Tools,
                _ => !removed,
            };
        }

        bool Matches(TesterChange c)
        {
            if (string.IsNullOrWhiteSpace(_search)) return true;
            var s = _search.Trim();
            return Has(c.Title, s) || Has(c.What, s) || Has(c.Where, s) || Has(c.Who, s) || Has(c.Pr.ToString(), s);
        }

        static bool Has(string text, string s) => !string.IsNullOrEmpty(text) && text.IndexOf(s, StringComparison.OrdinalIgnoreCase) >= 0;

        void DayHeader(Rect r, DateTime day, int changes, int fixes)
        {
            var label = DayLabel(day).ToUpperInvariant();
            var ls = new GUIStyle(EditorStyles.boldLabel) { fontSize = 10, normal = { textColor = FrogletEditorPalette.Muted } };
            var lr = new Rect(r.x, r.y + 18f, ls.CalcSize(new GUIContent(label)).x + 4f, 16f);
            GUI.Label(lr, label, ls);

            var parts = new List<string>();
            if (changes > 0) parts.Add(changes + (changes == 1 ? " change" : " changes"));
            if (fixes > 0) parts.Add(fixes + (fixes == 1 ? " fix" : " fixes"));
            var count = string.Join(", ", parts);
            var cw = Meta(TextAnchor.MiddleRight).CalcSize(new GUIContent(count)).x;
            GUI.Label(new Rect(r.xMax - cw, r.y + 18f, cw, 16f), count, Meta(TextAnchor.MiddleRight));
            FrogletEditorPalette.DrawRect(new Rect(lr.xMax + 6f, r.y + 26f, r.width - lr.width - cw - 18f, 1f),
                FrogletEditorPalette.SurfaceRaised);
        }

        float CardHeight(TesterChange c, float w)
        {
            float inner = w - 18f - Pad;
            float h = Pad + 22f + 6f + TitleStyle.CalcHeight(new GUIContent(c.Title), inner);
            if (!string.IsNullOrEmpty(c.What)) h += 4f + BodyStyle.CalcHeight(new GUIContent(c.What), inner);
            return h + 8f + 18f + Pad;
        }

        void Card(Rect r, TesterChange c, long seen, string repoUrl)
        {
            bool marked = _state.Marked.Contains(c.Sha);
            bool removed = _state.Removed.Contains(c.Sha);
            bool fresh = !removed && TesterWhatsNewFeed.IsNew(c, seen, _state.Marked);
            var accent = KindColor(c.Kind);

            FrogletEditorPalette.DrawCard(r, FrogletEditorPalette.SurfaceRaised, Color.black.WithAlpha(0.35f));
            FrogletEditorPalette.DrawAccentStripe(r, accent);
            var prev = GUI.color;
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);

            float x = r.x + 18f, y = r.y + Pad, inner = r.width - 18f - Pad;
            x = MetaRow(new Rect(x, y, inner, 22f), c, fresh);

            // Mark / Remove, or Restore.
            float bx = r.xMax - Pad;
            if (removed)
            {
                if (FrogletEditorPalette.ColorButton(new Rect(bx - 84f, y, 84f, 22f), "Restore", FrogletEditorPalette.Slate, "Put it back in the feed", true, true))
                    _state.Restore(c.Sha);
            }
            else
            {
                if (GUI.Button(new Rect(bx - 24f, y, 24f, 22f), new GUIContent("×", "Remove it from your feed"), EditorStyles.label))
                    _state.Remove(c.Sha);
                if (FrogletEditorPalette.ColorButton(new Rect(bx - 24f - 6f - 84f, y, 84f, 22f), marked ? "✓ Marked" : "Mark",
                        marked ? FrogletEditorPalette.Ok : FrogletEditorPalette.Slate,
                        marked ? "Unmark it" : "Mark it as tried", true, true))
                    _state.ToggleMark(c.Sha);
            }

            y += 22f + 6f;
            float th = TitleStyle.CalcHeight(new GUIContent(c.Title), inner);
            GUI.Label(new Rect(r.x + 18f, y, inner, th), c.Title, TitleStyle);
            y += th;
            if (!string.IsNullOrEmpty(c.What))
            {
                float wh = BodyStyle.CalcHeight(new GUIContent(c.What), inner);
                GUI.Label(new Rect(r.x + 18f, y + 4f, inner, wh), c.What, BodyStyle);
                y += 4f + wh;
            }
            y += 8f;

            // Where, Try it, and the pull request.
            string pr = (c.Pr > 0 ? "#" + c.Pr + "  ·  " : "") + c.Files + (c.Files == 1 ? " file" : " files");
            float prW = Meta(TextAnchor.MiddleRight).CalcSize(new GUIContent(pr)).x + 4f;
            var prRect = new Rect(r.xMax - Pad - prW, y, prW, 18f);
            if (c.Pr > 0 && !string.IsNullOrEmpty(repoUrl))
            {
                EditorGUIUtility.AddCursorRect(prRect, MouseCursor.Link);
                if (GUI.Button(prRect, new GUIContent(pr, "Open the pull request"), Meta(TextAnchor.MiddleRight)))
                    Application.OpenURL(repoUrl + "/pull/" + c.Pr);
            }
            else GUI.Label(prRect, pr, Meta(TextAnchor.MiddleRight));

            float lineW = prRect.x - (r.x + 18f) - 12f;
            bool hasTry = !string.IsNullOrEmpty(c.TryIt);
            float whereW = hasTry ? lineW * 0.45f : lineW;
            var where = string.IsNullOrEmpty(c.Where) ? "" : "Where: " + c.Where;
            GUI.Label(new Rect(r.x + 18f, y, whereW, 18f), new GUIContent(where, c.Where), WhereStyle);
            if (hasTry)
                GUI.Label(new Rect(r.x + 18f + whereW + 12f, y, lineW - whereW - 12f, 18f),
                    new GUIContent("Try it: " + c.TryIt, c.TryIt), Meta(TextAnchor.MiddleLeft));
            GUI.color = prev;
        }

        /// <summary>The new dot, the kind pill, the time and who. Returns the x after it.</summary>
        float MetaRow(Rect r, TesterChange c, bool fresh)
        {
            float x = r.x;
            if (fresh)
            {
                FrogletEditorPalette.DrawRect(new Rect(x, r.y + 8f, 7f, 7f), FrogletEditorPalette.Info);
                x += 14f;
            }
            var kind = KindLabel(c.Kind);
            float pw = FrogletEditorPalette.Pill.CalcSize(new GUIContent(kind)).x + 14f;
            FrogletEditorPalette.StatusPill(new Rect(x, r.y + 3f, pw, 16f), kind, KindColor(c.Kind));
            x += pw + 10f;
            var time = c.LocalTime.ToString("HH:mm");
            GUI.Label(new Rect(x, r.y, 40f, r.height), time, Meta(TextAnchor.MiddleLeft));
            x += 44f;
            var who = new GUIStyle(EditorStyles.label) { fontSize = 11, normal = { textColor = FrogletEditorPalette.BodyText } };
            float ww = who.CalcSize(new GUIContent(c.Who)).x + 4f;
            GUI.Label(new Rect(x, r.y, ww, r.height), c.Who, who);
            return x + ww;
        }

        void FixFold(Rect r, DateTime day, int count, bool open)
        {
            FrogletEditorPalette.DrawCard(r, Color.clear, FrogletEditorPalette.Muted.WithAlpha(0.3f));
            var label = (open ? "▾  Hide " : "▸  Show ") + count + (count == 1 ? " fix" : " fixes") + " from this day";
            EditorGUIUtility.AddCursorRect(r, MouseCursor.Link);
            if (GUI.Button(new Rect(r.x + 14f, r.y, r.width - 14f, r.height), label, Meta(TextAnchor.MiddleLeft)))
            {
                if (open) _openFixDays.Remove(day); else _openFixDays.Add(day);
            }
        }

        void FixLine(Rect r, TesterChange c, long seen)
        {
            bool marked = _state.Marked.Contains(c.Sha);
            var prev = GUI.color;
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);
            float x = MetaRow(new Rect(r.x + 18f, r.y + 4f, r.width, 22f), c, TesterWhatsNewFeed.IsNew(c, seen, _state.Marked));
            float bx = r.xMax - Pad;
            if (GUI.Button(new Rect(bx - 24f, r.y + 4f, 24f, 22f), new GUIContent("×", "Remove it from your feed"), EditorStyles.label))
                _state.Remove(c.Sha);
            if (FrogletEditorPalette.ColorButton(new Rect(bx - 24f - 6f - 84f, r.y + 4f, 84f, 22f), marked ? "✓ Marked" : "Mark",
                    marked ? FrogletEditorPalette.Ok : FrogletEditorPalette.Slate, marked ? "Unmark it" : "Mark it as tried", true, true))
                _state.ToggleMark(c.Sha);
            var text = c.Title + (string.IsNullOrEmpty(c.Where) ? "" : "  ·  " + c.Where);
            GUI.Label(new Rect(x + 8f, r.y + 4f, bx - 120f - x - 8f, 22f), new GUIContent(text, text), WhereStyle);
            GUI.color = prev;
        }

        void DrawFooter(Rect r)
        {
            FrogletEditorPalette.DrawRect(r, FrogletEditorPalette.SurfaceRaised);
            FrogletEditorPalette.DrawRect(new Rect(r.x + 12f, r.y + 11f, 7f, 7f), FrogletEditorPalette.Info);
            GUI.Label(new Rect(r.x + 26f, r.y, 520f, r.height),
                "new since you last looked     Mark: you have tried it.  Remove: hides it for you only.", Meta(TextAnchor.MiddleLeft));
            var tr = new Rect(r.xMax - 220f, r.y + 5f, 210f, 18f);
            bool greet = GUI.Toggle(tr, !_state.GreetOff, " Greet me when Unity opens");
            if (greet == _state.GreetOff) _state.GreetOff = !greet;
        }

        // ── Words and styles ────────────────────────────────────────────────────

        static string DayLabel(DateTime day)
        {
            var today = DateTime.Now.Date;
            if (day == today) return "Today, " + day.ToString("ddd d MMM");
            if (day == today.AddDays(-1)) return "Yesterday, " + day.ToString("ddd d MMM");
            return day.ToString("ddd d MMM");
        }

        static string Ago(DateTime t)
        {
            var s = DateTime.Now - t;
            if (s.TotalMinutes < 1) return "just now";
            if (s.TotalMinutes < 60) return (int)s.TotalMinutes + " min ago";
            if (s.TotalHours < 24) return (int)s.TotalHours + " h ago";
            return t.ToString("ddd d MMM, HH:mm");
        }

        static string KindLabel(TesterChangeKind k) => k switch
        {
            TesterChangeKind.Feature => "FEATURE",
            TesterChangeKind.Tuning => "TUNING",
            TesterChangeKind.Fix => "FIX",
            _ => "TOOLS",
        };

        static Color KindColor(TesterChangeKind k) => k switch
        {
            TesterChangeKind.Feature => FrogletEditorPalette.Info,
            TesterChangeKind.Tuning => FrogletEditorPalette.Warn,
            TesterChangeKind.Fix => FrogletEditorPalette.Slate,
            _ => FrogletEditorPalette.Muted,
        };

        static void Centered(Rect r, string text)
        {
            var s = new GUIStyle(EditorStyles.label) { alignment = TextAnchor.MiddleCenter, wordWrap = true, normal = { textColor = FrogletEditorPalette.Muted } };
            GUI.Label(r, text, s);
        }

        static GUIStyle _titleStyle, _bodyStyle, _whereStyle;
        static readonly Dictionary<TextAnchor, GUIStyle> _meta = new();

        static GUIStyle TitleStyle => _titleStyle ??= new GUIStyle(EditorStyles.boldLabel)
            { fontSize = 13, wordWrap = true, normal = { textColor = FrogletEditorPalette.HeaderText } };

        static GUIStyle BodyStyle => _bodyStyle ??= new GUIStyle(EditorStyles.label)
            { fontSize = 11, wordWrap = true, normal = { textColor = FrogletEditorPalette.BodyText } };

        static GUIStyle WhereStyle => _whereStyle ??= new GUIStyle(EditorStyles.label)
            { fontSize = 11, clipping = TextClipping.Clip, normal = { textColor = FrogletEditorPalette.BodyText } };

        static GUIStyle Meta(TextAnchor a)
        {
            if (_meta.TryGetValue(a, out var s)) return s;
            s = new GUIStyle(EditorStyles.label) { fontSize = 11, alignment = a, clipping = TextClipping.Clip, normal = { textColor = FrogletEditorPalette.Muted } };
            _meta[a] = s;
            return s;
        }
    }
}
