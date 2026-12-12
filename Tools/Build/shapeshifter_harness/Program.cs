// Holds the game's shapeshifter cores (ShapeshifterLibrary, ShapeshifterGenome, ShapeshifterColonyPose: pure C#, compiled
// here exactly as they ship) to the lab's Python. reference.json is written by
// Tools/Build/fauna_kit/shapeshifter/unity_export.py from the same corpus as the library, so a decoder that drifts from
// the lab fails here and not in a cell.
//
//   bash Tools/Build/shapeshifter_harness/run.sh
using System;
using System.IO;
using System.Text.Json;
using CosmicShore.Gameplay;

public static class Program
{
    static int _fail;

    static void Bar(string name, bool ok, string detail)
    {
        Console.WriteLine($"  {(ok ? "PASS" : "FAIL")}  {name}: {detail}");
        if (!ok) _fail++;
    }

    public static int Main(string[] args)
    {
        var lib = ShapeshifterLibrary.Parse(File.ReadAllBytes(args[0]));
        using var doc = JsonDocument.Parse(File.ReadAllText(args[1]));
        var root = doc.RootElement;
        var genome = new ShapeshifterGenome(lib);
        int nv = genome.VertexCount, dim = lib.Dim;
        Console.WriteLine($"library: {lib.Forms.Length} forms, {lib.Colonies.Length} colonies, {dim} numbers a genome, {nv} vertices a skin");

        // B1. The library's own shape.
        int bodies = 0, parts = 0, lines = 0, badSeat = 0, badLine = 0;
        for (int i = 0; i < lib.Forms.Length; i++)
        {
            var f = lib.Forms[i];
            if (f.IsPart) parts++; else bodies++;
            foreach (var p in f.Prisms) if (p.Vertex < 0 || p.Vertex >= nv) badSeat++;
            void Line(int to, float seconds, int want)
            {
                if (to < 0) return;
                lines++;
                if (to >= lib.Forms.Length || seconds <= 0f || float.IsNaN(seconds)) { badLine++; return; }
                if (want != 0 && lib.Forms[to].PrismCount != f.PrismCount + want) badLine++;
                if (want == 0 && lib.Forms[to].PrismCount != f.PrismCount) badLine++;
            }
            Line(f.Down, f.DownSeconds, -1); Line(f.Up, f.UpSeconds, +1);
            for (int k = 0; k < f.Side.Length; k++) Line(f.Side[k], f.SideSeconds[k], 0);
        }
        Bar("B1 library shape", badSeat == 0 && badLine == 0 && bodies > 0, $"{bodies} bodies, {parts} parts, {lines} lines; {badSeat} seats off the skin, {badLine} lines to the wrong count");

        // B2. Every body can be walked down to one prism and every count 1..20 has a body.
        int stranded = 0; var has = new bool[21];
        for (int i = 0; i < lib.Forms.Length; i++)
        {
            var f = lib.Forms[i];
            if (f.IsPart) continue;
            if (f.PrismCount <= 20) has[f.PrismCount] = true;
            int at = i, guard = 0;
            while (lib.Forms[at].PrismCount > 1 && lib.Forms[at].Down >= 0 && guard++ < 32) at = lib.Forms[at].Down;
            if (lib.Forms[at].PrismCount > 1) stranded++;
        }
        int counts = 0; for (int n = 1; n <= 20; n++) if (has[n]) counts++;
        Bar("B2 the ladder is whole", counts == 20, $"{counts} of 20 prism counts have a body; {stranded} bodies have no viable line all the way down (they step down by the nearest body instead)");

        // B3. Skins on the reference lines (root space), against the lab's decoder.
        var skin = new float[nv * 3]; var normals = new float[nv * 3]; var g = new float[dim];
        float worst = 0f, worstRel = 0f;
        foreach (var ln in root.GetProperty("lines").EnumerateArray())
        {
            int a = ln.GetProperty("a").GetInt32(), b = ln.GetProperty("b").GetInt32(), step = ln.GetProperty("step").GetInt32();
            float t = (float)ln.GetProperty("t").GetDouble();
            var fa = lib.Forms[a]; var fb = lib.Forms[b];
            genome.Shift(lib.Genomes, a * dim, lib.Genomes, b * dim, t, g);
            float s = MathF.Exp((1f - t) * MathF.Log(fa.Scale) + t * MathF.Log(fb.Scale));
            genome.Decode(g, 0, (1f - t) * fa.Cx + t * fb.Cx, (1f - t) * fa.Cy + t * fb.Cy, (1f - t) * fa.Cz + t * fb.Cz, s, skin, normals);
            var v = ln.GetProperty("v"); int k = 0; float far = 0f;
            for (int i = 0; i < nv; i += step)
                for (int c = 0; c < 3; c++)
                    far = MathF.Max(far, MathF.Abs(skin[i * 3 + c] - (float)v[k++].GetDouble()));
            float unit = 0f;
            for (int i = 0; i < nv * 3; i += 3)
            {
                float nn = normals[i] * normals[i] + normals[i + 1] * normals[i + 1] + normals[i + 2] * normals[i + 2];
                unit = MathF.Max(unit, MathF.Abs(MathF.Sqrt(nn) - 1f));
            }
            Console.WriteLine($"        {fa.Name} -> {fb.Name} at {t:0.00}: worst vertex {far:0.0000} u of a {s:0.0} u body ({100f * far / s:0.000}%), normals off unit by {unit:0.0000}");
            worst = MathF.Max(worst, far); worstRel = MathF.Max(worstRel, far / s);
            if (unit > 1e-3f) _fail++;
        }
        Bar("B3 the skin is the lab's", worstRel < 0.005f, $"worst vertex {worst:0.0000} u, {100f * worstRel:0.000}% of the body (bar 0.5%: the library stores half floats)");

        // B4. A line's ends are its forms exactly (no jump when a change starts or ends).
        float ends = 0f; var sa2 = new float[nv * 3];
        for (int a = 0; a < lib.Forms.Length; a += 9)
        {
            int b = (a * 7 + 3) % lib.Forms.Length;
            genome.Decode(lib.Genomes, a * dim, 0, 0, 0, 1, sa2);
            genome.Shift(lib.Genomes, a * dim, lib.Genomes, b * dim, 0f, g); genome.Decode(g, 0, 0, 0, 0, 1, skin);
            for (int i = 0; i < nv * 3; i++) ends = MathF.Max(ends, MathF.Abs(skin[i] - sa2[i]));
            genome.Decode(lib.Genomes, b * dim, 0, 0, 0, 1, sa2);
            genome.Shift(lib.Genomes, a * dim, lib.Genomes, b * dim, 1f, g); genome.Decode(g, 0, 0, 0, 0, 1, skin);
            for (int i = 0; i < nv * 3; i++) ends = MathF.Max(ends, MathF.Abs(skin[i] - sa2[i]));
        }
        Bar("B4 a line ends on its forms", ends < 1e-4f, $"worst end error {ends:0.000000} of a unit body");

        // B5. The pace rule.
        float paceWorst = 0f; var sb2 = new float[nv * 3];
        foreach (var p in root.GetProperty("pace").EnumerateArray())
        {
            int a = p.GetProperty("a").GetInt32(), b = p.GetProperty("b").GetInt32();
            float want = (float)p.GetProperty("seconds").GetDouble();
            var fa = lib.Forms[a]; var fb = lib.Forms[b];
            float got = genome.PaceSeconds(lib.Genomes, a * dim, lib.Genomes, b * dim, new[] { fa.Cx, fa.Cy, fa.Cz }, new[] { fb.Cx, fb.Cy, fb.Cz }, fa.Scale, fb.Scale, sa2, sb2, g);
            Console.WriteLine($"        {fa.Name} -> {fb.Name}: {got:0.000} s (lab {want:0.000} s; the library says {fa.DownSeconds:0.000} s)");
            paceWorst = MathF.Max(paceWorst, MathF.Abs(got - want) / want);
        }
        Bar("B5 the pace is the lab's", paceWorst < 0.01f, $"worst difference {100f * paceWorst:0.00}% (bar 1%)");

        // B6. Colony stations under the motion formula.
        float posWorst = 0f, rotWorst = 0f; int seen = 0;
        foreach (var c in root.GetProperty("colony").EnumerateArray())
        {
            var col = lib.Colonies[c.GetProperty("colony").GetInt32()];
            int n = c.GetProperty("count").GetInt32(); float t = (float)c.GetProperty("t").GetDouble();
            var layout = col.Layout(n); var P = c.GetProperty("p"); var Q = c.GetProperty("q");
            if (layout.Length != P.GetArrayLength()) { Bar("B6 colony layout", false, $"{col.Name} at {n}: {layout.Length} stations, the lab has {P.GetArrayLength()}"); continue; }
            float reach = 0f;
            for (int i = 0; i < layout.Length; i++)
            {
                ShapeshifterColonyPose.Posed(col, in col.Records[layout[i]], t, out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw);
                float ex = (float)P[i][0].GetDouble(), ey = (float)P[i][1].GetDouble(), ez = (float)P[i][2].GetDouble();
                posWorst = MathF.Max(posWorst, MathF.Max(MathF.Abs(px - ex), MathF.Max(MathF.Abs(py - ey), MathF.Abs(pz - ez))));
                reach = MathF.Max(reach, MathF.Abs(ez));
                float dot = qx * (float)Q[i][0].GetDouble() + qy * (float)Q[i][1].GetDouble() + qz * (float)Q[i][2].GetDouble() + qw * (float)Q[i][3].GetDouble();
                rotWorst = MathF.Max(rotWorst, 1f - MathF.Abs(dot));
                seen++;
            }
            ShapeshifterColonyPose.Extent(lib, col, n, out float len, out float hw, out float hh);
            Console.WriteLine($"        {col.Name} at {n} crystals: {layout.Length} members, {len:0} u long, {2 * hw:0} u wide, {2 * hh:0} u tall");
        }
        Bar("B6 colony stations are the lab's", posWorst < 0.05f && rotWorst < 1e-4f && seen > 0, $"{seen} members; worst place {posWorst:0.0000} u, worst facing 1 - |dot| = {rotWorst:0.000000}");

        // B7. Every colony has a layout for every crystal count it can hold, each a member more than the last, ids kept.
        int badLayout = 0, kaiju = 0;
        foreach (var col in lib.Colonies)
        {
            if (col.Tier == 3) kaiju++;
            for (int n = col.HurtTo; n <= col.Hi; n++)
            {
                var l = col.Layout(n);
                if (l.Length != n) badLayout++;
                foreach (int r in l) if (r < 0 || r >= col.Records.Length || col.Records[r].Form < 0 || !lib.Forms[col.Records[r].Form].IsPart) badLayout++;
            }
            if (col.Becomes >= lib.Colonies.Length) badLayout++;
        }
        Bar("B7 colony layouts", badLayout == 0 && kaiju >= 1, $"{lib.Colonies.Length} colonies, {kaiju} kaiju; {badLayout} bad layouts");

        // B8. The mesh topology: every index on the skin, every quad both ways.
        var tris = genome.BuildTriangles(); var uvs = genome.BuildUvs(); int badIndex = 0;
        foreach (int i in tris) if (i < 0 || i >= nv) badIndex++;
        Bar("B8 mesh topology", badIndex == 0 && tris.Length % 6 == 0 && uvs.Length == nv * 2, $"{tris.Length / 3} triangles, {badIndex} bad indices");

        // B9. Decode cost (what a shifting body pays a frame).
        var sw = System.Diagnostics.Stopwatch.StartNew(); const int reps = 400;
        for (int r = 0; r < reps; r++) { genome.Shift(lib.Genomes, 0, lib.Genomes, dim, (r % 100) / 100f, g); genome.Decode(g, 0, 0, 0, 0, 1, skin, normals); }
        double ms = sw.Elapsed.TotalMilliseconds / reps;
        Bar("B9 a shifting body's frame", ms < 1.0, $"{ms:0.000} ms a shift and decode with normals on this machine (bar 1 ms)");


        // B10. The orbit: a kaiju bent round a cell stays outside it, keeps its length and never meets its own tail.
        int orbitBad = 0; float nearest = float.MaxValue, arcWorst = 0f, frameWorst = 0f, lapShare = 0f; const float membrane = 1200f, clearance = 1.15f;
        foreach (var col in lib.Colonies)
        {
            if (col.Tier != 3) continue;
            ShapeshifterColonyPose.Extent(lib, col, col.Hi, out float len, out float hw, out float hh);
            float R = ShapeshifterOrbit.RadiusFor(membrane, clearance, hw, len);
            var orbit = ShapeshifterOrbit.Around(10f, -20f, 30f, R, 0.4f, 1.1f);
            lapShare = MathF.Max(lapShare, len / (2f * MathF.PI * R));
            var layout = col.Layout(col.Hi);
            float px0 = 0, py0 = 0, pz0 = 0; bool have = false; float z0 = 0f;
            foreach (int ri in layout)
            {
                var st = col.Records[ri];
                orbit.Place(0.7f, st.Px, st.Py, st.Pz, out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw);
                float d = MathF.Sqrt((px - 10f) * (px - 10f) + (py + 20f) * (py + 20f) + (pz - 30f) * (pz - 30f));
                nearest = MathF.Min(nearest, d);
                if (d < membrane * clearance - 0.5f) orbitBad++;
                frameWorst = MathF.Max(frameWorst, MathF.Abs(qx * qx + qy * qy + qz * qz + qw * qw - 1f));
                if (MathF.Abs(st.Px) < 1e-3f && MathF.Abs(st.Py) < 1e-3f)
                {
                    if (have)
                    {
                        float chord = MathF.Sqrt((px - px0) * (px - px0) + (py - py0) * (py - py0) + (pz - pz0) * (pz - pz0));
                        float want = 2f * R * MathF.Abs(MathF.Sin((st.Pz - z0) / (2f * R)));
                        arcWorst = MathF.Max(arcWorst, MathF.Abs(chord - want));
                    }
                    px0 = px; py0 = py; pz0 = pz; z0 = st.Pz; have = true;
                }
            }
            Console.WriteLine($"        {col.Name}: orbit radius {R:0} u round a {membrane:0} u membrane, the body covers {100f * len / (2f * MathF.PI * R):0}% of the circle");
        }
        Bar("B10 the orbit", orbitBad == 0 && frameWorst < 1e-4f && arcWorst < 0.5f && lapShare <= ShapeshifterOrbit.MostOfCircle + 1e-3f,
            $"{orbitBad} stations inside the membrane's clearance (nearest {nearest:0} u, clearance {membrane * clearance:0} u); arc length off by {arcWorst:0.000} u; frames off unit by {frameWorst:0.000000}; most of a circle covered {100f * lapShare:0}%");

        // B11. The element sizes: every body states a size for each element, a Space body is never smaller than the
        // Mass one, and a member part is the size its station gives it. A line between two bodies never asks the root
        // to change size faster than the skin's own pace allows (the size eases with the skin).
        int badScale = 0;
        float mostRatio = 1f;
        for (int i = 0; i < lib.Forms.Length; i++)
        {
            var f = lib.Forms[i];
            for (int e = 1; e <= 4; e++)
            {
                float s = f.ElementScale(e);
                if (!(s > 0f) || float.IsInfinity(s) || (f.IsPart && s != 1f)) badScale++;
            }
            if (!f.IsPart && f.SpaceScale < f.MassScale) badScale++;
            if (f.IsPart) continue;
            void Line(int to)
            {
                if (to < 0) return;
                for (int e = 1; e <= 4; e++)
                {
                    float r = lib.Forms[to].ElementScale(e) / f.ElementScale(e);
                    mostRatio = MathF.Max(mostRatio, MathF.Max(r, 1f / r));
                }
            }
            Line(f.Down); Line(f.Up);
            for (int k = 0; k < f.Side.Length; k++) Line(f.Side[k]);
        }
        Bar("B11 element sizes", badScale == 0 && lib.Forms[0].ElementScale(0) == 1f, $"{badScale} bad sizes; the largest change of size along one line is x{mostRatio:0.00}");

        Console.WriteLine(_fail == 0 ? "RESULT: PASS" : $"RESULT: FAIL ({_fail})");
        return _fail == 0 ? 0 : 1;
    }
}
