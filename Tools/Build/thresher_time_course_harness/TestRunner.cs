// Runs every [Test] of the compiled SHIPPED Thresher Time tests (ThresherTimeCourseTests, ThresherBelfryTests,
// ThresherTimeRuinsTests) by reflection, once per [Values] case, and prints a pass / fail line per case. Exit 0 = none
// failed and at least one passed. The course tests read Thresher.prefab, ThresherConfig.asset and VesselTransformer.cs by
// repo-relative path, so run_tests.sh runs this from the repo root.
using System;
using System.Globalization;
using System.Linq;
using System.Reflection;

public static class TestRunner
{
    public static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        int pass = 0, fail = 0, inconclusive = 0;
        var asm = Assembly.GetExecutingAssembly();
        foreach (var type in asm.GetTypes().Where(t => t.Namespace == "CosmicShore.Tests").OrderBy(t => t.Name))
            foreach (var m in type.GetMethods().Where(m => m.GetCustomAttribute<NUnit.Framework.TestAttribute>() != null))
            {
                var ps = m.GetParameters();
                var cases = ps.Length == 0
                    ? new[] { new object[0] }
                    : ps[0].GetCustomAttribute<NUnit.Framework.ValuesAttribute>().Values.Select(v => new[] { v }).ToArray();
                foreach (var args1 in cases)
                {
                    string name = $"{type.Name}.{m.Name}" + (args1.Length > 0 ? $"({args1[0]})" : "");
                    try { m.Invoke(Activator.CreateInstance(type), args1); pass++; Console.WriteLine($"PASS {name}"); }
                    catch (TargetInvocationException e) when (e.InnerException is NUnit.Framework.InconclusiveException)
                    {
                        inconclusive++;
                        Console.WriteLine($"INCONCLUSIVE {name}: {e.InnerException.Message}");
                    }
                    catch (TargetInvocationException e) { fail++; Console.WriteLine($"FAIL {name}: {e.InnerException?.Message}"); }
                }
            }
        Console.WriteLine($"{pass} passed, {fail} failed, {inconclusive} inconclusive");
        return fail == 0 && pass > 0 ? 0 : 1;
    }
}
