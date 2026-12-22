#if UNITY_EDITOR
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The Episodes card and window (Docs/UI/specs/episodes-window.md): when the card shows, what it says about
    /// tokens held, and that the shipped words promise no price and no date.</summary>
    [TestFixture]
    public class EpisodesRulesTests
    {
        const string One = "one", Many = "{count} many";

        [Test]
        public void HoldingNoTokensSaysNothing()
        {
            Assert.AreEqual(string.Empty, EpisodesRules.Holding(0, One, Many));
            Assert.AreEqual(string.Empty, EpisodesRules.Holding(-1, One, Many));
        }

        [Test]
        public void HoldingTokensCountsThem()
        {
            Assert.AreEqual("one", EpisodesRules.Holding(1, One, Many));
            Assert.AreEqual("12 many", EpisodesRules.Holding(12, One, Many));
        }

        [Test]
        public void TheCardNeedsWordsAndIsNeverInTheBrowserToybox()
        {
            var data = ScriptableObject.CreateInstance<UpcomingEpisodesSO>();
            Assert.IsTrue(EpisodesRules.ShowsCard(data, webToybox: false));
            Assert.IsFalse(EpisodesRules.ShowsCard(data, webToybox: true));
            Assert.IsFalse(EpisodesRules.ShowsCard(null, webToybox: false));
            Object.DestroyImmediate(data);
        }

        [Test]
        public void TheShippedWordsFitAndPromiseNoPriceAndNoDate()
        {
            var data = Resources.Load<UpcomingEpisodesSO>(UpcomingEpisodesSO.ResourcePath);
            Assert.IsNotNull(data, "Assets/Resources/UpcomingEpisodes.asset is missing");
            Assert.IsFalse(string.IsNullOrWhiteSpace(data.CardSummary), "the card on Home says nothing");
            Assert.IsTrue(data.Art, "the window's picture is missing");
            Assert.That(data.Parts.Count, Is.InRange(1, EpisodesRules.MostParts));
            foreach (var words in new[] { data.CardSummary, data.CardLine, data.Status, data.Title, data.Line,
                         data.TokensLine, data.HoldingOne, data.HoldingMany })
                StringAssert.DoesNotMatch(@"\$|20\d\d", words);
        }
    }
}
#endif
