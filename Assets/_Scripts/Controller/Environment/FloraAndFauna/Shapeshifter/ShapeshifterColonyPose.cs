using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where a colony member is at a time, in the colony's own frame: the fauna ladder's one motion formula
    /// (<c>Tools/Build/fauna_kit/ladder/colony.py: MOTION_FORMULA, posed</c>), which moves every colony from each
    /// station's own numbers.
    ///
    /// <para>With f the colony's frequency and x = f t - lag (in cycles): the member's crystal is at p + a sin(2 pi x);
    /// it is tilted by tilt cos(2 pi y) radians about its hinge, y = f t - tilt_lag (tilt_lag is lag unless the colony
    /// gives the tilt its own phase, library version 4); and if the colony rolls, the whole body turns about its
    /// travel axis by 2 pi roll t.</para>
    ///
    /// <para>The lab's formula also squeezes a member ACROSS its own axis as it pulses. The game does not: a creature's
    /// root is never scaled unevenly (its heart hangs from it and would shear), so <see cref="Pulse"/> is here for a
    /// caller that squeezes something else.</para>
    ///
    /// <para>Pure C#: the harness compiles this file as it ships and holds it to the lab's Python.</para>
    /// </summary>
    public static class ShapeshifterColonyPose
    {
        /// <summary>The member's place and facing in the colony's frame at <paramref name="t"/> seconds. q is (x, y, z, w).</summary>
        public static void Posed(ShapeshifterLibrary.Colony colony, in ShapeshifterLibrary.Station s, float t,
                                 out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw)
        {
            float x = colony.Frequency * t - s.Lag;
            float ang = 2f * MathF.PI * x, w = MathF.Sin(ang);
            px = s.Px + s.Ax * w; py = s.Py + s.Ay * w; pz = s.Pz + s.Az * w;
            qx = s.Qx; qy = s.Qy; qz = s.Qz; qw = s.Qw;
            if (s.Tilt != 0f)
            {
                float half = 0.5f * s.Tilt * MathF.Cos(2f * MathF.PI * (colony.Frequency * t - s.TiltLag)), h = MathF.Sin(half);
                Multiply(s.Hx * h, s.Hy * h, s.Hz * h, MathF.Cos(half), qx, qy, qz, qw, out qx, out qy, out qz, out qw);
            }
            if (colony.RollHz != 0f)
            {
                float roll = 2f * MathF.PI * colony.RollHz * t, ca = MathF.Cos(roll), sa = MathF.Sin(roll);
                float rx = px * ca - py * sa, ry = px * sa + py * ca;
                px = rx; py = ry;
                Multiply(0f, 0f, MathF.Sin(roll * 0.5f), MathF.Cos(roll * 0.5f), qx, qy, qz, qw, out qx, out qy, out qz, out qw);
            }
        }

        /// <summary>The pulse of a cycle: rises 0 to 1 as a smoothstep over the first <paramref name="share"/> of it and
        /// falls back as a smoothstep over the rest.</summary>
        public static float Pulse(float x, float share)
        {
            x -= MathF.Floor(x);
            float k = x < share ? x / share : 1f - (x - share) / (1f - share);
            return k * k * (3f - 2f * k);
        }

        /// <summary>The Hamilton product a * b (apply b, then a), as (x, y, z, w).</summary>
        public static void Multiply(float ax, float ay, float az, float aw, float bx, float by, float bz, float bw,
                                    out float x, out float y, out float z, out float w)
        {
            x = aw * bx + ax * bw + ay * bz - az * by;
            y = aw * by - ax * bz + ay * bw + az * bx;
            z = aw * bz + ax * by - ay * bx + az * bw;
            w = aw * bw - ax * bx - ay * by - az * bz;
        }

        /// <summary>
        /// A body's reach in its own frame at <paramref name="crystals"/>: how far behind its origin it trails
        /// (<paramref name="length"/>, along -z), how far to either side (<paramref name="halfWidth"/>, x) and above or
        /// below (<paramref name="halfHeight"/>, y), from the stations' places and each member's own scale.
        /// </summary>
        public static void Extent(ShapeshifterLibrary library, ShapeshifterLibrary.Colony colony, int crystals,
                                  out float length, out float halfWidth, out float halfHeight)
        {
            length = halfWidth = halfHeight = 0f;
            var layout = colony.Layout(crystals);
            for (int i = 0; i < layout.Length; i++)
            {
                ref readonly var s = ref colony.Records[layout[i]];
                float reach = library.Forms[s.Form].Scale * s.S;       // a part's skin is about one unit long at scale 1
                length = MathF.Max(length, -s.Pz + reach);
                halfWidth = MathF.Max(halfWidth, MathF.Abs(s.Px) + reach * 0.5f);
                halfHeight = MathF.Max(halfHeight, MathF.Abs(s.Py) + reach * 0.5f);
            }
        }
    }
}
