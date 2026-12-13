#if UNITY_EDITOR
using CosmicShore.Editor;
using CosmicShore.RealPlay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fidelity check as the mode smoke test's eighth check (<see cref="ModeSmokeResult"/>, in the Editor
    /// assembly): a setup entry fails on a mismatch or an unread stage and names card, setup and seed. These need
    /// CosmicShore.Editor, so they run in the Unity Test Runner only; the verdict itself is in
    /// <c>RealPlayCompareTests</c>, which also runs with no Unity.
    /// </summary>
    public class RealPlaySmokeEntryTests
    {
        static RealPlayStage Stage(int intensity, string human, params string[] ai)
        {
            var stage = new RealPlayStage { read = true, intensity = intensity, seatCount = 1 + ai.Length };
            stage.humans.Add(new RealPlayHuman { clientId = 0, name = "Pilot", domain = human, hull = "Squirrel" });
            for (int i = 0; i < ai.Length; i++)
            {
                var parts = ai[i].Split('/');
                stage.ai.Add(new RealPlayAi { ordinal = i, domain = parts[0], level = parts.Length > 1 ? parts[1] : "", hull = "Squirrel" });
            }
            return stage;
        }

        static RealPlayResult Faithful() => new()
        {
            ran = true, card = "SkimRace", setup = "random", seed = 33001,
            shown = Stage(4, "Jade", "Gold/Hard", "Ruby/Easy"),
            launched = Stage(4, "Jade", "Gold/Hard", "Ruby/Easy"),
            seated = Stage(4, "Jade", "Gold/Hard", "Ruby/Easy"),
            // The end screen ranks by score and prints no level.
            reported = Stage(4, "Jade", "Ruby", "Gold"),
        };

        [Test]
        public void ASmokeEntryWithAMismatch_Fails_AndNamesCardSetupAndSeed()
        {
            var entry = new ModeSmokeResult
            {
                mode = "SkimRace", modeId = 33, scene = "MinigameSkimRace", setup = "random", setupLabel = "r1", seed = 33001,
                reachedMenu = true, sceneLoaded = true, turnStarted = true, seats = 3, aiSeats = 3, movingSeats = 3,
                gameEnded = true, matchBudgetSeconds = 600f, fidelity = Faithful(),
            };
            RealPlayCompare.Judge(entry.fidelity);
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Passed, entry.status, entry.failure);

            entry.fidelity.seated = Stage(1, "Jade", "Gold/Hard", "Ruby/Easy");
            RealPlayCompare.Judge(entry.fidelity);
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Failed, entry.status);
            StringAssert.Contains("seated intensity", entry.failure);
            StringAssert.Contains("SkimRace", entry.failure);
            StringAssert.Contains("r1", entry.failure);
            StringAssert.Contains("33001", entry.failure);
        }

        [Test]
        public void ASetupEntryWhoseEndScreenWasNotRead_Fails()
        {
            var entry = new ModeSmokeResult
            {
                mode = "SkimRace", setup = "default", setupLabel = "default",
                reachedMenu = true, sceneLoaded = true, turnStarted = true, seats = 1, aiSeats = 1, movingSeats = 1,
                gameEnded = true, fidelity = Faithful(),
            };
            entry.fidelity.reported = new RealPlayStage();
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Failed, entry.status);
        }

        [Test]
        public void ASetupWhoseMatchTheRunEnded_IsJudgedOnItsStages()
        {
            // The match had not ended by itself within its budget, so the run raised the game's turn-end event
            // (RealPlayOptions.endMatchAtBudget). The end screen that followed is judged like any other.
            var entry = new ModeSmokeResult
            {
                mode = "Jackstraw", setup = "default", setupLabel = "default",
                reachedMenu = true, sceneLoaded = true, turnStarted = true, seats = 3, aiSeats = 3, movingSeats = 3,
                gameEnded = true, turnEndsRaised = 1, matchBudgetSeconds = 600f, fidelity = Faithful(),
            };
            entry.fidelity.turnEndsRaised = 1;
            RealPlayCompare.Judge(entry.fidelity);
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Passed, entry.status, entry.failure);

            entry.fidelity.reported = Stage(4, "Jade", "Jade", "Gold");   // the end screen puts an AI on another team
            RealPlayCompare.Judge(entry.fidelity);
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Failed, entry.status, "an unfaithful end screen must fail however the match ended");
            StringAssert.Contains("reported", entry.failure);
        }

        [Test]
        public void APlainSmokeEntry_IsNotAskedForFidelity()
        {
            var entry = new ModeSmokeResult
            {
                mode = "SkimRace", reachedMenu = true, sceneLoaded = true, turnStarted = true, seats = 3, aiSeats = 3,
                movingSeats = 3, gameEnded = true,
            };
            entry.Evaluate();
            Assert.AreEqual(ModeSmokeResult.Passed, entry.status, entry.failure);
        }
    }
}
#endif
