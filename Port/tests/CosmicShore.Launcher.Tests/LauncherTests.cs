using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.Json;
using CosmicShore.Launcher;

// Every test shares one scratch data folder (settings, chats, usage): run them one at a time.
[assembly: CollectionBehavior(DisableTestParallelization = true)]

namespace CosmicShore.Launcher.Tests
{
    static class Setup
    {
        public static readonly string Data = Path.Combine(Path.GetTempPath(), "amoebius-launcher-tests-" + Environment.ProcessId);

        /// <summary>Everything the launcher writes goes to a scratch folder, never the real Amoebius data.</summary>
        [ModuleInitializer]
        internal static void Init() => Environment.SetEnvironmentVariable("AMOEBIUS_DATA_DIR", Data);

        public static string Git(string dir, params string[] args)
        {
            var psi = new ProcessStartInfo("git") { RedirectStandardOutput = true, RedirectStandardError = true, WorkingDirectory = dir };
            foreach (var a in new[] { "-c", "user.name=Test", "-c", "user.email=t@example.com", "-c", "init.defaultBranch=main" }.Concat(args)) psi.ArgumentList.Add(a);
            using var p = Process.Start(psi)!;
            var o = p.StandardOutput.ReadToEnd(); var e = p.StandardError.ReadToEnd();
            p.WaitForExit();
            if (p.ExitCode != 0) throw new Exception($"git {string.Join(' ', args)}: {e}");
            return o.Trim();
        }

        public static string Temp(string name)
        {
            var d = Path.Combine(Data, name + "-" + Guid.NewGuid().ToString("N")[..6]);
            Directory.CreateDirectory(d);
            return d;
        }
    }

    public class UsageTests
    {
        // A real rate_limit_event from `claude -p --output-format stream-json --verbose` (Claude Code 2.1),
        // with its reset times moved to just ahead of now: a fixed date passes, and from then on the
        // restart below correctly reads the window as reset (0) and the test fails on the calendar.
        static readonly long FiveHourReset = DateTimeOffset.UtcNow.AddHours(5).ToUnixTimeSeconds();
        static readonly long SevenDayReset = DateTimeOffset.UtcNow.AddDays(7).ToUnixTimeSeconds();
        static readonly string Event = """{"status":"allowed","resetsAt":FIVE,"rateLimitType":"five_hour","overageStatus":"rejected","isUsingOverage":false,"unifiedWindows":{"five_hour":{"utilization":0.07,"resetsAt":FIVE},"seven_day":{"utilization":0.31,"resetsAt":SEVEN}}}"""
            .Replace("FIVE", FiveHourReset.ToString()).Replace("SEVEN", SevenDayReset.ToString());

        [Fact]
        public void Plan_windows_read_from_rate_limit_event_and_survive_a_restart()
        {
            var cli = new ClaudeCli(new LauncherSettings());
            using var d = JsonDocument.Parse(Event);
            cli.OnRateLimit(d.RootElement);
            var w = cli.Windows;
            Assert.Equal(new[] { "five_hour", "seven_day" }, w.Select(x => x.Key));
            Assert.Equal("Current session", w[0].Label);
            Assert.Equal("Current week (all models)", w[1].Label);
            Assert.Equal(0.07, w[0].Utilization, 3);
            Assert.Equal(DateTimeOffset.FromUnixTimeSeconds(FiveHourReset), w[0].ResetsAt);
            Assert.Equal("allowed", cli.UsageStatus);

            var again = new ClaudeCli(new LauncherSettings());
            Assert.Equal(0.31, again.Windows.Single(x => x.Key == "seven_day").Utilization, 3);
        }

        [Fact]
        public void A_window_whose_reset_passed_reads_zero_after_a_restart()
        {
            var cli = new ClaudeCli(new LauncherSettings());
            using var d = JsonDocument.Parse("""{"status":"allowed","unifiedWindows":{"five_hour":{"utilization":0.9,"resetsAt":1000}}}""");
            cli.OnRateLimit(d.RootElement);
            var again = new ClaudeCli(new LauncherSettings());
            Assert.Equal(0, again.Windows.Single(x => x.Key == "five_hour").Utilization);
        }
    }

    public class PushRefusalTests
    {
        static ProcessRunner.Result Err(string stderr) => new(128, "", stderr);

