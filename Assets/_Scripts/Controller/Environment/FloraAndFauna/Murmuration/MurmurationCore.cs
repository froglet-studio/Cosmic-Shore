// The MURMURATION flock rules (Tools/Build/murmuration_lab, Tools/Build/schooling_lab), ported to the game: one flock of
// creatures that steers each member by the rule its species was approved for (Garrett, 2026-12-13, the "Unshipped flora
// and fauna" triage: Spindle Swifts, Kite Tail, Hourglass Swarm, Flashburst Sardine). Pure C# on purpose (no Unity
// type): Tools/Build/murmuration_harness compiles this file as it ships and flies every rule headless against the
// lab's own signatures (Docs/MURMURATION_FAUNA.md).
//
// Units are the LAB's: positions in sim units (one bird spacing), time in sim seconds, a step is Dt. The Unity glue
// (MurmurationFlock) converts: world = origin + sim * UnitScale, and a sim second passes in 1 / TimeScale real seconds.
using System;
using System.Collections.Generic;
using System.Numerics;

namespace CosmicShore.Gameplay
{
    /// <summary>The flock rule a murmuration species flies. Explicit values: the enum is serialized.</summary>
    public enum MurmurationRule
    {
        /// <summary>Twin counter-rotating vortices that trade birds through the waist (a figure 8).</summary>
        SpindleSwifts = 0,
        /// <summary>A dense head chasing a lure, and a tail that replays the head's past path.</summary>
        KiteTail = 1,
        /// <summary>Parts into two lobes round a vessel's path, then pours back into one.</summary>
        HourglassSwarm = 2,
        /// <summary>A tight polarised ball that bursts outward from a vessel and snaps back.</summary>
        Flashburst = 3,
    }

    /// <summary>A vessel the flock reacts to, in sim units (centre, velocity per sim second, radius).</summary>
    public struct MurmurationThreat
    {
        public Vector3 C, V;
        public float R;
    }

    /// <summary>
    /// A rule's numbers, in the lab's units. Field names are the lab's (species.py PARAMS), so a card's numbers can be
    /// read straight across. Defaults are the base flocklab model's; <see cref="Lab"/> gives each rule its approved set.
    /// </summary>
    [Serializable]
    public sealed class MurmurationParams
    {
        public MurmurationRule Rule = MurmurationRule.SpindleSwifts;

        // base flocklab boids (topological neighbours + metric separation)
        public int K = 8;
        public float WAlign = 1f, WCoh = 0.6f, WSep = 1.5f, SepR = 1f;
        public float V0 = 2f, VRelax = 0.5f, MaxAcc = 4f, Noise = 0.3f;
        /// <summary>Soft sphere round the flock's origin: a pull back beyond RoostR.</summary>
        public float WRoost = 0.05f, RoostR = 25f;
        /// <summary>A pull to the flock's own centre (the school lab's `home`): what snaps a burst ball back together.
        /// Topological cohesion alone leaves the pieces apart (k-nearest boids fragment into clumps).</summary>
        public float WHome;
        public float Dt = 0.1f;

        // Spindle Swifts
        public float D = 8.0769f, R0 = 5.2265f, WTan = 1.3972f, WRad = 0.6895f, WFlat = 0.3f, PSwap = 0.427f, Gate = 2.231f;
        public int SwapCooldown = 40;

        // Kite Tail
        public float HeadFrac = 0.15f, WLure = 3f, LureR = 14f, WPath = 1.5f, WAlignHead = 1.2f, SpeedDrop = 0.1f, WVrel = 0.5f,
                     HeadCoh = 1.5f, WChain = 0.8f;
        public int MaxLag = 140, ChainW = 8;

        // Hourglass Swarm
        public float AlarmR = 12f, LobeL = 8f, WLobe = 1.5f, WSqueeze = 0.6f, WMerge = 0.6f, WStrike = 0.8f, StrikeR = 4f;

        // Flashburst (and the Hourglass's sense of a vessel)
        /// <summary>A vessel closer than this to the flock's centre (sim units) alarms it.</summary>
        public float SenseR = 18f;
        public float PredW = 5.84f, PredR = 9.08f;
        /// <summary>Outward push of the flash at its peak, and how fast the flash fades (per sim second).</summary>
        public float Burst = 6f, BurstDecay = 0.6f;

