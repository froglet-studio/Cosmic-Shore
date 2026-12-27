// The `sky` console command (editor and development builds): whether the procedural sky is drawn live or once into a
// cubemap (SkyCubeBake) on this device, and a switch to compare the two:
//
//   sky          what is drawn now, and why
//   sky once     draw it once, on any GPU
//   sky live     draw it on every frame
//   sky auto     back to the quality preset's choice
//
//   ab "sky live" "sky once" 20 4     the GPU time between them, measured side by side
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>Registers and handles the <c>sky</c> diagnostics command.</summary>
    public static class SkyOnceConsoleCommand
    {
        public const string CommandName = "sky";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>sky [once|live|auto]</c>. Returns the overlay line.</summary>
        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "": return Summary();
                case "once": GraphicsCuts.SkyOnceOverride = true; break;
                case "live": GraphicsCuts.SkyOnceOverride = false; break;
                case "auto": GraphicsCuts.SkyOnceOverride = null; break;
                default: return $"sky: unknown '{sub}' - try: sky | sky once | sky live | sky auto";
            }
            PlatformRenderApplier.ApplySkybox();
            return Summary();
        }

        static string Summary()
        {
            string drawn = SkyCubeBake.IsShown(RenderSettings.skybox) ? "drawn once (cubemap)" : "drawn live";
            string asked = GraphicsCuts.DrawsSkyOnce ? "once" : "live";
            string why = GraphicsCuts.SkyOnceOverride.HasValue ? "forced from the console"
                : GraphicsCuts.BuiltInGpu ? $"built-in GPU, preset {GraphicsCuts.Preset}" : "graphics card";
            return $"sky: {drawn}; asked for {asked} ({why})";
        }
    }
}
