using System;
using System.Diagnostics;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// Ends the hidden games an Amoebius window left behind. The new window draws a hidden player of its own
    /// (<c>--hidden --link</c>); up to 2026-12-22 closing the window left that player running, with nothing to show it
    /// and no way to close it but Task Manager, each holding about 3 GB. Players started since then close by themselves
    /// (<see cref="HostVariable"/>); this clears the older ones before a warm build.
    /// </summary>
    public static class LeftGames
    {
        /// <summary>The process id of the app a player belongs to: when that app ends, however it ends, so does the player
        /// (HostProcess.cs in the player; one built before 2026-12-23 ignores it).</summary>
        public const string HostVariable = "AMOEBIUS_HOST_PID";

        /// <summary>Only a player that is hidden and linked to a window, and whose window's app no longer runs. A process id
        /// is used again after a while, so an app that began after the player is not the one that started it.</summary>
        public const string Script =
            "$ErrorActionPreference='SilentlyContinue'; " +
            "Get-CimInstance Win32_Process -Filter 'Name=''CosmicShore.exe''' | " +
            "Where-Object { $_.CommandLine -match '\\s--hidden\\s' -and $_.CommandLine -match '\\s--link\\s' } | " +
            "ForEach-Object { $game=$_; $app=Get-CimInstance Win32_Process -Filter ('ProcessId=' + $game.ParentProcessId); " +
            "if (-not $app -or $app.CreationDate -gt $game.CreationDate) { Stop-Process -Id $game.ProcessId -Force; $game.ProcessId } }";

        public static void End(LogBuffer log)
        {
            if (!OperatingSystem.IsWindows()) return;
            try
            {
                var psi = new ProcessStartInfo("powershell.exe") { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true };
                foreach (var a in new[] { "-NoProfile", "-NonInteractive", "-Command", Script }) psi.ArgumentList.Add(a);
                using var p = Process.Start(psi)!;
                var said = p.StandardOutput.ReadToEndAsync();
                if (!p.WaitForExit(20000)) { p.Kill(entireProcessTree: true); return; }
                foreach (var id in said.Result.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries))
                    log.Add(LogKind.Info, $"Closed a hidden game an Amoebius window left behind (process {id}).");
            }
            catch (Exception e) { log.Add(LogKind.Warn, "Could not look for left games: " + e.Message); }
        }
    }
}
