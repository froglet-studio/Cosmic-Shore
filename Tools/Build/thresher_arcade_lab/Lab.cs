// The Thresher arcade lab: a headless judge for the three Thresher games that had none (Jackstraw, Haul, Harvest).
// It flies the SHIPPED ThresherChainSolver + ThresherChainLinks with the SHIPPED dials (ThresherConfig.asset) on a
// simple hull (a set speed, the prefab's flat 120 deg/s turn, steered at a point the way AIPilot is handed one) and
// applies ThresherExecutor's contact rules (a prism is a sphere of half its box diagonal; the ball adds its radius, a
// chain link the cut radius; the ball hits once per contact, the chain once per frame).
//
//   haul      one bale, Mass Mode: how much the ball STEALS and how much the chain and hull DESTROY, per orbit radius,
//             and under HaulController's own steering rule
//   harvest   one wheel sheaf per rung, the reaper's own plan (mow lap, climb, axle dive): prisms destroyed a cycle
//   jackstraw two hunters on JackstrawHunter's rule (and one against a pilot who only flies laps): strikes a minute
//
// What it does NOT fly: the rope's tug on the ship, the plant (LT), the windmill, the sticks' cost to the ball, the
// autopilot's own sling policy, a person. Numbers from here are a first estimate, to be replaced by a played match.
// Run: py Tools/Build/thresher_arcade_lab/run.py [haul|harvest|jackstraw]
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using CosmicShore.Gameplay;
using UnityEngine;

static class Lab
{
    const string Asset = "Assets/_SO_Assets/VesselActions/Thresher/ThresherConfig.asset";
    const float Dt = 1f / 60f;
    const float ChainCut = 0.6f;          // chainCutRadius
    const int Links = 24;                 // chainLinks
    const float VesselHit = 4f;           // vesselHitRadius
    const float HitCooldown = 1f;         // vesselHitCooldownSeconds
    const float TurnRate = 120f;          // Thresher.prefab Pitch/YawScaler, RotationThrottleScaler 0
    const float HullRam = 3f;             // the hull's own reach on a prism it flies into (VesselDamagePrismEffect)
    const float EnergyMax = 70f, ExplosionDiameter = 45f, PerUnit = 0.1f, MinInterval = 0.08f;

    static ThresherChainSettings S;

    static ThresherChainSettings LoadSettings()
    {
        var dials = new ThresherDials();
        bool inDials = false;
        foreach (var raw in File.ReadAllLines(Asset))
        {
            if (raw.StartsWith("  dials:")) { inDials = true; continue; }
            if (inDials && !raw.StartsWith("    ")) break;
            if (!inDials) continue;
            var kv = raw.Trim().Split(':', 2);
            var f = typeof(ThresherDials).GetField(kv[0], BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
            if (f == null) { Console.Error.WriteLine($"no dial {kv[0]}"); continue; }
            var v = kv[1].Trim();
            if (f.FieldType == typeof(bool)) f.SetValue(dials, v == "1");
            else if (f.FieldType == typeof(float)) f.SetValue(dials, float.Parse(v, System.Globalization.CultureInfo.InvariantCulture));
            else if (f.FieldType == typeof(int)) f.SetValue(dials, int.Parse(v));
        }
        return dials.ToSettings();
    }

    // ── maths the stubs do not carry ──

    static Vector3 Turn(Vector3 from, Vector3 to, float maxRad)
    {
        if (to.sqrMagnitude < 1e-8f) return from;
        float ang = Mathf.Acos(Mathf.Clamp(Vector3.Dot(from, to), -1f, 1f));
        if (ang <= maxRad || ang < 1e-5f) return to;
        var axis = Vector3.Cross(from, to);
        if (axis.sqrMagnitude < 1e-8f) axis = Vector3.Cross(from, Mathf.Abs(from.y) < 0.9f ? Vector3.up : Vector3.right);
        axis = axis.normalized;
        return (from * Mathf.Cos(maxRad) + Vector3.Cross(axis, from) * Mathf.Sin(maxRad)).normalized;
    }

    static float SegDist(Vector3 p, Vector3 a, Vector3 b)
    {
        var ab = b - a; float L = ab.sqrMagnitude;
        float t = L > 1e-8f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / L) : 0f;
        return (a + ab * t - p).magnitude;
    }

