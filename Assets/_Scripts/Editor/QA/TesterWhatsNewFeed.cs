using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

namespace CosmicShore.Editor.QA
{
    /// <summary>What a change is, as the tester's What's New window sorts it (Rev 148 A, Docs/MENU_REDESIGN_B.md 238).</summary>
    public enum TesterChangeKind
    {
        /// <summary>A new thing to play: a <c>feat</c> merge, or any merge with no type that changed the game.</summary>
        Feature = 0,
        /// <summary>A <c>tune</c> or <c>perf</c> merge: the same thing, playing differently.</summary>
        Tuning = 1,
        /// <summary>A <c>fix</c> or <c>revert</c> merge. Folded into one line per day under Essentials.</summary>
        Fix = 2,
        /// <summary>Nothing under <c>Assets/</c> or <c>Packages/</c> changed, or a docs / chore / skills / tools
        /// merge. Shown only under Everything.</summary>
        Tools = 3,
    }

    /// <summary>Whether a change is in the tester's checkout (the "In your copy" / "Pull to get this" label).</summary>
    public enum TesterCopy
    {
        /// <summary>Not worked out (no checkout, or git could not answer): the card shows no label.</summary>
        Unknown = 0,
        /// <summary>HEAD already has it: what the card describes is in the editor now.</summary>
        Have = 1,
        /// <summary>Only on GitHub: pull (or update from bleeding-edge) to get it.</summary>
        Missing = 2,
    }

    /// <summary>One merge into bleeding-edge, as a tester reads it.</summary>
    public sealed class TesterChange
    {
        /// <summary>The merge commit's full sha: the key the tester's marks and removals are kept under.</summary>
        public string Sha;
        /// <summary>When it landed (the merge's commit time, UTC seconds).</summary>
        public long Time;
        /// <summary>Who pushed it: the merger, named through Docs/TEAM.json.</summary>
        public string Who;
        public TesterChangeKind Kind;
        /// <summary>The pull request's title in plain words, its <c>type(scope):</c> prefix taken off.</summary>
        public string Title;
        /// <summary>Lines of the merge message after the title, if any.</summary>
        public string What;
        /// <summary>Where in the game: the title's scope, then vessels and games the changed paths name.</summary>
        public string Where;
        /// <summary>A "Try it:" line from the merge message, or empty.</summary>
        public string TryIt;
        /// <summary>The pull request number, or 0 for a direct push.</summary>
        public int Pr;
        public int Files;
        /// <summary>Whether the tester's checkout has it (<see cref="TesterWhatsNewFeed.MarkCopy"/>).</summary>
        public TesterCopy Copy;

        public bool IsEssential => Kind == TesterChangeKind.Feature || Kind == TesterChangeKind.Tuning;
        public DateTime LocalTime => DateTimeOffset.FromUnixTimeSeconds(Time).LocalDateTime;
    }

    /// <summary>
    /// Turns <c>git log</c> of bleeding-edge into the tester's feed. Pure: no editor calls, so the rules are tested
    /// (TesterWhatsNewFeedTests). The git command it reads is <see cref="LogArguments"/>.
    /// </summary>
    public static class TesterWhatsNewFeed
    {
        const char RecordStart = '\u001d';
        const char Field = '\u001f';
        const char HeaderEnd = '\u001e';

        /// <summary>The branch the feed reads.</summary>
        public const string Branch = "origin/bleeding-edge";

        /// <summary>
        /// Every commit on bleeding-edge's first-parent line since <paramref name="days"/> ago, each with the paths
        /// it changed against the line before it (so a merge lists what the pull request brought in).
        /// </summary>
        public static string[] LogArguments(int days) => new[]
        {
            "log", Branch, "--first-parent", "-m", "--name-only", "--since=" + days + ".days.ago",
            "--format=%x1d%H%x1f%ct%x1f%an%x1f%s%x1f%b%x1e",
        };

        /// <summary>
        /// Every commit bleeding-edge has that the checkout lacks, each with its parents: what
        /// <see cref="MarkCopy"/> reads. One call, however long the feed.
        /// </summary>
        public static readonly string[] MissingArguments = { "rev-list", "--parents", "HEAD.." + Branch };

        /// <summary>
        /// Sets <see cref="TesterChange.Copy"/> on every change from the output of <see cref="MissingArguments"/>.
        /// A change is in the copy when its commit is reachable from HEAD, or, for a merge, when the pull request it
        /// merged is (the tester merged the branch itself, not bleeding-edge): the content is there either way.
        /// </summary>
        public static void MarkCopy(IEnumerable<TesterChange> changes, string revList)
        {
            var missing = new Dictionary<string, string[]>(StringComparer.Ordinal);
            foreach (var line in (revList ?? "").Replace("\r", "").Split('\n'))
            {
                var parts = line.Trim().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
                if (parts.Length > 0) missing[parts[0]] = parts;
            }
            foreach (var c in changes)
            {
                if (!missing.TryGetValue(c.Sha, out var parts)) { c.Copy = TesterCopy.Have; continue; }
                bool branchIn = parts.Length > 2 && !missing.ContainsKey(parts[2]);
                c.Copy = branchIn ? TesterCopy.Have : TesterCopy.Missing;
            }
        }