        /// <summary>The approved numbers for <paramref name="rule"/> (each species' card.md / species.py / genome).</summary>
        public static MurmurationParams Lab(MurmurationRule rule)
        {
            var p = new MurmurationParams { Rule = rule };
            switch (rule)
            {
                case MurmurationRule.SpindleSwifts:
                    // species/spindle-swifts PARAMS (search best 1.964)
                    p.K = 8; p.WAlign = 0.5f; p.WCoh = 0.2f; p.WSep = 1.5f; p.SepR = 1f; p.V0 = 2f; p.Noise = 0.3f;
                    p.WRoost = 0f; p.MaxAcc = 4f;
                    break;
                case MurmurationRule.KiteTail:
                    // species/kite-tail PARAMS (v2, hand-tuned)
                    p.K = 8; p.WAlign = 0.3f; p.WCoh = 0.4f; p.WSep = 1.5f; p.SepR = 0.8f; p.V0 = 2.4f; p.VRelax = 0f;
                    p.Noise = 0.2f; p.WRoost = 0f; p.RoostR = 60f; p.MaxAcc = 6f;
                    break;
                case MurmurationRule.HourglassSwarm:
                    // species/hourglass-swarm PARAMS, with the card's next step taken: a stronger merge, so the
                    // lobes pour back into one after the pass instead of staying apart
                    p.K = 12; p.WCoh = 1f; p.WAlign = 1f; p.WSep = 1.5f; p.V0 = 2f; p.WRoost = 0.06f; p.RoostR = 20f;
                    p.Noise = 0.25f; p.MaxAcc = 6f; p.WMerge = 1.2f; p.WSqueeze = 0.4f;
                    break;
                case MurmurationRule.Flashburst:
                    // schooling_lab species flashburst-sardine.json, read onto the flocklab base: a tight, polarised
                    // ball (sep 0.98, ali 2.95, coh 1.84, noise 0.18) that flees a hunter at 5.84 inside 9.08
                    p.K = 8; p.WAlign = 1.2f; p.WCoh = 0.8f; p.WSep = 1.5f; p.SepR = 0.98f; p.V0 = 1.8f; p.Noise = 0.18f;
                    p.WRoost = 0.05f; p.RoostR = 15f; p.MaxAcc = 8f; p.WHome = 0.6f; p.Burst = 10f;
                    break;
            }
            return p;
        }
    }

    /// <summary>
    /// One flock's simulation. Members live in slots (<see cref="Add"/>, <see cref="Remove"/>); the glue writes each
    /// member's real position into <see cref="Pos"/> before a <see cref="Step"/> (a member that stopped to feed is where it
    /// is, not where the flock wished it), and reads <see cref="Vel"/> after.
    /// </summary>
    public sealed class MurmurationCore
    {
        public readonly MurmurationParams P;
        public Vector3[] Pos = new Vector3[16];
        public Vector3[] Vel = new Vector3[16];
        public bool[] Alive = new bool[16];
        /// <summary>Spindle Swifts: the vortex a member belongs to (0 left, spins +z; 1 right, spins -z).</summary>
        public int[] Group = new int[16];
        /// <summary>Spindle Swifts: the vortex a member was born to (the lab colours by it).</summary>
        public int[] Born = new int[16];
        int[] _cool = new int[16];
        /// <summary>Kite Tail: a member's join order (its rank in the kite is its place among the living, by this).</summary>
        int[] _order = new int[16];
        int _joined;

        public int Count { get; private set; }
        public int Steps { get; private set; }
        /// <summary>Spindle Swifts: members that crossed the waist into the other vortex.</summary>
        public int Swaps { get; private set; }
        /// <summary>Hourglass Swarm: alarm, 0 calm .. 1 a vessel in the flock.</summary>
        public float Alarm { get; private set; }
        /// <summary>Hourglass Swarm: the axis the flock splits along (unit).</summary>
        public Vector3 SplitAxis { get; private set; } = Vector3.UnitX;
        /// <summary>Flashburst: the flash, 1 at the burst, fading to 0.</summary>
        public float Flash { get; private set; }
        /// <summary>Kite Tail: the head's lure this step.</summary>
        public Vector3 Lure { get; private set; }

