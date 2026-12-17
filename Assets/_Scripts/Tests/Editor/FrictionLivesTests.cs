using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Friction's lives per intensity (<see cref="FrictionController.LivesForIntensity"/>): I1 and I2 deal three,
    /// I3 two, I4 one. A Rhino catch costs one, and at zero the pilot is eliminated.
    /// </summary>
    public class FrictionLivesTests
    {
        static readonly int[] Shipped = { 3, 3, 2, 1 };

        [Test]
        public void EachIntensityDealsItsLives()
        {
            Assert.AreEqual(3, FrictionController.LivesForIntensity(Shipped, 1));
            Assert.AreEqual(3, FrictionController.LivesForIntensity(Shipped, 2));
            Assert.AreEqual(2, FrictionController.LivesForIntensity(Shipped, 3));
            Assert.AreEqual(1, FrictionController.LivesForIntensity(Shipped, 4));
        }

        [Test]
        public void AnIntensityOutsideTheTableUsesTheNearestEnd()
        {
            Assert.AreEqual(3, FrictionController.LivesForIntensity(Shipped, 0));
            Assert.AreEqual(1, FrictionController.LivesForIntensity(Shipped, 9));
        }

        [Test]
        public void AnEmptyOrZeroTableStillDealsOneLife()
        {
            Assert.AreEqual(1, FrictionController.LivesForIntensity(null, 2));
            Assert.AreEqual(1, FrictionController.LivesForIntensity(new int[0], 2));
            Assert.AreEqual(1, FrictionController.LivesForIntensity(new[] { 0 }, 1));
        }
    }
}