        [Theory]
        [InlineData("fatal: could not read Username for 'https://github.com': terminal prompts disabled")]
        [InlineData("remote: Permission to froglet-studio/Cosmic-Shore.git denied to someone.\nfatal: unable to access 'https://github.com/froglet-studio/Cosmic-Shore.git/': The requested URL returned error: 403")]
        [InlineData("remote: Invalid username or password.\nfatal: Authentication failed for 'https://github.com/froglet-studio/Cosmic-Shore.git/'")]
        public void Sign_in_failures_count_as_refused(string stderr) => Assert.True(SourceControl.AuthRefused(Err(stderr)));

        [Theory]
        [InlineData(" ! [rejected]        x -> x (fetch first)\nerror: failed to push some refs to 'https://github.com/froglet-studio/Cosmic-Shore'")]
        [InlineData(" ! [remote rejected] x -> x (protected branch hook declined)")]
        public void A_rejected_ref_is_not_a_sign_in_problem(string stderr) => Assert.False(SourceControl.AuthRefused(Err(stderr)));

        [Fact]
        public void The_message_names_what_was_tried()
        {
            const string Url = "https://github.com/froglet-studio/Cosmic-Shore";
            Assert.Contains("refused the token", SourceControl.PushRefused(true, false, "403", Url));
            Assert.Contains("froglet-studio/Cosmic-Shore", SourceControl.PushRefused(true, false, "403", Url));
            Assert.Contains("Git Credential Manager sign-in", SourceControl.PushRefused(false, true, "403", Url));
            Assert.Contains("Install Git for Windows", SourceControl.PushRefused(false, false, "terminal prompts disabled", Url));
        }
    }

    public class ChatTests
    {
        static void Feed(ClaudeChat chat, string line) =>
            typeof(ClaudeChat).GetMethod("Parse", BindingFlags.NonPublic | BindingFlags.Instance)!.Invoke(chat, new object[] { line, new System.Text.StringBuilder() });

        static void UserSays(ClaudeChat chat, string text)
        {
            typeof(ClaudeChat).GetMethod("Add", BindingFlags.NonPublic | BindingFlags.Instance)!.Invoke(chat, new object[] { ChatRole.User, text });
            if (chat.Title.Length == 0) chat.Title = text;
        }

        [Fact]
        public void A_chat_keeps_its_transcript_edits_session_and_context_window_across_restarts()
        {
            var s = new LauncherSettings();
            var tools = new Toolchain();
            var store = new ChatStore(s, tools, _ => { });
            var chat = store.New();
            UserSays(chat, "Fix the score");
            var file = Path.Combine(Setup.Data, "ws", "Assets", "_Scripts", "Score.cs");
            Feed(chat, """{"type":"system","subtype":"init","session_id":"sess-1","model":"claude-sonnet-5-5"}""");
            Feed(chat, "{\"type\":\"assistant\",\"session_id\":\"sess-1\",\"message\":{\"usage\":{\"input_tokens\":10,\"cache_read_input_tokens\":40000},\"content\":[{\"type\":\"text\",\"text\":\"On it.\"},{\"type\":\"tool_use\",\"id\":\"t1\",\"name\":\"Edit\",\"input\":{\"file_path\":" + JsonSerializer.Serialize(file) + ",\"old_string\":\"a\",\"new_string\":\"b\"}}]}}");
            Feed(chat, """{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"t1","content":"ok"}]}}""");
            Feed(chat, """{"type":"rate_limit_event","rate_limit_info":{"status":"allowed","unifiedWindows":{"five_hour":{"utilization":0.2,"resetsAt":1791424200}}}}""");
            Feed(chat, """{"type":"result","subtype":"success","total_cost_usd":0.5,"num_turns":3,"modelUsage":{"claude-haiku-5-5":{"contextWindow":200000},"claude-sonnet-5-5":{"contextWindow":1000000}}}""");

            Assert.Equal(1_000_000, chat.ContextWindow);
            Assert.Equal(40010, chat.ContextTokens);
            Assert.Equal(0.2, store.Cli.Windows.Single(w => w.Key == "five_hour").Utilization, 3);
            Assert.Contains(file, chat.EditedFiles());
            chat.Save();

            // A second chat runs beside the first.
            var other = store.New();
            Assert.NotSame(chat, other);
            UserSays(other, "Something else");
            other.Save();

            var reopened = new ChatStore(s, tools, _ => { });
            var back = reopened.All.Single(c => c.Id == chat.Id);
            Assert.Equal("Fix the score", back.Title);
            Assert.Equal(1_000_000, back.ContextWindow);
            Assert.Equal(0.5, back.CostUsd, 3);
            Assert.Contains(file, back.EditedFiles());
            Assert.Single(reopened.EditorsOf(file), c => c.Id == chat.Id);
            Assert.Equal("sess-1", typeof(ClaudeChat).GetField("_session", BindingFlags.NonPublic | BindingFlags.Instance)!.GetValue(back));
            Assert.Contains(reopened.All, c => c.Id == other.Id);

            reopened.Delete(back);
            Assert.DoesNotContain(new ChatStore(s, tools, _ => { }).All, c => c.Id == chat.Id);
        }