        readonly Random _rng;
        // scratch
        int[] _alive = new int[16];
        float[] _rank = new float[16];
        Vector3[] _acc = new Vector3[16];
        int[] _nb = new int[16 * 12];
        float[] _nbD = new float[12];
        // Kite Tail: the head centroid's history (one entry a step)
        readonly Vector3[] _hist;
        int _histCount;
        bool _wasAlarmed;
        bool _flashArmed = true;

        public MurmurationCore(MurmurationParams p, int seed)
        {
            P = p ?? throw new ArgumentNullException(nameof(p));
            _rng = new Random(seed);
            _hist = new Vector3[Math.Max(2, p.MaxLag + 2)];
        }

        /// <summary>A new member at <paramref name="pos"/> moving at <paramref name="vel"/> (sim units). Returns its slot.</summary>
        public int Add(Vector3 pos, Vector3 vel)
        {
            int slot = -1;
            for (int i = 0; i < Alive.Length; i++) if (!Alive[i]) { slot = i; break; }
            if (slot < 0) { slot = Alive.Length; Grow(Alive.Length * 2); }
            Alive[slot] = true;
            Pos[slot] = pos;
            float sp = vel.Length();
            Vel[slot] = sp > 1e-4f ? vel / sp * P.V0 : RandomUnit() * P.V0;
            Group[slot] = Born[slot] = pos.X > 0f ? 1 : 0;
            _cool[slot] = 0;
            _order[slot] = _joined++;
            Count++;
            return slot;
        }

        public void Remove(int slot)
        {
            if (slot < 0 || slot >= Alive.Length || !Alive[slot]) return;
            Alive[slot] = false;
            Count--;
        }

        void Grow(int n)
        {
            Array.Resize(ref Pos, n); Array.Resize(ref Vel, n); Array.Resize(ref Alive, n); Array.Resize(ref Group, n);
            Array.Resize(ref Born, n); Array.Resize(ref _cool, n); Array.Resize(ref _order, n); Array.Resize(ref _alive, n);
            Array.Resize(ref _rank, n); Array.Resize(ref _acc, n); Array.Resize(ref _nb, n * 12);
        }

        Vector3 RandomUnit()
        {
            var v = new Vector3(Gauss(), Gauss(), Gauss());
            float l = v.Length();
            return l > 1e-6f ? v / l : Vector3.UnitZ;
        }

        float Gauss()
        {
            double u1 = 1.0 - _rng.NextDouble(), u2 = _rng.NextDouble();
            return (float)(Math.Sqrt(-2.0 * Math.Log(u1)) * Math.Cos(2.0 * Math.PI * u2));
        }

        /// <summary>The living members' centre (sim units).</summary>
        public Vector3 Centre()
        {
            var c = Vector3.Zero; int n = 0;
            for (int i = 0; i < Alive.Length; i++) if (Alive[i]) { c += Pos[i]; n++; }
            return n > 0 ? c / n : Vector3.Zero;
        }

        /// <summary>One lab step (Dt sim seconds): every member's velocity, and its position moved by it.</summary>
        public void Step(ReadOnlySpan<MurmurationThreat> threats)
        {
            var p = P;
            int n = 0;
            for (int i = 0; i < Alive.Length; i++) if (Alive[i]) _alive[n++] = i;
            if (n == 0) { Steps++; return; }
            // rank by join order among the living (Kite Tail): 0 the leader .. 1 the tip of the tail
            for (int a = 0; a < n; a++)
            {
                int ia = _alive[a], before = 0;
                for (int b = 0; b < n; b++) if (_order[_alive[b]] < _order[ia]) before++;
                _rank[ia] = n > 1 ? before / (float)(n - 1) : 0f;
            }

            int k = Math.Min(Math.Min(p.K, n - 1), 12);
            var com = Centre();

            // base boids: topological alignment and cohesion, metric separation, cruise speed, the roost sphere
            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                var x = Pos[i];
                int have = Neighbours(i, n, k);
                var al = Vector3.Zero; var coh = Vector3.Zero; var sep = Vector3.Zero;
                for (int q = 0; q < have; q++)
                {
                    int j = _nb[i * 12 + q];
                    var rel = Pos[j] - x;
                    al += Vel[j]; coh += rel;
                    float d = rel.Length() + 1e-9f;
                    if (d < p.SepR) sep -= rel / (d * d);
                }
                var acc = Vector3.Zero;
                if (have > 0)
                {
                    float wAlign = p.Rule == MurmurationRule.KiteTail ? 0f : p.WAlign;
                    acc += wAlign * (al / have - Vel[i]) + p.WCoh * (coh / have);
                    if (p.Rule == MurmurationRule.KiteTail)    // the alignment gradient: the head copies hard, the tail loosely
                        acc += (p.WAlign + p.WAlignHead * (1f - _rank[i])) * (al / have - Vel[i]);
                }
                acc += p.WSep * sep;
                float sp = Vel[i].Length() + 1e-9f;
                acc += p.VRelax * (p.V0 - sp) * Vel[i] / sp;
                float r = x.Length();
                if (r > p.RoostR && p.WRoost > 0f) acc += -p.WRoost * x * (r - p.RoostR) / (r + 1e-9f);
                if (p.WHome > 0f) acc += p.WHome * (1f - Flash) * (com - x);
                _acc[i] = acc;
            }

