using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The rival crews that hold a hostile escort world's core (ArkEscortRun.Holders.cs): how many a world gets at
    /// each difficulty, and the sim's override. Pure asset state, no scene.</summary>
    public class ArkHoldersTests
    {
        ArkEscortSO _escort;

        [SetUp] public void SetUp() => _escort = ScriptableObject.CreateInstance<ArkEscortSO>();
        [TearDown] public void TearDown() => Object.DestroyImmediate(_escort);

        [Test]
        public void TheEasiestCrossing_HasNoHolders_AndTheHardestHasAFullCrew()
        {
            Assert.AreEqual(0, _escort.HoldersFor(1), "difficulty 1 stays a gentle crossing");
            Assert.Greater(_escort.HoldersFor(5), 0, "a mid difficulty world is held");
            Assert.AreEqual(_escort.HolderHulls.Count, _escort.HoldersFor(9), "difficulty 9 sends every holder hull");
        }

        [Test]
        public void Holders_NeverFallAsTheDifficultyRises()
        {
            for (int d = 2; d <= 9; d++)
                Assert.GreaterOrEqual(_escort.HoldersFor(d), _escort.HoldersFor(d - 1), $"difficulty {d}");
        }

        [Test]
        public void TheSimOverride_SetsEveryDifficulty_AndIsCappedByTheHulls()
        {
            _escort.SetHolders(2);
            for (int d = 1; d <= 9; d++) Assert.AreEqual(2, _escort.HoldersFor(d));
            _escort.SetHolders(99);
            Assert.AreEqual(_escort.HolderHulls.Count, _escort.HoldersFor(5), "no more holders than hulls to fly");
            _escort.SetHolders(0);
            Assert.AreEqual(0, _escort.HoldersFor(9));
        }

        [Test]
        public void ADifficultyOutsideTheLadder_IsClamped()
        {
            Assert.AreEqual(_escort.HoldersFor(1), _escort.HoldersFor(-3));
            Assert.AreEqual(_escort.HoldersFor(9), _escort.HoldersFor(40));
        }
    }
}
