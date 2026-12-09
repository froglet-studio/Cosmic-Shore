#if UNITY_EDITOR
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
        const float W = 1800f, H = 584f, Scale = 1.18f, Aspect = 1.62f, Gap = 36f, Max = 340f, Lines = 124f;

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
        public void FourPilotsAreLimitedByHeightNotWidth()
        {
            // The board's Skim Race: four cards; at 584 units tall the winner's card sets the size.
            float w = ScoreboardTitleCards.BaseCardWidth(4, W, H, Scale, Aspect, Gap, Max, Lines);
            Assert.AreEqual((H - Lines) / (Scale * Aspect), w, 0.01f);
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
    }
}
#endif
