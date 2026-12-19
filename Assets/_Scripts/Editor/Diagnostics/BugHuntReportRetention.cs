using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text.RegularExpressions;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Which play-test report files are no longer worth keeping (Yash, 2026-12-12: "keep deleting old test reports, once
    /// we secure improved results, we don't wanna be memory short").
    ///
    /// <para>Only DIAGNOSTICS are pruned (<see cref="IsPrunableKind"/>: perf, load, net, crash, redlog). Their result is
    /// secured elsewhere once read - a capture's numbers become its baseline in <c>Docs/perf/baselines.json</c>
    /// (<c>perf_hunt.py</c>), an error becomes a Bug Ledger issue - so the file itself is only evidence for the next
    /// read. Two rules, both on the stamp in the file name (<c>_20261212_063512</c>, <c>Crash-20261016-153826</c>):
    /// a file older than <see cref="MaxAgeDays"/> goes (the sender never sends one that old either), and in each series
    /// (the same report of the same scene: the name with its stamp and load hash taken out) only the newest
    /// <see cref="KeepPerSeries"/> stay - the latest result and the one it is compared with.</para>
    ///
    /// <para>Never pruned: <c>flights</c> and <c>fun</c>. Flights are the corpus the AI learns from
    /// (<c>learn_from_flights.py</c> re-reads all of them each run and keeps the fastest; AI training is LOCKED to its
    /// plan) and fun cards are the elemental loop's sign-offs. Nor the ledger's own files, nor a file whose name carries
    /// no stamp.</para>
    /// </summary>
    public static class BugHuntReportRetention
    {
        /// <summary>A diagnostic older than this many days goes. The same window the sender collects from.</summary>
        public const int MaxAgeDays = 14;

        /// <summary>The newest diagnostics of one series kept: the latest result and the one before it.</summary>
        public const int KeepPerSeries = 2;

        static readonly Regex Stamp = new(@"(20\d{6})[_-](\d{6})", RegexOptions.CultureInvariant);
        static readonly Regex LoadHash = new(@"_[0-9a-f]{12}(?=\.[^.]+$)", RegexOptions.CultureInvariant);

        /// <summary>Report kinds whose old files are pruned. Flights and fun cards are kept (see the class summary).</summary>
        public static bool IsPrunableKind(string kind) =>
            kind is "perf" or "load" or "net" or "crash" or "redlog";

        /// <summary>The time in a report's file name, or false when it carries none (such a file is never pruned).</summary>
        public static bool TryStamp(string fileName, out DateTime utc)
        {
            utc = default;
            var m = Stamp.Match(fileName ?? "");
            return m.Success && DateTime.TryParseExact(m.Groups[1].Value + m.Groups[2].Value, "yyyyMMddHHmmss",
                CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out utc);
        }

        /// <summary>The series a report belongs to: its folder and its name without the stamp and the load hash, so
        /// every <c>load_MinigameSlingshot_*</c> is one series and <c>net_*_main</c> / <c>net_*_player2</c> are two.</summary>
        public static string SeriesOf(string repoPath)
        {
            var dir = Path.GetDirectoryName(repoPath)?.Replace('\\', '/') ?? "";
            var name = LoadHash.Replace(Stamp.Replace(Path.GetFileName(repoPath), ""), "");
            return dir + "/" + name;
        }

        /// <summary>The kind folder of a report path (<c>.../reports/&lt;user&gt;/&lt;kind&gt;/&lt;file&gt;</c>).</summary>
        public static string KindOf(string repoPath)
        {
            var dir = Path.GetDirectoryName(repoPath)?.Replace('\\', '/') ?? "";
            int slash = dir.LastIndexOf('/');
            return slash >= 0 ? dir.Substring(slash + 1) : dir;
        }

        /// <summary>
        /// Of <paramref name="repoPaths"/> (what the branch holds plus what is about to be sent), the ones to drop: every
        /// prunable report older than <see cref="MaxAgeDays"/>, and every prunable report past the newest
        /// <see cref="KeepPerSeries"/> of its series. Deterministic, so a file the rule drops is also never re-sent.
        /// </summary>
        public static HashSet<string> ToPrune(IEnumerable<string> repoPaths, DateTime nowUtc)
        {
            var prune = new HashSet<string>(StringComparer.Ordinal);
            var series = new Dictionary<string, List<(string path, DateTime at)>>(StringComparer.Ordinal);
            var cutoff = nowUtc.AddDays(-MaxAgeDays);

            foreach (var path in repoPaths)
            {
                if (string.IsNullOrEmpty(path) || !IsPrunableKind(KindOf(path))) continue;
                if (!TryStamp(Path.GetFileName(path), out var at)) continue;
                if (at < cutoff) { prune.Add(path); continue; }

                var key = SeriesOf(path);
                if (!series.TryGetValue(key, out var list)) series[key] = list = new List<(string, DateTime)>();
                list.Add((path, at));
            }

            foreach (var list in series.Values)
            {
                if (list.Count <= KeepPerSeries) continue;
                list.Sort((a, b) => b.at != a.at ? b.at.CompareTo(a.at) : string.CompareOrdinal(b.path, a.path));
                for (int i = KeepPerSeries; i < list.Count; i++) prune.Add(list[i].path);
            }
            return prune;
        }
    }
}
