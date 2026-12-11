// The `quasistars` console command (editor and development builds): switch the quasicrystal flora's star shields on
// and off for this session, hold the field at one point of its loop to inspect or film it, and read what it is doing
// (Docs/ECOSYSTEM.md 37.12).
//
// It self-registers through DiagnosticsHUD.RegisterCommand, whose body is already
// #if UNITY_EDITOR || DEVELOPMENT_BUILD, so a release player registers nothing (Docs/CONDITIONAL_COMPILATION.md
// Pattern 1: the shell stays unguarded).
//
//   quasistars              what the field is doing now
//   quasistars on | off     force it on or off for this session, whatever the config asset says
//   quasistars auto         back to the config asset's switch, plus any colony whose own config asks for the stars
//                           (the Quasicrystal Lab cell's upper ring)
//   quasistars hold 0.25    pin the field a quarter of the way round its loop (a still)
//   quasistars run          let a held field run again
//   quasistars weight 0.5   gameplay's dial (QuasicrystalStarShields.RuntimeWeight), 0 to 1
//
// The easiest place to watch it alone is the Spawn Matrix toy, which grows one quasicrystal per element: `quasistars on`
// there arms the Time and Space plants (Mass keeps its own armour and Charge stays danger, by the armour law).
using System.Globalization;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Registers and handles the <c>quasistars</c> diagnostics command.</summary>
    public static class QuasicrystalStarShieldsConsoleCommand
    {
        public const string CommandName = "quasistars";

        const string Usage = "quasistars | quasistars on | off | auto | hold <0..1> | run | weight <0..1>";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>quasistars [on|off|auto|hold x|run|weight x]</c>. Returns the overlay line.</summary>
        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "":
                case "status":
                    break;
                case "on":
                    QuasicrystalStarShields.EnabledOverride = true;
                    break;
                case "off":
                    QuasicrystalStarShields.EnabledOverride = false;
                    break;
                case "auto":
                    QuasicrystalStarShields.EnabledOverride = null;
                    break;
                case "hold":
                    if (!TryNumber(args, out float phase)) return $"quasistars: hold needs a number 0..1 - try: {Usage}";
                    QuasicrystalStarShields.HoldPhase(phase);
                    break;
                case "run":
                    QuasicrystalStarShields.ReleasePhase();
                    break;
                case "weight":
                    if (!TryNumber(args, out float weight)) return $"quasistars: weight needs a number 0..1 - try: {Usage}";
                    QuasicrystalStarShields.RuntimeWeight = Mathf.Clamp01(weight);
                    break;
                default:
                    return $"quasistars: unknown '{sub}' - try: {Usage}";
            }
            return QuasicrystalStarShields.Describe();
        }

        static bool TryNumber(string[] args, out float value)
        {
            value = 0f;
            return args.Length > 1 &&
                   float.TryParse(args[1], NumberStyles.Float, CultureInfo.InvariantCulture, out value);
        }
    }
}
