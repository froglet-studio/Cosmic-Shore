// The `breathe` console command (editor and development builds): hold the breathing crystals still, set their
// pace for this session, and read what they are doing (Docs/ECOSYSTEM.md 37.15).
//
// It self-registers through DiagnosticsHUD.RegisterCommand, whose body is already
// #if UNITY_EDITOR || DEVELOPMENT_BUILD, so a release player registers nothing (Docs/CONDITIONAL_COMPILATION.md
// Pattern 1: the shell stays unguarded).
//
//   breathe              how many crystals, how far along, and whether the frame budget is holding
//   breathe on | off     breathe, or hold every grown crystal still, for this session
//   breathe auto         back to the config asset's switch and pace
//   breathe bud          every grown crystal tries to bud once, now (it otherwise buds every few loops)
//   breathe pace 2       timeline seconds per second (0.05 to 8); 1 is the baked pace
//   breathe weight 0.5   gameplay's dial (BreathingCrystals.RuntimeWeight), 0 to 1, on the pace
//
// A crystal held still keeps its place in the loop and carries on from there.
using System.Globalization;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    public static class BreathingCrystalConsoleCommand
    {
        public const string CommandName = "breathe";

        const string Usage = "breathe | breathe on | off | auto | pace <0.05..8> | weight <0..1> | bud";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        public static string Handle(string[] args)
        {
            string sub = args is { Length: > 0 } ? args[0].ToLowerInvariant() : string.Empty;
            switch (sub)
            {
                case "":
                case "status":
                    break;
                case "on":
                    BreathingCrystals.BreathingOverride = true;
                    break;
                case "off":
                    BreathingCrystals.BreathingOverride = false;
                    break;
                case "auto":
                    BreathingCrystals.BreathingOverride = null;
                    BreathingCrystals.PaceOverride = null;
                    break;
                case "pace":
                    if (!TryNumber(args, out float pace)) return $"breathe: pace needs a number - try: {Usage}";
                    BreathingCrystals.PaceOverride = Mathf.Clamp(pace, 0.05f, 8f);
                    break;
                case "bud":
                {
                    int born = BreathingCrystals.BudAll();
                    return born > 0
                        ? $"breathe: {born} crystal(s) budded."
                        : "breathe: nothing budded - a crystal buds only once grown, under its species' cap, with room beside it.";
                }
                case "weight":
                    if (!TryNumber(args, out float weight)) return $"breathe: weight needs a number 0..1 - try: {Usage}";
                    BreathingCrystals.RuntimeWeight = Mathf.Clamp01(weight);
                    break;
                default:
                    return $"breathe: unknown '{sub}' - try: {Usage}";
            }
            return BreathingCrystals.Describe();
        }

        static bool TryNumber(string[] args, out float value)
        {
            value = 0f;
            return args.Length > 1 &&
                   float.TryParse(args[1], NumberStyles.Float, CultureInfo.InvariantCulture, out value);
        }
    }
}
