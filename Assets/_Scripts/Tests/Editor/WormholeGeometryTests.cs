#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The maths a wormhole's illusion rests on (<see cref="WormholeGeometry"/>). Every rule here has
    /// a visible failure if it drifts: a transit that lurches, a pilot bounced straight back out of
    /// the mouth they arrived in, a far ship missing from the window, or a panorama whose six faces
    /// do not meet.
    ///
    /// <para>The panorama tests are the contract between three places that each hold one half of it:
    /// the face camera's pose (<see cref="WormholeGeometry.FaceRotation"/>), the C# face lookup
    /// (<see cref="WormholeGeometry.FaceOf"/> / <see cref="WormholeGeometry.FaceUV"/>), and
    /// <c>Wormhole.shader</c>'s <c>SamplePanorama</c>, which is the same table written out. A camera
    /// posed by FaceRotation must see a direction exactly where FaceUV says it is.</para>
    /// </summary>
    public class WormholeGeometryTests
    {
        static readonly Vector3 A = new(0f, 0f, 620f);
        static readonly Vector3 B = new(-700f, 450f, -480f);
        const float R = 70f;

        [Test]
        public void Through_IsAPureTranslation()
        {
            var p = A + new Vector3(12f, -30f, 55f);
            var q = WormholeGeometry.Through(p, A, B);
            Assert.That(Vector3.Distance(q - B, p - A), Is.LessThan(1e-3f),
                "a point must sit at the same offset from the far mouth as from the near one");
        }

        [Test]
        public void SegmentEntersBall_FromOutsideIntoTheBall()
        {
            var from = A + Vector3.forward * (R + 5f);
            var to = A + Vector3.forward * (R - 5f);
            Assert.IsTrue(WormholeGeometry.SegmentEntersBall(from, to, A, R));
        }

        [Test]
        public void SegmentEntersBall_NeverForAStepThatStartsInside()
        {
            // A pilot just carried into the far mouth must fly out before it can take them back.
            var from = A + Vector3.forward * (R - 20f);
            var to = A + Vector3.forward * (R - 10f);
            Assert.IsFalse(WormholeGeometry.SegmentEntersBall(from, to, A, R));
            Assert.IsFalse(WormholeGeometry.SegmentEntersBall(to, A + Vector3.forward * (R + 10f), A, R),
                "flying OUT of a mouth is not entering it");
        }

        [Test]
        public void SegmentEntersBall_AStepThatPassesClean_Through_Counts()
        {
            // A fast frame can carry a ship across the whole ball; it still went through.
            var from = A + Vector3.left * (R + 10f);
            var to = A + Vector3.right * (R + 10f);
            Assert.IsTrue(WormholeGeometry.SegmentEntersBall(from, to, A, R));
        }

        [Test]
        public void SegmentEntersBall_AMissIsAMiss()
        {
            var from = A + new Vector3(-200f, R + 1f, 0f);
            var to = A + new Vector3(200f, R + 1f, 0f);
            Assert.IsFalse(WormholeGeometry.SegmentEntersBall(from, to, A, R));
        }

        [Test]
        public void NearestSurfacePoint_LiesOnTheSphere()
        {
            var p = WormholeGeometry.NearestSurfacePoint(A + new Vector3(3f, 4f, 0f) * 40f, A, R);
            Assert.That(Mathf.Abs(Vector3.Distance(p, A) - R), Is.LessThan(1e-3f));
            Assert.That(Vector3.Dot((p - A).normalized, new Vector3(0.6f, 0.8f, 0f)), Is.GreaterThan(0.9999f));
        }

        [Test]
        public void NearCapPlane_KeepsTheWholeFarBall()
        {
            // The window must show anything inside the far ball - that is where a ship is the
            // instant after a transit - so every point of the ball is on the kept side.
            var eye = B + new Vector3(150f, -40f, 300f);
            Assert.IsTrue(WormholeGeometry.TryNearCapPlane(eye, B, R, out var n, out var point));
            Assert.That(Mathf.Abs(Vector3.Distance(point, B) - R), Is.LessThan(1e-3f), "tangent to the ball");
            Assert.That(Vector3.Dot(n, point - eye), Is.GreaterThan(0f), "normal points away from the eye");

            var rng = new System.Random(7);
            for (int i = 0; i < 500; i++)
            {
                var dir = new Vector3((float)rng.NextDouble() - 0.5f, (float)rng.NextDouble() - 0.5f,
                                      (float)rng.NextDouble() - 0.5f).normalized;
                var x = B + dir * (R * (float)rng.NextDouble());
                Assert.That(Vector3.Dot(n, x - point), Is.GreaterThanOrEqualTo(-1e-3f));
            }
        }

        [Test]
        public void NearCapPlane_NoneForAnEyeInsideTheBall()
        {
            Assert.IsFalse(WormholeGeometry.TryNearCapPlane(B + Vector3.up * (R * 0.5f), B, R, out _, out _));
        }

        [Test]
        public void Crop_MapsTheFootprintOntoTheWholeTarget()
        {
            var p = Matrix4x4.Perspective(60f, 16f / 9f, 0.3f, 5000f);
            var fp = Rect.MinMaxRect(0.2f, 0.3f, 0.5f, 0.9f);
            var c = WormholeGeometry.Crop(p, fp);

            // A view-space point that lands at the footprint's min corner (viewport 0.2, 0.3)
            // under the original projection must land at NDC (-1, -1) under the cropped one.
            var ndcMin = new Vector2(fp.xMin * 2f - 1f, fp.yMin * 2f - 1f);
            float z = -40f;
            var vx = ndcMin.x * -z / p.m00;
            var vy = ndcMin.y * -z / p.m11;
            var clip = c * new Vector4(vx, vy, z, 1f);
            Assert.That(clip.x / clip.w, Is.EqualTo(-1f).Within(1e-3f));
            Assert.That(clip.y / clip.w, Is.EqualTo(-1f).Within(1e-3f));

            Assert.That((WormholeGeometry.Crop(p, new Rect(0f, 0f, 1f, 1f)).GetRow(0) - p.GetRow(0)).magnitude,
                        Is.LessThan(1e-5f), "the whole viewport is the identity crop");
        }

        [Test]
        public void Panorama_EachFaceCameraLooksDownItsOwnFace()
        {
            for (int face = 0; face < WormholeGeometry.FaceCount; face++)
            {
                var forward = WormholeGeometry.FaceRotation(face) * Vector3.forward;
                Assert.AreEqual(face, WormholeGeometry.FaceOf(forward), $"face {face}");
                var uv = WormholeGeometry.FaceUV(face, forward);
                Assert.That((uv - new Vector2(0.5f, 0.5f)).magnitude, Is.LessThan(1e-4f), $"face {face} centre");
            }
        }

        [Test]
        public void Panorama_FaceUV_IsWhereTheFaceCameraSeesTheDirection()
        {
            // The camera renders face f with rotation FaceRotation(f), +Z forward, x right, y up,
            // a 90° square frustum: a direction lands at (x/z, y/z) * 0.5 + 0.5 of its image.
            // FaceUV (and the shader) must agree for every direction, or the faces will not meet.
            var rng = new System.Random(11);
            for (int i = 0; i < 2000; i++)
            {
                var dir = new Vector3((float)rng.NextDouble() * 2f - 1f, (float)rng.NextDouble() * 2f - 1f,
                                      (float)rng.NextDouble() * 2f - 1f);
                if (dir.sqrMagnitude < 1e-4f) continue;
                dir.Normalize();

                int face = WormholeGeometry.FaceOf(dir);
                var local = Quaternion.Inverse(WormholeGeometry.FaceRotation(face)) * dir;
                Assert.That(local.z, Is.GreaterThan(0f), "the chosen face is in front of its camera");
                var seen = new Vector2(local.x / local.z * 0.5f + 0.5f, local.y / local.z * 0.5f + 0.5f);
                var uv = WormholeGeometry.FaceUV(face, dir);

                Assert.That((seen - uv).magnitude, Is.LessThan(1e-4f), $"dir {dir} face {face}");
                Assert.That(uv.x, Is.InRange(-1e-4f, 1f + 1e-4f));
                Assert.That(uv.y, Is.InRange(-1e-4f, 1f + 1e-4f));
            }
        }

        [Test]
        public void Parallax_AtAFarProxyIsTheViewDirection()
        {
            var rel = new Vector3(0f, 30f, -R);
            var view = new Vector3(0.2f, -0.1f, 1f).normalized;
            var dir = WormholeGeometry.ParallaxDirection(rel, view, 1e6f).normalized;
            Assert.That(Vector3.Dot(dir, view), Is.GreaterThan(0.99999f));
        }

        [Test]
        public void Parallax_EndsOnTheProxySphere()
        {
            var rel = new Vector3(10f, 30f, -60f);
            var view = new Vector3(0.3f, 0.1f, 1f).normalized;
            const float proxy = 600f;
            var end = WormholeGeometry.ParallaxDirection(rel, view, proxy);
            Assert.That(end.magnitude, Is.EqualTo(proxy).Within(0.01f));
            Assert.That(Vector3.Dot(end - rel, view), Is.GreaterThan(0f), "the ray runs forward, never back");
        }

        // Camera.CalculateObliqueMatrix written out (Lengyel), so the test needs no camera.
        static Matrix4x4 Oblique(Matrix4x4 p, Vector4 plane)
        {
            var q = new Vector4((Mathf.Sign(plane.x) + p.m02) / p.m00, (Mathf.Sign(plane.y) + p.m12) / p.m11,
                                -1f, (1f + p.m22) / p.m23);
            Vector4 row = plane * (2f / Vector4.Dot(plane, q));
            p.m20 = row.x; p.m21 = row.y; p.m22 = row.z + 1f; p.m23 = row.w;
            return p;
        }

        // The plane the mouth lays, in the space of a camera at the origin looking down -z.
        static Vector4 CapPlane(double degreesOffAxis)
        {
            double a = degreesOffAxis * System.Math.PI / 180.0;
            var centre = new Vector3((float)System.Math.Sin(a) * 400f, 0f, -(float)System.Math.Cos(a) * 400f);
            WormholeGeometry.TryNearCapPlane(Vector3.zero, centre, 30f, out var normal, out var point);
            return new Vector4(normal.x, normal.y, normal.z, -Vector3.Dot(point, normal));
        }

        static double FarCornerDenominator(Matrix4x4 m)
        {
            double vx = (-1f + m.m02) / m.m00, vy = (-1f + m.m12) / m.m11;
            return (m.m20 - m.m30) * vx + (m.m21 - m.m31) * vy - (m.m22 - m.m32);
        }

        [Test]
        public void FarCornersAreFinite_ForOrdinaryProjections()
        {
            var p = Matrix4x4.Perspective(60f, 16f / 9f, 0.3f, 12000f);
            Assert.That(WormholeGeometry.FarCornersAreFinite(p), Is.True);
            Assert.That(WormholeGeometry.FarCornersAreFinite(WormholeGeometry.Crop(p, new Rect(0.2f, 0.3f, 0.25f, 0.4f))), Is.True);
            Assert.That(WormholeGeometry.FarCornersAreFinite(Oblique(p, CapPlane(0))), Is.True, "a far mouth dead ahead");
        }

        [Test]
        public void FarCornersAreFinite_FiresOnlyAtTheTiltThatSendsACornerToInfinity()
        {
            // Ledger E-fcf50f15ac: "Screen position out of view frustum" from the exact view's render.
            var p = Matrix4x4.Perspective(60f, 16f / 9f, 0.3f, 12000f);
            double lo = -1, hi = -1;
            for (double a = 0.001; a < 80 && lo < 0; a += 0.001)
                if (FarCornerDenominator(Oblique(p, CapPlane(a))) * FarCornerDenominator(Oblique(p, CapPlane(a + 0.001))) < 0)
                { lo = a; hi = a + 0.001; }
            Assert.That(lo, Is.GreaterThan(0), "a tilt exists at which a far corner goes to infinity");

            for (int i = 0; i < 40; i++)
            {
                double mid = (lo + hi) / 2;
                if (FarCornerDenominator(Oblique(p, CapPlane(lo))) * FarCornerDenominator(Oblique(p, CapPlane(mid))) <= 0) hi = mid;
                else lo = mid;
            }
            Assert.That(WormholeGeometry.FarCornersAreFinite(Oblique(p, CapPlane(lo))), Is.False, "fires at that tilt");
            Assert.That(WormholeGeometry.FarCornersAreFinite(Oblique(p, CapPlane(lo + 0.5))), Is.True, "quiet half a degree past it");
            Assert.That(WormholeGeometry.FarCornersAreFinite(Oblique(p, CapPlane(lo * 0.5))), Is.True, "quiet at half the tilt");
        }

        // Where the bottom-left corner's ray meets the surface of clip depth 0.95, the one Unity
        // unprojects at: zero means never.
        static double UnprojectDenominator(Matrix4x4 m) =>
            FarCornerDenominator(m) + (1.0 - WormholeGeometry.UnprojectClipDepth);

        static readonly Matrix4x4 SomeView =
            Matrix4x4.TRS(new Vector3(310f, -45f, 780f), Quaternion.Euler(12f, 140f, 5f), Vector3.one).inverse;

        [Test]
        public void CornersUnproject_ForOrdinaryProjections()
        {
            var p = Matrix4x4.Perspective(60f, 16f / 9f, 0.3f, 12000f);
            Assert.That(WormholeGeometry.CornersUnproject(p, Matrix4x4.identity), Is.True);
            Assert.That(WormholeGeometry.CornersUnproject(p, SomeView), Is.True);
            Assert.That(WormholeGeometry.CornersUnproject(WormholeGeometry.Crop(p, new Rect(0.2f, 0.3f, 0.25f, 0.4f)), SomeView), Is.True);
            Assert.That(WormholeGeometry.CornersUnproject(Oblique(p, CapPlane(0)), SomeView), Is.True, "a far mouth dead ahead");
            Assert.That(WormholeGeometry.CornersUnproject(Matrix4x4.zero, SomeView), Is.False, "no projection at all");
        }

        [Test]
        public void CornersUnproject_FiresAtTheTiltUnityFailsAt_WhichTheFarCornerCheckMisses()
        {
            // Ledger E-fcf50f15ac, seen again behind FarCornersAreFinite: Unity unprojects at clip
            // depth 0.95, not at the far plane, and that surface runs off at a different tilt.
            var p = Matrix4x4.Perspective(60f, 16f / 9f, 0.3f, 12000f);
            double lo = -1, hi = -1;
            for (double a = 0.001; a < 80 && lo < 0; a += 0.001)
                if (UnprojectDenominator(Oblique(p, CapPlane(a))) * UnprojectDenominator(Oblique(p, CapPlane(a + 0.001))) < 0)
                { lo = a; hi = a + 0.001; }
            Assert.That(lo, Is.GreaterThan(0), "a tilt exists at which a corner cannot be unprojected");

            for (int i = 0; i < 40; i++)
            {
                double mid = (lo + hi) / 2;
                if (UnprojectDenominator(Oblique(p, CapPlane(lo))) * UnprojectDenominator(Oblique(p, CapPlane(mid))) <= 0) hi = mid;
                else lo = mid;
            }
            Assert.That(WormholeGeometry.CornersUnproject(Oblique(p, CapPlane(lo)), Matrix4x4.identity), Is.False, "fires at that tilt");
            Assert.That(WormholeGeometry.FarCornersAreFinite(Oblique(p, CapPlane(lo))), Is.True, "the far-corner check is quiet there");
            Assert.That(WormholeGeometry.CornersUnproject(Oblique(p, CapPlane(lo + 0.5)), Matrix4x4.identity), Is.True, "quiet half a degree past it");
            Assert.That(WormholeGeometry.CornersUnproject(Oblique(p, CapPlane(lo * 0.5)), Matrix4x4.identity), Is.True, "quiet at half the tilt");
        }

        [Test]
        public void Clearance_NeverBelowTheFloor_AndGrowsWithTheNearClip()
        {
            Assert.That(WormholeGeometry.Clearance(0.01f), Is.EqualTo(WormholeGeometry.MinClearance));
            Assert.That(WormholeGeometry.Clearance(1f), Is.GreaterThan(WormholeGeometry.Clearance(0.3f)));
            Assert.That(WormholeGeometry.Clearance(1f), Is.GreaterThan(1f), "beyond the near clip itself");
        }
    }
}
#endif
