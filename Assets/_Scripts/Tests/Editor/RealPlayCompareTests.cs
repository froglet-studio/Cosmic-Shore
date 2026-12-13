#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.RealPlay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fidelity run's verdict (<see cref="RealPlayCompare"/>, Docs/LAUNCH/SMOKE_TEST.md "The fidelity run"): what
    /// the launch panel showed against what was launched, seated and reported. The run itself needs Play mode; these
    /// hold the part that decides, with the cases Yash reported as their negative controls. They need only
    /// CosmicShore.RealPlay, so they also run with no Unity (Tools/Build/prisma_edit_mode_tests/run.sh); the cases that
    /// need the smoke test's own result type are in <c>RealPlaySmokeEntryTests</c>, which waits for the Unity Test Runner.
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

        // An arena card: the pilot flies a Dolphin; each AI is "team/level/hull", an empty hull where the stage
        // states none (the panel draws no hull on a seat nobody picked one for).
        static RealPlayStage Arena(params string[] ai)
        {
            var stage = new RealPlayStage { read = true, intensity = 2, seatCount = 1 + ai.Length };
            stage.humans.Add(new RealPlayHuman { clientId = 0, name = "Pilot", domain = "Jade", hull = "Dolphin" });
            for (int i = 0; i < ai.Length; i++)
            {
                var parts = ai[i].Split('/');
                stage.ai.Add(new RealPlayAi { ordinal = i, domain = parts[0], level = parts[1], hull = parts[2] });
            }
            return stage;
        }

        static RealPlayResult ArenaRematch(string[] shown, string[] first, string[] second) => new()
        {
            ran = true, card = "Regatta", setup = "default",
            shown = Arena(shown), launched = Arena(shown), seated = Arena(first), reported = Arena(first),
            rematchAsked = true, rematch = Arena(second),
        };

        [Test]
        public void AHullThePanelNeverShowed_DealtAgainByPlayAgain_IsListedNotFailed()
        {
            var r = ArenaRematch(new[] { "Gold/Hard/Orca", "Ruby/Easy/" },
                                 new[] { "Gold/Hard/Orca", "Ruby/Easy/Thresher" },
                                 new[] { "Gold/Hard/Orca", "Ruby/Easy/Serpent" });
            Assert.IsEmpty(Judge(r), "the panel showed no hull for the Ruby seat, so another deal contradicts nothing");
            CollectionAssert.AreEqual(new[] { "Ruby AI Easy: Thresher then Serpent" }, r.dealtAgain);
        }

        [Test]
        public void AfterPlayAgain_AShownHullAndADealtSeatsTeamAreStillHeld()
        {
            var pickedChanged = ArenaRematch(new[] { "Gold/Hard/Orca", "Ruby/Easy/" },
                                             new[] { "Gold/Hard/Orca", "Ruby/Easy/Thresher" },
                                             new[] { "Gold/Hard/Manta", "Ruby/Easy/Thresher" });
            Assert.IsTrue(Judge(pickedChanged).Exists(m => m.stage == "rematch"), "a hull the panel showed changed");
            Assert.IsEmpty(pickedChanged.dealtAgain);

            var teamChanged = ArenaRematch(new[] { "Gold/Hard/Orca", "Ruby/Easy/" },
                                           new[] { "Gold/Hard/Orca", "Ruby/Easy/Thresher" },
                                           new[] { "Gold/Hard/Orca", "Jade/Easy/Serpent" });
            Assert.IsTrue(Judge(teamChanged).Exists(m => m.stage == "rematch"), "the dealt seat changed team");

            var allShown = ArenaRematch(new[] { "Gold/Hard/Orca", "Ruby/Easy/Thresher" },
                                        new[] { "Gold/Hard/Orca", "Ruby/Easy/Thresher" },
                                        new[] { "Gold/Hard/Orca", "Ruby/Easy/Serpent" });
            Assert.IsTrue(Judge(allShown).Exists(m => m.stage == "rematch"), "every hull was shown and one changed");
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
    }
}
#endif