    static Vector3 Fib(int k, int n)
    {
        float y = 1f - 2f * (k + 0.5f) / n, s = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y)), a = 2.39996323f * k;
        return new Vector3(Mathf.Cos(a) * s, y, Mathf.Sin(a) * s);
    }

    // ── the hull: a set speed, a flat turn rate, steered at a point ──

    sealed class Hull
    {
        public Vector3 Pos, Fwd, Up, PrevPos, BallFrom;
        public float Speed;
        public ThresherChainSolver Solver;
        public ThresherChainLinks Chain;

        public Hull(Vector3 pos, Vector3 fwd, float speed)
        {
            Pos = PrevPos = pos; Fwd = fwd.normalized; Speed = speed;
            Up = Vector3.Cross(Fwd, Mathf.Abs(Fwd.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            Solver = new ThresherChainSolver(S);
            Chain = new ThresherChainLinks(Links);
            Solver.Reset(Pos, Fwd, Fwd * Speed);
            Chain.Reset(Pos, Solver.BallPosition);
        }

        public Vector3 Velocity => Fwd * Speed;
        public Vector3 Ball => Solver.BallPosition;

        public void Step(Vector3 aim, float rt)
        {
            Fwd = Turn(Fwd, (aim - Pos).normalized, TurnRate * Mathf.Deg2Rad * Dt);
            var up = Vector3.ProjectOnPlane(Up, Fwd);
            Up = up.sqrMagnitude > 1e-6f ? up.normalized : Vector3.Cross(Fwd, Vector3.right).normalized;
            var vel = Fwd * Speed;
            Solver.AnalogTriggers(0f, rt, 0.97f, 0.9f, Pos, vel, Up, Dt);
            var r = Solver.Step(Pos, vel, Solver.Rigidity < 0.5f, Speed, Dt);
            BallFrom = r.BallFrom;
            PrevPos = Pos;
            Pos += vel * Dt;
            Chain.Step(Pos, Solver.BallPosition, Solver.Length, iterations: ThresherChainLinks.IterationsFor(Links));
        }
    }

    // ── prisms and the executor's contact rules ──

    sealed class P { public Vector3 C; public float Half; public bool Own, Shield, Dead, Core, Stalk; }

    sealed class Tally
    {
        public int Stolen, Sliced, Rammed, BallKills, BlastKills, ShieldsPopped, Armoured, Blasts;
        public float Bank, NextExplosion;
        public HashSet<P> Touching = new(), TouchingNext = new();
        public int Destroyed => Sliced + Rammed + BallKills + BlastKills;
    }

    /// <summary>One frame of ball, chain and hull against <paramref name="prisms"/>. <paramref name="blastCap"/> is the
    /// Space-scaled diameter cap (x4 at rest, x6 at Space 5).</summary>
    static void Contact(Hull h, List<P> prisms, Tally t, bool massMode, float time, float blastCap)
    {
        // The ball's sweep, nearest first (ThresherExecutor.SweepBall), one hit per contact.
        Vector3 from = h.BallFrom, to = h.Ball;
        var hits = new List<(float d, P p)>();
        foreach (var p in prisms)
            if (!p.Dead && SegDist(p.C, from, to) <= S.BallRadius + p.Half) hits.Add(((p.C - from).sqrMagnitude, p));
        hits.Sort((a, b) => a.d.CompareTo(b.d));
        t.TouchingNext.Clear();
        foreach (var (_, p) in hits)
        {
            if (p.Dead) continue;
            t.TouchingNext.Add(p);
            if (t.Touching.Contains(p)) continue;
            if (massMode)
            {
                if (p.Own) { if (!p.Shield) { p.Shield = true; t.Armoured++; } }
                else if (p.Shield) { p.Shield = false; t.ShieldsPopped++; }
                else { p.Own = true; t.Stolen++; t.Bank = Mathf.Min(EnergyMax, t.Bank + 0.5f); }
                continue;
            }
            bool hot = ThresherChainSolver.IsSmash(h.Solver.BallSpeed, S);
            if (p.Own && !hot) break;   // a bounce ends the frame's path
            if (p.Shield) { p.Shield = false; t.ShieldsPopped++; } else { p.Dead = true; t.BallKills++; }
            h.Solver.RegisterHit(ThresherChainSolver.KeepAfterHit(h.Solver.BallSpeed, S));
            if ((hot || t.Bank > 0f) && time >= t.NextExplosion)
            {
                t.NextExplosion = time + MinInterval;
                float radius = 0.5f * ExplosionDiameter * Mathf.Min(blastCap, 1f + PerUnit * t.Bank);
                foreach (var q in prisms)
                {
                    if (q.Dead || (q.C - p.C).magnitude > radius) continue;
                    if (q.Shield) { q.Shield = false; t.ShieldsPopped++; } else { q.Dead = true; t.BlastKills++; }
                }
                t.Bank = 0f; t.Blasts++;
            }
        }
        (t.Touching, t.TouchingNext) = (t.TouchingNext, t.Touching);

        // The chain's cut (ThresherExecutor.CutWithChain): every link segment, once a prism a frame, in Mass Mode too.
        var pts = h.Chain.Points;
        foreach (var p in prisms)
        {
            if (p.Dead) continue;
            bool touched = false;
            for (int s = 0; s < pts.Length - 1 && !touched; s++)
                touched = SegDist(p.C, pts[s], pts[s + 1]) <= ChainCut + p.Half;
            if (!touched) continue;
            if (p.Own) { if (!p.Shield) { p.Shield = true; t.Armoured++; } continue; }
            if (p.Shield) { p.Shield = false; t.ShieldsPopped++; continue; }
            p.Dead = true; t.Sliced++; t.Bank = Mathf.Min(EnergyMax, t.Bank + 1f);
        }

        // The hull itself breaks what it flies into (the Squirrel's VesselDamagePrismEffect, kept on the fork).
        foreach (var p in prisms)
        {
            if (p.Dead || p.Own || SegDist(p.C, h.PrevPos, h.Pos) > HullRam + p.Half) continue;
            if (p.Shield) { p.Shield = false; t.ShieldsPopped++; } else { p.Dead = true; t.Rammed++; }
        }
    }

    // ── HAUL ──

    static List<P> Bale(int shells, bool crust)
    {
        float half = 0.5f * new Vector3(7, 7, 7).magnitude;
        var list = new List<P> { new P { C = Vector3.zero, Half = half } };
        for (int shell = 1; shell <= shells; shell++)
        {
            int n = Mathf.Max(6, Mathf.RoundToInt(4f * Mathf.PI * shell * shell));
            for (int k = 0; k < n; k++)
                list.Add(new P { C = Fib(k, n) * (shell * 15f), Half = half, Shield = crust && shell == shells });
        }
        return list;
    }

    /// <summary>HaulController's steering: far off, fly at the hub; within twice the orbit, aim across it.</summary>
    static Vector3 HaulAim(Hull h, Vector3 hub, float orbit)
    {
        Vector3 to = hub - h.Pos;
        if (to.sqrMagnitude > orbit * orbit * 4f) return hub;
        return hub + Vector3.Cross(to.normalized, h.Up) * orbit;
    }

    /// <summary>The proposed rule: hold a circle of <paramref name="orbit"/> round the hub in the plane the hull is
    /// already in, steering a set angle ahead on it (the reaper's mow lap, here round a bale).</summary>
    static Vector3 CircleAim(Hull h, Vector3 hub, float orbit, float leadDeg, ref Vector3 axis)
    {
        Vector3 to = h.Pos - hub;
        if (axis.sqrMagnitude < 0.5f)
        {
            axis = Vector3.Cross(to, h.Fwd);
            axis = axis.sqrMagnitude > 1e-4f ? axis.normalized : h.Up;
        }
        Vector3 radial = Vector3.ProjectOnPlane(to, axis);
        if (radial.sqrMagnitude < 1e-4f) radial = h.Up;
        radial = radial.normalized;
        Vector3 tangent = Vector3.Cross(axis, radial);
        if (Vector3.Dot(h.Fwd, tangent) < 0f) tangent = -tangent;
        float lead = leadDeg * Mathf.Deg2Rad;
        return hub + (radial * Mathf.Cos(lead) + tangent * Mathf.Sin(lead)) * orbit;
    }

    /// <summary>A hoop as HaulField lays it: concentric rings of 7 u cubes in the plane across y, 15 u apart.</summary>
    static List<P> Hoop(float innerRadius, int rings, bool rind)
    {
        float half = 0.5f * new Vector3(7, 7, 7).magnitude;
        var list = new List<P>();
        for (int k = 0; k < rings; k++)
        {
            float rho = innerRadius + 15f * k;
            int n = Mathf.RoundToInt(2f * Mathf.PI * rho / 15f);
            for (int i = 0; i < n; i++)
            {
                float a = 2f * Mathf.PI * i / n;
                list.Add(new P { C = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * rho, Half = half, Shield = rind && k == 0 });
            }
        }
        return list;
    }

    static void RunHaul()
    {
        Console.WriteLine("HAUL - Mass Mode. stolen = the ball's; destroyed = chain cuts + hull rams (loot nobody scores).");
        Console.WriteLine();
        Console.WriteLine("1. The field as first built: one BALE, HaulController's first rule (circle the bale at 160 u), 20 s on it.");
        Console.WriteLine("bale        speed | stolen destroyed left");
        foreach (var (name, shells, crust) in new[] { ("2 shells", 2, false), ("3 crusted", 3, true) })
        foreach (float speed in new[] { 70f, 100f, 125f })
        {
            var prisms = Bale(shells, crust);
            var h = new Hull(new Vector3(-600f, 0f, 35f), Vector3.right, speed);
            var t = new Tally();
            for (float time = 0f; time < 600f / speed + 20f; time += Dt)
            {
                h.Step(HaulAim(h, Vector3.zero, 160f), 0f);
                Contact(h, prisms, t, massMode: true, time, 4f);
            }
            Console.WriteLine($"{name,-10} {speed,6:F0} | {t.Stolen,6} {t.Destroyed,9} {prisms.Count(p => !p.Dead && !p.Own),4}");
        }

        Console.WriteLine();
        Console.WriteLine("2. A HOOP (HaulField: rings at 110, 125[, 140] u, the inner one shielded on the crusted rungs), the hauler's");
        Console.WriteLine("   rule (HaulController): enter down the axle, hold the Winch, lap inside each ring in turn so the ball rides it,");
        Console.WriteLine("   moving out when the ring is taken or its time is up. 'wobble' is the level's error on the lap's radius;");
        Console.WriteLine("   'slack' is the same true lap with the Winch never pressed (the hauler as first built only steered).");
        Console.WriteLine("hoop          speed wobble | stolen destroyed left of total | s on the hoop | prisms stolen a minute (+6 s transit)");
        foreach (var (name, rings, rind) in new[] { ("2 rings", 2, false), ("3 rings rind", 3, true) })
        foreach (float speed in new[] { 85f, 100f, 125f })
        foreach (var (wobble, winch) in new[] { (12f, true), (8f, true), (4f, true), (0f, true), (0f, false) })
        {
            int stolen = 0, destroyed = 0, left = 0, total = 0; float seconds = 0f; const int seeds = 4;
            for (int seed = 0; seed < seeds; seed++)
            {
                var prisms = Hoop(HoopInner, rings, rind);
                var ringOf = new Dictionary<P, int>();
                foreach (var p in prisms) ringOf[p] = Mathf.RoundToInt((p.C.magnitude - HoopInner) / 15f);
                var rng = new System.Random(500 + seed);
                var h = new Hull(new Vector3(-30f + 20f * seed, 400f, 10f), new Vector3(0f, -1f, 0f), speed);
                var t = new Tally();
                Vector3 axis = Vector3.up; int ring = 0; float ringEnds = -1f, time = 0f, arrive = -1f, miss = 0f;
                for (; time < 120f; time += Dt)
                {
                    Vector3 aim; float rt = 0f;
                    if (arrive < 0f)
                    {
                        aim = new Vector3(HoopInner - WinchReach, 0f, 0f) * 0.5f;
                        if (Mathf.Abs(h.Pos.y) < 50f) arrive = time;
                    }
                    else
                    {
                        float rho = HoopInner + 15f * ring;
                        if (ringEnds < 0f)
                        {
                            float lap = 2f * Mathf.PI * (rho - WinchReach) / speed;
                            ringEnds = time + lap * (rind && ring == 0 ? 2.5f : 1.4f) + (ring == 0 ? 2f : 0f);
                            miss = wobble * (float)(rng.NextDouble() * 2.0 - 1.0);
                        }
                        bool taken = !prisms.Any(p => !p.Dead && !p.Own && ringOf[p] == ring);
                        if (taken || time >= ringEnds)
                        {
                            ring++; ringEnds = -1f;
                            if (ring >= rings) break;
                            rho = HoopInner + 15f * ring;
                        }
                        aim = LapAim(h, Vector3.zero, axis, rho - WinchReach + miss);
                        rt = winch ? 1f : 0f;
                    }
                    h.Step(aim, rt);
                    Contact(h, prisms, t, massMode: true, time, 4f);
                }
                stolen += t.Stolen; destroyed += t.Destroyed; left += prisms.Count(p => !p.Dead && !p.Own); total += prisms.Count;
                seconds += time - Mathf.Max(0f, arrive);
            }
            float perMinute = stolen / (seconds + 6f * seeds) * 60f;
            Console.WriteLine($"{name,-13} {speed,5:F0} {(winch ? wobble.ToString("F0") : "slack"),5}  | {stolen / seeds,6} {destroyed / seeds,9} {left / seeds,4} of {total / seeds,4}   | {seconds / seeds,8:F1}      | {perMinute,6:F0}");
        }
    }

    const float HoopInner = 110f, WinchReach = 21f, LapLeadDegrees = 40f;

    /// <summary>HaulController.LapPoint: a point on the lap of <paramref name="radius"/> round the hub, in the plane
    /// across <paramref name="axis"/>, a set angle ahead of the hull. A lap steered at a point ahead on its own circle
    /// settles inside that circle (by the cosine of the lead), so the circle asked for is widened by that and by the
    /// hull's own error.</summary>
    static Vector3 LapAim(Hull h, Vector3 hub, Vector3 axis, float radius)
    {
        Vector3 to = h.Pos - hub;
        Vector3 radial = Vector3.ProjectOnPlane(to, axis);
        float actual = radial.magnitude;
        radial = actual > 1e-3f ? radial / actual : h.Up;
        Vector3 tangent = Vector3.Cross(axis, radial);
        if (Vector3.Dot(h.Fwd, tangent) < 0f) tangent = -tangent;
        float lead = LapLeadDegrees * Mathf.Deg2Rad;
        float ask = (radius + Mathf.Clamp(radius - actual, -30f, 30f)) / Mathf.Cos(lead);
        return hub + (radial * Mathf.Cos(lead) + tangent * Mathf.Sin(lead)) * ask;
    }

    /// <summary>Where the ball rides while the hull holds a lap: the measure the hoops are cut to.</summary>
    static void RunSwing()
    {
        Console.WriteLine("SWING - the hull holds a lap of radius R; where does the ball ride? (steady state, after 6 s)");
        Console.WriteLine("lap R  speed  RT | hull r | ball r from the lap centre mean (min-max) | ball - hull | chain u");
        foreach (float lapR in new[] { 60f, 80f, 100f, 130f, 170f })
        foreach (float speed in new[] { 70f, 100f, 125f })
        foreach (float rt in new[] { 0f, 0.5f, 1f })
        {
            if (speed / (TurnRate * Mathf.Deg2Rad) > lapR + 1f) continue;   // the hull cannot turn that tight
            Vector3 axis = Vector3.zero;
            var h = new Hull(new Vector3(-300f, 0f, lapR), Vector3.right, speed);
            float sum = 0f, min = float.MaxValue, max = 0f, hullSum = 0f, len = 0f; int n = 0;
            for (float time = 0f; time < 300f / speed + 18f; time += Dt)
            {
                h.Step(CircleAim(h, Vector3.zero, lapR, 40f, ref axis), rt);
                if (time < 300f / speed + 6f) continue;
                float r = h.Ball.magnitude;
                sum += r; min = Mathf.Min(min, r); max = Mathf.Max(max, r); hullSum += h.Pos.magnitude; len += (h.Ball - h.Pos).magnitude; n++;
            }
            Console.WriteLine($"{lapR,5:F0} {speed,6:F0} {rt,4:F1} | {hullSum / n,6:F0} | {sum / n,6:F0} ({min,4:F0}-{max,4:F0})                    | {sum / n - hullSum / n,6:+0;-0}      | {len / n,5:F0}");
        }
    }

    // ── HARVEST ──

    static List<P> Sheaf(float coreR, int blocks, bool shielded, int stalks, int stalkPrisms, int dangerEvery)
    {
        var list = new List<P>();
        float blockHalf = 0.5f * new Vector3(6, 6, 6).magnitude;
        for (int k = 0; k < blocks; k++) list.Add(new P { C = Fib(k, blocks) * coreR, Half = blockHalf, Shield = shielded, Core = true });
        float stalkHalf = 0.5f * new Vector3(3, 3, 20f * 0.995f).magnitude;
        float root = coreR + 6f;
        for (int k = 0; k < stalks; k++)
        {
            // The wheel: every stalk in the plane across the axle (y), as SpawnableHarvest lays it.
            float a = 2f * Mathf.PI * k / stalks;
            var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            for (int j = 0; j < stalkPrisms; j++) list.Add(new P { C = d * (root + 20f * (j + 0.5f)), Half = stalkHalf, Stalk = true });
        }
        return list;
    }

    const float StrikeSeconds = 4.5f, StrikeOvershoot = 300f;   // HarvestSettings: aiStrikeSeconds, aiStrikeOvershoot

    static void RunHarvest()
    {
        Console.WriteLine("HARVEST - one wheel sheaf, the reaper's plan (approach 500 u, mow, climb to the axle, dive). Not in Mass Mode.");
        Console.WriteLine("mow s / standoff are the four AI levels, Easy to Legendary. The dive holds 4.5 s and runs 300 u past the core.");
        Console.WriteLine("rung speed mow s standoff | cycle s | chain cuts  ball  blast  rammed | destroyed of total | bank at dive | a minute (cycle + 5 s transit)");
        var rungs = new (string name, float coreR, int blocks, bool shield, int stalks, int sp, float cap)[]
        {
            ("I1", 60, 150, false, 36, 6, 4f), ("I2", 52, 120, true, 30, 6, 6f),
            ("I3", 46, 100, true, 28, 5, 6f), ("I4", 42, 80, true, 24, 5, 6f),
        };
        // HarvestSettings: aiMowSeconds and aiMowStandoff, Easy to Legendary.
        var levels = new (float mow, float standoff)[] { (3, 0), (5, -5), (7, -10), (9, -15) };
        foreach (var rg in rungs)
        foreach (float speed in new[] { 70f, 100f, 125f })
        foreach (var lv in levels)
        {
            float reach = rg.coreR + 6f + rg.sp * 20f, orbit = reach + lv.standoff;
            var prisms = Sheaf(rg.coreR, rg.blocks, rg.shield, rg.stalks, rg.sp, 0);
            var h = new Hull(new Vector3(-500f, 0f, orbit), Vector3.right, speed);
            var t = new Tally();
            Vector3 axis = Vector3.up, centre = Vector3.zero;
            int phase = 0; float phaseEnds = -1f, side = 1f, time = 0f, bankAtDive = 0f; Vector3 steer = centre;
            for (; time < 60f; time += Dt)
            {
                if (phase == 0)
                {
                    steer = CircleAim(h, centre, orbit, 40f, ref axis);
                    if (phaseEnds < 0f && h.Pos.magnitude <= orbit + rg.coreR) phaseEnds = time + lv.mow;
                    if (phaseEnds >= 0f && time >= phaseEnds)
                    {
                        side = Vector3.Dot(h.Pos, axis) >= 0f ? 1f : -1f;
                        phase = 1; phaseEnds = time + 3f; steer = axis * (side * reach * 1.4f);
                    }
                }
                else if (phase == 1)
                {
                    if (time >= phaseEnds || (h.Pos - steer).magnitude <= 60f)
                    { phase = 2; phaseEnds = time + StrikeSeconds; steer = centre - axis * (side * StrikeOvershoot); bankAtDive = t.Bank; }
                }
                else if (time >= phaseEnds) break;
                h.Step(steer, 0f);
                Contact(h, prisms, t, massMode: false, time, rg.cap);
            }
            float cycle = time - 500f / speed;   // the approach is transit, counted apart
            float perMinute = t.Destroyed / (cycle + 5f) * 60f;
            Console.WriteLine($"{rg.name}  {speed,5:F0} {lv.mow,4:F0}   {lv.standoff,5:F0}   | {cycle,6:F1}  | {t.Sliced,9} {t.BallKills,5} {t.BlastKills,6} {t.Rammed,7} | {t.Destroyed,5} of {prisms.Count,4}      | {bankAtDive,6:F0}       | {perMinute,6:F0}");
        }
    }

    // ── JACKSTRAW ──

    static readonly float[] Retarget = { 1.2f, 0.9f, 0.6f, 0.4f }, Lead = { 0f, 0.15f, 0.3f, 0.45f }, Miss = { 45f, 30f, 15f, 5f };
    const float Overshoot = 60f, MagnetRange = 150f, MagnetAcceleration = 220f, ArenaRadius = 700f;

    /// <summary>JackstrawHunter's steering. <c>RunOut</c> false is the hunter as first built (pure pursuit: two of them
    /// lock into a chase); true adds the run-out: once the rival is behind the nose inside <c>PassRange</c>, or the
    /// charge has run <c>ChargeSeconds</c>, fly straight on for the level's distance before turning in again.</summary>
    sealed class Hunter
    {
        public Hull H; public int Level; public System.Random Rng; public float NextRetarget; public Vector3 MissAxis;
        public float SilencedUntil; public int Strikes; public float NextHitAt;
        public bool RunOut; public float PassRange = 120f, ChargeSeconds = 6f;
        public float[] RunOutDistance = { 420f, 340f, 260f, 200f };
        bool _extending; Vector3 _extendTo; float _phaseEnds = -1f;

        public Vector3 Aim(Hull rival, float now)
        {
            if (RunOut)
            {
                if (_extending)
                {
                    if ((H.Pos - _extendTo).magnitude < 60f || now >= _phaseEnds) { _extending = false; _phaseEnds = now + ChargeSeconds; }
                    else return _extendTo;
                }
                else
                {
                    if (_phaseEnds < 0f) _phaseEnds = now + ChargeSeconds;
                    Vector3 to = rival.Pos - H.Pos;
                    bool passed = to.magnitude < PassRange && Vector3.Dot(H.Fwd, to) < 0f;
                    if (passed || now >= _phaseEnds)
                    {
                        _extending = true; _phaseEnds = now + 6f;
                        _extendTo = H.Pos + H.Fwd * RunOutDistance[Level];
                        if (_extendTo.magnitude > ArenaRadius) _extendTo = _extendTo.normalized * ArenaRadius;
                        return _extendTo;
                    }
                }
            }
            if (now >= NextRetarget)
            {
                NextRetarget = now + Retarget[Level];
                var d = new Vector3((float)(Rng.NextDouble() * 2 - 1), (float)(Rng.NextDouble() * 2 - 1), (float)(Rng.NextDouble() * 2 - 1));
                MissAxis = (d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.right) * (Miss[Level] * (float)Rng.NextDouble());
            }
            Vector3 aim = rival.Pos + MissAxis + rival.Velocity * Lead[Level];
            Vector3 run = aim - H.Pos;
            return run.sqrMagnitude > 1e-4f ? aim + run.normalized * Overshoot : aim;
        }
    }

    /// <summary>Does <paramref name="a"/>'s ball or chain reach <paramref name="victim"/>'s hull this frame?</summary>
    static bool Reaches(Hull a, Hull victim)
    {
        if (SegDist(victim.Pos, a.BallFrom, a.Ball) <= S.BallRadius + VesselHit) return true;
        var pts = a.Chain.Points;
        for (int s = 0; s < pts.Length - 1; s++)
            if (SegDist(victim.Pos, pts[s], pts[s + 1]) <= ChainCut + VesselHit) return true;
        return false;
    }

    /// <summary>Charge 5 "Magnet" (I2 and up start there): the free ball is drawn to an enemy hull within range.</summary>
    static void Magnet(Hull a, Hull rival)
    {
        if ((rival.Pos - a.Ball).magnitude < MagnetRange) a.Solver.AttractBall(rival.Pos, MagnetAcceleration, Dt);
    }

    static void RunJackstraw()
    {
        Console.WriteLine("JACKSTRAW - strikes a minute for each pilot, 1v1, no sticks, 6 seeds x 240 s, silence 4 s after a strike.");
        Console.WriteLine("'laps' = a rival who only flies a 250 u circle and never hunts. magnet = Charge 5 (I2 and up).");
        Console.WriteLine("hunter       level      speed magnet rival        | hunter /min | rival /min | s to 3 / 5 / 8 strikes (hunter)");
        string[] names = { "Easy", "Medium", "Hard", "Legendary" };
        foreach (bool runOut in new[] { false, true })
        foreach (int level in new[] { 0, 1, 2, 3 })
        foreach (float speed in new[] { 110f })
        foreach (bool magnet in new[] { false, true })
        foreach (string rivalKind in new[] { "same hunter", "laps" })
        {
            double aTotal = 0, bTotal = 0; const float seconds = 240f, silence = 4f; const int seeds = 6;
            for (int seed = 0; seed < seeds; seed++)
            {
                var a = new Hunter { H = new Hull(new Vector3(-450f, 0f, 0f), Vector3.right, speed), Level = level, Rng = new System.Random(1000 + seed), RunOut = runOut };
                var b = new Hunter { H = new Hull(new Vector3(450f, 40f, 0f), -Vector3.right, speed), Level = level, Rng = new System.Random(2000 + seed), RunOut = runOut };
                for (float now = 0f; now < seconds; now += Dt)
                {
                    Vector3 aimA = a.Aim(b.H, now);
                    Vector3 aimB;
                    if (rivalKind == "laps")
                    {
                        float w = speed / 250f;
                        aimB = new Vector3(Mathf.Cos(w * now + 0.6f), 0.3f * Mathf.Sin(0.37f * w * now), Mathf.Sin(w * now + 0.6f)) * 250f;
                    }
                    else aimB = b.Aim(a.H, now);
                    if (magnet) { Magnet(a.H, b.H); Magnet(b.H, a.H); }
                    a.H.Step(aimA, 0f);
                    b.H.Step(aimB, 0f);
                    if (now >= a.NextHitAt && now >= a.SilencedUntil && Reaches(a.H, b.H))
                    { a.Strikes++; a.NextHitAt = now + HitCooldown; b.SilencedUntil = now + silence; }
                    if (rivalKind != "laps" && now >= b.NextHitAt && now >= b.SilencedUntil && Reaches(b.H, a.H))
                    { b.Strikes++; b.NextHitAt = now + HitCooldown; a.SilencedUntil = now + silence; }
                }
                aTotal += a.Strikes; bTotal += b.Strikes;
            }
            double aRate = aTotal / seeds / seconds * 60.0, bRate = bTotal / seeds / seconds * 60.0;
            string To(int n) => aRate > 0.01 ? (n / aRate * 60.0).ToString("F0") : "-";
            Console.WriteLine($"{(runOut ? "with run-out" : "as built"),-12} {names[level],-10} {speed,5:F0} {(magnet ? "yes" : "no"),-6} {rivalKind,-12} | {aRate,8:F1}    | {bRate,7:F1}    | {To(3)} / {To(5)} / {To(8)}");
        }
    }

    static void Main(string[] args)
    {
        S = LoadSettings();
        Console.WriteLine($"shipped dials: rest {S.RestLength:F1} u, max {S.MaxLength:F1} u, ball r {S.BallRadius:F1} u, smash {S.SmashSpeed:F0} u/s");
        string which = args.Length > 0 ? args[0] : "all";
        if (which is "swing" or "all") RunSwing();
        if (which is "haul" or "all") RunHaul();
        if (which is "harvest" or "all") RunHarvest();
        if (which is "jackstraw" or "all") RunJackstraw();
    }
}
