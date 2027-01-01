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
            Assert.AreEqual(expected, HotseatRules.Holder(inside, Domains.Ruby, HotseatContest.NobodyScores));

        [TestCase(0, Domains.Blue)]
        [TestCase(1, Domains.Ruby)]
        [TestCase(3, Domains.Ruby)]
        public void TheNewestInsideTakesTheSeat(int inside, Domains expected) =>
            Assert.AreEqual(expected, HotseatRules.Holder(inside, Domains.Ruby, HotseatContest.NewestTakesIt));

        [Test]
        public void TheNucleusGainsSpeedSteadily_AndStopsAtItsTop()
        {
            float travelled = 0f, at90 = 0f;
            for (int i = 0; i < 200 * 60; i++)
            {
                if (i == 90 * 60) at90 = HotseatRules.SpeedAfter(travelled, 50f, 200f, 180f);
                travelled += HotseatRules.SpeedAfter(travelled, 50f, 200f, 180f) / 60f;
            }
            Assert.AreEqual(50f, HotseatRules.SpeedAfter(0f, 50f, 200f, 180f), 0.01f);
            Assert.AreEqual(125f, at90, 1f, "halfway in time is halfway in speed");
            Assert.AreEqual(200f, HotseatRules.SpeedAfter(travelled, 50f, 200f, 180f), 0.01f);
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