        static readonly Regex PrMerge = new(@"^Merge pull request #(\d+) from ", RegexOptions.Compiled);
        static readonly Regex LocalPrMerge = new(@"^Merge PR #(\d+):\s*(.*)$", RegexOptions.Compiled);
        static readonly Regex Conventional = new(@"^(\w+)(?:\(([^)]*)\))?!?:\s*(.+)$", RegexOptions.Compiled);
        static readonly Regex TryLine = new(@"^\s*try it\s*:\s*(.+)$", RegexOptions.Compiled | RegexOptions.IgnoreCase);

        static readonly HashSet<string> ToolTypes = new(StringComparer.OrdinalIgnoreCase)
            { "docs", "chore", "ci", "build", "test", "tests", "style" };

        static readonly HashSet<string> ToolScopes = new(StringComparer.OrdinalIgnoreCase)
        {
            "skills", "skill", "tools", "tooling", "frogma", "diag", "diagnostics", "ship", "hooks", "ci",
            "fleet-codex", "swimlanes", "approvals", "compute", "amoebius", "port", "docs",
        };

        /// <summary>Parses the output of <see cref="LogArguments"/>, newest first.</summary>
        /// <param name="names">Vessel and game names to look for in changed paths (CamelCase, as the enums spell them).</param>
        /// <param name="people">A git author name to the person's name (Docs/TEAM.json); unknown names pass through.</param>
        public static List<TesterChange> Parse(string log, IReadOnlyCollection<string> names,
                                               IReadOnlyDictionary<string, string> people)
        {
            var list = new List<TesterChange>();
            if (string.IsNullOrEmpty(log)) return list;
            foreach (var record in log.Split(RecordStart))
            {
                int end = record.IndexOf(HeaderEnd);
                if (end < 0) continue;
                var f = record.Substring(0, end).Split(Field);
                if (f.Length < 5) continue;
                var paths = record.Substring(end + 1)
                    .Split('\n').Select(p => p.Trim()).Where(p => p.Length > 0).ToList();
                var c = Build(f[0], f[1], f[2], f[3], f[4], paths, names, people);
                if (c != null) list.Add(c);
            }
            return list;
        }

        /// <summary>One change from one commit's fields. Null for a merge that brought in nothing.</summary>
        public static TesterChange Build(string sha, string time, string author, string subject, string body,
                                         IList<string> paths, IReadOnlyCollection<string> names,
                                         IReadOnlyDictionary<string, string> people)
        {
            if (paths == null || paths.Count == 0) return null;
            subject = (subject ?? "").Trim();
            var bodyLines = (body ?? "").Replace("\r", "").Split('\n').Select(l => l.TrimEnd()).ToList();

            int pr = 0;
            string title = subject;
            int whatFrom = 0;
            var m = PrMerge.Match(subject);
            if (m.Success)
            {
                pr = int.Parse(m.Groups[1].Value, CultureInfo.InvariantCulture);
                int first = bodyLines.FindIndex(l => l.Trim().Length > 0);
                if (first >= 0) { title = bodyLines[first].Trim(); whatFrom = first + 1; }
            }
            else if ((m = LocalPrMerge.Match(subject)).Success)
            {
                // A pull request merged locally: "Merge PR #N: <title>", the conventional title in the body.
                pr = int.Parse(m.Groups[1].Value, CultureInfo.InvariantCulture);
                title = m.Groups[2].Value.Trim();
                int first = bodyLines.FindIndex(l => l.Trim().Length > 0);
                if (first >= 0 && Conventional.IsMatch(bodyLines[first].Trim())) { title = bodyLines[first].Trim(); whatFrom = first + 1; }
            }

            string type = "", scope = "";
            var cm = Conventional.Match(title);
            if (cm.Success)
            {
                type = cm.Groups[1].Value;
                scope = cm.Groups[2].Value;
                title = cm.Groups[3].Value.Trim();
            }
            if (title.Length > 0) title = char.ToUpperInvariant(title[0]) + title.Substring(1);

            string tryIt = "";
            var what = new StringBuilder();
            for (int i = whatFrom; i < bodyLines.Count; i++)
            {
                var line = bodyLines[i];
                var t = TryLine.Match(line);
                if (t.Success) { if (tryIt.Length == 0) tryIt = t.Groups[1].Value.Trim(); continue; }
                if (line.StartsWith("Co-Authored-By:", StringComparison.OrdinalIgnoreCase) ||
                    line.StartsWith("Claude-Session:", StringComparison.OrdinalIgnoreCase)) continue;
                if (what.Length == 0 && line.Trim().Length == 0) continue;
                what.AppendLine(line);
            }

            long.TryParse(time, NumberStyles.Integer, CultureInfo.InvariantCulture, out var seconds);
            return new TesterChange
            {
                Sha = sha.Trim(),
                Time = seconds,
                Who = Person(author, people),
                Kind = Classify(type, scope, paths),
                Title = title,
                What = FirstParagraph(what.ToString()),
                Where = Where(scope, paths, names),
                TryIt = tryIt,
                Pr = pr,
                Files = paths.Count,
            };
        }