        [Fact]
        public void New_reuses_an_empty_game_chat_instead_of_piling_up_blanks()
        {
            var store = new ChatStore(new LauncherSettings(), new Toolchain(), _ => { });
            var a = store.New();
            var b = store.New();
            Assert.Same(a, b);
        }

        [Fact]
        public void Old_milestone_chats_are_cleared_on_load_now_that_milestones_run_in_Claude_Code()
        {
            var s = new LauncherSettings();
            var tools = new Toolchain();
            var store = new ChatStore(s, tools, _ => { });
            var m = store.New(ClaudeChat.Scope.Milestone, "C1", "Parity harness");
            UserSays(m, "Plan C1");
            m.Save();
            var game = store.New();
            UserSays(game, "Keep me");
            game.Save();

            var reopened = new ChatStore(s, tools, _ => { });
            Assert.DoesNotContain(reopened.All, c => c.Id == m.Id);
            Assert.Contains(reopened.All, c => c.Id == game.Id);
            Assert.False(File.Exists(Path.Combine(ClaudeChat.ChatsDir, m.Id + ".json")));
        }
    }

    public class EditorToolTests
    {
        [Fact]
        public void Json_written_through_the_OEM_code_page_still_parses_with_its_arrows()
        {
            // An older cs-asset on a Windows console writes '↔' as byte 0x1D: the error the TOOLS page showed.
            var oem = "{\"summary\":\"Prism \u001D crystal links\",\"n\":1}\r\n";
            Assert.ThrowsAny<System.Text.Json.JsonException>(() => System.Text.Json.JsonDocument.Parse(oem));
            using var doc = System.Text.Json.JsonDocument.Parse(EditorTool.RepairConsoleText(oem));
            Assert.Equal("Prism ↔ crystal links", doc.RootElement.GetProperty("summary").GetString());
            const string clean = "{\"a\": [1, 2]}\n";
            Assert.Same(clean, EditorTool.RepairConsoleText(clean)); // nothing to repair: untouched
        }

        // The same inputs and outputs as cs-asset's Text_written_by_set_reads_back_unchanged, which proves
        // these quoted forms survive set -> dataset unchanged.
        [Theory]
        [InlineData("Plain words", "Plain words")]
        [InlineData("Fly: fast, then 'stop' # now", "'Fly: fast, then ''stop'' # now'")]
        [InlineData("Two\nlines with \"quotes\"", "\"Two\\nlines with \\\"quotes\\\"\"")]
        [InlineData("", "''")]
        [InlineData("-dash first", "'-dash first'")]
        public void Text_is_quoted_for_cs_asset_set(string text, string yaml) => Assert.Equal(yaml, EditorTool.YamlScalar(text));
    }

    public class SourceControlTests
    {
        static (SourceControl git, Workspace ws, string dir, string bare) Repo()
        {
            var bare = Setup.Temp("remote");
            Setup.Git(bare, "init", "-q", "--bare");
            var dir = Setup.Temp("ws");
            Setup.Git(dir, "init", "-q");
            File.WriteAllText(Path.Combine(dir, "a.txt"), "one\ntwo\n");
            Setup.Git(dir, "add", "-A");
            Setup.Git(dir, "commit", "-q", "-m", "base");
            Setup.Git(dir, "remote", "add", "origin", bare);
            Setup.Git(dir, "push", "-q", "origin", "HEAD:refs/heads/bleeding-edge");
            Setup.Git(dir, "fetch", "-q", "origin");
            Setup.Git(dir, "checkout", "-q", "--detach", "origin/bleeding-edge"); // where START leaves it
            var s = new LauncherSettings { ManagedPath = dir, RemoteUrl = "https://github.com/froglet-studio/Cosmic-Shore.git" };
            var tools = new Toolchain();
            tools.Detect(s);
            var ws = new Workspace(s, tools);
            return (new SourceControl(s, tools, ws), ws, dir, bare);
        }

