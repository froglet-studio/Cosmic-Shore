#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What the arcade configure panel SHOWS for an AI seat is what that seat FLIES when Start is pressed without
    /// touching anything (Yash, 2026-12-05). The panel draws each seat with <see cref="ArcadeSeatTerms"/> and the
    /// launch writes with <see cref="ArcadeSeatTerms.WriteAiSeats"/>; these tests hold the two together, seat by
    /// seat, and each carries the negative control that the shape it replaced fails.
    /// </summary>
    public class ConfigureShownDefaultsTests
    {
        ArcadeGameConfigSO _config;
        GameDataSO _gameData;

        [SetUp]
        public void SetUp()
        {
            _config = ScriptableObject.CreateInstance<ArcadeGameConfigSO>();
            _gameData = ScriptableObject.CreateInstance<GameDataSO>();
        }

        [TearDown]
        public void TearDown()
        {
            Object.DestroyImmediate(_config);
            Object.DestroyImmediate(_gameData);
        }

        // ── AI domains ──────────────────────────────────────────────────────

        [Test]
        public void AiDomains_EverySeatLaunchesOnTheDomainItShows()
        {
            // Yash's 1v1v1: the pilot on Jade, the card's first AI placed on Ruby, Add AI put the second on Gold.
            _config.AIDomains.AddRange(new[] { Domains.Ruby, Domains.Gold });

            ArcadeSeatTerms.WriteAiSeats(_config, _gameData, offersDifficulty: true, alliesPickHulls: false);

            Assert.AreEqual(2, _gameData.RequestedAIDomains.Count);
            for (int i = 0; i < _config.AIDomains.Count; i++)
            {
                // The draw a seat would get if it had no placement: a different team, which must lose to the placement.
                var shown = ArcadeSeatTerms.ShownAiDomain(_config.AIDomains, i, drawn: Domains.Jade);
                Assert.AreEqual(shown, _gameData.RequestedAIDomains[i], $"AI seat {i}");
            }
            Assert.AreEqual(Domains.Gold, _gameData.RequestedAIDomains[1], "the AI the panel showed on Gold flies Gold");
        }

        [Test]
        public void AiDomains_AnUnplacedSeatShowsTheDrawAndIsNotAPlacement()
        {
            var placed = new List<Domains> { Domains.Ruby, Domains.Blue };
            Assert.IsTrue(ArcadeSeatTerms.IsPlaced(placed, 0));
            Assert.IsFalse(ArcadeSeatTerms.IsPlaced(placed, 1), "Blue is no placement");
            Assert.IsFalse(ArcadeSeatTerms.IsPlaced(placed, 2), "past the end is no placement");
            Assert.AreEqual(Domains.Gold, ArcadeSeatTerms.ShownAiDomain(placed, 1, Domains.Gold));
            Assert.AreEqual(Domains.Gold, ArcadeSeatTerms.ShownAiDomain(placed, 2, Domains.Gold));
        }

        [Test]
        public void FirstMismatch_FindsTheSeatThatMoved_AndACountThatChanged()
        {
            var shown = new List<Domains> { Domains.Ruby, Domains.Gold };
            Assert.AreEqual(-1, ArcadeSeatTerms.FirstMismatch(shown, new List<Domains> { Domains.Ruby, Domains.Gold }));
            // Negative control: the reported roster (shown Ruby + Gold, flown Ruby + Jade) is caught at seat 1.
            Assert.AreEqual(1, ArcadeSeatTerms.FirstMismatch(shown, new List<Domains> { Domains.Ruby, Domains.Jade }));
            Assert.AreEqual(1, ArcadeSeatTerms.FirstMismatch(shown, new List<Domains> { Domains.Ruby }), "a dropped seat");
            Assert.AreEqual(0, ArcadeSeatTerms.FirstMismatch(shown, null), "nothing launched");
            Assert.AreEqual(-1, ArcadeSeatTerms.FirstMismatch(null, new List<Domains>()));
        }

        // ── AI difficulty ───────────────────────────────────────────────────

        [Test]
        public void AiDifficulty_EveryPedestalNamesTheLevelItsSeatFlies_WhileAnotherAiIsPicked()
        {
            // The card is Medium; AI 0 was set to Hard on its own; AI 1 was never touched.
            _config.AIDifficulty = AIDifficulty.Medium;
            _config.AIDomains.AddRange(new[] { Domains.Ruby, Domains.Gold });
            _config.SyncAIVesselSlots();
            _config.AIDifficulties[0] = AIDifficulty.Hard;

            ArcadeSeatTerms.WriteAiSeats(_config, _gameData, offersDifficulty: true, alliesPickHulls: false);

            // With AI 0's pedestal picked, the difficulty row lights AI 0's level, and the lineup re-resolves an
            // AI's shown level against that lit level (ConfigureSeatLineup.AiStatus: ForSeat(seat, card)).
            var rowLit = _config.AIDifficultyAt(0);
            Assert.AreEqual(AIDifficulty.Hard, rowLit);

            for (int i = 0; i < _config.AIDomains.Count; i++)
            {
                var pedestal = AIDifficultyRules.ForSeat(ArcadeSeatTerms.ShownAiDifficulty(_config, i, offered: true), rowLit);
                Assert.AreEqual(_gameData.RequestedAIDifficultyAt(i), pedestal, $"AI seat {i}");
            }
            Assert.AreEqual(AIDifficulty.Medium, _gameData.RequestedAIDifficultyAt(1), "the untouched AI flies the card's level");

            // Negative control: the pedestal used to carry the RAW entry (0 for an untouched AI), which re-resolved
            // to the picked AI's Hard while the seat flew Medium.
            var old = AIDifficultyRules.ForSeat(_config.AIDifficulties[1], rowLit);
            Assert.AreNotEqual(_gameData.RequestedAIDifficultyAt(1), old);
        }

        [Test]
        public void AiDifficulty_ACardThatDoesNotOfferItLaunchesTheDefault_AndNamesNoLevel()
        {
            _config.AIDifficulty = AIDifficulty.Hard;     // remembered from a card that offered it
            _config.AIDomains.Add(Domains.Ruby);
            _config.SyncAIVesselSlots();
            _config.AIDifficulties[0] = AIDifficulty.Easy;

            ArcadeSeatTerms.WriteAiSeats(_config, _gameData, offersDifficulty: false, alliesPickHulls: false);

            Assert.AreEqual((AIDifficulty)0, ArcadeSeatTerms.ShownAiDifficulty(_config, 0, offered: false));
            Assert.AreEqual(AIDifficultyRules.Default, _gameData.RequestedAIDifficultyAt(0));
        }

        // ── AI pilots ───────────────────────────────────────────────────────

        static SO_AIProfileList MakeProfiles(params string[] names)
        {
            var list = ScriptableObject.CreateInstance<SO_AIProfileList>();
            var profiles = new List<AIProfile>();
            foreach (var n in names) profiles.Add(new AIProfile { Name = n });
            typeof(SO_AIProfileList).GetField("aiProfiles", BindingFlags.NonPublic | BindingFlags.Instance)
                .SetValue(list, profiles);
            return list;
        }

        [Test]
        public void AiPilot_TheMatchSeatsThePilotTheSeatShows()
        {
            var list = MakeProfiles("Ash", "Birch", "Cedar");
            try
            {
                // The spawner names bot i from ForSeats(count)[i]; the pedestal draws ForSeat(i)'s portrait.
                var seated = list.ForSeats(5);
                Assert.AreEqual(5, seated.Count);
                for (int i = 0; i < seated.Count; i++)
                    Assert.AreEqual(list.ForSeat(i)?.Name, seated[i].Name, $"AI seat {i}");
                Assert.AreEqual("Ash", list.ForSeat(3)?.Name, "more seats than pilots wrap round");
                Assert.AreEqual("Cedar", list.ForSeat(-1)?.Name);

                // Negative control: the random draw the spawner used put another pilot on some seat for most seeds.
                bool anyDiffers = false;
                for (int seed = 1; seed <= 20 && !anyDiffers; seed++)
                {
                    Random.InitState(seed);
                    var drawn = list.PickRandom(3);
                    for (int i = 0; i < 3; i++)
                        if (drawn[i].Name != list.ForSeat(i)?.Name) anyDiffers = true;
                }
                Assert.IsTrue(anyDiffers, "the old draw could seat a pilot other than the one shown");
            }
            finally
            {
                Object.DestroyImmediate(list);
            }
        }

        [Test]
        public void AiPilot_AnEmptyListSeatsNoProfile()
        {
            var list = MakeProfiles();
            try
            {
                Assert.IsNull(list.ForSeat(0));
                Assert.AreEqual(0, list.ForSeats(3).Count);
            }
            finally
            {
                Object.DestroyImmediate(list);
            }
        }

        /// <summary>
        /// The pedestal and the spawner can only agree on a pilot when they read the same list: every configure
        /// panel's lineup (aiProfiles) and every game scene's AI spawner (aiProfileList) that names a list names
        /// the same one.
        /// </summary>
        [Test]
        public void AiPilot_TheLineupAndEverySpawnerReadTheSameProfileList()
        {
            var field = new Regex(@"^\s*(aiProfiles|aiProfileList): \{fileID: \d+, guid: ([0-9a-f]{32})", RegexOptions.Multiline);
            var guids = new HashSet<string>();
            int lineups = 0, spawners = 0;
            foreach (var path in Directory.GetFiles("Assets", "*.*", SearchOption.AllDirectories))
            {
                if (!path.EndsWith(".prefab") && !path.EndsWith(".unity")) continue;
                var text = File.ReadAllText(path);
                if (!text.Contains("aiProfile")) continue;
                foreach (Match m in field.Matches(text))
                {
                    guids.Add(m.Groups[2].Value);
                    if (m.Groups[1].Value == "aiProfiles") lineups++;
                    else spawners++;
                }
            }
            Assert.Greater(lineups, 0, "no configure lineup names a profile list");
            Assert.Greater(spawners, 0, "no AI spawner names a profile list");
            Assert.AreEqual(1, guids.Count, "lineups and spawners read different profile lists: " + string.Join(", ", guids));
        }
    }
}
#endif
