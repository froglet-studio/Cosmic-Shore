using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Compilation;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Measures what an edit COSTS: how long the editor spends compiling, and how long the domain
    /// reload after it takes. This is the number the assembly split is being paid for, so it needs
    /// to be measured the same way before and after (Docs/ASSEMBLY_SPLIT.md § Measuring).
    ///
    /// <para><b>Why a tool rather than a stopwatch.</b> The interesting quantity is the wall clock
    /// from "script saved" to "editor usable again", and a chunk of that — the domain reload — is
    /// exactly the window in which a normal script's state is destroyed. So the start is recorded
    /// in <see cref="SessionState"/> (which survives a reload, unlike a static field) and the end
    /// is read on the far side in <see cref="AssemblyReloadEvents.afterAssemblyReload"/>.</para>
    ///
    /// <para><b>What is recorded.</b> One line per compile-and-reload cycle, appended to
    /// <c>Logs/CompileTiming/compile-timing.csv</c>: timestamp, compile seconds, reload seconds,
    /// total, the number of assemblies Unity rebuilt, their names, and usable seconds. The assembly count is the
    /// half that the split moves — a one-line edit inside Assembly-CSharp rebuilds Assembly-CSharp
    /// no matter how the project is arranged, but an edit in an extracted leaf assembly should
    /// rebuild only that leaf and its dependents.</para>
    ///
    /// <para><b>Total is not the whole wait.</b> <c>total_seconds</c> ends at
    /// <see cref="AssemblyReloadEvents.afterAssemblyReload"/>, but the editor is not usable yet at
    /// that point: every <c>EditorApplication.delayCall</c> queued by an <c>[InitializeOnLoad]</c>
    /// class and the first repaint of every open window still run after it, on the main thread
    /// (found 2026-12-28: the wait a person feels was longer than the number this tool printed).
    /// <c>usable_seconds</c> runs from the same start to the <see cref="SettleUpdates"/>-th editor
    /// update after the reload, so that work is inside the measurement; usable minus total is what
    /// the project's own post-reload callbacks cost.</para>
    ///
    /// <para><b>READER tool</b> per Docs/TOOLING.md: writes only machine-local files under
    /// <c>Logs/CompileTiming/</c> (gitignored), never assets — no change ledger, no ship panel.
    /// Off by default; enable it from FrogletTools ▸ Diagnostics ▸ Compile Timing (a tab of
    /// <see cref="DiagnosticsWindow"/>), take the measurements, and switch it back off.</para>
    /// </summary>
    [InitializeOnLoad]
    public static class CompileTimingMonitor
    {
        const string EnabledKey = "CosmicShore.CompileTiming.Enabled";
        const string CompileStartKey = "CosmicShore.CompileTiming.CompileStartUtc";
        const string CompileEndKey = "CosmicShore.CompileTiming.CompileEndUtc";
        const string ReloadStartKey = "CosmicShore.CompileTiming.ReloadStartUtc";
        const string AssembliesKey = "CosmicShore.CompileTiming.Assemblies";

        const string LogDirectory = "Logs/CompileTiming";
        const string LogFileName = "compile-timing.csv";
        // usable_seconds is LAST so the columns older rows and readers know keep their positions.
        const string CsvHeader =
            "utc,compile_seconds,reload_seconds,total_seconds,assemblies_rebuilt,assembly_names,usable_seconds";

        /// <summary>Zero-based CSV column of <c>total_seconds</c>.</summary>
        public const int TotalColumn = 3;

        /// <summary>Zero-based CSV column of <c>usable_seconds</c>; empty when the cycle did not settle.</summary>
        public const int UsableColumn = 6;

        // Editor updates to wait after a reload before calling the editor usable. A delayCall queued
        // during load runs on the first update and may queue another for the second, and each update
        // is followed by a repaint of the open windows; the third update starts after all of that.
        const int SettleUpdates = 3;

        // The cycle whose row is waiting for the editor to settle. Plain statics: they are set after
        // the reload and read a few updates later, with no reload in between unless another compile
        // starts first, and OnBeforeAssemblyReload writes the row out in that case.
        static bool _pending;
        static DateTime _pendingReloadEndUtc;
        static DateTime _pendingCompileStartUtc;
        static double _pendingCompileSeconds;
        static double _pendingReloadSeconds;
        static double _pendingTotalSeconds;
        static string[] _pendingAssemblies;
        static int _updatesUntilUsable;

        /// <summary>
        /// Whether cycles are being recorded. Persisted per machine in <see cref="EditorPrefs"/>,
        /// so it survives a restart and never travels in the repo.
        /// </summary>
        public static bool Enabled
        {
            get => EditorPrefs.GetBool(EnabledKey, false);
            set => EditorPrefs.SetBool(EnabledKey, value);
        }

        /// <summary>Absolute path of the CSV this session appends to.</summary>
        public static string LogPath =>
            Path.Combine(ProjectRoot, LogDirectory, LogFileName).Replace('\\', '/');

        static string ProjectRoot => Directory.GetParent(Application.dataPath)!.FullName;

        static CompileTimingMonitor()
        {
            CompilationPipeline.compilationStarted += OnCompilationStarted;
            CompilationPipeline.assemblyCompilationFinished += OnAssemblyCompilationFinished;
            CompilationPipeline.compilationFinished += OnCompilationFinished;
            AssemblyReloadEvents.beforeAssemblyReload += OnBeforeAssemblyReload;
            AssemblyReloadEvents.afterAssemblyReload += OnAfterAssemblyReload;
            EditorApplication.quitting += OnQuitting;
        }

        // Closing the editor before the cycle settled must not lose the cycle.
        static void OnQuitting()
        {
            if (_pending) FlushPending(null);
        }

        static void OnCompilationStarted(object _)
        {
            if (!Enabled) return;

            SessionState.SetString(CompileStartKey, NowStamp());
            SessionState.EraseString(CompileEndKey);
            SessionState.EraseString(ReloadStartKey);
            SessionState.SetString(AssembliesKey, string.Empty);
        }

        // One callback per assembly Unity actually rebuilt. Assemblies it skipped never fire, so
        // this list IS the rebuild set — the quantity the split is trying to shrink.
        static void OnAssemblyCompilationFinished(string assemblyPath, CompilerMessage[] _)
        {
            if (!Enabled) return;

            var name = Path.GetFileNameWithoutExtension(assemblyPath);
            var seen = SessionState.GetString(AssembliesKey, string.Empty);
            var names = seen.Length == 0
                ? new List<string>()
                : seen.Split('|').ToList();

            if (names.Contains(name)) return;

            names.Add(name);
            SessionState.SetString(AssembliesKey, string.Join("|", names));
        }

        static void OnCompilationFinished(object _)
        {
            if (!Enabled) return;

            SessionState.SetString(CompileEndKey, NowStamp());
        }

        static void OnBeforeAssemblyReload()
        {
            // The next reload is here before the last cycle settled: write its row without a usable
            // time, or the statics holding it are wiped and the cycle is lost.
            if (_pending) FlushPending(null);

            if (!Enabled) return;

            SessionState.SetString(ReloadStartKey, NowStamp());
        }

        // The far side of the domain reload: every static field in the project was just wiped,
        // which is why each timestamp above went through SessionState rather than a field here.
        static void OnAfterAssemblyReload()
        {
            if (!Enabled) return;

            var compileStart = ReadStamp(CompileStartKey);
            var compileEnd = ReadStamp(CompileEndKey);
            var reloadStart = ReadStamp(ReloadStartKey);

            // A reload with no compile in front of it (entering play mode, a manual reload) is not
            // a measurement of an edit and is dropped rather than logged as a zero-compile cycle.
            if (compileStart == null || compileEnd == null || reloadStart == null)
            {
                ClearCycle();
                return;
            }

            var assemblies = SessionState.GetString(AssembliesKey, string.Empty)
                .Split('|')
                .Where(n => !string.IsNullOrEmpty(n))
                .ToArray();

            var now = DateTime.UtcNow;

            _pendingReloadEndUtc = now;
            _pendingCompileStartUtc = compileStart.Value;
            _pendingCompileSeconds = (compileEnd.Value - compileStart.Value).TotalSeconds;
            _pendingReloadSeconds = (now - reloadStart.Value).TotalSeconds;
            _pendingTotalSeconds = (now - compileStart.Value).TotalSeconds;
            _pendingAssemblies = assemblies;
            _updatesUntilUsable = SettleUpdates;
            _pending = true;

            ClearCycle();
            EditorApplication.update += WaitUntilUsable;
        }

        static void WaitUntilUsable()
        {
            if (--_updatesUntilUsable > 0) return;

            FlushPending((DateTime.UtcNow - _pendingCompileStartUtc).TotalSeconds);

            // The row was written after the open window's first repaint since the reload, and the
            // tab reads the CSV only when it draws: without this it shows one cycle too few until
            // the mouse moves over it. The usable time is already taken, so this is not in it.
            foreach (var window in Resources.FindObjectsOfTypeAll<DiagnosticsWindow>())
                window.Repaint();
        }

        // usableSeconds is null when the editor never settled (a reload or a quit came first).
        static void FlushPending(double? usableSeconds)
        {
            EditorApplication.update -= WaitUntilUsable;
            _pending = false;

            var assemblies = _pendingAssemblies ?? Array.Empty<string>();
            Append(
                _pendingReloadEndUtc, _pendingCompileSeconds, _pendingReloadSeconds, _pendingTotalSeconds,
                assemblies, usableSeconds);

            var usable = usableSeconds.HasValue
                ? $"usable after {usableSeconds.Value.ToString("F2", CultureInfo.InvariantCulture)}s"
                : "no usable time (the editor reloaded or closed before it settled)";

            Debug.Log(
                $"[CompileTiming] compile {_pendingCompileSeconds:F2}s + reload {_pendingReloadSeconds:F2}s = " +
                $"{_pendingTotalSeconds:F2}s, {usable}, " +
                $"{assemblies.Length} assembl{(assemblies.Length == 1 ? "y" : "ies")} rebuilt " +
                $"({string.Join(", ", assemblies)})");
        }

        static void Append(
            DateTime utc, double compileSeconds, double reloadSeconds, double totalSeconds,
            IReadOnlyList<string> assemblies, double? usableSeconds)
        {
            try
            {
                var directory = Path.Combine(ProjectRoot, LogDirectory);
                Directory.CreateDirectory(directory);

                var path = Path.Combine(directory, LogFileName);
                SetAsideOlderFormat(path);

                var builder = new StringBuilder();

                if (!File.Exists(path))
                    builder.AppendLine(CsvHeader);

                builder.Append(utc.ToString("O", CultureInfo.InvariantCulture)).Append(',')
                    .Append(compileSeconds.ToString("F3", CultureInfo.InvariantCulture)).Append(',')
                    .Append(reloadSeconds.ToString("F3", CultureInfo.InvariantCulture)).Append(',')
                    .Append(totalSeconds.ToString("F3", CultureInfo.InvariantCulture)).Append(',')
                    .Append(assemblies.Count.ToString(CultureInfo.InvariantCulture)).Append(',')
                    .Append(string.Join(" ", assemblies)).Append(',')
                    .Append(usableSeconds.HasValue
                        ? usableSeconds.Value.ToString("F3", CultureInfo.InvariantCulture)
                        : string.Empty)
                    .AppendLine();

                File.AppendAllText(path, builder.ToString());
            }
            catch (IOException e)
            {
                Debug.LogWarning($"[CompileTiming] could not append to {LogPath}: {e.Message}");
            }
            catch (UnauthorizedAccessException e)
            {
                Debug.LogWarning($"[CompileTiming] could not append to {LogPath}: {e.Message}");
            }
        }

        // A CSV written before a column was added has a shorter header than the rows that would now
        // follow it. Keep those measurements beside the new file instead of mixing the two shapes.
        // The name carries the time so setting a file aside never replaces one set aside earlier
        // (Logs/ is shared by every branch of a checkout, and a branch without this column still
        // writes the short header).
        static void SetAsideOlderFormat(string path)
        {
            if (!File.Exists(path)) return;

            string header;
            using (var reader = new StreamReader(path))
                header = reader.ReadLine();

            if (header == CsvHeader) return;

            var previous = Path.Combine(
                Path.GetDirectoryName(path)!,
                Path.GetFileNameWithoutExtension(path) + ".previous-" +
                DateTime.UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'", CultureInfo.InvariantCulture) + ".csv");
            File.Move(path, previous);
        }

        static void ClearCycle()
        {
            SessionState.EraseString(CompileStartKey);
            SessionState.EraseString(CompileEndKey);
            SessionState.EraseString(ReloadStartKey);
            SessionState.EraseString(AssembliesKey);
        }

        static string NowStamp() => DateTime.UtcNow.ToString("O", CultureInfo.InvariantCulture);

        static DateTime? ReadStamp(string key)
        {
            var raw = SessionState.GetString(key, string.Empty);
            if (string.IsNullOrEmpty(raw)) return null;

            return DateTime.TryParse(
                raw, CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind, out var parsed)
                ? parsed
                : (DateTime?)null;
        }
    }
}
