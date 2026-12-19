// Flies every murmuration rule headless with the SHIPPED core (MurmurationCore.cs) at the game's flock size, and holds
// each to its lab card's signature (Tools/Build/murmuration_lab/species/<name>/card.md, schooling_lab's
// flashburst-sardine). Vessels are played by a striker that dives through the flock, as in the lab.
//
//   --frames <dir>     also write <dir>/<rule>.json (positions a recorded step, the striker, colour keys) for render.py
//   --dump-params <f>  write every rule's MurmurationParams.Lab numbers as JSON (author_murmuration_cell.py writes them
//                      into the species data assets, so the assets and this harness fly the same numbers)
using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Reflection;
using System.Text;
using CosmicShore.Gameplay;

static class Program
{
    /// <summary>The game's flock size: six of each of the four elements (author_murmuration_cell.py).</summary>
    const int N = 24;
    static int s_fail;

    static void Bar(string rule, string what, bool ok, string value)
    {
        Console.WriteLine($"  {(ok ? "ok  " : "FAIL")} {what,-46} {value}");
        if (!ok) { s_fail++; Console.WriteLine($"       ^ {rule}"); }
    }

    static int Main(string[] args)
    {
        string frames = null, dump = null;
        for (int i = 0; i < args.Length - 1; i++)
        {
            if (args[i] == "--frames") frames = args[i + 1];
            if (args[i] == "--dump-params") dump = args[i + 1];
        }
        if (dump != null) DumpParams(dump);
        if (frames != null) Directory.CreateDirectory(frames);

        Spindle(frames);
        Kite(frames);
        Hourglass(frames);
        Flashburst(frames);

        Console.WriteLine(s_fail == 0 ? "\nPASS: every rule flies its card's signature at the game's flock size"
                                      : $"\nFAIL: {s_fail} bar(s)");
        return s_fail == 0 ? 0 : 1;
    }

    static MurmurationCore Seed(MurmurationRule rule, int seed, float spread = 6f)
    {
        var core = new MurmurationCore(MurmurationParams.Lab(rule), seed);
        var rng = new Random(seed * 7 + 1);
        float G() => (float)(Math.Sqrt(-2 * Math.Log(1 - rng.NextDouble())) * Math.Cos(2 * Math.PI * rng.NextDouble()));
        for (int i = 0; i < N; i++) core.Add(new Vector3(G(), G(), G()) * spread, new Vector3(G(), G(), G()));
        return core;
    }

    // ── a striker that dives through the flock every period steps (the lab's striker_update) ──
    sealed class Striker
    {
        public Vector3 Pos, Vel; public bool Active; public int T0 = -100000;
        readonly int _period, _start; readonly float _r, _speed; readonly Random _rng;
        public Striker(int period, int start, float r, float speed, int seed)
        { _period = period; _start = start; _r = r; _speed = speed; _rng = new Random(seed); }
        public void Update(int t, Vector3 com, float dt)
        {
            if (t - T0 >= _period && t >= _start)
            {
                var d = new Vector3((float)_rng.NextDouble() - 0.5f, (float)_rng.NextDouble() - 0.5f, (float)_rng.NextDouble() - 0.5f);
                d = Vector3.Normalize(d);
                Pos = com + d * _r; Vel = -d * _speed; Active = true; T0 = t;
            }
            if (!Active) return;
            var to = com - Pos; float dist = to.Length();
            if (Vector3.Dot(to, Vel) > 0) { var v = 0.95f * Vel + 0.05f * to / (dist + 1e-9f) * _speed; Vel = Vector3.Normalize(v) * _speed; }
            Pos += Vel * dt;
            if (dist > _r * 1.05f && Vector3.Dot(to, Vel) < 0) Active = false;
        }
    }

