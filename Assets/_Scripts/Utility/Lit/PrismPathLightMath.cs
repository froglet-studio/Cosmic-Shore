using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The pure half of <see cref="PrismPathLight"/>: turns a predicted ride into the point list and chunk
    /// spheres the shader reads (<c>PrismDestructionSight.hlsl</c>, PrismPathFaceFill). No Unity calls, so the
    /// edit-mode tests and the out-of-Unity harness run it as it ships.
    /// </summary>
    public static class PrismPathLightMath
    {
        /// <summary>Mirrors <c>PRISM_PATH_POINTS</c>: change both together, the shader's array is this long.</summary>
        public const int Points = 128;

        /// <summary>Mirrors <c>PRISM_PATH_CHUNK</c>: path points per chunk sphere.</summary>
        public const int Chunk = 8;

        /// <summary>Mirrors <c>PRISM_PATH_CHUNKS</c>: Points / Chunk.</summary>
        public const int Chunks = Points / Chunk;

        /// <summary>
        /// Resamples <paramref name="path"/>[0..count) evenly by arc length into at most <see cref="Points"/>
        /// points, so a long ride keeps the same detail everywhere (a helix round a rail stays a helix). w is how
        /// bright the path is there: 1 at the hull, 1 - <paramref name="fade"/> at the far end. Returns the point
        /// count written; 0 for a path too short to light anything.
        /// </summary>
        public static int Resample(Vector3[] path, int count, float fade, Vector4[] into)
        {
            if (path == null || into == null || count < 2) return 0;
            float total = 0f;
            for (int i = 1; i < count; i++) total += (path[i] - path[i - 1]).magnitude;
            if (total <= 1e-4f) return 0;

            int n = Mathf.Min(Mathf.Min(Points, into.Length), count);
            if (n < 2) return 0;
            fade = Mathf.Clamp01(fade);

            int seg = 1;
            float segStart = 0f, segLen = (path[1] - path[0]).magnitude;
            for (int k = 0; k < n; k++)
            {
                float s = total * k / (n - 1);
                while (seg < count - 1 && segStart + segLen < s)
                {
                    segStart += segLen;
                    seg++;
                    segLen = (path[seg] - path[seg - 1]).magnitude;
                }
                float u = segLen > 1e-6f ? Mathf.Clamp01((s - segStart) / segLen) : 1f;
                Vector3 p = path[seg - 1] + (path[seg] - path[seg - 1]) * u;
                into[k] = new Vector4(p.x, p.y, p.z, 1f - fade * (s / total));
            }
            return n;
        }

        /// <summary>
        /// One bounding sphere per <see cref="Chunk"/> path segments: chunk c covers points c*Chunk .. c*Chunk +
        /// Chunk (the next chunk's first point included, so every segment sits whole in one sphere). The rest of
        /// <paramref name="chunks"/> is zeroed. Returns the chunk count.
        /// </summary>
        public static int BuildChunks(Vector4[] points, int count, Vector4[] chunks)
        {
            int written = 0;
            for (int c = 0; c < chunks.Length; c++)
            {
                int a0 = c * Chunk;
                if (a0 >= count - 1)
                {
                    chunks[c] = Vector4.zero;
                    continue;
                }
                int a1 = Mathf.Min(a0 + Chunk, count - 1);
                Vector3 centre = Vector3.zero;
                for (int i = a0; i <= a1; i++) centre += (Vector3)points[i];
                centre /= a1 - a0 + 1;
                float r = 0f;
                for (int i = a0; i <= a1; i++) r = Mathf.Max(r, ((Vector3)points[i] - centre).magnitude);
                chunks[c] = new Vector4(centre.x, centre.y, centre.z, r);
                written++;
            }
            return written;
        }

        /// <summary>
        /// Prisms crossed between two block indices of one ribbon: the shorter way round on a loop, so a wrap
        /// from the last block to the first counts as one.
        /// </summary>
        public static int IndexSteps(int from, int to, int blockCount, bool loop)
        {
            int d = to >= from ? to - from : from - to;
            if (loop && blockCount > 0) d = Mathf.Min(d, blockCount - d);
            return d;
        }
    }
}
