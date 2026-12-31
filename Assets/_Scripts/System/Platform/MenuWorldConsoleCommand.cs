// Diagnostics console command: how the world is drawn behind a menu window whose veil lets a little of it through.
// Open the Diagnostics overlay (Ctrl+D), then:
//
//   menuworld            say which way is in force, and why
//   menuworld still      one picture of it stands behind the window, on any GPU
//   menuworld live       draw it on every frame
//   menuworld auto       back to the GPU's own (a picture on a GPU built into the CPU)
//
// With the Arcade or the Hangar open:  ab "menuworld live" "menuworld still" 20 4     the GPU time between them
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>Registers and handles the <c>menuworld</c> diagnostics command.</summary>
    public static class MenuWorldConsoleCommand
    {
        public const string CommandName = "menuworld";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>menuworld [still|live|auto]</c>. Returns the overlay line.</summary>
        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "": break;
                case "still": GraphicsCuts.StillWorldOverride = true; break;
                case "live": GraphicsCuts.StillWorldOverride = false; break;
                case "auto": GraphicsCuts.StillWorldOverride = null; break;
                default: return $"menuworld: unknown '{sub}' - try: menuworld | menuworld still | menuworld live | menuworld auto";
            }

            string how = GraphicsCuts.StillsWorldBehindMenus ? "one picture" : "drawn live";
            string why = GraphicsCuts.StillWorldOverride.HasValue ? "forced from the console"
                : GraphicsCuts.BuiltInGpu ? "built-in GPU" : "graphics card";
            return $"menuworld: {how} behind a menu window ({why})";
        }
    }
}
