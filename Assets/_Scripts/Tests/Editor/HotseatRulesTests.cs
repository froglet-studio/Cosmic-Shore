using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>Hotseat's rules (HOTSEAT.md): the clock ends it, and a tie goes to the nearest.</summary>
    public class HotseatRulesTests
    {
        [Test]
        public void TheTiebreakRanksByNearness_AndNeverShowsInTheScore()
        {
            Assert.Greater(HotseatRules.Tiebreak(0), HotseatRules.Tiebreak(1));
            Assert.Greater(HotseatRules.Tiebreak(1), HotseatRules.Tiebreak(2));
            Assert.AreEqual(61, UnityEngine.Mathf.RoundToInt(61f + HotseatRules.Tiebreak(0)));
        }

        [Test]
        public void TheCactusPopsOnATakeover_AndSettlesBack()
        {
            Assert.AreEqual(1f, HotseatRules.CactusSize(0f, float.PositiveInfinity, 0.08f, 3f, 0.5f, 0.4f), 0.001f);
            Assert.AreEqual(1.5f, HotseatRules.CactusSize(0f, 0.1f, 0.08f, 3f, 0.5f, 0.4f), 0.001f);
            Assert.AreEqual(1f, HotseatRules.CactusSize(0f, 0.4f, 0.08f, 3f, 0.5f, 0.4f), 0.001f);
        }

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
