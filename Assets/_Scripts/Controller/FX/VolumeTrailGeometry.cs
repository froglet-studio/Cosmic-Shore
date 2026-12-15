using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The CPU half of <see cref="VolumeTrail"/>: turns a path of points (oldest first, head last), a
    /// width axis and a width at each point into a closed, prism-cut volume. Pure (no scene, no Unity
    /// lifetime), so every promise the look language asks of it is asserted by an edit-mode test
    /// (<c>VolumeTrailGeometryTests</c>) against exactly what the game builds, and mirrored line for
    /// line by <c>Tools/Build/look_kit/effect.py</c>'s <c>swept_volume</c> builder, which the flatness gate
    /// (<c>verify.py</c>) measures.
    ///
    /// <para><b>The section is a lozenge</b> (a diamond of four facets): its long diagonal lies along
    /// the width axis (for the Swordfish, down the blade), its short one, <c>depthRatio</c> of the long,
    /// across the path. Every facet faces diagonally, so from any view two of them face the camera at
    /// different angles and the fleet's facing two-tone draws a dark body and a bright face on the one
    /// streak (<c>.claude/skills/world-look/references/LOOK_LANGUAGE.md</c> rules 1 and 4). A view-aligned
    /// ribbon has one facet that always faces the lens, which is why it reads flat.</para>
    ///
    /// <para><b>Flat-shaded.</b> Every facet of every segment owns its four vertices and one normal, so a
    /// crease is a hard seam, never smoothed into a tube. The head is closed by a lozenge cap facing
    /// along the path; the tail closes itself because its width runs to zero (the caller puts a point
    /// there), so the volume TAPERS out instead of fading: nothing pops (rule 13) and it stays opaque.</para>
    /// </summary>
    public static class VolumeTrailGeometry
    {
        /// <summary>Corners in the lozenge section.</summary>
        public const int Sides = 4;

        /// <summary>Vertices <see cref="Build"/> can write for <paramref name="pointCount"/> points.</summary>
        public static int MaxVertices(int pointCount) => Mathf.Max(0, pointCount - 1) * Sides * 4 + 4;

        /// <summary>Indices <see cref="Build"/> can write for <paramref name="pointCount"/> points.</summary>
        public static int MaxIndices(int pointCount) => Mathf.Max(0, pointCount - 1) * Sides * 6 + 6;

        /// <summary>
        /// Build the volume into the caller's buffers (no allocation). <paramref name="points"/>,
        /// <paramref name="axes"/> and <paramref name="widths"/> hold <paramref name="count"/> entries,
        /// oldest first, the head last. Returns false (and zero counts) when there is nothing to draw:
        /// fewer than two points, or a path with no length.
        /// </summary>
        public static bool Build(Vector3[] points, Vector3[] axes, float[] widths, int count, float depthRatio,
                                 Vector3[] vertices, Vector3[] normals, int[] indices,
                                 out int vertexCount, out int indexCount)
        {
            vertexCount = 0;
            indexCount = 0;
            if (count < 2) return false;

            float length = 0f;
            for (int i = 1; i < count; i++) length += Vector3.Distance(points[i - 1], points[i]);
            if (length < 1e-4f) return false;

            for (int i = 0; i < count - 1; i++)
            {
                Section(points, axes, widths, count, i, depthRatio, out var a0, out var a1, out var a2, out var a3);
                Section(points, axes, widths, count, i + 1, depthRatio, out var b0, out var b1, out var b2, out var b3);
                Vector3 mid = 0.5f * (points[i] + points[i + 1]);
                Facet(a0, a1, b1, b0, mid, vertices, normals, indices, ref vertexCount, ref indexCount);
                Facet(a1, a2, b2, b1, mid, vertices, normals, indices, ref vertexCount, ref indexCount);
                Facet(a2, a3, b3, b2, mid, vertices, normals, indices, ref vertexCount, ref indexCount);
                Facet(a3, a0, b0, b3, mid, vertices, normals, indices, ref vertexCount, ref indexCount);
            }

            // The head cap: the head's own section, facing along the path.
            int h = count - 1;
            Section(points, axes, widths, count, h, depthRatio, out var c0, out var c1, out var c2, out var c3);
            Vector3 ahead = points[h] + Tangent(points, count, h);
            Facet(c0, c1, c2, c3, points[h] - (ahead - points[h]), vertices, normals, indices,
                  ref vertexCount, ref indexCount);
            return indexCount > 0;
        }

        /// <summary>The path's direction at point <paramref name="i"/> (a central difference).</summary>
        public static Vector3 Tangent(Vector3[] points, int count, int i)
        {
            Vector3 d = points[Mathf.Min(i + 1, count - 1)] - points[Mathf.Max(i - 1, 0)];
            if (d.sqrMagnitude > 1e-10f) return d.normalized;
            // A repeated point: walk out until the path moves.
            for (int k = 1; k < count; k++)
            {
                d = points[Mathf.Min(i + k, count - 1)] - points[Mathf.Max(i - k, 0)];
                if (d.sqrMagnitude > 1e-10f) return d.normalized;
            }
            return Vector3.forward;
        }

        /// <summary>
        /// The lozenge at point <paramref name="i"/>: corners 0 and 2 on the width axis (kept square to
        /// the path), corners 1 and 3 on the depth axis (across both).
        /// </summary>
        static void Section(Vector3[] points, Vector3[] axes, float[] widths, int count, int i, float depthRatio,
                            out Vector3 c0, out Vector3 c1, out Vector3 c2, out Vector3 c3)
        {
            Vector3 t = Tangent(points, count, i);
            Vector3 w = axes[i] - Vector3.Dot(axes[i], t) * t;
            if (w.sqrMagnitude < 1e-8f)
            {
                // The width axis lies along the path (a thrust straight down the blade): any square axis serves.
                w = Vector3.Cross(t, Mathf.Abs(t.y) < 0.9f ? Vector3.up : Vector3.right);
            }
            w.Normalize();
            Vector3 n = Vector3.Cross(t, w);
            float hw = 0.5f * Mathf.Max(0f, widths[i]);
            float hd = hw * depthRatio;
            Vector3 p = points[i];
            c0 = p + w * hw;
            c1 = p + n * hd;
            c2 = p - w * hw;
            c3 = p - n * hd;
        }

        /// <summary>
        /// One flat facet (a quad, two triangles) with its own four vertices and one normal, wound so the
        /// normal points away from <paramref name="inside"/> and Unity's clockwise front face is the outside.
        /// A degenerate facet (zero width at the tail) is skipped.
        /// </summary>
        static void Facet(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 inside,
                          Vector3[] vertices, Vector3[] normals, int[] indices, ref int vc, ref int ic)
        {
            Vector3 n = Vector3.Cross(b - a, c - a) + Vector3.Cross(c - a, d - a);
            if (n.sqrMagnitude < 1e-12f) return;
            Vector3 centre = 0.25f * (a + b + c + d);
            bool flip = Vector3.Dot(n, centre - inside) < 0f;
            n = flip ? -n.normalized : n.normalized;

            vertices[vc] = a; vertices[vc + 1] = b; vertices[vc + 2] = c; vertices[vc + 3] = d;
            normals[vc] = n; normals[vc + 1] = n; normals[vc + 2] = n; normals[vc + 3] = n;
            if (!flip)
            {
                indices[ic] = vc; indices[ic + 1] = vc + 1; indices[ic + 2] = vc + 2;
                indices[ic + 3] = vc; indices[ic + 4] = vc + 2; indices[ic + 5] = vc + 3;
            }
            else
            {
                indices[ic] = vc; indices[ic + 1] = vc + 2; indices[ic + 2] = vc + 1;
                indices[ic + 3] = vc; indices[ic + 4] = vc + 3; indices[ic + 5] = vc + 2;
            }
            vc += 4;
            ic += 6;
        }
    }
}
