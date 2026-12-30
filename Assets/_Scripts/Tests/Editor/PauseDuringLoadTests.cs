using CosmicShore.Core;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A match that loads while the game is paused never finishes: laid prisms wait on scaled time before they appear,
    /// and the arena-ready gate waits for them (Bug Ledger E-9d9bb848ee, "Scarab Rally stuck at 60%").
    /// </summary>
    [TestFixture]
    public class PauseDuringLoadTests
    {
        float _timeScale;

        [SetUp]
        public void SetUp()
        {
            _timeScale = Time.timeScale;
            PauseSystem.EndMatchLoad();
            PauseSystem.TogglePauseGame(false);
            Time.timeScale = 1f;
        }

        [TearDown]
        public void TearDown()
        {
            PauseSystem.EndMatchLoad();
            PauseSystem.TogglePauseGame(false);
            Time.timeScale = _timeScale;
        }

        [Test]
        public void APausedMenuDoesNotReachTheMatch()
        {
            PauseSystem.TogglePauseGame(true);
            PauseSystem.BeginMatchLoad();

            Assert.IsFalse(PauseSystem.Paused);
            Assert.AreEqual(1f, Time.timeScale);
        }

        [Test]
        public void NothingCanPauseWhileAMatchLoads()
        {
            PauseSystem.BeginMatchLoad();
            PauseSystem.TogglePauseGame(true);

            Assert.IsFalse(PauseSystem.Paused);
            Assert.AreEqual(1f, Time.timeScale);
        }

        [Test]
        public void PausingWorksAgainOnceTheLoadEnds()
        {
            PauseSystem.BeginMatchLoad();
            PauseSystem.EndMatchLoad();
            PauseSystem.TogglePauseGame(true);

            Assert.IsTrue(PauseSystem.Paused);
            Assert.AreEqual(0f, Time.timeScale);
        }

        [Test]
        public void AClockStoppedWithoutThePauseSystemIsStarted()
        {
            Time.timeScale = 0f;
            PauseSystem.BeginMatchLoad();

            Assert.AreEqual(1f, Time.timeScale);
        }

        [Test]
        public void ASoaksOwnSpeedIsLeftAlone()
        {
            Time.timeScale = 4f;
            PauseSystem.BeginMatchLoad();

            Assert.AreEqual(4f, Time.timeScale);
        }
    }
}
