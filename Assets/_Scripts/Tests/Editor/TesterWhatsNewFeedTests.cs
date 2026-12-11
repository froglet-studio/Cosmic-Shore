#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Editor.QA;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The tester What's New feed's rules (Docs/MENU_REDESIGN_B.md section 238): what a merge is, who pushed
    /// it, where it lands, and when the greeting shows.</summary>
    [TestFixture]
    public class TesterWhatsNewFeedTests
    {
        static readonly string[] Names = { "Sparrow", "Swordfish", "Maelstrom", "SkimRace", "Manta" };
        static readonly Dictionary<string, string> People = new() { { "FenrysUnchained", "Caleb" }, { "Garrett Milliron", "Garrett" } };

        static TesterChange Merge(string title, params string[] paths)
            => TesterWhatsNewFeed.Build("abc", "1764300000", "FenrysUnchained",
                "Merge pull request #2425 from froglet-studio/claude/some-branch", title + "\n", paths, Names, People);

        [Test]
        public void ReadsThePullRequestTitleNumberAndPerson()
        {
            var c = Merge("fix(sparrow): the barrel roll spins continuously while the right stick is held",
                "Assets/_Scripts/Controller/Vessel/Sparrow/SparrowRoll.cs");
            Assert.AreEqual(2425, c.Pr);
            Assert.AreEqual("Caleb", c.Who);
            Assert.AreEqual("The barrel roll spins continuously while the right stick is held", c.Title);
            Assert.AreEqual(TesterChangeKind.Fix, c.Kind);
            Assert.AreEqual("Sparrow", c.Where);
        }

        [Test]
        public void FeatAndTuneAreEssentials()
        {
            Assert.IsTrue(Merge("feat(hangar): roles", "Assets/a.cs").IsEssential);
            Assert.AreEqual(TesterChangeKind.Tuning, Merge("tune(manta): trail", "Assets/a.cs").Kind);
            Assert.IsFalse(Merge("fix(menu): x", "Assets/a.cs").IsEssential);
        }

        [Test]
        public void NothingUnderAssetsIsTools()
        {
            Assert.AreEqual(TesterChangeKind.Tools, Merge("feat(frogma): v2", "Docs/MENU_REDESIGN_B.md", ".claude/skills/frogma/SKILL.md").Kind);
            Assert.AreEqual(TesterChangeKind.Tools, Merge("feat(skills): a skill", "Assets/_Scripts/Editor/X.cs").Kind);
            Assert.AreEqual(TesterChangeKind.Tools, Merge("docs: a note", "Assets/_Scripts/X.cs").Kind);
        }

        [Test]
        public void AnUntypedMergeThatChangesTheGameIsAFeature()
        {
            var c = Merge("Ys-bleeding-edge to bleeding-edge: Swordfish games, fixes and AI learning",
                "Assets/_SO_Assets/Games/Swordfish/Spearline.asset", "Assets/_Prefabs/Swordfish.prefab");
            Assert.AreEqual(TesterChangeKind.Feature, c.Kind);
            Assert.AreEqual("Swordfish", c.Where);
        }

        [Test]
        public void WhereNamesTheScopeThenTheMostMentionedNames()
        {
            var w = TesterWhatsNewFeed.Where("time-games", new[]
            {
                "Assets/_Scenes/MinigameSkimRace.unity", "Assets/Manta/a.asset", "Assets/Manta/b.asset", "Docs/Sparrow.md",
            }, Names);
            Assert.AreEqual("Time games, Manta, Skim Race", w);
        }

        [Test]
        public void ReadsTryItAndTheDescription()
        {
            var c = TesterWhatsNewFeed.Build("abc", "1", "Someone", "Merge pull request #7 from a/b",
                "feat(toybox): the trail\n\nThe trail no longer stops.\nTry it: Toy Box, fly for two minutes.\n\nCo-Authored-By: Claude <x>",
                new[] { "Assets/a.cs" }, Names, People);
            Assert.AreEqual("Toy Box, fly for two minutes.", c.TryIt);
            Assert.AreEqual("The trail no longer stops.", c.What);
            Assert.AreEqual("Someone", c.Who, "an unknown git name passes through");
        }

        [Test]
        public void ParsesTheLogFormat()
        {
            const string log = "\u001dsha1\u001f100\u001fGarrett Milliron\u001fMerge pull request #1 from a/b\u001ftune(rhino): rails\n\u001e\n\nAssets/Rhino.prefab\n" +
                               "\u001dsha2\u001f90\u001fGarrett Milliron\u001fMerge pull request #2 from a/c\u001fempty\n\u001e\n";
            var list = TesterWhatsNewFeed.Parse(log, Names, People);
            Assert.AreEqual(1, list.Count, "a merge that brought in no paths is dropped");
            Assert.AreEqual("Rails", list[0].Title);
            Assert.AreEqual("Garrett", list[0].Who);
            Assert.AreEqual(1, list[0].Files);
        }

        [Test]
        public void GreetsOnlyForUnseenEssentialsOrFixes()
        {
            var feat = Merge("feat(hangar): roles", "Assets/a.cs");
            var tools = Merge("feat(frogma): v2", "Docs/a.md");
            var marked = new HashSet<string>();
            var removed = new HashSet<string>();
            Assert.IsTrue(TesterWhatsNewFeed.ShouldGreet(new[] { feat }, 0, marked, removed));
            Assert.IsFalse(TesterWhatsNewFeed.ShouldGreet(new[] { tools }, 0, marked, removed), "tools alone never greet");
            Assert.IsFalse(TesterWhatsNewFeed.ShouldGreet(new[] { feat }, feat.Time, marked, removed), "already seen");
            marked.Add(feat.Sha);
            Assert.IsFalse(TesterWhatsNewFeed.ShouldGreet(new[] { feat }, 0, marked, removed), "marked");
        }

        static TesterChange At(string sha) => new() { Sha = sha };

        [Test]
        public void InYourCopyWhenHeadHasTheMergeOrItsBranch()
        {
            var have = At("m1");          // HEAD has the merge commit itself
            var missing = At("m2");       // neither the merge nor its pull request
            var branchIn = At("m3");      // the tester merged the pull request's branch, not bleeding-edge
            var direct = At("d4");        // a direct push HEAD lacks
            // rev-list --parents HEAD..origin/bleeding-edge: sha, then its parents.
            var revList = "m2 m1 p2\np2 base\nm3 m2 p3\nd4 m3\n";
            TesterWhatsNewFeed.MarkCopy(new[] { have, missing, branchIn, direct }, revList);
            Assert.AreEqual(TesterCopy.Have, have.Copy);
            Assert.AreEqual(TesterCopy.Missing, missing.Copy);
            Assert.AreEqual(TesterCopy.Have, branchIn.Copy, "p3 is not missing, so the pull request's content is in the copy");
            Assert.AreEqual(TesterCopy.Missing, direct.Copy);
        }

        [Test]
        public void EverythingIsInYourCopyWhenNothingIsMissing()
        {
            var c = At("m1");
            TesterWhatsNewFeed.MarkCopy(new[] { c }, "");
            Assert.AreEqual(TesterCopy.Have, c.Copy);
        }

        [Test]
        public void ReadsTheTryItLineOutOfTheMergeMessage()
        {
            var c = TesterWhatsNewFeed.Build("abc", "1764300000", "FenrysUnchained",
                "Merge pull request #2500 from froglet-studio/claude/x",
                "feat(sparrow): barrel roll\n\nTry it: Toybox > Sparrow, hold the right stick\n", new[] { "Assets/a.cs" }, Names, People);
            Assert.AreEqual("Toybox > Sparrow, hold the right stick", c.TryIt);
            Assert.AreEqual("Barrel roll", c.Title);
        }

        [Test]
        public void GitHubUrlFromEitherRemoteForm()
        {
            Assert.AreEqual("https://github.com/froglet-studio/Cosmic-Shore", TesterWhatsNewSource.GitHubUrl("git@github.com:froglet-studio/Cosmic-Shore.git"));
            Assert.AreEqual("https://github.com/froglet-studio/Cosmic-Shore", TesterWhatsNewSource.GitHubUrl("https://github.com/froglet-studio/Cosmic-Shore.git"));
            Assert.AreEqual("", TesterWhatsNewSource.GitHubUrl("http://127.0.0.1:1234/git/x"));
        }
    }
}
#endif
