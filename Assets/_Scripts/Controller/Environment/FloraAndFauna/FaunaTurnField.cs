using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The LEARNED TURN FIELD (Garrett, 2026-12-17: "the learned field balanced is perfect for the fauna"): how a
    /// creature's body answers its own turning, learned from the game's own creatures instead of written by hand. The
    /// head leads, everything behind it follows through the turn and springs back, and the two sides of the body do
    /// different, mirrored things.
    ///
    /// <para>The field is <c>offset(p, z) = A(z) phi(p)</c>, in the body's own frame and in body lengths L:</para>
    /// <list type="bullet">
    /// <item><b>phi(p)</b>, a few numbers a vertex (<see cref="Field.M"/>, 8), from a small network of where the
    /// vertex sits: its place over L, how far it is from the heart along the body, how far along its own limb, and
    /// whether its limb is a ribbon or a tube. It never changes, so it is baked into the mesh
    /// (<c>fauna_kit/unity_port.py</c>).</item>
    /// <item><b>A(z)</b>, 6 x M numbers a creature a frame, from a bias-free network of the turn history <c>z</c>
    /// (48 numbers: where the body was 0.15 to 1.4 body lengths back along its path and how it was turned there, in
    /// today's body frame, and how it has turned over the last 0.1 to 0.8 s). Swimming straight, z and A are zero
    /// and the body is its rest pose.</item>
    /// <item>The offset is a rotation of the vertex by <c>w = A[0..3] phi</c> (Rodrigues) plus a nudge
    /// <c>d = A[3..6] phi</c>.</item>
    /// </list>
    ///
    /// <para>Line for line the bench's <c>feats.py</c> (zfeat) and <c>evaluate.py</c> (field_run), and the page's
    /// <c>turn_slot.js</c> (/mnt/project-files/vertex-turns/). Two fields ship (<c>FaunaTurnFields.bytes</c>, from
    /// <c>fauna_kit/turn_field/export_fields.py</c>): "balanced", the one Garrett picked, and "smooth", retrained with
    /// a ten times heavier jerk penalty on jostled turns (less jitter, stiffer). A low-pass of the turn history
    /// (<see cref="History.Smoothing"/>) takes out the rest of the jitter at a cost in follow-through.</para>
    ///
    /// <para>Each network has a SINGLE-MATRIX twin in the bank (version 2, <c>fit_matrix.py</c>): the same basis, and
    /// A = clip(z) Wz in place of the network (a field with <see cref="Field.Hz"/> 0). It explains ~99.5% of the
    /// network's output; <see cref="FaunaTurnTrial"/> picks it for side-by-side comparison in the game.</para>
    ///
    /// <para>Pure C# (no Unity type), so the shapeshifter harness holds it to the bench (bar B24).</para>
    /// </summary>
    public static class FaunaTurnField
    {
        /// <summary>The bank's fields, in its order (export_fields.py; a grown mesh's basis is baked for one of them).</summary>
        public enum Choice { Balanced = 0, Smooth = 1 }

        /// <summary>The bench's sample time: the history is kept at 30 samples a second.</summary>
        public const float Dt = 1f / 30f;
        public static readonly float[] Arcs = { 0.15f, 0.3f, 0.5f, 0.75f, 1.0f, 1.4f };
        public static readonly int[] Lags = { 3, 6, 12, 24 };
        public const int ZDim = 6 * 6 + 3 * 4;

        // ---------------------------------------------------------------- the networks
        public sealed class Field
        {
            public string Name;
            public int M, Hid, Hz, In;
            public bool Rotation;
            public float[] P1, B1, P2, B2, P3, B3, Z1, Z2, ZMax;
            readonly float[] _h1, _h2, _hz;

            public Field(int m, int hid, int hz, int nin)
            {
                M = m; Hid = hid; Hz = hz; In = nin;
                _h1 = new float[hid]; _h2 = new float[hid]; _hz = new float[hz];
            }

            /// <summary>phi of one vertex from its six features (place / L, arc from the heart / L, arc along its
            /// limb / L, 1 for a ribbon and 0 for a tube) into <paramref name="phi"/>[at..at+M].</summary>
            public void Phi(float[] feat, float[] phi, int at = 0)
            {
                Dense(feat, In, P1, B1, _h1, Hid, true);
                Dense(_h1, Hid, P2, B2, _h2, Hid, true);
                Dense(_h2, Hid, P3, B3, phi, M, false, at);
            }

            /// <summary>True for a single-matrix twin: A = clip(z) Z2, no hidden layer.</summary>
            public bool IsMatrix => Hz == 0;

            /// <summary>A (6 x M, row-major: row r holds component r's weights on phi) from the turn history z, which
            /// is clamped first to the range the field was trained on.</summary>
            public void Weights(float[] z, float[] a)
            {
                for (int i = 0; i < ZDim; i++) z[i] = Math.Max(-ZMax[i], Math.Min(ZMax[i], z[i]));
                if (IsMatrix) { Dense(z, ZDim, Z2, null, a, 6 * M, false); return; }
                Dense(z, ZDim, Z1, null, _hz, Hz, true);
                Dense(_hz, Hz, Z2, null, a, 6 * M, false);
            }

            static void Dense(float[] x, int nin, float[] w, float[] b, float[] o, int nout, bool tanh, int at = 0)
            {
                for (int j = 0; j < nout; j++)
                {
                    float s = b != null ? b[j] : 0f;
                    for (int i = 0; i < nin; i++) s += x[i] * w[i * nout + j];
                    o[at + j] = tanh ? MathF.Tanh(s) : s;
                }
            }

            /// <summary>The offset of a vertex at body place p (over L) with basis phi[at..at+M], in body lengths.</summary>
            public void Offset(float[] a, float[] phi, int at, float px, float py, float pz, out float ox, out float oy, out float oz)
            {
                int m = M;
                if (!Rotation)
                {
                    float s0 = 0, s1 = 0, s2 = 0;
                    for (int k = 0; k < m; k++) { float f = phi[at + k]; s0 += a[k] * f; s1 += a[m + k] * f; s2 += a[2 * m + k] * f; }
                    ox = s0; oy = s1; oz = s2;
                    return;
                }
                float w0 = 0, w1 = 0, w2 = 0, d0 = 0, d1 = 0, d2 = 0;
                for (int k = 0; k < m; k++)
                {
                    float f = phi[at + k];
                    w0 += a[k] * f; w1 += a[m + k] * f; w2 += a[2 * m + k] * f;
                    d0 += a[3 * m + k] * f; d1 += a[4 * m + k] * f; d2 += a[5 * m + k] * f;
                }
                float th = MathF.Sqrt(w0 * w0 + w1 * w1 + w2 * w2 + 1e-12f), k0 = w0 / th, k1 = w1 / th, k2 = w2 / th;
                float co = MathF.Cos(th), si = MathF.Sin(th), kd = (k0 * px + k1 * py + k2 * pz) * (1f - co);
                ox = px * co + (k1 * pz - k2 * py) * si + k0 * kd - px + d0;
                oy = py * co + (k2 * px - k0 * pz) * si + k1 * kd - py + d1;
                oz = pz * co + (k0 * py - k1 * px) * si + k2 * kd - pz + d2;
            }
        }

        // ---------------------------------------------------------------- the bank
        public const int Magic = 0x44465446;     // "FTFD"
        public const int Version = 2;     // 2 adds the single-matrix twins (hz 0); 1 still reads

        /// <summary>Every field in a bank written by export_fields.py (little-endian, not compressed).</summary>
        public static Field[] Parse(byte[] bytes)
        {
            using var r = new System.IO.BinaryReader(new System.IO.MemoryStream(bytes), System.Text.Encoding.UTF8);
            if (r.ReadInt32() != Magic) throw new FormatException("not a fauna turn field bank");
            int v = r.ReadInt32();
            if (v < 1 || v > Version) throw new FormatException($"turn field bank version {v}, this reader knows 1..{Version}");
            var fields = new Field[r.ReadInt32()];
            for (int f = 0; f < fields.Length; f++)
            {
                string name = System.Text.Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));
                int m = r.ReadInt32(), rot = r.ReadInt32(), nin = r.ReadInt32(), hid = r.ReadInt32(), hz = r.ReadInt32(), zd = r.ReadInt32();
                if (zd != ZDim) throw new FormatException($"turn field {name}: a history of {zd}, this reader makes {ZDim}");
                float[] A(int n) { var a = new float[n]; for (int i = 0; i < n; i++) a[i] = r.ReadSingle(); return a; }
                fields[f] = new Field(m, hid, hz, nin)
                {
                    Name = name, Rotation = rot != 0,
                    P1 = A(nin * hid), B1 = A(hid), P2 = A(hid * hid), B2 = A(hid), P3 = A(hid * m), B3 = A(m),
                    Z1 = A(zd * hz), Z2 = A((hz > 0 ? hz : zd) * 6 * m), ZMax = A(zd),
                };
            }
            return fields;
        }

        // ---------------------------------------------------------------- the turn history
        /// <summary>
        /// A creature's path and turning, kept at <see cref="Dt"/> (30 samples a second), and the turn history z the
        /// field reads (feats.py zfeat, from the newest sample backward). Positions are in world units; the history
        /// is read in body lengths. With <see cref="Smoothing"/> above 0 every sample's z is low-passed with that time
        /// constant (seconds) before the field reads it (the bench's ZEMA).
        /// </summary>
        public sealed class History
        {
            readonly float[] _x, _r;      // ring: 3 and 9 (row-major world-from-body) a sample
            readonly int _cap;
            int _n, _head = -1;
            float _clock;
            readonly float[] _z = new float[ZDim], _zs = new float[ZDim];
            bool _zsInit;
            public float Smoothing;

            public History(int capacity = 512) { _cap = capacity; _x = new float[capacity * 3]; _r = new float[capacity * 9]; }

            public int Count => _n;

            public void Clear() { _n = 0; _head = -1; _clock = 0f; _zsInit = false; }

            /// <summary>Seconds since the newest sample (0 to <see cref="Dt"/>): where a game frame sits between two samples.</summary>
            public float Clock => _clock;

            /// <summary>
            /// The samples a game frame of <paramref name="dt"/> seconds owes (at most 8; the clock restarts after a longer
            /// hitch), for a caller that places each sample itself (<see cref="Take"/>). <paramref name="firstAfter"/> is
            /// how far into the frame the first one falls, in seconds; each next one is <see cref="Dt"/> later.
            /// </summary>
            public int Owe(float dt, out float firstAfter)
            {
                firstAfter = Dt - _clock;
                _clock += dt;
                int owed = 0;
                while (_clock >= Dt && owed < 8) { _clock -= Dt; owed++; }
                if (_clock >= Dt) _clock = 0f;
                return owed;
            }

            /// <summary>One sample at this pose, and z from it (what <see cref="Advance"/> does per sample owed).</summary>
            public void Take(float x, float y, float z, float[] rot, float bodyLength) { Push(x, y, z, rot); Sample(bodyLength); }

            /// <summary>Add one sample (the bench's frame): place and world-from-body rotation (row-major, columns =
            /// the body's right, up, forward).</summary>
            public void Push(float x, float y, float z, float[] rot)
            {
                _head = (_head + 1) % _cap;
                _x[_head * 3] = x; _x[_head * 3 + 1] = y; _x[_head * 3 + 2] = z;
                Array.Copy(rot, 0, _r, _head * 9, 9);
                if (_n < _cap) _n++;
            }

            /// <summary>A game frame of <paramref name="dt"/> seconds at this pose: the samples it owes (none or more),
            /// each one this pose. True when at least one was taken (z then changed).</summary>
            public bool Advance(float dt, float x, float y, float z, float[] rot, float bodyLength)
            {
                if (_n == 0) { Push(x, y, z, rot); Sample(bodyLength); return true; }
                _clock += dt;
                bool took = false;
                int most = 8;
                while (_clock >= Dt && most-- > 0) { _clock -= Dt; Push(x, y, z, rot); Sample(bodyLength); took = true; }
                if (most < 0) _clock = 0f;
                return took;
            }

            void Sample(float bodyLength)
            {
                Compute(bodyLength, _z);
                if (Smoothing <= 0f || !_zsInit) { Array.Copy(_z, _zs, ZDim); _zsInit = true; return; }
                float a = 1f - MathF.Exp(-Dt / Smoothing);
                for (int i = 0; i < ZDim; i++) _zs[i] += (_z[i] - _zs[i]) * a;
            }

            /// <summary>The turn history the field reads now (low-passed when <see cref="Smoothing"/> is above 0).</summary>
            public float[] Z => _zs;

            int At(int back) => ((_head - back) % _cap + _cap) % _cap;     // the sample `back` steps before the newest

            /// <summary>zfeat at the newest sample, with the body length L in world units, into z.</summary>
            public void Compute(float bodyLength, float[] z)
            {
                float L = Math.Max(1e-4f, bodyLength);
                int t = At(0);
                float tx = _x[t * 3], ty = _x[t * 3 + 1], tz = _x[t * 3 + 2];
                int o = 0;
                int ai = 0;
                // walk back: dist[j] = arc from sample j back to the newest; the bench's index i (largest with
                // A[i] <= A[t] - a L) is the newest j (smallest back) whose dist >= a L
                float walked = 0f; int back = 0;
                float bpx = tx, bpy = ty, bpz = tz;
                for (; ai < Arcs.Length; ai++)
                {
                    float want = Arcs[ai] * L;
                    while (walked < want && back + 1 < _n)
                    {
                        int q = At(back + 1);
                        float dx = _x[q * 3] - bpx, dy = _x[q * 3 + 1] - bpy, dz = _x[q * 3 + 2] - bpz;
                        float d = MathF.Sqrt(dx * dx + dy * dy + dz * dz);
                        walked += d; back++;
                        bpx = _x[q * 3]; bpy = _x[q * 3 + 1]; bpz = _x[q * 3 + 2];
                    }
                    float xpx, xpy, xpz; int rp;
                    if (walked < want)
                    {
                        // before the oldest sample: straight back along its heading (the bench, before the path began)
                        int oq = At(_n - 1);
                        float extra = want - walked;
                        xpx = _x[oq * 3] - _r[oq * 9 + 2] * extra; xpy = _x[oq * 3 + 1] - _r[oq * 9 + 5] * extra; xpz = _x[oq * 3 + 2] - _r[oq * 9 + 8] * extra;
                        rp = oq;
                    }
                    else
                    {
                        // between sample i = back (older) and i + 1 = back - 1 (newer)
                        int i0 = At(back), i1 = At(back - 1);
                        float sx = _x[i1 * 3] - _x[i0 * 3], sy = _x[i1 * 3 + 1] - _x[i0 * 3 + 1], sz = _x[i1 * 3 + 2] - _x[i0 * 3 + 2];
                        float seg = MathF.Sqrt(sx * sx + sy * sy + sz * sz);
                        // A[i] = A[t] - walked; fr = (aa - A[i]) / seg = (walked - want) / seg
                        float fr = Math.Max(0f, Math.Min(1f, (walked - want) / Math.Max(seg, 1e-9f)));
                        xpx = _x[i0 * 3] + sx * fr; xpy = _x[i0 * 3 + 1] + sy * fr; xpz = _x[i0 * 3 + 2] + sz * fr;
                        rp = fr < 0.5f ? i0 : i1;
                    }
                    float rx = xpx - tx, ry = xpy - ty, rz = xpz - tz;
                    // Rt^T (xp - x) / L + (0, 0, a)
                    z[o++] = (_r[t * 9] * rx + _r[t * 9 + 3] * ry + _r[t * 9 + 6] * rz) / L;
                    z[o++] = (_r[t * 9 + 1] * rx + _r[t * 9 + 4] * ry + _r[t * 9 + 7] * rz) / L;
                    z[o++] = (_r[t * 9 + 2] * rx + _r[t * 9 + 5] * ry + _r[t * 9 + 8] * rz) / L + Arcs[ai];
                    RotVecOfRelative(t, rp, z, o); o += 3;
                }
                for (int k = 0; k < Lags.Length; k++)
                {
                    int back2 = Math.Min(Lags[k], _n - 1);
                    RotVecOfRelative(t, At(back2), z, o); o += 3;
                }
            }

            // rotvec(Rt^T Rp)
            void RotVecOfRelative(int t, int p, float[] z, int o)
            {
                Span<float> m = stackalloc float[9];
                for (int i = 0; i < 3; i++)
                    for (int j = 0; j < 3; j++)
                        m[i * 3 + j] = _r[t * 9 + i] * _r[p * 9 + j] + _r[t * 9 + 3 + i] * _r[p * 9 + 3 + j] + _r[t * 9 + 6 + i] * _r[p * 9 + 6 + j];
                float c = Math.Max(-1f, Math.Min(1f, (m[0] + m[4] + m[8] - 1f) * 0.5f)), th = MathF.Acos(c);
                float ax = m[7] - m[5], ay = m[2] - m[6], az = m[3] - m[1];
                float s = th < 1e-6f ? 0.5f : th < MathF.PI - 1e-4f ? th / (2f * MathF.Sin(th)) : 0.5f;
                z[o] = ax * s; z[o + 1] = ay * s; z[o + 2] = az * s;
            }
        }
    }
}