        /// <summary>The kind from the title's type and scope and the paths the change touched.</summary>
        public static TesterChangeKind Classify(string type, string scope, IList<string> paths)
        {
            bool touchesGame = paths.Any(p => p.StartsWith("Assets/", StringComparison.Ordinal) ||
                                              p.StartsWith("Packages/", StringComparison.Ordinal) ||
                                              p.StartsWith("ProjectSettings/", StringComparison.Ordinal));
            if (!touchesGame) return TesterChangeKind.Tools;
            if (ToolTypes.Contains(type ?? "")) return TesterChangeKind.Tools;
            if (!string.IsNullOrEmpty(scope) && scope.Split(',').All(s => ToolScopes.Contains(s.Trim())))
                return TesterChangeKind.Tools;
            switch ((type ?? "").ToLowerInvariant())
            {
                case "fix":
                case "revert":
                    return TesterChangeKind.Fix;
                case "tune":
                case "perf":
                case "balance":
                    return TesterChangeKind.Tuning;
                default:
                    return TesterChangeKind.Feature;
            }
        }

        /// <summary>The title's scope in words, then up to four vessel or game names the changed paths carry,
        /// the most mentioned first.</summary>
        public static string Where(string scope, IList<string> paths, IReadOnlyCollection<string> names)
        {
            var parts = new List<string>();
            if (!string.IsNullOrEmpty(scope))
                foreach (var s in scope.Split(','))
                {
                    var w = Words(s.Trim());
                    if (w.Length > 0 && !parts.Contains(w, StringComparer.OrdinalIgnoreCase)) parts.Add(w);
                }

            if (names != null)
            {
                var gamePaths = paths.Where(p => p.StartsWith("Assets/", StringComparison.Ordinal)).ToList();
                var hits = names
                    .Where(n => n.Length >= 4)
                    .Select(n => (name: n, count: gamePaths.Count(p => p.IndexOf(n, StringComparison.OrdinalIgnoreCase) >= 0)))
                    .Where(h => h.count > 0)
                    .OrderByDescending(h => h.count).ThenBy(h => h.name, StringComparer.Ordinal)
                    .Take(4);
                foreach (var h in hits)
                {
                    var w = Words(h.name);
                    if (!parts.Contains(w, StringComparer.OrdinalIgnoreCase)) parts.Add(w);
                }
            }
            return string.Join(", ", parts.Take(5));
        }

        /// <summary>"time-games" to "Time games", "SkimRace" to "Skim Race", "ui" to "UI".</summary>
        public static string Words(string token)
        {
            if (string.IsNullOrEmpty(token)) return "";
            if (token.Length <= 3 && !token.Contains('-')) return token.ToUpperInvariant();
            var spaced = Regex.Replace(token.Replace('-', ' ').Replace('_', ' '), "(?<=[a-z])(?=[A-Z])", " ").Trim();
            return spaced.Length == 0 ? "" : char.ToUpperInvariant(spaced[0]) + spaced.Substring(1);
        }

        static string Person(string author, IReadOnlyDictionary<string, string> people)
        {
            author = (author ?? "").Trim();
            if (people != null && people.TryGetValue(author, out var name)) return name;
            return author;
        }

        static string FirstParagraph(string text)
        {
            var t = text.Replace("\r", "").Trim();
            int gap = t.IndexOf("\n\n", StringComparison.Ordinal);
            if (gap >= 0) t = t.Substring(0, gap);
            return Regex.Replace(t, @"\s*\n\s*", " ").Trim();
        }

        /// <summary>Changes the tester has not seen yet: newer than their last look and not marked.</summary>
        public static bool IsNew(TesterChange c, long lastSeen, ICollection<string> marked)
            => c.Time > lastSeen && (marked == null || !marked.Contains(c.Sha));

        /// <summary>The greeting's rule: an essential or a fix the tester has not seen, never for tools alone.</summary>
        public static bool ShouldGreet(IEnumerable<TesterChange> changes, long lastSeen,
                                       ICollection<string> marked, ICollection<string> removed)
            => changes.Any(c => c.Kind != TesterChangeKind.Tools && IsNew(c, lastSeen, marked) &&
                                (removed == null || !removed.Contains(c.Sha)));
    }
}
