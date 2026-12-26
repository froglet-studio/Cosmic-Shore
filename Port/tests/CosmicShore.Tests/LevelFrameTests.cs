using System.Collections.Generic;
using Amoebius;
using CosmicShore.Engine;
using Xunit;

namespace CosmicShore.Tests
{
    /// <summary>How the film camera frames a level and the vessel in it (the Froglet Atlas's New picture button on a game's levels).</summary>
    public class LevelFrameTests
    {
        [Fact]
        public void AVesselIsFramedByHowFarItsOwnCameraFollows()
        {
            Assert.Equal(1f, LevelFrame.FitScale(17f), 3);     // the Squirrel, which every shot is framed for
            Assert.Equal(90f / 17f, LevelFrame.FitScale(90f), 3); // the Rhino
            Assert.Equal(1f, LevelFrame.FitScale(0f));         // a hull that does not say
        }

        [Fact]
        public void AnEntranceRisesFromTheNoseToATopShot()
        {
            var (start, _) = LevelFrame.Rise(0f, 180f, 9f);
            Assert.True(start.z > 0f && start.y < 0f);            // ahead of the nose, just under it
            Assert.InRange(start.magnitude, 2.9f, 3.1f);
            var (end, up) = LevelFrame.Rise(1f, 180f, 9f);
            Assert.InRange((end - Vector3.up * 9f).magnitude, 0f, 0.01f);
            Assert.InRange((up - Vector3.forward).magnitude, 0f, 0.01f);   // the nose at the top of the frame
            for (float t = 0f; t <= 1f; t += 0.05f)
            {
                var (off, over) = LevelFrame.Rise(t, 150f, 9f);
                Assert.InRange(Vector3.Dot(off.normalized, over), -0.001f, 0.001f);   // never looks along its own up
            }
        }

        static List<Vector3> Ring(System.Func<float, Vector3> at)
        {
            var ring = new List<Vector3>();
            for (int i = 0; i < 360; i += 3) ring.Add(at(i * Mathf.Deg2Rad));
            return ring;
        }

        [Fact]
        public void ALevelFillsTheFrameWithoutItsStrays()
        {
            var middle = new Vector3(500f, 40f, -300f);
            var ring = Ring(a => middle + new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * 100f);
            for (int i = 0; i < 4; i++) ring.Add(new Vector3(0f, 9000f, 0f));
            Assert.True(LevelFrame.Fill(ring, Quaternion.identity, 0.6f, 0.4f, out var look, out float away));
            Assert.InRange((look - middle).magnitude, 0f, 5f);
            Assert.InRange(away, 235f, 255f);   // 100 up it needs 250 off, 100 across it 167
        }

        [Fact]
        public void ATrackOnItsEdgeIsSeenFromItsOpenSide()
        {
            float round = LevelFrame.Broadside(Ring(a => new Vector3(0f, Mathf.Cos(a), Mathf.Sin(a)) * 200f), 24f);
            Assert.InRange(System.Math.Abs((Quaternion.Euler(0f, round, 0f) * Vector3.back).x), 0.9f, 1f);
        }

        [Fact]
        public void ABallKeepsTheUsualSide()
        {
            var at = new List<Vector3>();
            for (int i = 0; i < 400; i++) at.Add(Quaternion.Euler(i * 137.5f, i * 47f, 0f) * Vector3.forward * 100f);
            Assert.Equal(35f, LevelFrame.Broadside(at, 24f));
        }

        [Fact]
        public void AnEmptyLevelIsNotFramedByItsFewPrisms() =>
            Assert.False(LevelFrame.Fill(new List<Vector3> { Vector3.zero, Vector3.one }, Quaternion.identity, 0.6f, 0.4f, out _, out _));
    }
}
