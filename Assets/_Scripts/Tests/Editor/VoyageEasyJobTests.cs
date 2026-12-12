#if UNITY_EDITOR
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The port board keeps one job within the squad's reach (Loop Atlas voy.port hole 1): at least one job recommended at
    /// or below the difficulty the crew last finished, the lowest recommendation for a crew that has finished nothing, picked
    /// from the pool the board already draws from and the same board when re-read. Pure rules, so the headless voyage
    /// harness runs them too.
    /// </summary>
    public class VoyageEasyJobTests
    {
        static readonly Domains[] Homes = { Domains.Jade, Domains.Ruby, Domains.Gold, Domains.Blue };

        static int Easiest(IEnumerable<VoyageJob> jobs) =>
            jobs.Where(j => j != null && !j.IsReturn).Select(VoyageSea.DifficultyOf).DefaultIfEmpty(int.MaxValue).Min();

        [Test]
        public void TheBarIsTheLastFinishedDifficulty_AndTheLowestRecommendationBeforeAny()
        {
            int lowest = VoyageDifficulty.Recommended(1);
            Assert.AreEqual(lowest, VoyageRules.EasyBar(new VoyageState()), "a crew that has finished nothing");
            Assert.AreEqual(lowest, VoyageRules.EasyBar(null));
            Assert.AreEqual(lowest, VoyageRules.EasyBar(new VoyageState { LastFinishedDifficulty = 1 }),
                "no pilot recommends under an intensity 1 course");
            Assert.AreEqual(6, VoyageRules.EasyBar(new VoyageState { LastFinishedDifficulty = 6 }));
            Assert.AreEqual(VoyageDifficulty.Max, VoyageRules.EasyBar(new VoyageState { LastFinishedDifficulty = 40 }));
        }

        [Test]
        public void AFreshCrewsBoardOffersTheEasiestJobItsPilotsHave_AndRereadsTheSame()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var ids = c.Crew.Select(p => p.PilotId).ToList();
            int boards = 0;
            foreach (var home in Homes)
                for (int k = 0; k + 3 <= ids.Count; k += 3)
                {
                    var seated = ids.Skip(k).Take(3).ToArray();
                    var s = VoyageRules.NewGalaxy(c, home);
                    var board = VoyageRules.Board(s, c, seated);
                    if (board.Count == 0) continue;
                    boards++;
                    int bar = VoyageRules.EasyBar(s);
                    Assert.LessOrEqual(Easiest(board), bar,
                        $"{home} {string.Join(",", seated)}: a fresh board keeps a job at or under {bar} when its pilots have one");
                    var again = VoyageRules.Board(s, c, seated);
                    CollectionAssert.AreEqual(board.Select(j => j.TemplateId + ">" + j.To).ToList(),
                        again.Select(j => j.TemplateId + ">" + j.To).ToList(), "the same board when re-read");
                }
            Assert.Greater(boards, 0);
        }

        [Test]
        public void EveryBoardAlongARunKeepsAJobAtOrBelowTheBar()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var ids = c.Crew.Select(p => p.PilotId).ToList();
            int boards = 0;
            foreach (var home in Homes)
                for (int k = 0; k + 3 <= ids.Count; k += 3)
                {
                    var seated = ids.Skip(k).Take(3).ToArray();
                    var s = VoyageRules.NewGalaxy(c, home);
                    for (int v = 0; v < 25; v++)
                    {
                        // The bar a crew that finished at the lowest recommendation keeps: the hardest to meet.
                        s.LastFinishedDifficulty = VoyageDifficulty.Recommended(1);
                        var board = VoyageRules.Board(s, c, seated);
                        var job = board.Where(j => !j.IsReturn).OrderByDescending(j => j.Intensity).FirstOrDefault();
                        if (job == null) break;
                        boards++;
                        Assert.LessOrEqual(Easiest(board), VoyageRules.EasyBar(s), $"{home} {string.Join(",", seated)} day {s.Day}");
                        if (!VoyageRules.Take(s, c, job)) break;
                        VoyageRules.Arrive(s, c);
                        VoyageRules.Resolve(s, c, JobOutcome.Succeeded);
                    }
                }
            Assert.Greater(boards, 100);
        }

        [Test]
        public void AFinishedJobSetsTheBar_AndTheNextBoardHasAJobAtOrBelowIt()
        {
            var c = VoyageDepthHarness.LoadShippedContent();
            var seated = c.Crew.Select(p => p.PilotId).Take(3).ToArray();
            var s = VoyageRules.NewGalaxy(c, Domains.Jade);
            Assert.AreEqual(0, s.LastFinishedDifficulty, "nothing finished yet");
            var job = VoyageRules.Board(s, c, seated).First(j => !j.IsReturn && !j.IsNamed && j.Verb != WorkVerb.Hold);
            var sailed = VoyageDifficulty.At(job, 3);
            VoyageRules.Take(s, c, sailed);
            VoyageRules.Resolve(s, c, JobOutcome.Succeeded);
            Assert.AreEqual(3, s.LastFinishedDifficulty, "the difficulty it sailed at, not its pilot's recommendation");
            var next = VoyageRules.Board(s, c, seated);
            Assert.LessOrEqual(Easiest(next), 3, "the next board keeps a job at or below what was finished");

            var failed = VoyageRules.Board(s, c, seated).First(j => !j.IsReturn);
            VoyageRules.Take(s, c, VoyageDifficulty.At(failed, 8));
            VoyageRules.Resolve(s, c, JobOutcome.Failed);
            Assert.AreEqual(3, s.LastFinishedDifficulty, "a failed job is not a finished one");
        }
    }
}
#endif
