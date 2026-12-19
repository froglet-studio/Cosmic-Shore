using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// World-look round R3 (2026-12-09): the Grizzly bomb's casing shell and braided comet, and the faceted wake the
    /// Orca missile's plume now shares. The shell's beats are <c>Tools/Build/look_kit/specs/grizzly_bomb_shell.json</c>
    /// (gated by <c>verify.py</c>); these hold the C# side to the same rules: twenty plates seated between the spikes,
    /// no beat that pops, a wake that is a closed outward volume and not a ribbon.
    /// </summary>
    [TestFixture]
    public class WorldLookR3Tests
    {
        [Test]
        public void ShellPlatesSitBetweenTheSpikes()
        {
            var plates = GrizzlyBombVisual.ShellAxes();
            var spikes = GrizzlyBombVisual.SpikeAxes();
            Assert.AreEqual(20, plates.Length, "the icosahedron has twenty faces");
            foreach (var p in plates)
            {
                Assert.AreEqual(1f, p.magnitude, 1e-4f);
                foreach (var s in spikes)
                    Assert.Greater(Vector3.Angle(p, s), 30f, "a face axis is ~37 deg from its nearest vertex: a plate on a spike would be speared");
            }
            for (int i = 0; i < plates.Length; i++)
                for (int j = i + 1; j < plates.Length; j++)
                    Assert.Greater(Vector3.Angle(plates[i], plates[j]), 40f, "two plates on one axis");
        }

        [Test]
        public void NoShellBeatPops()
        {
            var go = new GameObject("bomb");
            try
            {
                var v = go.AddComponent<GrizzlyBombVisual>();
                foreach (bool collapsing in new[] { false, true })
                {
                    v.ShellState(0f, collapsing, out float r0, out float s0);
                    v.ShellState(1f, collapsing, out float r1, out float s1);
                    Assert.AreEqual(0f, s0, 1e-5f, "a beat is born at nothing (LOOK_LANGUAGE rule 13)");
                    Assert.AreEqual(0f, s1, 1e-5f, "a beat ends at nothing (LOOK_LANGUAGE rule 13)");
                    Assert.AreNotEqual(r0, r1, "the shell moves: the beat is a displacement, not a blink");
                    for (int k = 0; k <= 20; k++)
                    {
                        v.ShellState(k / 20f, collapsing, out float r, out _);
                        Assert.Greater(r, 1.6f, "the shell stays outside the spikes' tips (bomb radii)");
                    }
                }
            }
            finally { Object.DestroyImmediate(go); }
        }

        [TestCase(1)]
        [TestCase(3)]
        public void WakeIsAClosedOutwardVolume(int strands)
        {
            var mesh = new Mesh();
            try
            {
                const int rings = 10, sides = 4;
                var wake = new FacetedWake(mesh, 32, sides, strands) { Seconds = 1f, Radius = 1f, Spacing = 0.5f, Profile = FacetedWakeProfile.Comet, BraidSpread = 0.5f };
                for (int i = 0; i < rings; i++) wake.Extend(new Vector3(0f, 0f, i), i * 0.05f);
                wake.Build(new Vector3(0f, 0f, rings), rings * 0.05f, Matrix4x4.identity);
                var verts = mesh.vertices;
                var tris = mesh.triangles;
                Assert.AreEqual(strands * rings * sides * 6, tris.Length, "every span of every strand has its own faces");
                int outward = 0, faces = 0;
                for (int t = 0; t < tris.Length; t += 3)
                {
                    Vector3 a = verts[tris[t]], b = verts[tris[t + 1]], c = verts[tris[t + 2]];
                    var n = Vector3.Cross(b - a, c - a);
                    if (n.sqrMagnitude < 1e-10f) continue;   // the comet's tail closes to a point
                    var centre = (a + b + c) / 3f;
                    faces++;
                    if (strands == 1 && Vector3.Dot(n, new Vector3(centre.x, centre.y, 0f)) > 0f) outward++;
                }
                Assert.Greater(faces, 0);
                if (strands == 1) Assert.AreEqual(faces, outward, "a single tube's faces all face away from its path");
            }
            finally { Object.DestroyImmediate(mesh); }
        }

        [Test]
        public void ProfilesStartAndEndWhereTheirNamesSay()
        {
            Assert.AreEqual(0f, FacetedWake.ProfileAt(FacetedWakeProfile.Plume, 0f), 1e-6f, "a plume is nothing at the nozzle");
            Assert.AreEqual(1f, FacetedWake.ProfileAt(FacetedWakeProfile.Plume, 0.5f), 1e-6f, "and widest at half its life");
            Assert.AreEqual(1f, FacetedWake.ProfileAt(FacetedWakeProfile.Comet, 0f), 1e-6f, "a comet is full at its head");
            Assert.AreEqual(0f, FacetedWake.ProfileAt(FacetedWakeProfile.Comet, 1f), 1e-6f, "and nothing at its tail");
        }
    }
}
