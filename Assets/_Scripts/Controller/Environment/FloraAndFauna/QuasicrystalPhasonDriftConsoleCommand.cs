// The `quasiphason` console command (editor and development builds): switch the quasicrystal flora's phason drift on
// and off for this session, pin the window at one point of its path, and read what it is doing
// (Docs/ECOSYSTEM.md 37.13).
//
// It self-registers through DiagnosticsHUD.RegisterCommand, whose body is already
// #if UNITY_EDITOR || DEVELOPMENT_BUILD, so a release player registers nothing (Docs/CONDITIONAL_COMPILATION.md
// Pattern 1: the shell stays unguarded).
//
//   quasiphason              where the window is and what the sweep has done
//   quasiphason on | off     force the drift on or off for this session, whatever the config asset says
//   quasiphason auto         back to the config asset's switch, plus any colony whose own config asks for the drift
//                            (the Quasicrystal Lab cell's upper ring). After an `on`, every colony stays with the
//                            window until an `off` has walked it home: none is dropped from a window that is away.
//   quasiphason hold 0.25    walk the window to a quarter of the way round its path and keep it there
//   quasiphason run          let a held window drift again
//   quasiphason weight 0.5   gameplay's dial (QuasicrystalPhasonDrift.RuntimeWeight), 0 to 1, on the radius
//
// Nothing here jumps: on, off, hold and weight all move the window at its bounded step per sweep, so `off` takes
// the structure home over a minute or so instead of dissolving a twentieth of it at once.
using System.Globalization;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Registers and handles the <c>quasiphason</c> diagnostics command.</summary>
    public static class QuasicrystalPhasonDriftConsoleCommand
    {
        public const string CommandName = "quasiphason";

        const string Usage = "quasiphason | quasiphason on | off | auto | hold <0..1> | run | weight <0..1>";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>quasiphason [on|off|auto|hold x|run|weight x]</c>. Returns the overlay line.</summary>
        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "":
                case "status":
                    break;
                case "on":
                    QuasicrystalPhasonDrift.EnabledOverride = true;
                    break;
                case "off":
                    QuasicrystalPhasonDrift.EnabledOverride = false;
                    break;
                case "auto":
                    QuasicrystalPhasonDrift.EnabledOverride = null;
                    break;
                case "hold":
                    if (!TryNumber(args, out float phase)) return $"quasiphason: hold needs a number 0..1 - try: {Usage}";
                    QuasicrystalPhasonDrift.HoldPhase(phase);
                    break;
                case "run":
                    QuasicrystalPhasonDrift.ReleasePhase();
                    break;
                case "weight":
                    if (!TryNumber(args, out float weight)) return $"quasiphason: weight needs a number 0..1 - try: {Usage}";
                    QuasicrystalPhasonDrift.RuntimeWeight = Mathf.Clamp01(weight);
                    break;
                default:
                    return $"quasiphason: unknown '{sub}' - try: {Usage}";
            }
            return QuasicrystalPhasonDrift.Describe();
        }

        static bool TryNumber(string[] args, out float value)
        {
            value = 0f;
            return args.Length > 1 &&
                   float.TryParse(args[1], NumberStyles.Float, CultureInfo.InvariantCulture, out value);
        }
    }
}
