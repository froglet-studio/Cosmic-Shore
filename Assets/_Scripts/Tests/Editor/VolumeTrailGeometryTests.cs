#if UNITY_EDITOR
using System.IO;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The CPU half of the streak drawn as a volume (<see cref="VolumeTrailGeometry"/>, world-look R2, the
    /// Swordfish's blade tracers): the promises the look language asks of it, against exactly what the game
    /// builds. Tools/Build/look_kit/verify.py measures the same geometry through effect.py's mirror.
    /// </summary>
    public class VolumeTrailGeometryTests
    {
        const int Count = 6;

        static void Arc(out Vector3[] points, out Vector3[] axes, out float[] widths, float headWidth = 1.2f)
        {
            // An arc swept by a point 40 u out on a blade swinging about +Y, oldest first; the tail at width 0.
            points = new Vector3[Count];
            axes = new Vector3[Count];
            widths = new float[Count];
            for (int i = 0; i < Count; i++)
            {
                float a = Mathf.Deg2Rad * (10f * i);
                points[i] = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * 40f;
                axes[i] = points[i].normalized;                 // the width axis runs down the blade
                widths[i] = headWidth * i / (Count - 1f);      // 0 at the tail, the head width at the head
            }
        }

        static void Build(Vector3[] p, Vector3[] a, float[] w, float depthRatio,
                          out Vector3[] v, out Vector3[] n, out int[] idx, out int vc, out int ic)
        {
            v = new Vector3[VolumeTrailGeometry.MaxVertices(p.Length)];
            n = new Vector3[v.Length];
            idx = new int[VolumeTrailGeometry.MaxIndices(p.Length)];
            Assert.IsTrue(VolumeTrailGeometry.Build(p, a, w, p.Length, depthRatio, v, n, idx, out vc, out ic));
        }

        [Test]
        public void Volume_HasDepth_NotARibbon()
        {
            Arc(out var p, out var a, out var w);
            Build(p, a, w, 0.55f, out var v, out _, out _, out int vc, out _);

            // At the head, the section's extent across the swing plane (Y) against its extent down the blade.
            Vector3 head = p[Count - 1];
            float alongBlade = 0f, across = 0f;
            for (int i = 0; i < vc; i++)
            {
                if ((v[i] - head).magnitude > 1.0f) continue;
                alongBlade = Mathf.Max(alongBlade, Mathf.Abs(Vector3.Dot(v[i] - head, a[Count - 1])));
                across = Mathf.Max(across, Mathf.Abs(v[i].y - head.y));
            }
            Assert.That(alongBlade, Is.EqualTo(0.6f).Within(1e-3f), "half the head width lies down the blade");
            Assert.That(across / alongBlade, Is.EqualTo(0.55f).Within(1e-3f), "the depth is depthRatio of the width");
        }

        [Test]
        public void Facets_AreFlatShaded_AndFaceOutward()
        {
            Arc(out var p, out var a, out var w);
            Build(p, a, w, 0.55f, out var v, out var n, out var idx, out _, out int ic);

            var directions = new System.Collections.Generic.HashSet<Vector3Int>();
            for (int t = 0; t < ic; t += 3)
            {
                Vector3 va = v[idx[t]], vb = v[idx[t + 1]], vcn = v[idx[t + 2]];
                Vector3 normal = n[idx[t]];
                Assert.AreEqual(normal, n[idx[t + 1]], "one normal per facet: a hard seam, never smoothed");
                Assert.AreEqual(normal, n[idx[t + 2]]);
                // Unity's front face is clockwise: Cross(b - a, c - a) points out of the front. (The tail's
                // segment closes to a point, so one triangle of each of its quads has no area.)
                Vector3 cross = Vector3.Cross(vb - va, vcn - va);
                if (cross.sqrMagnitude < 1e-12f) continue;
                Assert.Greater(Vector3.Dot(cross, normal), 0f, "wound to face outward");
                // Outward: away from the path (the facet's centre sits off the axis on the normal's side).
                Vector3 centre = (va + vb + vcn) / 3f;
                Assert.Greater(Vector3.Dot(centre - ClosestOnPath(p, centre), normal), -1e-4f, "faces away from the path");
                directions.Add(Vector3Int.RoundToInt(normal * 20f));
            }
            Assert.GreaterOrEqual(directions.Count, 6, "a faceted volume, not a slab");
        }

        [Test]
        public void Tail_TapersToNothing()
        {
            Arc(out var p, out var a, out var w);
            Build(p, a, w, 0.55f, out var v, out _, out _, out int vc, out _);
            // Every vertex near the tail IS the tail point: it closes to a point (nothing pops, it tapers out).
            int near = 0;
            for (int i = 0; i < vc; i++)
            {
                if ((v[i] - p[0]).magnitude >= 3f) continue;
                near++;
                Assert.Less(Vector3.Distance(v[i], p[0]), 1e-4f);
            }
            Assert.Greater(near, 0, "the tail is part of the volume");
        }

        [Test]
        public void Still_DrawsNothing()
        {
            var p = new Vector3[3];
            var a = new[] { Vector3.up, Vector3.up, Vector3.up };
            var w = new[] { 0f, 1f, 1f };
            var v = new Vector3[VolumeTrailGeometry.MaxVertices(3)];
            var n = new Vector3[v.Length];
            var idx = new int[VolumeTrailGeometry.MaxIndices(3)];
            Assert.IsFalse(VolumeTrailGeometry.Build(p, a, w, 3, 0.55f, v, n, idx, out _, out int ic));
            Assert.AreEqual(0, ic);
        }

        [Test]
        public void WidthAxisAlongThePath_StillBuildsAVolume()
        {
            // A thrust straight down the blade: the width axis lies along the path.
            var p = new[] { Vector3.zero, Vector3.forward * 5f, Vector3.forward * 10f };
            var a = new[] { Vector3.forward, Vector3.forward, Vector3.forward };
            var w = new[] { 0f, 1f, 1.2f };
            Build(p, a, w, 0.55f, out _, out var n, out _, out int vc, out _);
            for (int i = 0; i < vc; i++) Assert.IsFalse(float.IsNaN(n[i].x), "no NaN normal");
        }

        [Test]
        public void SwordfishPrefab_BladeTracersAreVolumes()
        {
            string prefab = File.ReadAllText("Assets/_Prefabs/Spacevessels/Swordfish.prefab");
            string guid = File.ReadAllLines("Assets/_Scripts/Controller/FX/VolumeTrail.cs.meta")[1].Substring(6).Trim();
            int volumes = 0;
            foreach (string block in prefab.Split(new[] { "--- !u!" }, System.StringSplitOptions.None))
                if (block.Contains("guid: " + guid)) volumes++;
            Assert.AreEqual(5, volumes, "the five blade tracers are VolumeTrails");
            Assert.IsFalse(prefab.Contains("m_Name: RhinoSwordBladeTracer0\n") && prefab.Contains("--- !u!96 &53000000000011"),
                           "no blade tracer is a TrailRenderer any more");
        }

        static Vector3 ClosestOnPath(Vector3[] path, Vector3 x)
        {
            Vector3 best = path[0];
            float bestD = float.MaxValue;
            for (int i = 0; i < path.Length - 1; i++)
            {
                Vector3 d = path[i + 1] - path[i];
                float u = Mathf.Clamp01(Vector3.Dot(x - path[i], d) / d.sqrMagnitude);
                Vector3 q = path[i] + u * d;
                float dist = (x - q).sqrMagnitude;
                if (dist < bestD) { bestD = dist; best = q; }
            }
            return best;
        }
    }
}
#endif
