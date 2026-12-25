using System;
using System.Diagnostics;
using System.Threading;

namespace CosmicShore.Player
{
    /// <summary>
    /// A player that belongs to another app (its process id in <c>AMOEBIUS_HOST_PID</c>: Amoebius's window, the Froglet
    /// Hub, the Trailer Studio) ends when that app does, also when the app crashed or was stopped and could not say so.
    /// It is watched on a thread of its own: a game whose main thread is stuck would otherwise stay open for good, hidden,
    /// holding its memory and the engine's files (Shombith's PC, 2026-12-22).
    /// </summary>
    internal static class HostProcess
    {
        const string Variable = "AMOEBIUS_HOST_PID";

        /// <summary>How long the game gets to close in order (its session report is written then) before it is ended.</summary>
        static readonly TimeSpan Patience = TimeSpan.FromSeconds(15);

        /// <summary>The app this player belongs to has ended: the window closes at its next tick.</summary>
        public static volatile bool Gone;

        public static void Watch()
        {
            if (!int.TryParse(Environment.GetEnvironmentVariable(Variable), out int pid) || pid <= 0) return;
            new Thread(() =>
            {
                try
                {
                    using var host = Process.GetProcessById(pid);
                    host.WaitForExit();
                }
                catch (ArgumentException) { }              // it had ended before we looked
                catch (Exception e) { Console.WriteLine("[host] cannot watch process " + pid + ": " + e.Message); return; }
                Console.WriteLine($"[host] the app that opened this game (process {pid}) has closed: closing");
                Gone = true;
                Thread.Sleep(Patience);
                Process.GetCurrentProcess().Kill();
            }) { IsBackground = true, Name = "Host watch" }.Start();
        }
    }
}
