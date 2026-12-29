using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The path a shapeshifter colony swims: a circle round a cell, outside its membrane, in a tilted plane. A colony's
    /// stations are authored in a straight body frame (it travels along +z, its members trail toward -z); this bends
    /// that frame along the circle, so a body longer than the cell wraps round it instead of running through it.
    ///
    /// <para>A station at (x, y, z) sits at the arc angle <c>theta + z / Radius</c> (arc length is kept: a member 100 u
    /// behind the head along the body is 100 u behind it along the circle), <c>x</c> toward the cell's centre and
    /// <c>y</c> along the orbit's axis. The frame there is (inward, axis, travel), right-handed, so a station's own
    /// facing turns with the path.</para>
    ///
    /// <para>Pure C#: the harness compiles this file as it ships (Tools/Build/shapeshifter_harness).</para>
    /// </summary>
    public struct ShapeshifterOrbit
    {
        public float Cx, Cy, Cz;
        public float Ux, Uy, Uz, Vx, Vy, Vz, Nx, Ny, Nz;
        public float Radius;

        /// <summary>The share of the circle a body may cover before its head meets its own tail.</summary>
        public const float MostOfCircle = 0.85f;

        /// <summary>
        /// The smallest radius that keeps the whole body outside <paramref name="membraneRadius"/> x
        /// <paramref name="clearance"/> and leaves the head clear of the tail.
        /// </summary>
        public static float RadiusFor(float membraneRadius, float clearance, float halfWidth, float length) =>
            MathF.Max(membraneRadius * clearance + halfWidth, length / (2f * MathF.PI * MostOfCircle));

        /// <summary>A circle of <paramref name="radius"/> round a centre, its axis leant <paramref name="tiltRadians"/>
        /// from +y about the horizontal line at <paramref name="headingRadians"/>.</summary>
        public static ShapeshifterOrbit Around(float cx, float cy, float cz, float radius, float tiltRadians, float headingRadians)
        {
            float ax = MathF.Cos(headingRadians), az = MathF.Sin(headingRadians);
            float st = MathF.Sin(tiltRadians), ct = MathF.Cos(tiltRadians);
            var o = new ShapeshifterOrbit
            {
                Cx = cx, Cy = cy, Cz = cz, Radius = radius,
                Ux = ax, Uy = 0f, Uz = az,
                Nx = -az * st, Ny = ct, Nz = ax * st,
            };
            // v = n x u
            o.Vx = o.Ny * o.Uz - o.Nz * o.Uy;
            o.Vy = o.Nz * o.Ux - o.Nx * o.Uz;
            o.Vz = o.Nx * o.Uy - o.Ny * o.Ux;
            return o;
        }

        /// <summary>
        /// A circle round (cx, cy, cz) through the point (px, py, pz), at angle 0 there: the circle's plane holds the
        /// point and is as near level (normal as near +y) as that allows. A colony that a swarm merged into inside a
        /// cell is born where the swarm met and swims this circle (Garrett, 2026-12-13, items 5 and 12). When the point
        /// is straight above or below the centre the plane is the one round the x axis. The radius is the point's
        /// distance (at least 1).
        /// </summary>
        public static ShapeshifterOrbit Through(float cx, float cy, float cz, float px, float py, float pz)
        {
            float dx = px - cx, dy = py - cy, dz = pz - cz, r = MathF.Sqrt(dx * dx + dy * dy + dz * dz);
            if (r < 1e-3f) { dx = 1f; dy = 0f; dz = 0f; r = 1f; }
            float ux = dx / r, uy = dy / r, uz = dz / r;
            // the up axis with its share along u taken out (or z, when u is the up axis itself)
            float nx = -uy * ux, ny = 1f - uy * uy, nz = -uy * uz;
            float nl = MathF.Sqrt(nx * nx + ny * ny + nz * nz);
            if (nl < 1e-4f) { nx = -uz * ux; ny = -uz * uy; nz = 1f - uz * uz; nl = MathF.Sqrt(nx * nx + ny * ny + nz * nz); }
            nx /= nl; ny /= nl; nz /= nl;
            var o = new ShapeshifterOrbit { Cx = cx, Cy = cy, Cz = cz, Radius = MathF.Max(1f, r), Ux = ux, Uy = uy, Uz = uz, Nx = nx, Ny = ny, Nz = nz };
            o.Vx = o.Ny * o.Uz - o.Nz * o.Uy;
            o.Vy = o.Nz * o.Ux - o.Nx * o.Uz;
            o.Vz = o.Nx * o.Uy - o.Ny * o.Ux;
            return o;
        }

        /// <summary>
        /// This circle as <see cref="Around"/> makes it: the same centre, radius and plane, named by a lean and a heading
        /// (what a colony's topology carries on the fauna stream, <see cref="KaijuTopologyState"/>), and the angle on
        /// that circle where this one's angle 0 is. A body at angle a here is at <paramref name="theta"/> + a there, in
        /// the same place facing the same way, so a circle made by <see cref="Through"/> can be sent as one made by
        /// <see cref="Around"/>.
        /// </summary>
        public ShapeshifterOrbit AsAround(out float tiltRadians, out float headingRadians, out float theta)
        {
            tiltRadians = MathF.Acos(Math.Clamp(Ny, -1f, 1f));
            headingRadians = MathF.Sin(tiltRadians) > 1e-5f ? MathF.Atan2(-Nx, Nz) : 0f;
            var o = Around(Cx, Cy, Cz, Radius, tiltRadians, headingRadians);
            theta = MathF.Atan2(Ux * o.Vx + Uy * o.Vy + Uz * o.Vz, Ux * o.Ux + Uy * o.Uy + Uz * o.Uz);
            return o;
        }

        /// <summary>
        /// Where the station (x, y, z) of a body whose head is at <paramref name="theta"/> is in the world, and the
        /// frame it faces by there (a quaternion x, y, z, w to apply before the station's own facing).
        /// </summary>
        public void Place(float theta, float x, float y, float z,
                          out float px, out float py, out float pz, out float qx, out float qy, out float qz, out float qw)
        {
            float phi = theta + z / Radius, c = MathF.Cos(phi), s = MathF.Sin(phi);
            float ox = c * Ux + s * Vx, oy = c * Uy + s * Vy, oz = c * Uz + s * Vz;          // outward
            float tx = -s * Ux + c * Vx, ty = -s * Uy + c * Vy, tz = -s * Uz + c * Vz;       // travel
            float r = Radius - x;
            px = Cx + r * ox + y * Nx; py = Cy + r * oy + y * Ny; pz = Cz + r * oz + y * Nz;
            FromBasis(-ox, -oy, -oz, Nx, Ny, Nz, tx, ty, tz, out qx, out qy, out qz, out qw);
        }

        /// <summary>The quaternion of the rotation whose columns are the right-handed unit basis (X, Y, Z).</summary>
        public static void FromBasis(float xx, float xy, float xz, float yx, float yy, float yz, float zx, float zy, float zz,
                                     out float qx, out float qy, out float qz, out float qw)
        {
            float m00 = xx, m10 = xy, m20 = xz, m01 = yx, m11 = yy, m21 = yz, m02 = zx, m12 = zy, m22 = zz;
            float trace = m00 + m11 + m22;
            if (trace > 0f)
            {
                float s = MathF.Sqrt(trace + 1f) * 2f;
                qw = 0.25f * s; qx = (m21 - m12) / s; qy = (m02 - m20) / s; qz = (m10 - m01) / s;
            }
            else if (m00 > m11 && m00 > m22)
            {
                float s = MathF.Sqrt(1f + m00 - m11 - m22) * 2f;
                qw = (m21 - m12) / s; qx = 0.25f * s; qy = (m01 + m10) / s; qz = (m02 + m20) / s;
            }
            else if (m11 > m22)
            {
                float s = MathF.Sqrt(1f + m11 - m00 - m22) * 2f;
                qw = (m02 - m20) / s; qx = (m01 + m10) / s; qy = 0.25f * s; qz = (m12 + m21) / s;
            }
            else
            {
                float s = MathF.Sqrt(1f + m22 - m00 - m11) * 2f;
                qw = (m10 - m01) / s; qx = (m02 + m20) / s; qy = (m12 + m21) / s; qz = 0.25f * s;
            }
        }
    }
}
