using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The shared mesh a shield FOLDS on (Docs/PRISM_ANIMATION.md §5 B4b): a settled shield
    /// and the prism's own box in one mesh, so the existing shield morph stamp
    /// (<c>PrismShieldMorph_float</c>) can run the shield back down into the prism in place.
    /// No second entity, no debris, and no change to any shader.
    ///
    /// <para>The morph scales every vertex toward the point in TEXCOORD1 by one factor
    /// <c>s</c>: <c>p = centroid + s * (position - centroid)</c>. The shield's faces are
    /// copied as authored, so they are whole at s = 1 and gone at s = 0. The box's faces are
    /// authored the other way round: POSITION holds the face's centre and TEXCOORD1 holds
    /// the true corner, so <c>p = corner + s * (centre - corner)</c> is the true box at
    /// s = 0 and a point at s = 1. One stamp therefore closes the shield and opens the box
    /// together.</para>
    ///
    /// <list type="bullet">
    /// <item>UNSTAMPED it is the settled shield exactly (the box faces have no area), so
    /// swapping a settled shield onto it cannot be seen.</item>
    /// <item>Stamped with <c>ShieldMorphShatter</c> and no offset, s runs 1 to 0 and HOLDS
    /// at 0, which is the prism's own box: the unit cube of
    /// <see cref="HighPolyPrismMesh.HalfExtent"/> with the same normals, tangents and face
    /// UVs <see cref="HighPolyPrismMesh"/> gives it. Swapping back to the prism's own mesh
    /// from there cannot be seen either.</item>
    /// </list>
    ///
    /// SHARED and cached per shield mesh: every same-size strut folds in one instanced batch.
    /// Never mutate what <see cref="Get"/> returns.
    /// </summary>
    public static class PrismFoldMesh
    {
        /// <summary>Vertices the box half adds: four corners on each of six faces.</summary>
        public const int BoxVertexCount = 24;

        static readonly Dictionary<Mesh, Mesh> s_cache = new();

        /// <summary>
        /// The fold mesh for a settled shield mesh (one made by
        /// <see cref="OctahedronMeshGenerator.GetSharedShieldMesh"/>), or null if that mesh
        /// carries no face centroids to fold on.
        /// </summary>
        public static Mesh Get(Mesh shieldMesh)
        {
            if (shieldMesh == null) return null;
            if (s_cache.TryGetValue(shieldMesh, out var mesh) && mesh != null)
                return mesh;

            mesh = new Mesh { name = $"{shieldMesh.name}_Fold" };
            if (!Populate(mesh, shieldMesh))
            {
                DestroyUnused(mesh);
                return null;
            }
            s_cache[shieldMesh] = mesh;
            return mesh;
        }

        /// <summary>True for a mesh <see cref="Get"/> made. Identity, never shape.</summary>
        public static bool IsFold(Mesh mesh)
        {
            if (mesh == null) return false;
            foreach (var kv in s_cache)
                if (ReferenceEquals(kv.Value, mesh))
                    return true;
            return false;
        }

        /// <summary>
        /// Rewrites <paramref name="mesh"/> as <paramref name="shieldMesh"/> followed by the
        /// inverted box. False, with the mesh untouched, when the shield mesh has no
        /// TEXCOORD1 centroids. Called once per shield mesh (the cache), never per frame.
        /// </summary>
        public static bool Populate(Mesh mesh, Mesh shieldMesh)
        {
            if (mesh == null || shieldMesh == null) return false;

            int shieldCount = shieldMesh.vertexCount;
            var shieldCentroids = new List<Vector3>(shieldCount);
            shieldMesh.GetUVs(OctahedronMeshGenerator.FaceCentroidUVChannel, shieldCentroids);
            if (shieldCount == 0 || shieldCentroids.Count != shieldCount) return false;

            var shieldUVs = new List<Vector2>(shieldCount);
            shieldMesh.GetUVs(OctahedronMeshGenerator.ErosionUVChannel, shieldUVs);
            var shieldVerts = shieldMesh.vertices;
            var shieldNorms = shieldMesh.normals;
            var shieldTangents = shieldMesh.tangents;
            var shieldTris = shieldMesh.triangles;

            int vertCount = shieldCount + BoxVertexCount;
            var verts = new Vector3[vertCount];
            var norms = new Vector3[vertCount];
            var tangents = new Vector4[vertCount];
            var uvs = new List<Vector2>(vertCount);
            var cents = new List<Vector3>(vertCount);
            var tris = new int[shieldTris.Length + 36];

            for (int i = 0; i < shieldCount; i++)
            {
                verts[i] = shieldVerts[i];
                norms[i] = i < shieldNorms.Length ? shieldNorms[i] : Vector3.up;
                tangents[i] = i < shieldTangents.Length ? shieldTangents[i] : new Vector4(1f, 0f, 0f, -1f);
                uvs.Add(i < shieldUVs.Count ? shieldUVs[i] : Vector2.zero);
                cents.Add(shieldCentroids[i]);
            }
            shieldTris.CopyTo(tris, 0);

            // The box, face for face as HighPolyPrismMesh lays it out, with POSITION and the
            // TEXCOORD1 point exchanged (see the class summary).
            const float h = HighPolyPrismMesh.HalfExtent;
            int vi = shieldCount;
            int ti = shieldTris.Length;
            for (int f = 0; f < 6; f++)
            {
                Vector3 nrm = HighPolyPrismMesh.FaceNormals[f];
                Vector3 u = HighPolyPrismMesh.FaceU[f];
                Vector3 v = HighPolyPrismMesh.FaceV[f];
                Vector3 centre = nrm * h;
                int v00 = vi;

                for (int j = 0; j <= 1; j++)
                for (int i = 0; i <= 1; i++)
                {
                    verts[vi] = centre;
                    norms[vi] = nrm;
                    tangents[vi] = new Vector4(u.x, u.y, u.z, -1f);
                    uvs.Add(new Vector2(i, j));
                    cents.Add(centre + u * ((i - 0.5f) * 2f * h) + v * ((j - 0.5f) * 2f * h));
                    vi++;
                }

                int v10 = v00 + 1, v01 = v00 + 2, v11 = v00 + 3;
                tris[ti++] = v00; tris[ti++] = v10; tris[ti++] = v11;
                tris[ti++] = v00; tris[ti++] = v11; tris[ti++] = v01;
            }

            // Culling must cover both shapes. POSITION alone would leave the box's corners out.
            var bounds = shieldMesh.bounds;
            bounds.Encapsulate(new Vector3(h, h, h));
            bounds.Encapsulate(new Vector3(-h, -h, -h));

            mesh.Clear();
            mesh.vertices = verts;
            mesh.normals = norms;
            mesh.triangles = tris;
            mesh.SetUVs(OctahedronMeshGenerator.ErosionUVChannel, uvs);
            mesh.SetUVs(OctahedronMeshGenerator.FaceCentroidUVChannel, cents);
            mesh.SetTangents(tangents);
            mesh.bounds = bounds;
            return true;
        }

        static void DestroyUnused(Mesh mesh)
        {
            if (Application.isPlaying) Object.Destroy(mesh);
            else Object.DestroyImmediate(mesh);
        }
    }
}
