// Holds the game's shapeshifter cores (ShapeshifterLibrary, ShapeshifterGenome, ShapeshifterColonyPose, ShapeshifterSerpent, ShapeshifterRagdoll: pure C#, compiled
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

        School(lib);
        Kin(lib);
        Serpent(lib, root);
        Thin(lib, genome);
        Tour(lib);
        Recipes(lib, args.Length > 2 ? args[2] : Path.Combine(Path.GetDirectoryName(args[0]) ?? ".", "ShapeshifterRecipes.bytes"),
                args.Length > 3 ? args[3] : Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "recipe_reference.json"));

        Choose(lib, args.Length > 2 ? args[2] : Path.Combine(Path.GetDirectoryName(args[0]) ?? ".", "ShapeshifterRecipes.bytes"),
               Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "choose_reference.json"));
        Ragdoll(lib, genome, Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "ragdoll_reference.json"));
        Murmuration(Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "murmuration_reference.json"));
        Patrol(Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "murmuration_patrol_reference.json"));
        Fold(Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "murmuration_patrol_reference.json"),
             Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "murmuration_fold_reference.json"), lib, genome);
        Ecology(Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "ecology_reference.json"));
        TurnField(Path.Combine(Path.GetDirectoryName(args[0]) ?? ".", "../Fauna Turn Fields/FaunaTurnFields.bytes"),
                  Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "turn_field_reference.json"));
        MurmurationBank(lib, Path.Combine(Path.GetDirectoryName(args[0]) ?? ".", "ShapeshifterMurmurationFields.bytes"));
        Growth();
        Seats();
        Skeleton(lib, args.Length > 2 ? args[2] : Path.Combine(Path.GetDirectoryName(args[0]) ?? ".", "ShapeshifterRecipes.bytes"),
                 Path.Combine(Path.GetDirectoryName(args[1]) ?? ".", "choose_reference.json"));

        Console.WriteLine(_fail == 0 ? "RESULT: PASS" : $"RESULT: FAIL ({_fail})");
        return _fail == 0 ? 0 : 1;
    }

    // B21. The mimic murmuration (ShapeshifterMurmuration, as it ships) against the lab's school.js
    // (fauna_kit/shapeshifter/murmuration/murmuration_ref.js): a synthetic fish field whose tail beats through six phases,
    // twelve members of 1 to 20 prisms, the balanced recipe; the mimic's scale, three field samples, and every member's
    // place after 1, 10 and 40 steps (grid units, as a share of the body's length). Also the cost a member-step.
    static void Murmuration(string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var r = doc.RootElement;
        int D = r.GetProperty("dims")[0].GetInt32(), H = r.GetProperty("dims")[1].GetInt32(), W = r.GetProperty("dims")[2].GetInt32(), K = r.GetProperty("K").GetInt32();
        int n = D * H * W, per = (n + 7) / 8;
        var packed = Convert.FromBase64String(r.GetProperty("occ").GetString());
        var occ = new byte[K][];
        for (int k = 0; k < K; k++) { occ[k] = new byte[n]; for (int i = 0; i < n; i++) occ[k][i] = (byte)((packed[k * per + (i >> 3)] >> (7 - (i & 7))) & 1); }
        var sp = r.GetProperty("spine"); int ns = sp.GetArrayLength();
        var spine = new float[K][];
        for (int k = 0; k < K; k++) { spine[k] = new float[ns * 3]; for (int j = 0; j < ns; j++) for (int c = 0; c < 3; c++) spine[k][j * 3 + c] = (float)sp[j][k][c].GetDouble(); }
        var field = new ShapeshifterMurmuration.Field(D, H, W, K, (float)r.GetProperty("h").GetDouble(), (float)r.GetProperty("area").GetDouble(), occ, spine, (float)r.GetProperty("spineRadius").GetDouble());
        field.Build();
        var set = new ShapeshifterMurmuration.Settings();
        foreach (var kv in r.GetProperty("settings").EnumerateObject()) set.Set(kv.Name, (float)kv.Value.GetDouble());
        float[] F(string key) { var a = r.GetProperty(key); var o = new float[a.GetArrayLength()]; for (int i = 0; i < o.Length; i++) o[i] = (float)a[i].GetDouble(); return o; }
        var hl = F("halfLength"); var hw = F("halfWidth"); var pr = new int[hl.Length]; for (int i = 0; i < pr.Length; i++) pr[i] = r.GetProperty("prisms")[i].GetInt32();
        var sw = new ShapeshifterMurmuration(field, set, hl, hw, pr);
        float mErr = MathF.Abs(sw.M - (float)r.GetProperty("m").GetDouble());
        float probeWorst = 0; var o4 = new float[4];
        foreach (var pb in r.GetProperty("probe").EnumerateArray())
        {
            var at = pb.GetProperty("at"); field.Sample((float)at[3].GetDouble(), (float)at[4].GetDouble(), (float)at[0].GetDouble(), (float)at[1].GetDouble(), (float)at[2].GetDouble(), o4);
            for (int c = 0; c < 4; c++) probeWorst = MathF.Max(probeWorst, MathF.Abs(o4[c] - (float)pb.GetProperty("s")[c].GetDouble()));
        }
        void Load(JsonElement e, string key, float[] dst) { var a = e.GetProperty(key); for (int i = 0; i < dst.Length; i++) dst[i] = (float)a[i].GetDouble(); }
        var init = r.GetProperty("init");
        Load(init, "px", sw.Px); Load(init, "py", sw.Py); Load(init, "pz", sw.Pz); Load(init, "vx", sw.Vx); Load(init, "vy", sw.Vy); Load(init, "vz", sw.Vz);
        Load(init, "hx", sw.Hx); Load(init, "hy", sw.Hy); Load(init, "hz", sw.Hz);
        float len = (float)r.GetProperty("len").GetDouble(), worst1 = 0, worst10 = 0, worst40 = 0;
        var timer = System.Diagnostics.Stopwatch.StartNew();
        foreach (var st in r.GetProperty("steps").EnumerateArray())
        {
            int t = st.GetProperty("t").GetInt32();
            while (sw.Time < t) sw.Step();
            float w = 0; var x = new float[sw.Count]; var y = new float[sw.Count]; var z = new float[sw.Count];
            Load(st, "px", x); Load(st, "py", y); Load(st, "pz", z);
            for (int i = 0; i < sw.Count; i++) w = MathF.Max(w, MathF.Sqrt((sw.Px[i] - x[i]) * (sw.Px[i] - x[i]) + (sw.Py[i] - y[i]) * (sw.Py[i] - y[i]) + (sw.Pz[i] - z[i]) * (sw.Pz[i] - z[i])) / len);
            if (t == 1) worst1 = w; else if (t == 10) worst10 = w; else worst40 = w;
        }
        double us = 1e6 * timer.Elapsed.TotalSeconds / (40.0 * sw.Count);
        Bar("B21 the mimic murmuration is the lab's", mErr < 1e-4f && probeWorst < 1e-4f && worst1 < 1e-4f && worst10 < 1e-3f && worst40 < 0.01f,
            $"scale {sw.M:0.0000} (off {mErr:0.000000}); samples off {probeWorst:0.000000}; worst member {100f * worst1:0.0000}% / {100f * worst10:0.000}% / {100f * worst40:0.00}% of the body after 1 / 10 / 40 steps; {us:0.0} us a member-step");

        // B27. ROLL TO SHEET (thin-spined recipes, 2026-12-19) against school.js with roll on: the same swarm, every
        // member's roll after 1, 10 and 40 steps (radians, modulo half a turn), and places unchanged by it (drawing only)
        var rollPath = Path.Combine(Path.GetDirectoryName(path)!, "murmuration_roll_reference.json");
        using var rdoc = JsonDocument.Parse(File.ReadAllText(rollPath));
        var rr = rdoc.RootElement;
        var rset = new ShapeshifterMurmuration.Settings();
        foreach (var kv in r.GetProperty("settings").EnumerateObject()) rset.Set(kv.Name, (float)kv.Value.GetDouble());
        rset.Set("roll", 1f);
        var rs = new ShapeshifterMurmuration(field, rset, hl, hw, pr);
        for (int i = 0; i < rs.Count; i++) rs.ThinUp[i] = rr.GetProperty("thinUp")[i].GetInt32() == 1;
        Load(init, "px", rs.Px); Load(init, "py", rs.Py); Load(init, "pz", rs.Pz); Load(init, "vx", rs.Vx); Load(init, "vy", rs.Vy); Load(init, "vz", rs.Vz);
        Load(init, "hx", rs.Hx); Load(init, "hy", rs.Hy); Load(init, "hz", rs.Hz);
        float rollWorst = 0, placeWorst = 0; int rolled = 0, samples = 0, agree = 0;
        foreach (var st in rr.GetProperty("steps").EnumerateArray())
        {
            int t = st.GetProperty("t").GetInt32();
            while (rs.Time < t) rs.Step();
            var ro = new float[rs.Count]; var x = new float[rs.Count]; var y = new float[rs.Count]; var z = new float[rs.Count];
            Load(st, "roll", ro); Load(st, "px", x); Load(st, "py", y); Load(st, "pz", z);
            for (int i = 0; i < rs.Count; i++)
            {
                float d = rs.Roll[i] - ro[i]; d -= MathF.PI * MathF.Round(d / MathF.PI);
                rollWorst = MathF.Max(rollWorst, MathF.Abs(d));
                samples++; if (MathF.Abs(d) < 0.01f) agree++;
                if (MathF.Abs(rs.Roll[i]) > 1e-3f) rolled++;
                placeWorst = MathF.Max(placeWorst, MathF.Sqrt((rs.Px[i] - x[i]) * (rs.Px[i] - x[i]) + (rs.Py[i] - y[i]) * (rs.Py[i] - y[i]) + (rs.Pz[i] - z[i]) * (rs.Pz[i] - z[i])) / len);
            }
        }
        // a member whose surface normal sits on a knife edge (the gradient at the 2e-3 floor, or a target exactly a
        // quarter turn away) may go the other way in single precision than in the lab's double: 95% must agree to 0.01 rad
        Bar("B27 a thin-spined mimic rolls its members as the lab's does", agree >= 0.95f * samples && placeWorst < 0.01f && rolled > 0,
            $"{agree} of {samples} member rolls within 0.01 rad of the lab's after 1 / 10 / 40 steps (worst {rollWorst:0.000} rad, a knife-edge member); {rolled} rolled; worst place {100f * placeWorst:0.00}% of the body (drawing only)");
    }

    // B30. SPINE PATROL (thin-spined recipes on 10-16 bodies, 2026-12-25) against school.js with patrol on: a spiny
    // synthetic fish (three dorsal spines and a tail filament); its thin parts at every phase (count, centroid, axis, half
    // length), which members patrol, and every member's place after 1, 10 and 40 steps; and a recipe "at10:" key that
    // holds only from 10 bodies.
    static void Patrol(string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var r = doc.RootElement;
        int D = r.GetProperty("dims")[0].GetInt32(), H = r.GetProperty("dims")[1].GetInt32(), W = r.GetProperty("dims")[2].GetInt32(), K = r.GetProperty("K").GetInt32();
        int n = D * H * W, per = (n + 7) / 8;
        var packed = Convert.FromBase64String(r.GetProperty("occ").GetString());
        var occ = new byte[K][];
        for (int k = 0; k < K; k++) { occ[k] = new byte[n]; for (int i = 0; i < n; i++) occ[k][i] = (byte)((packed[k * per + (i >> 3)] >> (7 - (i & 7))) & 1); }
        var field = new ShapeshifterMurmuration.Field(D, H, W, K, (float)r.GetProperty("h").GetDouble(), (float)r.GetProperty("area").GetDouble(), occ, null, 0f);
        field.Build();
        field.BuildParts();
        int partsBad = 0, partCount = 0; float partWorst = 0;
        var rp = r.GetProperty("parts");
        for (int k = 0; k < K; k++)
        {
            if (field.Parts[k].Length != rp[k].GetArrayLength()) { partsBad++; continue; }
            for (int q = 0; q < field.Parts[k].Length; q++)
            {
                var p = field.Parts[k][q]; var e = rp[k][q]; partCount++;
                if (p.N != e.GetProperty("n").GetInt32()) partsBad++;
                float[] want = { (float)e.GetProperty("c")[0].GetDouble(), (float)e.GetProperty("c")[1].GetDouble(), (float)e.GetProperty("c")[2].GetDouble(),
                                 (float)e.GetProperty("a")[0].GetDouble(), (float)e.GetProperty("a")[1].GetDouble(), (float)e.GetProperty("a")[2].GetDouble(), (float)e.GetProperty("L").GetDouble() };
                float[] got = { p.Cx, p.Cy, p.Cz, p.Ax, p.Ay, p.Az, p.L };
                for (int c = 0; c < 7; c++) partWorst = MathF.Max(partWorst, MathF.Abs(got[c] - want[c]));
            }
        }
        var set = new ShapeshifterMurmuration.Settings();
        foreach (var kv in r.GetProperty("settings").EnumerateObject()) set.Set(kv.Name, (float)kv.Value.GetDouble());
        float[] F(string key) { var a = r.GetProperty(key); var o = new float[a.GetArrayLength()]; for (int i = 0; i < o.Length; i++) o[i] = (float)a[i].GetDouble(); return o; }
        var hl = F("halfLength"); var hw = F("halfWidth"); var pr = new int[hl.Length]; for (int i = 0; i < pr.Length; i++) pr[i] = r.GetProperty("prisms")[i].GetInt32();
        var sw = new ShapeshifterMurmuration(field, set, hl, hw, pr);
        int slotBad = 0, patrolling = 0;
        for (int i = 0; i < sw.Count; i++) { if (sw.Patrol(i) != r.GetProperty("slot")[i].GetInt32()) slotBad++; if (sw.Patrol(i) >= 0) patrolling++; }
        void Load(JsonElement e, string key, float[] dst) { var a = e.GetProperty(key); for (int i = 0; i < dst.Length; i++) dst[i] = (float)a[i].GetDouble(); }
        var init = r.GetProperty("init");
        Load(init, "px", sw.Px); Load(init, "py", sw.Py); Load(init, "pz", sw.Pz); Load(init, "vx", sw.Vx); Load(init, "vy", sw.Vy); Load(init, "vz", sw.Vz);
        Load(init, "hx", sw.Hx); Load(init, "hy", sw.Hy); Load(init, "hz", sw.Hz);
        float len = (float)r.GetProperty("len").GetDouble(), worst1 = 0, worst10 = 0, worst40 = 0;
        foreach (var st in r.GetProperty("steps").EnumerateArray())
        {
            int t = st.GetProperty("t").GetInt32();
            while (sw.Time < t) sw.Step();
            float w = 0; var x = new float[sw.Count]; var y = new float[sw.Count]; var z = new float[sw.Count];
            Load(st, "px", x); Load(st, "py", y); Load(st, "pz", z);
            for (int i = 0; i < sw.Count; i++) w = MathF.Max(w, MathF.Sqrt((sw.Px[i] - x[i]) * (sw.Px[i] - x[i]) + (sw.Py[i] - y[i]) * (sw.Py[i] - y[i]) + (sw.Pz[i] - z[i]) * (sw.Pz[i] - z[i])) / len);
            if (t == 1) worst1 = w; else if (t == 10) worst10 = w; else worst40 = w;
        }
        // a recipe "at10:" key: the plain recipe below 10 bodies, the larger swarm's from 10 on
        var entry = new ShapeshifterMurmuration.Bank.Entry { SettingNames = new[] { "theta", "at10:slots", "at10:theta", "at12:theta" }, SettingValues = new[] { 0.5f, 0.25f, 0.7f, 0.9f } };
        var s6 = entry.NewSettings(6); var s10 = entry.NewSettings(10); var s16 = entry.NewSettings(16); var s0 = entry.NewSettings();
        bool atOk = s6.Theta == 0.5f && s6.Slots == 0f && s10.Theta == 0.7f && s10.Slots == 0.25f && s16.Theta == 0.9f && s16.Slots == 0f
                    && s0.Theta == 0.5f && entry.UsesPatrol;
        Bar("B30 a spiny mimic patrols its spines as the lab's does", partsBad == 0 && partCount > 0 && partWorst < 1e-3f && slotBad == 0 && patrolling > 0
            && worst1 < 1e-4f && worst10 < 1e-3f && worst40 < 0.01f && atOk,
            $"{partCount} thin parts over {K} phases, {partsBad} unlike the lab's (worst number off {partWorst:0.000000}); {patrolling} members patrol, " +
            $"{slotBad} slots unlike; worst member {100f * worst1:0.0000}% / {100f * worst10:0.000}% / {100f * worst40:0.00}% of the body after 1 / 10 / 40 steps; " +
            $"recipe by swarm size {(atOk ? "right" : "WRONG")}");
    }

    // B31. FOLD + ALIGN (the lionfish, 2026-12-26) against school.js/score.js and evalcore.js: the spiny swarm of B30 with
    // patrol bodies folding and leaning (each member's fold, level, roll and drawn heading after 1 to 120 steps), the fold
    // recipe's names ("fold:") only with the switch on, and ShapeshifterGenome.Fold against the lab's genome fold.
    static void Fold(string patrolPath, string path, ShapeshifterLibrary lib, ShapeshifterGenome genome)
    {
        using var pdoc = JsonDocument.Parse(File.ReadAllText(patrolPath));
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var pr0 = pdoc.RootElement; var r = doc.RootElement;
        int D = pr0.GetProperty("dims")[0].GetInt32(), H = pr0.GetProperty("dims")[1].GetInt32(), W = pr0.GetProperty("dims")[2].GetInt32(), K = pr0.GetProperty("K").GetInt32();
        int n = D * H * W, per = (n + 7) / 8;
        var packed = Convert.FromBase64String(pr0.GetProperty("occ").GetString());
        var occ = new byte[K][];
        for (int k = 0; k < K; k++) { occ[k] = new byte[n]; for (int i = 0; i < n; i++) occ[k][i] = (byte)((packed[k * per + (i >> 3)] >> (7 - (i & 7))) & 1); }
        var field = new ShapeshifterMurmuration.Field(D, H, W, K, (float)pr0.GetProperty("h").GetDouble(), (float)pr0.GetProperty("area").GetDouble(), occ, null, 0f);
        field.Build();
        field.BuildParts();
        var set = new ShapeshifterMurmuration.Settings();
        foreach (var kv in r.GetProperty("settings").EnumerateObject()) set.Set(kv.Name, (float)kv.Value.GetDouble());
        float[] F(JsonElement e, string key) { var a = e.GetProperty(key); var o = new float[a.GetArrayLength()]; for (int i = 0; i < o.Length; i++) o[i] = (float)a[i].GetDouble(); return o; }
        var hl = F(pr0, "halfLength"); var hw = F(pr0, "halfWidth"); var prisms = new int[hl.Length]; for (int i = 0; i < prisms.Length; i++) prisms[i] = pr0.GetProperty("prisms")[i].GetInt32();
        var sw = new ShapeshifterMurmuration(field, set, hl, hw, prisms);
        var init = pr0.GetProperty("init");
        void Load(JsonElement e, string key, float[] dst) { var a = e.GetProperty(key); for (int i = 0; i < dst.Length; i++) dst[i] = (float)a[i].GetDouble(); }
        Load(init, "px", sw.Px); Load(init, "py", sw.Py); Load(init, "pz", sw.Pz); Load(init, "vx", sw.Vx); Load(init, "vy", sw.Vy); Load(init, "vz", sw.Vz);
        Load(init, "hx", sw.Hx); Load(init, "hy", sw.Hy); Load(init, "hz", sw.Hz);
        for (int i = 0; i < sw.Count; i++) sw.ThinUp[i] = r.GetProperty("thinUp")[i].GetInt32() != 0;   // the lab's, from each body's extents
        int levelBad = 0, folded = 0, rollAgree = 0, rollSamples = 0; float gtWorst = 0, drawnWorst = 0, placeWorst = 0, len = (float)pr0.GetProperty("len").GetDouble();
        foreach (var st in r.GetProperty("steps").EnumerateArray())
        {
            int t = st.GetProperty("t").GetInt32();
            while (sw.Time < t) sw.Step();
            var gt = F(st, "gt"); var roll = F(st, "roll"); var dh = F(st, "drawn"); var px = F(st, "px"); var py = F(st, "py"); var pz = F(st, "pz");
            for (int i = 0; i < sw.Count; i++)
            {
                gtWorst = MathF.Max(gtWorst, MathF.Abs(sw.Gt[i] - gt[i]));
                if (sw.FoldLevel(i) != st.GetProperty("level")[i].GetInt32()) levelBad++;
                if (t == 120 && sw.FoldLevel(i) > 0) folded++;
                float dr = sw.Roll[i] - roll[i]; dr -= MathF.PI * MathF.Floor(dr / MathF.PI + 0.5f);
                rollSamples++; if (MathF.Abs(dr) < 0.01f) rollAgree++;
                sw.DrawnHeading(i, out float hx, out float hy, out float hz);
                drawnWorst = MathF.Max(drawnWorst, MathF.Max(MathF.Abs(hx - dh[i * 3]), MathF.Max(MathF.Abs(hy - dh[i * 3 + 1]), MathF.Abs(hz - dh[i * 3 + 2]))));
                if (t <= 10) placeWorst = MathF.Max(placeWorst, MathF.Sqrt((sw.Px[i] - px[i]) * (sw.Px[i] - px[i]) + (sw.Py[i] - py[i]) * (sw.Py[i] - py[i]) + (sw.Pz[i] - pz[i]) * (sw.Pz[i] - pz[i])) / len);
            }
        }
        // the roll keeps B27's knife-edge rule: 95% of members agree to 0.01 rad (a target a quarter turn away may go the
        // other way in single precision)
        // a fold recipe: names "fold:" overlay the plain recipe only with the switch on, whatever the swarm's size
        var entry = new ShapeshifterMurmuration.Bank.Entry { SettingNames = new[] { "theta", "at10:theta", "fold:theta", "fold:gmax", "fold:gmode", "fold:slots" },
                                                             SettingValues = new[] { 0.5f, 0.7f, 0.8f, 0.97f, 2f, 0.27f } };
        var off = entry.NewSettings(6); var off10 = entry.NewSettings(10); var on = entry.NewSettings(6, true); var on10 = entry.NewSettings(10, true);
        bool recipeOk = off.Theta == 0.5f && off.GMax == 0f && off10.Theta == 0.7f && on.Theta == 0.8f && on.GMax == 0.97f && on.GMode == 2 && on.Slots == 0.27f
                        && on10.Theta == 0.8f && entry.HasFold && entry.UsesPatrol;
        // the genome fold
        bool layoutOk = r.GetProperty("ns").GetInt32() == lib.Strands && r.GetProperty("nc").GetInt32() == lib.ControlPoints && r.GetProperty("dim").GetInt32() == lib.Dim;
        float genWorst = 0; int gens = 0;
        if (layoutOk)
            foreach (var g in r.GetProperty("genomes").EnumerateArray())
            {
                var a = F(g, "a"); var want = F(g, "b"); var got = new float[lib.Dim];
                genome.Fold(a, 0, (float)g.GetProperty("gf").GetDouble(), got);
                for (int i = 0; i < lib.Dim; i++) genWorst = MathF.Max(genWorst, MathF.Abs(got[i] - want[i]));
                gens++;
            }
        Bar("B31 a folding mimic folds and leans its patrol bodies as the lab's does", levelBad == 0 && folded > 0 && gtWorst < 1e-5f && rollAgree >= 0.95f * rollSamples
            && drawnWorst < 1e-3f && placeWorst < 1e-3f && recipeOk && layoutOk && gens == 2 && genWorst < 1e-5f,
            $"{folded} members folded after 120 steps, {levelBad} fold levels unlike the lab's (fold off by at most {gtWorst:0.0000000}); " +
            $"{rollAgree} of {rollSamples} rolls agree to 0.01 rad, drawn heading by {drawnWorst:0.000000}, places {100f * placeWorst:0.0000}% of the body; " +
            $"fold recipe {(recipeOk ? "right" : "WRONG")}; genome fold on {gens} genomes off by at most {genWorst:0.0000000}{(layoutOk ? "" : " (LAYOUT UNLIKE)")}");
    }

    // B24. The learned turn field (FaunaTurnField, as it ships, reading FaunaTurnFields.bytes) against the bench
    // (turn_field/field_ref.py: feats.py zfeat and the networks in numpy): two trajectories fed sample by sample into
    // the history; z at four frames each; both fields' A, phi at six feature rows and the offsets they make.
    static void TurnField(string bankPath, string refPath)
    {
        var fields = FaunaTurnField.Parse(File.ReadAllBytes(bankPath));
        using var doc = JsonDocument.Parse(File.ReadAllText(refPath));
        var r = doc.RootElement;
        float zWorst = 0f, aWorst = 0f, phiWorst = 0f, offWorst = 0f; int frames = 0;
        var zs = new System.Collections.Generic.List<float[]>();
        foreach (var tr in r.GetProperty("trajectories").EnumerateArray())
        {
            var h = new FaunaTurnField.History(1024);
            var X = tr.GetProperty("X"); var R = tr.GetProperty("R"); var want = tr.GetProperty("frames"); var Z = tr.GetProperty("Z");
            var rot = new float[9]; var z = new float[FaunaTurnField.ZDim]; int next = 0;
            for (int t = 0; t < X.GetArrayLength() && next < want.GetArrayLength(); t++)
            {
                for (int i = 0; i < 9; i++) rot[i] = (float)R[t][i].GetDouble();
                h.Push((float)X[t][0].GetDouble(), (float)X[t][1].GetDouble(), (float)X[t][2].GetDouble(), rot);
                if (t != want[next].GetInt32()) continue;
                h.Compute(1f, z);
                for (int i = 0; i < z.Length; i++) zWorst = MathF.Max(zWorst, MathF.Abs(z[i] - (float)Z[next][i].GetDouble()));
                zs.Add((float[])z.Clone());
                next++; frames++;
            }
        }
        var feats = r.GetProperty("features");
        var feat = new float[6];
        foreach (var fr in r.GetProperty("fields").EnumerateArray())
        {
            string name = fr.GetProperty("name").GetString();
            FaunaTurnField.Field f = null;
            foreach (var c in fields) if (c.Name == name) f = c;
            if (f == null) { Bar("B24 the learned turn field is the bench's", false, $"no field named {name} in the bank"); return; }
            var phi = new float[feats.GetArrayLength() * f.M];
            for (int v = 0; v < feats.GetArrayLength(); v++)
            {
                for (int i = 0; i < 6; i++) feat[i] = (float)feats[v][i].GetDouble();
                f.Phi(feat, phi, v * f.M);
                for (int k = 0; k < f.M; k++) phiWorst = MathF.Max(phiWorst, MathF.Abs(phi[v * f.M + k] - (float)fr.GetProperty("phi")[v][k].GetDouble()));
            }
            var a = new float[6 * f.M]; int row = 0;
            foreach (var rr in fr.GetProperty("rows").EnumerateArray())
            {
                var z = (float[])zs[row++].Clone();
                f.Weights(z, a);
                for (int i = 0; i < a.Length; i++) aWorst = MathF.Max(aWorst, MathF.Abs(a[i] - (float)rr.GetProperty("A")[i].GetDouble()));
                for (int v = 0; v < feats.GetArrayLength(); v++)
                {
                    f.Offset(a, phi, v * f.M, (float)feats[v][0].GetDouble(), (float)feats[v][1].GetDouble(), (float)feats[v][2].GetDouble(), out float ox, out float oy, out float oz);
                    var want = rr.GetProperty("offsets")[v];
                    offWorst = MathF.Max(offWorst, MathF.Max(MathF.Abs(ox - (float)want[0].GetDouble()), MathF.Max(MathF.Abs(oy - (float)want[1].GetDouble()), MathF.Abs(oz - (float)want[2].GetDouble()))));
                }
            }
        }
        Bar("B24 the learned turn field is the bench's", frames > 0 && zWorst < 2e-4f && aWorst < 2e-4f && phiWorst < 2e-4f && offWorst < 2e-4f,
            $"{fields.Length} fields, {frames} frames; worst z {zWorst:0.000000}, A {aWorst:0.000000}, phi {phiWorst:0.000000}, offset {offWorst:0.000000} body lengths");
    }

    // B23. The ecology's controller (ShapeshifterEcology, as it ships) against the lab's eco.js (the tuned controller,
    // ecology_reference.json from murmuration/ecology_ref.js): two scenes step by step. Given what the lab's fauna ate,
    // its flora's regrowth, stock and capacity, the C# must make the same consumption/demand ratio, hold the same counts
    // toward a merge and a break, and ask the same split size every step.
    static void Ecology(string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        int steps = 0, countBad = 0, splitBad = 0, merges = 0, breaks = 0; float rhoWorst = 0f;
        foreach (var sc in doc.RootElement.GetProperty("scenes").EnumerateArray())
        {
            var st = sc.GetProperty("settings");
            float G(string k) => (float)st.GetProperty(k).GetDouble();
            var set = new ShapeshifterEcology.Settings
            {
                Target = G("target"), TauD = G("tauD"), Ema = G("ema"), Band = G("band"), HoldMerge = G("holdMerge"), HoldBreak = G("holdBreak"),
                SplitLow = (int)G("sLo"), SplitMid = (int)G("sMid"), SplitHigh = (int)G("sHi"), GateAt = G("gateAt"),
            };
            var eco = new ShapeshifterEcology(set);
            foreach (var row in sc.GetProperty("rows").EnumerateArray())
            {
                float R(int i) => (float)row[i].GetDouble();
                eco.Step(R(0), R(1), R(2), R(3), R(4));
                float hi = R(6), lo = R(7);
                // what the lab's cell did with the controller's asks (a swarm could or could not start; a colony broke)
                if (eco.WantsMerge && hi == 0f) { eco.MergeTried(true); merges++; }
                else if (eco.WantsMerge && hi == set.HoldMerge * 0.5f) eco.MergeTried(false);
                if (eco.WantsBreak && lo == 0f) { eco.BreakDone(); breaks++; }
                rhoWorst = MathF.Max(rhoWorst, MathF.Abs(eco.Rho - R(5)) / MathF.Max(1e-3f, MathF.Abs(R(5))));
                if (eco.Hi != hi || eco.Lo != lo) countBad++;
                if (eco.SplitSize != (int)R(8)) splitBad++;
                steps++;
            }
        }
        Bar("B23 the ecology's controller is the lab's", steps > 0 && rhoWorst < 1e-3f && countBad == 0 && splitBad == 0 && merges > 0,
            $"{steps} steps, {merges} merges and {breaks} breaks asked; worst ratio off {100f * rhoWorst:0.0000}%; {countBad} steps with other counts, {splitBad} with another split size");
    }

    // B22. The baked bank (ShapeshifterMurmurationFields.bytes, from murmuration/bake_fields.py) as the game reads it:
    // every entry names a colony of the library, builds (blur levels and local maxima, timed: the game does it on a
    // worker thread), and a swarm of 24 mixed members started round it settles on its body within 240 steps (the
    // share of members on the colony's own solid at level 0 or 1) and never leaves the grid or goes non-finite.
    static void MurmurationBank(ShapeshifterLibrary lib, string path)
    {
        var bank = ShapeshifterMurmuration.Bank.Parse(File.ReadAllBytes(path));
        int unknown = 0, broken = 0; float worstOn = 1f, sumOn = 0f; double worstMs = 0; long worstBytes = 0; string worstKey = "", slowKey = "";
        var rnd = new Random(11);
        foreach (var e in bank.Entries)
        {
            bool known = false;
            foreach (var c in lib.Colonies) known |= c.Key == e.Key;
            if (!known) unknown++;
            var f = e.NewField();
            var sw = System.Diagnostics.Stopwatch.StartNew();
            f.Build(); f.BuildLocalMax();
            double ms = sw.Elapsed.TotalMilliseconds;
            if (ms > worstMs) { worstMs = ms; slowKey = e.Key; }
            worstBytes = Math.Max(worstBytes, 8L * e.D * e.H * e.W * e.K);
            int n = 24; var hl = new float[n]; var hw = new float[n]; var pr = new int[n];
            for (int i = 0; i < n; i++) { pr[i] = 1 + rnd.Next(12); hl[i] = e.Voxel * (0.6f + 0.25f * pr[i]); hw[i] = 0.35f * hl[i]; }
            var m = new ShapeshifterMurmuration(f, e.NewSettings(), hl, hw, pr);
            float r0 = Math.Max(e.W, Math.Max(e.H, e.D)) * 0.75f;
            for (int i = 0; i < n; i++)
            {
                float a, b, c; do { a = (float)rnd.NextDouble() * 2 - 1; b = (float)rnd.NextDouble() * 2 - 1; c = (float)rnd.NextDouble() * 2 - 1; } while (a * a + b * b + c * c > 1);
                m.Px[i] = f.Cx + a * r0; m.Py[i] = f.Cy + b * r0 * 0.8f; m.Pz[i] = f.Cz + c * r0 * 0.8f; m.Hx[i] = 1f; m.Vx[i] = 0.1f;
            }
            var o = new float[4]; int on = 0; bool bad = false;
            for (int t = 0; t < 240; t++) m.Step();
            for (int i = 0; i < n; i++)
            {
                if (!float.IsFinite(m.Px[i]) || !float.IsFinite(m.Py[i]) || !float.IsFinite(m.Pz[i]) ||
                    m.Px[i] < -r0 || m.Px[i] > e.W + r0 || m.Py[i] < -r0 || m.Py[i] > e.H + r0 || m.Pz[i] < -r0 || m.Pz[i] > e.D + r0) bad = true;
                f.Sample(1f, m.Phase, m.Px[i], m.Py[i], m.Pz[i], o);
                if (o[0] > 0.3f) on++;
            }
            if (bad) broken++;
            float share = on / (float)n; sumOn += share;
            if (share < worstOn) { worstOn = share; worstKey = e.Key; }
        }
        Bar("B22 the baked murmuration bank", bank.Count > 0 && unknown == 0 && broken == 0 && worstOn >= 0.5f,
            $"{bank.Count} colonies, {unknown} not in the library, {broken} swarms broke; on the body after 240 steps: mean {100f * sumOn / Math.Max(1, bank.Count):0}%, least {100f * worstOn:0}% ({worstKey}); slowest build {worstMs:0} ms ({slowKey}), largest field {worstBytes / 1048576} MB");
    }

    // B20. The ragdoll chain (ShapeshifterRagdoll, as it ships) against the lab's (turns_lab/sim.py drag_chain, stiffness
    // 0.5 at 30 Hz, ragdoll_reference.json from turns_lab/ragdoll_ref.py): two bodies over a jostled turn, body-space
    // vertices at two frames, as a share of the body's length. Also its cost a body-frame.
    static void Ragdoll(ShapeshifterLibrary lib, ShapeshifterGenome genome, string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var r = doc.RootElement;
        var X = r.GetProperty("X"); var R = r.GetProperty("R");
        int T = X.GetArrayLength(), nv = genome.VertexCount;
        var frames = new System.Collections.Generic.List<int>();
        foreach (var f in r.GetProperty("frames").EnumerateArray()) frames.Add(f.GetInt32());
        var skin = new float[nv * 3]; var centres = new float[lib.Strands * lib.Rings * 3]; var local = new float[nv * 3];
        var x = new float[3]; var rot = new float[9];
        float worst = 0f, peak = 0f; int bodies = 0; double ms = 0; int steps = 0;
        foreach (var b in r.GetProperty("bodies").EnumerateArray())
        {
            string name = b.GetProperty("name").GetString();
            int form = Array.FindIndex(lib.Forms, f => f.Name == name);
            if (form < 0) { Bar("B20 the ragdoll chain is the lab's", false, $"no form named {name}"); return; }
            float L = (float)b.GetProperty("L").GetDouble();
            genome.Decode(lib.Genomes, form * lib.Dim, 0f, 0f, 0f, 1f, skin, null, 1f, centres);
            var chain = new ShapeshifterRagdoll(lib);
            chain.SetRest(skin, centres, lib.Genomes, form * lib.Dim, lib);
            var sw = System.Diagnostics.Stopwatch.StartNew();
            for (int t = 0; t < T; t++)
            {
                for (int k = 0; k < 3; k++) x[k] = (float)X[t][k].GetDouble();
                for (int k = 0; k < 9; k++) rot[k] = (float)R[t][k].GetDouble();
                chain.Step(1f / ShapeshifterRagdoll.LabHz, x, rot, local);
                steps++;
                peak = MathF.Max(peak, chain.LastPeak / L);
                if (!frames.Contains(t)) continue;
                var want = b.GetProperty("local").GetProperty(t.ToString());
                int k2 = 0;
                for (int v = 0; v < nv; v += 4)
                    for (int c = 0; c < 3; c++)
                        worst = MathF.Max(worst, MathF.Abs(local[v * 3 + c] - (float)want[k2++].GetDouble()) / L);
            }
            ms += sw.Elapsed.TotalMilliseconds;
            bodies++;
        }
        Bar("B20 the ragdoll chain is the lab's", bodies > 0 && worst < 0.005f && peak > 0.01f,
            $"{bodies} bodies; worst vertex {100f * worst:0.000}% of the body (bar 0.5%), largest bend {100f * peak:0.0}% of the body; {1000.0 * ms / steps:0} us a body-frame");
    }

    // B12. The school (ShapeshifterSchool, as it ships): the Shapeshifters cell's 24 free shapeshifters (six of each
    // element, a random body of 1 to 20 prisms each, as ShapeshifterFauna.Build rolls it) all seek the crystal within
    // the prefab's 60 u goal orbit, as LightFauna's flock tick sends them (a new heading every 2 s at a speed of 8 to
    // 18 u/s). Swum twice from the same start: without the school (the game before 2026-12-13) and with it.
    static void School(ShapeshifterLibrary lib)
    {
        ShapeshifterSchool.SizeRange(lib, out float small, out float large);
        const int N = 24, Fps = 30;
        const float Tick = 2f, Orbit = 60f, Warm = 30f, Span = 150f, Top = 18f, Least = 8f;
        var rng = new Random(12);
        float Gauss() => (float)(Math.Sqrt(-2 * Math.Log(1 - rng.NextDouble())) * Math.Cos(2 * Math.PI * rng.NextDouble()));
        var byCount = new System.Collections.Generic.List<int>[21];
        for (int i = 0; i < lib.Forms.Length; i++)
            if (!lib.Forms[i].IsPart) (byCount[lib.Forms[i].PrismCount] ??= new()).Add(i);
        var start = new ShapeshifterSchool.Swimmer[N];
        var goal = new float[N * 3];
        var speed = new float[N];
        var phase = new float[N];
        for (int i = 0; i < N; i++)
        {
            int e = 1 + i % 4, count;
            do count = rng.Next(1, 21); while (byCount[count] == null);
            var f = lib.Forms[byCount[count][rng.Next(byCount[count].Count)]];
            start[i] = new ShapeshifterSchool.Swimmer
                { X = 400f * Gauss(), Y = 400f * Gauss(), Z = 400f * Gauss(), Reach = f.Reach * f.ElementScale(e) };
            float gx = Gauss(), gy = Gauss(), gz = Gauss(), gl = MathF.Sqrt(gx * gx + gy * gy + gz * gz);
            goal[i * 3] = gx / gl * Orbit; goal[i * 3 + 1] = gy / gl * Orbit; goal[i * 3 + 2] = gz / gl * Orbit;
            speed[i] = 8f + 10f * (float)rng.NextDouble();
            phase[i] = Tick * (float)rng.NextDouble();
        }
        var reaches = new float[N];
        for (int i = 0; i < N; i++) reaches[i] = start[i].Reach;
        Array.Sort(reaches);
        float median = reaches[N / 2];
        Console.WriteLine($"        school sizes: small {small:0.0} u, large {large:0.0} u (reach); this cell's 24 run {reaches[0]:0.0} to {reaches[N - 1]:0.0} u, median {median:0.0} u");

        (float bigOverlap, float worstPierce, float sorting, float smallGap, float bigGap, float centre, float speed, float smallSpeed, float bigSpeed) Swim(bool school)
        {
            var s = (ShapeshifterSchool.Swimmer[])start.Clone();
            var intent = new float[N * 3];
            var next = new float[N * 3];
            float dt = 1f / Fps, t = 0f;
            long bigPairs = 0, bigTouching = 0;
            double sortSum = 0, smallGapSum = 0, bigGapSum = 0, centreSum = 0, speedSum = 0, smallSpeed = 0, bigSpeed = 0; long sortN = 0, smallN = 0, bigN = 0, centreN = 0;
            float pierce = 0f;
            var nextTick = new float[N];
            for (int step = 0; t < Warm + Span; step++, t += dt)
            {
                for (int i = 0; i < N; i++)
                {
                    if (step > 0 && t < nextTick[i]) continue;
                    nextTick[i] = step == 0 ? phase[i] : nextTick[i] + Tick;
                    float dx = goal[i * 3] - s[i].X, dy = goal[i * 3 + 1] - s[i].Y, dz = goal[i * 3 + 2] - s[i].Z;
                    float dl = MathF.Sqrt(dx * dx + dy * dy + dz * dz);
                    if (dl < 1e-3f) continue;
                    intent[i * 3] = dx / dl * speed[i]; intent[i * 3 + 1] = dy / dl * speed[i]; intent[i * 3 + 2] = dz / dl * speed[i];
                }
                for (int i = 0; i < N; i++)
                {
                    if (school)
                        ShapeshifterSchool.Steer(s, N, i, small, large, intent[i * 3], intent[i * 3 + 1], intent[i * 3 + 2], Top, Least, dt,
                            out next[i * 3], out next[i * 3 + 1], out next[i * 3 + 2]);
                    else { next[i * 3] = intent[i * 3]; next[i * 3 + 1] = intent[i * 3 + 1]; next[i * 3 + 2] = intent[i * 3 + 2]; }
                }
                for (int i = 0; i < N; i++)
                {
                    s[i].Vx = next[i * 3]; s[i].Vy = next[i * 3 + 1]; s[i].Vz = next[i * 3 + 2];
                    s[i].X += s[i].Vx * dt; s[i].Y += s[i].Vy * dt; s[i].Z += s[i].Vz * dt;
                }
                if (t < Warm) continue;
                for (int i = 0; i < N; i++)
                {
                    float nearest = float.MaxValue, kin = float.MaxValue; int nj = -1;
                    for (int j = 0; j < N; j++)
                    {
                        if (j == i) continue;
                        float dx = s[j].X - s[i].X, dy = s[j].Y - s[i].Y, dz = s[j].Z - s[i].Z;
                        float d = MathF.Sqrt(dx * dx + dy * dy + dz * dz);
                        float touch = s[i].Reach + s[j].Reach;
                        if (j > i && s[i].Reach >= median && s[j].Reach >= median)
                        {
                            bigPairs++;
                            if (d < touch) { bigTouching++; pierce = MathF.Max(pierce, 1f - d / touch); }
                        }
                        float gap = d - touch;
                        if (gap < nearest) { nearest = gap; nj = j; }
                        if ((s[i].Reach < median) == (s[j].Reach < median)) kin = MathF.Min(kin, d / touch);
                    }
                    sortSum += Math.Abs(Math.Log(s[i].Reach / s[nj].Reach)); sortN++;
                    float ratio = kin;
                    if (s[i].Reach < median) { smallGapSum += ratio; smallN++; }
                    else { bigGapSum += ratio; bigN++; }
                    float cr = MathF.Sqrt(s[i].X * s[i].X + s[i].Y * s[i].Y + s[i].Z * s[i].Z);
                    float sp = MathF.Sqrt(s[i].Vx * s[i].Vx + s[i].Vy * s[i].Vy + s[i].Vz * s[i].Vz);
                    centreSum += cr; speedSum += sp; centreN++;
                    if (s[i].Reach < median) smallSpeed += sp; else bigSpeed += sp;
                }
            }
            return ((float)bigTouching / Math.Max(1, bigPairs), pierce, (float)(sortSum / Math.Max(1, sortN)),
                    (float)(smallGapSum / Math.Max(1, smallN)), (float)(bigGapSum / Math.Max(1, bigN)),
                    (float)(centreSum / Math.Max(1, centreN)), (float)(speedSum / Math.Max(1, centreN)),
                    (float)(smallSpeed / Math.Max(1, smallN)), (float)(bigSpeed / Math.Max(1, bigN)));
        }

        double randomPair = 0; int rp = 0;
        for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) { randomPair += Math.Abs(Math.Log(start[i].Reach / start[j].Reach)); rp++; }
        randomPair /= rp;
        var before = Swim(false);
        var after = Swim(true);
        Console.WriteLine($"        without the school: big bodies touching {100f * before.bigOverlap:0.0}% of the time, deepest {100f * before.worstPierce:0}% into each other; nearest neighbour's size off by x{Math.Exp(before.sorting):0.00}");
        Console.WriteLine($"        with the school:    big bodies touching {100f * after.bigOverlap:0.0}% of the time, deepest {100f * after.worstPierce:0}% into each other; nearest neighbour's size off by x{Math.Exp(after.sorting):0.00} (any two: x{Math.Exp(randomPair):0.00})");
        Console.WriteLine($"        nearest body of its own half's distance over the two reaches (1 = touching): small {after.smallGap:0.00}, large {after.bigGap:0.00} (without: {before.smallGap:0.00}, {before.bigGap:0.00})");
        Console.WriteLine($"        mean distance from the crystal {after.centre:0} u (without: {before.centre:0} u), mean speed {after.speed:0.0} u/s (without: {before.speed:0.0} u/s): small {after.smallSpeed:0.0} u/s, large {after.bigSpeed:0.0} u/s");
        Bar("B12 the school by size", after.bigOverlap <= 0.01f && after.bigOverlap <= 0.2f * before.bigOverlap && after.worstPierce < 0.25f
                                      && after.sorting < randomPair && after.smallSpeed > after.bigSpeed,
            $"big bodies touch {100f * after.bigOverlap:0.0}% of the time (was {100f * before.bigOverlap:0.0}%), deepest {100f * after.worstPierce:0}%; " +
            $"nearest neighbour's size off by x{Math.Exp(after.sorting):0.00} (any two x{Math.Exp(randomPair):0.00}); small bodies swim {after.smallSpeed:0.0} u/s, large {after.bigSpeed:0.0} u/s");
    }

    // B13. Merge and split (ShapeshifterKin, as it ships; Garrett, 2026-12-13): a body counts its like-sized company and
    // fuses when crowded, splits when alone. A tight school of the smallest bodies, more than half again their company,
    // must merge; one large body alone must split; a body among exactly the company its size keeps must stay; and a
    // body of very different size is not company.
    static void Kin(ShapeshifterLibrary lib)
    {
        ShapeshifterSchool.SizeRange(lib, out float small, out float large);
        ShapeshifterKin.Verdict Of(ShapeshifterSchool.Swimmer[] s, int n) =>
            ShapeshifterKin.Judge(ShapeshifterKin.Company(s, n, 0, small, large), ShapeshifterKin.Wanted(s[0].Reach, small, large), 1.5f, 0.5f);
        ShapeshifterSchool.Swimmer At(float x, float reach) => new() { X = x, Reach = reach };

        int wantSmall = ShapeshifterKin.Wanted(small, small, large), wantLarge = ShapeshifterKin.Wanted(large, small, large);
        var crowd = new ShapeshifterSchool.Swimmer[wantSmall * 2 + 1];
        for (int i = 0; i < crowd.Length; i++) crowd[i] = At(i * small, small);
        var alone = new[] { At(0f, large), At(1e6f, large) };
        var even = new ShapeshifterSchool.Swimmer[wantLarge + 1];
        for (int i = 0; i < even.Length; i++) even[i] = At(i * 2f * large, large);
        var mixed = new ShapeshifterSchool.Swimmer[wantLarge + 1 + 20];
        for (int i = 0; i < wantLarge + 1; i++) mixed[i] = At(i * 2f * large, large);
        for (int i = wantLarge + 1; i < mixed.Length; i++) mixed[i] = At(i * small, small);
        var crowdV = Of(crowd, crowd.Length);
        var aloneV = Of(alone, alone.Length);
        var evenV = Of(even, even.Length);
        var mixedV = Of(mixed, mixed.Length);
        Bar("B13 merge and split", crowdV == ShapeshifterKin.Verdict.Merge && aloneV == ShapeshifterKin.Verdict.Split
                                   && evenV == ShapeshifterKin.Verdict.Stay && mixedV == ShapeshifterKin.Verdict.Stay,
            $"a crowd of {crowd.Length} small bodies (company {wantSmall}): {crowdV}; a large body alone: {aloneV}; " +
            $"a large body with its {wantLarge}: {evenV}; the same among 20 small ones: {mixedV}");
    }

    // B16-B17. The serpent (ShapeshifterSerpent, as it ships): its path is the lab's (serpent.py), and its body traces
    // its own path: a member d u behind the head is where the head was when it was d u back, the S's phase at the head
    // holds when the body's shape changes, and a lap never brings the body inside the membrane's clearance.
    static void Serpent(ShapeshifterLibrary lib, JsonElement root)
    {
        float placeWorst = 0f, wayWorst = 0f; int seen = 0;
        foreach (var r in root.GetProperty("serpent").EnumerateArray())
        {
            var col = lib.Colonies[r.GetProperty("colony").GetInt32()];
            int n = r.GetProperty("count").GetInt32();
            var path = new ShapeshifterSerpent { Orbit = ShapeshifterOrbit.Around(10f, -20f, 30f, r.GetProperty("radius").GetSingle(), 0.4f, 1.1f), Step = r.GetProperty("step").GetSingle() };
            path.Set(col.ShapeAt(n), col.SwellWave, col.SwellRise, col.SwellOut);
            float head = r.GetProperty("head").GetSingle();
            path.Trace(head, 2000f, 20000f);
            foreach (var pt in r.GetProperty("points").EnumerateArray())
            {
                var at = pt.GetProperty("at"); var want = pt.GetProperty("p"); var wz = pt.GetProperty("z");
                path.Place(at[0].GetSingle(), at[1].GetSingle(), at[2].GetSingle(), out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw);
                float dx = px - want[0].GetSingle(), dy = py - want[1].GetSingle(), dz = pz - want[2].GetSingle();
                placeWorst = MathF.Max(placeWorst, MathF.Sqrt(dx * dx + dy * dy + dz * dz));
                // the frame's z (travel) from the quaternion
                float zx = 2f * (qx * qz + qy * qw), zy = 2f * (qy * qz - qx * qw), zz = 1f - 2f * (qx * qx + qy * qy);
                wayWorst = MathF.Max(wayWorst, 1f - (zx * wz[0].GetSingle() + zy * wz[1].GetSingle() + zz * wz[2].GetSingle()));
                seen++;
            }
        }
        Bar("B16 the serpent's path is the lab's", seen > 0 && placeWorst < 0.5f && wayWorst < 1e-4f, $"{seen} points; worst place {placeWorst:0.000} u, worst travel 1 - dot = {wayWorst:0.000000}");

        float trailWorst = 0f, headJump = 0f, kinkWorst = 0f, nearest = float.MaxValue; int serpents = 0, inside = 0;
        const float membrane = 1200f, clearance = 1.15f, Ahead = 1200f;
        foreach (var col in lib.Colonies)
        {
            if (!col.IsSerpent) continue;
            serpents++;
            int n = col.Hi;
            var shape = col.ShapeAt(n);
            ShapeshifterColonyPose.Extent(lib, col, n, out float len, out float hw, out _);
            float R = ShapeshifterOrbit.RadiusFor(membrane, clearance, hw + shape.Ax, len);
            var path = new ShapeshifterSerpent { Orbit = ShapeshifterOrbit.Around(0f, 0f, 0f, R, 0.3f, 0.2f) };
            path.Set(shape, col.SwellWave, col.SwellRise, col.SwellOut);
            var layout = col.Layout(n);

            // follow the leader: move the head 400 u of path on, and every spine member is where the one 400 u ahead was
            float head = 777f;
            path.Trace(head, Ahead, len + 600f);
            var was = new float[layout.Length * 3];
            for (int i = 0; i < layout.Length; i++)
            {
                var st = col.Records[layout[i]];
                path.Place(0f, 0f, st.Pz, out was[i * 3], out was[i * 3 + 1], out was[i * 3 + 2], out _, out _, out _, out _);
            }
            float on = path.CarrierAt(-400f);
            path.Trace(on, Ahead, len + 600f);
            for (int i = 0; i < layout.Length; i++)
            {
                var st = col.Records[layout[i]];
                if (MathF.Abs(st.Px) > 1e-3f || MathF.Abs(st.Py) > 1e-3f) continue;      // the spine: on the path itself
                path.Place(0f, 0f, st.Pz - 400f, out float px, out float py, out float pz, out _, out _, out _, out _);
                float dx = px - was[i * 3], dy = py - was[i * 3 + 1], dz = pz - was[i * 3 + 2];
                trailWorst = MathF.Max(trailWorst, MathF.Sqrt(dx * dx + dy * dy + dz * dz));
            }

            // a lap: every member stays outside the membrane's clearance
            for (float s = 0f; s < 2f * MathF.PI * R; s += 97f)
            {
                path.Trace(s, Ahead, len + 600f);
                foreach (int ri in layout)
                {
                    var st = col.Records[ri];
                    path.Place(st.Px, st.Py, st.Pz, out float px, out float py, out float pz, out _, out _, out _, out _);
                    float d = MathF.Sqrt(px * px + py * py + pz * pz);
                    nearest = MathF.Min(nearest, d);
                    if (d < membrane * clearance - 0.5f) inside++;
                }
            }

            // a shorter body, then the plain circle: the head starts a new stretch, and nothing at or behind it moves
            var before = new float[30];
            for (int k = 0; k < 10; k++) path.Point(head - 300f * k, out before[k * 3], out before[k * 3 + 1], out before[k * 3 + 2], out _, out _, out _);
            path.Retarget(col.ShapeAt(col.HurtTo), col.SwellRise, col.SwellOut, head);
            path.Retarget(default, 0f, 0f, head + 900f);
            for (int k = 0; k < 10; k++)
            {
                path.Point(head - 300f * k, out float x, out float y, out float z, out _, out _, out _);
                headJump = MathF.Max(headJump, MathF.Sqrt((x - before[k * 3]) * (x - before[k * 3]) + (y - before[k * 3 + 1]) * (y - before[k * 3 + 1]) + (z - before[k * 3 + 2]) * (z - before[k * 3 + 2])));
            }
            // the blend is smooth: the travel turns no more than a few degrees between two samples a step apart (the S of a
            // 31-crystal dragon turns 2.9 degrees a step on its own; this drops it from 100 crystals to that and to the circle at once)
            for (float s = head - 50f; s < head + 4000f; s += path.Step)
            {
                path.Point(s, out _, out _, out _, out float ax, out float ay, out float az);
                path.Point(s + path.Step, out _, out _, out _, out float bx, out float by, out float bz);
                float c = (ax * bx + ay * by + az * bz) / MathF.Sqrt((ax * ax + ay * ay + az * az) * (bx * bx + by * by + bz * bz));
                kinkWorst = MathF.Max(kinkWorst, MathF.Acos(MathF.Min(1f, c)) * 180f / MathF.PI);
            }
            Console.WriteLine($"        {col.Name}: S of {shape.Wave:0} u, rising {shape.Ay:0} u and weaving {shape.Ax:0} u, on a swell of {col.SwellWave:0} u; orbit radius {R:0} u");
        }
        Bar("B17 the serpent traces its own path", serpents > 0 && trailWorst < 1f && headJump < 0.01f && kinkWorst < 6f && inside == 0,
            $"{serpents} serpents; a member off the head's trail by {trailWorst:0.000} u; the path at and behind the head moved {headJump:0.000} u when the S changed, turning at most {kinkWorst:0.00} degrees a {12} u step; {inside} placements inside the clearance (nearest {nearest:0} u, clearance {membrane * clearance:0} u)");
    }

    // B14. A Space body is thinned (Garrett, 2026-12-13, decision 4B): decoded at a strand width of 0.6, every vertex is
    // 0.6 as far from its strand's own line as at 1 (the line is the decode at width ~0), so the body keeps its shape and
    // only its strands narrow.
    static void Thin(ShapeshifterLibrary lib, ShapeshifterGenome genome)
    {
        int n = lib.VertexCount * 3;
        float worst = 0f;
        for (int form = 0; form < lib.Forms.Length; form += 7)
        {
            var f = lib.Forms[form];
            float[] line = new float[n], full = new float[n], thin = new float[n];
            genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, line, null, 1e-6f);
            genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, full, null, 1f);
            genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, thin, null, 0.6f);
            double a = 0, b = 0;
            for (int i = 0; i < n; i += 3)
            {
                a += Math.Sqrt(Sq(full[i] - line[i]) + Sq(full[i + 1] - line[i + 1]) + Sq(full[i + 2] - line[i + 2]));
                b += Math.Sqrt(Sq(thin[i] - line[i]) + Sq(thin[i + 1] - line[i + 1]) + Sq(thin[i + 2] - line[i + 2]));
            }
            if (a > 0) worst = Math.Max(worst, (float)Math.Abs(b / a - 0.6));
        }
        Bar("B14 Space thins its strands", worst < 0.01f, $"at width 0.6 every strand is 0.6 as wide, worst off by {worst:0.0000}");
        static double Sq(double x) => x * x;
    }

    // B15. The tour (ShapeshifterTour, as it ships; Garrett, 2026-12-13, item 21): a shapeshifter held at a prism count
    // drifts through EVERY body of that count, from every start, and keeps coming back to each. For each count and each
    // start: two full rounds of drifts; every body must be visited in each round. Also reported: how many bodies only a
    // direct change reaches (no same-count line), and the most drifts between two visits to one body.
    static void Tour(ShapeshifterLibrary lib)
    {
        int n = lib.Forms.Length, missed = 0, direct = 0, worstGap = 0, starts = 0, drifts = 0, islands = 0, maxBodies = 0;
        var seen = new float[n];
        var queue = new int[n];
        var from = new int[n];
        for (int count = 1; count <= 20; count++)
        {
            var bodies = new System.Collections.Generic.List<int>();
            for (int i = 0; i < n; i++) if (!lib.Forms[i].IsPart && lib.Forms[i].PrismCount == count) bodies.Add(i);
            if (bodies.Count < 2) continue;
            maxBodies = Math.Max(maxBodies, bodies.Count);
            // islands: bodies of the count no same-count line joins (components of the line graph, both ways)
            var comp = new System.Collections.Generic.Dictionary<int, int>();
            foreach (int b in bodies) comp[b] = b;
            int Root(int x) { while (comp[x] != x) x = comp[x] = comp[comp[x]]; return x; }
            foreach (int b in bodies)
                foreach (int v in lib.Forms[b].Side)
                    if (comp.ContainsKey(v)) comp[Root(v)] = Root(b);
            var roots = new System.Collections.Generic.HashSet<int>();
            foreach (int b in bodies) roots.Add(Root(b));
            islands += roots.Count - 1;
            foreach (int start in bodies)
            {
                starts++;
                for (int i = 0; i < n; i++) seen[i] = float.NegativeInfinity;
                int at = start;
                float t = 0f;
                seen[at] = t;
                var last = new System.Collections.Generic.Dictionary<int, int> { [at] = 0 };
                var visited = new System.Collections.Generic.HashSet<int> { at };
                int steps = 0, rounds = 0;
                for (; steps < 8 * bodies.Count * bodies.Count && rounds < 2; steps++)
                {
                    int next = ShapeshifterTour.Next(lib, at, seen, queue, from, out _);
                    if (next < 0) break;
                    bool linked = System.Array.IndexOf(lib.Forms[at].Side, next) >= 0 || System.Array.IndexOf(lib.Forms[next].Side, at) >= 0;
                    if (!linked) direct++;
                    drifts++;
                    at = next;
                    t += 1f;
                    seen[at] = t;
                    if (last.TryGetValue(at, out int prev)) worstGap = Math.Max(worstGap, steps + 1 - prev);
                    last[at] = steps + 1;
                    visited.Add(at);
                    if (visited.Count == bodies.Count) { rounds++; visited.Clear(); visited.Add(at); }
                }
                if (rounds < 2) missed++;
            }
        }
        Bar("B15 a held count tours every body", missed == 0,
            $"{starts} starts, {missed} missed a body in two rounds; {direct} of {drifts} drifts were direct changes ({islands} extra islands of same-count lines across the 20 counts); " +
            $"most drifts between visits to one body {worstGap} (the largest count has {maxBodies} bodies)");
    }

    // B18. The recipes (ShapeshifterRecipes, as it ships; Garrett, 2026-12-13, items 5 and 12): every station of every
    // colony is one crystal of one element and one domain; a swarm converges to the largest colony whose recipe it
    // holds as a subset, and a colony splits only into what its members can make. Every case recipe_reference.json
    // holds (written by unity_export.py from ladder/recipes.py) must come out the same: the colony, its count, the
    // forms a split makes and what goes free.
    static void Recipes(ShapeshifterLibrary lib, string tablePath, string referencePath)
    {
        var table = ShapeshifterRecipes.Parse(File.ReadAllBytes(tablePath), lib);
        using var doc = JsonDocument.Parse(File.ReadAllText(referencePath));
        var keys = doc.RootElement.GetProperty("colonies");
        int keyBad = 0;
        for (int i = 0; i < keys.GetArrayLength(); i++)
            if (i >= lib.Colonies.Length || lib.Colonies[i].Key != keys[i].GetString()) keyBad++;
        int cases = 0, bad = 0, made = 0;
        string first = "";
        var split = new System.Collections.Generic.List<(int colony, int crystals)>();
        foreach (var c in doc.RootElement.GetProperty("cases").EnumerateArray())
        {
            cases++;
            var have = new int[ShapeshifterRecipes.Tokens];
            for (int t = 0; t < have.Length; t++) have[t] = c.GetProperty("have")[t].GetInt32();
            table.Converge(have, out int ci, out int n);
            var want = c.GetProperty("converge");
            bool ok = ci == want[0].GetInt32() && (ci < 0 || n == want[1].GetInt32());
            var members = (int[])have.Clone();
            table.Split(members, split);
            var ws = c.GetProperty("split");
            ok &= split.Count == ws.GetArrayLength();
            for (int k = 0; ok && k < split.Count; k++)
                ok &= split[k].colony == ws[k][0].GetInt32() && split[k].crystals == ws[k][1].GetInt32();
            for (int t = 0; ok && t < members.Length; t++) ok &= members[t] == c.GetProperty("left")[t].GetInt32();
            made += split.Count;
            if (!ok) { bad++; if (first.Length == 0) first = $"; first miss: case {cases}, game {(ci < 0 ? "-" : lib.Colonies[ci].Key)} {n}"; }
        }
        // every colony's own recipe at its top makes it (a form the roster names can be reached)
        int unreachable = 0;
        for (int ci = 0; ci < lib.Colonies.Length; ci++)
        {
            var col = lib.Colonies[ci];
            table.Converge((int[])table.Recipe(ci, col.Hi).Clone(), out int got, out int n);
            if (got != ci || n != col.Hi) unreachable++;
        }
        Bar("B18 recipes: converge, merge by subset, split", keyBad == 0 && bad == 0 && unreachable == 0 && cases > 0,
            $"{cases} swarms, {made} forms made, {bad} answered unlike the lab{first}; {unreachable} of {lib.Colonies.Length} colonies not reached from their own recipe");

        // B19. A colony a swarm merged into is born where the swarm met: its circle round the cell passes through there
        // (angle 0), its frame is orthonormal and its plane is as level as the point allows.
        float throughWorst = 0f, frameWorst = 0f;
        var rng = new Random(20261213);
        for (int k = 0; k < 200; k++)
        {
            float px = (float)(rng.NextDouble() * 2 - 1) * 900f, py = (float)(rng.NextDouble() * 2 - 1) * 900f, pz = (float)(rng.NextDouble() * 2 - 1) * 900f;
            if (k == 0) { px = 0f; pz = 0f; py = 500f; }            // straight above the centre
            var o = ShapeshifterOrbit.Through(10f, -20f, 30f, 10f + px, -20f + py, 30f + pz);
            o.Place(0f, 0f, 0f, 0f, out float wx, out float wy, out float wz, out _, out _, out _, out _);
            throughWorst = Math.Max(throughWorst, Math.Abs(wx - 10f - px) + Math.Abs(wy + 20f - py) + Math.Abs(wz - 30f - pz));
            float uu = o.Ux * o.Ux + o.Uy * o.Uy + o.Uz * o.Uz, nn = o.Nx * o.Nx + o.Ny * o.Ny + o.Nz * o.Nz, vv = o.Vx * o.Vx + o.Vy * o.Vy + o.Vz * o.Vz;
            float un = o.Ux * o.Nx + o.Uy * o.Ny + o.Uz * o.Nz, uv = o.Ux * o.Vx + o.Uy * o.Vy + o.Uz * o.Vz;
            frameWorst = Math.Max(frameWorst, Math.Abs(uu - 1f) + Math.Abs(nn - 1f) + Math.Abs(vv - 1f) + Math.Abs(un) + Math.Abs(uv));
        }
        Bar("B19 a merged colony circles through where its swarm met", throughWorst < 0.05f && frameWorst < 1e-4f,
            $"200 meeting points; the circle passes within {throughWorst:0.000} u of each, frames off by {frameWorst:0.000000}");
    }

    // B25. The crowd's choice (ShapeshifterRecipes.Choose, as it ships; Garrett, 2026-12-18, "yes" to the transitions
    // study's recommendation 4: the form whose prisms fit best). Every crowd choose_reference.json holds (written by
    // fauna_kit/shapeshifter/transitions/choose_reference.py, the transition model's merge line for line) must come out
    // the same: the route, the colony, its count and the bodies taken, in order.
    static void Choose(ShapeshifterLibrary lib, string tablePath, string referencePath)
    {
        var table = ShapeshifterRecipes.Parse(File.ReadAllBytes(tablePath), lib);
        using var doc = JsonDocument.Parse(File.ReadAllText(referencePath));
        int keyBad = 0;
        var keys = doc.RootElement.GetProperty("colonies");
        for (int i = 0; i < keys.GetArrayLength(); i++)
            if (i >= lib.Colonies.Length || lib.Colonies[i].Key != keys[i].GetString()) keyBad++;
        int cases = 0, bad = 0, crystalRoute = 0, prismRoute = 0, smallBig = 0, bigWithFloor = 0, spikyChosen = 0, smallSpiky = 0, zeroFloorBad = 0;
        string first = "";
        // the spiky floor (ShapeshifterFauna.leastSpikySwarm, off by default): these colonies only from 10 bodies or more
        var spiky = new int[lib.Colonies.Length];
        var none = new int[lib.Colonies.Length];
        for (int i = 0; i < lib.Colonies.Length; i++)
            if (lib.Colonies[i].Key is "lionfish" or "mantis_shrimp" or "seadragon") spiky[i] = 10;
        var taken = new System.Collections.Generic.List<int>();
        var floored = new System.Collections.Generic.List<int>();
        var watch = new System.Diagnostics.Stopwatch();
        foreach (var c in doc.RootElement.GetProperty("cases").EnumerateArray())
        {
            cases++;
            var bodies = c.GetProperty("bodies");
            int n = bodies.GetArrayLength();
            var token = new int[n]; var prisms = new int[n]; var minted = new int[n][];
            for (int i = 0; i < n; i++)
            {
                var b = bodies[i];
                token[i] = b[0].GetInt32(); prisms[i] = b[1].GetInt32();
                minted[i] = new int[b[2].GetArrayLength()];
                for (int j = 0; j < minted[i].Length; j++) minted[i][j] = b[2][j].GetInt32();
            }
            watch.Start();
            var route = table.Choose(n, token, prisms, minted, taken, out int ci, out int k);
            watch.Stop();
            string want = c.GetProperty("route").GetString() ?? "";
            string got = route == ShapeshifterRecipes.Route.Crystals ? "crystals" : route == ShapeshifterRecipes.Route.Prisms ? "prisms" : "";
            bool ok = got == want && ci == c.GetProperty("colony").GetInt32() && (ci < 0 || k == c.GetProperty("crystals").GetInt32());
            var wt = c.GetProperty("taken");
            ok &= taken.Count == wt.GetArrayLength();
            for (int i = 0; ok && i < taken.Count; i++) ok &= taken[i] == wt[i].GetInt32();
            // with the game's floor (a Big only from 6 bodies or more), no Big comes from fewer
            if (table.Choose(n, token, prisms, minted, floored, out int fc, out _, 7, 6) != ShapeshifterRecipes.Route.None && lib.Colonies[fc].Tier == 1)
            {
                bigWithFloor++;
                if (floored.Count < 6) smallBig++;
            }
            if (table.Choose(n, token, prisms, minted, floored, out int sc, out _, 7, 6, spiky) != ShapeshifterRecipes.Route.None && spiky[sc] > 0)
            {
                spikyChosen++;
                if (floored.Count < 10) smallSpiky++;
            }
            // a floor table of zeros changes nothing
            if (table.Choose(n, token, prisms, minted, floored, out int zc, out int zk, 7, 0, none) != route || zc != ci || (ci >= 0 && zk != k)) zeroFloorBad++;
            if (route == ShapeshifterRecipes.Route.Crystals) crystalRoute++;
            if (route == ShapeshifterRecipes.Route.Prisms) prismRoute++;
            if (!ok) { bad++; if (first.Length == 0) first = $"; first miss: crowd {cases} of {n}, game {got} {(ci < 0 ? "-" : lib.Colonies[ci].Key)} {k}, lab {want}"; }
        }
        Bar("B25 the crowd picks the form whose prisms fit best", keyBad == 0 && bad == 0 && cases > 0 && smallBig == 0 && smallSpiky == 0 && zeroFloorBad == 0,
            $"{cases} crowds ({crystalRoute} by crystals, {prismRoute} by prisms), {bad} answered unlike the model{first}; " +
            $"with the 6-body floor {bigWithFloor} Big, {smallBig} from fewer bodies; with the spiky 10-body floor {spikyChosen} spiky, " +
            $"{smallSpiky} from fewer; a zero floor table changed {zeroFloorBad}; {watch.Elapsed.TotalMilliseconds / Math.Max(1, cases):0.00} ms a choice");
    }

    // B26. A merged colony grows into its size by eating (ShapeshifterGrowth, as ShapeshifterColony.Growth.cs ships it;
    // Garrett, 2026-12-19): full mass is size 1, half mass the cube root of a half, a colony eating from a quarter of
    // its mass to all of it reaches size 1 without the shown size ever moving more than rate*dt in a frame, and a colony
    // not yet weighed counts as paid.
    static void Growth()
    {
        const float full = 100f, growSeconds = 4f, dt = 1f / 30f;
        float atFull = ShapeshifterGrowth.SizeFor(ShapeshifterGrowth.PaidShare(full, 0f, full));
        float atHalf = ShapeshifterGrowth.SizeFor(ShapeshifterGrowth.PaidShare(full * 0.5f, 0f, full));
        float unweighed = ShapeshifterGrowth.PaidShare(10f, 0f, 0f);
        float brought = full * 0.25f, eaten = 0f;
        float growFrom = ShapeshifterGrowth.SizeFor(ShapeshifterGrowth.PaidShare(brought, eaten, full));
        float shown = growFrom, maxStep = ShapeshifterGrowth.Rate(growFrom, growSeconds) * dt, worst = 0f;
        int frames = 0;
        for (; frames < 100000 && shown != 1f; frames++)
        {
            if (eaten < full - brought) eaten = Math.Min(full - brought, eaten + 0.05f);
            float to = ShapeshifterGrowth.SizeFor(ShapeshifterGrowth.PaidShare(brought, eaten, full));
            if (to >= 0.9999f) to = 1f;
            float next = ShapeshifterGrowth.Step(shown, to, growFrom, growSeconds, dt);
            worst = Math.Max(worst, Math.Abs(next - shown));
            shown = next;
        }
        bool ok = Math.Abs(atFull - 1f) < 1e-6f && Math.Abs(atHalf - 0.7937f) < 1e-4f && unweighed == 1f &&
                  shown == 1f && worst <= maxStep * (1f + 1e-5f);
        Bar("B26 a merged colony grows into its size by eating", ok,
            $"full {atFull:0.0000}, half {atHalf:0.0000}, unweighed paid {unweighed}; from 0.25 mass ({growFrom:0.0000}) to size {shown} in {frames} frames, " +
            $"largest step {worst:0.000000} <= {maxStep:0.000000}");
    }

    // B28. The skeleton a merge sheds (DRAFT, ShapeshifterFauna.shedSkeletonOnMerge; transitions study rec 2). Every crowd
    // of choose_reference.json is chosen as the game chooses (B25), then the bodies taken are held to the form: no prism
    // may be made or lost. Today the prisms over the form implode into nothing; with the skeleton rule each one is shed
    // into the cell (brought == seated + shed), and a form short of prisms sheds nothing and grows the rest by eating.
    static void Skeleton(ShapeshifterLibrary lib, string tablePath, string referencePath)
    {
        var table = ShapeshifterRecipes.Parse(File.ReadAllBytes(tablePath), lib);
        using var doc = JsonDocument.Parse(File.ReadAllText(referencePath));
        var taken = new System.Collections.Generic.List<int>();
        int merges = 0, over = 0, under = 0, exact = 0, bad = 0;
        long brought = 0, seated = 0, shedTotal = 0, vanishToday = 0, owed = 0, lostWithRule = 0;
        string first = "";
        foreach (var c in doc.RootElement.GetProperty("cases").EnumerateArray())
        {
            var bodies = c.GetProperty("bodies");
            int n = bodies.GetArrayLength();
            var token = new int[n]; var prisms = new int[n]; var minted = new int[n][];
            for (int i = 0; i < n; i++)
            {
                var b = bodies[i];
                token[i] = b[0].GetInt32(); prisms[i] = b[1].GetInt32();
                minted[i] = new int[b[2].GetArrayLength()];
                for (int j = 0; j < minted[i].Length; j++) minted[i][j] = b[2][j].GetInt32();
            }
            if (table.Choose(n, token, prisms, minted, taken, out int ci, out int k) == ShapeshifterRecipes.Route.None) continue;
            merges++;
            int m = taken.Count;
            var have = new int[m]; var shed = new int[m];
            int pin = 0;
            for (int i = 0; i < m; i++) { have[i] = prisms[taken[i]]; pin += have[i]; }
            int form = table.Prisms(ci, k);
            int s = ShapeshifterRecipes.ShedPlan(form, m, have, shed);
            int sum = 0; bool each = true;
            for (int i = 0; i < m; i++) { sum += shed[i]; each &= shed[i] >= 0 && shed[i] <= have[i]; }
            // conserved: what the bodies brought is what the form seats plus what is shed (over), or the form seats
            // all of it and owes the rest (under: grown by eating, PR 2985)
            int kept = pin - s;
            bool ok = each && sum == s && (pin > form ? s == pin - form && kept == form : s == 0);
            if (!ok) { bad++; if (first == "") first = $"; first: colony {ci} at {k}, brought {pin}, form {form}, shed {s}"; }
            if (pin > form) { over++; vanishToday += pin - form; } else if (pin < form) { under++; owed += form - pin; } else exact++;
            brought += pin; seated += Math.Min(pin, form); shedTotal += s;
            lostWithRule += pin - Math.Min(pin, form) - s;
        }
        Bar("B28 a merge's spare prisms are shed as a skeleton, none lost", merges > 0 && bad == 0 && lostWithRule == 0 && brought == seated + shedTotal,
            $"{merges} merges ({over} bring more than the form, {exact} exact, {under} fewer); brought {brought} = seated {seated} + shed {shedTotal}; " +
            $"today {vanishToday} vanish, with the rule 0 ({lostWithRule}); {owed} owed are grown by eating{first}");
    }

    // B29. Six giants circle inside a cell and never meet (ShapeshifterSeats, the Volvox cell's globes): over a whole turn
    // the nearest two of the six are one radius apart and no nearer, no seat comes nearer than 0.58 of a radius to a cube's
    // corner direction at the same distance (where the cell stands its own world), each circle comes back from the lean
    // and heading the topology carries as itself, and the six wear two of each team with no colour made or lost.
    static void Seats()
    {
        const float R = 800f;
        var o = new ShapeshifterOrbit[ShapeshifterSeats.Count];
        var zero = new float[o.Length];
        for (int s = 0; s < o.Length; s++)
            o[s] = ShapeshifterSeats.Circle(s, 10f, -20f, 30f, R).AsAround(out _, out _, out zero[s]);
        float nearest = float.MaxValue, corner = float.MaxValue, off = 0f;
        var at = new (float x, float y, float z)[o.Length];
        for (int k = 0; k < 720; k++)
        {
            float a = k * MathF.PI / 360f;
            for (int s = 0; s < o.Length; s++)
            {
                float angle = a + ShapeshifterSeats.Phase(s);
                o[s].Place(angle + zero[s], 0f, 0f, 0f, out at[s].x, out at[s].y, out at[s].z, out _, out _, out _, out _);
                ShapeshifterSeats.Circle(s, 10f, -20f, 30f, R).Place(angle, 0f, 0f, 0f, out float x, out float y, out float z, out _, out _, out _, out _);
                off = MathF.Max(off, Far(at[s], (x, y, z)));
                for (int c = 0; c < 8; c++)
                {
                    float h = R / MathF.Sqrt(3f);
                    corner = MathF.Min(corner, Far(at[s], (10f + ((c & 1) == 0 ? h : -h), -20f + ((c & 2) == 0 ? h : -h), 30f + ((c & 4) == 0 ? h : -h))));
                }
            }
            for (int s = 0; s < o.Length; s++)
                for (int b = 0; b < s; b++) nearest = MathF.Min(nearest, Far(at[s], at[b]));
        }
        var teams = new int[5];
        bool worn = true;
        for (int s = 0; s < o.Length; s++)
        {
            int team = ShapeshifterSeats.TeamOf(s);
            teams[team]++;
            var seen = new System.Collections.Generic.HashSet<int>();
            for (int d = 1; d <= 4; d++) seen.Add(ShapeshifterSeats.Worn(d, 4, team));
            worn &= seen.Count == 4 && ShapeshifterSeats.Worn(4, 4, team) == team && ShapeshifterSeats.Worn(3, 4, team) == 3;
        }
        bool ok = nearest > 0.999f * R && corner > 0.58f * R && off < 0.01f * R && worn && teams[1] == 2 && teams[2] == 2 && teams[4] == 2 && teams[3] == 0;
        Bar("B29 six seated giants never meet, and leave the cube's corners free", ok,
            $"nearest two {nearest / R:0.000} R, nearest a corner {corner / R:0.000} R, off its own circle {off:0.000} u; teams {teams[1]}/{teams[2]}/{teams[4]}, worn colours {(worn ? "whole" : "BROKEN")}");
    }

    static float Far((float x, float y, float z) a, (float x, float y, float z) b) =>
        MathF.Sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y) + (a.z - b.z) * (a.z - b.z));
}
