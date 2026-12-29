using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="PrismPathLightMath"/>: the predicted ride, turned into the point list and chunk spheres the path
    /// light's shader reads. The shader's own face test is checked over the shipped HLSL by
    /// <c>Tools/Shaders/verify_prism_sight_composition.py</c> (property 7).
    /// </summary>
    [TestFixture]
    public class PrismPathLightMathTests
    {
        const float Tol = 1e-3f;

        static Vector3[] Line(int count, float spacing)
        {
            var path = new Vector3[count];
            for (int i = 0; i < count; i++) path[i] = new Vector3(0f, 0f, i * spacing);
            return path;
        }

        [Test]
        public void Resample_ALongRide_IsCappedAtTheShaderLength_AndEvenlySpaced()
        {
            var path = Line(400, 1.5f);
            var into = new Vector4[PrismPathLightMath.Points];
            int n = PrismPathLightMath.Resample(path, path.Length, 0f, into);
            Assert.AreEqual(PrismPathLightMath.Points, n);
            float total = 399 * 1.5f, gap = total / (n - 1);
            for (int i = 1; i < n; i++) Assert.AreEqual(gap, into[i].z - into[i - 1].z, Tol);
            Assert.AreEqual(0f, into[0].z, Tol);
            Assert.AreEqual(total, into[n - 1].z, Tol);
        }

        [Test]
        public void Resample_DimsWithDistanceAhead()
        {
            var path = Line(10, 2f);
            var into = new Vector4[PrismPathLightMath.Points];
            int n = PrismPathLightMath.Resample(path, path.Length, 0.65f, into);
            Assert.AreEqual(10, n);
            Assert.AreEqual(1f, into[0].w, Tol);
            Assert.AreEqual(0.35f, into[n - 1].w, Tol);
            for (int i = 1; i < n; i++) Assert.Less(into[i].w, into[i - 1].w);
        }

        [Test]
        public void Resample_AParkedRide_LightsNothing()
        {
            var path = new[] { Vector3.one, Vector3.one, Vector3.one };
            Assert.AreEqual(0, PrismPathLightMath.Resample(path, 3, 0f, new Vector4[PrismPathLightMath.Points]));
            Assert.AreEqual(0, PrismPathLightMath.Resample(path, 1, 0f, new Vector4[PrismPathLightMath.Points]));
        }

        [Test]
        public void Resample_KeepsAHelixRoundARail()
        {
            // 100 rail prisms (6 u each), carved round the rail once every 30 u at radius 3: every resampled point
            // still sits on the helix, about as far from the rail's centre line as the ride does.
            const int count = 1201;
            var path = new Vector3[count];
            for (int i = 0; i < count; i++)
            {
                float z = i * 0.5f, a = z / 30f * 2f * Mathf.PI;
                path[i] = new Vector3(3f * Mathf.Cos(a), 3f * Mathf.Sin(a), z);
            }
            var into = new Vector4[PrismPathLightMath.Points];
            int n = PrismPathLightMath.Resample(path, count, 0f, into);
            for (int i = 0; i < n; i++)
            {
                float r = new Vector2(into[i].x, into[i].y).magnitude;
                Assert.AreEqual(3f, r, 0.05f, $"point {i}");
            }
        }

        [Test]
        public void Chunks_EncloseEverySegment_AndZeroTheRest()
        {
            var path = Line(30, 1f);
            var points = new Vector4[PrismPathLightMath.Points];
            int n = PrismPathLightMath.Resample(path, path.Length, 0f, points);
            var chunks = new Vector4[PrismPathLightMath.Chunks];
            int written = PrismPathLightMath.BuildChunks(points, n, chunks);
            Assert.AreEqual(4, written); // 29 segments, 8 a chunk
            for (int c = 0; c < written; c++)
            {
                var centre = (Vector3)chunks[c];
                int a0 = c * PrismPathLightMath.Chunk, a1 = Mathf.Min(a0 + PrismPathLightMath.Chunk, n - 1);
                for (int i = a0; i <= a1; i++)
                    Assert.LessOrEqual(((Vector3)points[i] - centre).magnitude, chunks[c].w + Tol);
            }
            for (int c = written; c < chunks.Length; c++) Assert.AreEqual(Vector4.zero, chunks[c]);
        }

        [Test]
        public void IndexSteps_CountsTheShortWayRoundALoop()
        {
            Assert.AreEqual(2, PrismPathLightMath.IndexSteps(5, 7, 40, false));
            Assert.AreEqual(1, PrismPathLightMath.IndexSteps(39, 0, 40, true));
            Assert.AreEqual(39, PrismPathLightMath.IndexSteps(39, 0, 40, false));
        }
    }
}
