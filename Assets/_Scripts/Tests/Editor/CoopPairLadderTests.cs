#if UNITY_EDITOR
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary><see cref="CoopPairLadder"/>: the coop pair ladder the scoreboard names, the analytics' rule
    /// (Tools/Analytics/server/analytics_pairs.py).</summary>
    public class CoopPairLadderTests
    {
        [Test]
        public void FirstEasyWin_CountsAndNamesMediumNext()
        {
            int beaten = CoopPairLadder.Climb(0, (int)AIDifficulty.Easy, out var result);
            Assert.AreEqual(CoopRungResult.Beat, result);
            Assert.AreEqual(1, beaten);
            Assert.AreEqual((int)AIDifficulty.Medium, CoopPairLadder.Next(beaten));
        }

        [Test]
        public void SkippingALevel_StaysOffTheLadder()
        {
            int beaten = CoopPairLadder.Climb(1, (int)AIDifficulty.Hard, out var result);
            Assert.AreEqual(CoopRungResult.OffLadder, result);
            Assert.AreEqual(1, beaten);
            Assert.AreEqual((int)AIDifficulty.Medium, CoopPairLadder.Next(beaten));
        }

        [Test]
        public void ReplayingALowerLevel_KeepsTheHighest()
        {
            Assert.AreEqual(3, CoopPairLadder.Climb(3, (int)AIDifficulty.Easy, out var result));
            Assert.AreEqual(CoopRungResult.Beat, result);
        }

        [Test]
        public void Legendary_IsTheTop()
        {
            int beaten = CoopPairLadder.Climb(3, (int)AIDifficulty.Legendary, out var result);
            Assert.AreEqual(CoopRungResult.Top, result);
            Assert.AreEqual(0, CoopPairLadder.Next(beaten));
        }

        [Test]
        public void AnUnsetLevel_IsNotOnAnyLadder()
        {
            Assert.AreEqual(2, CoopPairLadder.Climb(2, 0, out var result));
            Assert.AreEqual(CoopRungResult.None, result);
        }

        [Test]
        public void APair_IsTwoHumansOnOneTeamAgainstTheAI()
        {
            Assert.IsTrue(CoopPairLadder.IsPair(2, 0, 2));
            Assert.IsFalse(CoopPairLadder.IsPair(2, 1, 2), "a human on the other team is not coop");
            Assert.IsFalse(CoopPairLadder.IsPair(3, 0, 2), "three humans are not a pair");
            Assert.IsFalse(CoopPairLadder.IsPair(2, 0, 0), "no AI opposing them names no level");
        }

        [Test]
        public void PairKey_IsTheSameWhicheverPartnerAsks()
        {
            Assert.AreEqual(CoopPairLadder.PairKey("alice", "bob"), CoopPairLadder.PairKey("bob", "alice"));
            Assert.AreNotEqual(CoopPairLadder.PairKey("alice", "bob"), CoopPairLadder.PairKey("alice", "carol"));
            Assert.IsNull(CoopPairLadder.PairKey("alice", null));
        }
    }
}
#endif
