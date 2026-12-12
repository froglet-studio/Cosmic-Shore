#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Titles;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The title system's rules (Docs/Titles/TITLE_CODEX.md): who gets which title at the end of a match, how a title's
    /// rarity climbs, the ladders, the shipped catalog, and the card's data and compact form. The server's counting is
    /// tested by <c>node Tools/UGS/CloudCode/titles.test.cjs</c>.
    /// </summary>
    [TestFixture]
    public class TitleSystemTests
    {
        TitleCatalogSO _catalog;

        [SetUp]
        public void SetUp()
        {
            _catalog = ScriptableObject.CreateInstance<TitleCatalogSO>();
            _catalog.SetForTests(
                new List<TitleFamilyWords> { new() { Family = TitleFamily.Combat, Name = "Combat" } },
                new List<MatchTitleDef>
                {
                    new() { Key = "mvp", Family = TitleFamily.Victory, Stat = TitleStat.FirstPlace, Name = "MVP" },
                    new() { Key = "photo", Family = TitleFamily.Victory, Stat = TitleStat.CloseSecond, Floor = 0.02f, Name = "Photo Finish" },
                    new() { Key = "jouster", Family = TitleFamily.Combat, Stat = TitleStat.Jousts, Floor = 2, Name = "Jouster" },
                    new() { Key = "magpie", Family = TitleFamily.Collector, Stat = TitleStat.CrystalsCollected, Floor = 3, Name = "Crystal Magpie" },
                    new() { Key = "scenic", Family = TitleFamily.Spirit, Stat = TitleStat.LastAndFinished, Name = "Scenic Route" },
                    new() { Key = "wingman", Family = TitleFamily.Spirit, Stat = TitleStat.WinningTeamNoOther, Name = "Wingman" },
                    new() { Key = "busy", Family = TitleFamily.Spirit, Stat = TitleStat.AbilityTime, Name = "Busy Hands" },
                },
                new List<LadderDef>
                {
                    new()
                    {
                        Key = "joust", Family = TitleFamily.Combat, Source = TitleLadderSource.SquirrelJoustsWon, Short = "Jousts",
                        Steps = new[]
                        {
                            new LadderStepDef { Name = "Joust Squire", At = 50, Rarity = TitleRarity.Common },
                            new LadderStepDef { Name = "Skilled Jouster", At = 250, Rarity = TitleRarity.Rare },
                            new LadderStepDef { Name = "Expert Jouster", At = 500, Rarity = TitleRarity.Epic },
                            new LadderStepDef { Name = "Master Squirrel Jouster", At = 1000, Rarity = TitleRarity.Legendary },
                        },
                    },
                    new()
                    {
                        Key = "hull", Family = TitleFamily.Flight, Source = TitleLadderSource.GamesInOneVessel, PerVessel = true,
                        Steps = new[] { new LadderStepDef { Name = "{vessel} Pilot", At = 25, Rarity = TitleRarity.Common } },
                    },
                },
                new[] { "Common", "Rare", "Epic", "Legendary" }, "Unbroken {title}");
        }

        [TearDown]
        public void TearDown() => Object.DestroyImmediate(_catalog);

        static MatchTitlePilot Pilot(string name, int rank, float score, Domains domain = Domains.Jade, float jousts = 0,
            float crystals = 0, float ability = 0)
        {
            var p = new MatchTitlePilot { Name = name, Rank = rank, Score = score, Domain = domain };
            p.Stats[TitleStat.Jousts] = jousts;
            p.Stats[TitleStat.CrystalsCollected] = crystals;
            p.Stats[TitleStat.AbilityTime] = ability;
            return p;
        }

        static string KeyOf(List<MatchTitleAward> awards, string name) => awards.Find(a => a.PlayerName == name).Title.Key;

        // ----- The pick -----

        [Test]
        public void FirstPlaceIsMvp_AndEveryPilotGetsOneTitle()
        {
            var pilots = new List<MatchTitlePilot>
            {
                Pilot("A", 1, 100, jousts: 5), Pilot("B", 2, 50, jousts: 1, crystals: 9), Pilot("C", 3, 10),
            };
            var awards = MatchTitlePicker.Pick(_catalog, pilots, false);
            Assert.AreEqual(3, awards.Count);
            Assert.AreEqual("mvp", KeyOf(awards, "A"));
            Assert.IsTrue(awards.Find(a => a.PlayerName == "A").IsMvp);
            Assert.AreEqual("magpie", KeyOf(awards, "B"), "B led crystals over its floor");
            Assert.AreEqual("scenic", KeyOf(awards, "C"), "last and finished, led nothing that was left");
        }

        [Test]
        public void ATitleWhoseLeaderHoldsOneIsNotGiven()
        {
            var pilots = new List<MatchTitlePilot> { Pilot("A", 1, 100, jousts: 5), Pilot("B", 2, 10, ability: 1) };
            var awards = MatchTitlePicker.Pick(_catalog, pilots, false);
            Assert.AreEqual("mvp", KeyOf(awards, "A"));
            Assert.IsFalse(awards.Exists(a => a.Title.Key == "jouster"), "A led jousts but already holds MVP");
        }

        [Test]
        public void ALeadBelowItsFloorIsNotGiven()
        {
            var pilots = new List<MatchTitlePilot> { Pilot("A", 1, 100), Pilot("B", 2, 10, jousts: 1), Pilot("C", 3, 5) };
            var awards = MatchTitlePicker.Pick(_catalog, pilots, false);
            Assert.AreNotEqual("jouster", KeyOf(awards, "B"), "1 joust is under the floor of 2");
        }

        [Test]
        public void PhotoFinishIsSecondWithinTheFloor()
        {
            var close = MatchTitlePicker.Pick(_catalog, new List<MatchTitlePilot> { Pilot("A", 1, 100), Pilot("B", 2, 99), Pilot("C", 3, 3) }, false);
            Assert.AreEqual("photo", KeyOf(close, "B"));
            var far = MatchTitlePicker.Pick(_catalog, new List<MatchTitlePilot> { Pilot("A", 1, 100), Pilot("B", 2, 90), Pilot("C", 3, 3) }, false);
            Assert.AreNotEqual("photo", KeyOf(far, "B"));
        }

        [Test]
        public void TeamGame_MvpIsTheBestPlacedWinner_AndWinnersWithNothingAreWingmen()
        {
            var pilots = new List<MatchTitlePilot>
            {
                Pilot("Ruby1", 1, 100, Domains.Ruby), Pilot("Jade1", 2, 90, Domains.Jade),
                Pilot("Jade2", 3, 20, Domains.Jade), Pilot("Ruby2", 4, 10, Domains.Ruby),
            };
            pilots[1].OnWinningTeam = pilots[2].OnWinningTeam = true;
            var awards = MatchTitlePicker.Pick(_catalog, pilots, true);
            Assert.AreEqual("mvp", KeyOf(awards, "Jade1"));
            Assert.AreEqual("wingman", KeyOf(awards, "Jade2"));
            Assert.AreEqual("scenic", KeyOf(awards, "Ruby2"));
            Assert.AreEqual("busy", KeyOf(awards, "Ruby1"), "nobody leaves empty");
        }

        [Test]
        public void TiesGoToTheHigherPlace()
        {
            var pilots = new List<MatchTitlePilot>
            {
                Pilot("A", 1, 100), Pilot("B", 2, 50, crystals: 5), Pilot("C", 3, 40, crystals: 5), Pilot("D", 4, 1),
            };
            var awards = MatchTitlePicker.Pick(_catalog, pilots, false);
            Assert.AreEqual("magpie", KeyOf(awards, "B"));
        }

        [Test]
        public void ThePickIsTheSameOnEveryPeer()
        {
            List<MatchTitlePilot> Make() => new()
            {
                Pilot("A", 1, 100, jousts: 3, crystals: 4), Pilot("B", 2, 60, jousts: 6), Pilot("C", 3, 50, crystals: 7, ability: 2),
            };
            var one = MatchTitlePicker.Pick(_catalog, Make(), false);
            var two = MatchTitlePicker.Pick(_catalog, Make(), false);
            for (int i = 0; i < one.Count; i++) Assert.AreEqual(one[i].Title, two[i].Title);
        }

        // ----- Rarity and ladders -----

        [Test]
        public void MatchRarity_OnceTenFiftyUnbroken()
        {
            Assert.IsFalse(TitleProgress.TryMatchRarity(0, false, 10, 50, out _));
            TitleProgress.TryMatchRarity(1, false, 10, 50, out var r1);
            TitleProgress.TryMatchRarity(10, false, 10, 50, out var r10);
            TitleProgress.TryMatchRarity(50, false, 10, 50, out var r50);
            TitleProgress.TryMatchRarity(3, true, 10, 50, out var unbroken);
            Assert.AreEqual(TitleRarity.Common, r1);
            Assert.AreEqual(TitleRarity.Rare, r10);
            Assert.AreEqual(TitleRarity.Epic, r50);
            Assert.AreEqual(TitleRarity.Legendary, unbroken);
        }

        [Test]
        public void Ladders_ReadTheSavedNumbers_PerVesselOncePerVessel()
        {
            var hangar = new HangarCloudData();
            var squirrel = hangar.GetOrCreate("Squirrel");
            squirrel.Counters["JoustsWon"] = 300;
            squirrel.GamesPlayed = 30;
            hangar.GetOrCreate("Manta").GamesPlayed = 3;

            var earned = TitleProgress.Earned(_catalog, null, hangar, null);
            Assert.AreEqual(new TitleRef("ladder.joust", TitleRarity.Rare), TitleProgress.Held(earned, "ladder.joust"));
            Assert.IsFalse(TitleProgress.Held(earned, "ladder.hull.Squirrel").IsEmpty);
            Assert.IsTrue(TitleProgress.Held(earned, "ladder.hull.Manta").IsEmpty);
        }

        [Test]
        public void Describe_UnbrokenAndVesselNames()
        {
            Assert.AreEqual("Unbroken Jouster", _catalog.Describe(new TitleRef("jouster", TitleRarity.Legendary)).Name);
            Assert.AreEqual("Jouster", _catalog.Describe(new TitleRef("jouster", TitleRarity.Epic)).Name);
            var hull = _catalog.Describe(new TitleRef("ladder.hull.Orca", TitleRarity.Common));
            Assert.AreEqual("Orca Pilot", hull.Name);
            Assert.IsTrue(hull.IsLadder);
            Assert.IsFalse(_catalog.TryDescribe(new TitleRef("ladder.hull", TitleRarity.Common), out _), "a per-vessel ladder needs its vessel");
            Assert.IsFalse(_catalog.TryDescribe(new TitleRef("nope", TitleRarity.Common), out _));
        }

        [Test]
        public void TitleRef_RoundTrips()
        {
            var t = new TitleRef("ladder.hull.Brittle Star", TitleRarity.Epic);
            Assert.AreEqual(t, TitleRef.Parse(t.ToString()));
            Assert.IsTrue(TitleRef.Parse("garbage").IsEmpty);
            Assert.IsTrue(TitleRef.Parse("mvp@9").IsEmpty);
        }

        // ----- The shipped catalog -----

        [Test]
        public void ShippedCatalog_HoldsTheCodex()
        {
            var shipped = Resources.Load<TitleCatalogSO>(TitleCatalogSO.ResourcePath);
            Assert.IsNotNull(shipped, "Assets/Resources/Titles/TitleCatalog.asset: run Tools/Build/author_title_catalog.py");
            Assert.AreEqual(25, shipped.MatchTitles.Count);
            Assert.AreEqual(8, shipped.Ladders.Count);
            var keys = new HashSet<string>();
            foreach (var m in shipped.MatchTitles)
            {
                Assert.IsTrue(keys.Add(m.Key), "duplicate key " + m.Key);
                Assert.IsFalse(string.IsNullOrEmpty(m.Name), m.Key + " has no name");
                Assert.AreNotEqual(TitleStat.None, m.Stat, m.Key + " measures nothing");
            }
            foreach (var l in shipped.Ladders)
            {
                Assert.AreEqual(4, l.Steps.Length, l.Key);
                for (int i = 1; i < l.Steps.Length; i++) Assert.Greater(l.Steps[i].At, l.Steps[i - 1].At, l.Key);
            }
            Assert.AreEqual("Unbroken MVP", shipped.Describe(new TitleRef("mvp", TitleRarity.Legendary)).Name);
            Assert.IsTrue(shipped.TryGetGift("welcome", out var welcome), "the Welcome reward's gift title (Rev 190)");
            Assert.AreEqual(TitleRarity.Common, welcome.Rarity);
            Assert.IsFalse(string.IsNullOrEmpty(welcome.Name));
            Assert.IsFalse(keys.Contains("welcome"), "a gift key is not a match key");
        }

        [Test]
        public void GiftTitles_AreHeldFromTheProfile_AtTheirOwnRarity()
        {
            _catalog.SetForTests(new List<TitleFamilyWords>(), new List<MatchTitleDef>(), new List<LadderDef>(),
                new[] { "Common", "Rare", "Epic", "Legendary" }, "Unbroken {title}",
                new List<GiftTitleDef> { new() { Key = "welcome", Family = TitleFamily.Spirit, Name = "Welcome Aboard" } });
            var profile = new PlayerProfileData();
            Assert.IsEmpty(TitleProgress.Earned(_catalog, null, null, profile), "not given yet");

            profile.Identity.GiftTitles.Add("welcome");
            profile.Identity.GiftTitles.Add("unknown");
            var earned = TitleProgress.Earned(_catalog, null, null, profile);
            CollectionAssert.AreEqual(new[] { new TitleRef("welcome", TitleRarity.Common) }, earned, "unknown keys are dropped");

            var words = _catalog.Describe(earned[0]);
            Assert.AreEqual("Welcome Aboard", words.Name);
            Assert.IsTrue(words.IsGift);
            Assert.IsFalse(words.IsLadder);
            Assert.IsTrue(_catalog.Has("welcome"));
            Assert.AreEqual(1, _catalog.Count);
        }

        // ----- The card's data -----

        [Test]
        public void CardData_CompactRoundTrips_AndStaysSmall()
        {
            var card = TitleCardData.Plain("Kestrel", Domains.Ruby, VesselClassType.Squirrel, false);
            card.PilotId = "delmira";
            card.AvatarId = 7;
            card.Banner = new TitleRef("ladder.joust", TitleRarity.Legendary);
            card.Badges = new[] { new TitleRef("mvp", TitleRarity.Epic), new TitleRef("jouster", TitleRarity.Rare) };
            card.Trackers = new[] { new TitleTracker("Jousts", "1,284"), new TitleTracker("MVPs", "88") };
            card.HasTheme = true;
            card.Theme = TitleFamily.Combat;

            string compact = card.ToCompact();
            Assert.IsTrue(TitleCardData.TryFromCompact(compact, out var back));
            Assert.AreEqual("Kestrel", back.Callsign);
            Assert.AreEqual(Domains.Ruby, back.Domain);
            Assert.AreEqual(VesselClassType.Squirrel, back.Vessel);
            Assert.AreEqual(card.Banner, back.Banner);
            Assert.AreEqual(2, back.Badges.Length);
            Assert.AreEqual("1,284", back.Trackers[0].Value);
            Assert.IsTrue(back.HasTheme);
            Assert.AreEqual(TitleFamily.Combat, back.Theme);
            Assert.IsFalse(TitleCardData.TryFromCompact("not json", out _));

            card.Trackers = new[] { new TitleTracker(new string('x', 400), new string('y', 400)) };
            Assert.LessOrEqual(System.Text.Encoding.UTF8.GetByteCount(card.ToCompact()), TitleCardData.MaxCompactBytes);
        }

        [Test]
        public void CardData_Build_DropsUnheldPicks_AndShowsTheBestHeldWhenNoBanner()
        {
            var profile = new PlayerProfileData();
            profile.Identity.DisplayName = "Marlo";
            var picks = new ProfileDisplay { Banner = "", Badges = new List<string> { "mvp", "jouster" }, Theme = "flight" };
            var earned = new List<TitleRef> { new("jouster", TitleRarity.Rare), new("ladder.joust", TitleRarity.Epic) };
            var card = TitleCardData.Build(_catalog, picks, profile, null, new TitleData(), earned);
            Assert.AreEqual("Marlo", card.Callsign);
            Assert.AreEqual(new TitleRef("ladder.joust", TitleRarity.Epic), card.Banner);
            Assert.AreEqual(1, card.Badges.Length, "mvp is not held");
            Assert.AreEqual(TitleFamily.Flight, card.Theme);
            Assert.IsTrue(card.IsYou);
            Assert.AreEqual("Jousts", card.Trackers[0].Label, "no trackers picked: the first ladders");
        }
    }
}
#endif
