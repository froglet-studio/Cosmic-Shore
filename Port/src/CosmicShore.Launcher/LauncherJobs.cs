using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The launcher's one-thing-at-a-time job runner: sync a branch, build the player, start the
    /// game, build a phone package. The UI reads <see cref="Stage"/>/<see cref="Progress"/> each
    /// frame and can cancel. Everything here runs off the UI thread.
    /// </summary>
    public sealed partial class LauncherJobs
    {
        readonly LauncherSettings _s;
        readonly Toolchain _tools;
        readonly Workspace _ws;
        public readonly LogBuffer Log = new();

        CancellationTokenSource? _cts;
        Process? _game;

        public LauncherJobs(LauncherSettings s, Toolchain tools, Workspace ws) { _s = s; _tools = tools; _ws = ws; }

        public bool Busy { get; private set; }
        public string JobName { get; private set; } = "";
        public string Stage { get; private set; } = "Ready";
        /// <summary>0..1, or negative when the current step has no measurable progress.</summary>
        public float Progress { get; private set; } = -1;
        public bool? LastOk { get; private set; }
        public string? LastArtifact { get; private set; }
        /// <summary>
        /// The game started from PLAY is still open. Read every frame by the UI thread, so it must never
        /// throw: <see cref="Process.HasExited"/> does on a process that is not (or not yet) started.
        /// </summary>
        public bool GameRunning => ProcessRunner.IsRunning(_game);
        public CommitInfo? Commit { get; private set; }
        public List<string> Branches { get; private set; } = new();
        public bool BranchesLoading { get; private set; }
        public List<string> Scenes { get; private set; } = new();

        public void RefreshLocalState()
        {
            Commit = _ws.Commit();
            Scenes = _ws.BuildScenes();
            HeadSha = _ws.HeadSha();
        }

        /// <summary>The workspace's commit, and the branch tip on GitHub when last checked (ls-remote).</summary>
        public string? HeadSha { get; private set; }
        public string? RemoteTip { get; private set; }
        public string? RemoteTipBranch { get; private set; }
        /// <summary>Counts successful syncs: the EDITOR rebuilds its tools when this moves.</summary>
        public int SyncCount { get; private set; }
        DateTime _remoteChecked;
        bool _remoteChecking;

        /// <summary>
        /// True when Amoebius's own copy is not at the tip of the branch it plays: the editor tools
        /// and the game would run older code than GitHub has.
        /// </summary>
        public bool Behind(string branch) =>
            RemoteTip != null && HeadSha != null && RemoteTipBranch == branch && !string.Equals(RemoteTip, HeadSha, StringComparison.OrdinalIgnoreCase);

        /// <summary>Reads the branch tip from GitHub at most once a minute (or at once when <paramref name="now"/>).</summary>
        public void CheckRemote(string branch, bool now = false)
        {
            if (_remoteChecking || Busy || !_ws.Exists || _tools.Git == null) return;
            if (!now && RemoteTipBranch == branch && (DateTime.Now - _remoteChecked).TotalSeconds < 60) return;
            _remoteChecking = true;
            _remoteChecked = DateTime.Now;
            Task.Run(async () =>
            {
                try
                {
                    HeadSha ??= _ws.HeadSha();
                    var tip = await _ws.RemoteTip(branch, CancellationToken.None);
                    RemoteTip = tip; RemoteTipBranch = branch;
                }
                catch { /* offline: no banner */ }
                finally { _remoteChecking = false; }
            });
        }

        public void Cancel() => _cts?.Cancel();

        public void StopGame()
        {
            try { if (GameRunning) _game!.Kill(entireProcessTree: true); } catch { /* exited meanwhile */ }
        }

        public void LoadBranches()
        {
            if (BranchesLoading || _tools.Git == null) return;
            BranchesLoading = true;
            Task.Run(async () =>
            {
                try { Branches = await _ws.ListBranches(Log, CancellationToken.None); }
                finally { BranchesLoading = false; }
            });
        }

        void Start(string name, Func<CancellationToken, Task<bool>> body)
        {
            if (Busy) return;
            Busy = true; JobName = name; LastOk = null; LastArtifact = null; Progress = -1; Stage = "Starting";
            _cts = new CancellationTokenSource();
            var ct = _cts.Token;
            Log.Add(LogKind.Info, $"---- {name} ----");
            Task.Run(async () =>
            {
                bool ok = false;
                try { ok = await body(ct); }
                catch (OperationCanceledException) { Log.Add(LogKind.Warn, "Cancelled."); }
                catch (Exception ex) { Log.Add(LogKind.Error, ex.Message); }
                finally
                {
                    LastOk = ok;
                    Stage = ok ? "Done" : "Stopped";
                    Progress = ok ? 1 : -1;
                    Busy = false;
                    try { RefreshLocalState(); } catch { /* best effort */ }
                }
            });
        }

        void Step(string stage, float progress = -1) { Stage = stage; Progress = progress; _report?.Say(stage, progress); }

        /// <summary>Where the warm start stands, for the host app that asked for it (null for every other job).</summary>
        WarmProgress? _report;

        // ---------------------------------------------------------------- jobs

        public void InstallDotnet() => Start("Install .NET SDK", async ct =>
        {
            Step("Installing .NET SDK");
            bool ok = await _tools.InstallDotnet(Log, ct);
            _tools.Detect(_s);
            return ok && _tools.Dotnet != null;
        });

        public void Update() => Start("Update workspace", async ct => await SyncStep(ct));

        /// <summary>Extra player arguments for the next PLAY only (STUDIOS' PLAY IN ENGINE: <c>--arcade MODE</c>); cleared when it launches.</summary>
        IReadOnlyList<string>? _oneShotArgs;

        /// <summary>Where each game PLAY started says what it is doing (branch, commit, scene, mode, vessel, party), one
        /// <c>PID.json</c> per running game, for a host app to read (the player's <c>HubPresence</c>; docs/LAUNCHER.md
        /// "Join links and the presence file").</summary>
        public static string PresenceDir => Path.Combine(LauncherSettings.DataDir, "presence");

        bool _oneShotSilent;

        /// <summary>
        /// PLAY with extra arguments and, when <paramref name="silent"/>, no audio at all: the new Amoebius window's engine is
        /// an input-output engine (words and input in, frames out) and carries no sound (Shombith, 2026-12-20).
        /// </summary>
        public void Play(IReadOnlyList<string> extraArgs, bool online = false, bool silent = false) { _oneShotArgs = extraArgs; _oneShotSilent = silent; Play(online); }

        /// <summary>
        /// A second engine from the build PLAY made (Reel's take B): silent, offline, its own profile so the two never
        /// share a save. Null when there is no build yet.
        /// </summary>
        public Process? StartEngine(IReadOnlyList<string> args, string profile)
        {
            if (!File.Exists(PlayerExe)) return null;
            var psi = PlayerStart(PlayerExe, args, audio: false, network: false, profile: profile);
            psi.Environment[LeftGames.HostVariable] = Environment.ProcessId.ToString(CultureInfo.InvariantCulture);
            var p = new Process { StartInfo = psi, EnableRaisingEvents = true };
            p.OutputDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, "[B] " + e.Data); };
            p.ErrorDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, "[B] " + e.Data); };
            p.Start();
            p.BeginOutputReadLine();
            p.BeginErrorReadLine();
            return p;
        }

        /// <summary>
        /// START (offline, the default) or START ONLINE (<paramref name="online"/>: signed in to UGS, parties and
        /// matches through UGS Lobby and Relay).
        /// </summary>
        public void Play(bool online = false) => Start("Start game", async ct =>
        {
            PlayingOnline = online;
            if (!await EnsureTools(ct)) return false;
            // Unsaved edits in the workspace are what the user wants to try: build them as they are.
            int pending = _ws.HasEngine ? _ws.PendingChanges() : 0;
            if (pending > 0)
                Log.Add(LogKind.Warn, $"Using the workspace as it is: it has {pending} unsaved change{(pending == 1 ? "" : "s")}, so {_s.Branch} was not pulled. " +
                                      "Commit them to a branch or discard them on the GIT page to get the latest again.");
            else if (_s.PullBeforePlay || !_ws.HasEngine)
                if (!await SyncStep(ct)) return false;
            Step("Audio library");
            bool silent = _oneShotSilent;
            _oneShotSilent = false;
            bool audio = !silent && _s.Audio && await _ws.FetchNatives(Log, ct);
            if (!await BuildPlayer(ct)) return false;
            return LaunchGame(audio);
        });

        /// <summary>
        /// EDITOR > MODELS' VIEW IN ENGINE: the player built as PLAY builds it, opened on one model
        /// (<c>--view-model</c>): drawn by the engine with the game's materials, turned with the mouse.
        /// No game scene loads, so it opens in seconds once the player is built.
        /// </summary>
        public void ViewModel(string projectRelative) => Start("View model", async ct =>
        {
            if (!await EnsureTools(ct)) return false;
            if (!File.Exists(Path.Combine(_ws.Dir, "Port", "src", "CosmicShore.Player", "ModelViewer.cs")))
            {
                Log.Add(LogKind.Error, $"{_s.Branch}'s engine has no model viewer yet: play a branch that has Port/src/CosmicShore.Player/ModelViewer.cs.");
                return false;
            }
            if (!await EnsurePlayerBuilt(ct, _s.ReleaseBuild ? "Release" : "Debug")) return false;
            Step("Opening the model viewer", 1);
            var psi = new ProcessStartInfo(PlayerExe)
            {
                WorkingDirectory = Path.Combine(_ws.Dir, "Port"),
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
            };
            foreach (var a in new[] { "--view-model", projectRelative, "--size", "1280x800" }) psi.ArgumentList.Add(a);
            foreach (var kv in _tools.DotnetEnv()) psi.Environment[kv.Key] = kv.Value;
            psi.Environment["COSMIC_SHORE_PROJECT"] = _ws.Dir;
            psi.Environment["COSMIC_SHORE_AUDIO"] = "off";
            psi.Environment["COSMIC_SHORE_NET"] = "off";
            if (_s.MobileRenderPath) psi.Environment["COSMIC_SHORE_GLES"] = "1";
            var viewer = new Process { StartInfo = psi, EnableRaisingEvents = true };
            viewer.OutputDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, e.Data); };
            viewer.ErrorDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, e.Data); };
            viewer.Start();
            viewer.BeginOutputReadLine();
            viewer.BeginErrorReadLine();
            Log.Add(LogKind.Success, "Model viewer open: drag to turn, wheel to zoom, right-drag to pan, F frame, R reset, Space spin, Tab the next prefab's materials.");
            return true;
        });

        /// <summary>The BUILD page's iOS button: an Xcode project, or on a Mac a signed .ipa.</summary>
        public void BuildIos() => BuildPhone(ios: true);

        public void BuildPhone(bool ios) => Start(ios ? "Build iOS" : "Build Android", async ct =>
        {
            if (!await EnsureTools(ct)) return false;
            // Unsaved edits in the workspace are what the user wants to try: build them as they are.
            int pending = _ws.HasEngine ? _ws.PendingChanges() : 0;
            if (pending > 0)
                Log.Add(LogKind.Warn, $"Using the workspace as it is: it has {pending} unsaved change{(pending == 1 ? "" : "s")}, so {_s.Branch} was not pulled. " +
                                      "Commit them to a branch or discard them on the GIT page to get the latest again.");
            else if (_s.PullBeforePlay || !_ws.HasEngine)
                if (!await SyncStep(ct)) return false;
            bool xcode = ios && _s.Ios == IosMode.Xcode;
            Step(xcode ? "Exporting the Xcode project" : ios ? "Building the iOS app" : "Building the Android app (first run installs the Android SDK)");
            var args = new List<string> { "run", "--project", _ws.BuildProject, "-c", "Release", "--", ios ? "ios" : "android" };
            if (xcode) args.Add("--xcode");
            if (!ios)
            {
                if (!string.IsNullOrWhiteSpace(_s.AndroidAbis)) { args.Add("--abi"); args.Add(_s.AndroidAbis.Trim()); }
                if (_s.AndroidBundle) args.Add("--aab");
                if (!string.IsNullOrWhiteSpace(_s.KeystorePath))
                {
                    args.Add("--keystore"); args.Add(_s.KeystorePath);
                    args.Add("--alias"); args.Add(_s.KeystoreAlias);
                }
            }
            if (_s.DebugBuild) args.Add("--debug");
            var r = await ProcessRunner.Run(_tools.Dotnet!, args, _ws.Dir, Log, ct, _tools.DotnetEnv(), PhoneProgress);
            if (r.ExitCode != 0) { Log.Add(LogKind.Error, (ios ? "iOS" : "Android") + " build failed - the messages above say why."); return false; }
            var outDir = Path.Combine(_ws.Dir, "Builds", ios ? "iOS" : "Android");
            var artifact = Directory.Exists(outDir)
                ? Directory.EnumerateFiles(outDir, ios ? "*.ipa" : "*.a?b", SearchOption.TopDirectoryOnly)
                    .Concat(xcode ? Directory.EnumerateDirectories(outDir, "*.xcodeproj") : Enumerable.Empty<string>())
                    .Concat(Directory.EnumerateFiles(outDir, "*.apk", SearchOption.TopDirectoryOnly))
                    .OrderByDescending(File.GetLastWriteTimeUtc).FirstOrDefault()
                : null;
            LastArtifact = artifact ?? outDir;
            Log.Add(LogKind.Success, artifact != null ? $"Built {artifact}" : $"Output in {outDir}");
            return true;
        });

        // ---------------------------------------------------------------- steps

        async Task<bool> EnsureTools(CancellationToken ct)
        {
            Step("Checking tools");
            _tools.Detect(_s);
            if (_tools.Git == null)
            {
                Log.Add(LogKind.Error, "git was not found. Install GitHub Desktop (https://desktop.github.com) or Git for Windows, then press Refresh in Options.");
                return false;
            }
            if (_tools.Dotnet == null)
            {
                Log.Add(LogKind.Info, $".NET {Toolchain.RequiredDotnetMajor} SDK not found - installing a private copy for the launcher.");
                Step("Installing .NET SDK");
                if (!await _tools.InstallDotnet(Log, ct)) return false;
                _tools.Detect(_s);
                if (_tools.Dotnet == null) { Log.Add(LogKind.Error, ".NET was installed but could not be started."); return false; }
            }
            if (!_tools.VcRuntime)
                Log.Add(LogKind.Warn, "Microsoft Visual C++ Redistributable not found - if the game fails to start, install it from https://aka.ms/vs/17/release/vc_redist.x64.exe");
            return true;
        }

        async Task<bool> SyncStep(CancellationToken ct)
        {
            if (_tools.Git == null) _tools.Detect(_s);
            if (_tools.Git == null) { Log.Add(LogKind.Error, "git was not found."); return false; }
            Step("Syncing " + _s.Branch, 0);
            bool ok = await _ws.Sync(_s.Branch, Log, (p, what) => Step(what, p), ct);
            RefreshLocalState();
            if (ok && Commit != null) Log.Add(LogKind.Success, $"{_s.Branch} @ {Commit.Sha} - {Commit.Subject}");
            if (ok) { SyncCount++; CheckRemote(_s.Branch, now: true); }
            return ok;
        }

        int _projectsBuilt;
        async Task<bool> BuildPlayer(CancellationToken ct, string? config = null)
        {
            _projectsBuilt = 0;
            Step("Compiling the engine and the game", 0);
            string cfg = config ?? (_s.ReleaseBuild ? "Release" : "Debug");
            string bin = PlayerBin(cfg);
            FilesInUse = null;
            foreach (var folder in PlayerFolders.Free(bin))
            {
                if (folder != PlayerFolders.First) Log.Add(LogKind.Info, $"A game is open from the last build and keeps its files: building into {folder} beside it.");
                var args = new List<string> { "build", _ws.PlayerProject, "-c", cfg, "-nologo", "-v:minimal", "-clp:NoSummary" };
                if (folder != PlayerFolders.First) args.Add("-p:AmoebiusPlayerFolder=" + folder);
                var r = await ProcessRunner.Run(_tools.Dotnet!, args,
                    _ws.Dir, Log, ct, _tools.DotnetEnv(), line =>
                    {
                        // "Project -> path.dll" once per project; the player has ~8 in its graph.
                        if (line.Contains(" -> ")) { _projectsBuilt++; Step("Compiling the engine and the game", Math.Min(0.95f, _projectsBuilt / 8f)); }
                    });
                if (r.ExitCode == 0)
                {
                    PlayerFolders.Use(bin, folder);
                    try { File.WriteAllText(BuildStamp(cfg), BuiltFrom() ?? ""); } catch (IOException) { }
                    return true;
                }
                if (!PlayerFolders.InUse(Path.Combine(bin, folder)))
                {
                    Log.Add(LogKind.Error, "Build failed - the compiler messages above say why.");
                    return false;
                }
                Log.Add(LogKind.Info, "A game was opened from that folder meanwhile: trying the next one.");
                _projectsBuilt = 0;
            }
            // every folder has a game open: only then does somebody have to close one
            FilesInUse = StillOpen(PlayerExeFor(cfg)) ?? "Other programs hold the files of every build of the game.";
            Log.Add(LogKind.Error, FilesInUse);
            return false;
        }

        /// <summary>After a build that found no folder to go to (<see cref="PlayerFolders"/>): a game that is still open, in
        /// words, or null when that was not the reason.</summary>
        public string? FilesInUse { get; private set; }

        static string? StillOpen(string exe)
        {
            if (!OperatingSystem.IsWindows()) return null;
            foreach (var p in Process.GetProcessesByName(Path.GetFileNameWithoutExtension(exe)))
                using (p)
                {
                    try
                    {
                        if (string.Equals(p.MainModule?.FileName, exe, StringComparison.OrdinalIgnoreCase))
                            return $"A game started at {p.StartTime:HH:mm} is still open ({Path.GetFileName(exe)}, process {p.Id}), so its files could not be replaced: close it, then update again.";
                    }
                    catch (Exception) { } // gone meanwhile, or not ours to read
                }
            return null;
        }

        string BuildStamp(string cfg) => Path.Combine(Path.GetDirectoryName(PlayerExeFor(cfg))!, ".amoebius-built-from");

        /// <summary>What the workspace holds right now: its commit, or null when it has unsaved changes (then nothing is "already built").</summary>
        string? BuiltFrom() => _ws.PendingChanges() == 0 ? _ws.HeadSha() : null;

        /// <summary>
        /// Builds the player unless this configuration was already built from the workspace's
        /// current commit with no unsaved changes since: VIEW IN ENGINE and the TIME page start in
        /// seconds on a second run. A workspace with edits always builds (dotnet build is
        /// incremental, so that stays quick too).
        /// </summary>
        async Task<bool> EnsurePlayerBuilt(CancellationToken ct, string config)
        {
            var from = BuiltFrom();
            if (from != null && File.Exists(PlayerExeFor(config)))
            {
                string stamp = "";
                try { stamp = File.ReadAllText(BuildStamp(config)).Trim(); } catch (IOException) { }
                if (stamp == from) { Log.Add(LogKind.Info, $"Player ({config}) already built from {from[..7]}: no build needed."); return true; }
            }
            return await BuildPlayer(ct, config);
        }

        void PhoneProgress(string line)
        {
            var m = Regex.Match(line, @"^\[(\d+)/(\d+)\]");
            if (m.Success) Progress = float.Parse(m.Groups[1].Value) / float.Parse(m.Groups[2].Value);
        }

        public string PlayerExe => PlayerExeFor(_s.ReleaseBuild ? "Release" : "Debug");

        string PlayerBin(string config) => Path.Combine(_ws.Dir, "Port", "src", "CosmicShore.Player", "bin", config);

        /// <summary>The newest build's player (<see cref="PlayerFolders"/>).</summary>
        public string PlayerExeFor(string config) =>
            Path.Combine(PlayerBin(config), PlayerFolders.Current(PlayerBin(config)),
                OperatingSystem.IsWindows() ? "CosmicShore.exe" : "CosmicShore");

        bool LaunchGame(bool audio)
        {
            Step("Starting the game", 1);
            if (!File.Exists(PlayerExe)) { Log.Add(LogKind.Error, "The build finished but the player was not found at " + PlayerExe); return false; }
            var psi = new ProcessStartInfo(PlayerExe)
            {
                WorkingDirectory = Path.Combine(_ws.Dir, "Port"),
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
            };
            foreach (var a in PlayerArgs()) psi.ArgumentList.Add(a);
            // the new window's own engine: hidden, so it must never outlive the window that shows it
            if (_oneShotArgs?.Contains("--link") == true) psi.Environment[LeftGames.HostVariable] = Environment.ProcessId.ToString(CultureInfo.InvariantCulture);
            _oneShotArgs = null;
            foreach (var kv in _tools.DotnetEnv()) psi.Environment[kv.Key] = kv.Value;
            psi.Environment["COSMIC_SHORE_PROJECT"] = _ws.Dir;
            if (!audio) psi.Environment["COSMIC_SHORE_AUDIO"] = "off";
            if (!PlayingOnline) psi.Environment["COSMIC_SHORE_NET"] = "off";
            OnlineEnvironment(psi);
            if (_s.MobileRenderPath) psi.Environment["COSMIC_SHORE_GLES"] = "1";
            if (!string.IsNullOrWhiteSpace(_s.Profile)) psi.Environment["COSMIC_SHORE_PROFILE"] = _s.Profile.Trim();
            // Every play session leaves a report (scenes, frame times, errors) the CLAUDE page can hand to Claude.
            LastSessionReport = Path.Combine(SessionsDir, $"session-{DateTime.Now:yyyyMMdd-HHmmss}.json");
            psi.Environment["COSMIC_SHORE_SESSION_REPORT"] = LastSessionReport;
            psi.Environment["COSMIC_SHORE_BRANCH"] = _s.Branch;
            var commit = ProcessRunner.Capture(_tools.Git ?? "git", "-C", _ws.Dir, "rev-parse", "--short", "HEAD");
            if (commit != null) psi.Environment["COSMIC_SHORE_COMMIT"] = commit;
            if (PlayingOnline) NetLogEnvironment(psi, "main");
            psi.Environment["COSMIC_SHORE_PRESENCE_DIR"] = PresenceDir;
            PruneSessions();

            // Published only once it has started: the UI reads GameRunning every frame, and on Windows
            // Start can take seconds (the virus scanner checks a freshly built exe). A field holding
            // an unstarted Process made HasExited throw on the UI thread, which closed Amoebius.
            var game = new Process { StartInfo = psi, EnableRaisingEvents = true };
            game.OutputDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, e.Data); };
            game.ErrorDataReceived += (_, e) => { if (e.Data != null) Log.Add(LogKind.Output, e.Data); };
            game.Exited += (_, _) => { Log.Add(LogKind.Info, $"Game closed (exit code {SafeExit(game)})."); GameExited?.Invoke(); };
            game.Start();
            _game = game;
            game.BeginOutputReadLine();
            game.BeginErrorReadLine();
            Log.Add(LogKind.Success, "Game running. Have fun.");
            return true;
        }

        /// <summary>How long a build stays good enough to start with no launcher window: after this the launcher
        /// opens as before, pulls the branch and builds, so a PC that only ever plays from links still gets updates.</summary>
        static readonly TimeSpan DirectFresh = TimeSpan.FromHours(24);

        /// <summary>
        /// Start the game at once, with no launcher window (an amoebius:// link from the Froglet Hub or Atlas: one
        /// circle's part of the game, opened as its own light instance). Only when nothing has to be done first:
        /// the workspace has no unsaved changes, the player was built from the commit it holds, and that build is
        /// under a day old. Returns false otherwise, and the caller opens the launcher, which pulls and builds as
        /// PLAY always has. Offline, like START. The session still leaves its report for the CLAUDE page.
        /// </summary>
        public bool TryPlayDirect(IReadOnlyList<string> extraArgs, bool online = false, string? commit = null)
        {
            try { return DirectReady() && BuiltFromCommit(commit) && LaunchDirect(extraArgs, online); }
            catch (Exception) { return false; } // anything unexpected: the launcher opens and says what is wrong
        }

        /// <summary>
        /// The warm engine a host app keeps (amoebius://warm, the Froglet Hub): starts it at once when the build is
        /// fresh, as <see cref="TryPlayDirect"/>; otherwise first pulls the branch and builds the player, with no
        /// window (Shombith, 2026-12-19: "amoebius instance should already be running in the background in bleeding
        /// edge branch"). A workspace with unsaved changes is built as it is, as PLAY does. Blocks until the player
        /// started or it could not; what happened is written to warm.log in the launcher's data folder.
        /// <paramref name="latest"/> (the warm link's <c>update=1</c>, the Froglet Atlas's "Update to latest"; Shombith,
        /// 2026-12-20: test Cosmic Shore at the bleeding edge with the Atlas doing the work) pulls and builds even when
        /// the build is fresh, so the engine runs the branch's newest commit.
        /// One build at a time: a Hub that was closed while its start still built, and opened again, asks twice; the
        /// second waits for the first and starts what it built. <paramref name="hostGone"/> says the host has closed: its
        /// engine is then not started (Shombith's PC, 2026-12-22: two engines booted at once, one for a Hub that had
        /// closed, and both took two minutes). <paramref name="hostPid"/> is its process: the engine ends with it.
        /// </summary>
        public bool BuildThenPlayDirect(IReadOnlyList<string> extraArgs, bool online = false, bool latest = false, string? profile = null, Func<bool>? hostGone = null, int hostPid = 0)
        {
            bool ok = false;
            try
            {
                _hostPid = hostPid;
                bool Launch()
                {
                    if (hostGone?.Invoke() != true) return LaunchDirect(extraArgs, online, profile);
                    Log.Add(LogKind.Warn, "The app that asked for this engine has closed, so it was not started.");
                    return false;
                }
                if (!latest && DirectReady()) return ok = Launch();
                _report = WarmProgress.FromEnvironment();
                using var turn = BuildTurn();
                if (hostGone?.Invoke() == true) return ok = Launch();
                if (!latest && DirectReady()) return ok = Launch(); // the build waited for was this one
                LeftGames.End(Log);
                if (!latest && EngineBuilt() && PlayerFolders.InUse(Path.GetDirectoryName(PlayerExe)!))
                {
                    // a film or another game is running this build: moving the branch under it would change its files, so
                    // the level opens on the build that is there, and a later start brings the newest
                    Log.Add(LogKind.Info, "Another game is running, so this one starts from the build that is already here.");
                    return ok = Launch();
                }
                Log.Add(LogKind.Info, latest
                    ? $"---- Warm engine: updating to the newest {_s.Branch} and building it ----"
                    : $"---- Warm engine: the build is not fresh, getting {_s.Branch} and building it ----");
                using var cts = new CancellationTokenSource(TimeSpan.FromMinutes(40));
                bool built = Task.Run(() => FreshBuild(cts.Token)).GetAwaiter().GetResult();
                if (!built && EngineBuilt())
                {
                    // a level must still open after an update that failed (Shombith, 2026-12-22: every one refused)
                    Log.Add(LogKind.Warn, "The newest version could not be built, so the last build starts instead.");
                    built = true;
                }
                return ok = built && Launch();
            }
            catch (Exception ex) { Log.Add(LogKind.Error, ex.Message); return false; }
            finally
            {
                Log.Add(ok ? LogKind.Success : LogKind.Error, ok ? "Warm engine started." : "The warm engine could not start.");
                try { Directory.CreateDirectory(LauncherSettings.DataDir); File.WriteAllText(Path.Combine(LauncherSettings.DataDir, "warm.log"), Log.AllText()); }
                catch (Exception) { } // the log is a help, never a reason to fail
            }
        }

        /// <summary>The host app's process, which the warm engine ends with (0 = none).</summary>
        int _hostPid;

        /// <summary>Waits until no other warm start is building this PC's workspace, and holds that turn until disposed.</summary>
        IDisposable BuildTurn()
        {
            var mutex = new Mutex(false, "amoebius-warm-build");
            try
            {
                if (!mutex.WaitOne(0))
                {
                    Step("Waiting for the build that is already running");
                    Log.Add(LogKind.Info, "Another start is building already: waiting for it.");
                    if (!mutex.WaitOne(TimeSpan.FromMinutes(40)))
                    {
                        mutex.Dispose();
                        throw new TimeoutException("Another start has been building for 40 minutes.");
                    }
                }
            }
            catch (AbandonedMutexException) { } // the other one ended in the middle: the turn is ours
            return new Turn(mutex);
        }

        /// <summary>Released on the thread that took it (BuildThenPlayDirect blocks on one thread throughout).</summary>
        sealed class Turn(Mutex mutex) : IDisposable
        {
            public void Dispose() { mutex.ReleaseMutex(); mutex.Dispose(); }
        }

        async Task<bool> FreshBuild(CancellationToken ct)
        {
            _report?.Part(0f, 0.02f);
            if (!await EnsureTools(ct)) return false;
            _report?.Part(0.02f, 0.25f);
            int pending = _ws.HasEngine ? _ws.PendingChanges() : 0;
            if (pending > 0) Log.Add(LogKind.Warn, $"The workspace has {pending} unsaved change{(pending == 1 ? "" : "s")}, so {_s.Branch} was not pulled: building it as it is.");
            else if (!await SyncStep(ct)) return false;
            _report?.Part(0.25f, 0.3f);
            if (_s.Audio) { Step("Audio library"); await _ws.FetchNatives(Log, ct); }
            _report?.Part(0.3f, 1f);
            return await BuildPlayer(ct);
        }

        /// <summary>Nothing has to be done before the player can start: no unsaved changes, built from the commit the
        /// workspace holds, and that build is under a day old.</summary>
        bool DirectReady()
        {
            if (!_ws.HasEngine) return false;
            string cfg = _s.ReleaseBuild ? "Release" : "Debug", stampFile = BuildStamp(cfg);
            if (!File.Exists(PlayerExeFor(cfg)) || !File.Exists(stampFile)) return false;
            if (DateTime.UtcNow - File.GetLastWriteTimeUtc(stampFile) > DirectFresh) return false;
            var from = BuiltFrom();
            return from != null && File.ReadAllText(stampFile).Trim() == from;
        }

        /// <summary>True when no commit is asked for, or the player was built from it (a link's short or full hash).</summary>
        bool BuiltFromCommit(string? commit) =>
            string.IsNullOrEmpty(commit) || (BuiltFrom() is { } from && from.StartsWith(commit, StringComparison.OrdinalIgnoreCase));

        /// <summary>There is a finished build of the player, of whatever commit.</summary>
        bool EngineBuilt()
        {
            string cfg = _s.ReleaseBuild ? "Release" : "Debug";
            return File.Exists(PlayerExeFor(cfg)) && File.Exists(BuildStamp(cfg));
        }

        /// <summary>The commit the player was built from; the workspace's own when that build had unsaved changes.</summary>
        string? BuiltCommit()
        {
            try { if (File.ReadAllText(BuildStamp(_s.ReleaseBuild ? "Release" : "Debug")).Trim() is { Length: > 0 } sha) return sha; }
            catch (IOException) { }
            return _ws.HeadSha();
        }

        /// <summary>Starts the built player with no launcher window: offline, as START does, or online, as START ONLINE
        /// does (a join link, or a host app's warm engine that asked for it: the Froglet Hub's Play together).
        /// <paramref name="profile"/> replaces SETTINGS' profile (an AI seat's own, TestSceneLink.AiProfile).</summary>
        bool LaunchDirect(IReadOnlyList<string> extraArgs, bool online = false, string? profile = null)
        {
            string exe = PlayerExe;
            if (!File.Exists(exe)) return false;
            var psi = new ProcessStartInfo(exe)
            {
                WorkingDirectory = Path.Combine(_ws.Dir, "Port"),
                UseShellExecute = false,
                CreateNoWindow = true,
            };
            _oneShotArgs = extraArgs;
            foreach (var a in PlayerArgs()) psi.ArgumentList.Add(a);
            _oneShotArgs = null;
            foreach (var kv in _tools.DotnetEnv()) psi.Environment[kv.Key] = kv.Value;
            psi.Environment["COSMIC_SHORE_PROJECT"] = _ws.Dir;
            if (!(_s.Audio && _ws.NativesReady())) psi.Environment["COSMIC_SHORE_AUDIO"] = "off";
            if (online) { OnlineEnvironment(psi); NetLogEnvironment(psi, profile == null ? "hub" : "hub-ai"); }
            else psi.Environment["COSMIC_SHORE_NET"] = "off";
            if (_s.MobileRenderPath) psi.Environment["COSMIC_SHORE_GLES"] = "1";
            if (_hostPid > 0) psi.Environment[LeftGames.HostVariable] = _hostPid.ToString(CultureInfo.InvariantCulture);
            if (profile != null) psi.Environment["COSMIC_SHORE_PROFILE"] = profile;
            else if (!string.IsNullOrWhiteSpace(_s.Profile)) psi.Environment["COSMIC_SHORE_PROFILE"] = _s.Profile.Trim();
            psi.Environment["COSMIC_SHORE_PRESENCE_DIR"] = PresenceDir;
            Directory.CreateDirectory(SessionsDir);
            psi.Environment["COSMIC_SHORE_SESSION_REPORT"] = Path.Combine(SessionsDir, $"session-{DateTime.Now:yyyyMMdd-HHmmss}{(profile != null ? "-" + profile : "")}.json");
            psi.Environment["COSMIC_SHORE_BRANCH"] = _s.Branch;
            var head = BuiltCommit();
            if (!string.IsNullOrEmpty(head)) psi.Environment["COSMIC_SHORE_COMMIT"] = head.Length > 7 ? head[..7] : head;
            PruneSessions();
            using var game = Process.Start(psi);
            return game != null;
        }

        /// <summary>Raised when a game started from PLAY closes (its session report is written by then, or a moment later).</summary>
        public event Action? GameExited;

        public static string SessionsDir => Path.Combine(LauncherSettings.DataDir, "sessions");
        public string? LastSessionReport { get; private set; }

        /// <summary>The newest session reports, newest first.</summary>
        public static List<FileInfo> Sessions() =>
            Directory.Exists(SessionsDir)
                ? new DirectoryInfo(SessionsDir).GetFiles("session-*.json").OrderByDescending(f => f.LastWriteTimeUtc).ToList()
                : new List<FileInfo>();

        static void PruneSessions()
        {
            try { foreach (var f in Sessions().Skip(40)) f.Delete(); } catch { }
        }

        public List<string> PlayerArgs()
        {
            var a = new List<string>();
            if (!string.IsNullOrWhiteSpace(_s.Resolution)) { a.Add("--size"); a.Add(_s.Resolution.Trim()); }
            if (_s.Fullscreen && !(_oneShotArgs?.Contains("--hidden") ?? false)) a.Add("--fullscreen");
            if (!string.IsNullOrWhiteSpace(_s.StartScene)) { a.Add("--scene"); a.Add(_s.StartScene); }

            if (_s.VerboseLogs) a.Add("--verbose");
            foreach (var x in SplitArgs(_s.ExtraArgs)) a.Add(x);
            if (_oneShotArgs != null) a.AddRange(_oneShotArgs);
            return a;
        }

        static int SafeExit(Process p) { try { return p.ExitCode; } catch { return -1; } }

        static IEnumerable<string> SplitArgs(string s)
        {
            foreach (Match m in Regex.Matches(s ?? "", "\"([^\"]*)\"|(\\S+)"))
                yield return m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Value;
        }
    }
}
