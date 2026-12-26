using System;

namespace CosmicShore.Launcher
{
    public static class Program
    {
        /// <summary>
        /// A single-file .exe unpacks its native libraries (GLFW, cimgui) into a temp folder that
        /// .NET's own DllImport probes but Silk.NET's loader does not. Loading GLFW from there first
        /// makes Silk's later load-by-name find the copy already in the process.
        /// </summary>
        static void PreloadBundledNatives()
        {
            var dirs = (AppContext.GetData("NATIVE_DLL_SEARCH_DIRECTORIES") as string ?? "")
                .Split(System.IO.Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries);
            string[] names = OperatingSystem.IsWindows() ? new[] { "glfw3.dll" }
                : OperatingSystem.IsMacOS() ? new[] { "libglfw.3.dylib" } : new[] { "libglfw.so.3", "libglfw.so" };
            foreach (var d in dirs)
                foreach (var n in names)
                {
                    var path = System.IO.Path.Combine(d, n);
                    if (System.IO.File.Exists(path) && System.Runtime.InteropServices.NativeLibrary.TryLoad(path, out _)) return;
                }
        }

        /// <summary>
        /// An amoebius://play link starts its game straight away when nothing needs doing first
        /// (<see cref="LauncherJobs.TryPlayDirect"/>): no launcher window, no START to press. <c>ui=1</c> on the
        /// link keeps the old behaviour (the launcher opens, pulls, builds and then plays). A refused link also
        /// goes to the launcher, which says why.
        /// </summary>
        static bool StartDirect(string link) => StartDirect(link, out _);

        /// <summary>The host app's window no longer exists: it was closed, or restarted, while its engine was being built.</summary>
        static bool HostGone(long owner) => OperatingSystem.IsWindows() && owner != 0 && !IsWindow((IntPtr)owner);

        /// <summary>The process the host app's window belongs to (0 when it has none).</summary>
        static int HostPid(long owner)
        {
            if (!OperatingSystem.IsWindows() || owner == 0) return 0;
            GetWindowThreadProcessId((IntPtr)owner, out uint pid);
            return (int)pid;
        }

        [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool IsWindow(IntPtr window);
        [System.Runtime.InteropServices.DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out uint processId);

        /// <summary><paramref name="inUse"/>: the build failed because a game is still open from the files it replaces.</summary>
        static bool StartDirect(string link, out bool inUse)
        {
            inUse = false;
            try
            {
                if (link.Contains("ui=1", StringComparison.Ordinal)) return false;
                var scene = TestSceneLink.Parse(link, out _);
                if (scene == null) return false;
                var s = LauncherSettings.Load();
                var tools = new Toolchain();
                tools.Detect(s);
                var ws = new Workspace(s, tools);
                var jobs = new LauncherJobs(s, tools, ws);
                // the warm engine builds first when it has to (no window); any other link opens the launcher for that
                if (scene.Warm is not { } warm) return jobs.TryPlayDirect(scene.PlayerArgs(), scene.Online, scene.Join?.Commit);   // a join plays online, and only from the commit the host plays (another build goes through the launcher)
                bool started = jobs.BuildThenPlayDirect(scene.PlayerArgs(), warm.Online, warm.Update, warm.Ai ? TestSceneLink.AiProfile : null, () => HostGone(warm.Owner), HostPid(warm.Owner));
                inUse = !started && jobs.FilesInUse != null;
                return started;
            }
            catch (Exception) { return false; }
        }

        /// <summary>
        /// The warm engine starts behind the host app the person is using (the Froglet Hub, Shombith 2026-12-21: "everything
        /// is very slow in the actual Atlas because the engine is starting"): this launcher, and so everything it starts
        /// (git, the build, the player), runs below normal priority, so it takes only the time the PC is not using.
        /// Windows hands the priority down to child processes; the player raises its own when its window is shown
        /// (HostWindow.Foreground).
        /// </summary>
        static void Background()
        {
            if (!OperatingSystem.IsWindows()) return;
            try { System.Diagnostics.Process.GetCurrentProcess().PriorityClass = System.Diagnostics.ProcessPriorityClass.BelowNormal; }
            catch (Exception) { } // a start at normal priority is slower for the host, never wrong
        }

        /// <summary>
        /// Amoebius [--page play|build|options|console] [--screenshot out.png --frames N] [--offline] [amoebius://play/MODE?i=N&amp;p=N] [--auto play|play-online|update|android|ios|claude-install|launcher-update:REV] [--updated FROM]
        /// The flags exist for docs and tests: a scripted run renders N frames, saves a screenshot and exits.
        /// </summary>
        [STAThread]
        public static int Main(string[] args)
        {
            string? shot = null, page = null;
            int frames = 0;
            bool offline = false; int tour = -1;
            string? auto = null, updatedFrom = null, installTo = null, clone = null;
            int waitPid = 0;
            string? link = null;
            for (int i = 0; i < args.Length; i++)
            {
                if (TestSceneLink.IsLink(args[i])) { link = args[i]; auto = "link"; continue; }   // a clicked amoebius:// link
                switch (args[i])
                {
                    case "--screenshot" when i + 1 < args.Length: shot = args[++i]; break;
                    case "--frames" when i + 1 < args.Length: int.TryParse(args[++i], out frames); break;
                    case "--page" when i + 1 < args.Length: page = args[++i]; break;
                    case "--offline": offline = true; break;
                    case "--clone" when i + 1 < args.Length: clone = args[++i]; break;
                    case "--tour": tour = i + 1 < args.Length && int.TryParse(args[i + 1], out var step) ? (++i > 0 ? step : 0) : 0; break;
                    case "--auto" when i + 1 < args.Length: auto = args[++i]; break;
                    case "--updated" when i + 1 < args.Length: updatedFrom = args[++i]; break;
                    case "--install-to" when i + 1 < args.Length: installTo = args[++i]; break;
                    case "--wait" when i + 1 < args.Length: int.TryParse(args[++i], out waitPid); break;
                }
            }
            if (installTo != null) return LauncherUpdater.FinishInstall(installTo, waitPid, updatedFrom); // no window: swap and relaunch
            // A host app's warm engine starts with no window, building the branch first when it has to (3: it could not, or the link was refused; 4: a game is still open from the files the build replaces).
            if (link != null && TestSceneLink.IsWarm(link)) { Background(); return StartDirect(link, out bool inUse) ? 0 : inUse ? 4 : 3; }
            if (link != null && shot == null && StartDirect(link)) return 0; // a link whose game is already built: no launcher window
            if (shot != null && frames <= 0) frames = 90;
            CrashLog.Install();
            PreloadBundledNatives();
            new LauncherApp(new LauncherApp.Args(shot, frames, page, offline, auto, updatedFrom, tour, clone, link)).Run();
            return 0;
        }
    }
}
