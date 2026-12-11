using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The reticle's wireframe (<see cref="SolitonTunnelView"/>) reads each bridge ring's centre and frame once
    /// (<see cref="SolitonTunnelView.Tube.Ring"/>) instead of once per spindle end (<see cref="SolitonTunnelView.Tube.Surf"/>).
    /// The points must be the very same floats, so the drawn reticle is unchanged.
    /// </summary>
    [TestFixture]
    public class SolitonTunnelViewTests
    {
        [TestCase(196f, 1.2f, 0.6f)]
        [TestCase(420f, 2.4f, 0.3f)]
        [TestCase(90f, 0f, 0.5f)]   // straight: no bend
        public void RingPoints_AreSurfsPoints_Exactly(float L, float theta, float e)
        {
            var path = new SolitonTunnelShapeMath.Conic(L, theta, e);
            var a0 = new Vector3(3f, -7f, 12f);
            var t0 = new Vector3(0.6f, 0.0f, 0.8f);
            var side = Vector3.Cross(t0, Vector3.up).normalized;
            var tube = SolitonTunnelView.Tube.Conic(a0, t0, side, path, 4f, 10f, 0.1f * L, 0.9f * L);
            const int rings = 36, spindles = 21, ribs = 5;
            for (int i = 0; i < rings; i++)
            {
                float s = SolitonTunnelShapeMath.BridgeRingS(L, i, rings);
                float r = tube.Radius(s);
                var ring = tube.Ring(s, r);
                for (int j = 0; j <= spindles; j++)
                {
                    float phi = j / (float)spindles * Mathf.PI * 2f;
                    Assert.AreEqual(tube.Surf(s, phi, r, out _), ring.On(phi), $"ring {i} point {j}");
                }
                for (int k = 0; k < ribs; k++)
                {
                    float phi = (k + 0.5f) / ribs * Mathf.PI * 2f;
                    Assert.AreEqual(tube.Surf(s, phi, tube.Radius(s), out _), ring.On(phi), $"ring {i} rib {k}");
                }
            }
        }
    }
}
