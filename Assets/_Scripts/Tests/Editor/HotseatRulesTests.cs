using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>Hotseat's rules (HOTSEAT.md): only a pilot alone scores.</summary>
    public class HotseatRulesTests
    {
        [TestCase(0, Domains.Blue)]
        [TestCase(1, Domains.Ruby)]
        [TestCase(2, Domains.Blue)]
        [TestCase(3, Domains.Blue)]
        public void OnlyAPilotAloneHoldsTheSeat(int inside, Domains expected) =>
            Assert.AreEqual(expected, HotseatRules.Holder(inside, Domains.Ruby));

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
