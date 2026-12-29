using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using CosmicShore.Launcher;
using Xunit;

namespace CosmicShore.Launcher.Tests
{
    /// <summary>
    /// Several games and an update side by side (Shombith, 2026-12-22: "It should support multiple instances"): a build
    /// goes beside the folder an open game runs from, a level opens while another game runs and after an update that
    /// failed, and a hidden game never outlives the app that opened it.
    /// </summary>
    public class PlayerFoldersTests
    {
        static string Bin(string name, params string[] folders)
        {
            var bin = Setup.Temp(name);
            foreach (var f in folders)
            {
                Directory.CreateDirectory(Path.Combine(bin, f));
                File.WriteAllText(Path.Combine(bin, f, "CosmicShore.Content.dll"), f);
            }
            return bin;
        }

        /// <summary>What an open game does to its files on Windows: nobody else may write them.</summary>
        static FileStream Open(string bin, string folder) =>
            new(Path.Combine(bin, folder, "CosmicShore.Content.dll"), FileMode.Open, FileAccess.Read, FileShare.Read);

        [Fact]
        public void ABuild_GoesBesideTheFoldersGamesRunFrom()
        {
            var bin = Bin("folders", "net10.0", "net10.0-2");
            Assert.Equal("net10.0", PlayerFolders.Free(bin).First());
            using (Open(bin, "net10.0"))
            {
                Assert.True(PlayerFolders.InUse(Path.Combine(bin, "net10.0")));
                Assert.Equal("net10.0-2", PlayerFolders.Free(bin).First());
                using (Open(bin, "net10.0-2"))
                    Assert.Equal(new[] { "net10.0-3", "net10.0-4" }, PlayerFolders.Free(bin));
            }
            Assert.Equal("net10.0", PlayerFolders.Free(bin).First()); // the game closed: the usual folder again
        }

        [Fact]
        public void TheNewestBuild_IsTheOneTheFileNames()
        {
            var bin = Bin("pointer", "net10.0", "net10.0-2");
            Assert.Equal("net10.0", PlayerFolders.Current(bin));
            PlayerFolders.Use(bin, "net10.0-2");
            Assert.Equal("net10.0-2", PlayerFolders.Current(bin));
            Directory.Delete(Path.Combine(bin, "net10.0-2"), true);
            Assert.Equal("net10.0", PlayerFolders.Current(bin)); // somebody deleted it
            File.WriteAllText(Path.Combine(bin, PlayerFolders.Pointer), "../../elsewhere");
            Assert.Equal("net10.0", PlayerFolders.Current(bin));
        }

        /// <summary>A workspace that holds a finished build and nothing that could build or fetch another.</summary>
        static (LauncherJobs jobs, string bin, string started) Built(string name)
        {
            var root = Setup.Temp(name);
            var player = Path.Combine(root, "Port", "src", "CosmicShore.Player");
            var bin = Path.Combine(player, "bin", "Release");
            Directory.CreateDirectory(Path.Combine(bin, "net10.0"));
            File.WriteAllText(Path.Combine(player, "CosmicShore.Player.csproj"), "<Project>not a project</Project>");
            var started = Path.Combine(root, "started.txt");
            var exe = Path.Combine(bin, "net10.0", "CosmicShore");
            File.WriteAllText(exe, $"#!/bin/sh\necho \"$COSMIC_SHORE_COMMIT $AMOEBIUS_HOST_PID\" > '{started}'\n");
            if (!OperatingSystem.IsWindows()) File.SetUnixFileMode(exe, UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute);
            File.WriteAllText(Path.Combine(bin, "net10.0", "CosmicShore.Content.dll"), "x");
            File.WriteAllText(Path.Combine(bin, "net10.0", ".amoebius-built-from"), "0123456789abcdef0123456789abcdef01234567");
            var s = new LauncherSettings { Workspace = WorkspaceMode.Managed, ManagedPath = root, ReleaseBuild = true, Audio = false };
            var tools = new Toolchain();
            return (new LauncherJobs(s, tools, new Workspace(s, tools)), bin, started);
        }

        static string Said(string file)
        {
            for (int i = 0; i < 100 && !(File.Exists(file) && new FileInfo(file).Length > 0); i++) System.Threading.Thread.Sleep(50);
            return File.ReadAllText(file).Trim();
        }

        [Fact]
        public void ALevel_OpensBesideAnotherGame_OnTheBuildThatIsHere()
        {
            if (OperatingSystem.IsWindows()) return; // the stand-in game is a shell script
            var (jobs, bin, started) = Built("beside");
            using (Open(bin, "net10.0"))
                Assert.True(jobs.BuildThenPlayDirect(Array.Empty<string>(), hostPid: 4321), jobs.Log.AllText());
            Assert.Contains("Another game is running", jobs.Log.AllText());
            Assert.Equal("0123456 4321", Said(started)); // the commit it was built from, and the app it belongs to
        }

        [Fact]
        public void ALevel_StillOpens_AfterAnUpdateThatFailed()
        {
            if (OperatingSystem.IsWindows()) return;
            var (jobs, _, started) = Built("failed");
            Assert.True(jobs.BuildThenPlayDirect(Array.Empty<string>(), latest: true), jobs.Log.AllText());
            Assert.Contains("the last build starts instead", jobs.Log.AllText());
            Assert.StartsWith("0123456", Said(started));
        }
    }
}
