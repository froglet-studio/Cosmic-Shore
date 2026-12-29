using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How a shapeshifter's skin answers its own turning: the RAGDOLL CHAIN (Garrett, 2026-12-17: "the ragdoll chain is
    /// perfect for the shapeshifters"). Every ring of every strand is a node at its rest distance from the node before it;
    /// each step a node points between where it was dragged (follow-through) and its rest direction under the body's
    /// rotation (stiffness). Anchored at the heart: the trunk's first ring rides the body, each tube hangs from its join
    /// on the trunk and each ribbon from its join on its tube. Carried by the swim, towed only by the turn.
    ///
    /// <para>Line for line the "ragdoll" turn of the vertex-turns lab page (<c>turns.js: class Ragdoll</c>, stiffness 0.5;
    /// /mnt/project-files/vertex-turns/page), which the bench <c>sim.py: drag_chain</c> scores. One change for the game:
    /// the lab stepped at a fixed 30 Hz, so here the stiffness is taken per second
    /// (<c>1 - (1 - stiffness)^(dt * 30)</c>) and the chain is the same at any frame rate.</para>
    ///
    /// <para>Space: the skin's own (the mesh's local units). The caller hands the body's place divided by its uniform
    /// scale, and its rotation, so the chain lives in "skin units" and the result is the mesh's local vertices.</para>
    ///
    /// <para>Pure C# (no Unity type): the shapeshifter harness compiles it as it ships and holds it to the lab's page.</para>
    /// </summary>
    public sealed class ShapeshifterRagdoll
    {
        /// <summary>The page's stiffness (0 = a rope, 1 = rigid).</summary>
        public const float LabStiffness = 0.5f;

        /// <summary>The rate the lab's chain stepped at.</summary>
        public const float LabHz = 30f;

        readonly int _ns, _rings, _nv, _trunk;
        readonly int[] _parent, _order, _strandOf, _ringOf;
        readonly float[] _u;           // each strand's join on its parent, a share of its length
        readonly float[] _p;           // rest centre lines (strands x rings x 3)
        readonly float[] _seg;         // rest segment lengths (strands x (rings - 1))
        readonly float[] _trest;       // rest tangents (strands x rings x 3)
        readonly float[] _cross;       // each vertex's offset from its ring's centre at rest
        readonly double[] _nw, _next;  // the nodes now (world, skin units) and the scratch of the next step
        readonly double[] _lastX = new double[3];
        readonly float[] _q;           // each ring's turn in the body's space (strands x rings x 9)
        readonly float[] _node;        // each ring's node in the body's space
        bool _primed;

        public float Stiffness = LabStiffness;

        /// <summary>The largest distance a vertex was moved from its rest place by the last <see cref="Step"/>, in skin
        /// units.</summary>
        public float LastPeak { get; private set; }

        public ShapeshifterRagdoll(ShapeshifterLibrary lib)
        {
            _ns = lib.Strands; _rings = lib.Rings; _nv = lib.VertexCount; _trunk = lib.Trunk;
            _parent = lib.Parent;
            _u = new float[_ns];
            _p = new float[_ns * _rings * 3];
            _seg = new float[_ns * (_rings - 1)];
            _trest = new float[_ns * _rings * 3];
            _cross = new float[_nv * 3];
            _nw = new double[_ns * _rings * 3];
            _next = new double[_ns * _rings * 3];
            _q = new float[_ns * _rings * 9];
            _node = new float[_ns * _rings * 3];
            _strandOf = new int[_nv];
            _ringOf = new int[_nv];
            for (int s = 0, v = 0; s < _ns; s++)
                for (int r = 0; r < _rings; r++)
                    for (int c = 0; c < lib.Sides[s]; c++, v++) { _strandOf[v] = s; _ringOf[v] = r; }
            // the trunk, the tubes that join it, then the ribbons that join the tubes
            var order = new int[_ns];
            int k = 0;
            order[k++] = _trunk;
            for (int s = 0; s < _ns; s++) if (s != _trunk && _parent[s] == _trunk) order[k++] = s;
            for (int s = 0; s < _ns; s++) if (s != _trunk && _parent[s] != _trunk) order[k++] = s;
            _order = order;
        }

        /// <summary>
        /// The rest skin the chain bends: its vertices and centre lines (from <see cref="ShapeshifterGenome.Decode"/>,
        /// same space), and the genome it came from (for each strand's join). Call when the body comes to rest at a
        /// form; the chain starts straight at the next <see cref="Step"/>.
        /// </summary>
        public void SetRest(float[] vertices, float[] centres, float[] genome, int offset, ShapeshifterLibrary lib)
        {
            Array.Copy(centres, _p, _p.Length);
            for (int s = 0; s < _ns; s++)
                _u[s] = float.IsNaN(genome[offset + lib.OffU + s]) ? 0.5f : genome[offset + lib.OffU + s] / lib.UW;
            for (int s = 0; s < _ns; s++)
            {
                for (int r = 0; r + 1 < _rings; r++)
                {
                    int a = (s * _rings + r) * 3, b = a + 3;
                    _seg[s * (_rings - 1) + r] = MathF.Sqrt(Sq(_p[b] - _p[a], _p[b + 1] - _p[a + 1], _p[b + 2] - _p[a + 2]));
                }
                for (int r = 0; r < _rings; r++)
                {
                    int a = (s * _rings + Math.Max(0, r - 1)) * 3, b = (s * _rings + Math.Min(_rings - 1, r + 1)) * 3;
                    float dx = _p[b] - _p[a], dy = _p[b + 1] - _p[a + 1], dz = _p[b + 2] - _p[a + 2];
                    float l = MathF.Sqrt(Sq(dx, dy, dz));
                    if (l < 1e-12f) l = 1f;
                    int o = (s * _rings + r) * 3;
                    _trest[o] = dx / l; _trest[o + 1] = dy / l; _trest[o + 2] = dz / l;
                }
            }
            for (int v = 0; v < _nv; v++)
            {
                int c = (_strandOf[v] * _rings + _ringOf[v]) * 3;
                _cross[v * 3] = vertices[v * 3] - _p[c];
                _cross[v * 3 + 1] = vertices[v * 3 + 1] - _p[c + 1];
                _cross[v * 3 + 2] = vertices[v * 3 + 2] - _p[c + 2];
            }
            _primed = false;
        }

        /// <summary>Start straight on the next step (a body that jumped, was placed, or changed form).</summary>
        public void Straighten() => _primed = false;

        /// <summary>
        /// One step of the chain. <paramref name="x"/> is the body's place in skin units (its world position over its
        /// uniform scale), <paramref name="rot"/> its rotation (row-major 3 x 3, world from body). Writes the skin's
        /// vertices in the body's own space to <paramref name="local"/> (VertexCount x 3).
        /// </summary>
        public void Step(float dt, float[] x, float[] rot, float[] local)
        {
            float st = Stiffness >= 1f ? 1f : 1f - MathF.Pow(1f - Stiffness, Math.Max(0f, dt) * LabHz);
            if (!_primed)
            {
                for (int i = 0; i < _ns * _rings; i++)
                {
                    int o = i * 3;
                    Mul(rot, _p[o], _p[o + 1], _p[o + 2], out double wx, out double wy, out double wz);
                    _nw[o] = x[0] + wx; _nw[o + 1] = x[1] + wy; _nw[o + 2] = x[2] + wz;
                }
                _lastX[0] = x[0]; _lastX[1] = x[1]; _lastX[2] = x[2];
                _primed = true;
            }
            // carried by the swim
            double mx = x[0] - _lastX[0], my = x[1] - _lastX[1], mz = x[2] - _lastX[2];
            for (int i = 0; i < _nw.Length; i += 3) { _nw[i] += mx; _nw[i + 1] += my; _nw[i + 2] += mz; }
            _lastX[0] = x[0]; _lastX[1] = x[1]; _lastX[2] = x[2];
            Array.Copy(_nw, _next, _nw.Length);
            var nw = _next;

            foreach (int s in _order)
            {
                int s0 = s * _rings * 3;
                if (s == _trunk)
                {
                    Mul(rot, _p[s0], _p[s0 + 1], _p[s0 + 2], out double wx, out double wy, out double wz);
                    nw[s0] = x[0] + wx; nw[s0 + 1] = x[1] + wy; nw[s0 + 2] = x[2] + wz;
                }
                else
                {
                    float xx = Math.Clamp(_u[s], 0f, 1f) * (_rings - 1);
                    int i0 = Math.Min((int)MathF.Floor(xx), _rings - 2);
                    float fr = xx - i0;
                    int a = (_parent[s] * _rings + i0) * 3, b = a + 3;
                    nw[s0] = nw[a] * (1 - fr) + nw[b] * fr;
                    nw[s0 + 1] = nw[a + 1] * (1 - fr) + nw[b + 1] * fr;
                    nw[s0 + 2] = nw[a + 2] * (1 - fr) + nw[b + 2] * fr;
                }
                for (int j = 1; j < _rings; j++)
                {
                    int cj = s0 + j * 3, cp = cj - 3;
                    float prx = _p[cj] - _p[cp], pry = _p[cj + 1] - _p[cp + 1], prz = _p[cj + 2] - _p[cp + 2];
                    float L = _seg[s * (_rings - 1) + j - 1];
                    Mul(rot, prx, pry, prz, out double drx, out double dry, out double drz);
                    if (L < 1e-9f) { nw[cj] = nw[cp] + drx; nw[cj + 1] = nw[cp + 1] + dry; nw[cj + 2] = nw[cp + 2] + drz; continue; }
                    // where it was, carried along itself and towed sideways by the node before it
                    double tx = _nw[cj] - _nw[cp], ty = _nw[cj + 1] - _nw[cp + 1], tz = _nw[cj + 2] - _nw[cp + 2];
                    double tl = Math.Sqrt(tx * tx + ty * ty + tz * tz);
                    if (tl < 1e-12) tl = 1e-12;
                    tx /= tl; ty /= tl; tz /= tl;
                    double dlx = nw[cp] - _nw[cp], dly = nw[cp + 1] - _nw[cp + 1], dlz = nw[cp + 2] - _nw[cp + 2];
                    double d0 = dlx * tx + dly * ty + dlz * tz;
                    double ddx = _nw[cj] + d0 * tx - nw[cp], ddy = _nw[cj + 1] + d0 * ty - nw[cp + 1], ddz = _nw[cj + 2] + d0 * tz - nw[cp + 2];
                    double nd = Math.Sqrt(ddx * ddx + ddy * ddy + ddz * ddz);
                    if (nd > 1e-12) { ddx /= nd; ddy /= nd; ddz /= nd; }
                    else { ddx = drx / L; ddy = dry / L; ddz = drz / L; }
                    double vx = ddx * (1 - st) + drx / L * st, vy = ddy * (1 - st) + dry / L * st, vz = ddz * (1 - st) + drz / L * st;
                    double vl = Math.Sqrt(vx * vx + vy * vy + vz * vz) + 1e-12;
                    nw[cj] = nw[cp] + vx / vl * L; nw[cj + 1] = nw[cp + 1] + vy / vl * L; nw[cj + 2] = nw[cp + 2] + vz / vl * L;
                }
            }
            Array.Copy(nw, _nw, nw.Length);

            // every ring: the turn that takes its rest tangent (under the body's rotation) onto the way the strand now
            // runs, read back into the body's own space (Q = R^T * turn * R) and its node's place there
            for (int s = 0; s < _ns; s++)
            {
                for (int j = 0; j < _rings; j++)
                {
                    int a = (s * _rings + Math.Max(0, j - 1)) * 3, b = (s * _rings + Math.Min(_rings - 1, j + 1)) * 3, c = (s * _rings + j) * 3;
                    double tcx = _nw[b] - _nw[a], tcy = _nw[b + 1] - _nw[a + 1], tcz = _nw[b + 2] - _nw[a + 2];
                    double tcl = Math.Sqrt(tcx * tcx + tcy * tcy + tcz * tcz) + 1e-12;
                    // the current tangent in body space: R^T tc (the rest tangent is already there)
                    double ux = (rot[0] * tcx + rot[3] * tcy + rot[6] * tcz) / tcl;
                    double uy = (rot[1] * tcx + rot[4] * tcy + rot[7] * tcz) / tcl;
                    double uz = (rot[2] * tcx + rot[5] * tcy + rot[8] * tcz) / tcl;
                    TurnBetween(_trest[c], _trest[c + 1], _trest[c + 2], ux, uy, uz, _q, c * 3);
                    double wx = _nw[c] - x[0], wy = _nw[c + 1] - x[1], wz = _nw[c + 2] - x[2];
                    _node[c] = (float)(rot[0] * wx + rot[3] * wy + rot[6] * wz);
                    _node[c + 1] = (float)(rot[1] * wx + rot[4] * wy + rot[7] * wz);
                    _node[c + 2] = (float)(rot[2] * wx + rot[5] * wy + rot[8] * wz);
                }
            }
            float peak = 0f;
            for (int v = 0; v < _nv; v++)
            {
                int c = (_strandOf[v] * _rings + _ringOf[v]) * 3, m = c * 3;
                float cx = _cross[v * 3], cy = _cross[v * 3 + 1], cz = _cross[v * 3 + 2];
                float lx = _node[c] + _q[m] * cx + _q[m + 1] * cy + _q[m + 2] * cz;
                float ly = _node[c + 1] + _q[m + 3] * cx + _q[m + 4] * cy + _q[m + 5] * cz;
                float lz = _node[c + 2] + _q[m + 6] * cx + _q[m + 7] * cy + _q[m + 8] * cz;
                local[v * 3] = lx; local[v * 3 + 1] = ly; local[v * 3 + 2] = lz;
                float d = Sq(lx - (_p[c] + cx), ly - (_p[c + 1] + cy), lz - (_p[c + 2] + cz));
                if (d > peak) peak = d;
            }
            LastPeak = MathF.Sqrt(peak);
        }

        static float Sq(float x, float y, float z) => x * x + y * y + z * z;

        static void Mul(float[] r, double x, double y, double z, out double ox, out double oy, out double oz)
        {
            ox = r[0] * x + r[1] * y + r[2] * z;
            oy = r[3] * x + r[4] * y + r[5] * z;
            oz = r[6] * x + r[7] * y + r[8] * z;
        }

        // the rotation that takes unit a onto unit b (Rodrigues; the page's rotBetween as a matrix), row-major into q at o
        static void TurnBetween(double ax, double ay, double az, double bx, double by, double bz, float[] q, int o)
        {
            double kx = ay * bz - az * by, ky = az * bx - ax * bz, kz = ax * by - ay * bx;
            double c = ax * bx + ay * by + az * bz, s = Math.Sqrt(kx * kx + ky * ky + kz * kz);
            if (s < 1e-9)
            {
                q[o] = 1; q[o + 1] = 0; q[o + 2] = 0; q[o + 3] = 0; q[o + 4] = 1; q[o + 5] = 0; q[o + 6] = 0; q[o + 7] = 0; q[o + 8] = 1;
                return;
            }
            double l = Math.Sqrt(s * s + c * c);
            double ct = c / l, st = s / l, vt = 1 - ct;
            kx /= s; ky /= s; kz /= s;
            q[o] = (float)(ct + kx * kx * vt); q[o + 1] = (float)(kx * ky * vt - kz * st); q[o + 2] = (float)(kx * kz * vt + ky * st);
            q[o + 3] = (float)(ky * kx * vt + kz * st); q[o + 4] = (float)(ct + ky * ky * vt); q[o + 5] = (float)(ky * kz * vt - kx * st);
            q[o + 6] = (float)(kz * kx * vt - ky * st); q[o + 7] = (float)(kz * ky * vt + kx * st); q[o + 8] = (float)(ct + kz * kz * vt);
        }
    }
}
