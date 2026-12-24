using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Enumeration;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;

namespace CosmicShore.Content
{
    /// <summary>
    /// What every start needs from the project's ~14,600 <c>.meta</c> files (the guid, and a script's execution order),
    /// kept between starts. Reading them one by one was 20,500 of the 25,000 files a boot opens; after a git checkout
    /// or a build Windows reads and virus-checks each again, and Shombith's engine took 117 s to reach its first scene
    /// (2026-12-22). The folder listing already carries each file's size and time, so only a meta that changed since
    /// the last start is opened. The index is a help, never a source of truth: missing, damaged or from another
    /// version, the metas are read as before.
    /// </summary>
    static class MetaIndex
    {
        const string Header = "amoebius-meta-index 1";

        /// <summary>One meta file: the asset it belongs to, its guid, and the script execution order it sets (0 = none).</summary>
        public readonly record struct Entry(string Asset, string Guid, int Order);

        readonly record struct Listed(string Path, long Time, long Size);
        readonly record struct Known(long Time, long Size, string Guid, int Order);

        /// <summary>Where the indexes are kept: one file per project folder. Null keeps none.</summary>
        public static string Folder = Path.Combine(Path.GetTempPath(), "amoebius-index");

        /// <summary>How many metas the last read had to open (tests).</summary>
        public static int Opened { get; private set; }

        /// <summary>Every meta under <paramref name="roots"/> that names a guid, in the folders' own order.</summary>
        public static List<Entry> Read(string projectRoot, IReadOnlyList<string> roots)
        {
            var listed = new List<Listed>();
            foreach (var root in roots) listed.AddRange(List(root));
            var file = FileFor(projectRoot);
            var known = Load(file);

            var found = new Known[listed.Count];
            var changed = new List<int>();
            for (int i = 0; i < listed.Count; i++)
                if (known.TryGetValue(listed[i].Path, out var k) && k.Time == listed[i].Time && k.Size == listed[i].Size) found[i] = k;
                else changed.Add(i);
            Parallel.ForEach(changed, i => found[i] = Parse(listed[i]));
            Opened = changed.Count;
            if (changed.Count > 0 || known.Count != listed.Count) Save(file, listed, found);

            var entries = new List<Entry>(listed.Count);
            for (int i = 0; i < listed.Count; i++)
                if (found[i].Guid.Length > 0) entries.Add(new Entry(listed[i].Path.Substring(0, listed[i].Path.Length - 5), found[i].Guid, found[i].Order));
            return entries;
        }

        /// <summary>The metas under a folder with their time and size, from the listing itself (no file is opened).</summary>
        static IEnumerable<Listed> List(string root) =>
            new FileSystemEnumerable<Listed>(root,
                (ref FileSystemEntry e) => new Listed(e.ToFullPath(), e.LastWriteTimeUtc.UtcTicks, e.Length),
                // as EnumerateFiles(root, "*.meta", AllDirectories): hidden files too, and an unreadable folder throws
                new EnumerationOptions { RecurseSubdirectories = true, AttributesToSkip = 0, IgnoreInaccessible = false })
            {
                ShouldIncludePredicate = (ref FileSystemEntry e) => !e.IsDirectory && e.FileName.EndsWith(".meta", StringComparison.OrdinalIgnoreCase),
            };

        static Known Parse(Listed meta)
        {
            string guid = "";
            int order = 0;
            bool script = meta.Path.EndsWith(".cs.meta", StringComparison.OrdinalIgnoreCase);
            using var reader = new StreamReader(meta.Path);
            for (int n = 0; reader.ReadLine() is { } line; n++)
            {
                if (n < 4 && guid.Length == 0 && line.StartsWith("guid: ", StringComparison.Ordinal)) guid = line.Substring(6).Trim();
                if (!script && (guid.Length > 0 || n >= 3)) break;
                var t = line.AsSpan().TrimStart();
                if (!t.StartsWith("executionOrder:", StringComparison.Ordinal)) continue;
                int.TryParse(t.Slice("executionOrder:".Length).Trim(), NumberStyles.Integer, CultureInfo.InvariantCulture, out order);
                break;
            }
            return new Known(meta.Time, meta.Size, guid, order);
        }

        internal static string FileFor(string projectRoot) => Folder == null ? null
            : Path.Combine(Folder, Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(projectRoot))).Substring(0, 16) + ".tsv");

        static Dictionary<string, Known> Load(string file)
        {
            var known = new Dictionary<string, Known>(StringComparer.Ordinal);
            if (file == null || !File.Exists(file)) return known;
            try
            {
                using var reader = new StreamReader(file);
                if (reader.ReadLine() != Header) return known;
                while (reader.ReadLine() is { } line)
                {
                    var p = line.Split('\t');
                    if (p.Length != 5) return new Dictionary<string, Known>(StringComparer.Ordinal); // cut short: read them all
                    known[p[4]] = new Known(long.Parse(p[0], CultureInfo.InvariantCulture), long.Parse(p[1], CultureInfo.InvariantCulture),
                        p[2], int.Parse(p[3], CultureInfo.InvariantCulture));
                }
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException or FormatException or OverflowException) { known.Clear(); }
            return known;
        }

        static void Save(string file, List<Listed> listed, Known[] found)
        {
            if (file == null) return;
            // two engines may start at once: each writes its own file, and the last whole one stays
            var next = $"{file}.{Environment.ProcessId}.next";
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(file)!);
                using (var w = new StreamWriter(next))
                {
                    w.WriteLine(Header);
                    for (int i = 0; i < listed.Count; i++)
                        if (listed[i].Path.AsSpan().IndexOfAny('\t', '\n', '\r') < 0)
                            w.WriteLine(string.Create(CultureInfo.InvariantCulture, $"{listed[i].Time}\t{listed[i].Size}\t{found[i].Guid}\t{found[i].Order}\t{listed[i].Path}"));
                }
                File.Move(next, file, overwrite: true);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                try { File.Delete(next); } catch (Exception d) when (d is IOException or UnauthorizedAccessException) { }
            }
        }
    }
}
