using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A shapeshifter's skin from its genome, and the TURNING LINE between two genomes
    /// (<c>Tools/Build/fauna_kit/eigen/genome.py</c> and <c>shapeshifter/shapeshifter.py: shift</c>, line for line as the
    /// lab's page runs them).
    ///
    /// <para><b>The skin.</b> 32 strands (16 ribbons two vertices wide, 16 three-sided tubes), each a cubic B-spline of
    /// ten control points swept into 36 rings: 2,880 vertices. The trunk is strand <see cref="ShapeshifterLibrary.Trunk"/>;
    /// every other tube joins the trunk at a share of its length, and ribbon i joins tube i, so a body moves each part
    /// with what it hangs on.</para>
    ///
    /// <para><b>The turning line.</b> A straight blend of two genomes crumples limbs (28% of the ladder's lines pass the
    /// bar). On the turning line every strand is its segments: a segment's length changes evenly and its direction turns
    /// the short way round, and everything else goes straight (95% pass). Both ends are reproduced exactly.</para>
    ///
    /// <para>One instance holds the scratch one decode needs, so a decode allocates nothing. Main thread only (one
    /// instance is shared by every shapeshifter of a library). Pure C#: the harness compiles this file as it ships.</para>
    /// </summary>
    public sealed class ShapeshifterGenome
    {
        readonly ShapeshifterLibrary _lib;
        readonly int _ns, _nc, _rings, _nv;
        // the B-spline's rows: for each ring, the first control point with weight and its four weights
        readonly int[] _basisFirst;
        readonly float[] _basis;
        readonly float[] _ctrl;          // strands x control points x 3
        readonly float[] _p, _t;         // rings x 3: a strand's centre line and its tangents
        readonly float[] _w, _a;         // rings: its half-width and roll
        readonly float[] _along = new float[3];
        readonly float[] _seg = new float[3];

        public int VertexCount => _nv;
        public ShapeshifterLibrary Library => _lib;

        public ShapeshifterGenome(ShapeshifterLibrary library)
        {
            _lib = library;
            _ns = library.Strands; _nc = library.ControlPoints; _rings = library.Rings; _nv = library.VertexCount;
            _ctrl = new float[_ns * _nc * 3];
            _p = new float[_rings * 3]; _t = new float[_rings * 3];
            _w = new float[_rings]; _a = new float[_rings];
            _basisFirst = new int[_rings];
            _basis = new float[_rings * 4];
            BuildBasis();
        }

        // Clamped cubic B-spline, uniform inner knots (Cox-de Boor), sampled at every ring. At most four control points
        // weigh on a ring, and they are consecutive.
        void BuildBasis()
        {
            const int k = 3;
            int nc = _nc, no = _rings;
            var kn = new double[nc + k + 1];
            int n = 0;
            for (int i = 0; i < k; i++) kn[n++] = 0;
            for (int i = 0; i <= nc - k; i++) kn[n++] = (double)i / (nc - k);
            for (int i = 0; i < k; i++) kn[n++] = 1;
            double N(int i, int p, double x)
            {
                if (p == 0) return kn[i] <= x && x < kn[i + 1] ? 1 : 0;
                double a = kn[i + p] > kn[i] ? (x - kn[i]) / (kn[i + p] - kn[i]) : 0;
                double b = kn[i + p + 1] > kn[i + 1] ? (kn[i + p + 1] - x) / (kn[i + p + 1] - kn[i + 1]) : 0;
                return a * N(i, p - 1, x) + b * N(i + 1, p - 1, x);
            }
            var row = new double[nc];
            for (int r = 0; r < no; r++)
            {
                double u = (double)r / (no - 1);
                if (r == no - 1) u -= 1e-9;
                int first = -1;
                for (int c = 0; c < nc; c++)
                {
                    row[c] = N(c, k, u);
                    if (first < 0 && row[c] != 0) first = c;
                }
                first = Math.Min(Math.Max(first, 0), nc - 4);
                _basisFirst[r] = first;
                for (int j = 0; j < 4; j++) _basis[r * 4 + j] = (float)row[first + j];
            }
        }

        /// <summary>
        /// The skin of <paramref name="genome"/> (starting at <paramref name="offset"/>) in root space: vertex =
        /// centre + scale * (unit vertex). Writes <see cref="VertexCount"/> x 3 positions, and the same of normals when
        /// <paramref name="normals"/> is given (a ribbon's face normal, a tube's outward one). <paramref name="strandWidth"/>
        /// narrows every strand (a ribbon's width, a tube's girth) about its own line: 1 is the genome's own body, and a
        /// Space body is thinned below it (Garrett, 2026-12-13, decision 4B). <paramref name="centres"/>, when given,
        /// takes every strand's centre line in the same space (strands x rings x 3): the ragdoll chain's nodes
        /// (<see cref="ShapeshifterRagdoll"/>).
        /// </summary>
        public void Decode(float[] genome, int offset, float cx, float cy, float cz, float scale, float[] positions, float[] normals = null,
                           float strandWidth = 1f, float[] centres = null)
        {
            BuildControl(genome, offset);
            var lib = _lib;
            int widthAt = offset + lib.OffWidth, rollAt = offset + lib.OffRoll;
            float invW = 1f / lib.WidthW, invR = 1f / lib.RollW;
            int vi = 0;
            for (int s = 0; s < _ns; s++)
            {
                int co = s * _nc * 3;
                for (int r = 0; r < _rings; r++)
                {
                    int first = _basisFirst[r];
                    float px = 0, py = 0, pz = 0, w = 0, a = 0;
                    for (int j = 0; j < 4; j++)
                    {
                        float b = _basis[r * 4 + j];
                        if (b == 0f) continue;
                        int c = first + j, o = co + c * 3;
                        px += b * _ctrl[o]; py += b * _ctrl[o + 1]; pz += b * _ctrl[o + 2];
                        w += b * MathF.Max(1e-4f, genome[widthAt + s * _nc + c] * invW);
                        a += b * genome[rollAt + s * _nc + c] * invR;
                    }
                    _p[r * 3] = px; _p[r * 3 + 1] = py; _p[r * 3 + 2] = pz;
                    _w[r] = w * strandWidth; _a[r] = a;
                    if (centres != null)
                    {
                        int ci = (s * _rings + r) * 3;
                        centres[ci] = cx + scale * px; centres[ci + 1] = cy + scale * py; centres[ci + 2] = cz + scale * pz;
                    }
                }
                for (int r = 0; r < _rings; r++)
                {
                    int i0 = Math.Max(0, r - 1) * 3, i1 = Math.Min(_rings - 1, r + 1) * 3;
                    float dx = _p[i1] - _p[i0], dy = _p[i1 + 1] - _p[i0 + 1], dz = _p[i1 + 2] - _p[i0 + 2];
                    float l = MathF.Sqrt(dx * dx + dy * dy + dz * dz);
                    if (l == 0f) l = 1e-9f;
                    _t[r * 3] = dx / l; _t[r * 3 + 1] = dy / l; _t[r * 3 + 2] = dz / l;
                }
                // a frame carried down the strand: n starts square to the first tangent and is kept square to each next one
                float rx = MathF.Abs(_t[1]) > 0.9f ? 1f : 0f, ry = 1f - rx;
                float nx = ry * _t[2], ny = -rx * _t[2], nz = rx * _t[1] - ry * _t[0];      // cross(ref, T0), ref.z = 0
                Normalize(ref nx, ref ny, ref nz);
                int k = lib.Sides[s];
                float step = 2f * MathF.PI / k;
                for (int r = 0; r < _rings; r++)
                {
                    float tx = _t[r * 3], ty = _t[r * 3 + 1], tz = _t[r * 3 + 2];
                    if (r > 0)
                    {
                        float dt = nx * tx + ny * ty + nz * tz;
                        nx -= dt * tx; ny -= dt * ty; nz -= dt * tz;
                        Normalize(ref nx, ref ny, ref nz);
                    }
                    float mx = ty * nz - tz * ny, my = tz * nx - tx * nz, mz = tx * ny - ty * nx;   // n2 = cross(T, n)
                    float wd = _w[r];
                    for (int c = 0; c < k; c++)
                    {
                        float ang = _a[r] + c * step, cs = MathF.Cos(ang), sn = MathF.Sin(ang);
                        float ox = cs * nx + sn * mx, oy = cs * ny + sn * my, oz = cs * nz + sn * mz;
                        positions[vi] = cx + scale * (_p[r * 3] + wd * ox);
                        positions[vi + 1] = cy + scale * (_p[r * 3 + 1] + wd * oy);
                        positions[vi + 2] = cz + scale * (_p[r * 3 + 2] + wd * oz);
                        if (normals != null)
                        {
                            if (k > 2) { normals[vi] = ox; normals[vi + 1] = oy; normals[vi + 2] = oz; }
                            else
                            {
                                // a ribbon is flat across (ox, oy, oz): its face looks along cross(T, across)
                                float fx = ty * oz - tz * oy, fy = tz * ox - tx * oz, fz = tx * oy - ty * ox;
                                if (c == 1) { fx = -fx; fy = -fy; fz = -fz; }      // the second edge's "across" is the first's, turned round
                                normals[vi] = fx; normals[vi + 1] = fy; normals[vi + 2] = fz;
                            }
                        }
                        vi += 3;
                    }
                }
            }
        }

        static void Normalize(ref float x, ref float y, ref float z)
        {
            float l = MathF.Sqrt(x * x + y * y + z * z);
            if (l == 0f) l = 1e-9f;
            x /= l; y /= l; z /= l;
        }

        // Every strand's control points from the genome: the trunk as written, each tube from its join on the trunk, each
        // ribbon from its join on its tube.
        void BuildControl(float[] g, int offset)
        {
            var lib = _lib;
            int trunk = lib.Trunk;
            Array.Copy(g, offset + lib.OffTrunk, _ctrl, trunk * _nc * 3, _nc * 3);
            for (int pass = 0; pass < 2; pass++)
            {
                for (int s = 0; s < _ns; s++)
                {
                    int parent = lib.Parent[s];
                    if (parent < 0 || (parent == trunk) != (pass == 0)) continue;
                    Along(parent, g[offset + lib.OffU + s] / lib.UW);
                    int o = s * _nc * 3, off = offset + lib.OffOffsets + s * (_nc - 1) * 3;
                    _ctrl[o] = _along[0]; _ctrl[o + 1] = _along[1]; _ctrl[o + 2] = _along[2];
                    for (int c = 1; c < _nc; c++)
                        for (int d = 0; d < 3; d++)
                            _ctrl[o + c * 3 + d] = _along[d] + g[off + (c - 1) * 3 + d];
                }
            }
        }

        // The point a share u along a strand's centre line (between its rings, straight).
        void Along(int strand, float u)
        {
            float x = MathF.Max(0f, MathF.Min(1f, u)) * (_rings - 1);
            int i0 = Math.Min(_rings - 2, (int)MathF.Floor(x));
            float f = x - i0;
            int co = strand * _nc * 3;
            for (int d = 0; d < 3; d++)
            {
                float a = 0, b = 0;
                for (int j = 0; j < 4; j++)
                {
                    a += _basis[i0 * 4 + j] * _ctrl[co + (_basisFirst[i0] + j) * 3 + d];
                    b += _basis[(i0 + 1) * 4 + j] * _ctrl[co + (_basisFirst[i0 + 1] + j) * 3 + d];
                }
                _along[d] = a * (1f - f) + b * f;
            }
        }

        /// <summary>
        /// The genome a share <paramref name="t"/> along the turning line from a to b, written to
        /// <paramref name="result"/> (from index 0). t = 0 is a and t = 1 is b, exactly.
        /// </summary>
        public void Shift(float[] a, int oa, float[] b, int ob, float t, float[] result)
        {
            var lib = _lib;
            int dim = lib.Dim, ou = lib.OffU, oo = lib.OffOffsets, ow = lib.OffWidth;
            // the ends are the forms bit for bit: rebuilt from turned segments they differ by rounding, and a straight thin
            // strand (the Luna moth's antenna) frames that rounding into a visible step when the change starts (bar B4)
            if (t <= 0f) { Array.Copy(a, oa, result, 0, dim); return; }
            if (t >= 1f) { Array.Copy(b, ob, result, 0, dim); return; }
            float s = 1f - t;
            for (int i = ou; i < oo; i++) result[i] = s * a[oa + i] + t * b[ob + i];
            for (int i = ow; i < dim; i++) result[i] = s * a[oa + i] + t * b[ob + i];
            for (int d = 0; d < 3; d++) result[d] = s * a[oa + d] + t * b[ob + d];
            for (int c = 1; c < _nc; c++)
            {
                int o = c * 3;
                TurnSegment(a[oa + o] - a[oa + o - 3], a[oa + o + 1] - a[oa + o - 2], a[oa + o + 2] - a[oa + o - 1],
                            b[ob + o] - b[ob + o - 3], b[ob + o + 1] - b[ob + o - 2], b[ob + o + 2] - b[ob + o - 1], t);
                result[o] = result[o - 3] + _seg[0]; result[o + 1] = result[o - 2] + _seg[1]; result[o + 2] = result[o - 1] + _seg[2];
            }
            for (int st = 0; st < _ns; st++)
            {
                int baseAt = oo + st * (_nc - 1) * 3;
                for (int c = 0; c < _nc - 1; c++)
                {
                    int o = baseAt + c * 3;
                    if (c == 0)
                        TurnSegment(a[oa + o], a[oa + o + 1], a[oa + o + 2], b[ob + o], b[ob + o + 1], b[ob + o + 2], t);
                    else
                        TurnSegment(a[oa + o] - a[oa + o - 3], a[oa + o + 1] - a[oa + o - 2], a[oa + o + 2] - a[oa + o - 1],
                                    b[ob + o] - b[ob + o - 3], b[ob + o + 1] - b[ob + o - 2], b[ob + o + 2] - b[ob + o - 1], t);
                    result[o] = (c > 0 ? result[o - 3] : 0f) + _seg[0];
                    result[o + 1] = (c > 0 ? result[o - 2] : 0f) + _seg[1];
                    result[o + 2] = (c > 0 ? result[o - 1] : 0f) + _seg[2];
                }
            }
        }

        /// <summary>
        /// The genome at <paramref name="a"/> folded into a needle along its own forward axis (local z), written to
        /// <paramref name="result"/> (from index 0): every trunk and limb segment keeps its length and turns
        /// <paramref name="fold"/> of the way toward +z or -z, whichever it already leans to (the lab's evalcore.js "GF").
        /// Widths, rolls and lengths are kept. A swarm member is drawn along the turning line toward it (2026-12-26).
        /// </summary>
        public void Fold(float[] a, int oa, float fold, float[] result)
        {
            var lib = _lib;
            int dim = lib.Dim, oo = lib.OffOffsets;
            Array.Copy(a, oa, result, 0, dim);
            float gf = fold;
            double px = a[oa], py = a[oa + 1], pz = a[oa + 2], bx = px, by = py, bz = pz;
            for (int c = 1; c < _nc; c++)
            {
                int o = c * 3;
                double vx = a[oa + o] - px, vy = a[oa + o + 1] - py, vz = a[oa + o + 2] - pz, l = Math.Sqrt(vx * vx + vy * vy + vz * vz);
                px = a[oa + o]; py = a[oa + o + 1]; pz = a[oa + o + 2];
                double sz = vz < 0 ? -1 : 1;
                double ux = (l != 0 ? vx / l : 0) * (1 - gf), uy = (l != 0 ? vy / l : 0) * (1 - gf), uz = (l != 0 ? vz / l : sz) * (1 - gf) + sz * gf;
                double ul = Math.Sqrt(ux * ux + uy * uy + uz * uz);
                if (ul == 0) ul = 1;
                bx += ux / ul * l; by += uy / ul * l; bz += uz / ul * l;
                result[o] = (float)bx; result[o + 1] = (float)by; result[o + 2] = (float)bz;
            }
            for (int st = 0; st < _ns; st++)
            {
                int baseAt = oo + st * (_nc - 1) * 3;
                double qx = 0, qy = 0, qz = 0, nx = 0, ny = 0, nz = 0;
                for (int c = 0; c < _nc - 1; c++)
                {
                    int o = baseAt + c * 3;
                    double vx = a[oa + o] - qx, vy = a[oa + o + 1] - qy, vz = a[oa + o + 2] - qz, l = Math.Sqrt(vx * vx + vy * vy + vz * vz);
                    qx = a[oa + o]; qy = a[oa + o + 1]; qz = a[oa + o + 2];
                    double dz = vz < 0 ? -1 : 1;
                    double ux = l != 0 ? vx / l : 0, uy = l != 0 ? vy / l : 0, uz = l != 0 ? vz / l : dz;
                    ux += (0 - ux) * gf; uy += (0 - uy) * gf; uz += (dz - uz) * gf;
                    double ul = Math.Sqrt(ux * ux + uy * uy + uz * uz);
                    if (ul == 0) ul = 1;
                    nx += ux / ul * l; ny += uy / ul * l; nz += uz / ul * l;
                    result[o] = (float)nx; result[o + 1] = (float)ny; result[o + 2] = (float)nz;
                }
            }
        }

        // One segment a share t from (ax, ay, az) to (bx, by, bz): its length goes evenly, its direction turns the short
        // way round; opposite directions make a half turn about a fixed side.
        void TurnSegment(float ax, float ay, float az, float bx, float by, float bz, float t)
        {
            float l0 = MathF.Sqrt(ax * ax + ay * ay + az * az), l1 = MathF.Sqrt(bx * bx + by * by + bz * bz);
            float px, py, pz, qx, qy, qz;
            if (l0 > 1e-9f) { px = ax / l0; py = ay / l0; pz = az / l0; }
            else if (l1 > 1e-9f) { px = bx / l1; py = by / l1; pz = bz / l1; }
            else { px = 0f; py = 0f; pz = 1f; }
            if (l1 > 1e-9f) { qx = bx / l1; qy = by / l1; qz = bz / l1; }
            else { qx = px; qy = py; qz = pz; }
            float c = MathF.Max(-1f, MathF.Min(1f, px * qx + py * qy + pz * qz));
            float th = MathF.Acos(c), len = (1f - t) * l0 + t * l1;
            float x, y, z;
            if (th < 1e-4f) { x = px; y = py; z = pz; }
            else if (th > MathF.PI - 1e-3f)
            {
                float rx = MathF.Abs(py) > 0.9f ? 1f : 0f, ry = 1f - rx;
                float ux = -pz * ry, uy = pz * rx, uz = px * ry - py * rx;                 // cross(p, ref), ref.z = 0
                float ul = MathF.Max(MathF.Sqrt(ux * ux + uy * uy + uz * uz), 1e-12f);
                ux /= ul; uy /= ul; uz /= ul;
                float co = MathF.Cos(t * MathF.PI), si = MathF.Sin(t * MathF.PI);
                x = px * co + (uy * pz - uz * py) * si;
                y = py * co + (uz * px - ux * pz) * si;
                z = pz * co + (ux * py - uy * px) * si;
            }
            else
            {
                float sn = MathF.Max(MathF.Sin(th), 1e-9f), w0 = MathF.Sin((1f - t) * th) / sn, w1 = MathF.Sin(t * th) / sn;
                x = w0 * px + w1 * qx; y = w0 * py + w1 * qy; z = w0 * pz + w1 * qz;
            }
            _seg[0] = x * len; _seg[1] = y * len; _seg[2] = z * len;
        }

        /// <summary>
        /// The skin's triangles: every quad between two rings of a strand, each triangle listed BOTH ways (a ribbon has
        /// one face, and the spindle material culls back faces: the grown creatures' meshes do the same).
        /// </summary>
        public int[] BuildTriangles()
        {
            var lib = _lib;
            int quads = 0;
            for (int s = 0; s < _ns; s++) quads += (_rings - 1) * (lib.Sides[s] > 2 ? lib.Sides[s] : 1);
            var tris = new int[quads * 12];
            int n = 0;
            for (int s = 0; s < _ns; s++)
            {
                int k = lib.Sides[s], at = lib.VertexBase[s];
                for (int j = 0; j + 1 < _rings; j++)
                {
                    for (int c = 0; c < (k > 2 ? k : 1); c++)
                    {
                        int a0 = at + j * k + c, a1 = at + j * k + (c + 1) % k, b0 = at + (j + 1) * k + c, b1 = at + (j + 1) * k + (c + 1) % k;
                        tris[n++] = a0; tris[n++] = a1; tris[n++] = b1; tris[n++] = a0; tris[n++] = b1; tris[n++] = b0;
                        tris[n++] = a0; tris[n++] = b1; tris[n++] = a1; tris[n++] = a0; tris[n++] = b0; tris[n++] = b1;
                    }
                }
            }
            return tris;
        }

        /// <summary>Where SpindleGraph's lace lands: u along the strand, v round it. <see cref="VertexCount"/> x 2.</summary>
        public float[] BuildUvs()
        {
            var lib = _lib;
            var uv = new float[_nv * 2];
            int n = 0;
            for (int s = 0; s < _ns; s++)
            {
                int k = lib.Sides[s];
                for (int r = 0; r < _rings; r++)
                    for (int c = 0; c < k; c++)
                    {
                        uv[n++] = (float)r / (_rings - 1);
                        uv[n++] = (float)c / k;
                    }
            }
            return uv;
        }

        /// <summary>
        /// The least seconds a change from one whole state to another may take: no vertex crosses more than 6% of the
        /// body's length in a thirtieth of a second (the lab's pace rule, its samples). Costs nine decodes, so the
        /// library carries this number for every line it lists and this is only for a line it does not (a colony member
        /// taking another's place). <paramref name="scratchA"/> and <paramref name="scratchB"/> hold a skin each,
        /// <paramref name="scratchGenome"/> a genome.
        /// </summary>
        public float PaceSeconds(float[] a, int oa, float[] b, int ob, float[] ca, float[] cb, float sa, float sb,
                                 float[] scratchA, float[] scratchB, float[] scratchGenome)
        {
            const int steps = 8;
            const float stride = 0.06f;
            float peak = 0f, prevScale = sa;
            float[] prev = scratchA, cur = scratchB;
            for (int k = 0; k <= steps; k++)
            {
                float t = (float)k / steps, s = MathF.Exp((1f - t) * MathF.Log(sa) + t * MathF.Log(sb));
                Shift(a, oa, b, ob, t, scratchGenome);
                Decode(scratchGenome, 0, (1f - t) * ca[0] + t * cb[0], (1f - t) * ca[1] + t * cb[1], (1f - t) * ca[2] + t * cb[2], s, cur);
                if (k > 0)
                {
                    float far = 0f;
                    for (int i = 0; i < _nv * 3; i += 3)
                    {
                        float dx = cur[i] - prev[i], dy = cur[i + 1] - prev[i + 1], dz = cur[i + 2] - prev[i + 2], q = dx * dx + dy * dy + dz * dz;
                        if (q > far) far = q;
                    }
                    peak = MathF.Max(peak, MathF.Sqrt(far) * steps / MathF.Min(s, prevScale));
                }
                prevScale = s;
                (prev, cur) = (cur, prev);
            }
            return peak * 1.5f / (30f * stride);
        }
    }
}
