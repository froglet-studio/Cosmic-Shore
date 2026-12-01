using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using CosmicShore.Data;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>
    /// Reads bleeding-edge for the tester's What's New window: fetches it, logs it and parses it on a worker thread
    /// so the editor never waits on the network, then hands the result to every listener on the main thread.
    /// One read is shared by Source Control's What's New tab and the start-up greeting. Each read also works out
    /// which changes the checkout already has (<see cref="TesterWhatsNewFeed.MarkCopy"/>), so Source Control asks
    /// for a local re-read whenever a pull, a merge or a branch switch moves HEAD.
    /// </summary>
    public static class TesterWhatsNewSource
    {
        /// <summary>How far back the feed reads.</summary>
        public const int Days = 14;
        const int FetchTimeoutMs = 60_000;

        static Task<Result> _running;
        /// <summary>A read asked for while one ran: null for none, else whether it fetches.</summary>
        static bool? _again;

        /// <summary>The last finished read, or null before the first one.</summary>
        public static Result Latest { get; private set; }

        public static bool Busy => _running != null;

        /// <summary>Raised on the main thread when a read finishes.</summary>
        public static event Action Changed;

        public sealed class Result
        {
            public List<TesterChange> Changes = new();
            public DateTime ReadAt;
            /// <summary>Empty when the fetch worked; otherwise why the feed shows the last fetched copy.</summary>
            public string FetchProblem = "";
            /// <summary>Set when nothing could be read at all.</summary>
            public string Error = "";
            /// <summary>https://github.com/owner/repo, for opening a pull request; empty if the remote is not GitHub.</summary>
            public string RepoUrl = "";
        }

        /// <summary>Starts a read unless one is running. <paramref name="fetch"/> false reads the local copy only.</summary>
        public static void Refresh(bool fetch = true)
        {
            if (_running != null)
            {
                // HEAD may have moved since the running read began; read again when it ends.
                _again = (_again ?? false) || fetch;
                return;
            }
            if (!FrogletGit.IsAvailable)
            {
                Latest = new Result { ReadAt = DateTime.Now, Error = "git was not found on this computer, so the feed cannot be read." };
                Changed?.Invoke();
                return;
            }

            // Everything that touches Unity is read here, on the main thread; the worker only runs git and parses.
            string root = FrogletGit.RepoRoot;
            var names = Names();
            var people = People(root);
            _running = Task.Run(() => Read(root, fetch, names, people));
            EditorApplication.update += Poll;
        }

        static void Poll()
        {
            if (_running == null) { EditorApplication.update -= Poll; return; }
            if (!_running.IsCompleted) return;
            EditorApplication.update -= Poll;
            Latest = _running.IsFaulted
                ? new Result { ReadAt = DateTime.Now, Error = _running.Exception?.GetBaseException().Message ?? "The read failed." }
                : _running.Result;
            _running = null;
            Changed?.Invoke();
            if (_again is { } fetch)
            {
                _again = null;
                Refresh(fetch);
            }
        }

        static Result Read(string root, bool fetch, IReadOnlyCollection<string> names,
                           IReadOnlyDictionary<string, string> people)
        {
            var r = new Result { ReadAt = DateTime.Now };
            if (fetch)
            {
                var f = FrogletGit.RunInWithEnv(root, null, FetchTimeoutMs, "fetch", "--quiet", "origin", "bleeding-edge");
                if (!f.Ok) r.FetchProblem = "Could not fetch bleeding-edge, so this is the copy last fetched. " + FirstLine(f.Text);
            }

            var log = FrogletGit.RunInWithEnv(root, null, 30_000, TesterWhatsNewFeed.LogArguments(Days));
            if (!log.Ok) { r.Error = "git log failed: " + FirstLine(log.Text); return r; }
            r.Changes = TesterWhatsNewFeed.Parse(log.StdOut, names, people);

            // Which of them the checkout has. A failure (no HEAD yet) leaves every card without the label.
            var missing = FrogletGit.RunInWithEnv(root, null, 30_000, TesterWhatsNewFeed.MissingArguments);
            if (missing.Ok) TesterWhatsNewFeed.MarkCopy(r.Changes, missing.StdOut);

            var remote = FrogletGit.RunInWithEnv(root, null, 10_000, "remote", "get-url", "origin");
            if (remote.Ok) r.RepoUrl = GitHubUrl(remote.StdOut.Trim());
            return r;
        }

        static string FirstLine(string text)
        {
            var t = (text ?? "").Trim();
            int n = t.IndexOf('\n');
            return n < 0 ? t : t.Substring(0, n);
        }

        /// <summary>git@github.com:owner/repo.git or https://github.com/owner/repo(.git) to https://github.com/owner/repo.</summary>
        public static string GitHubUrl(string remote)
        {
            if (string.IsNullOrEmpty(remote)) return "";
            var r = remote.Trim();
            if (r.EndsWith(".git", StringComparison.Ordinal)) r = r.Substring(0, r.Length - 4);
            if (r.StartsWith("git@github.com:", StringComparison.Ordinal)) return "https://github.com/" + r.Substring(15);
            int at = r.IndexOf("github.com/", StringComparison.Ordinal);
            return at < 0 ? "" : "https://" + r.Substring(at);
        }

        static readonly HashSet<string> NotPlaces = new(StringComparer.Ordinal) { "Any", "Random", "None" };

        /// <summary>Vessel and game names, as their enums spell them, to look for in changed paths.</summary>
        static List<string> Names()
            => Enum.GetNames(typeof(VesselClassType)).Concat(Enum.GetNames(typeof(GameModes)))
                   .Where(n => !NotPlaces.Contains(n)).Distinct().ToList();

        [Serializable] class TeamFile { public TeamPerson[] people; }
        [Serializable] class TeamPerson { public string name; public string[] names; }

        /// <summary>Every git name in Docs/TEAM.json to the person's name ("FenrysUnchained" to "Caleb").</summary>
        static Dictionary<string, string> People(string root)
        {
            var map = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            var path = Path.Combine(root, "Docs", "TEAM.json");
            if (!File.Exists(path)) return map;
            try
            {
                var team = JsonUtility.FromJson<TeamFile>(File.ReadAllText(path));
                if (team?.people == null) return map;
                foreach (var p in team.people)
                {
                    if (string.IsNullOrEmpty(p?.name)) continue;
                    map[p.name] = p.name;
                    if (p.names != null)
                        foreach (var n in p.names)
                            if (!string.IsNullOrEmpty(n)) map[n] = p.name;
                }
            }
            catch (ArgumentException e)
            {
                Debug.LogWarning("[What's New] Docs/TEAM.json could not be read, so git names are shown as they are: " + e.Message);
            }
            return map;
        }
    }
}
