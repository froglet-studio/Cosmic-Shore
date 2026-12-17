using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// The diagnostic FILES a play test leaves behind, gathered so "Send to Claude"
    /// (<see cref="BugHuntAutoSend"/>) carries them with the console errors. Three producers, all
    /// already running on every machine:
    ///
    /// <list type="bullet">
    /// <item><b>redlog</b> — every red Console entry of a play session, with context
    /// (<c>Logs/RedConsole/redconsole_*.log</c>, Yash's <c>RedConsoleLog</c>).</item>
    /// <item><b>crash</b> — the Crash Detector's abnormal-exit reports (<c>Logs/CrashDetector/Crash-*.log</c>).</item>
    /// <item><b>perf</b> — the DiagnosticsHUD's JSON reports and captures
    /// (<c>Documents/CosmicShore Diagnostics/*.json</c>).</item>
    /// <item><b>flights</b> — human Regatta flights the Squirrel AI learns from
    /// (<c>Documents/CosmicShore Diagnostics/Flights/flight_*.json</c>, <c>HumanFlightRecorder</c>).</item>
    /// <item><b>fun</b> — the one-minute fun card's answers (<c>Documents/CosmicShore Diagnostics/FunCards/funcard_*.json</c>,
    /// <see cref="FunCard"/>; read with <c>Tools/Build/fun_cards.py</c>).</item>
    /// <item><b>net</b> — the logs of a multiplayer play test, one file per player (the main editor and each
    /// MPPM virtual player): its session record and console (<c>Logs/NetSessions/net_*.json</c>,
    /// <see cref="NetTestLogs"/>; read with <c>Tools/Build/net_logs.py</c>).</item>
    /// </list>
    ///
    /// Each lands at <c>BugLedger/shared/reports/&lt;user&gt;/&lt;kind&gt;/&lt;file&gt;</c> on the sender's
    /// <c>bugledger/&lt;user&gt;</c> branch. "New" means not on that branch yet, so nothing is sent twice.
    /// Bounded on purpose — recent files only, a size cap per file, a count cap per send, newest
    /// first: the branch carries evidence, not an archive.
    /// </summary>
    public static class BugHuntReports
    {
        const long MaxFileBytes = 512 * 1024;
        const long MaxFlightBytes = 8L * 1024 * 1024;
        const int MaxFilesPerSend = 12;
        const int MaxAgeDays = BugHuntReportRetention.MaxAgeDays;

        /// <summary>One file to send: where it is on disk, where it goes in the branch.</summary>
        public readonly struct Report
        {
            public readonly string Source;
            public readonly string RepoPath;
            public readonly string Kind;

            public Report(string source, string repoPath, string kind)
            {
                Source = source;
                RepoPath = repoPath;
                Kind = kind;
            }
        }

        /// <summary>
        /// Main thread only (resolves <c>DiagnosticsHUD.OutputDirectory</c>, which may fall back to
        /// <c>Application.persistentDataPath</c>). Every recent candidate, newest first, uncapped —
        /// the sender drops the ones its branch already has, then applies <see cref="Cap"/>.
        /// Never throws: a missing or unreadable folder contributes nothing.
        /// <para><paramref name="expired"/>, when given, receives every local report file past the window: never sent
        /// again, so the sender deletes it from this machine once it is safe (<see cref="BugHuntReportRetention"/>).</para>
        /// </summary>
        public static List<Report> Candidates(string reportsRepoDir, string user, List<Report> expired = null)
        {
            var candidates = new List<(FileInfo file, string kind)>();
            var old = expired != null ? new List<(FileInfo file, string kind)>() : null;
            string projectRoot = Directory.GetParent(Application.dataPath)!.FullName;
            var cutoff = DateTime.UtcNow.AddDays(-MaxAgeDays);

            Collect(candidates, Path.Combine(projectRoot, "Logs", "RedConsole"), "redconsole_*.log", "redlog", cutoff, MaxFileBytes, old);
            Collect(candidates, Path.Combine(projectRoot, "Logs", "CrashDetector"), "Crash-*.log", "crash", cutoff, MaxFileBytes, old);
            string perfDir = null;
            try { perfDir = DiagnosticsHUD.OutputDirectory; } catch { /* no Documents folder */ }
            if (perfDir != null) Collect(candidates, perfDir, "*.json", "perf", cutoff, MaxFileBytes, old);
            // Human Regatta flights for the Squirrel AI to learn from (HumanFlightRecorder, learn_from_flights.py).
            // A flight is ~130 bytes a sample at 10 Hz plus its rail, so a long race passes the 512 KB report cap; a
            // flight over it was skipped SILENTLY (no file sent, no question asked). Flights get their own cap.
            if (perfDir != null) Collect(candidates, Path.Combine(perfDir, "Flights"), "flight_*.json", "flights", cutoff, MaxFlightBytes, old);
            // Rides on a possessed creature (PossessionRecorder, the Jewel Wasp; Garrett, 2026-11-14): fauna learn from them as
            // the vessels learn from the flights, so they go with the flights. Not flight_*, so no vessel learner reads one.
            if (perfDir != null) Collect(candidates, Path.Combine(perfDir, "Flights"), "possession_*.json", "flights", cutoff, MaxFlightBytes, old);
            // The one-minute fun card's answers (FunCard): the elemental loop's step 1 and 2 sign-offs, read by
            // Tools/Build/fun_cards.py from every bugledger branch.
            if (perfDir != null) Collect(candidates, Path.Combine(perfDir, FunCard.FolderName), "funcard_*.json", "fun", cutoff, MaxFileBytes, old);
            // Multiplayer test logs (NetTestLogs). Virtual players write into the main project's folder; the
            // Library/VP scan is the fallback for a layout where one could not tell it was a virtual player.
            Collect(candidates, Path.Combine(projectRoot, "Logs", NetTestLogs.FolderName), "net_*.json", "net", cutoff, MaxFileBytes, old);
            try
            {
                var vp = Path.Combine(projectRoot, "Library", "VP");
                if (Directory.Exists(vp))
                    foreach (var dir in Directory.GetDirectories(vp))
                        Collect(candidates, Path.Combine(dir, "Logs", NetTestLogs.FolderName), "net_*.json", "net", cutoff, MaxFileBytes, old);
            }
            catch { /* unreadable VP folder contributes nothing */ }
            // Load Time Insights reports (LoadInsights): every load of an online session records by itself (B36), the
            // return to the menu included. Only the JSON; the .txt beside it is the same report for people. A report
            // holds up to 4,096 spans, so it gets the flights' larger cap rather than being skipped silently.
            Collect(candidates, Path.Combine(Application.persistentDataPath, LoadInsights.OutputSubfolder), "load_*.json",
                    "load", cutoff, MaxFlightBytes, old);

            candidates.Sort((a, b) => b.file.LastWriteTimeUtc.CompareTo(a.file.LastWriteTimeUtc));
            var reports = new List<Report>(candidates.Count);
            foreach (var (file, kind) in candidates)
                reports.Add(new Report(file.FullName, $"{reportsRepoDir}/{Slug(user)}/{kind}/{file.Name}", kind));
            if (old != null)
                foreach (var (file, kind) in old)
                    expired.Add(new Report(file.FullName, $"{reportsRepoDir}/{Slug(user)}/{kind}/{file.Name}", kind));
            return reports;
        }

        /// <summary>The newest <see cref="MaxFilesPerSend"/> of <paramref name="unsent"/>.</summary>
        public static List<Report> Cap(List<Report> unsent)
            => unsent.Count <= MaxFilesPerSend ? unsent : unsent.GetRange(0, MaxFilesPerSend);

        public static string Slug(string s)
        {
            if (string.IsNullOrEmpty(s)) return "unknown";
            var chars = s.ToLowerInvariant().ToCharArray();
            for (int i = 0; i < chars.Length; i++)
                if (!char.IsLetterOrDigit(chars[i]) && chars[i] != '-') chars[i] = '-';
            return new string(chars);
        }

        static void Collect(List<(FileInfo, string)> into, string dir, string pattern, string kind, DateTime cutoff,
                            long maxBytes = MaxFileBytes, List<(FileInfo, string)> expired = null)
        {
            try
            {
                if (!Directory.Exists(dir)) return;
                foreach (var path in Directory.GetFiles(dir, pattern))
                {
                    var info = new FileInfo(path);
                    if (info.LastWriteTimeUtc < cutoff) { expired?.Add((info, kind)); continue; }
                    if (info.Length == 0 || info.Length > maxBytes) continue;
                    into.Add((info, kind));
                }
            }
            catch { /* unreadable folder contributes nothing */ }
        }
    }
}