    static void Spindle(string frames)
    {
        Console.WriteLine("Spindle Swifts (card: mill L +0.97, R -0.97, balance 0.94, 1.8 swaps a bird)");
        var c = Seed(MurmurationRule.SpindleSwifts, 2);
        var rec = new Recorder("spindle-swifts", c);
        float mL = 0, mR = 0, bal = 0; int m = 0;
        for (int t = 0; t < 600; t++)
        {
            c.Step(ReadOnlySpan<MurmurationThreat>.Empty);
            if (t >= 300) { var s = c.Measure(); mL += s.MillLeft; mR += s.MillRight; bal += s.Balance; m++; }
            rec.Frame(t, null, i => c.Born[i]);
        }
        mL /= m; mR /= m; bal /= m;
        float swaps = c.Swaps / (float)N;
        Bar("spindle", "left vortex mills one way (> +0.6)", mL > 0.6f, mL.ToString("0.00"));
        Bar("spindle", "right vortex mills the other (< -0.6)", mR < -0.6f, mR.ToString("0.00"));
        Bar("spindle", "both vortices hold birds (balance > 0.5)", bal > 0.5f, bal.ToString("0.00"));
        Bar("spindle", "birds cross the waist (0.5..4 a bird)", swaps > 0.5f && swaps < 4f, swaps.ToString("0.0"));
        rec.Save(frames);
    }

    static void Kite(string frames)
    {
        Console.WriteLine("Kite Tail (card: tail arc 64 head radii at N=300)");
        var c = Seed(MurmurationRule.KiteTail, 4);
        var rec = new Recorder("kite-tail", c);
        float ratio = 0; int m = 0;
        for (int t = 0; t < 700; t++)
        {
            c.Step(ReadOnlySpan<MurmurationThreat>.Empty);
            if (t >= 350) { c.KiteShape(out float hr, out float arc); ratio += arc / hr; m++; }
            rec.Frame(t, null, i => -1);
        }
        ratio /= m;
        var sig = c.Measure();
        Bar("kite", "a long tail (arc over head radius > 10)", ratio > 10f, ratio.ToString("0.0"));
        Bar("kite", "the flock stays one kite (extent < 40)", sig.Extent < 40f, sig.Extent.ToString("0.0"));
        rec.Save(frames);
    }

    static void Hourglass(string frames)
    {
        Console.WriteLine("Hourglass Swarm (card: parts round the striker, then re-merges)");
        var c = Seed(MurmurationRule.HourglassSwarm, 11);
        var st = new Striker(300, 60, 34f, 4f, 5);
        var rec = new Recorder("hourglass-swarm", c);
        var thr = new MurmurationThreat[1];
        float threatNeck = 0, calmNeck = 0; int nt = 0, nc = 0;
        for (int t = 0; t < 700; t++)
        {
            var com = c.Centre();
            st.Update(t, com, c.P.Dt);
            int count = st.Active ? 1 : 0;
            thr[0] = new MurmurationThreat { C = st.Pos, V = st.Vel, R = 0.5f };
            c.Step(new ReadOnlySpan<MurmurationThreat>(thr, 0, count));
            if (t > 100)
            {
                if (c.Alarm > 0.5f) { threatNeck += c.NeckRatio(); nt++; }
                else if (c.Alarm < 0.1f && st.T0 > 0) { calmNeck += c.NeckRatio(); nc++; }
            }
            rec.Frame(t, st.Active ? st.Pos : (Vector3?)null, i => Vector3.Dot(c.Pos[i] - com, c.SplitAxis) >= 0 ? 0 : 1);
        }
        threatNeck = nt > 0 ? threatNeck / nt : 1f; calmNeck = nc > 0 ? calmNeck / nc : 0f;
        Bar("hourglass", "a neck opens under threat (< 0.5)", threatNeck < 0.5f, threatNeck.ToString("0.00"));
        Bar("hourglass", "it pours back into one when calm (> 0.5)", calmNeck > 0.5f, calmNeck.ToString("0.00"));
        rec.Save(frames);
    }

