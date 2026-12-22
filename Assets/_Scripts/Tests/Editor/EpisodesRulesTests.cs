#if UNITY_EDITOR
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The Episodes button and screen in the Voyages window (Docs/UI/specs/episodes-screen.md): when the button
    /// shows and where, how the Ark flies in, that the screen opens and steps back, and that the shipped words promise no
    /// price and no date.</summary>
    [TestFixture]
    public class EpisodesRulesTests
    {
        [Test]
        public void TheButtonNeedsWordsAndIsNeverInTheBrowserToybox()
        {
            var data = ScriptableObject.CreateInstance<UpcomingEpisodesSO>();
            Assert.IsTrue(EpisodesRules.Shows(data, webToybox: false));
            Assert.IsFalse(EpisodesRules.Shows(data, webToybox: true));
            Assert.IsFalse(EpisodesRules.Shows(null, webToybox: false));
            Object.DestroyImmediate(data);
        }

        [Test]
        public void TheButtonLeavesTheStepsRowWhenItIsNarrow()
        {
            Assert.IsTrue(EpisodesRules.FitsBesideSteps(1760f));
            Assert.IsFalse(EpisodesRules.FitsBesideSteps(920f));
        }

        [Test]
        public void TheArkArrivesAndNeverTurnsBack()
        {
            Assert.AreEqual(0f, VoyageEpisodesPage.Arrival(0f));
            Assert.AreEqual(1f, VoyageEpisodesPage.Arrival(1f));
            Assert.AreEqual(1f, VoyageEpisodesPage.Arrival(5f));
            float last = 0f;
            for (float t = 0.05f; t <= 1f; t += 0.05f)
            {
                float now = VoyageEpisodesPage.Arrival(t);
                Assert.Greater(now, last);
                last = now;
            }
        }

        [Test]
        public void TheScreenOpensOverTheQuayAndBackClosesItFirst()
        {
            var lines = VoyageContentSO.Load()?.Lines;
            Assert.IsNotNull(lines);
            var host = new GameObject("Host", typeof(RectTransform));
            try
            {
                ((RectTransform)host.transform).sizeDelta = new Vector2(1760f, 800f);
                var board = VoyageBoard.Create((RectTransform)host.transform, null, null, lines);
                Assert.IsFalse(board.EpisodesOpen);
                board.OpenEpisodes();
                Assert.IsTrue(board.EpisodesOpen);
                board.StepBack();
                Assert.IsFalse(board.EpisodesOpen);
                Assert.IsFalse(board.CloseEpisodes(), "a second back is the window's");
                Assert.AreEqual(VoyageBoard.Page.Sea, board.Shown);
            }
            finally
            {
                Object.DestroyImmediate(host);
            }
        }

        [Test]
        public void TheShippedWordsAndPicturesAreThereAndPromiseNoPriceAndNoDate()
        {
            var data = Resources.Load<UpcomingEpisodesSO>(UpcomingEpisodesSO.ResourcePath);
            Assert.IsNotNull(data, "Assets/Resources/UpcomingEpisodes.asset is missing");
            Assert.IsTrue(data.Sea, "the sea's picture is missing");
            Assert.IsTrue(data.Ark, "the Ark's picture is missing");
            foreach (var words in new[] { data.ButtonLabel, data.Title, data.Line, data.BackLabel })
            {
                Assert.IsFalse(string.IsNullOrWhiteSpace(words));
                StringAssert.DoesNotMatch(@"\$|20\d\d", words);
            }
        }
    }
}
#endif
