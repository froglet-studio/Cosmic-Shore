using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The path a SERPENT colony swims (the dragon): a body that travels along its own shape, so every member traces the
    /// head's trail. Garrett, 2026-12-13: a wingless eastern dragon travels "in a 3d hierarchical sinusoidal pattern",
    /// its motion locked to its geometry "so the dragon traces through its own path".
    ///
    /// <para>The path is fixed in space and nested: the <see cref="ShapeshifterOrbit"/> circle round the cell, a SWELL
    /// (a slow 3D wave up and outward, never inward), and the body's own S (fitted from its layout by the lab,
    /// <c>Tools/Build/fauna_kit/shapeshifter/serpent.py</c>). A serpent's stations are drawn straight: a member at
    /// (x, y, z) sits on the path at arc length -z behind the head, offset by x and y in the path's frame there. So the
    /// humps stay where they are in space while the body slides through them, and a member is where the head was -z /
    /// speed seconds ago.</para>
    ///
    /// <para>s is the carrier length along the circle (s / Radius is the circle's angle). When the body's S changes (it
    /// lost crystals), <see cref="Retarget"/> starts a new STRETCH of path at the head: the head draws the new S and the
    /// body follows it in, so the shorter dragon's S reaches the tail by being swum there, and nothing behind the head
    /// moves.</para>
    ///
    /// <para>Pure C#: the harness compiles this file as it ships and holds it to serpent.py.</para>
    /// </summary>
    public sealed class ShapeshifterSerpent
    {
        public ShapeshifterOrbit Orbit;

        /// <summary>One stretch of the path: from carrier length <see cref="Ref"/> on, the body's S (wavelength in u of
        /// carrier, amplitudes toward the centre and along the axis, phases counted from Ref) and the swell's rise and
        /// outward sway.</summary>
        public struct Stretch
        {
            public float Ref, Wave, Ax, Ay, PhaseX, PhaseY, SwellRise, SwellOut;
            /// <summary>Carrier length over which the path blends into this stretch from the one before.</summary>
            public float Blend;
        }

        /// <summary>The swell's wavelength (u of carrier), the same on every stretch.</summary>
        public float SwellWave;

        /// <summary>Carrier length between two samples of the walk along the path.</summary>
        public float Step = 12f;

        /// <summary>How much of the longer of two stretches' wavelengths the path takes to blend from one into the next.</summary>
        public const float BlendOfWave = 0.5f;

        // the path's stretches, oldest first; the first also covers everything before its Ref
        Stretch[] _stretches = new Stretch[8];
        int _count;

        // the walk: samples ahead of the head (index 0 the head) and behind it, carrier length and arc length from the head
        float[] _aheadS = new float[64], _aheadArc = new float[64], _behindS = new float[1024], _behindArc = new float[1024];
        int _ahead, _behind;

        /// <summary>The stretch the head is drawing now (the newest).</summary>
        public Stretch Current => _stretches[_count - 1];

        /// <summary>How many stretches the path holds (the newest and any the body still swims through).</summary>
        public int Stretches => _count;

        /// <summary>Take a shape and swell at birth: one stretch, its phases counted from carrier length 0.</summary>
        public void Set(in ShapeshifterLibrary.SerpentShape shape, float swellWave, float swellRise, float swellOut)
        {
            SwellWave = swellWave;
            _count = 1;
            _stretches[0] = new Stretch
            {
                Ref = 0f, Wave = shape.Wave, Ax = shape.Ax, Ay = shape.Ay,
                PhaseX = shape.PhaseX, PhaseY = shape.PhaseY, SwellRise = swellRise, SwellOut = swellOut,
            };
        }

        /// <summary>
        /// The head starts drawing a new shape (the body lost crystals; or it became a colony that is not a serpent, whose
        /// shape is all zeros, the plain circle) from carrier length <paramref name="head"/> on. The path behind the head
        /// does not move: the body swims on through the old S and into the new one, which the path blends into over
        /// <see cref="BlendOfWave"/> of its wavelength, its phase at the head carried on from the old.
        /// </summary>
        public void Retarget(in ShapeshifterLibrary.SerpentShape shape, float swellRise, float swellOut, float head)
        {
            var was = Current;
            float k = 2f * MathF.PI / was.Wave;
            float atHead = k * (head - was.Ref) + was.PhaseY;
            float apart = shape.Wave > 0f ? shape.PhaseX - shape.PhaseY : was.PhaseX - was.PhaseY;
            var next = new Stretch
            {
                Ref = head, Wave = shape.Wave > 0f ? shape.Wave : was.Wave, Ax = shape.Ax, Ay = shape.Ay,
                PhaseY = atHead, PhaseX = atHead + apart, SwellRise = swellRise, SwellOut = swellOut,
            };
            next.Blend = BlendOfWave * MathF.Max(next.Wave, was.Wave);
            if (_count > 1 && head <= was.Ref) _count--;                    // drawn over before the head moved on
            if (_count == _stretches.Length)
            {
                Array.Copy(_stretches, 1, _stretches, 0, _count - 1);        // the oldest is far behind the tail by now
                _count--;
            }
            _stretches[_count++] = next;
        }

        /// <summary>Forget the stretches the whole body has swum out of (behind <paramref name="tail"/>).</summary>
        public void Forget(float tail)
        {
            int drop = 0;
            while (drop + 1 < _count && _stretches[drop + 1].Ref + _stretches[drop + 1].Blend < tail) drop++;
            if (drop == 0) return;
            Array.Copy(_stretches, drop, _stretches, 0, _count - drop);
            _count -= drop;
        }

        /// <summary>Every stretch's carrier lengths times <paramref name="g"/> (the circle widened; the head keeps its angle).</summary>
        public void Rescale(float g)
        {
            for (int i = 0; i < _count; i++) _stretches[i].Ref *= g;
        }

        static void Wave(in Stretch w, float swellWave, float s, out float x, out float y, out float dx, out float dy)
        {
            float k = 2f * MathF.PI / w.Wave;
            float u = k * (s - w.Ref);
            x = w.Ax * MathF.Sin(u + w.PhaseX);
            y = w.Ay * MathF.Sin(u + w.PhaseY);
            dx = w.Ax * k * MathF.Cos(u + w.PhaseX);
            dy = w.Ay * k * MathF.Cos(u + w.PhaseY);
            if (swellWave > 0f)
            {
                float K = 2f * MathF.PI / swellWave, a = K * s;
                y += w.SwellRise * MathF.Sin(a);
                dy += w.SwellRise * K * MathF.Cos(a);
                x -= w.SwellOut * 0.5f * (1f + MathF.Cos(a));           // outward only: never toward the membrane
                dx += w.SwellOut * 0.5f * K * MathF.Sin(a);
            }
        }

        /// <summary>The path's offset at carrier length s: toward the centre (x) and along the orbit's axis (y), and their rates.</summary>
        public void Offset(float s, out float x, out float y, out float dx, out float dy)
        {
            int i = _count - 1;
            while (i > 0 && s < _stretches[i].Ref) i--;
            Offset(i, s, out x, out y, out dx, out dy);
        }

        // stretch i's wave, blended in from the whole path before it (itself perhaps still blending) over its Blend
        void Offset(int i, float s, out float x, out float y, out float dx, out float dy)
        {
            Wave(in _stretches[i], SwellWave, s, out x, out y, out dx, out dy);
            if (i == 0) return;
            float blend = _stretches[i].Blend, f = (s - _stretches[i].Ref) / blend;
            if (f >= 1f) return;
            Offset(i - 1, s, out float x0, out float y0, out float dx0, out float dy0);
            float w = f * f * (3f - 2f * f), dw = 6f * f * (1f - f) / blend;
            dx = dx0 + (dx - dx0) * w + (x - x0) * dw;
            dy = dy0 + (dy - dy0) * w + (y - y0) * dw;
            x = x0 + (x - x0) * w;
            y = y0 + (y - y0) * w;
        }

        /// <summary>The path's point at carrier length s, and its travel (dP/ds, not unit).</summary>
        public void Point(float s, out float px, out float py, out float pz, out float tx, out float ty, out float tz)
        {
            Offset(s, out float x, out float y, out float dx, out float dy);
            ref readonly var o = ref Orbit;
            float phi = s / o.Radius, c = MathF.Cos(phi), sn = MathF.Sin(phi);
            float ox = c * o.Ux + sn * o.Vx, oy = c * o.Uy + sn * o.Vy, oz = c * o.Uz + sn * o.Vz;     // outward
            float vx = -sn * o.Ux + c * o.Vx, vy = -sn * o.Uy + c * o.Vy, vz = -sn * o.Uz + c * o.Vz;  // along the circle
            float r = o.Radius - x, g = r / o.Radius;
            px = o.Cx + r * ox + y * o.Nx; py = o.Cy + r * oy + y * o.Ny; pz = o.Cz + r * oz + y * o.Nz;
            tx = -dx * ox + g * vx + dy * o.Nx; ty = -dx * oy + g * vy + dy * o.Ny; tz = -dx * oz + g * vz + dy * o.Nz;
        }

        /// <summary>How many u of path one u of carrier is at s (to advance the head at a speed along the path).</summary>
        public float PathPerCarrier(float s)
        {
            Point(s, out _, out _, out _, out float tx, out float ty, out float tz);
            return MathF.Sqrt(tx * tx + ty * ty + tz * tz);
        }

        /// <summary>Walk the path from the head at <paramref name="head"/>: <paramref name="ahead"/> u of path ahead of it
        /// and <paramref name="behind"/> u behind, so <see cref="Place"/> can find any member's carrier length.</summary>
        public void Trace(float head, float ahead, float behind)
        {
            _ahead = Walk(head, Step, ahead, ref _aheadS, ref _aheadArc);
            _behind = Walk(head, -Step, behind, ref _behindS, ref _behindArc);
        }

        int Walk(float head, float step, float reach, ref float[] S, ref float[] Arc)
        {
            Point(head, out float x0, out float y0, out float z0, out _, out _, out _);
            S[0] = head; Arc[0] = 0f;
            int n = 1;
            float s = head, arc = 0f;
            while (arc < reach)
            {
                s += step;
                Point(s, out float x1, out float y1, out float z1, out _, out _, out _);
                float dx = x1 - x0, dy = y1 - y0, dz = z1 - z0;
                arc += MathF.Sqrt(dx * dx + dy * dy + dz * dz);
                if (n == S.Length)
                {
                    Array.Resize(ref S, n * 2);
                    Array.Resize(ref Arc, n * 2);
                }
                S[n] = s; Arc[n] = arc; n++;
                x0 = x1; y0 = y1; z0 = z1;
                if (n > 1 << 16) break;                                     // a guard, never reached on a sane path
            }
            return n;
        }

        /// <summary>The carrier length of the point <paramref name="d"/> u of path behind the head (ahead if negative),
        /// from the last <see cref="Trace"/>.</summary>
        public float CarrierAt(float d)
        {
            var S = d >= 0f ? _behindS : _aheadS;
            var A = d >= 0f ? _behindArc : _aheadArc;
            int n = d >= 0f ? _behind : _ahead;
            float want = MathF.Abs(d);
            int lo = 0, hi = n - 1;
            if (want >= A[hi]) return S[hi];
            while (hi - lo > 1)
            {
                int mid = (lo + hi) >> 1;
                if (A[mid] <= want) lo = mid; else hi = mid;
            }
            float seg = A[hi] - A[lo];
            float f = seg > 0f ? (want - A[lo]) / seg : 0f;
            return S[lo] + (S[hi] - S[lo]) * f;
        }

        /// <summary>Where the body-frame point (x, y, z) is in the world, and the path's frame there (x toward the
        /// centre, y the orbit's axis made square to the travel, z the travel; a quaternion x, y, z, w to apply before
        /// the station's own facing).</summary>
        public void Place(float x, float y, float z,
                          out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw)
        {
            Point(CarrierAt(-z), out float cx, out float cy, out float cz, out float tx, out float ty, out float tz);
            Frame(tx, ty, tz, out float Xx, out float Xy, out float Xz, out float Yx, out float Yy, out float Yz, out float Zx, out float Zy, out float Zz);
            px = cx + Xx * x + Yx * y; py = cy + Xy * x + Yy * y; pz = cz + Xz * x + Yz * y;
            ShapeshifterOrbit.FromBasis(Xx, Xy, Xz, Yx, Yy, Yz, Zx, Zy, Zz, out qx, out qy, out qz, out qw);
        }

        /// <summary>The frame of travel (tx, ty, tz): Z the travel, Y the orbit's axis with its part along Z taken out, X = Y x Z.</summary>
        public void Frame(float tx, float ty, float tz, out float Xx, out float Xy, out float Xz,
                          out float Yx, out float Yy, out float Yz, out float Zx, out float Zy, out float Zz)
        {
            ref readonly var o = ref Orbit;
            float tl = MathF.Sqrt(tx * tx + ty * ty + tz * tz);
            Zx = tx / tl; Zy = ty / tl; Zz = tz / tl;
            float d = o.Nx * Zx + o.Ny * Zy + o.Nz * Zz;
            Yx = o.Nx - d * Zx; Yy = o.Ny - d * Zy; Yz = o.Nz - d * Zz;
            float yl = MathF.Sqrt(Yx * Yx + Yy * Yy + Yz * Yz);
            Yx /= yl; Yy /= yl; Yz /= yl;
            Xx = Yy * Zz - Yz * Zy; Xy = Yz * Zx - Yx * Zz; Xz = Yx * Zy - Yy * Zx;
        }
    }
}
