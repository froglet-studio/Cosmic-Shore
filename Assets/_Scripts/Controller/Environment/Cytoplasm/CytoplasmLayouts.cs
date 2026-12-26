using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>How a cell's cytoplasm shards are strewn. Serialized on <see cref="SnowChanger"/>: never renumber.</summary>
    public enum CytoplasmLayout
    {
        /// <summary>The same everywhere (every cell before 2026-12-24).</summary>
        Even = 0,
        /// <summary>Winding strands, like a current made visible.</summary>
        Streams = 1,
        /// <summary>Shells within shells, each one rolling.</summary>
        Layers = 2,
        /// <summary>Puffs with clear space between them.</summary>
        Clumps = 3,
        /// <summary>Three great hoops, each leaning its own way.</summary>
        Rings = 4,
        /// <summary>Beams from the core out to the wall.</summary>
        Rays = 5,
        /// <summary>One great ring plaited from three strands.</summary>
        Braid = 6,
        /// <summary>Two arms winding out, like a galaxy's.</summary>
        Whorl = 7,
    }

    /// <summary>
    /// Which shards of a field are its second kind (<see cref="SnowChanger"/>'s companion): every
    /// <c>every</c>-th one. Below 2 there is no second kind. Each kind's shards are numbered without gaps, however many
    /// the field holds, so a growing field never moves one.
    /// </summary>
    public static class CytoplasmKinds
    {
        /// <summary>Is shard <paramref name="i"/> the second kind?</summary>
        public static bool IsCompanion(int i, int every) => every > 1 && i % every == every - 1;

        /// <summary>How many of the first <paramref name="count"/> shards are the second kind.</summary>
        public static int Companions(int count, int every) => every > 1 ? count / every : 0;

        /// <summary>Shard <paramref name="i"/>'s number among the shards of its own kind.</summary>
        public static int Slot(int i, int every) => IsCompanion(i, every) ? i / every : i - Companions(i, every);
    }

    /// <summary>
    /// Where the shards of a cytoplasm gather. A place is drawn evenly in the cell, then kept with the chance
    /// <see cref="Density"/> gives it, so the shard COUNT never changes with the layout and no part of the cell is ever
    /// empty: the shards are how a pilot finds the crystal. No layout has an up. Twin of
    /// <c>Tools/Build/cell_kit/parts/shards.py</c>, which draws the same fields for the offline pictures.
    /// </summary>
    public static class CytoplasmLayouts
    {
        /// <summary>The share of the emptiest places that still gets shards.</summary>
        public const float Keep = 0.04f;

        /// <summary>The same for the layouts that draw one figure (Rings and after), which a haze between would hide.</summary>
        public const float KeepFigure = 0.025f;

        /// <summary>Places tried per shard; the last one stands whatever its density, so a boot can never hang here.</summary>
        public const int Tries = 20;

        /// <summary>The same for the layouts that draw one figure, whose places are rarer.</summary>
        public const int TriesFigure = 48;

        // Rings: each hoop's axis, and its radius in w.
        static readonly Vector4[] Hoops =
        {
            new(0.4319f, 0.8639f, 0.2592f, 0.56f), new(-0.8536f, 0.2988f, 0.4268f, 0.72f), new(0.2261f, -0.3618f, 0.9044f, 0.88f),
        };

        // Braid and Whorl: the axis they turn round, leaning so that neither lies flat to any pilot, and two directions across it.
        static readonly Vector3 Axis = new(0.379f, 0.7581f, 0.5307f);
        static readonly Vector3 AcrossA = new(0.8945f, -0.4472f, 0f);
        static readonly Vector3 AcrossB = new(0.2373f, 0.4747f, -0.8476f);

        static bool IsFigure(CytoplasmLayout layout) => layout >= CytoplasmLayout.Rings;

        /// <summary>The share of <paramref name="layout"/>'s emptiest places that still gets shards.</summary>
        public static float KeepOf(CytoplasmLayout layout) => IsFigure(layout) ? KeepFigure : Keep;

        /// <summary>The chance, 0..1, that a shard stays at <paramref name="p"/> (in membrane radii from the centre).</summary>
        public static float Density(CytoplasmLayout layout, Vector3 p)
        {
            float x = p.x, y = p.y, z = p.z, d;
            switch (layout)
            {
                case CytoplasmLayout.Streams:
                {
                    // strands: where two slow waves are both still
                    float a = Mathf.Sin(4.1f * x + 1.7f * Mathf.Sin(2.3f * y + 0.4f)) + Mathf.Sin(3.3f * z + 1.9f * Mathf.Sin(1.9f * x + 2.0f));
                    float b = Mathf.Sin(3.7f * y + 1.6f * Mathf.Sin(2.1f * z + 1.1f)) + Mathf.Sin(2.9f * x + 1.8f * Mathf.Sin(2.6f * y + 0.7f));
                    d = Mathf.Exp(-(a * a + b * b) * 6f);
                    break;
                }
                case CytoplasmLayout.Layers:
                {
                    float w = p.magnitude + 0.05f * (Mathf.Sin(5.3f * x + 1f) + Mathf.Sin(4.7f * y + 2f) + Mathf.Sin(5.9f * z));
                    float s = Mathf.Sin(w * 11f);
                    d = Mathf.Exp(-(s * s) * 14f);
                    break;
                }
                case CytoplasmLayout.Clumps:
                {
                    float c = Mathf.Sin(7.1f * x + 1.3f * Mathf.Sin(3f * y)) * Mathf.Sin(6.3f * y + 1.3f * Mathf.Sin(3f * z)) *
                              Mathf.Sin(6.9f * z + 1.3f * Mathf.Sin(3f * x));
                    d = Mathf.Clamp01((c - 0.35f) / 0.35f);
                    d *= d;
                    break;
                }
                case CytoplasmLayout.Rings:
                {
                    d = 0f;
                    foreach (Vector4 hoop in Hoops)
                    {
                        float h = hoop.x * x + hoop.y * y + hoop.z * z;
                        float off = Mathf.Sqrt(Mathf.Max(p.sqrMagnitude - h * h, 0f)) - hoop.w;
                        d = Mathf.Max(d, Mathf.Exp(-(h * h * 420f + off * off * 260f)));
                    }
                    break;
                }
                case CytoplasmLayout.Rays:
                {
                    Vector3 u = p / (p.magnitude + 1e-6f);
                    float c = Mathf.Sin(6.1f * u.x + 1.1f * Mathf.Sin(4f * u.y)) * Mathf.Sin(5.7f * u.y + 1.3f * Mathf.Sin(3.7f * u.z)) *
                              Mathf.Sin(6.5f * u.z + 1.2f * Mathf.Sin(4.3f * u.x));
                    d = Mathf.Clamp01((Mathf.Abs(c) - 0.3f) / 0.35f);
                    d *= d;
                    break;
                }
                case CytoplasmLayout.Braid:
                {
                    float h = Vector3.Dot(Axis, p), a = Vector3.Dot(AcrossA, p), b = Vector3.Dot(AcrossB, p);
                    float off = Mathf.Sqrt(a * a + b * b) - 0.62f;
                    float tube = Mathf.Sqrt(off * off + h * h) - 0.24f;
                    float strand = Mathf.Cos(3f * Mathf.Atan2(h, off) - 7f * Mathf.Atan2(b, a));
                    d = Mathf.Clamp01((strand - 0.1f) / 0.6f) * Mathf.Exp(-tube * tube * 160f);
                    break;
                }
                case CytoplasmLayout.Whorl:
                {
                    float h = Vector3.Dot(Axis, p), a = Vector3.Dot(AcrossA, p), b = Vector3.Dot(AcrossB, p);
                    float r = Mathf.Sqrt(a * a + b * b);
                    float arm = Mathf.Cos(2f * Mathf.Atan2(b, a) - 10f * r);
                    d = Mathf.Clamp01((arm - 0.2f) / 0.6f);
                    d *= d * Mathf.Exp(-h * h * 9f);
                    break;
                }
                default:
                    return 1f;
            }
            float keep = KeepOf(layout);
            return keep + (1f - keep) * d;
        }

        /// <summary>One shard's place in a sphere of <paramref name="radius"/> round the origin. Even draws exactly the
        /// three random numbers the field always drew.</summary>
        public static Vector3 Place(CytoplasmLayout layout, float radius)
        {
            float radius3 = radius * radius * radius;
            Vector3 p = Vector3.zero;
            int tries = layout == CytoplasmLayout.Even ? 1 : IsFigure(layout) ? TriesFigure : Tries;
            for (int i = 0; i < tries; i++)
            {
                float r = Mathf.Pow(Random.Range(0f, radius3), 1f / 3f);
                float cosTheta = Random.Range(-1f, 1f);
                float sinTheta = Mathf.Sqrt(1f - cosTheta * cosTheta);
                float phi = Random.Range(0f, 2f * Mathf.PI);
                p = new Vector3(r * sinTheta * Mathf.Cos(phi), r * sinTheta * Mathf.Sin(phi), r * cosTheta);
                if (tries == 1 || Random.value < Density(layout, p / radius)) break;
            }
            return p;
        }
    }
}