        [Fact]
        public void Changes_commit_to_a_new_branch_from_a_detached_workspace_and_push()
        {
            var (git, ws, dir, bare) = Repo();
            File.WriteAllText(Path.Combine(dir, "a.txt"), "one\nTWO\nthree\n");
            File.WriteAllText(Path.Combine(dir, "new.cs"), "class X {}\n");
            var st = git.Refresh().Result!;
            Assert.True(st.Detached);
            Assert.Equal(2, ws.PendingChanges());
            var a = st.Changes.Single(c => c.Path == "a.txt");
            Assert.Equal(('M', 2, 1), (a.Letter, a.Added, a.Removed));
            var n = st.Changes.Single(c => c.Path == "new.cs");
            Assert.True(n.Untracked);
            Assert.Contains("+class X {}", git.Diff(n).Result);
            Assert.Contains("+TWO", git.Diff(a).Result);

            var log = new LogBuffer();
            Assert.Null(git.Commit("amoebius/fix-score", "fix: score", "Tester", "t@example.com", log).Result);
            st = git.Last!;
            Assert.Equal("amoebius/fix-score", st.Branch);
            Assert.Empty(st.Changes);
            Assert.Equal(1, st.Ahead);
            Assert.True(st.Log[0].Unpushed);
            Assert.Equal("Tester", Setup.Git(dir, "log", "-1", "--format=%an"));

            Assert.Null(git.Push(log).Result);
            st = git.Last!;
            Assert.Equal(0, st.Ahead);
            Assert.Equal("origin/amoebius/fix-score", st.Upstream);
            Assert.Equal("fix: score", Setup.Git(bare, "log", "-1", "--format=%s", "amoebius/fix-score"));
            Assert.Equal("https://github.com/froglet-studio/Cosmic-Shore/compare/bleeding-edge...amoebius%2Ffix-score?expand=1", git.PullRequestUrl("amoebius/fix-score", "bleeding-edge"));
        }

        [Fact]
        public void Revert_and_discard_put_files_back()
        {
            var (git, ws, dir, _) = Repo();
            File.WriteAllText(Path.Combine(dir, "a.txt"), "changed\n");
            File.WriteAllText(Path.Combine(dir, "junk.txt"), "x\n");
            var st = git.Refresh().Result!;
            var log = new LogBuffer();
            Assert.Null(git.Revert(st.Changes.Single(c => c.Path == "junk.txt"), log).Result);
            Assert.False(File.Exists(Path.Combine(dir, "junk.txt")));
            Assert.Null(git.DiscardAll(log).Result);
            Assert.Equal("one\ntwo\n", File.ReadAllText(Path.Combine(dir, "a.txt")).Replace("\r", ""));
            Assert.Equal(0, ws.PendingChanges());
        }

        [Fact]
        public void Updating_the_workspace_refuses_to_throw_away_unsaved_edits()
        {
            var (_, ws, dir, _) = Repo();
            File.WriteAllText(Path.Combine(dir, "a.txt"), "the agent's edit\n");
            var log = new LogBuffer();
            bool ok = ws.Sync("bleeding-edge", log, (_, _) => { }, default).Result;
            Assert.False(ok);
            Assert.Equal("the agent's edit\n", File.ReadAllText(Path.Combine(dir, "a.txt")));
            var lines = new System.Collections.Generic.List<LogLine>();
            log.CopyTo(lines);
            Assert.Contains(lines, l => l.Text.Contains("unsaved change"));
        }

