#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Game;
using CosmicShore.Gameplay;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// The DiagnosticsHUD <c>benchflag &lt;name&gt; on | off</c> console command: the run-time switches of performance
    /// changes that SHIPPED, by name, so a development build can A/B each one in place on the reference phone
    /// (<c>ab "benchflag membrane-cull off" "benchflag membrane-cull on" 20 6</c>) and a past win is re-checked on the
    /// hardware without a second build (Docs/perf/PHONE_BENCH.md). "on" is always the shipped state.
    ///
    /// A table, not reflection: every flag is a compiled reference the next session can follow
    /// (Docs/claude/AGENT_FIRST_ARCHITECTURE.md rule 4). A new win that keeps a static switch adds one row here.
    /// </summary>
    public static class BenchFlags
    {
        public const string CommandName = "benchflag";

        readonly struct Flag
        {
            public readonly string Win;
            public readonly Func<bool> Get;
            public readonly Action<bool> Set;
            public Flag(string win, Func<bool> get, Action<bool> set) { Win = win; Get = get; Set = set; }
        }

        static readonly Dictionary<string, Flag> s_flags = new(StringComparer.OrdinalIgnoreCase)
        {
            ["membrane-cull"] = new Flag("W6 (Docs/ProvenWin/WINS.md)",
                () => CapsuleMembrane.FrustumCull, v => CapsuleMembrane.FrustumCull = v),
            ["soliton-skip"] = new Flag("W7 (Docs/ProvenWin/WINS.md)",
                () => SolitonTunnelLensPass.SkipWhenUnseen, v => SolitonTunnelLensPass.SkipWhenUnseen = v),
            ["spindle-lod"] = new Flag("spindle LOD (Docs/SPINDLE_LOD.md)",
                () => !SpindleLodSystem.BenchAllNear, v => SpindleLodSystem.SetBenchAllNear(!v)),
        };

        /// <summary>The names, for the bench's job file checks and the usage line.</summary>
        public static IEnumerable<string> Names => s_flags.Keys.OrderBy(k => k, StringComparer.Ordinal);

        public static bool Has(string name) => name != null && s_flags.ContainsKey(name);

        public static string Handle(string[] args)
        {
            if (args is not { Length: > 0 }) return Usage();
            if (!s_flags.TryGetValue(args[0], out var flag)) return $"unknown flag '{args[0]}'. " + Usage();
            if (args.Length == 1) return $"{args[0]} is {(flag.Get() ? "on (shipped)" : "off")} - {flag.Win}";
            bool? on = args[1].ToLowerInvariant() switch { "on" => true, "off" => false, _ => null };
            if (on == null) return Usage();
            flag.Set(on.Value);
            return $"{args[0]} {(on.Value ? "on (shipped)" : "off")} - {flag.Win}";
        }

        /// <summary>Every flag back to its shipped state (the HUD going down, a scene change, the bench finishing).</summary>
        public static void RestoreAll()
        {
            foreach (var f in s_flags.Values)
                if (!f.Get()) f.Set(true);
        }

        static string Usage() => $"usage: benchflag <{string.Join(" | ", Names)}> [on | off]";
    }
}
#endif
