using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>Hotseat's rules (HOTSEAT.md): only a pilot alone scores, and a contested seat always closes.</summary>
    public class HotseatRulesTests
    {
        [TestCase(0, Domains.Blue)]
        [TestCase(1, Domains.Ruby)]
        [TestCase(2, Domains.Blue)]
        [TestCase(3, Domains.Blue)]
        public void OnlyAPilotAloneHoldsTheSeat(int inside, Domains expected) =>
            Assert.AreEqual(expected, HotseatRules.Holder(inside, Domains.Ruby));

        [Test]
        public void AContestedSeatShrinksToItsFloor_AndGrowsBackWhenLeft()
        {
            float radius = 220f;
            for (int i = 0; i < 1000; i++) radius = HotseatRules.StepRadius(radius, 3, 70f, 220f, 22f, 12f, 0.02f);
            Assert.AreEqual(70f, radius, 0.01f);
            radius = HotseatRules.StepRadius(radius, 1, 70f, 220f, 22f, 12f, 1f);
            Assert.AreEqual(82f, radius, 0.01f, "held by one, it grows");
            radius = HotseatRules.StepRadius(radius, 0, 70f, 220f, 22f, 12f, 100f);
            Assert.AreEqual(220f, radius, 0.01f, "empty, it grows, and never past full");
        }

        [Test]
        public void HoldingPaysOnePointASecond_AtAnyFrameRate([Values(24, 60, 144)] int framesPerSecond)
        {
            float held = 0f;
            int points = 0;
            for (int i = 0; i < framesPerSecond * 10 + 1; i++) points += HotseatRules.Bank(ref held, 1f / framesPerSecond, 1f);
            Assert.AreEqual(10, points);
        }
    }
}
