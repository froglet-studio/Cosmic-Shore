// The `quasicages` console command (editor and development builds): read what the quasicrystal flora's cage
// breath is doing, and switch its hops on and off for this session (Docs/ECOSYSTEM.md 37.17).
//
// It self-registers through DiagnosticsHUD.RegisterCommand, whose body is already
// #if UNITY_EDITOR || DEVELOPMENT_BUILD, so a release player registers nothing (Docs/CONDITIONAL_COMPILATION.md
// Pattern 1: the shell stays unguarded).
//
//   quasicages              colonies, plants, struts, complete cages, hops out and made, state changes
//   quasicages on | off     force the hops on or off for this session, whatever the config asset says.
//                           Off stops new hops and lets every hop that is out come home; the cages go on
//                           deciding the states, so this is how to look at the states on a lattice at rest.
//   quasicages auto         back to the config asset's switch
//   quasicages glide on|off whether a gliding strut's box and shell follow its picture for vessels (37.18; on by
//                           default). Off puts them at the destination from the first frame, as before
//                           2026-12-13, so the two can be flown side by side.
//
// Only colonies whose own config asks for the cage breath are here (the Quasicrystal Lab cell's upper ring).
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Registers and handles the <c>quasicages</c> diagnostics command.</summary>
    public static class QuasicrystalCageBreathConsoleCommand
    {
        public const string CommandName = "quasicages";

        const string Usage = "quasicages | quasicages on | off | auto | glide on | glide off";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>quasicages [on|off|auto]</c>. Returns the overlay line.</summary>
        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "":
                case "status":
                    break;
                case "on":
                    QuasicrystalCageBreath.HopsOverride = true;
                    break;
                case "off":
                    QuasicrystalCageBreath.HopsOverride = false;
                    break;
                case "auto":
                    QuasicrystalCageBreath.HopsOverride = null;
                    break;
                case "glide":
                    string to = args.Length > 1 ? args[1].ToLowerInvariant() : string.Empty;
                    if (to == "on") PrismContactGlide.Enabled = true;
                    else if (to == "off")
                    {
                        PrismContactGlide.Enabled = false;
                        PrismContactGlide.EndAll();
                    }
                    else if (to != string.Empty) return $"quasicages: unknown glide '{to}' - try: {Usage}";
                    return $"quasicages glide: vessels meet gliding struts {(PrismContactGlide.Enabled ? "where they are drawn" : "at their destination")}, " +
                           $"{PrismContactGlide.GlidingCount} gliding now";
                default:
                    return $"quasicages: unknown '{sub}' - try: {Usage}";
            }
            return QuasicrystalCageBreath.Describe();
        }
    }
}