        /// <summary>
        /// "Beside my clone" when the clone's origin is a fork (or an old URL) without the branch PLAY offers: the branch
        /// list reads the configured repository, so the fetch must too. Before the fix this failed with
        /// "fatal: couldn't find remote ref Ys-bleeding-edge" (2026-10-10).
        /// </summary>
        [Fact]
        public void Worktree_fetches_from_the_configured_repository_when_the_clones_origin_lacks_the_branch()
        {
            string root = Path.Combine(Path.GetTempPath(), "amoebius-wt-" + Guid.NewGuid().ToString("N")[..8]);
            string canon = Path.Combine(root, "canon.git"), fork = Path.Combine(root, "fork.git"), src = Path.Combine(root, "src"), clone = Path.Combine(root, "Cosmic-Shore");
            Directory.CreateDirectory(src);
            Setup.Git(root, "init", "-q", "--bare", canon);
            Setup.Git(root, "init", "-q", "--bare", fork);
            Setup.Git(src, "init", "-q");
            Setup.Git(src, "config", "user.email", "t@example.com");
            Setup.Git(src, "config", "user.name", "T");
            Directory.CreateDirectory(Path.Combine(src, "Port", "src", "CosmicShore.Player"));
            File.WriteAllText(Path.Combine(src, "Port", "src", "CosmicShore.Player", "CosmicShore.Player.csproj"), "<Project />\n");
            Setup.Git(src, "add", "-A");
            Setup.Git(src, "commit", "-q", "-m", "engine");
            Setup.Git(src, "push", "-q", canon, "HEAD:refs/heads/bleeding-edge");
            Setup.Git(src, "push", "-q", canon, "HEAD:refs/heads/Ys-bleeding-edge");   // only the real repository has it
            Setup.Git(src, "push", "-q", fork, "HEAD:refs/heads/bleeding-edge");
            Setup.Git(root, "clone", "-q", fork, clone);                                  // the user's clone: origin = the fork

            var s = new LauncherSettings { Workspace = WorkspaceMode.WorktreeOfMyClone, MyClonePath = clone, RemoteUrl = canon };
            var tools = new Toolchain();
            tools.Detect(s);
            var ws = new Workspace(s, tools);
            var log = new LogBuffer();
            bool ok = ws.Sync("Ys-bleeding-edge", log, (_, _) => { }, default).Result;
            var lines = new System.Collections.Generic.List<LogLine>();
            log.CopyTo(lines);
            Assert.True(ok, string.Join("\n", lines.Select(l => l.Text)));
            Assert.True(ws.HasEngine);
            Assert.Equal(Setup.Git(src, "rev-parse", "HEAD"), ws.HeadSha());
        }

        [Theory]
        [InlineData("amoebius/fix-score", true)]
        [InlineData("has space", false)]
        [InlineData("a..b", false)]
        [InlineData("-x", false)]
        [InlineData("ok/", false)]
        public void Branch_names(string name, bool ok) => Assert.Equal(ok, SourceControl.ValidBranch(name));

        /// <summary>
        /// TOOLS > BUILD: a TOOL chat may write only cs-asset, its tests and the native-tools
        /// registry - the Unity project and every other part of Amoebius are denied.
        /// </summary>
        [Fact]
        public void A_tool_chat_may_edit_only_cs_asset_its_tests_and_the_registry()
        {
            var root = Path.Combine(Path.GetTempPath(), "amoebius-tooldeny-" + Guid.NewGuid().ToString("N")[..8]);
            try
            {
                foreach (var d in new[] { "Assets", "Port/src/CosmicShore.AssetTool", "Port/src/CosmicShore.Engine", "Port/tests/CosmicShore.AssetTool.Tests",
                                          "Port/tests/CosmicShore.Tests", "Port/tools/froglet-tools", "Port/docs" })
                    Directory.CreateDirectory(Path.Combine(root, d));
                File.WriteAllText(Path.Combine(root, "Port/CLAUDE.md"), "");
                File.WriteAllText(Path.Combine(root, "Port/tools/check_unity_isolation.py"), "");
                var denies = ClaudeChat.ToolDenies(root).ToList();
                Assert.Contains("Edit(Assets/**)", denies);
                Assert.Contains("Edit(Port/src/CosmicShore.Engine/**)", denies);
                Assert.Contains("Edit(Port/tests/CosmicShore.Tests/**)", denies);
                Assert.Contains("Edit(Port/docs/**)", denies);
                Assert.Contains("Edit(Port/CLAUDE.md)", denies);
                Assert.Contains("Edit(Port/tools/check_unity_isolation.py)", denies);
                Assert.DoesNotContain(denies, d => d.Contains("CosmicShore.AssetTool") || d.Contains("froglet-tools"));
            }
            finally { Directory.Delete(root, true); }
        }

