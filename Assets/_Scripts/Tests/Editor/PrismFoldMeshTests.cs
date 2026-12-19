using System.Collections.Generic;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The mesh a quietly dropped shield folds on (Docs/PRISM_ANIMATION.md §5 B4b). Unstamped it
    /// must be the settled shield exactly and, with the shield morph run to its end in the
    /// shatter direction, the prism's own box exactly, because the entity is swapped onto it and
    /// off it at those two moments and neither swap may be seen. Geometry only: no scene, no prism.
    /// </summary>
    public class PrismFoldMeshTests
    {
        // PrismShieldMorph_float (PrismClockAnimation.hlsl), shatter direction, offset 0:
        // p = centroid + (1 - smoothstep(t)) * (position - centroid).
        static Vector3 Morph(Vector3 position, Vector3 centroid, float t)
        {
            float s = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t));
            return centroid + (1f - s) * (position - centroid);
        }

        static float Area(Vector3 a, Vector3 b, Vector3 c) => Vector3.Cross(b - a, c - a).magnitude * 0.5f;

        static readonly Vector3[] HalfExtents = { new(0.5f, 0.5f, 0.5f), new(0.5f, 0.5f, 2f) };

        static void Build(Vector3 halfExtents, out Mesh shield, out Mesh fold, out List<Vector3> centroids)
        {
            shield = OctahedronMeshGenerator.GetSharedShieldMesh(halfExtents);
            fold = PrismFoldMesh.Get(shield);
            Assert.IsNotNull(fold);
            centroids = new List<Vector3>();
            fold.GetUVs(OctahedronMeshGenerator.FaceCentroidUVChannel, centroids);
            Assert.AreEqual(fold.vertexCount, centroids.Count);
        }

        [Test]
        public void IsSharedPerShieldMeshAndKnownByIdentity()
        {
            foreach (var half in HalfExtents)
            {
                Build(half, out var shield, out var fold, out _);
                Assert.AreSame(fold, PrismFoldMesh.Get(shield));
                Assert.IsTrue(PrismFoldMesh.IsFold(fold));
                Assert.IsFalse(PrismFoldMesh.IsFold(shield));
                Assert.AreEqual(shield.vertexCount + PrismFoldMesh.BoxVertexCount, fold.vertexCount);
                Assert.AreEqual(shield.triangles.Length + 36, fold.triangles.Length);
            }
            Assert.IsNull(PrismFoldMesh.Get(null));
        }

        [Test]
        public void UnstampedItIsTheSettledShield()
        {
            foreach (var half in HalfExtents)
            {
                Build(half, out var shield, out var fold, out _);
                var shieldVerts = shield.vertices;
                var foldVerts = fold.vertices;
                var shieldTris = shield.triangles;
                var foldTris = fold.triangles;
                for (int i = 0; i < shieldVerts.Length; i++)
                    Assert.Less((foldVerts[i] - shieldVerts[i]).magnitude, 1e-6f);
                for (int i = 0; i < shieldTris.Length; i++)
                    Assert.AreEqual(shieldTris[i], foldTris[i]);
                for (int i = shieldTris.Length; i < foldTris.Length; i += 3)
                    Assert.Less(Area(foldVerts[foldTris[i]], foldVerts[foldTris[i + 1]], foldVerts[foldTris[i + 2]]), 1e-9f,
                        "an unstamped box face must have no area, or it would show inside the shield");
            }
        }

        [Test]
        public void FoldedItIsThePrismsOwnBox()
        {
            // The prism's own solid, as the cradle already swaps to it: the same corners, normals and face UVs.
            var box = HighPolyPrismMesh.Get(HighPolyPrismMesh.MinSubdivision);
            var boxVerts = box.vertices;
            var boxNorms = box.normals;
            var boxUVs = new List<Vector2>();
            box.GetUVs(HighPolyPrismMesh.FaceUVChannel, boxUVs);

            foreach (var half in HalfExtents)
            {
                Build(half, out var shield, out var fold, out var centroids);
                var verts = fold.vertices;
                var norms = fold.normals;
                var tris = fold.triangles;
                var uvs = new List<Vector2>();
                fold.GetUVs(OctahedronMeshGenerator.ErosionUVChannel, uvs);
                int shieldTris = shield.triangles.Length;

                var folded = new Vector3[verts.Length];
                for (int i = 0; i < verts.Length; i++) folded[i] = Morph(verts[i], centroids[i], 1f);

                for (int i = 0; i < shieldTris; i += 3)
                    Assert.Less(Area(folded[tris[i]], folded[tris[i + 1]], folded[tris[i + 2]]), 1e-9f,
                        "a folded shield face must have closed to a point");

                float area = 0f;
                for (int i = shieldTris; i < tris.Length; i += 3)
                {
                    Vector3 a = folded[tris[i]], b = folded[tris[i + 1]], c = folded[tris[i + 2]];
                    area += Area(a, b, c);
                    // Wound as the shipped box winds: the face normal, not its opposite.
                    Assert.Greater(Vector3.Dot(Vector3.Cross(b - a, c - a).normalized, norms[tris[i]]), 0.999f);
                }
                Assert.AreEqual(6f, area, 1e-4f, "the folded box is the unit cube");

                // Every folded box vertex is a corner the shipped box has, with that corner's normal and face UV.
                for (int i = shield.vertexCount; i < verts.Length; i++)
                {
                    bool found = false;
                    for (int k = 0; k < boxVerts.Length && !found; k++)
                        found = (boxVerts[k] - folded[i]).magnitude < 1e-5f
                             && (boxNorms[k] - norms[i]).magnitude < 1e-5f
                             && (boxUVs[k] - uvs[i]).magnitude < 1e-5f;
                    Assert.IsTrue(found, $"folded vertex {i} at {folded[i]} is not a vertex of the prism's own box");
                }
            }
        }

        [Test]
        public void BoundsHoldBothShapesThroughTheFold()
        {
            foreach (var half in HalfExtents)
            {
                Build(half, out _, out var fold, out var centroids);
                var verts = fold.vertices;
                var bounds = fold.bounds;
                bounds.Expand(1e-4f);
                for (float t = 0f; t <= 1f; t += 0.125f)
                for (int i = 0; i < verts.Length; i++)
                    Assert.IsTrue(bounds.Contains(Morph(verts[i], centroids[i], t)),
                        $"vertex {i} leaves the bounds at t = {t}: the fold would be culled while on screen");
            }
        }
    }
}
