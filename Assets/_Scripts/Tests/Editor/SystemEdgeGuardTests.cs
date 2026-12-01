using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The phone's exit gestures stay out of flight (SystemEdgeGuard): a touch that starts in the band
    /// along the top or bottom edge of the glass is the system's swipe to bring the bars back, never a thumb.
    /// </summary>
    public class SystemEdgeGuardTests
    {
        [Test]
        public void BandPixels_ConvertsMillimetresAtTheDeviceDensity()
        {
            // 25.4 mm is one inch: at 420 dpi, 420 px.
            Assert.That(SystemEdgeGuard.BandPixels(25.4f, 420f), Is.EqualTo(420f).Within(0.01f));
            Assert.That(SystemEdgeGuard.BandPixels(4f, 420f), Is.EqualTo(66.14f).Within(0.01f));
        }

        [Test]
        public void BandPixels_FallsBackToBaselineDensityWhenTheDeviceReportsNone()
        {
            Assert.That(SystemEdgeGuard.BandPixels(25.4f, 0f), Is.EqualTo(160f).Within(0.01f));
        }

        [Test]
        public void BandPixels_NegativeMillimetresIsNoBand()
        {
            Assert.That(SystemEdgeGuard.BandPixels(-3f, 420f), Is.EqualTo(0f));
        }

        [TestCase(10f, true)]     // swipe up from the bottom (navigation bar)
        [TestCase(1070f, true)]   // swipe down from the top (status bar)
        [TestCase(66f, false)]    // just above the bottom band
        [TestCase(540f, false)]   // a thumb mid-screen
        [TestCase(1014f, false)]  // just below the top band
        public void InEdgeBand_OnlyTheTopAndBottomBandsBelongToTheSystem(float y, bool expected)
        {
            Assert.That(SystemEdgeGuard.InEdgeBand(y, 1080f, 60f), Is.EqualTo(expected));
        }

        [Test]
        public void InEdgeBand_ZeroBandTurnsTheGuardOff()
        {
            Assert.That(SystemEdgeGuard.InEdgeBand(0f, 1080f, 0f), Is.False);
            Assert.That(SystemEdgeGuard.InEdgeBand(1080f, 1080f, 0f), Is.False);
        }

        [Test]
        public void Owns_NothingInTheEditor()
        {
            // The Editor and desktop players have no system edge gestures: every touch is the game's.
            Assert.That(SystemEdgeGuard.Active, Is.False);
            Assert.That(SystemEdgeGuard.Owns(new UnityEngine.Vector2(10f, 0f), 0d), Is.False);
            Assert.That(SystemEdgeGuard.OwnsPress(new UnityEngine.Vector2(10f, 0f)), Is.False);
        }
    }
}
