// The harness's measuring program: each rung's lap, road and scenery as the shipped code lays them in a standard cell.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

public static class ScarabRallyRoadReport
{
    public const float Inner = 480f, Outer = 1080f;   // the scene's shell (courseInnerRadiusFallback, courseOuterRadius)

    public static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        string dump = args.Length == 2 && args[0] == "--dump" ? args[1] : null;
        for (int pass = 0; pass < 2; pass++)
        for (int intensity = 1; intensity <= 4; intensity++)
        {
            bool forge = pass == 1;
            if (forge && intensity == 1)
                Console.WriteLine($"Track Forge laps ({(ScarabRallyTrackForgeData.Confirmed ? "confirmed" : "NOT confirmed")}): {ScarabRallyTrackForgeData.RecipeLine}");
            var lap = ScarabRallyTrackForge.LapFor(intensity, Inner, Outer, forge);
            var parts = new List<ScarabRallyRoadPart>();
            var walls = new List<ScarabRallyWall>();
            ScarabRallyRoad.Lay(lap, parts, walls);
            var ruins = new List<SpearlineRuinPart>();
            var ruinLaid = new List<bool>();
            int ruinsRaw = 0, ruinsKept = 0;
            if (SpearlineRuins.ForIntensity(intensity).PerLap > 0)
            {
                ScarabRallyRuins.Lay(ScarabRallyCircuit.Rings(lap), intensity, null, ruins, new List<SpearlineRuinWheel>(), ruinLaid);
                foreach (bool b in ruinLaid) if (b) ruinsRaw++;
                ruinsKept = ScarabRallyScenery.KeepRuinsOffTheRoad(lap, Vector3.zero, ruins, ruinLaid);
            }
            var scenery = new List<SkimRaceSetPiecePart>();
            int pieces = ScarabRallyScenery.Lay(lap, ruins, ruinLaid, scenery);
            if (ruins.Count > 0) Console.WriteLine($"    ruins: {ruinsRaw} prisms laid by Spearline's rules, {ruinsKept} left off the road");

            float minR = float.MaxValue, maxR = 0f, tight = float.MaxValue;
            for (int i = 0; i < lap.Count; i++)
            {
                float r = lap.Points[i].magnitude;
                minR = Mathf.Min(minR, r); maxR = Mathf.Max(maxR, r);
                tight = Mathf.Min(tight, lap.Radius[i]);
            }
            var roles = new Dictionary<int, int>();
            foreach (var p in parts) { roles.TryGetValue(p.Role, out int n); roles[p.Role] = n + 1; }
            int blue = 0, danger = 0;
            foreach (var s in scenery) { if (s.Domain == Domains.Blue) blue++; if (s.Kind == PrismKind.Danger) danger++; }
            int straight = 0, berm = 0;
            for (int i = 0; i < lap.Count; i++)
            {
                if (lap.TurnSign[i] == 0) straight++;
                else if (lap.Radius[i] <= ScarabRallyRoad.BermBelow) berm++;
            }
            Console.WriteLine($"{(forge ? "TF" : "I")}{intensity}: lap {lap.Length:F0} u, {lap.RingSamples.Length} rings every {lap.Spacing:F0} u x " +
                $"{ScarabRallyCircuit.Laps(intensity)} laps = {ScarabRallyCircuit.RingsPerLap(intensity) * ScarabRallyCircuit.Laps(intensity)} rings, " +
                $"half width {lap.HalfWidth:F0}, shell {minR:F0}-{maxR:F0}, tightest bend {tight:F0} u, " +
                $"{100 * straight / lap.Count}% straight, {100 * berm / lap.Count}% in a bend under {ScarabRallyRoad.BermBelow:F0} u");
            Console.WriteLine($"    road {parts.Count} prisms (kerb {Get(roles, ScarabRallyRoad.Kerb)}, chevron {Get(roles, ScarabRallyRoad.Chevron)}, " +
                $"berm {Get(roles, ScarabRallyRoad.Berm)}, wall {Get(roles, ScarabRallyRoad.Wall)}), {walls.Count} juke walls; " +
                $"scenery {scenery.Count} prisms in {pieces} pieces, {(scenery.Count == 0 ? 0 : 100 * blue / scenery.Count)}% Blue, {danger} danger");
            if (dump == null) continue;
            using var w = new StreamWriter(Path.Combine(dump, $"{(forge ? "TF" : "I")}{intensity}.csv"));
            w.WriteLine("what,x,y,z,fx,fy,fz,sx,sy,sz,domain,kind,role");
            for (int i = 0; i < lap.Count; i++) Row(w, "line", lap.Points[i], lap.Tangents[i], Vector3.zero, 0, 0, 0);
            foreach (int s in lap.RingSamples)
                Row(w, "ring", lap.Points[s], lap.Tangents[s], Vector3.one * ScarabRallyCourse.RingRadiusForIntensity(intensity), 0, 0, 0);
            foreach (var p in parts) Row(w, "road", p.Position, p.Forward, p.Scale, (int)p.Domain, (int)p.Kind, p.Role);
            for (int i = 0; i < ruins.Count; i++)
                if (ruinLaid[i]) Row(w, "ruin", ruins[i].Position, ruins[i].Forward, ruins[i].Scale, 0, 0, ruins[i].Leg);
            foreach (var p in scenery) Row(w, "scenery", p.Position, p.Forward, p.Scale, (int)p.Domain, (int)p.Kind, (int)p.Shape);
        }
        return 0;
    }

    static int Get(Dictionary<int, int> d, int k) => d.TryGetValue(k, out int n) ? n : 0;

    static void Row(StreamWriter w, string what, Vector3 p, Vector3 f, Vector3 s, int domain, int kind, int role) =>
        w.WriteLine(string.Join(",", what, p.x.ToString("F1"), p.y.ToString("F1"), p.z.ToString("F1"), f.x.ToString("F3"),
            f.y.ToString("F3"), f.z.ToString("F3"), s.x.ToString("F1"), s.y.ToString("F1"), s.z.ToString("F1"), domain, kind, role));
}