        /// <summary>The native-tools registry: a card with an entry gets RUN with its cs-asset arguments; bad entries are skipped.</summary>
        [Fact]
        public void The_native_tools_registry_reads_entries_and_skips_bad_ones()
        {
            var file = Path.Combine(Path.GetTempPath(), "amoebius-native-" + Guid.NewGuid().ToString("N")[..8] + ".json");
            try
            {
                File.WriteAllText(file, """
                { "tools": [
                  { "menu": "FrogletTools/Validation/Example", "args": ["example-audit", "--json"], "writes": false, "summary": "checks" },
                  { "menu": "FrogletTools/Build/Writer", "args": ["writer"], "writes": true },
                  { "menu": "", "args": ["x"] },
                  { "menu": "FrogletTools/No/Args" }
                ] }
                """);
                var list = LauncherApp.LoadNativeTools(file);
                Assert.Equal(2, list.Count);
                Assert.Equal(new[] { "example-audit", "--json" }, list[0].Args);
                Assert.False(list[0].Writes);
                Assert.True(list[1].Writes);
                Assert.Empty(LauncherApp.LoadNativeTools(file + ".missing"));
                // The registry the repository ships parses.
                var shipped = Path.Combine(AppContext.BaseDirectory, "../../../../../tools/froglet-tools/tools.json");
                if (File.Exists(shipped)) LauncherApp.LoadNativeTools(shipped);
            }
            finally { File.Delete(file); }
        }
    }

    public class UpgradeTests
    {
        /// <summary>A worktree made beside the clone under the engine's earlier name stays in use (it may hold the agent's edits).</summary>
        [Fact]
        public void A_worktree_made_under_the_engines_earlier_name_stays_in_use()
        {
            var clone = Path.Combine(Setup.Data, "upgrade", "Cosmic-Shore");
            Directory.CreateDirectory(clone);
            var s = new LauncherSettings { Workspace = WorkspaceMode.WorktreeOfMyClone, MyClonePath = clone };
            var ws = new Workspace(s, new Toolchain());
            Assert.Equal(clone + "-amoebius", ws.Dir);

            Directory.CreateDirectory(clone + "-prisma");
            File.WriteAllText(Path.Combine(clone + "-prisma", ".git"), "gitdir: elsewhere\n");
            Assert.Equal(clone + "-prisma", ws.Dir);

            Directory.CreateDirectory(Path.Combine(clone + "-amoebius", ".git"));
            Assert.Equal(clone + "-amoebius", ws.Dir);
        }

