#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Editor;
using CosmicShore.RealPlay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fidelity run's verdict (<see cref="RealPlayCompare"/>, Docs/LAUNCH/SMOKE_TEST.md "The fidelity run"): what
    /// the launch panel showed against what was launched, seated and reported. The run itself needs Play mode; these
    /// hold the part that decides, with the cases Yash reported as their negative controls.
    /// </summary>
    public class RealPlayCompareTests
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

        static List<RealPlayMismatch> Judge(RealPlayResult result)
        {
            RealPlayCompare.Judge(result);
            return result.mismatches;
        }

        [Test]
        public void FaithfulSetup_HasNoMismatch() => Assert.IsEmpty(Judge(Faithful()));

        [Test]
        public void ShownIntensityFour_PlayedAtOne_IsNamed()
        {
            var r = Faithful();
            r.seated = Stage(1, "Jade", "Gold/Hard", "Ruby/Easy");
            var found = Judge(r);
            Assert.AreEqual(1, found.Count);
            Assert.AreEqual("seated", found[0].stage);
            Assert.AreEqual("intensity", found[0].field);
            Assert.AreEqual("4", found[0].shown);
            Assert.AreEqual("1", found[0].actual);
        }

        [Test]
        public void EndScreenPutsAnAiOnAnotherTeam_IsNamed()
        {
            var r = Faithful();
            r.reported = Stage(4, "Jade", "Jade", "Gold");
            var found = Judge(r);
            Assert.IsTrue(found.Exists(m => m.stage == "reported" && m.field == "ai{domain,hull}"), "the reported teams differ");
        }

        [Test]
        public void LaunchListsAreComparedSeatBySeat()
        {
            var r = Faithful();
            r.launched = Stage(4, "Jade", "Ruby/Hard", "Gold/Easy");   // the same two teams, on the other seats
            var found = Judge(r);
            Assert.IsTrue(found.Exists(m => m.stage == "launched" && m.field == "ai[0].domain"));
            Assert.IsTrue(found.Exists(m => m.stage == "launched" && m.field == "ai[1].domain"));
        }

        [Test]
        public void SeatedAiAreComparedAsASet()
        {
            var r = Faithful();
            r.seated = Stage(4, "Jade", "Ruby/Easy", "Gold/Hard");     // the match seats them in its own order
            Assert.IsEmpty(Judge(r));
        }

        [Test]
        public void AValueAStageDoesNotState_IsNotAMismatch()
        {
            var r = Faithful();
            r.reported.intensity = 0;                                   // a mode line that prints no intensity
            Assert.IsEmpty(Judge(r));
        }

        [Test]
        public void AMissingSeat_IsNamed()
        {
            var r = Faithful();
            r.seated = Stage(4, "Jade", "Gold/Hard");
            var found = Judge(r);
            Assert.IsTrue(found.Exists(m => m.stage == "seated" && m.field == "seatCount"));
            Assert.IsTrue(found.Exists(m => m.stage == "seated" && m.field == "ai.count"));
        }

        [Test]
        public void TheRematchIsComparedWithTheFirstMatch()
        {
            var r = Faithful();
            r.rematchAsked = true;
            r.rematch = Stage(4, "Jade", "Jade/Hard", "Ruby/Easy");
            Assert.IsTrue(Judge(r).Exists(m => m.stage == "rematch"));
        }

        [Test]
        public void TheRememberedSetup_MustReopenOnTheLastLaunchsIntensitySeatsAndTeam()
        {
            var last = Stage(3, "Gold", "Ruby/Hard", "Jade/Easy", "Gold/Easy");
            var found = new List<RealPlayMismatch>();
            RealPlayCompare.DiffRemembered(last, Stage(3, "Gold", "Ruby/Medium", "Jade/Medium", "Gold/Medium"), found);
            Assert.IsEmpty(found, "each AI's own level is not remembered by design, so it is not compared");

            RealPlayCompare.DiffRemembered(last, Stage(1, "Jade", "Ruby/Medium", "Jade/Medium"), found);
            Assert.IsTrue(found.Exists(m => m.stage == "remembered" && m.field == "intensity"));
            Assert.IsTrue(found.Exists(m => m.stage == "remembered" && m.field == "seatCount"), "a seat was lost");
            Assert.IsTrue(found.Exists(m => m.stage == "remembered" && m.field == "humans[0].domain"));
        }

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
