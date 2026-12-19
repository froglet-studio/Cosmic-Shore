// Runs every [Test] of the compiled SHIPPED SerpentWallEdgePoolTests and SerpentWallStealPlannerTests by reflection (a
// pass/fail line per test; exit 0 = all passed), or with --bench times the old whole-wall steps against the batched
// ones on a big wall. Reads the shipped C#, never a copy.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using System.Reflection;
using CosmicShore.Gameplay;
using UnityEngine;

public static class Runner
{
    public static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        if (args.Length > 0 && args[0] == "--bench") { Bench(args.Length > 1 ? int.Parse(args[1]) : 30); return 0; }

        int pass = 0, fail = 0;
        var asm = Assembly.GetExecutingAssembly();
        foreach (var type in asm.GetTypes().Where(t => t.Namespace == "CosmicShore.Tests").OrderBy(t => t.Name))
            foreach (var m in type.GetMethods().Where(m => m.GetCustomAttribute<NUnit.Framework.TestAttribute>() != null))
            {
                try { m.Invoke(Activator.CreateInstance(type), null); pass++; Console.WriteLine($"PASS {type.Name}.{m.Name}"); }
                catch (TargetInvocationException e) { fail++; Console.WriteLine($"FAIL {type.Name}.{m.Name}: {e.InnerException?.Message}"); }
            }
        Console.WriteLine($"{pass} passed, {fail} failed");
        return fail == 0 && pass > 0 ? 0 : 1;
    }

    /// <summary>A solid wall of (2h+1)^2 bricks with a trail running off its right edge: one sweep's planning and
    /// one landing's closure check, the old whole-wall way against the pool's batch.</summary>
    static void Bench(int h)
    {
        const float pitch = 15f, radius = 40f;
        var pool = new SerpentWallEdgePool();
        pool.Reset(3);
        for (int x = -h; x <= h; x++)
        for (int y = -h; y <= h; y++)
        {
            var s = new Vector2Int(x, y);
            pool.Fill(s);
            pool.Land(s);
        }
        var trail = new List<Vector3>();
        for (int k = 1; k <= 40; k++) trail.Add(new Vector3((h + k) * pitch, 2f, 1f));
        var claims = new List<SerpentWallStealPlanner.Claim>();
        var planner = new SerpentWallStealPlanner();
        var batch = new List<Vector2Int>();
        var edge = new List<Vector2Int>();
        const int reps = 200;

        var sw = Stopwatch.StartNew();
        for (int r = 0; r < reps; r++) planner.Plan(pool.Filled, trail, pitch, radius, 48, 4, claims);
        double oldPlan = sw.Elapsed.TotalMilliseconds / reps;
        int oldClaims = claims.Count;

        var hot = pool.ChunkOf(new Vector2Int(h + 1, 0));
        sw.Restart();
        for (int r = 0; r < reps; r++)
        {
            pool.WakeNear(new Vector2(h + 1, 0), radius / pitch);
            pool.NextBatch(3, 1, batch);
            int total = 0;
            foreach (var c in batch)
            {
                pool.EdgesIn(c, edge);
                total += planner.PlanFromEdge(pool.Filled, edge, trail, pitch, radius, 48 - total, 4, claims);
            }
        }
        double newPlan = sw.Elapsed.TotalMilliseconds / reps;

        // The old Lockdown pass, run on EVERY landing: every brick's four cells into a set, four lookups each.
        var cells = new HashSet<Vector2Int>();
        sw.Restart();
        for (int r = 0; r < reps; r++)
        {
            cells.Clear();
            foreach (var s in pool.Filled)
                for (int dx = -1; dx <= 0; dx++)
                for (int dy = -1; dy <= 0; dy++)
                    cells.Add(new Vector2Int(s.x + dx, s.y + dy));
            int closed = 0;
            foreach (var c in cells)
                if (pool.IsStanding(c) && pool.IsStanding(new Vector2Int(c.x + 1, c.y)) &&
                    pool.IsStanding(new Vector2Int(c.x + 1, c.y + 1)) && pool.IsStanding(new Vector2Int(c.x, c.y + 1)))
                    closed++;
        }
        double oldLock = sw.Elapsed.TotalMilliseconds / reps;

        var probe = new Vector2Int(h + 1, 0);
        sw.Restart();
        for (int r = 0; r < reps; r++)
        {
            pool.Fill(probe);
            pool.Land(probe);
            pool.Unfill(probe);
        }
        double newLock = sw.Elapsed.TotalMilliseconds / reps;

        Console.WriteLine($"wall {pool.Filled.Count} bricks, edge {pool.EdgeCount} sites in {pool.ChunkCount} chunks");
        Console.WriteLine($"plan one sweep:     whole edge {oldPlan:F3} ms ({oldClaims} claims)  |  4-chunk batch {newPlan:F3} ms");
        Console.WriteLine($"closure per landing: whole-wall scan {oldLock:F3} ms  |  pool (fill+land+lose) {newLock * 1000:F2} us");
    }
}
