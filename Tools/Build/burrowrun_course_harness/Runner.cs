// Runs every [Test] of the compiled SHIPPED Burrow Run course tests (BurrowRunCourseTests) by reflection. Exit 0 = all
// passed. --sweep prints the hop-chain ladder per rung over 200 seeds and a race-clock model of two pilots: one who
// chains every link (rhythm), one who never does (cold: every link past the cold reach is flown up to it).
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Reflection;
using CosmicShore.Gameplay;
using UnityEngine;

public static class Runner
{
    const float Inner = 480f, Outer = 1080f, Cruise = 55f, HopSpeed = 1100f, Cooldown = 0.6f;

    public static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        if (args.Length > 0 && args[0] == "--sweep") { Sweep(); return 0; }
        if (args.Length > 0 && args[0] == "--ruins") { Ruins(); return 0; }
        int pass = 0, fail = 0;
        foreach (var type in Assembly.GetExecutingAssembly().GetTypes().Where(t => t.Namespace == "CosmicShore.Tests").OrderBy(t => t.Name))
            foreach (var m in type.GetMethods().Where(m => m.GetCustomAttribute<NUnit.Framework.TestAttribute>() != null))
            {
                try { m.Invoke(Activator.CreateInstance(type), null); pass++; Console.WriteLine($"PASS {type.Name}.{m.Name}"); }
                catch (TargetInvocationException e) { fail++; Console.WriteLine($"FAIL {type.Name}.{m.Name}: {e.InnerException?.Message}"); }
            }
        Console.WriteLine($"{pass} passed, {fail} failed");
        return fail == 0 && pass > 0 ? 0 : 1;
    }

    static void Sweep()
    {
        var lap = new List<RaceGate>();
        for (int intensity = 1; intensity <= 4; intensity++)
        {
            var s = BurrowRunCourse.ForIntensity(intensity);
            float cold = s.HopReach;
            var rhythm = new List<float>(); var coldT = new List<float>(); var links = new List<float>(); var gaps = new List<float>(); var aims = new List<float>();
            for (int seed = 1; seed <= 200; seed++)
            {
                BurrowRunCourse.Generate(seed, s, 8, Inner, Outer, Vector3.up, lap);
                var fw = BurrowRunCourse.ChainsFor(8, s.Chains); var rv = (int[])fw.Clone(); Array.Reverse(rv);
                var chains = Agrees(lap, fw) ? fw : rv;
                float tr = 0f, tc = 0f;
                for (int i = 0; i < 8; i++)
                {
                    int next = (i + 1) % 8;
                    Vector3 exit = JewelWaspRingHop.ExitPoint(lap[i].Position, lap[i].Axis, BurrowRunCourse.ExitDistance);
                    float d = Vector3.Distance(exit, lap[next].Position);
                    if (BurrowRunCourse.StartsAChain(chains, next))
                    {
                        // a U-turn: fly from the exit to the line-up spot (straight distance x 1.3 for the turn), hop cold
                        Vector3 spot = lap[next].Position - lap[next].Axis * (0.9f * cold);
                        float fly = Vector3.Distance(exit, spot) * 1.3f / Cruise + 0.9f * cold / HopSpeed;
                        tr += fly; tc += fly; gaps.Add(d);
                        continue;
                    }
                    links.Add(d);
                    aims.Add(Vector3.Angle(lap[i].Axis, lap[next].Position - exit));
                    tr += d / HopSpeed;
                    float flyUp = Math.Max(0f, d - 0.9f * cold);
                    tc += flyUp / Cruise + Math.Min(d, 0.9f * cold) / HopSpeed + (intensity == 1 ? Cooldown : 0f);
                }
                rhythm.Add(tr); coldT.Add(tc);
            }
            Console.WriteLine($"I{intensity} chains {string.Join("+", s.Chains)}  cold reach {cold:F0} u, longest {BurrowRunCourse.LongestReach(s):F0} u");
            Console.WriteLine($"   links {links.Min():F0}-{links.Max():F0} u (mean {links.Average():F0}), gaps {gaps.Min():F0}-{gaps.Max():F0} u, chained aim {aims.Min():F0}-{aims.Max():F0} deg (mean {aims.Average():F0}; hop cone {BurrowRunCourse.AimDegrees:F0})");
            Console.WriteLine($"   lap clock (model, cruise {Cruise} u/s): rhythm {rhythm.Average():F1} s, cold {coldT.Average():F1} s  -> the chain is worth {(coldT.Average() - rhythm.Average()):F1} s a lap ({100f * (coldT.Average() / rhythm.Average() - 1f):F0}%)");
        }
    }

    /// <summary>Spearline's I4 ruins on this lap, per seed: ruins standing and prisms (BURROWRUN.md section 4a).</summary>
    static void Ruins()
    {
        var lap = new List<RaceGate>(); var parts = new List<SpearlineRuinPart>(); var wheels = new List<SpearlineRuinWheel>();
        var ruins = new List<int>(); var prisms = new List<int>();
        foreach (int seed in new[] { 1, 2, 3, 7, 11, 23, 42, 101, 102, 103 })
        {
            BurrowRunCourse.Generate(seed, BurrowRunCourse.ForIntensity(4), 8, Inner, Outer, Vector3.up, lap);
            parts.Clear(); wheels.Clear();
            SpearlineRuins.Lay(lap, SpearlineRuins.ForIntensity(4), parts, wheels);
            int legs = parts.Select(p => p.Leg).Distinct().Count();
            ruins.Add(legs); prisms.Add(parts.Count);
            Console.WriteLine($"seed {seed}: {legs} ruins, {parts.Count} prisms, {wheels.Count} wheels");
        }
        Console.WriteLine($"ruins {ruins.Min()}-{ruins.Max()} mean {ruins.Average():F1}; prisms {prisms.Min()}-{prisms.Max()} mean {prisms.Average():F0}");
    }

    static bool Agrees(List<RaceGate> lap, int[] chains)
    {
        for (int i = 0; i < lap.Count; i++)
        {
            if (BurrowRunCourse.StartsAChain(chains, i)) continue;
            var back = (lap[i].Position - lap[(i - 1 + lap.Count) % lap.Count].Position).normalized;
            if (Vector3.Angle(back, lap[i].Axis) > 0.5f) return false;
        }
        return true;
    }
}
