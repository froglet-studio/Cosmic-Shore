#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// One launch truth for every card: a seat the host or a pilot SET plays where it was set, and every other AI seat
    /// is a DEFAULT seat that answers the humans as they stand (<see cref="ArcadeSeatTerms.ResolveDefaultSeats"/>).
    ///
    /// <para>Yash, 2026-12-12, Slingshot: "me and other AI in gold, and 1 in Jade". The default seats were placed once,
    /// against where the pilot stood at that moment, and the remembered roster replayed them on the next open; the
    /// pilot's own domain (their remembered pick, their squad's) landed afterwards, on a domain a default bot already
    /// held. Each test carries the negative control that the old shape fails.</para>
    /// </summary>
    public class DefaultSeatsFollowHumansTests
    {
        static readonly List<bool> TwoDefaultSeats = new() { false, false };

        [Test]
        public void Slingshot_PilotOnGold_NoDefaultBotSharesGold()
        {
            // Remembered from the last launch, when the pilot flew Ruby: the default seats were balanced to Jade and Gold.
            var ai = new List<Domains> { Domains.Jade, Domains.Gold };
            var humans = new[] { Domains.Gold };   // this time the pilot came in on Gold

            Assert.Contains(Domains.Gold, ai, "negative control: replayed as remembered, a bot shares the pilot's Gold");

            bool changed = ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, humans, domainCount: 3);

            Assert.IsTrue(changed);
            CollectionAssert.AreEqual(new[] { Domains.Jade, Domains.Ruby }, ai, "one pilot per domain in a 1v1v1");
        }

        [Test]
        public void PilotMovesAgain_DefaultSeatsFollow()
        {
            var ai = new List<Domains> { Domains.Blue, Domains.Blue };

            ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, new[] { Domains.Jade }, 3);
            CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Gold }, ai, "the card's default 1v1v1");

            ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, new[] { Domains.Ruby }, 3);
            CollectionAssert.DoesNotContain(ai, Domains.Ruby, "the pilot took Ruby: no default bot stays there");
        }

        [Test]
        public void SeatPlacedByHand_NeverMoves()
        {
            // The host put a bot on the pilot's own Gold on purpose (an ally); the other seat is a default seat.
            var ai = new List<Domains> { Domains.Gold, Domains.Blue };
            var byHand = new List<bool> { true, false };

            ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Gold }, 3);

            Assert.AreEqual(Domains.Gold, ai[0], "what the host set is what plays");
            Assert.AreEqual(Domains.Jade, ai[1], "the default seat answers the humans");
        }

        [Test]
        public void BuildingByHand_DoesNotMakeADefaultSeatJump()
        {
            // The 3v3-by-hand case the old auto seat broke: each hand placement made the auto seat hop teams.
            var ai = new List<Domains> { Domains.Blue };
            var byHand = new List<bool> { false };
            ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Jade }, 2);
            Assert.AreEqual(Domains.Ruby, ai[0]);

            ai.Add(Domains.Ruby);
            byHand.Add(true);
            bool changed = ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Jade }, 2);

            Assert.IsFalse(changed, "a hand placement is not counted against the default seats");
            Assert.AreEqual(Domains.Ruby, ai[0]);
        }

        /// <summary>Bidipta, 2026-12-30, Slingshot: two on Jade and one on Gold where three teams were chosen.</summary>
        [Test]
        public void PilotMoves_ADefaultSeatDoesNotJoinAnAiPlacedByHand_WhileAnotherTeamIsAsGood()
        {
            var byHand = new List<bool> { false, true };
            foreach (int domainCount in new[] { 2, 3 })
            {
                // The default AI on Ruby, one put on Jade by hand, and the pilot leaves Jade for Gold.
                var ai = new List<Domains> { Domains.Ruby, Domains.Jade };
                ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Gold }, domainCount);
                CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Jade }, ai, $"{domainCount} domains");

                // The same with both AI on Ruby: the default one makes the third team.
                ai = new List<Domains> { Domains.Ruby, Domains.Ruby };
                ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Gold }, domainCount);
                CollectionAssert.AreEqual(new[] { Domains.Jade, Domains.Ruby }, ai, $"{domainCount} domains, both on Ruby");
            }
        }

        [Test]
        public void AnAiPlacedByHandOnADefaultSeatsTeam_LeavesTheDefaultSeatThere()
        {
            // Three domains: Ruby and Gold tie for the default seat, and the pilot has not moved.
            var byHand = new List<bool> { false, true };
            var ai = new List<Domains> { Domains.Ruby, Domains.Ruby };
            Assert.IsFalse(ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Jade }, 3, keep: ai));
            Assert.AreEqual(Domains.Ruby, ai[0]);

            // Control: the same roster once a human has moved is dealt again.
            Assert.IsTrue(ArcadeSeatTerms.ResolveDefaultSeats(ai, byHand, new[] { Domains.Jade }, 3));
            Assert.AreEqual(Domains.Gold, ai[0]);
        }

        [Test]
        public void Resolve_IsStable_WhenNothingMoved()
        {
            var ai = new List<Domains> { Domains.Blue, Domains.Blue };
            ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, new[] { Domains.Jade }, 3);
            Assert.IsFalse(ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, new[] { Domains.Jade }, 3),
                "a redraw with the same humans changes nothing (no roster broadcast)");
        }

        [Test]
        public void HumanOutsideTheActiveDomains_IsNotCounted()
        {
            // DC 2 and the pilot on Gold: the spawner widens the match to cover Gold; the default seats stay on Jade/Ruby.
            var ai = new List<Domains> { Domains.Blue, Domains.Blue };
            ArcadeSeatTerms.ResolveDefaultSeats(ai, TwoDefaultSeats, new[] { Domains.Gold }, 2);
            CollectionAssert.AreEqual(new[] { Domains.Jade, Domains.Ruby }, ai);
        }

        [Test]
        public void RememberedRoster_KeepsTheByHandFlags_AndALegacyRecordRestoresDefaultSeats()
        {
            var record = LaunchPreference.Empty(GameModes.Slingshot)
                .WithHostTerms(1, 3, new List<Domains> { Domains.Gold, Domains.Jade }, AIDifficulty.Medium,
                               Domains.Ruby, VesselClassType.Random, new List<bool> { true, false })
                .WithPilotChoice(Domains.Gold, VesselClassType.Random);

            var placements = LaunchPreferenceRules.ResolveAiPlacements(record.AIDomains, record.AIPlacedByHand, 4,
                                                                       out var byHand);
            CollectionAssert.AreEqual(new[] { Domains.Gold, Domains.Jade }, placements);
            CollectionAssert.AreEqual(new[] { true, false }, byHand, "a guest's pilot choice keeps the host's flags");

            // A record saved before the flags existed: every bot comes back as a default seat.
            LaunchPreferenceRules.ResolveAiPlacements(new List<Domains> { Domains.Jade, Domains.Gold }, null, 4,
                                                      out var legacy);
            CollectionAssert.AreEqual(new[] { false, false }, legacy);
        }

        [Test]
        public void RememberedRoster_DropsAFlagWithItsBot()
        {
            var placements = LaunchPreferenceRules.ResolveAiPlacements(
                new List<Domains> { Domains.Blue, Domains.Ruby }, new List<bool> { false, true }, 4, out var byHand);
            CollectionAssert.AreEqual(new[] { Domains.Ruby }, placements);
            CollectionAssert.AreEqual(new[] { true }, byHand, "the Ruby bot keeps its own flag, not the dropped one's");
        }

        /// <summary>
        /// The universal half: every arcade and arena scene seats its pilots through the one spawner that reads the
        /// launch data (<c>ServerPlayerVesselInitializerWithAI</c>: <c>GameDataSO.RequestedAIDomains</c>, the AI
        /// levels, the humans' picked domains). A scene that seated pilots any other way would need the same defaults
        /// fixed again inside it - the per-mode check-and-fix this exists to end.
        /// </summary>
        [Test]
        public void EveryMinigameScene_SeatsPilotsThroughTheOneLaunchSpawner()
        {
            const string meta = "Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs.meta";
            var guid = Regex.Match(File.ReadAllText(meta), @"guid:\s*([0-9a-f]{32})").Groups[1].Value;
            Assert.IsNotEmpty(guid, "the spawner's script GUID");

            var scenes = Directory.GetFiles("Assets/_Scenes/Multiplayer Scenes", "Minigame*.unity");
            Assert.Greater(scenes.Length, 0, "minigame scenes found");

            var missing = new List<string>();
            foreach (var scene in scenes)
                if (!File.ReadAllText(scene).Contains($"guid: {guid}"))
                    missing.Add(Path.GetFileName(scene));

            Assert.IsEmpty(missing, "these scenes seat pilots outside the launch spawner, so the configure panel's " +
                                    "domains, AI and levels do not reach them: " + string.Join(", ", missing));
        }
    }
}
#endif
