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

        /// <summary>Places tried per shard; the last one stands whatever its density, so a boot can never hang here.</summary>
        public const int Tries = 20;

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
                default:
                    return 1f;
            }
            return Keep + (1f - Keep) * d;
        }

        /// <summary>One shard's place in a sphere of <paramref name="radius"/> round the origin. Even draws exactly the
        /// three random numbers the field always drew.</summary>
        public static Vector3 Place(CytoplasmLayout layout, float radius)
        {
            float radius3 = radius * radius * radius;
            Vector3 p = Vector3.zero;
            int tries = layout == CytoplasmLayout.Even ? 1 : Tries;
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