        /// <summary>A game that is still open holds the audio library: an update uses the one in place, and never stops for it.</summary>
        [Fact]
        public void An_audio_library_in_use_does_not_stop_an_update()
        {
            var dir = Path.Combine(Setup.Data, "library-in-use");
            Directory.CreateDirectory(dir);
            string source = Path.Combine(dir, "new.dll"), dest = Path.Combine(dir, "fmodstudio.dll");
            var log = new LogBuffer();
            File.WriteAllText(source, "one");
            Assert.True(Workspace.PutLibrary(source, dest, log));
            Assert.Equal("one", File.ReadAllText(dest));
            File.WriteAllText(source, "two, newer");
            using (File.Open(dest, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                Assert.True(Workspace.PutLibrary(source, dest, log)); // held: the old one stays
            Assert.Equal("one", File.ReadAllText(dest));
            Assert.True(Workspace.PutLibrary(source, dest, log));
            Assert.Equal("two, newer", File.ReadAllText(dest));
            Assert.False(Workspace.PutLibrary(Path.Combine(dir, "missing.dll"), Path.Combine(dir, "never.dll"), log));
        }

        [Fact]
        public void A_settings_file_naming_the_retired_GitHub_iOS_mode_still_loads_with_everything_else_kept()
        {
            var file = Path.Combine(LauncherSettings.DataDir, "launcher.json");
            var saved = File.Exists(file) ? File.ReadAllText(file) : null;
            try
            {
                File.WriteAllText(file, "{\"Branch\":\"cece/old-tester\",\"Ios\":\"GitHub\"}");
                var s = LauncherSettings.Load();
                Assert.Equal("cece/old-tester", s.Branch);       // not reset to defaults
                Assert.Equal(OperatingSystem.IsMacOS() ? IosMode.ThisMac : IosMode.Xcode, s.Ios);
            }
            finally
            {
                if (saved != null) File.WriteAllText(file, saved); else File.Delete(file);
            }
        }

        [Fact]
        public void Secrets_move_out_of_launcher_json_into_the_credential_store()
        {
            var file = Path.Combine(LauncherSettings.DataDir, "launcher.json");
            var saved = File.Exists(file) ? File.ReadAllText(file) : null;
            try
            {
                File.WriteAllText(file, "{\"Branch\":\"x\",\"GitHubToken\":\"ghp_test_123\",\"AnthropicApiKey\":\"sk-ant-test-456\",\"ChatMode\":2}");
                var s = LauncherSettings.Load();
                Assert.Equal("ghp_test_123", s.GitHubToken);
                Assert.Equal("sk-ant-test-456", s.AnthropicApiKey);
                Assert.Equal(1, s.ChatMode);                         // a saved AUTO comes back as EDIT
                var json = File.ReadAllText(file);
                Assert.DoesNotContain("ghp_test_123", json);         // rewritten without them
                Assert.DoesNotContain("sk-ant-test-456", json);
                Assert.Equal("ghp_test_123", SecretStore.Get(SecretStore.GitHubToken));

                // A changed secret goes to the store on Save, never back into the file.
                s.AnthropicApiKey = "sk-ant-changed";
                s.Save();
                Assert.DoesNotContain("sk-ant-changed", File.ReadAllText(file));
                Assert.Equal("sk-ant-changed", LauncherSettings.Load().AnthropicApiKey);
            }
            finally
            {
                SecretStore.Set(SecretStore.GitHubToken, null);
                SecretStore.Set(SecretStore.AnthropicApiKey, null);
                if (saved != null) File.WriteAllText(file, saved); else File.Delete(file);
            }
            Assert.Null(SecretStore.Get(SecretStore.GitHubToken));
        }

        [Fact]
        public void Auto_runs_without_permission_checks_only_for_a_chat_the_user_opted_in()
        {
            if (OperatingSystem.IsWindows()) return; // the fake CLI is a shell script
            var dir = Path.Combine(Setup.Data, "fake-claude");
            Directory.CreateDirectory(dir);
            var argsFile = Path.Combine(dir, "args.txt");
            var fake = Path.Combine(dir, "claude");
            File.WriteAllText(fake, "#!/bin/sh\nprintf '%s\\n' \"$@\" > \"" + argsFile + "\"\necho '{\"type\":\"result\",\"subtype\":\"success\"}'\n");
            File.SetUnixFileMode(fake, UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute);
            var s = new LauncherSettings { ClaudePath = fake };
            var chat = new ChatStore(s, new Toolchain(), _ => { }).New();

            string ModeSent(ClaudeChat.Mode mode)
            {
                File.Delete(argsFile);
                chat.Send("hi", dir, mode);
                for (int i = 0; i < 200 && (chat.Busy || !File.Exists(argsFile)); i++) System.Threading.Thread.Sleep(25);
                var a = File.ReadAllLines(argsFile);
                return a[Array.IndexOf(a, "--permission-mode") + 1];
            }

            Assert.False(chat.AutoAllowed);
            Assert.Equal("acceptEdits", ModeSent(ClaudeChat.Mode.Auto));      // not opted in: EDIT
            chat.AutoAllowed = true;
            Assert.Equal("bypassPermissions", ModeSent(ClaudeChat.Mode.Auto));
            Assert.Equal("plan", ModeSent(ClaudeChat.Mode.Plan));
        }

        [Fact]
        public void Project_settings_fall_back_to_the_file_under_the_engines_earlier_name()
        {
            var root = Path.Combine(Setup.Data, "upgrade", "project");
            var legacy = Path.Combine(root, "Port", "ProjectSettings", "PrismaProject.json");
            Directory.CreateDirectory(Path.GetDirectoryName(legacy)!);
            File.WriteAllText(legacy, "{\"quality\":{\"msaa\":8}}");
            Assert.Equal(8, Amoebius.AmoebiusProjectSettings.Load(root).Quality.Msaa);

            // Once saved under the new name, that one wins.
            new Amoebius.AmoebiusProjectSettings { Quality = { Msaa = 2 } }.Save(root);
            Assert.True(File.Exists(Amoebius.AmoebiusProjectSettings.PathIn(root)));
            Assert.Equal(2, Amoebius.AmoebiusProjectSettings.Load(root).Quality.Msaa);
        }
    }
}
