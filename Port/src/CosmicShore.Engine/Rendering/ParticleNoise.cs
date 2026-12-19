using System;

namespace CosmicShore.Engine
{
    /// <summary>
    /// Smooth 3D gradient noise (Perlin's improved noise, quintic fade) for the particle noise module, in -1..1.
    /// <c>channel</c> offsets the lattice so the x, y and z velocity channels are independent fields.
    /// </summary>
    internal static class ParticleNoise
    {
        static readonly int[] s_perm = Build();

        static int[] Build()
        {
            var p = new int[512];
            var rng = new System.Random(1337);
            var b = new int[256];
            for (int i = 0; i < 256; i++) b[i] = i;
            for (int i = 255; i > 0; i--) { int j = rng.Next(i + 1); (b[i], b[j]) = (b[j], b[i]); }
            for (int i = 0; i < 512; i++) p[i] = b[i & 255];
            return p;
        }

        static float Fade(float t) => t * t * t * (t * (t * 6f - 15f) + 10f);
        static float Lerp(float a, float b, float t) => a + (b - a) * t;

        static float Grad(int hash, float x, float y, float z)
        {
            int h = hash & 15;
            float u = h < 8 ? x : y, v = h < 4 ? y : h is 12 or 14 ? x : z;
            return ((h & 1) == 0 ? u : -u) + ((h & 2) == 0 ? v : -v);
        }

        public static float Gradient(float x, float y, float z, int channel)
        {
            x += channel * 31.416f; y += channel * 17.32f; z -= channel * 23.7f;
            float fx = MathF.Floor(x), fy = MathF.Floor(y), fz = MathF.Floor(z);
            int X = (int)fx & 255, Y = (int)fy & 255, Z = (int)fz & 255;
            x -= fx; y -= fy; z -= fz;
            float u = Fade(x), v = Fade(y), w = Fade(z);
            var p = s_perm;
            int A = p[X] + Y, AA = p[A] + Z, AB = p[A + 1] + Z, B = p[X + 1] + Y, BA = p[B] + Z, BB = p[B + 1] + Z;
            float r = Lerp(Lerp(Lerp(Grad(p[AA], x, y, z), Grad(p[BA], x - 1, y, z), u),
                                Lerp(Grad(p[AB], x, y - 1, z), Grad(p[BB], x - 1, y - 1, z), u), v),
                           Lerp(Lerp(Grad(p[AA + 1], x, y, z - 1), Grad(p[BA + 1], x - 1, y, z - 1), u),
                                Lerp(Grad(p[AB + 1], x, y - 1, z - 1), Grad(p[BB + 1], x - 1, y - 1, z - 1), u), v), w);
            return Math.Clamp(r, -1f, 1f);
        }
    }
}
