#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The generic rewards (Frogma Rev 186, Docs/UI/specs/rev186-generic-rewards.md): what pays once ever, once
    /// a session or once per title, that each keeps its own header in the reward popup, and that the shipped asset deals
    /// one Welcome card, the gift title, and no placeholder anywhere (Frogma Rev 190, Shombith 2026-12-12).</summary>
    [TestFixture]
    public class GenericRewardsTests
    {
        sealed class MemoryLedger : IGenericRewardLedger
        {
            public readonly HashSet<string> Keys = new();
            public bool Has(string key) => Keys.Contains(key);
            public void Add(string key) => Keys.Add(key);
        }

        [Test]
        public void OnceEverRewards_PayOnce_EvenInANewSession()
        {
            var ledger = new MemoryLedger();
            var rules = new GenericRewardRules(ledger);
            Assert.IsTrue(rules.TryEarn(GenericRewardKind.Welcome));
            Assert.IsFalse(rules.TryEarn(GenericRewardKind.Welcome));
            rules.ResetSession();
            Assert.IsFalse(rules.TryEarn(GenericRewardKind.Welcome), "the ledger outlives the session");
            Assert.IsFalse(new GenericRewardRules(ledger).TryEarn(GenericRewardKind.Welcome), "and the app");
            Assert.IsTrue(rules.TryEarn(GenericRewardKind.TrainingComplete));
        }

        [Test]
        public void TitleRewards_NeedAKey_AndPayOncePerKey()
        {
            var rules = new GenericRewardRules(new MemoryLedger());
            Assert.IsFalse(rules.TryEarn(GenericRewardKind.Unbroken), "no title, no reward");
            Assert.IsTrue(rules.TryEarn(GenericRewardKind.Unbroken, "victory.mvp"));
            Assert.IsFalse(rules.TryEarn(GenericRewardKind.Unbroken, "victory.mvp"), "once per title");
            Assert.IsTrue(rules.TryEarn(GenericRewardKind.Unbroken, "spirit.underdog"));
            Assert.IsTrue(rules.TryEarn(GenericRewardKind.NewLadderStep, "victory.mvp"), "kinds keep separate keys");
        }

        [Test]
        public void Matches_PayFirstWinOnce_AndOnARollOncePerSession()
        {
            var ledger = new MemoryLedger();
            var rules = new GenericRewardRules(ledger);
            var earned = new List<GenericRewardKind>();

            rules.NoteMatchFinished(false, 3, earned);
            CollectionAssert.IsEmpty(earned, "a loss earns nothing");
            rules.NoteMatchFinished(true, 3, earned);
            CollectionAssert.AreEqual(new[] { GenericRewardKind.FirstWin }, earned);
            rules.NoteMatchFinished(true, 3, earned);
            CollectionAssert.AreEqual(new[] { GenericRewardKind.OnARoll }, earned, "the third match; the first win is spent");
            rules.NoteMatchFinished(true, 3, earned);
            CollectionAssert.IsEmpty(earned, "once a session");

            rules.ResetSession();
            for (int i = 0; i < 2; i++) rules.NoteMatchFinished(false, 3, earned);
            CollectionAssert.IsEmpty(earned);
            rules.NoteMatchFinished(false, 3, earned);
            CollectionAssert.AreEqual(new[] { GenericRewardKind.OnARoll }, earned, "a new session pays again");
            Assert.IsFalse(ledger.Has(GenericRewardRules.KeyOf(GenericRewardKind.OnARoll, null)), "not kept on the device");
        }

        [Test]
        public void GenericDeals_KeepTheirOwnHeader_AndNothingJoinsThem()
        {
            RewardDeal Deal(string kicker, int n)
            {
                var list = new List<RewardCard>();
                for (int i = 0; i < n; i++) list.Add(new RewardCard());
                return new RewardDeal(kicker, "result", list);
            }

            var waiting = new List<RewardDeal>();
            RewardCardsQueue.Merge(waiting, Deal("welcome", 3), 4, ownHeader: true);
            RewardCardsQueue.Merge(waiting, Deal("training", 2), 4, ownHeader: true);
            RewardCardsQueue.Merge(waiting, Deal("game", 1), 4);
            RewardCardsQueue.Merge(waiting, Deal("quest", 1), 4);
            Assert.AreEqual(3, waiting.Count);
            Assert.AreEqual(("welcome", 3), (waiting[0].Kicker, waiting[0].Cards.Count));
            Assert.AreEqual(("training", 2), (waiting[1].Kicker, waiting[1].Cards.Count));
            Assert.AreEqual(("game", 2), (waiting[2].Kicker, waiting[2].Cards.Count), "ordinary deals still stack");
        }

        [Test]
        public void ShippedAsset_DealsOneWelcomeTitle_AndNoPlaceholder()
        {
            var words = GenericRewardsSO.Load();
            Assert.IsNotNull(words, $"Resources/{GenericRewardsSO.ResourcePath}");
            Assert.IsTrue(words.Live, "the Welcome reward is real (Rev 190)");
            Assert.AreEqual("MainQuest", words.TrainingQuestId);
            Assert.AreEqual(5, words.OnARollMatches);

            var welcome = words.Find(GenericRewardKind.Welcome);
            Assert.IsNotNull(welcome);
            Assert.AreEqual(1, welcome.Cards.Count, "one reward, not three (Shombith, 2026-12-12)");
            Assert.AreEqual("welcome", welcome.Cards[0].TitleKey);
            Assert.AreEqual("welcome", welcome.GiftTitle);
            Assert.AreEqual(RewardDealGoTo.ProfileCustomize, welcome.GoTo, "Wear it opens Customize");
            Assert.IsNotEmpty(welcome.GoLabel);
            Assert.IsNotEmpty(welcome.LaterLabel);
            var catalog = Titles.TitleCatalogSO.Load();
            Assert.IsTrue(catalog && catalog.TryGetGift(welcome.GiftTitle, out _), "the gift is in the title catalog");

            foreach (GenericRewardKind kind in Enum.GetValues(typeof(GenericRewardKind)))
            {
                var entry = words.Find(kind);
                Assert.IsNotNull(entry, kind.ToString());
                Assert.IsNotEmpty(entry.Kicker, kind.ToString());
                foreach (var card in entry.Cards)
                    foreach (var w in new[] { card.Kind, card.Name, card.Line, card.Amount })
                        StringAssert.DoesNotContain("placeholder", (w ?? string.Empty).ToLowerInvariant(), kind.ToString());
                if (kind != GenericRewardKind.Welcome)
                    Assert.IsEmpty(entry.Cards, kind + " gives nothing until its reward is named, so it shows nothing");
            }
        }

        [Test]
        public void AKindThatGivesNothing_IsNotRecorded_SoItStillPaysLater()
        {
            var ledger = new MemoryLedger();
            var rules = new GenericRewardRules(ledger);
            var earned = new List<GenericRewardKind>();
            rules.NoteMatchFinished(true, 1, earned, _ => false);
            CollectionAssert.IsEmpty(earned);
            Assert.IsFalse(ledger.Has(GenericRewardRules.KeyOf(GenericRewardKind.FirstWin, null)), "first win not spent");
            rules.NoteMatchFinished(true, 1, earned, _ => true);
            CollectionAssert.AreEqual(new[] { GenericRewardKind.FirstWin, GenericRewardKind.OnARoll }, earned);
        }

        [Test]
        public void AGiftKey_MakesANewLedgerKey_AndDealsKeepTheirButtons()
        {
            Assert.AreEqual("0", GenericRewardRules.KeyOf(GenericRewardKind.Welcome, null));
            Assert.AreEqual("0.welcome", GenericRewardRules.KeyOf(GenericRewardKind.Welcome, "welcome"),
                "the old three-card welcome does not spend the new one");

            var deal = new RewardDeal("Welcome reward", null, new[] { new RewardCard { TitleKey = "welcome" } })
            {
                Headline = "Welcome", GoTo = RewardDealGoTo.ProfileCustomize, GoLabel = "Wear it", LaterLabel = "Later",
            };
            var waiting = new List<RewardDeal>();
            RewardCardsQueue.Merge(waiting, deal, 4, ownHeader: true);
            Assert.AreEqual(("Welcome", RewardDealGoTo.ProfileCustomize, "Wear it", "Later"),
                (waiting[0].Headline, waiting[0].GoTo, waiting[0].GoLabel, waiting[0].LaterLabel));
        }
    }
}
#endif
