using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The MIMIC MURMURATION (Garrett, 2026-12-17: the swarm "swims as a mimic of a bigger form using the murmuration
    /// fields, then combines into it"): a converging swarm of shapeshifters of mixed sizes schools in the shape of the
    /// colony it is about to become, then merges into it.
    ///
    /// <para>Line for line the lab's <c>school.js</c> (/mnt/project-files/field-boids/shapeshifter-mimic/code/page and
    /// the shapeshifter ecology page). The one idea: every member reads the colony's solid shape BLURRED AT ITS OWN BODY
    /// SIZE (a scale space), so a tadpole holds the fins and fluke and a twenty-prism body settles along the trunk; it
    /// holds a level set of that field as the colony's body animates, streams lengthwise round the body, keeps room by
    /// size (the smaller gives way), and drifts toward where the shape is still empty (vacancy). The settings were
    /// learned by search (memory shapeshifter-mimic*.md); the "balanced" recipe is the default.</para>
    ///
    /// <para>Grid units: x along the colony (head at +x), y side, z up; one unit is one voxel of the colony's grid
    /// (<see cref="Field.H"/> world units at full size). The caller maps a member's grid place to the world with
    /// <see cref="UnitsPerVoxel"/> (the mimic's own scale) round the swarm's frame.</para>
    ///
    /// <para>Pure C# (no Unity type), so the shapeshifter harness compiles it as it ships and holds it to the lab.
    /// <see cref="Field.Build"/> is the heavy part (seconds for a Giant): run it off the main thread.</para>
    /// </summary>
    public sealed class ShapeshifterMurmuration
    {
        // ---------------------------------------------------------------- the baked fields
        /// <summary>
        /// Every colony's murmuration target and recipe, as <c>Tools/Build/fauna_kit/shapeshifter/murmuration/bake_fields.py</c>
        /// writes them (<c>ShapeshifterMurmurationFields.bytes</c>, gzip): per colony its key, its grid (D up, H side,
        /// W along, K phases, voxel size H in world units at full size, surface area), its spine (stations sorted along
        /// the body, per phase), its settings by their lab names, and its solid shape per phase, one bit a voxel.
        /// </summary>
        public sealed class Bank
        {
            public sealed class Entry
            {
                public string Key;
                public int D, H, W, K;
                public float Voxel, Area, SpineRadius;
                public float[][] Spine;
                public string[] SettingNames;
                public float[] SettingValues;
                public byte[] Packed;

                /// <summary>A new field of this colony (not yet built: <see cref="Field.Build"/> it off the main thread).</summary>
                public Field NewField()
                {
                    int n = D * H * W, per = (n + 7) / 8;
                    var occ = new byte[K][];
                    for (int k = 0; k < K; k++)
                    {
                        var o = occ[k] = new byte[n];
                        for (int i = 0; i < n; i++) o[i] = (byte)((Packed[k * per + (i >> 3)] >> (7 - (i & 7))) & 1);
                    }
                    return new Field(D, H, W, K, Voxel, Area, occ, Spine, SpineRadius);
                }

                /// <summary>Its recipe for a swarm of <paramref name="bodies"/>: the lab's defaults overlaid with its own learned
                /// numbers, then with any learned for swarms at least that large (a name "at10:slots" holds from 10 bodies on;
                /// the thin-spined forms, tuned on 10-16 bodies, 2026-12-25). 0 bodies: the plain recipe.</summary>
                public Settings NewSettings(int bodies = 0, bool fold = false)
                {
                    var s = new Settings();
                    for (int i = 0; i < SettingNames.Length; i++)
                        if (SettingNames[i].IndexOf(':') < 0) s.Set(SettingNames[i], SettingValues[i]);
                    // folding on and a fold recipe learned: it overlays the plain one whatever the swarm's size
                    if (fold && HasFold)
                    {
                        for (int i = 0; i < SettingNames.Length; i++)
                            if (Folded(SettingNames[i], out string key)) s.Set(key, SettingValues[i]);
                        return s;
                    }
                    int best = 0;
                    for (int i = 0; i < SettingNames.Length; i++)
                        if (AtLeast(SettingNames[i], out int least, out _) && least <= bodies && least > best) best = least;
                    if (best > 0)
                        for (int i = 0; i < SettingNames.Length; i++)
                            if (AtLeast(SettingNames[i], out int least, out string key) && least == best) s.Set(key, SettingValues[i]);
                    return s;
                }

                /// <summary>True when some recipe of it (plain or for a swarm size) sends members on spine patrol: its field
                /// then needs its thin parts (<see cref="Field.BuildParts"/>).</summary>
                public bool UsesPatrol
                {
                    get
                    {
                        for (int i = 0; i < SettingNames.Length; i++)
                        {
                            string key = AtLeast(SettingNames[i], out _, out string k) ? k : Folded(SettingNames[i], out string f) ? f : SettingNames[i];
                            if (key == "slots" && SettingValues[i] > 0f) return true;
                        }
                        return false;
                    }
                }

                /// <summary>True when it holds a fold recipe (names "fold:gmax" and so on: the whole recipe for when the game's
                /// fold switch is on; the lionfish, 2026-12-26).</summary>
                public bool HasFold
                {
                    get
                    {
                        for (int i = 0; i < SettingNames.Length; i++) if (Folded(SettingNames[i], out _)) return true;
                        return false;
                    }
                }

                static bool Folded(string name, out string key)
                {
                    bool yes = name.StartsWith("fold:", StringComparison.Ordinal);
                    key = yes ? name.Substring(5) : name;
                    return yes;
                }

                static bool AtLeast(string name, out int least, out string key)
                {
                    least = 0; key = name;
                    int c = name.IndexOf(':');
                    if (c < 3 || !name.StartsWith("at", StringComparison.Ordinal)) return false;
                    if (!int.TryParse(name.Substring(2, c - 2), System.Globalization.NumberStyles.None, System.Globalization.CultureInfo.InvariantCulture, out least) || least <= 0) return false;
                    key = name.Substring(c + 1);
                    return true;
                }
            }

            public const int Magic = 0x464D5353;     // "SSMF"
            public const int Version = 1;
            readonly System.Collections.Generic.Dictionary<string, Entry> _byKey = new();

            public int Count => _byKey.Count;
            public bool TryGet(string key, out Entry e) => _byKey.TryGetValue(key ?? "", out e);
            public System.Collections.Generic.IEnumerable<Entry> Entries => _byKey.Values;

            public static Bank Parse(byte[] gz)
            {
                using var raw = new System.IO.MemoryStream(gz);
                using var unzip = new System.IO.Compression.GZipStream(raw, System.IO.Compression.CompressionMode.Decompress);
                using var r = new System.IO.BinaryReader(unzip, System.Text.Encoding.UTF8);
                if (r.ReadInt32() != Magic) throw new FormatException("not a shapeshifter murmuration bank");
                int v = r.ReadInt32();
                if (v != Version) throw new FormatException($"murmuration bank version {v}, this reader knows {Version}");
                var bank = new Bank();
                int count = r.ReadInt32();
                for (int c = 0; c < count; c++)
                {
                    var e = new Entry { Key = Str(r), D = r.ReadInt32(), H = r.ReadInt32(), W = r.ReadInt32(), K = r.ReadInt32(),
                                        Voxel = r.ReadSingle(), Area = r.ReadSingle(), SpineRadius = r.ReadSingle() };
                    int ns = r.ReadInt32();
                    e.Spine = new float[e.K][];
                    for (int k = 0; k < e.K; k++) { e.Spine[k] = new float[ns * 3]; for (int i = 0; i < ns * 3; i++) e.Spine[k][i] = r.ReadSingle(); }
                    int nset = r.ReadInt32();
                    e.SettingNames = new string[nset]; e.SettingValues = new float[nset];
                    for (int i = 0; i < nset; i++) { e.SettingNames[i] = Str(r); e.SettingValues[i] = r.ReadSingle(); }
                    int nb = r.ReadInt32();
                    e.Packed = r.ReadBytes(nb);
                    if (e.Packed.Length != nb || nb != e.K * ((e.D * e.H * e.W + 7) / 8)) throw new FormatException($"murmuration bank: {e.Key}'s shape is cut short");
                    bank._byKey[e.Key] = e;
                }
                return bank;
            }

            static string Str(System.IO.BinaryReader r)
            {
                int n = r.ReadInt32();
                return System.Text.Encoding.UTF8.GetString(r.ReadBytes(n));
            }
        }

        // ---------------------------------------------------------------- settings
        /// <summary>A recipe: the numbers school.js's DEF holds, overlaid with a learned recipe.</summary>
        public sealed class Settings
        {
            public float Theta = 0.8f, Hold = 0.25f, Hin = 0.3f, Rho = 0.9f, Press = 0.5f, Circ = 1f, Cs = 0.7f, Cover = 0.6f, Visc = 0.15f;
            public float V0 = 0.42f, Acc = 0.06f, Turn = 0.22f, Prec = 0.004f, Blind = -1f, Vac = 0.6f, Fit = 0.5f, TFull = 0f, Rel = 0f;
            public float Sl = 1f, Pa0 = 0f, Tilt = 0f, Wc = 0f, Eps = 2e-4f, MMin = 0.12f, MMax = 1.2f;
            /// <summary>Roll to sheet (2026-12-19, thin-spined Big swarms): each member rolls about its heading, at most
            /// Roll x its turn cap a step, so its thinnest axis follows the field's surface normal at level RLev (or its
            /// own level + Sl when RLev is negative). Drawing only: 0 leaves every place and heading exactly as before.</summary>
            public float Roll = 0f, RLev = -1f;
            /// <summary>Spine patrol (school.js "THIN-PART ANCHORS", 2026-12-25, thin-spined Big swarms of 10-16 bodies): the
            /// round(Slots x N) members picked by SPick (1: the thinnest bodies; 0: the most elongated) each hold one thin part
            /// of the colony (<see cref="Field.Parts"/>), pulled to its axis (SPull) and drifting along it (SPat x its speed),
            /// the segment shifted SRoot of its half length toward the body and inset SInset of the member's own half length
            /// at each end. 0 Slots leaves every member exactly as before.</summary>
            public float Slots = 0f, SPull = 0.15f, SPat = 0.4f, SInset = 0.6f, SRoot = 0f;
            public int SPick = 0;
            /// <summary>Fold and align (school.js "GENOME THINNING" and "ALIGN", 2026-12-25, the lionfish): with GMode 2 a
            /// patrol member's fold Gt moves toward GMax while it holds a part and toward 0 otherwise, at most GRate a step;
            /// it is drawn that share along the turning line toward its form folded into a needle, and its drawn heading
            /// leans GAlign x Gt toward its part's axis. Drawing only: places and headings are exactly as without it. GMode 0
            /// (the lab's thin map) is not in the game and folds nothing.</summary>
            public float GMax = 0f, GRate = 0.01f, GAlign = 0f;
            public int GMode = 0;
            public int Style = 1, Cycle = 240;

            /// <summary>The lab's "balanced" recipe (stage 2, plain pull seed 2; the ecology page's recipe.json).</summary>
            public static Settings Balanced() => new()
            {
                Wc = 0f, Theta = 0.9288907f, Hold = 0.8778487f, Hin = 0.5078522f, Rho = 0.8595446f, Press = 0.1f, Cs = 0.3796927f,
                Cover = 0.2510434f, Visc = 0.1358490f, Fit = 1.4468462f, Vac = 0.1563648f, Rel = 0.0090993f, TFull = 0f,
            };

            /// <summary>Set one number by its lab name (recipe JSON keys); false for a name it does not know.</summary>
            public bool Set(string key, float v)
            {
                switch (key)
                {
                    case "theta": Theta = v; return true; case "hold": Hold = v; return true; case "hin": Hin = v; return true;
                    case "rho": Rho = v; return true; case "press": Press = v; return true; case "circ": Circ = v; return true;
                    case "cs": Cs = v; return true; case "cover": Cover = v; return true; case "visc": Visc = v; return true;
                    case "v0": V0 = v; return true; case "acc": Acc = v; return true; case "turn": Turn = v; return true;
                    case "prec": Prec = v; return true; case "blind": Blind = v; return true; case "vac": Vac = v; return true;
                    case "fit": Fit = v; return true; case "tfull": TFull = v; return true; case "rel": Rel = v; return true;
                    case "sl": Sl = v; return true; case "pa0": Pa0 = v; return true; case "tilt": Tilt = v; return true;
                    case "wc": Wc = v; return true; case "eps": Eps = v; return true; case "mmin": MMin = v; return true;
                    case "roll": Roll = v; return true; case "rlev": RLev = v; return true;
                    case "slots": Slots = v; return true; case "spull": SPull = v; return true; case "spat": SPat = v; return true;
                    case "sinset": SInset = v; return true; case "sroot": SRoot = v; return true; case "spick": SPick = (int)v; return true;
                    case "gmax": GMax = v; return true; case "grate": GRate = v; return true; case "galign": GAlign = v; return true;
                    case "gmode": GMode = (int)v; return true;
                    case "mmax": MMax = v; return true; case "style": Style = (int)v; return true; case "cycle": Cycle = (int)v; return true;
                }
                return false;
            }
        }

        // ---------------------------------------------------------------- the colony's field
        public static readonly float[] Sig = { 0.75f, 1.5f, 3f, 6f };

        /// <summary>
        /// A colony's shape as the murmuration reads it: its solid occupancy at K phases of its swim, blurred at the
        /// four sizes of <see cref="Sig"/>, plus a tube along its spine (the stations, in order) so a thin neck still
        /// carries a stream. school.js: makeField.
        /// </summary>
        public sealed class Field
        {
            public readonly int D, Hh, W, K, N;
            /// <summary>World units a voxel at the colony's full size.</summary>
            public readonly float H;
            /// <summary>The colony's surface area at full size (world units squared): the mimic's area rule.</summary>
            public readonly float Area;
            public float Cx, Cy, Cz, X0, X1, Len, Vox;
            public byte[][][] Lev;          // [level][phase][voxel], 0..255
            byte[][][] _max;                // the largest value within two voxels, per level and phase (built lazily)
            readonly byte[][] _occ;         // [phase][voxel] 0/1 (the target)
            readonly float[][] _spine;      // [phase][stations x 3] (station places along the body, sorted by x)
            readonly float _spineRadius;
            public bool Built { get; private set; }

            /// <summary>One thin part of the colony at one phase: connected solid voxels whose level-2 blur stays under
            /// 80/255, at least 60 of them; its centroid, main axis (unit) and half length (sqrt(3 x variance along it)).</summary>
            public struct Part
            {
                public float Cx, Cy, Cz, Ax, Ay, Az, L;
                public int N;
            }

            /// <summary>[phase][part], largest first; null until <see cref="BuildParts"/> (only a patrolling recipe needs them).</summary>
            public Part[][] Parts;

            public Field(int d, int h, int w, int k, float unitsPerVoxel, float area, byte[][] occupancy, float[][] spine, float spineRadius)
            {
                D = d; Hh = h; W = w; K = k; N = d * h * w; H = unitsPerVoxel; Area = area;
                _occ = occupancy; _spine = spine; _spineRadius = spineRadius;
            }

            /// <summary>Blur every phase at every level, and measure the body. Seconds for a Giant: call it off the main thread.</summary>
            public void Build()
            {
                if (Built) return;
                var guide = new byte[K][];
                for (int k = 0; k < K; k++)
                {
                    guide[k] = (byte[])_occ[k].Clone();
                    if (_spineRadius > 0f && _spine != null) Tube(guide[k], _spine[k], _spineRadius);
                }
                Lev = new byte[Sig.Length][][];
                var f = new float[N]; var t1 = new float[N]; var t2 = new float[N];
                for (int l = 0; l < Sig.Length; l++)
                {
                    Lev[l] = new byte[K][];
                    for (int k = 0; k < K; k++)
                    {
                        var g = guide[k];
                        for (int i = 0; i < N; i++) f[i] = g[i];
                        var b = Blur3(f, D, Hh, W, Sig[l], t1, t2);
                        var u = new byte[N];
                        for (int i = 0; i < N; i++) u[i] = (byte)Math.Min(255, (int)MathF.Round(b[i] * 255f, MidpointRounding.AwayFromZero));
                        Lev[l][k] = u;
                    }
                }
                double cx = 0, cy = 0, cz = 0, m = 0; int x0 = W, x1 = 0;
                var o = guide[0];
                for (int dd = 0; dd < D; dd++)
                    for (int hh = 0; hh < Hh; hh++)
                        for (int ww = 0; ww < W; ww++)
                            if (o[(dd * Hh + hh) * W + ww] != 0) { cx += ww; cy += hh; cz += dd; m++; if (ww < x0) x0 = ww; if (ww > x1) x1 = ww; }
                Cx = (float)(cx / m); Cy = (float)(cy / m); Cz = (float)(cz / m); X0 = x0; X1 = x1; Len = x1 - x0 + 1; Vox = (float)m;
                _max = new byte[Sig.Length][][];
                for (int l = 0; l < Sig.Length; l++) _max[l] = new byte[K][];
                Built = true;
            }

            /// <summary>The thin parts of every phase (school.js makeField, opt.parts). After <see cref="Build"/>; off the main thread.</summary>
            public void BuildParts()
            {
                if (Parts != null) return;
                if (!Built) throw new InvalidOperationException("build the field before its parts");
                var parts = new Part[K][];
                var lab = new int[N];
                var stack = new System.Collections.Generic.List<int>();
                var pts = new System.Collections.Generic.List<int>();
                var found = new System.Collections.Generic.List<Part>();
                for (int k = 0; k < K; k++)
                {
                    var o = _occ[k]; var L = Lev[2][k];
                    for (int i = 0; i < N; i++) lab[i] = -1;
                    found.Clear();
                    int id = 0;
                    for (int i = 0; i < N; i++)
                    {
                        if (o[i] == 0 || L[i] >= 80 || lab[i] >= 0) continue;
                        stack.Clear(); pts.Clear(); stack.Add(i); lab[i] = id;
                        while (stack.Count > 0)
                        {
                            int c = stack[^1]; stack.RemoveAt(stack.Count - 1); pts.Add(c);
                            int x = c % W, y = (c / W) % Hh, z = c / (W * Hh);
                            for (int d = 0; d < 6; d++)
                            {
                                int X = x + (d == 0 ? 1 : d == 1 ? -1 : 0), Y = y + (d == 2 ? 1 : d == 3 ? -1 : 0), Z = z + (d == 4 ? 1 : d == 5 ? -1 : 0);
                                if (X < 0 || Y < 0 || Z < 0 || X >= W || Y >= Hh || Z >= D) continue;
                                int j = (Z * Hh + Y) * W + X;
                                if (o[j] != 0 && L[j] < 80 && lab[j] < 0) { lab[j] = id; stack.Add(j); }
                            }
                        }
                        id++;
                        if (pts.Count < 60) continue;
                        double cx = 0, cy = 0, cz = 0;
                        foreach (int c in pts) { cx += c % W; cy += (c / W) % Hh; cz += c / (W * Hh); }
                        cx /= pts.Count; cy /= pts.Count; cz /= pts.Count;
                        double c0 = 0, c1 = 0, c2 = 0, c3 = 0, c4 = 0, c5 = 0;
                        foreach (int c in pts)
                        {
                            double a = c % W - cx, b = (c / W) % Hh - cy, e = c / (W * Hh) - cz;
                            c0 += a * a; c1 += b * b; c2 += e * e; c3 += a * b; c4 += a * e; c5 += b * e;
                        }
                        double v0 = 0.6, v1 = 0.5, v2 = 0.62;
                        for (int it = 0; it < 30; it++)
                        {
                            double w0 = c0 * v0 + c3 * v1 + c4 * v2, w1 = c3 * v0 + c1 * v1 + c5 * v2, w2 = c4 * v0 + c5 * v1 + c2 * v2;
                            double l = Math.Sqrt(w0 * w0 + w1 * w1 + w2 * w2); if (l == 0) l = 1;
                            v0 = w0 / l; v1 = w1 / l; v2 = w2 / l;
                        }
                        double l1 = (v0 * (c0 * v0 + c3 * v1 + c4 * v2) + v1 * (c3 * v0 + c1 * v1 + c5 * v2) + v2 * (c4 * v0 + c5 * v1 + c2 * v2)) / pts.Count;
                        found.Add(new Part { Cx = (float)cx, Cy = (float)cy, Cz = (float)cz, Ax = (float)v0, Ay = (float)v1, Az = (float)v2,
                                             L = (float)Math.Sqrt(3 * l1), N = pts.Count });
                    }
                    // largest first; equal sizes keep the order they were found in (JS sort is stable)
                    var arr = found.ToArray();
                    var order = new int[arr.Length];
                    for (int i = 0; i < order.Length; i++) order[i] = i;
                    StableSort(order, (p, q) => arr[q].N.CompareTo(arr[p].N));
                    parts[k] = new Part[arr.Length];
                    for (int i = 0; i < order.Length; i++) parts[k][i] = arr[order[i]];
                }
                Parts = parts;
            }

            void Tube(byte[] occ, float[] st, float r)
            {
                int ns = st.Length / 3;
                for (int j = 0; j + 1 < ns; j++)
                {
                    float ax = st[j * 3], ay = st[j * 3 + 1], az = st[j * 3 + 2], bx = st[j * 3 + 3], by = st[j * 3 + 4], bz = st[j * 3 + 5];
                    float len = MathF.Sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay) + (bz - az) * (bz - az));
                    int steps = (int)MathF.Ceiling(len) + 1;
                    for (int q = 0; q <= steps; q++)
                    {
                        float fr = (float)q / steps, cx = ax + (bx - ax) * fr, cy = ay + (by - ay) * fr, cz = az + (bz - az) * fr;
                        for (int z = Math.Max(0, (int)MathF.Floor(cz - r)); z <= Math.Min(D - 1, (int)MathF.Ceiling(cz + r)); z++)
                            for (int y = Math.Max(0, (int)MathF.Floor(cy - r)); y <= Math.Min(Hh - 1, (int)MathF.Ceiling(cy + r)); y++)
                                for (int x = Math.Max(0, (int)MathF.Floor(cx - r)); x <= Math.Min(W - 1, (int)MathF.Ceiling(cx + r)); x++)
                                    if ((x - cx) * (x - cx) + (y - cy) * (y - cy) + (z - cz) * (z - cz) <= r * r) occ[(z * Hh + y) * W + x] = 1;
                    }
                }
            }

            // value and gradient of one level at one phase (trilinear), per voxel in 0..1
            void Tri(byte[] a, float x, float y, float z, float[] o, int at)
            {
                x = x < 0 ? 0 : x > W - 1.001f ? W - 1.001f : x; y = y < 0 ? 0 : y > Hh - 1.001f ? Hh - 1.001f : y; z = z < 0 ? 0 : z > D - 1.001f ? D - 1.001f : z;
                int x0 = (int)x, y0 = (int)y, z0 = (int)z; float fx = x - x0, fy = y - y0, fz = z - z0; int i = (z0 * Hh + y0) * W + x0, sy = W, sz = Hh * W;
                float a000 = a[i], a100 = a[i + 1], a010 = a[i + sy], a110 = a[i + sy + 1], a001 = a[i + sz], a101 = a[i + sz + 1], a011 = a[i + sz + sy], a111 = a[i + sz + sy + 1];
                float c00 = a000 + (a100 - a000) * fx, c10 = a010 + (a110 - a010) * fx, c01 = a001 + (a101 - a001) * fx, c11 = a011 + (a111 - a011) * fx, c0 = c00 + (c10 - c00) * fy, c1 = c01 + (c11 - c01) * fy;
                o[at] = (c0 + (c1 - c0) * fz) / 255f;
                o[at + 1] = (((a100 - a000) * (1 - fy) + (a110 - a010) * fy) * (1 - fz) + ((a101 - a001) * (1 - fy) + (a111 - a011) * fy) * fz) / 255f;
                o[at + 2] = ((c10 - c00) * (1 - fz) + (c11 - c01) * fz) / 255f;
                o[at + 3] = (c1 - c0) / 255f;
            }

            readonly float[] _s = new float[16];

            /// <summary>Level (fractional, 0..3) and phase (fractional, 0..K) at a place: [value, gx, gy, gz] into out.</summary>
            public void Sample(float lam, float ph, float x, float y, float z, float[] o)
            {
                int nl = Sig.Length;
                lam = lam < 0 ? 0 : lam > nl - 1 ? nl - 1 : lam;
                int l0 = Math.Min(nl - 2, (int)lam); float fl = lam - l0;
                ph = ((ph % K) + K) % K; int k0 = (int)ph; float fk = ph - k0; int k1 = (k0 + 1) % K;
                Tri(Lev[l0][k0], x, y, z, _s, 0); Tri(Lev[l0][k1], x, y, z, _s, 4);
                if (fl > 1e-3f) { Tri(Lev[l0 + 1][k0], x, y, z, _s, 8); Tri(Lev[l0 + 1][k1], x, y, z, _s, 12); }
                else for (int i = 0; i < 4; i++) { _s[8 + i] = _s[i]; _s[12 + i] = _s[4 + i]; }
                for (int i = 0; i < 4; i++) { float a = _s[i] + (_s[8 + i] - _s[i]) * fl, b = _s[4 + i] + (_s[12 + i] - _s[4 + i]) * fl; o[i] = a + (b - a) * fk; }
            }

            /// <summary>The largest value of a level within two voxels (a thin part never reaches 1, so a member holds its
            /// level relative to this).</summary>
            public float LocalMax(int l, int k, float x, float y, float z)
            {
                var m = _max[l][k];
                if (m == null)
                {
                    var a = Lev[l][k]; var t = new byte[N]; var u = new byte[N]; m = new byte[N];
                    Dilate(a, t, 1, W, i => i % W); Dilate(t, u, W, Hh, i => (i / W) % Hh); Dilate(u, m, Hh * W, D, i => i / (Hh * W));
                    _max[l][k] = m;
                }
                int xi = x < 0 ? 0 : x > W - 1 ? W - 1 : (int)MathF.Round(x, MidpointRounding.AwayFromZero);
                int yi = y < 0 ? 0 : y > Hh - 1 ? Hh - 1 : (int)MathF.Round(y, MidpointRounding.AwayFromZero);
                int zi = z < 0 ? 0 : z > D - 1 ? D - 1 : (int)MathF.Round(z, MidpointRounding.AwayFromZero);
                return m[(zi * Hh + yi) * W + xi] / 255f;
            }

            /// <summary>Every level's local maximum at every phase now, instead of the first time a member reads it (so a
            /// worker thread pays for it with <see cref="Build"/>, not the frame a swarm first reaches a phase).</summary>
            public void BuildLocalMax()
            {
                for (int l = 0; l < Sig.Length; l++)
                    for (int k = 0; k < K; k++)
                        LocalMax(l, k, 0f, 0f, 0f);
            }

            void Dilate(byte[] src, byte[] dst, int st, int lim, Func<int, int> pos)
            {
                for (int i = 0; i < N; i++)
                {
                    int p = pos(i); byte v = src[i];
                    for (int d = 1; d <= 2; d++)
                    {
                        if (p - d >= 0 && src[i - d * st] > v) v = src[i - d * st];
                        if (p + d < lim && src[i + d * st] > v) v = src[i + d * st];
                    }
                    dst[i] = v;
                }
            }
        }

        /// <summary>An insertion sort of indices (stable, as JS's Array.prototype.sort is): few items, so plain is fine.</summary>
        static void StableSort(int[] a, Comparison<int> cmp)
        {
            for (int i = 1; i < a.Length; i++)
            {
                int v = a[i], j = i - 1;
                while (j >= 0 && cmp(a[j], v) > 0) { a[j + 1] = a[j]; j--; }
                a[j + 1] = v;
            }
        }

        /// <summary>Separable Gaussian blur of a D x H x W grid (school.js blur3): x, then y, then z. Returns tmp.</summary>
        public static float[] Blur3(float[] src, int D, int H, int W, float sig, float[] tmp, float[] dst)
        {
            int R = (int)MathF.Ceiling(sig * 2.5f);
            var ker = new float[2 * R + 1]; float sum = 0;
            for (int i = -R; i <= R; i++) { ker[i + R] = MathF.Exp(-i * i / (2 * sig * sig)); sum += ker[i + R]; }
            for (int i = 0; i <= 2 * R; i++) ker[i] /= sum;
            Pass(src, tmp, W, 1, D * H, o => o * W, ker, R);
            Pass(tmp, dst, H, W, D * W, o => (o / W) * H * W + (o % W), ker, R);
            Pass(dst, tmp, D, H * W, H * W, o => o, ker, R);
            return tmp;
        }

        static void Pass(float[] a, float[] b, int n1, int st, int nOther, Func<int, int> idx, float[] ker, int R)
        {
            for (int o = 0; o < nOther; o++)
            {
                int bs = idx(o);
                for (int i = 0; i < n1; i++)
                {
                    float v = 0; int lo = Math.Max(0, i - R), hi = Math.Min(n1 - 1, i + R);
                    for (int j = lo; j <= hi; j++) v += ker[j - i + R] * a[bs + j * st];
                    b[bs + i * st] = v;
                }
            }
        }

        // ---------------------------------------------------------------- the swarm
        public readonly Field F;
        public readonly Settings P;
        public readonly int Count;
        /// <summary>The mimic's scale: its length over the colony's.</summary>
        public readonly float M;
        /// <summary>World units a grid unit in the mimic (H x M).</summary>
        public readonly float UnitsPerVoxel;
        public readonly float[] Px, Py, Pz, Vx, Vy, Vz, Hx, Hy, Hz;
        /// <summary>Each member's roll about its heading (radians; 0 unless the recipe rolls) and whether its body's up
        /// extent is its thin one (set by the caller; true by default).</summary>
        public readonly float[] Roll;
        public readonly bool[] ThinUp;
        readonly float[] _hl, _hw, _rr, _lam, _vcap, _tcap, _acap, _ux, _uy, _uz, _bulk;
        readonly byte[] _far;
        /// <summary>The thin part each member patrols (-1: none) and where that part was last seen; its drift direction.</summary>
        readonly int[] _slot;
        readonly float[] _anc, _pdir;
        /// <summary>Each member's fold (0..1 along the turning line toward its needle; all 0 unless the recipe folds).</summary>
        public readonly float[] Gt;
        /// <summary>The axis of the part each member last patrolled, signed to its heading then (school.js pax).</summary>
        readonly float[] _pax;
        int _t;

        // vacancy: a coarse grid (cells of two voxels) of the shape minus the members' own bulk
        readonly int _cw, _ch, _cd, _cn;
        readonly float[] _mf, _mt, _mb, _rf;
        readonly float[][] _tc;
        readonly float[] _tcSum;

        /// <summary>
        /// A swarm of <paramref name="halfLength"/> / <paramref name="halfWidth"/> (world units, each member's body
        /// along and across its heading) and prism counts, starting at grid places, headings and velocities the caller
        /// sets in <see cref="Px"/> and the rest (school.js makeSchool; the caller places them where the members are).
        /// </summary>
        public ShapeshifterMurmuration(Field field, Settings settings, float[] halfLength, float[] halfWidth, int[] prisms)
        {
            F = field; P = settings; Count = prisms.Length;
            int n = Count;
            double foot = 0; float wide = 0;
            for (int i = 0; i < n; i++) { foot += Math.PI * halfLength[i] * halfWidth[i]; wide = Math.Max(wide, 2 * halfWidth[i]); }
            float trunk = 2f * MathF.Sqrt(F.Vox / (MathF.PI * F.Len)) * F.H;
            M = Math.Max(P.MMin, Math.Min(P.MMax, Math.Max(MathF.Sqrt((float)(foot / (P.Cover * F.Area))), P.Fit * wide / trunk)));
            UnitsPerVoxel = F.H * M;
            Px = new float[n]; Py = new float[n]; Pz = new float[n]; Vx = new float[n]; Vy = new float[n]; Vz = new float[n];
            Hx = new float[n]; Hy = new float[n]; Hz = new float[n];
            Roll = new float[n]; ThinUp = new bool[n];
            for (int i = 0; i < n; i++) ThinUp[i] = true;
            _hl = new float[n]; _hw = new float[n]; _rr = new float[n]; _lam = new float[n]; _vcap = new float[n]; _tcap = new float[n]; _acap = new float[n];
            _ux = new float[n]; _uy = new float[n]; _uz = new float[n]; _bulk = new float[n]; _far = new byte[n];
            for (int i = 0; i < n; i++)
            {
                _hl[i] = halfLength[i] / UnitsPerVoxel; _hw[i] = halfWidth[i] / UnitsPerVoxel; _rr[i] = MathF.Sqrt(_hl[i] * _hw[i]);
                _lam[i] = P.Blind >= 0 ? P.Blind : (float)(Math.Log(Math.Max(1e-3f, P.Cs * _rr[i] / Sig[0])) / Math.Log(2.0));
                float sz = MathF.Log(Math.Max(1, prisms[i])) / MathF.Log(20f);
                _vcap[i] = P.V0 * (1.2f - 0.5f * sz); _tcap[i] = P.Turn * (1f - 0.6f * sz); _acap[i] = P.Acc * (1f - 0.5f * sz);
                Hx[i] = 1f; Px[i] = F.Cx; Py[i] = F.Cy; Pz[i] = F.Cz;
            }
            _cw = (int)MathF.Ceiling(F.W / 2f) + 1; _ch = (int)MathF.Ceiling(F.Hh / 2f) + 1; _cd = (int)MathF.Ceiling(F.D / 2f) + 1; _cn = _cw * _ch * _cd;
            _mf = new float[_cn]; _mt = new float[_cn]; _mb = new float[_cn]; _rf = new float[_cn];
            _tc = new float[F.K][]; _tcSum = new float[F.K];
            if (P.Vac > 0)
            {
                for (int k = 0; k < F.K; k++)
                {
                    var a = new float[_cn]; var L = F.Lev[2][k]; float s = 0;
                    for (int z = 0; z < _cd; z++)
                        for (int y = 0; y < _ch; y++)
                            for (int x = 0; x < _cw; x++)
                            {
                                int ii = (Math.Min(F.D - 1, z * 2) * F.Hh + Math.Min(F.Hh - 1, y * 2)) * F.W + Math.Min(F.W - 1, x * 2);
                                float v = L[ii] / 255f;
                                if (P.Wc > 0) v *= 1 + P.Wc * Math.Max(0, F.Lev[0][k][ii] / 255f - v);
                                a[(z * _ch + y) * _cw + x] = v; s += v;
                            }
                    _tc[k] = a; _tcSum[k] = s;
                }
            }
            // spine patrol: the round(Slots x N) members picked by SPick each hold one thin part, largest part first
            _slot = new int[n]; _anc = new float[n * 3]; _pdir = new float[n]; Gt = new float[n]; _pax = new float[n * 3];
            for (int i = 0; i < n; i++) { _slot[i] = -1; _pdir[i] = 1f; }
            if (P.Slots > 0 && F.Parts != null && F.Parts[0].Length > 0)
            {
                int ns = Math.Min(F.Parts[0].Length, (int)MathF.Floor(P.Slots * n + 0.5f));
                var ord = new int[n];
                for (int i = 0; i < n; i++) ord[i] = i;
                if (P.SPick == 1) StableSort(ord, (a, b) => Math.Sign(_hw[a] - _hw[b]));
                else StableSort(ord, (a, b) => Math.Sign(_hl[b] / _hw[b] - _hl[a] / _hw[a]));
                for (int q = 0; q < ns; q++)
                {
                    int i = ord[q]; var pt = F.Parts[0][q];
                    _slot[i] = q; _anc[i * 3] = pt.Cx; _anc[i * 3 + 1] = pt.Cy; _anc[i * 3 + 2] = pt.Cz;
                }
            }
            float sb = 0;
            for (int i = 0; i < n; i++) { _bulk[i] = _hl[i] * _hw[i] * _hw[i]; sb += _bulk[i]; }
            for (int i = 0; i < n; i++) _bulk[i] /= sb;
        }

        /// <summary>Steps taken.</summary>
        public int Time { get => _t; set => _t = value; }

        /// <summary>The colony's swim phase now (0..K).</summary>
        public float Phase => (_t % P.Cycle) / (float)P.Cycle * F.K;

        /// <summary>The thin part member i patrols, or -1.</summary>
        public int Patrol(int i) => _slot[i];

        /// <summary>True when the recipe folds patrol members (GMode 2 with a GMax).</summary>
        public bool Folds => P.GMax > 0f && P.GMode == 2;

        /// <summary>Which of the five baked fold levels member i is drawn at (school.js/score.js round(gt x 4)); 0 unfolded.</summary>
        public int FoldLevel(int i) => Folds ? (int)MathF.Floor(Gt[i] * 4f + 0.5f) : 0;

        /// <summary>Member i's drawn heading (score.js): its heading, leaned GAlign x its fold toward its part's axis while it
        /// patrols. The heading itself when the recipe does not align.</summary>
        public void DrawnHeading(int i, out float hx, out float hy, out float hz)
        {
            hx = Hx[i]; hy = Hy[i]; hz = Hz[i];
            if (P.GAlign <= 0f || !Folds || _slot[i] < 0) return;
            float w = P.GAlign * Gt[i], ax = _pax[i * 3], ay = _pax[i * 3 + 1], az = _pax[i * 3 + 2];
            if (ax * ax + ay * ay + az * az <= 0.5f) return;
            hx += (ax - hx) * w; hy += (ay - hy) * w; hz += (az - hz) * w;
            float l = MathF.Sqrt(hx * hx + hy * hy + hz * hz);
            if (l == 0f) l = 1f;
            hx /= l; hy /= l; hz /= l;
        }

        /// <summary>True when member i was beyond its own field on the last step (homing on the coarsest one).</summary>
        public bool Far(int i) => _far[i] != 0;

        void Dep(float x, float y, float z, float w)
        {
            x /= 2; y /= 2; z /= 2;
            x = x < 0 ? 0 : x > _cw - 1.001f ? _cw - 1.001f : x; y = y < 0 ? 0 : y > _ch - 1.001f ? _ch - 1.001f : y; z = z < 0 ? 0 : z > _cd - 1.001f ? _cd - 1.001f : z;
            int x0 = (int)x, y0 = (int)y, z0 = (int)z; float fx = x - x0, fy = y - y0, fz = z - z0; int i = (z0 * _ch + y0) * _cw + x0;
            _mf[i] += w * (1 - fx) * (1 - fy) * (1 - fz); _mf[i + 1] += w * fx * (1 - fy) * (1 - fz); _mf[i + _cw] += w * (1 - fx) * fy * (1 - fz); _mf[i + _cw + 1] += w * fx * fy * (1 - fz);
            int j = i + _cw * _ch;
            _mf[j] += w * (1 - fx) * (1 - fy) * fz; _mf[j + 1] += w * fx * (1 - fy) * fz; _mf[j + _cw] += w * (1 - fx) * fy * fz; _mf[j + _cw + 1] += w * fx * fy * fz;
        }

        float _vg0, _vg1, _vg2;

        void VacGrad(float x, float y, float z)
        {
            x /= 2; y /= 2; z /= 2;
            x = x < 0 ? 0 : x > _cw - 1.001f ? _cw - 1.001f : x; y = y < 0 ? 0 : y > _ch - 1.001f ? _ch - 1.001f : y; z = z < 0 ? 0 : z > _cd - 1.001f ? _cd - 1.001f : z;
            int x0 = (int)x, y0 = (int)y, z0 = (int)z; float fx = x - x0, fy = y - y0, fz = z - z0; int i = (z0 * _ch + y0) * _cw + x0, sy = _cw, sz = _cw * _ch;
            var a = _rf;
            float a000 = a[i], a100 = a[i + 1], a010 = a[i + sy], a110 = a[i + sy + 1], a001 = a[i + sz], a101 = a[i + sz + 1], a011 = a[i + sz + sy], a111 = a[i + sz + sy + 1];
            float c00 = a000 + (a100 - a000) * fx, c10 = a010 + (a110 - a010) * fx, c01 = a001 + (a101 - a001) * fx, c11 = a011 + (a111 - a011) * fx, c0 = c00 + (c10 - c00) * fy, c1 = c01 + (c11 - c01) * fy;
            _vg0 = (((a100 - a000) * (1 - fy) + (a110 - a010) * fy) * (1 - fz) + ((a101 - a001) * (1 - fy) + (a111 - a011) * fy) * fz) / 2;
            _vg1 = ((c10 - c00) * (1 - fz) + (c11 - c01) * fz) / 2;
            _vg2 = (c1 - c0) / 2;
        }

        void Vacancy(int k)
        {
            Array.Clear(_mf, 0, _cn);
            var T = _tc[k]; float sum = _tcSum[k];
            for (int i = 0; i < Count; i++)
            {
                float w = _bulk[i] * sum / 3, o = _hl[i] * 0.55f;
                Dep(Px[i], Py[i], Pz[i], w);
                Dep(Px[i] + Hx[i] * o, Py[i] + Hy[i] * o, Pz[i] + Hz[i] * o, w);
                Dep(Px[i] - Hx[i] * o, Py[i] - Hy[i] * o, Pz[i] - Hz[i] * o, w);
            }
            var b = Blur3(_mf, _cd, _ch, _cw, 1.5f, _mt, _mb);
            for (int i = 0; i < _cn; i++) _rf[i] = T[i] - b[i];
        }

        readonly float[] _a = new float[4], _a1 = new float[4], _a2 = new float[4], _a3 = new float[4];

        /// <summary>school.js "ROLL TO SHEET": the field's gradient without its heading part is the surface normal; the
        /// member rolls toward lying in that surface, modulo half a turn, at most Roll x its turn cap.</summary>
        void RollToSheet(int i, float ph)
        {
            int nl = Sig.Length;
            F.Sample(P.RLev >= 0 ? P.RLev : Math.Min(nl - 1, _lam[i] + P.Sl), ph, Px[i], Py[i], Pz[i], _a3);
            float gx = _a3[1], gy = _a3[2], gz = _a3[3];
            float gh = gx * Hx[i] + gy * Hy[i] + gz * Hz[i];
            gx -= gh * Hx[i]; gy -= gh * Hy[i]; gz -= gh * Hz[i];
            float gl = MathF.Sqrt(gx * gx + gy * gy + gz * gz);
            if (gl <= 2e-3f) return;
            gx /= gl; gy /= gl; gz /= gl;
            Basis(Hx[i], Hy[i], Hz[i], 0f, out float rx, out float ry, out float rz, out float ux, out float uy, out float uz);
            float nr = gx * rx + gy * ry + gz * rz, nu = gx * ux + gy * uy + gz * uz;
            float tgt = ThinUp[i] ? MathF.Atan2(-nr, nu) : MathF.Atan2(nu, nr);
            float d = tgt - Roll[i];
            d -= MathF.PI * MathF.Floor(d / MathF.PI + 0.5f);   // JS Math.round: a half turns up (MathF.Round would go to even)
            float cap = P.Roll * _tcap[i];
            Roll[i] += d > cap ? cap : d < -cap ? -cap : d;
        }

        /// <summary>school.js basisOf: a member's right and up in the grid (right = grid up x heading), rolled by
        /// <paramref name="roll"/> about its heading.</summary>
        public static void Basis(float hx, float hy, float hz, float roll, out float rx, out float ry, out float rz,
            out float ux, out float uy, out float uz)
        {
            rx = -hy; ry = hx; rz = 0f;
            float l = MathF.Sqrt(rx * rx + ry * ry + rz * rz);
            if (l < 1e-4f) { rx = 1f; ry = 0f; rz = 0f; l = 1f; }
            rx /= l; ry /= l; rz /= l;
            float upx = hy * rz - hz * ry, upy = hz * rx - hx * rz, upz = hx * ry - hy * rx;
            if (roll == 0f) { ux = upx; uy = upy; uz = upz; return; }
            float c = MathF.Cos(roll), si = MathF.Sin(roll);
            float rx2 = c * rx + si * upx, ry2 = c * ry + si * upy, rz2 = c * rz + si * upz;
            ux = -si * rx + c * upx; uy = -si * ry + c * upy; uz = -si * rz + c * upz;
            rx = rx2; ry = ry2; rz = rz2;
        }

        /// <summary>school.js "THIN-PART ANCHORS": member i follows its part to the nearest part of this phase, is pulled to
        /// the part's axis segment and drifts along it, turning back at the ends. Replaces its steering this step.</summary>
        void Patrolling(int i, float ph, float x, float y, float z, ref float dx, ref float dy, ref float dz)
        {
            var PS = F.Parts[(int)MathF.Floor(ph + 0.5f) % F.K];
            int best = -1; float bd = 1e9f;
            for (int p = 0; p < PS.Length; p++)
            {
                float ex = PS[p].Cx - _anc[i * 3], ey = PS[p].Cy - _anc[i * 3 + 1], ez = PS[p].Cz - _anc[i * 3 + 2], d = ex * ex + ey * ey + ez * ez;
                if (d < bd) { bd = d; best = p; }
            }
            if (best < 0) return;
            var pt = PS[best];
            _anc[i * 3] = pt.Cx; _anc[i * 3 + 1] = pt.Cy; _anc[i * 3 + 2] = pt.Cz;
            float ax = pt.Ax, ay = pt.Ay, az = pt.Az, ox = 0, oy = 0, oz = 0;
            if (P.SRoot > 0)
            {
                float sgn = (F.Cx - pt.Cx) * ax + (F.Cy - pt.Cy) * ay + (F.Cz - pt.Cz) * az > 0 ? 1 : -1, sh = P.SRoot * pt.L * sgn;
                ox = ax * sh; oy = ay * sh; oz = az * sh;
            }
            float cx0 = pt.Cx + ox, cy0 = pt.Cy + oy, cz0 = pt.Cz + oz, rx = x - cx0, ry = y - cy0, rz = z - cz0, pr = rx * ax + ry * ay + rz * az;
            float lr = Math.Max(0, pt.L * (1 - P.SRoot) - _hl[i] * P.SInset);
            float sg = _pdir[i];
            if (pr > lr) sg = -1; else if (pr < -lr) sg = 1;
            _pdir[i] = sg;
            float c = Math.Max(-lr, Math.Min(lr, pr));
            float sd = ax * Hx[i] + ay * Hy[i] + az * Hz[i] < 0 ? -1f : 1f;
            _pax[i * 3] = ax * sd; _pax[i * 3 + 1] = ay * sd; _pax[i * 3 + 2] = az * sd;
            float qx = cx0 + ax * c - x, qy = cy0 + ay * c - y, qz = cz0 + az * c - z;
            float ql = MathF.Sqrt(qx * qx + qy * qy + qz * qz), pull = Math.Min(_vcap[i], ql * P.SPull) / (ql > 0 ? ql : 1);
            dx = qx * pull + ax * sg * _vcap[i] * P.SPat; dy = qy * pull + ay * sg * _vcap[i] * P.SPat; dz = qz * pull + az * sg * _vcap[i] * P.SPat;
        }

        /// <summary>One step of the swarm (school.js makeSchool's step).</summary>
        public void Step()
        {
            int n = Count, K = F.K, nl = Sig.Length;
            if (P.Vac > 0 && _t % 4 == 0) Vacancy((int)MathF.Round((_t % P.Cycle) / (float)P.Cycle * K, MidpointRounding.AwayFromZero) % K);
            float ph = (_t % P.Cycle) / (float)P.Cycle * K, dph = K / (float)P.Cycle, pa = P.Pa0 + _t * P.Prec, tn = 1f / MathF.Sqrt(1 + P.Tilt * P.Tilt);
            float ay = P.Style == 1 ? MathF.Cos(pa) * tn : 0, az = P.Style == 1 ? MathF.Sin(pa) * tn : 0, axl = P.Style == 1 ? P.Tilt * tn : 1;
            for (int i = 0; i < n; i++)
            {
                float x = Px[i], y = Py[i], z = Pz[i], dx, dy, dz;
                F.Sample(_lam[i], ph, x, y, z, _a); F.Sample(_lam[i], ph + dph, x, y, z, _a1);
                float g2 = _a[1] * _a[1] + _a[2] * _a[2] + _a[3] * _a[3];
                _far[i] = 0;
                if (_a[0] < 0.02f && g2 < 1e-5f)
                {
                    // beyond its own field: follow the coarsest one, then the body's centre
                    F.Sample(nl - 1, ph, x, y, z, _a2);
                    float q2 = _a2[1] * _a2[1] + _a2[2] * _a2[2] + _a2[3] * _a2[3]; _far[i] = 1;
                    float ex, ey, ez;
                    if (_a2[0] > 0.004f && q2 > 1e-7f) { float q = MathF.Sqrt(q2); ex = _a2[1] / q; ey = _a2[2] / q; ez = _a2[3] / q; }
                    else { ex = F.Cx - x; ey = F.Cy - y; ez = F.Cz - z; float q = MathF.Sqrt(ex * ex + ey * ey + ez * ez); if (q == 0) q = 1; ex /= q; ey /= q; ez /= q; }
                    dx = ex * _vcap[i]; dy = ey * _vcap[i]; dz = ez * _vcap[i];
                }
                else
                {
                    // hold the level set of its own field as the colony moves, and stream along the body
                    float th = P.Theta;
                    if (P.Rel > 0)
                    {
                        int l0 = Math.Max(0, Math.Min(nl - 1, (int)MathF.Round(_lam[i], MidpointRounding.AwayFromZero)));
                        th *= Math.Max(P.Rel, F.LocalMax(l0, (int)MathF.Round(ph, MidpointRounding.AwayFromZero) % K, x, y, z));
                    }
                    float err = th - _a[0];
                    float f = (-(_a1[0] - _a[0]) + P.Hold * (err > 0 ? err : err * P.Hin)) / (g2 + P.Eps);
                    float nx = _a[1] * f, ny = _a[2] * f, nz = _a[3] * f, nm = MathF.Sqrt(nx * nx + ny * ny + nz * nz), cap = _vcap[i];
                    if (nm > cap) { nx *= cap / nm; ny *= cap / nm; nz *= cap / nm; }
                    F.Sample(Math.Min(nl - 1, _lam[i] + P.Sl), ph, x, y, z, _a2);
                    float q = MathF.Sqrt(_a2[1] * _a2[1] + _a2[2] * _a2[2] + _a2[3] * _a2[3]), tx = 0, ty = 0, tz = 0;
                    if (q > 1e-4f)
                    {
                        float gx = _a2[1] / q, gy = _a2[2] / q, gz = _a2[3] / q;
                        tx = gy * az - gz * ay; ty = gz * axl - gx * az; tz = gx * ay - gy * axl;
                        if (P.TFull > 0) { float tl = MathF.Sqrt(tx * tx + ty * ty + tz * tz), k2 = Math.Min(1, tl / P.TFull) / (tl > 0 ? tl : 1); tx *= k2; ty *= k2; tz *= k2; }
                    }
                    float on = Math.Min(1, _a[0] / 0.1f) * Math.Min(1, q / 0.004f), cv = P.Circ * _vcap[i] * on;
                    dx = nx + tx * cv; dy = ny + ty * cv; dz = nz + tz * cv;
                }
                if (_slot[i] >= 0) Patrolling(i, ph, x, y, z, ref dx, ref dy, ref dz);
                // room: bodies keep room by size (long along their heading), and the smaller gives way
                float rx = 0, ry = 0, rz = 0, mvx = 0, mvy = 0, mvz = 0, mw = 0;
                for (int j = 0; j < n; j++)
                {
                    if (j == i) continue;
                    float ox = x - Px[j], oy = y - Py[j], oz = z - Pz[j], reach = (_hl[i] + _hl[j]) * P.Rho * 1.6f;
                    if (ox > reach || ox < -reach || oy > reach || oy < -reach || oz > reach || oz < -reach) continue;
                    float d = MathF.Sqrt(ox * ox + oy * oy + oz * oz); if (d == 0) d = 1e-6f;
                    float ix = ox / d, iy = oy / d, iz = oz / d, ci = ix * Hx[i] + iy * Hy[i] + iz * Hz[i], cj = ix * Hx[j] + iy * Hy[j] + iz * Hz[j];
                    float ri = MathF.Sqrt(ci * ci * _hl[i] * _hl[i] + (1 - ci * ci) * _hw[i] * _hw[i]), rj = MathF.Sqrt(cj * cj * _hl[j] * _hl[j] + (1 - cj * cj) * _hw[j] * _hw[j]), room = P.Rho * (ri + rj);
                    if (d < room * 1.6f) { float w = _rr[j] * _rr[j]; mvx += Vx[j] * w; mvy += Vy[j] * w; mvz += Vz[j] * w; mw += w; }
                    if (d >= room) continue;
                    float share = _rr[j] * _rr[j] / (_rr[i] * _rr[i] + _rr[j] * _rr[j]), push = P.Press * (room - d) * 2 * share;
                    rx += ix * push; ry += iy * push; rz += iz * push;
                }
                float em = MathF.Sqrt(rx * rx + ry * ry + rz * rz), ecap = _vcap[i] * 1.5f;
                if (em > ecap) { rx *= ecap / em; ry *= ecap / em; rz *= ecap / em; }
                dx += rx; dy += ry; dz += rz;
                if (mw > 0) { dx += P.Visc * (mvx / mw - dx); dy += P.Visc * (mvy / mw - dy); dz += P.Visc * (mvz / mw - dz); }
                if (P.Vac > 0 && _slot[i] < 0)
                {
                    VacGrad(x, y, z);
                    float q = MathF.Sqrt(_vg0 * _vg0 + _vg1 * _vg1 + _vg2 * _vg2);
                    if (q > 1e-6f) { float k2 = P.Vac * _vcap[i] * Math.Min(1, q / 0.03f) / q; dx += _vg0 * k2; dy += _vg1 * k2; dz += _vg2 * k2; }
                }
                _ux[i] = dx; _uy[i] = dy; _uz[i] = dz;
            }
            for (int i = 0; i < n; i++)
            {
                // acceleration, turning and speed limits by size
                float ax = _ux[i] - Vx[i], ay2 = _uy[i] - Vy[i], az2 = _uz[i] - Vz[i], am = MathF.Sqrt(ax * ax + ay2 * ay2 + az2 * az2);
                if (am > _acap[i]) { ax *= _acap[i] / am; ay2 *= _acap[i] / am; az2 *= _acap[i] / am; }
                float nx = Vx[i] + ax, ny = Vy[i] + ay2, nz = Vz[i] + az2, sp = MathF.Sqrt(nx * nx + ny * ny + nz * nz);
                if (sp > 1e-4f)
                {
                    float dxn = nx / sp, dyn = ny / sp, dzn = nz / sp, c = Math.Max(-1, Math.Min(1, dxn * Hx[i] + dyn * Hy[i] + dzn * Hz[i])), ang = MathF.Acos(c);
                    if (ang > _tcap[i])
                    {
                        float qx = dxn - c * Hx[i], qy = dyn - c * Hy[i], qz = dzn - c * Hz[i], ql = MathF.Sqrt(qx * qx + qy * qy + qz * qz);
                        if (ql < 1e-4f) { qx = -Hy[i]; qy = Hx[i]; qz = 0; ql = MathF.Sqrt(qx * qx + qy * qy); if (ql < 1e-4f) { qx = 1; qy = 0; ql = 1; } }
                        float co = MathF.Cos(_tcap[i]), si = MathF.Sin(_tcap[i]) / ql;
                        dxn = Hx[i] * co + qx * si; dyn = Hy[i] * co + qy * si; dzn = Hz[i] * co + qz * si;
                        float nl2 = MathF.Sqrt(dxn * dxn + dyn * dyn + dzn * dzn); if (nl2 == 0) nl2 = 1;
                        dxn /= nl2; dyn /= nl2; dzn /= nl2;
                        sp *= Math.Max(0.3f, MathF.Cos(Math.Min(1.4f, ang - _tcap[i])));
                    }
                    if (sp > _vcap[i]) sp = _vcap[i];
                    Hx[i] = dxn; Hy[i] = dyn; Hz[i] = dzn; nx = dxn * sp; ny = dyn * sp; nz = dzn * sp;
                }
                if (Folds)
                {
                    float tg = _slot[i] >= 0 ? P.GMax : 0f, dg = tg - Gt[i];
                    Gt[i] += dg > P.GRate ? P.GRate : dg < -P.GRate ? -P.GRate : dg;
                }
                if (P.Roll > 0) RollToSheet(i, ph);
                Vx[i] = nx; Vy[i] = ny; Vz[i] = nz; Px[i] += nx; Py[i] += ny; Pz[i] += nz;
            }
            _t++;
        }
    }
}