            switch (p.Rule)
            {
                case MurmurationRule.SpindleSwifts: Spindle(n); break;
                case MurmurationRule.KiteTail: Kite(n); break;
                case MurmurationRule.HourglassSwarm: Hourglass(n, com, threats); break;
                case MurmurationRule.Flashburst: Flashburst(n, com, threats); break;
            }

            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                var acc = _acc[i] + p.Noise * new Vector3(Gauss(), Gauss(), Gauss());
                float an = acc.Length();
                float cap = p.MaxAcc * (1f + 2f * Flash);    // the flash is a burst: a fish bolts harder than it cruises
                if (an > cap) acc *= cap / an;
                Vel[i] += acc * p.Dt;
                float vmax = p.V0 * (1.6f + 1.4f * Flash);     // no member outruns its kind by more than a bolt
                float vl = Vel[i].Length();
                if (vl > vmax) Vel[i] *= vmax / vl;
                Pos[i] += Vel[i] * p.Dt;
            }
            Steps++;
        }

        /// <summary>Member <paramref name="i"/>'s k nearest living neighbours into _nb[i*12..]; returns how many.</summary>
        int Neighbours(int i, int n, int k)
        {
            int have = 0;
            var x = Pos[i];
            for (int b = 0; b < n; b++)
            {
                int j = _alive[b];
                if (j == i) continue;
                float d = Vector3.DistanceSquared(Pos[j], x);
                if (have < k) { _nb[i * 12 + have] = j; _nbD[have] = d; have++; continue; }
                int worst = 0;
                for (int q = 1; q < have; q++) if (_nbD[q] > _nbD[worst]) worst = q;
                if (d < _nbD[worst]) { _nb[i * 12 + worst] = j; _nbD[worst] = d; }
            }
            return have;
        }

        // ── Spindle Swifts ───────────────────────────────────────────────────────────────────────────────────────────
        // Each bird belongs to vortex L or R (centres at -/+D on x, axes along z). L spins +z and R spins -z, with a
        // radial spring to R0 and a flattening spring to z = 0. A bird in the waist gate (|x| < Gate) flips vortex with
        // probability PSwap*Dt*4 a step (then a cooldown), so its path traces a figure 8.
        void Spindle(int n)
        {
            var p = P;
            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                if (_cool[i] > 0) _cool[i]--;
                if (MathF.Abs(Pos[i].X) < p.Gate && _cool[i] <= 0 && _rng.NextDouble() < p.PSwap * p.Dt * 4f)
                {
                    Group[i] = 1 - Group[i];
                    _cool[i] = p.SwapCooldown;
                    Swaps++;
                }
                var c = new Vector3(Group[i] == 0 ? -p.D : p.D, 0f, 0f);
                float spin = Group[i] == 0 ? 1f : -1f;
                var rel = Pos[i] - c;
                float along = rel.Z;
                var radial = new Vector3(rel.X, rel.Y, 0f);
                float rho = radial.Length() + 1e-9f;
                var rhat = radial / rho;
                var phi = Vector3.Cross(Vector3.UnitZ, rhat);
                _acc[i] += p.WTan * (p.V0 * spin * phi - Vel[i]) + p.WRad * (p.R0 - rho) * rhat - p.WFlat * along * Vector3.UnitZ;
            }
        }

        // ── Kite Tail ────────────────────────────────────────────────────────────────────────────────────────────────
        // The head (rank < HeadFrac) chases a wandering Lissajous lure and packs together. A tail bird steers to the head
        // centroid's PAST position, lagged by its rank (up to MaxLag steps), and toward the ChainW birds just ahead of it
        // in rank (chain cohesion). Cruise speed falls a little along the tail.
        void Kite(int n)
        {
            var p = P;
            var hc = Vector3.Zero; int heads = 0;
            for (int a = 0; a < n; a++) { int i = _alive[a]; if (_rank[i] < p.HeadFrac || n == 1) { hc += Pos[i]; heads++; } }
            if (heads == 0) { int lead = Leader(n); hc = Pos[lead]; heads = 1; } else hc /= heads;
            _hist[_histCount % _hist.Length] = hc;
            _histCount++;
            float s = Steps * p.Dt, R = p.LureR;
            Lure = new Vector3(R * MathF.Sin(0.21f * s), 0.6f * R * MathF.Sin(0.37f * s + 1f), R * MathF.Cos(0.13f * s));
            // members in rank order, so the chain term is a sliding window
            SortByRank(n);
            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                float u = _rank[i];
                if (u < p.HeadFrac || heads == n)
                {
                    var dl = Lure - Pos[i];
                    _acc[i] += p.WLure * dl / (dl.Length() + 1e-9f) + p.HeadCoh * (hc - Pos[i]);
                }
                else
                {
                    int lag = (int)((u - p.HeadFrac) / (1f - p.HeadFrac) * p.MaxLag);
                    lag = Math.Min(lag, Math.Min(_histCount - 1, _hist.Length - 1));
                    var target = _hist[(_histCount - 1 - lag) % _hist.Length];
                    _acc[i] += p.WPath * (target - Pos[i]);
                    int lo = Math.Max(0, a - p.ChainW);
                    if (a > lo)
                    {
                        var ahead = Vector3.Zero;
                        for (int b = lo; b < a; b++) ahead += Pos[_alive[b]];
                        _acc[i] += p.WChain * (ahead / (a - lo) - Pos[i]);
                    }
                }
                float vi = p.V0 * (1f - p.SpeedDrop * u + p.SpeedDrop * 0.5f);
                float sp = Vel[i].Length() + 1e-9f;
                _acc[i] += p.WVrel * (vi - sp) * Vel[i] / sp;
            }
        }

        int Leader(int n)
        {
            int best = _alive[0];
            for (int a = 1; a < n; a++) if (_rank[_alive[a]] < _rank[best]) best = _alive[a];
            return best;
        }

        void SortByRank(int n)
        {
            for (int a = 1; a < n; a++)
            {
                int v = _alive[a]; int b = a - 1;
                while (b >= 0 && _rank[_alive[b]] > _rank[v]) { _alive[b + 1] = _alive[b]; b--; }
                _alive[b + 1] = v;
            }
        }

        // ── Hourglass Swarm ──────────────────────────────────────────────────────────────────────────────────────────
        // A vessel near the flock raises the alarm. When an alarm starts, the split axis u is the flock's longest extent
        // perpendicular to the vessel's path. Alarmed, birds are pulled to lobe centres at centre +/- LobeL*u and birds near
        // the mid-plane are squeezed toward the axis (the neck the vessel passes through). Calm, a pull back into one.
        void Hourglass(int n, Vector3 com, ReadOnlySpan<MurmurationThreat> threats)
        {
            var p = P;
            float alarm = 0f; int nearest = -1; float best = float.MaxValue;
            for (int t = 0; t < threats.Length; t++)
            {
                float d = Vector3.Distance(threats[t].C, com);
                if (d < best) { best = d; nearest = t; }
            }
            if (nearest >= 0 && best < p.SenseR) alarm = MathF.Exp(-best / p.AlarmR);
            float decay = MathF.Pow(0.97f, p.Dt / 0.1f);
            Alarm = MathF.Max(alarm, decay * Alarm);
            bool alarmed = Alarm > 0.15f;
            if (alarmed && !_wasAlarmed && nearest >= 0)
            {
                var v = threats[nearest].V;
                float vl = v.Length();
                var vn = vl > 1e-4f ? v / vl : Vector3.Normalize(com - threats[nearest].C + new Vector3(1e-3f, 0f, 0f));
                SplitAxis = LongestPerpendicular(n, com, vn);
            }
            _wasAlarmed = alarmed;
            var u = SplitAxis; float A = Alarm;
            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                var c = Pos[i] - com;
                float s = Vector3.Dot(c, u);
                float side = s >= 0f ? 1f : -1f;
                var target = side * p.LobeL * u;
                var perp = c - s * u;
                var f = A * (p.WLobe * (target - s * u) / p.LobeL * 2f - p.WSqueeze * perp * MathF.Exp(-(s / 3f) * (s / 3f)));
                f += (1f - A) * p.WMerge * (-c) * 0.25f;
                for (int t = 0; t < threats.Length; t++)
                {
                    var away = Pos[i] - threats[t].C; float da = away.Length() + 1e-9f;
                    f += p.WStrike * away / da * MathF.Exp(-da / (p.StrikeR + threats[t].R)) * 4f;
                }
                _acc[i] += f;
            }
        }

        /// <summary>The unit axis of the flock's longest extent perpendicular to <paramref name="vn"/> (power iteration on
        /// the positions' covariance with the path direction projected out).</summary>
        Vector3 LongestPerpendicular(int n, Vector3 com, Vector3 vn)
        {
            float xx = 0, xy = 0, xz = 0, yy = 0, yz = 0, zz = 0;
            for (int a = 0; a < n; a++)
            {
                var c = Pos[_alive[a]] - com;
                c -= Vector3.Dot(c, vn) * vn;
                xx += c.X * c.X; xy += c.X * c.Y; xz += c.X * c.Z; yy += c.Y * c.Y; yz += c.Y * c.Z; zz += c.Z * c.Z;
            }
            var guess = Vector3.Cross(vn, MathF.Abs(vn.Y) < 0.9f ? Vector3.UnitY : Vector3.UnitX);
            var e = Vector3.Normalize(guess);
            for (int it = 0; it < 24; it++)
            {
                var m = new Vector3(xx * e.X + xy * e.Y + xz * e.Z, xy * e.X + yy * e.Y + yz * e.Z, xz * e.X + yz * e.Y + zz * e.Z);
                m -= Vector3.Dot(m, vn) * vn;
                float l = m.Length();
                if (l < 1e-6f) break;
                e = m / l;
            }
            return e;
        }

        // ── Flashburst ───────────────────────────────────────────────────────────────────────────────────────────────
        // Every fish flees a vessel inside PredR (the school lab's 1/d^2 hunter term). A vessel inside SenseR of the
        // ball's centre FLASHES it: every fish bolts outward from the vessel, cohesion lets go, then the flash fades
        // (BurstDecay a sim second) and cohesion snaps the ball back together.
        void Flashburst(int n, Vector3 com, ReadOnlySpan<MurmurationThreat> threats)
        {
            var p = P;
            int nearest = -1; float best = float.MaxValue;
            for (int t = 0; t < threats.Length; t++)
            {
                float d = Vector3.Distance(threats[t].C, com) - threats[t].R;
                if (d < best) { best = d; nearest = t; }
            }
            Flash = MathF.Max(0f, Flash - p.BurstDecay * p.Dt);
            if (nearest >= 0 && best < p.SenseR * 0.5f && _flashArmed) { Flash = 1f; _flashArmed = false; }
            if (nearest < 0 || best > p.SenseR) _flashArmed = true;
            for (int a = 0; a < n; a++)
            {
                int i = _alive[a];
                var f = Vector3.Zero;
                for (int t = 0; t < threats.Length; t++)
                {
                    var dp = Pos[i] - threats[t].C;
                    float dn = MathF.Max(dp.Length(), 0.5f);
                    float reach = p.PredR + threats[t].R;
                    if (dn < reach) f += p.PredW * dp / (dn * dn) * 2f;
                }
                if (Flash > 0f && nearest >= 0)
                {
                    var from = Pos[i] - threats[nearest].C;
                    float fl = from.Length() + 1e-9f;
                    var outward = Pos[i] - com;
                    float ol = outward.Length() + 1e-9f;
                    // half away from the vessel, half out from the ball's centre: the ball opens like a flower round it
                    f += Flash * p.Burst * (0.5f * from / fl + 0.5f * outward / ol);
                    // cohesion lets go while it flashes (undo the base pull in proportion)
                    f -= Flash * p.WCoh * (com - Pos[i]) * 0.5f;
                }
                _acc[i] += f;
            }
        }

        /// <summary>The flock's measured signature, for the harness and the lab's bars.</summary>
        public struct Signature
        {
            public float Polar, MillLeft, MillRight, Balance, TailOverHead, Extent;
        }

        /// <summary>Order parameters over the living members (sim units).</summary>
        public Signature Measure()
        {
            var sig = new Signature();
            int n = 0; var vs = Vector3.Zero; var com = Centre();
            float mL = 0, mR = 0; int nL = 0, nR = 0; float ext = 0;
            for (int i = 0; i < Alive.Length; i++)
            {
                if (!Alive[i]) continue;
                n++;
                float sp = Vel[i].Length() + 1e-9f;
                vs += Vel[i] / sp;
                ext = MathF.Max(ext, Vector3.Distance(Pos[i], com));
                if (P.Rule == MurmurationRule.SpindleSwifts)
                {
                    bool left = Pos[i].X < 0f;
                    var c = new Vector3(left ? -P.D : P.D, 0f, 0f);
                    var rel = Pos[i] - c; var radial = new Vector3(rel.X, rel.Y, 0f);
                    float rho = radial.Length() + 1e-9f;
                    var phi = Vector3.Cross(Vector3.UnitZ, radial / rho);
                    float m = Vector3.Dot(Vel[i] / sp, phi);
                    if (left) { mL += m; nL++; } else { mR += m; nR++; }
                }
            }
            if (n == 0) return sig;
            sig.Polar = vs.Length() / n;
            sig.Extent = ext;
            if (nL > 0) sig.MillLeft = mL / nL;
            if (nR > 0) sig.MillRight = mR / nR;
            sig.Balance = n > 0 ? 2f * MathF.Min(nL, nR) / n : 0f;
            return sig;
        }

        /// <summary>Kite Tail: the head's spread and the tail's arc length, both from the living members in rank order.</summary>
        public void KiteShape(out float headRadius, out float tailArc)
        {
            int n = 0;
            for (int i = 0; i < Alive.Length; i++) if (Alive[i]) _alive[n++] = i;
            SortByRank(n);
            var hc = Vector3.Zero; int heads = 0;
            for (int a = 0; a < n; a++) if (_rank[_alive[a]] < P.HeadFrac) { hc += Pos[_alive[a]]; heads++; }
            headRadius = 0f; tailArc = 0f;
            if (heads == 0) return;
            hc /= heads;
            for (int a = 0; a < n; a++) if (_rank[_alive[a]] < P.HeadFrac) headRadius += Vector3.Distance(Pos[_alive[a]], hc);
            headRadius = MathF.Max(1e-3f, headRadius / heads);
            for (int a = heads; a < n - 1; a++) tailArc += Vector3.Distance(Pos[_alive[a]], Pos[_alive[a + 1]]);
        }

        /// <summary>Hourglass Swarm: middle-bin density over lobe-peak density along the split axis (1 one cloud, 0 two).</summary>
        public float NeckRatio()
        {
            var com = Centre(); var u = SplitAxis;
            float lo = float.MaxValue, hi = float.MinValue; int n = 0;
            for (int i = 0; i < Alive.Length; i++)
            {
                if (!Alive[i]) continue;
                float s = Vector3.Dot(Pos[i] - com, u);
                lo = MathF.Min(lo, s); hi = MathF.Max(hi, s); n++;
            }
            if (n < 4 || hi - lo < 1e-3f) return 1f;
            Span<int> bins = stackalloc int[15];
            for (int i = 0; i < Alive.Length; i++)
            {
                if (!Alive[i]) continue;
                float s = Vector3.Dot(Pos[i] - com, u);
                int b = Math.Min(14, (int)((s - lo) / (hi - lo) * 15f));
                bins[b]++;
            }
            float mid = (bins[6] + bins[7] + bins[8]) / 3f;
            int l = 0, r = 0;
            for (int b = 0; b < 7; b++) l = Math.Max(l, bins[b]);
            for (int b = 8; b < 15; b++) r = Math.Max(r, bins[b]);
            return mid / ((l + r) * 0.5f + 1e-9f);
        }
    }
}
