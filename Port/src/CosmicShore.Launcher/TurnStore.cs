using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The new Amoebius window's turns: every Claude request that changed the workspace is one turn, and any turn can
    /// be undone and redone. A turn holds two snapshots of the working tree (before and after), each a git commit made
    /// with a throwaway index, so the person's own index, branch and stash are never touched; refs under
    /// <c>refs/amoebius/turns/</c> keep them from being collected. Going to a turn rewrites only the files that differ.
    /// </summary>
    public sealed class TurnStore
    {
        public sealed record Turn(int N, string Title, string Prompt, string Before, string After, DateTime At);

        readonly string _git, _dir;
        public List<Turn> Turns { get; } = new();

        /// <summary>How many turns are applied: <see cref="Turns"/>.Count when at the newest, 0 before the first.</summary>
        public int Head { get; private set; }

        public string? LastError { get; private set; }

        public TurnStore(string git, string dir) { _git = git; _dir = dir; }

        /// <summary>The working tree as it is now (tracked and untracked, ignored files left out), as a commit id; null when git fails.</summary>
        public string? Snapshot(string message = "amoebius turn snapshot")
        {
            string? index = Git("rev-parse", "--git-path", "index")?.Trim();
            if (index == null) return null;
            if (!Path.IsPathRooted(index)) index = Path.Combine(_dir, index);
            string tmp = Path.Combine(Path.GetTempPath(), $"amoebius-turn-{Environment.ProcessId}-{Guid.NewGuid():N}.index");
            try
            {
                // A copy of the real index keeps its stat cache, so only files that changed are hashed again.
                if (File.Exists(index)) File.Copy(index, tmp, overwrite: true);
                var env = new Dictionary<string, string> { ["GIT_INDEX_FILE"] = tmp };
                if (Git(env, "add", "-A", "--", ".") == null) return null;
                string? tree = Git(env, "write-tree")?.Trim();
                if (string.IsNullOrEmpty(tree)) return null;
                string? head = Git("rev-parse", "-q", "--verify", "HEAD")?.Trim();
                var args = new List<string> { "commit-tree", tree, "-m", message };
                if (!string.IsNullOrEmpty(head)) { args.Add("-p"); args.Add(head); }
                string? commit = Git(null, args.ToArray())?.Trim();
                if (string.IsNullOrEmpty(commit)) return null;
                Git("update-ref", $"refs/amoebius/turns/{DateTime.UtcNow:yyyyMMddHHmmssfff}-{commit[..8]}", commit);
                return commit;
            }
            finally { try { File.Delete(tmp); } catch (IOException) { } }
        }

        /// <summary>Records a finished request as a turn, dropping any undone turns after the head (a new branch of history).</summary>
        public Turn? Add(string title, string prompt, string before, string after)
        {
            if (before == after || Git("diff", "--quiet", before, after) != null) return null;   // nothing changed: not a turn
            if (Head < Turns.Count) Turns.RemoveRange(Head, Turns.Count - Head);
            var t = new Turn(Turns.Count + 1, title, prompt, before, after, DateTime.Now);
            Turns.Add(t);
            Head = Turns.Count;
            return t;
        }

        /// <summary>Puts the working tree where it was after turn <paramref name="head"/> (0 = before the first). True when done.</summary>
        public bool GoTo(int head)
        {
            if (head < 0 || head > Turns.Count || Turns.Count == 0) return false;
            string target = head == 0 ? Turns[0].Before : Turns[head - 1].After;
            if (!Restore(target)) return false;
            Head = head;
            return true;
        }

        /// <summary>Files that differ between the tree now and <paramref name="target"/> are rewritten from it, or removed.</summary>
        public bool Restore(string target)
        {
            string? now = Snapshot("amoebius turn snapshot (before going to a turn)");
            if (now == null) return false;
            string? diff = Git("diff", "--name-status", "--no-renames", "-z", now, target);
            if (diff == null) return false;
            var write = new List<string>();
            var remove = new List<string>();
            var parts = diff.Split('\0', StringSplitOptions.RemoveEmptyEntries);
            for (int i = 0; i + 1 < parts.Length; i += 2)
            {
                if (parts[i].StartsWith('D')) remove.Add(parts[i + 1]);
                else write.Add(parts[i + 1]);
            }
            foreach (var chunk in write.Chunk(100))
                if (Git(null, new[] { "restore", "--source=" + target, "--worktree", "--" }.Concat(chunk).ToArray()) == null) return false;
            foreach (var rel in remove)
            {
                var full = Path.GetFullPath(Path.Combine(_dir, rel));
                if (!full.StartsWith(Path.GetFullPath(_dir), StringComparison.Ordinal)) continue;
                try { if (File.Exists(full)) File.Delete(full); } catch (IOException e) { LastError = e.Message; return false; }
            }
            return true;
        }

        /// <summary>The files a turn changed (for the turn's line and Ship's message).</summary>
        public IReadOnlyList<string> Files(Turn t) =>
            (Git("diff", "--name-only", "--no-renames", t.Before, t.After) ?? "").Split('\n', StringSplitOptions.RemoveEmptyEntries);

        string? Git(params string[] args) => Git(null, args);

        string? Git(Dictionary<string, string>? env, params string[] args)
        {
            var psi = new ProcessStartInfo(_git)
            {
                WorkingDirectory = _dir,
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
                StandardOutputEncoding = Encoding.UTF8,
            };
            foreach (var a in args) psi.ArgumentList.Add(a);
            if (env != null) foreach (var kv in env) psi.Environment[kv.Key] = kv.Value;
            psi.Environment["GIT_TERMINAL_PROMPT"] = "0";
            try
            {
                using var p = Process.Start(psi)!;
                var err = p.StandardError.ReadToEndAsync();
                string output = p.StandardOutput.ReadToEnd();
                p.WaitForExit();
                if (p.ExitCode != 0) { LastError = err.Result.Trim(); return null; }
                return output;
            }
            catch (Exception e) { LastError = e.Message; return null; }
        }
    }
}
