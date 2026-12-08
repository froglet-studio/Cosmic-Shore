#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The reward popup (Docs/MENU_REDESIGN_B.md section 264.1, Frogma Rev 173): each rarity's reveal starts
    /// face down and ends at rest face up, the beats only the higher rarities have stay theirs, a Legendary dims the
    /// others and gives them back, deals stack four cards to a popup, and the shipped words have a preview deal.</summary>
    [TestFixture]
    public class RewardRevealTests
    {
        static readonly RewardTier[] All = { RewardTier.Common, RewardTier.Rare, RewardTier.Epic, RewardTier.Legendary };

        [Test]
        public void EveryReveal_StartsFaceDown_AndEndsFaceUpAtRest()
        {
            foreach (var tier in All)
            {
                var start = RewardReveal.Sample(tier, -0.01f);
                Assert.AreEqual(0f, start.FrontTurn, $"{tier} face shows before its reveal");
                Assert.AreEqual(0f, start.BackTurn, $"{tier} back has turned before its reveal");

                var end = RewardReveal.Sample(tier, RewardReveal.Duration(tier));
                Assert.AreEqual(1f, end.FrontTurn, $"{tier} face not up at the end");
                Assert.AreEqual(1f, end.Scale, 1e-4f, $"{tier} not back to its size");
                Assert.AreEqual(0f, end.Lift, 1e-4f, $"{tier} still lifted");
                Assert.Less(end.Burst1, 0f, $"{tier} burst left showing");
                Assert.AreEqual(0f, end.Rays, 1e-4f, $"{tier} rays left showing");
            }
        }

        [Test]
        public void TheBackTurnsAway_BeforeTheFaceTurnsIn()
        {
            foreach (var tier in All)
                for (float t = 0f; t < RewardReveal.Duration(tier); t += 0.02f)
                {
                    var p = RewardReveal.Sample(tier, t);
                    if (p.FrontTurn > 0f)
                        Assert.AreEqual(1f, p.BackTurn, 1e-3f, $"{tier} at {t:0.00}s shows both faces");
                }
        }

        [Test]
        public void HigherReveals_RunLonger()
        {
            for (int i = 1; i < All.Length; i++)
                Assert.Greater(RewardReveal.Duration(All[i]), RewardReveal.Duration(All[i - 1]));
        }

        [Test]
        public void EachBeat_BelongsToItsRarity()
        {
            bool Any(RewardTier tier, System.Func<RevealPose, bool> beat)
            {
                for (float t = 0f; t < RewardReveal.Duration(tier); t += 0.01f)
                    if (beat(RewardReveal.Sample(tier, t))) return true;
                return false;
            }

            Assert.IsFalse(Any(RewardTier.Common, p => p.Lift > 0f || p.Sheen >= 0f || p.Burst1 >= 0f), "Common is a plain flip");
            Assert.IsTrue(Any(RewardTier.Rare, p => p.Lift > 20f), "Rare lifts");
            Assert.IsTrue(Any(RewardTier.Rare, p => p.Sheen >= 0f), "Rare's sheen");
            Assert.IsTrue(Any(RewardTier.Epic, p => Mathf.Abs(p.ShakeX) > 3f), "Epic shakes");
            Assert.IsTrue(Any(RewardTier.Epic, p => p.Burst1 >= 0f && p.Trace > 0.5f), "Epic bursts and traces");
            Assert.IsFalse(Any(RewardTier.Epic, p => p.Burst2 >= 0f || p.Rays > 0f), "Epic has no second burst or rays");
            Assert.IsTrue(Any(RewardTier.Legendary, p => p.Scale > 1.1f && p.Rays > 0.5f), "Legendary rises as the rays turn in");
            Assert.IsTrue(Any(RewardTier.Legendary, p => p.Burst2 >= 0f), "Legendary's second burst");
            Assert.IsTrue(Any(RewardTier.Legendary, p => p.Pips > 0f && p.Pips < 4f), "Legendary's crest lights pip by pip");
        }

        [Test]
        public void ALegendary_DimsTheOthers_AndGivesThemBack()
        {
            Assert.AreEqual(1f, RewardReveal.DimOthers(-1f));
            Assert.AreEqual(0.28f, RewardReveal.DimOthers(RewardReveal.DimSeconds * 0.5f), 1e-4f);
            Assert.AreEqual(1f, RewardReveal.DimOthers(RewardReveal.DimSeconds));
        }

        [Test]
        public void CardsGrowTallerWithRarity()
        {
            Assert.AreEqual(420f, RewardReveal.CardHeight(RewardTier.Common));
            Assert.AreEqual(510f, RewardReveal.CardHeight(RewardTier.Legendary));
        }

        static RewardDeal Deal(string kicker, int cards)
        {
            var list = new List<RewardCard>();
            for (int i = 0; i < cards; i++) list.Add(new RewardCard { Name = kicker + i });
            return new RewardDeal(kicker, "result", list);
        }

        [Test]
        public void Deals_StackIntoOnePopup_FourCardsAtMost()
        {
            var waiting = new List<RewardDeal>();
            RewardCardsQueue.Merge(waiting, Deal("game", 2), 4);
            RewardCardsQueue.Merge(waiting, Deal("quest", 3), 4);
            Assert.AreEqual(2, waiting.Count);
            Assert.AreEqual(4, waiting[0].Cards.Count);
            Assert.AreEqual("game", waiting[0].Kicker, "the first deal's header stays");
            Assert.AreEqual(1, waiting[1].Cards.Count);
            Assert.AreEqual("quest", waiting[1].Kicker);
        }

        [Test]
        public void ThePopup_OpensOnlyOnACalmMenu()
        {
            Assert.IsTrue(RewardCardsQueue.ShouldOpen(true, false, false, false, false));
            Assert.IsFalse(RewardCardsQueue.ShouldOpen(false, false, false, false, false), "nothing waits");
            Assert.IsFalse(RewardCardsQueue.ShouldOpen(true, true, false, false, false), "a guided path");
            Assert.IsFalse(RewardCardsQueue.ShouldOpen(true, false, true, false, false), "in flight");
            Assert.IsFalse(RewardCardsQueue.ShouldOpen(true, false, false, true, false), "a window is open");
            Assert.IsFalse(RewardCardsQueue.ShouldOpen(true, false, false, false, true), "back to a card");
        }

        [Test]
        public void ShippedWords_HaveAPreviewOfEveryRarity()
        {
            var words = RewardCardsSO.Load();
            Assert.IsNotNull(words, $"Resources/{RewardCardsSO.ResourcePath} missing");
            Assert.IsFalse(string.IsNullOrEmpty(words.Title));
            foreach (var tier in All)
            {
                Assert.IsFalse(string.IsNullOrEmpty(words.RarityName(tier)), $"no name for {tier}");
                bool found = false;
                foreach (var c in words.Preview) found |= c.Tier == tier && c.Art;
                Assert.IsTrue(found, $"the preview has no {tier} card with a picture");
            }
        }
    }
}
#endif
