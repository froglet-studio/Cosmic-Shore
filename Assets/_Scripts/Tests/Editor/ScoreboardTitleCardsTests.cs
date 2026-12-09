#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Titles;
using CosmicShore.UI;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The title scoreboard's rules (Rev 186 "Score", Docs/UI/specs/r186-title-scoreboard.md): the row of cards fits the
    /// layer for any number of pilots with the winner's card wider, the count line's ordinals, and the flip's turn.
    /// </summary>
    public class ScoreboardTitleCardsTests
    {
        const float W = 1800f, H = 774f, Scale = 1.18f, Aspect = 1.62f, Gap = 36f, Max = 340f, Lines = 124f;

        [TestCase(1)]
        [TestCase(2)]
        [TestCase(4)]
        [TestCase(6)]
        [TestCase(9)]
        public void TheRowFitsTheLayer(int pilots)
        {
            float w = ScoreboardTitleCards.BaseCardWidth(pilots, W, H, Scale, Aspect, Gap, Max, Lines);
            Assert.Greater(w, 0f);
            Assert.LessOrEqual(w, Max);
            Assert.LessOrEqual(ScoreboardTitleCards.RowWidth(pilots, w, Scale, Gap), W + 0.01f, "the row spills past the layer");
            Assert.LessOrEqual(w * Scale * Aspect + Lines, H + 0.01f, "the winner's card spills under the buttons");
        }

        [Test]
        public void FourPilotsGetTheBoardsSizes()
        {
            // The board's Skim Race: four cards, 400 for the winner and 340 for the rest.
            float w = ScoreboardTitleCards.BaseCardWidth(4, W, H, Scale, Aspect, Gap, Max, Lines);
            Assert.AreEqual(340f, w, 0.01f);
            Assert.AreEqual(401.2f, w * Scale, 0.1f);
        }

        [Test]
        public void ShortLayersAreLimitedByHeight()
        {
            float w = ScoreboardTitleCards.BaseCardWidth(4, W, 584f, Scale, Aspect, Gap, Max, Lines);
            Assert.AreEqual((584f - Lines) / (Scale * Aspect), w, 0.01f);
        }

        [Test]
        public void NinePilotsAreLimitedByWidth()
        {
            float w = ScoreboardTitleCards.BaseCardWidth(9, W, H, Scale, Aspect, Gap, Max, Lines);
            Assert.AreEqual(W, ScoreboardTitleCards.RowWidth(9, w, Scale, Gap), 0.01f);
        }

        [Test]
        public void NoPilotsNoRow()
        {
            Assert.AreEqual(0f, ScoreboardTitleCards.BaseCardWidth(0, W, H, Scale, Aspect, Gap, Max, Lines));
            Assert.AreEqual(0f, ScoreboardTitleCards.RowWidth(0, 100f, Scale, Gap));
        }

        static readonly string[] Endings = { "th", "st", "nd", "rd" };

        [TestCase(1, "1st")]
        [TestCase(2, "2nd")]
        [TestCase(3, "3rd")]
        [TestCase(4, "4th")]
        [TestCase(11, "11th")]
        [TestCase(12, "12th")]
        [TestCase(13, "13th")]
        [TestCase(21, "21st")]
        [TestCase(88, "88th")]
        [TestCase(101, "101st")]
        [TestCase(112, "112th")]
        public void OrdinalsFollowEnglish(int n, string expected) =>
            Assert.AreEqual(expected, ScoreboardTitleCards.Ordinal(n, Endings));

        [Test]
        public void OrdinalsWithoutEndingsAreTheNumber() =>
            Assert.AreEqual("7", ScoreboardTitleCards.Ordinal(7, null));

        [Test]
        public void TheCardTurnsFromEdgeOnToFaceOn()
        {
            Assert.AreEqual(90f, ScoreboardTitleColumn.FlipAngle(0f));
            Assert.AreEqual(45f, ScoreboardTitleColumn.FlipAngle(0.5f));
            Assert.AreEqual(0f, ScoreboardTitleColumn.FlipAngle(1f));
            Assert.AreEqual(0f, ScoreboardTitleColumn.FlipAngle(2f));
        }
        static ScoreResult R(int rank, string name, string score = "1:00.00", string secondary = null) =>
            new(rank, name, Domains.Jade, 0f, score, secondary);

        static MatchTitleAward A(string name, string key) =>
            new(name, "", false, Domains.Jade, 1, new TitleRef(key, TitleRarity.Common), 0f, false, 0);

        [Test]
        public void AwardsFollowTheResultsOrder()
        {
            var results = new List<ScoreResult> { R(1, "Kestrel"), R(2, "Marlo") };
            var awards = new List<MatchTitleAward> { A("Marlo", "jouster"), A("Kestrel", "mvp") };
            var m = ScoreboardTitleCards.Match(results, awards);
            Assert.IsNotNull(m);
            Assert.AreEqual("mvp", m[0].Title.Key);
            Assert.AreEqual("jouster", m[1].Title.Key);
        }

        [Test]
        public void APilotWithoutATitleKeepsTheLadder()
        {
            var results = new List<ScoreResult> { R(1, "Kestrel"), R(2, "Marlo") };
            Assert.IsNull(ScoreboardTitleCards.Match(results, new List<MatchTitleAward> { A("Kestrel", "mvp") }));
            Assert.IsNull(ScoreboardTitleCards.Match(results, new List<MatchTitleAward>()));
            Assert.IsNull(ScoreboardTitleCards.Match(new List<ScoreResult>(), new List<MatchTitleAward> { A("Kestrel", "mvp") }));
        }

        [Test]
        public void TrackersAreTheScoreThenTheCounts()
        {
            var t = ScoreboardTitleCards.Trackers(R(1, "Kestrel", "2:41.07", "14 Crystals\n5 Jousts\n2 Skims"), "Score");
            Assert.AreEqual(3, t.Length);
            Assert.AreEqual("Score", t[0].Label);
            Assert.AreEqual("2:41.07", t[0].Value);
            Assert.AreEqual("Crystals", t[1].Label);
            Assert.AreEqual("14", t[1].Value);
            Assert.AreEqual("Jousts", t[2].Label);
        }

        [TestCase("1,204 Volume", true, "1,204", "Volume")]
        [TestCase("Crystals Left", false, null, null)]
        [TestCase("15", false, null, null)]
        [TestCase("", false, null, null)]
        public void CountsSplitIntoNumberAndWords(string line, bool ok, string value, string label)
        {
            Assert.AreEqual(ok, ScoreboardTitleCards.TrySplitCount(line, out var v, out var l));
            Assert.AreEqual(value, v);
            Assert.AreEqual(label, l);
        }

        [Test]
        public void ValuesAreWrittenInFull()
        {
            Assert.AreEqual("6.9", ScoreboardTitleCards.FormatValue(TitleStat.LongestDrift, 6.94f));
            Assert.AreEqual("44,500", ScoreboardTitleCards.FormatValue(TitleStat.VolumeBuilt, 44500f));
            Assert.AreEqual("7", ScoreboardTitleCards.FormatValue(TitleStat.Jousts, 7f));
        }
    }
}
#endif