    static void Flashburst(string frames)
    {
        Console.WriteLine("Flashburst Sardine (genome: polar 0.78 calm; bursts from a hunter, snaps back)");
        var c = Seed(MurmurationRule.Flashburst, 3, 3f);
        var st = new Striker(300, 150, 30f, 4f, 9);
        var rec = new Recorder("flashburst-sardine", c);
        var thr = new MurmurationThreat[1];
        int lastFlash = -1; float polar = 0; int np = 0; float calmExt = 0; int nce = 0; float burstExt = 0; float afterExt = 0; int na = 0;
        for (int t = 0; t < 700; t++)
        {
            var com = c.Centre();
            st.Update(t, com, c.P.Dt);
            int count = st.Active ? 1 : 0;
            thr[0] = new MurmurationThreat { C = st.Pos, V = st.Vel, R = 0.5f };
            c.Step(new ReadOnlySpan<MurmurationThreat>(thr, 0, count));
            var s = c.Measure();
            if (t > 80 && t < 150) { polar += s.Polar; np++; calmExt += s.Extent; nce++; }
            if (c.Flash > 0.5f) burstExt = MathF.Max(burstExt, s.Extent);
            if (c.Flash > 0.5f) lastFlash = t;
            bool clear = !st.Active || Vector3.Distance(st.Pos, com) > c.P.SenseR;
            if (lastFlash > 0 && t - lastFlash > 40 && clear) { afterExt += s.Extent; na++; }
            rec.Frame(t, st.Active ? st.Pos : (Vector3?)null, i => c.Flash > 0.3f ? 1 : 0);
        }
        polar /= Math.Max(1, np); calmExt /= Math.Max(1, nce); afterExt /= Math.Max(1, na);
        Bar("flashburst", "a polarised school when calm (polar > 0.5)", polar > 0.5f, polar.ToString("0.00"));
        Bar("flashburst", "the flash opens the ball (extent x > 1.5)", burstExt > 1.5f * calmExt, (burstExt / calmExt).ToString("0.00"));
        Bar("flashburst", "it snaps back (extent after < 1.4x calm)", afterExt < 1.4f * calmExt, (afterExt / calmExt).ToString("0.00"));
        rec.Save(frames);
    }

    sealed class Recorder
    {
        readonly string _name; readonly MurmurationCore _c; readonly StringBuilder _sb = new(); bool _first = true;
        public Recorder(string name, MurmurationCore c) { _name = name; _c = c; _sb.Append("{\"frames\":["); }
        public void Frame(int t, Vector3? striker, Func<int, int> key)
        {
            if (t % 3 != 0) return;
            if (!_first) _sb.Append(','); _first = false;
            _sb.Append("{\"p\":[");
            bool f = true;
            for (int i = 0; i < _c.Alive.Length; i++)
            {
                if (!_c.Alive[i]) continue;
                if (!f) _sb.Append(','); f = false;
                var p = _c.Pos[i]; var v = _c.Vel[i];
                _sb.Append(FormattableString.Invariant($"[{p.X:0.###},{p.Y:0.###},{p.Z:0.###},{v.X:0.###},{v.Y:0.###},{v.Z:0.###},{key(i)}]"));
            }
            _sb.Append(']');
            if (striker is Vector3 s) _sb.Append(FormattableString.Invariant($",\"s\":[{s.X:0.###},{s.Y:0.###},{s.Z:0.###}]"));
            _sb.Append('}');
        }
        public void Save(string dir)
        {
            if (dir == null) return;
            File.WriteAllText(Path.Combine(dir, _name + ".json"), _sb.ToString() + "]}");
        }
    }

    static void DumpParams(string path)
    {
        var sb = new StringBuilder("{\n");
        var rules = (MurmurationRule[])Enum.GetValues(typeof(MurmurationRule));
        for (int r = 0; r < rules.Length; r++)
        {
            var p = MurmurationParams.Lab(rules[r]);
            sb.Append($"  \"{rules[r]}\": {{");
            var fields = typeof(MurmurationParams).GetFields(BindingFlags.Public | BindingFlags.Instance);
            for (int i = 0; i < fields.Length; i++)
            {
                object v = fields[i].GetValue(p);
                string s = v is float fl ? fl.ToString("R", System.Globalization.CultureInfo.InvariantCulture)
                         : v is MurmurationRule mr ? ((int)mr).ToString() : Convert.ToString(v, System.Globalization.CultureInfo.InvariantCulture);
                sb.Append($"\"{fields[i].Name}\": {s}{(i < fields.Length - 1 ? ", " : "")}");
            }
            sb.Append(r < rules.Length - 1 ? "},\n" : "}\n");
        }
        File.WriteAllText(path, sb.Append("}\n").ToString());
    }
}
