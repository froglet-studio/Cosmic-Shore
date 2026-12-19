#if UNITY_EDITOR || DEVELOPMENT_BUILD
// The `fidelity` console command: play one setup of one card from the real launch panel to the end screen and write
// what the panel showed, what was launched, what the match seated and what the end screen reported.
//
// WHY A CONSOLE LINE: it is the one surface that works in the editor's diagnostics HUD, a development build and a
// scripted headless Amoebius run (`do console fidelity ...` on the control port; Tools/Launch/realplay_amoebius.py).
// The Unity mode smoke test does not use it: it ticks the same RealPlayRun from the editor.
//
// EDITOR AND DEVELOPMENT BUILDS ONLY, the whole file (Docs/CONDITIONAL_COMPILATION.md Pattern 2): the run it starts
// hands the pilot's hull to the AI through PilotControl, which is compiled out of release builds for fair play, and
// DiagnosticsHUD's command registry does not exist there either.
//
//   fidelity                              the run in progress, or the last one's outcome
//   fidelity stop                         end the run in progress; what it read so far is still written
//   fidelity <Mode> default <out.json>    open the card, touch nothing, press Start
//   fidelity <Mode> <seed> <out.json>     that many seeded presses on the panel first
//       then any of:  rematch   steps=<n>   scale=<timeScale>   budget=<game seconds>   end=<0|1>
//                     racebudget=<game seconds>
//   budget is how long the match may take to end by itself. After it the run raises the game's turn-end event, so
//   the end screen is still read (the result counts the raises); end=0 stops the run there instead.
//   A race is never ended that way (a turn end nobody finished restarts it): it gets the longer of budget and
//   racebudget to finish by itself.
using System;
using System.Globalization;
using CosmicShore.Data;
using CosmicShore.Utility.PerformanceBenchmark;
using UnityEngine;

namespace CosmicShore.RealPlay
{
    /// <summary>Registers and handles the <c>fidelity</c> diagnostics command.</summary>
    public static class RealPlayConsoleCommand
    {
        public const string CommandName = "fidelity";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => DiagnosticsHUD.RegisterCommand(CommandName, Handle);

        /// <summary>Handles <c>fidelity [Mode default|seed out.json [rematch] [steps=n] [scale=x] [budget=s] [end=0|1] [racebudget=s]]</c>.</summary>
        public static string Handle(string[] args)
        {
            if (args == null || args.Length == 0) return RealPlayHost.Status;
            if (args.Length == 1 && args[0].Equals("stop", StringComparison.OrdinalIgnoreCase))
                return RealPlayHost.Stop("stopped from outside (the runner's own time limit)") ? "stopping" : "idle";
            if (args.Length < 3) return "usage: fidelity <Mode> <default|seed> <out.json> [rematch] [steps=n] [scale=x] [budget=s] [end=0|1] [racebudget=s]";
            if (!Enum.TryParse(args[0], true, out GameModes mode)) return $"no mode '{args[0]}'";

            var options = new RealPlayOptions();
            if (!args[1].Equals("default", StringComparison.OrdinalIgnoreCase))
            {
                if (!int.TryParse(args[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out options.seed))
                    return $"'{args[1]}' is neither 'default' nor a seed";
                options.setup = "random";
            }
            for (int i = 3; i < args.Length; i++)
            {
                string a = args[i];
                if (a.Equals("rematch", StringComparison.OrdinalIgnoreCase)) options.rematch = true;
                else if (a.StartsWith("steps=", StringComparison.OrdinalIgnoreCase) && int.TryParse(a.Substring(6), out int steps)) options.steps = steps;
                else if (a.StartsWith("scale=", StringComparison.OrdinalIgnoreCase) &&
                         float.TryParse(a.Substring(6), NumberStyles.Float, CultureInfo.InvariantCulture, out float scale)) options.timeScale = scale;
                else if (a.StartsWith("budget=", StringComparison.OrdinalIgnoreCase) &&
                         float.TryParse(a.Substring(7), NumberStyles.Float, CultureInfo.InvariantCulture, out float budget)) options.matchBudgetSeconds = budget;
                else if (a.StartsWith("racebudget=", StringComparison.OrdinalIgnoreCase) &&
                         float.TryParse(a.Substring(11), NumberStyles.Float, CultureInfo.InvariantCulture, out float raceBudget)) options.raceBudgetSeconds = raceBudget;
                else if (a.Equals("end=0", StringComparison.OrdinalIgnoreCase)) options.endMatchAtBudget = false;
                else if (a.Equals("end=1", StringComparison.OrdinalIgnoreCase)) options.endMatchAtBudget = true;
                else return $"unknown option '{a}'";
            }
            return RealPlayHost.Begin(mode, options, args[2], out string refusal) ? RealPlayHost.Status : refusal;
        }
    }
}
#endif
