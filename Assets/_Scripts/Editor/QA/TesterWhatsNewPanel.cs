using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>
    /// Source Control's <b>What's New</b> tab (FrogletTools ▸ Build ▸ Source Control, or FrogletTools ▸ QA ▸ What's
    /// New): what landed on bleeding-edge, newest first, one card per change with its time, who pushed it, what it
    /// changes and where (Frogma Rev 148 A, the Feed, picked by Shombith on 2026-11-28; Docs/MENU_REDESIGN_B.md
    /// section 238). Essentials (features and tuning) by default, the day's fixes folded into one line, tool-only
    /// changes only under Everything. Mark and Remove are the tester's own (<see cref="TesterWhatsNewState"/>).
    ///
    /// <para>Each card says whether the tester's checkout has the change ("In your copy") or not ("Pull to get
    /// this", which pulls bleeding-edge or merges it into the tester's branch through the window's own buttons), so
    /// nobody goes looking for something they do not have yet (Shombith, 2026-12-01).</para>
    ///
    /// <para>Drawn in the window's FrogletSeaTheme; the window owns git, this owns the feed and the marks.</para>
    /// </summary>
    public sealed class TesterWhatsNewPanel
    {
        enum View { Essentials = 0, Everything = 1, Removed = 2 }

        const float ColumnMax = 1040f;
        const float Pad = 14f;
        static readonly string[] ViewNames = { "Essentials", "Everything", "Removed" };

        readonly Action _repaint;
        TesterWhatsNewState _state;
        View _view;
        string _search = "";
        Vector2 _scroll;
        readonly HashSet<DateTime> _openFixDays = new();
        /// <summary>The last look as it was when the tab was opened: the new dots hold until the tab is left.</summary>
        long _seenWhenOpened = -1;
        bool _looking;

        public TesterWhatsNewPanel(Action repaint) => _repaint = repaint;

        TesterWhatsNewState State => _state ??= TesterWhatsNewState.Load();

        public void Enable()
        {
            _state = TesterWhatsNewState.Load();
            TesterWhatsNewSource.Changed += OnFeed;
            if (TesterWhatsNewSource.Latest == null && !TesterWhatsNewSource.Busy) TesterWhatsNewSource.Refresh();
        }

        public void Disable() => TesterWhatsNewSource.Changed -= OnFeed;

        /// <summary>The tab came into view: the dots show what was new before this look.</summary>
        public void BeginLook()
        {
            if (_looking) return;
            _looking = true;
            _seenWhenOpened = State.LastSeen;
        }

        /// <summary>The tab was left or the window closed: everything shown counts as seen.</summary>
        public void EndLook()
        {
            if (!_looking) return;
            _looking = false;
            var feed = TesterWhatsNewSource.Latest?.Changes;
            if (feed != null && feed.Count > 0) State.LastSeen = Math.Max(State.LastSeen, feed.Max(c => c.Time));
            _seenWhenOpened = -1;
        }

        void OnFeed()
        {
            var feed = TesterWhatsNewSource.Latest?.Changes;
            if (feed != null && feed.Count > 0) State.Prune(new HashSet<string>(feed.Select(c => c.Sha)));
            _repaint?.Invoke();
        }

        long Seen => _seenWhenOpened < 0 ? State.LastSeen : _seenWhenOpened;

        /// <summary>The tab's label: "What's New", with how many essentials and fixes are new.</summary>
        public string TabLabel()
        {
            var feed = TesterWhatsNewSource.Latest?.Changes;
            if (feed == null) return "What's New";
            var seen = Seen;
            int n = feed.Count(c => c.Kind != TesterChangeKind.Tools && !State.Removed.Contains(c.Sha) &&
                                    TesterWhatsNewFeed.IsNew(c, seen, State.Marked));
            return n > 0 ? "What's New  " + n : "What's New";
        }

        // ── Drawing ─────────────────────────────────────────────────────────────

        /// <param name="body">The tab's area.</param>
        /// <param name="getLabel">The button that brings bleeding-edge in: "Pull" on bleeding-edge, otherwise
        /// "Update from bleeding-edge".</param>
        /// <param name="canGet">False while the window is busy or the checkout cannot take it.</param>
        /// <param name="get">Runs the window's own pull or update.</param>
        public void Draw(Rect body, string getLabel, bool canGet, Action get)
        {
            BeginLook();
            var p = FrogletSeaTheme.Current;
            var result = TesterWhatsNewSource.Latest;
            var all = result?.Changes ?? new List<TesterChange>();

            var top = new Rect(body.x, body.y, body.width, 92f);
            FrogletSeaTheme.Panel(top);
            DrawTop(top, result, all);

            float y = top.yMax + 10f;
            int missing = all.Count(c => c.Copy == TesterCopy.Missing && Shown(c));
            if (missing > 0)
            {
                var bar = new Rect(body.x, y, body.width, 46f);
                FrogletSeaTheme.Panel(bar, FrogletSeaTheme.SliverSmall);
                FrogletSeaTheme.Stripe(bar, p.Gold);
                var bw = FrogletSeaTheme.ButtonWidth(getLabel);
                GUI.Label(new Rect(bar.x + 16f, bar.y + 4f, bar.width - bw - 40f, bar.height - 8f),
                    (missing == 1 ? "1 change here is" : missing + " changes here are") +
                    " not in your copy yet. They are on GitHub; bring bleeding-edge in to try them.",
                    FrogletSeaTheme.BodyWrapped(p.Text));
                if (FrogletSeaTheme.Button(new Rect(bar.xMax - 14f - bw, bar.y + 8f, bw, 30f), getLabel,
                        FrogletSeaTheme.ButtonKind.Primary, canGet, GetTip(getLabel)))
                    get?.Invoke();
                y = bar.yMax + 10f;
            }

            var feedRect = new Rect(body.x, y, body.width, body.yMax - y - 34f);
            FrogletSeaTheme.Panel(feedRect);
            var inner = new Rect(feedRect.x + 4f, feedRect.y + 6f, feedRect.width - 8f, feedRect.height - 10f);
            if (result == null)
                Centered(inner, TesterWhatsNewSource.Busy ? "Reading bleeding-edge..." : "Nothing read yet.");
            else if (!string.IsNullOrEmpty(result.Error))
                Centered(inner, result.Error);
            else
                DrawFeed(inner, all, result.RepoUrl, getLabel, canGet, get);

            DrawFooter(new Rect(body.x, feedRect.yMax + 8f, body.width, 24f));
        }

        static string GetTip(string getLabel) => getLabel == "Pull"
            ? "Pull bleeding-edge from GitHub, so these changes are in your editor."
            : "Merge the latest bleeding-edge into your branch, so these changes are in your editor. Conflicts are undone and named.";

        void DrawTop(Rect r, TesterWhatsNewSource.Result result, List<TesterChange> all)
        {
            var p = FrogletSeaTheme.Current;
            var seen = Seen;
            string sub;
            if (result == null) sub = "Reading bleeding-edge...";
            else if (!string.IsNullOrEmpty(result.FetchProblem)) sub = result.FetchProblem;
            else
            {
                var live = all.Where(c => !State.Removed.Contains(c.Sha)).ToList();
                int e = live.Count(c => c.IsEssential && TesterWhatsNewFeed.IsNew(c, seen, State.Marked));
                int f = live.Count(c => c.Kind == TesterChangeKind.Fix && TesterWhatsNewFeed.IsNew(c, seen, State.Marked));
                string since = seen > 0 ? DateTimeOffset.FromUnixTimeSeconds(seen).LocalDateTime.ToString("ddd d MMM, HH:mm") : "";
                sub = e + f == 0
                    ? (seen > 0 ? "You are up to date. Last looked " + since + "." : "You are up to date.")
                    : e + (e == 1 ? " new essential and " : " new essentials and ") + f + (f == 1 ? " fix" : " fixes") +
                      (seen > 0 ? " since you last looked, " + since + "." : " in the last " + TesterWhatsNewSource.Days + " days.");
            }

            GUI.Label(new Rect(r.x + 16f, r.y + 10f, r.width - 260f, 20f), "WHAT'S NEW ON BLEEDING-EDGE", FrogletSeaTheme.Label);
            GUI.Label(new Rect(r.x + 16f, r.y + 28f, r.width - 260f, 18f), sub, FrogletSeaTheme.BodySoft);

            const string refresh = "Refresh";
            var rw = FrogletSeaTheme.ButtonWidth(refresh, 84f);
            var rr = new Rect(r.xMax - 14f - rw, r.y + 10f, rw, 28f);
            if (FrogletSeaTheme.Button(rr, TesterWhatsNewSource.Busy ? "Reading" : refresh, FrogletSeaTheme.ButtonKind.Quiet,
                    !TesterWhatsNewSource.Busy, "Fetch bleeding-edge and read it again"))
                TesterWhatsNewSource.Refresh();
            if (result != null)
                GUI.Label(new Rect(rr.x - 150f, rr.y + 5f, 142f, 18f), "read " + Ago(result.ReadAt), Soft(TextAnchor.MiddleRight));

            // The row of views, the count, the search and Mark all new.
            float y = r.y + 54f;
            int removed = all.Count(c => State.Removed.Contains(c.Sha));
            float x = r.x + 14f;
            for (int i = 0; i < ViewNames.Length; i++)
            {
                var label = i == (int)View.Removed && removed > 0 ? "Removed " + removed : ViewNames[i];
                var w = FrogletSeaTheme.ButtonWidth(label, 70f);
                if (FrogletSeaTheme.Button(new Rect(x, y, w, 26f), label,
                        (int)_view == i ? FrogletSeaTheme.ButtonKind.Primary : FrogletSeaTheme.ButtonKind.Quiet))
                    _view = (View)i;
                x += w + 6f;
            }

            var fresh = all.Where(c => TesterWhatsNewFeed.IsNew(c, seen, State.Marked) && !State.Removed.Contains(c.Sha))
                           .Select(c => c.Sha).ToList();
            const string markAll = "Mark all new";
            var mw = FrogletSeaTheme.ButtonWidth(markAll);
            var mr = new Rect(r.xMax - 14f - mw, y, mw, 26f);
            if (FrogletSeaTheme.Button(mr, markAll, FrogletSeaTheme.ButtonKind.Quiet, fresh.Count > 0, "Mark every new change as tried"))
                State.SetMarked(fresh);
            var sr = new Rect(mr.x - 8f - 200f, y + 1f, 200f, 24f);
            _search = EditorGUI.TextField(sr, _search, FrogletSeaTheme.Field);
            if (string.IsNullOrEmpty(_search) && Event.current.type == EventType.Repaint)
                GUI.Label(new Rect(sr.x + 8f, sr.y, sr.width - 8f, sr.height), "Search", Soft(TextAnchor.MiddleLeft));
            GUI.Label(new Rect(x + 6f, y + 4f, Mathf.Max(0f, sr.x - x - 14f), 18f), CountLine(all, removed), Soft(TextAnchor.MiddleLeft));
        }

        string CountLine(List<TesterChange> all, int removed)
        {
            var live = all.Where(c => !State.Removed.Contains(c.Sha)).ToList();
            return _view switch
            {
                View.Essentials => live.Count(c => c.IsEssential) + " essentials in " + TesterWhatsNewSource.Days +
                                   " days; tools hidden, fixes folded",
                View.Everything => live.Count + " changes in " + TesterWhatsNewSource.Days + " days, tools included",
                _ => removed == 0 ? "Nothing removed" : removed + " removed by you",
            };
        }

        void DrawFeed(Rect view, List<TesterChange> all, string repoUrl, string getLabel, bool canGet, Action get)
        {
            var seen = Seen;
            var shown = all.Where(c => Shown(c) && Matches(c)).ToList();
            var days = shown.GroupBy(c => c.LocalTime.Date).OrderByDescending(g => g.Key).ToList();

            float colW = Mathf.Min(ColumnMax, view.width - 40f);
            float left = (view.width - 14f - colW) * 0.5f;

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
                    rows.Add((CardHeight(c, colW) + 8f, r => Card(new Rect(r.x, r.y, r.width, r.height - 8f), ch, seen, repoUrl, getLabel, canGet, get)));
                }
                if (fixes.Count == 0) continue;
                bool open = _openFixDays.Contains(day.Key);
                var key = day.Key;
                rows.Add((38f, r => FixFold(new Rect(r.x, r.y, r.width, 30f), key, fixes.Count, open)));
                if (open)
                    foreach (var c in fixes)
                    {
                        var ch = c;
                        rows.Add((34f, r => FixLine(new Rect(r.x, r.y, r.width, 30f), ch, seen, getLabel, canGet, get)));
                    }
            }

            float total = rows.Sum(r => r.h) + 24f;
            var content = new Rect(0, 0, view.width - 14f, total);
            _scroll = FrogletSeaTheme.BeginScroll(view, _scroll, content);
            if (rows.Count == 0)
                Centered(new Rect(0, 0, view.width, view.height),
                    _view == View.Removed ? "Nothing removed." : _search.Length > 0 ? "No change matches the search."
                        : "Nothing landed in the last " + TesterWhatsNewSource.Days + " days.");
            float y = 4f;
            foreach (var (h, draw) in rows)
            {
                var r = new Rect(left, y, colW, h);
                if (r.yMax >= _scroll.y && r.y <= _scroll.y + view.height) draw(r);
                y += h;
            }
            FrogletSeaTheme.EndScroll();
        }

        bool Shown(TesterChange c)
        {
            bool removed = State.Removed.Contains(c.Sha);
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
            return Has(c.Title, s) || Has(c.What, s) || Has(c.Where, s) || Has(c.Who, s) || Has(c.TryIt, s) || Has(c.Pr.ToString(), s);
        }

        static bool Has(string text, string s) => !string.IsNullOrEmpty(text) && text.IndexOf(s, StringComparison.OrdinalIgnoreCase) >= 0;

        void DayHeader(Rect r, DateTime day, int changes, int fixes)
        {
            var label = DayLabel(day).ToUpperInvariant();
            var ls = FrogletSeaTheme.Label;
            var lr = new Rect(r.x, r.y + 16f, ls.CalcSize(new GUIContent(label)).x + 4f, 18f);
            GUI.Label(lr, label, ls);

            var parts = new List<string>();
            if (changes > 0) parts.Add(changes + (changes == 1 ? " change" : " changes"));
            if (fixes > 0) parts.Add(fixes + (fixes == 1 ? " fix" : " fixes"));
            var count = string.Join(", ", parts);
            var cs = Soft(TextAnchor.MiddleRight);
            var cw = cs.CalcSize(new GUIContent(count)).x;
            GUI.Label(new Rect(r.xMax - cw, r.y + 16f, cw, 18f), count, cs);
            FrogletSeaTheme.Rule(new Rect(lr.xMax + 6f, r.y + 25f, Mathf.Max(0f, r.width - lr.width - cw - 18f), 1f));
        }

        float CardHeight(TesterChange c, float w)
        {
            float inner = w - 18f - Pad;
            float h = Pad + 22f + 6f + TitleStyle.CalcHeight(new GUIContent(c.Title), inner);
            if (!string.IsNullOrEmpty(c.What)) h += 4f + BodyStyle.CalcHeight(new GUIContent(c.What), inner);
            if (!string.IsNullOrEmpty(c.TryIt)) h += 6f + TryStyle.CalcHeight(new GUIContent("Try it: " + c.TryIt), inner);
            return h + 8f + 18f + Pad;
        }

        void Card(Rect r, TesterChange c, long seen, string repoUrl, string getLabel, bool canGet, Action get)
        {
            var p = FrogletSeaTheme.Current;
            bool marked = State.Marked.Contains(c.Sha);
            bool removed = State.Removed.Contains(c.Sha);
            bool fresh = !removed && TesterWhatsNewFeed.IsNew(c, seen, State.Marked);

            FrogletSeaTheme.Sliver(r, FrogletSeaTheme.WithAlpha(p.SurfaceRaised, marked ? 0.25f : 0.5f), FrogletSeaTheme.WithAlpha(p.Line, 0.9f));
            FrogletSeaTheme.Stripe(r, KindColor(c.Kind));
            var prev = GUI.color;
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);

            float x = r.x + 18f, y = r.y + Pad, inner = r.width - 18f - Pad;
            float metaEnd = MetaRow(new Rect(x, y, inner, 22f), c, fresh);

            // Mark / Remove, or Restore; then the copy label to their left.
            float bx = r.xMax - Pad;
            if (removed)
            {
                bx -= 84f;
                if (FrogletSeaTheme.Button(new Rect(bx, y, 84f, 22f), "Restore", FrogletSeaTheme.ButtonKind.Quiet, true, "Put it back in the feed"))
                    State.Restore(c.Sha);
            }
            else bx = MarkAndRemove(bx, y, c.Sha, marked);
            GUI.color = prev;
            CopyLabel(new Rect(metaEnd + 10f, y, Mathf.Max(0f, bx - 8f - metaEnd - 10f), 22f), c, getLabel, canGet, get);
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);

            y += 22f + 6f;
            float th = TitleStyle.CalcHeight(new GUIContent(c.Title), inner);
            GUI.Label(new Rect(x, y, inner, th), c.Title, TitleStyle);
            y += th;
            if (!string.IsNullOrEmpty(c.What))
            {
                float wh = BodyStyle.CalcHeight(new GUIContent(c.What), inner);
                GUI.Label(new Rect(x, y + 4f, inner, wh), c.What, BodyStyle);
                y += 4f + wh;
            }
            if (!string.IsNullOrEmpty(c.TryIt))
            {
                var tryText = "Try it: " + c.TryIt;
                float tw = TryStyle.CalcHeight(new GUIContent(tryText), inner);
                GUI.Label(new Rect(x, y + 6f, inner, tw), tryText, TryStyle);
                y += 6f + tw;
            }
            y += 8f;

            // Where, and the pull request.
            string pr = (c.Pr > 0 ? "#" + c.Pr + "  ·  " : "") + c.Files + (c.Files == 1 ? " file" : " files");
            var ps = Soft(TextAnchor.MiddleRight);
            float prW = ps.CalcSize(new GUIContent(pr)).x + 4f;
            var prRect = new Rect(r.xMax - Pad - prW, y, prW, 18f);
            if (c.Pr > 0 && !string.IsNullOrEmpty(repoUrl))
            {
                EditorGUIUtility.AddCursorRect(prRect, MouseCursor.Link);
                if (GUI.Button(prRect, new GUIContent(pr, "Open the pull request"), ps))
                    Application.OpenURL(repoUrl + "/pull/" + c.Pr);
            }
            else GUI.Label(prRect, pr, ps);

            var where = string.IsNullOrEmpty(c.Where) ? "" : "Where: " + c.Where;
            GUI.Label(new Rect(x, y, prRect.x - x - 12f, 18f), new GUIContent(where, c.Where), WhereStyle);
            GUI.color = prev;
        }

        /// <summary>"In your copy" as a quiet chip, or "Pull to get this" as a button that brings bleeding-edge in.</summary>
        void CopyLabel(Rect r, TesterChange c, string getLabel, bool canGet, Action get)
        {
            if (c.Copy == TesterCopy.Unknown || r.width < 60f) return;
            var p = FrogletSeaTheme.Current;
            if (c.Copy == TesterCopy.Have)
            {
                const string have = "In your copy";
                var w = FrogletSeaTheme.PillWidth(have);
                if (w <= r.width) FrogletSeaTheme.Pill(new Rect(r.xMax - w, r.y + 3f, w, 16f), have, p.TextSoft);
                return;
            }
            const string pull = "Pull to get this";
            var bw = FrogletSeaTheme.ButtonWidth(pull, 60f);
            if (bw > r.width) return;
            if (FrogletSeaTheme.Button(new Rect(r.xMax - bw, r.y, bw, 22f), pull, FrogletSeaTheme.ButtonKind.Primary, canGet,
                    "Not in your editor yet. " + GetTip(getLabel)))
                get?.Invoke();
        }

        /// <summary>The × and the Mark button at the card's right. Returns the x left of them.</summary>
        float MarkAndRemove(float right, float y, string sha, bool marked)
        {
            var p = FrogletSeaTheme.Current;
            var xr = new Rect(right - 24f, y, 24f, 22f);
            EditorGUIUtility.AddCursorRect(xr, MouseCursor.Link);
            if (GUI.Button(xr, new GUIContent("×", "Remove it from your feed"), Soft(TextAnchor.MiddleCenter)))
                State.Remove(sha);
            var label = marked ? "✓ Marked" : "Mark";
            var mw = FrogletSeaTheme.ButtonWidth(label, 84f);
            var mr = new Rect(xr.x - 6f - mw, y, mw, 22f);
            if (FrogletSeaTheme.Button(mr, label, marked ? FrogletSeaTheme.ButtonKind.Primary : FrogletSeaTheme.ButtonKind.Quiet, true,
                    marked ? "Unmark it" : "Mark it as tried"))
                State.ToggleMark(sha);
            return mr.x;
        }

        /// <summary>The new dot, the kind pill, the time and who. Returns the x after it.</summary>
        float MetaRow(Rect r, TesterChange c, bool fresh)
        {
            var p = FrogletSeaTheme.Current;
            float x = r.x;
            if (fresh)
            {
                FrogletSeaTheme.Fill(new Rect(x, r.y + 8f, 7f, 7f), p.Selection);
                x += 14f;
            }
            var kind = KindLabel(c.Kind);
            float pw = FrogletSeaTheme.PillWidth(kind);
            FrogletSeaTheme.Pill(new Rect(x, r.y + 3f, pw, 16f), kind, KindColor(c.Kind));
            x += pw + 10f;
            GUI.Label(new Rect(x, r.y, 40f, r.height), c.LocalTime.ToString("HH:mm"), Soft(TextAnchor.MiddleLeft));
            x += 44f;
            var who = FrogletSeaTheme.Body;
            float ww = who.CalcSize(new GUIContent(c.Who)).x + 4f;
            GUI.Label(new Rect(x, r.y, ww, r.height), c.Who, who);
            return x + ww;
        }

        void FixFold(Rect r, DateTime day, int count, bool open)
        {
            var p = FrogletSeaTheme.Current;
            FrogletSeaTheme.Sliver(r, Color.clear, FrogletSeaTheme.WithAlpha(p.Line, 0.9f));
            var label = (open ? "▾  Hide " : "▸  Show ") + count + (count == 1 ? " fix" : " fixes") + " from this day";
            EditorGUIUtility.AddCursorRect(r, MouseCursor.Link);
            if (GUI.Button(new Rect(r.x + 14f, r.y, r.width - 14f, r.height), label, Soft(TextAnchor.MiddleLeft)))
            {
                if (open) _openFixDays.Remove(day); else _openFixDays.Add(day);
            }
        }

        void FixLine(Rect r, TesterChange c, long seen, string getLabel, bool canGet, Action get)
        {
            bool marked = State.Marked.Contains(c.Sha);
            var prev = GUI.color;
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);
            float x = MetaRow(new Rect(r.x + 18f, r.y + 4f, r.width, 22f), c, TesterWhatsNewFeed.IsNew(c, seen, State.Marked));
            float bx = MarkAndRemove(r.xMax - Pad, r.y + 4f, c.Sha, marked);
            GUI.color = prev;
            float copyW = c.Copy == TesterCopy.Missing ? FrogletSeaTheme.ButtonWidth("Pull to get this", 60f)
                        : c.Copy == TesterCopy.Have ? FrogletSeaTheme.PillWidth("In your copy") : 0f;
            CopyLabel(new Rect(bx - 8f - copyW, r.y + 4f, copyW, 22f), c, getLabel, canGet, get);
            if (marked) GUI.color = new Color(1f, 1f, 1f, 0.62f);
            var text = c.Title + (string.IsNullOrEmpty(c.Where) ? "" : "  ·  " + c.Where);
            GUI.Label(new Rect(x + 8f, r.y + 4f, Mathf.Max(0f, bx - 16f - copyW - x - 8f), 22f), new GUIContent(text, text), WhereStyle);
            GUI.color = prev;
        }

        void DrawFooter(Rect r)
        {
            var p = FrogletSeaTheme.Current;
            FrogletSeaTheme.Fill(new Rect(r.x + 4f, r.y + 9f, 7f, 7f), p.Selection);
            GUI.Label(new Rect(r.x + 18f, r.y, r.width - 260f, r.height),
                "new since you last looked     Mark: you have tried it.  Remove: hides it for you only.", Soft(TextAnchor.MiddleLeft));
            var cr = new Rect(r.xMax - 220f, r.y + 4f, 15f, 15f);
            bool greet = FrogletSeaTheme.Check(cr, !State.GreetOff);
            if (greet == State.GreetOff) State.GreetOff = !greet;
            GUI.Label(new Rect(cr.xMax + 8f, r.y, 200f, r.height), "Greet me when Unity opens", Soft(TextAnchor.MiddleLeft));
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
            TesterChangeKind.Feature => "Feature",
            TesterChangeKind.Tuning => "Tuning",
            TesterChangeKind.Fix => "Fix",
            _ => "Tools",
        };

        static Color KindColor(TesterChangeKind k)
        {
            var p = FrogletSeaTheme.Current;
            return k switch
            {
                TesterChangeKind.Feature => p.Blue,
                TesterChangeKind.Tuning => p.Gold,
                TesterChangeKind.Fix => p.TextSoft,
                _ => p.TextOff,
            };
        }

        static void Centered(Rect r, string text)
        {
            var s = new GUIStyle(FrogletSeaTheme.BodyWrapped(FrogletSeaTheme.Current.TextSoft)) { alignment = TextAnchor.MiddleCenter };
            GUI.Label(r, text, s);
        }

        // Styles follow the window's theme, so they are rebuilt when the theme changes.
        static string _stylesFor;
        static GUIStyle _titleStyle, _bodyStyle, _tryStyle, _whereStyle;
        static readonly Dictionary<TextAnchor, GUIStyle> _soft = new();

        static void EnsureStyles()
        {
            var id = FrogletSeaTheme.Current.Id;
            if (_stylesFor == id && _titleStyle != null) return;
            _stylesFor = id;
            var p = FrogletSeaTheme.Current;
            _titleStyle = new GUIStyle(FrogletSeaTheme.LabelStrong) { fontSize = 13, wordWrap = true, normal = { textColor = p.Text } };
            _bodyStyle = new GUIStyle(FrogletSeaTheme.BodyWrapped(p.Text)) { fontSize = 11 };
            _tryStyle = new GUIStyle(FrogletSeaTheme.BodyWrapped(p.Selection)) { fontSize = 11 };
            _whereStyle = new GUIStyle(FrogletSeaTheme.BodySoft) { clipping = TextClipping.Clip, normal = { textColor = p.Text } };
            _soft.Clear();
        }

        static GUIStyle TitleStyle { get { EnsureStyles(); return _titleStyle; } }
        static GUIStyle BodyStyle { get { EnsureStyles(); return _bodyStyle; } }
        static GUIStyle TryStyle { get { EnsureStyles(); return _tryStyle; } }
        static GUIStyle WhereStyle { get { EnsureStyles(); return _whereStyle; } }

        static GUIStyle Soft(TextAnchor a)
        {
            EnsureStyles();
            if (_soft.TryGetValue(a, out var s)) return s;
            s = new GUIStyle(FrogletSeaTheme.BodySoft) { alignment = a, clipping = TextClipping.Clip };
            _soft[a] = s;
            return s;
        }
    }
}
