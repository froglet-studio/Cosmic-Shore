#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Soap;
using CosmicShore.Data;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// MaelstromDataSO Tests - validates the per-DOMAIN {2,1,0} placement scoring fold that
    /// powers the Maelstrom/Shuffle meta-mode.
    ///
    /// WHY THIS MATTERS:
    /// Standings are reduced LOCALLY on every peer from the already-synced GameDataSO.Results
    /// (no extra networking), so the fold MUST be deterministic and identical everywhere:
    ///   • domain placement = the mode rule's TEAM-total order when supplied
    ///     (ScoringRuleSO.ResolvePlacementOrder, passed by MaelstromController); the results-only
    ///     fallback is best (lowest) player Rank per domain, ties → enum order Jade→Ruby→Gold,
    ///   • placement crystals {2,1,0} awarded by place - the LAST-placed domain of a round always
    ///     earns the table's last entry (0), whatever the domain count, so losing never pays,
    ///   • accumulated across games; final sort: points desc, best single placement, enum order.
    /// A divergence here desyncs the leaderboard between host and clients.
    /// </summary>
    [TestFixture]
    public class MaelstromDataSOTests
    {
        MaelstromDataSO _data;
        readonly List<ScriptableEventNoParam> _events = new();

        [SetUp]
        public void SetUp()
        {
            _data = ScriptableObject.CreateInstance<MaelstromDataSO>();
            // RecordResults raises these SOAP events; wire throwaway instances (fail-loud in
            // production means they are never null there - here we supply test doubles).
            _data.OnMaelstromStarted   = MakeEvent();
            _data.OnGameResultRecorded  = MakeEvent();
            _data.OnStandingsChanged    = MakeEvent();
            _data.OnMaelstromCompleted = MakeEvent();
            // Be explicit and independent of the asset default.
            _data.PointsByPlace = new List<int> { 2, 1, 0 };
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var e in _events) if (e) Object.DestroyImmediate(e);
            _events.Clear();
            foreach (var g in _games) if (g) Object.DestroyImmediate(g);
            _games.Clear();
            Object.DestroyImmediate(_data);
        }

        ScriptableEventNoParam MakeEvent()
        {
            var e = ScriptableObject.CreateInstance<ScriptableEventNoParam>();
            _events.Add(e);
            return e;
        }

        // One ranked player row (only Rank + Domain matter to the fold).
        static ScoreResult Row(int rank, Domains domain) =>
            new ScoreResult(rank, $"P{rank}", domain, 0f, string.Empty, null);

        MaelstromDomainStanding Standing(Domains d) =>
            _data.Standings.Find(s => s.Domain == d);

        [Test]
        public void RecordResults_AwardsByDomainPlacement_2_1_0()
        {
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) });

            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints, "1st-place domain gets 2.");
            Assert.AreEqual(1, Standing(Domains.Ruby).TotalPoints, "2nd-place domain gets 1.");
            Assert.AreEqual(0, Standing(Domains.Gold).TotalPoints, "3rd-place domain gets 0.");
        }

        [Test]
        public void RecordResults_DomainPlace_UsesBestPlayerRank()
        {
            // FALLBACK path (no explicit placement supplied): Jade has the worst AND the best
            // player; its best (rank 1) decides its place → 1st.
            _data.RecordResults(new[]
            {
                Row(1, Domains.Jade),
                Row(2, Domains.Ruby),
                Row(3, Domains.Gold),
                Row(4, Domains.Jade),
            });

            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints, "Jade is 1st via its rank-1 player.");
            Assert.AreEqual(1, Standing(Domains.Ruby).TotalPoints);
            Assert.AreEqual(0, Standing(Domains.Gold).TotalPoints);
        }

        [Test]
        public void RecordResults_ExplicitPlacementOrder_OverridesRankDerivedOrder()
        {
            // The 2v2 "Scurry" regression: results are ranked per-PLAYER, and a losing-team player
            // ties the top individual score (rank 1 lands on Jade), but the TEAM totals say Ruby won
            // (12+8 vs 12+5). The mode rule's team-total order must beat the rank-derived order.
            var results = new[]
            {
                Row(1, Domains.Jade),   // 12 crystals (tie, listed first)
                Row(2, Domains.Ruby),   // 12 crystals
                Row(3, Domains.Ruby),   // 8 crystals
                Row(4, Domains.Jade),   // 5 crystals
            };

            _data.RecordResults(results, domainPlacementOrder: new[] { Domains.Ruby, Domains.Jade });

            Assert.AreEqual(2, Standing(Domains.Ruby).TotalPoints, "Ruby (20 total) wins the round.");
            Assert.AreEqual(0, Standing(Domains.Jade).TotalPoints, "Jade (17 total) is last → 0.");
            Assert.AreEqual(Domains.Ruby, _data.History[0].WinningDomain,
                "The round card's winner is the team-total winner, not the top individual's team.");
        }

        [Test]
        public void RecordResults_ExplicitPlacementOrder_SanitizedAgainstResults()
        {
            // A domain the order names but nobody fielded (Gold) is dropped; a domain the order
            // missed but that played (Ruby) is appended - no team is ever dropped from standings.
            var results = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) };

            _data.RecordResults(results, domainPlacementOrder: new[] { Domains.Gold, Domains.Jade });

            Assert.IsNull(Standing(Domains.Gold), "Gold fielded nobody → no standings row.");
            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints, "Jade keeps 1st from the order.");
            Assert.AreEqual(0, Standing(Domains.Ruby).TotalPoints, "Ruby appended last → 0.");
            CollectionAssert.AreEqual(new[] { Domains.Jade, Domains.Ruby }, _data.History[0].DomainOrder);
        }

        [Test]
        public void RecordResults_TwoDomains_LoserEarnsNothing()
        {
            // "Win a game = 2 points, lose = nothing": with only two domains the loser is LAST and
            // must earn the table's last entry (0), not the 2nd-place 1 - otherwise a team could
            // race to the win target on losses alone.
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) });

            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints, "Winner earns 2.");
            Assert.AreEqual(0, Standing(Domains.Ruby).TotalPoints, "Loser (last place) earns 0.");

            // Three straight wins reach the default race target (6); the loser stays at 0.
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) });
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) });

            Assert.AreEqual(6, Standing(Domains.Jade).TotalPoints);
            Assert.AreEqual(0, Standing(Domains.Ruby).TotalPoints);
            Assert.IsTrue(_data.IsShuffleComplete, "Race to 6 = exactly three dominant finishes.");
        }

        [Test]
        public void RecordResults_AccumulatesAcrossGames_AndTracksHistory()
        {
            // Game 1: Jade 1st, Ruby 2nd, Gold 3rd
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) });
            // Game 2: Ruby 1st, Gold 2nd, Jade 3rd
            _data.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Gold), Row(3, Domains.Jade) });

            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints, "Jade: 2 + 0");
            Assert.AreEqual(3, Standing(Domains.Ruby).TotalPoints, "Ruby: 1 + 2");
            Assert.AreEqual(1, Standing(Domains.Gold).TotalPoints, "Gold: 0 + 1");

            CollectionAssert.AreEqual(new[] { 1, 3 }, Standing(Domains.Jade).Placements);
            CollectionAssert.AreEqual(new[] { 2, 1 }, Standing(Domains.Ruby).Placements);
            CollectionAssert.AreEqual(new[] { 3, 2 }, Standing(Domains.Gold).Placements);
        }

        [Test]
        public void RecordResults_RecordsPerRoundHistory()
        {
            _data.RecordResults(
                new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) },
                playerSnapshots: null, modeDisplayName: "Skim Race", intensity: 2);
            _data.RecordResults(
                new[] { Row(1, Domains.Ruby), Row(2, Domains.Gold), Row(3, Domains.Jade) },
                playerSnapshots: null, modeDisplayName: "Joust", intensity: 3);

            Assert.AreEqual(2, _data.History.Count, "One history record per recorded game.");

            var r1 = _data.History[0];
            Assert.AreEqual(1, r1.RoundNumber);
            Assert.AreEqual("Skim Race", r1.ModeDisplayName);
            Assert.AreEqual(2, r1.Intensity);
            CollectionAssert.AreEqual(new[] { Domains.Jade, Domains.Ruby, Domains.Gold }, r1.DomainOrder);
            Assert.AreEqual(Domains.Jade, r1.WinningDomain, "DomainOrder[0] is the round winner.");
            Assert.AreEqual(3, r1.Players.Count, "Snapshot rebuilt from results when none supplied.");
            Assert.AreEqual("P1", r1.Players[0].Name);
            Assert.AreEqual(1, r1.Players[0].Rank, "Snapshot preserves per-round rank.");

            var r2 = _data.History[1];
            Assert.AreEqual(2, r2.RoundNumber);
            Assert.AreEqual("Joust", r2.ModeDisplayName);
            Assert.AreEqual(Domains.Ruby, r2.WinningDomain);
        }

        [Test]
        public void ResetRuntime_ClearsHistory()
        {
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) });
            Assert.AreEqual(1, _data.History.Count);

            _data.ResetRuntime();

            Assert.AreEqual(0, _data.History.Count, "History clears for a fresh shuffle.");
        }

        [Test]
        public void BuildSortedStandings_OrdersByPointsDescending()
        {
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) });
            _data.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Gold), Row(3, Domains.Jade) });

            var sorted = _data.BuildSortedStandings();

            Assert.AreEqual(Domains.Ruby, sorted[0].Domain, "Ruby leads with 3.");
            Assert.AreEqual(Domains.Jade, sorted[1].Domain, "Jade 2.");
            Assert.AreEqual(Domains.Gold, sorted[2].Domain, "Gold 1.");
        }

        [Test]
        public void BuildSortedStandings_TiebreakBestPlacement_ThenEnumOrder()
        {
            // Construct an all-tie-on-points finish (every domain = 2):
            //   G1: Jade 1st, Gold 2nd, Ruby 3rd
            //   G2: Ruby 1st, Gold 2nd, Jade 3rd
            // Totals: Jade 2 (best place 1), Ruby 2 (best place 1), Gold 2 (best place 2).
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Gold), Row(3, Domains.Ruby) });
            _data.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Gold), Row(3, Domains.Jade) });

            Assert.AreEqual(2, Standing(Domains.Jade).TotalPoints);
            Assert.AreEqual(2, Standing(Domains.Ruby).TotalPoints);
            Assert.AreEqual(2, Standing(Domains.Gold).TotalPoints);

            var sorted = _data.BuildSortedStandings();

            // Points tie → best placement: Jade(1) & Ruby(1) above Gold(2); Jade<Ruby by enum order.
            Assert.AreEqual(Domains.Jade, sorted[0].Domain);
            Assert.AreEqual(Domains.Ruby, sorted[1].Domain);
            Assert.AreEqual(Domains.Gold, sorted[2].Domain, "Gold last - never placed better than 2nd.");
        }

        [Test]
        public void RecordResults_NullOrEmpty_IsNoOp()
        {
            Assert.DoesNotThrow(() => _data.RecordResults(null));
            Assert.DoesNotThrow(() => _data.RecordResults(new ScoreResult[0]));
            Assert.AreEqual(0, _data.Standings.Count, "No standings created from null/empty results.");
            Assert.AreEqual(0, _data.GamesPlayed, "Null/empty results don't count as a game played.");
        }

        [Test]
        public void RecordResults_IncrementsGamesPlayed()
        {
            Assert.AreEqual(0, _data.GamesPlayed);
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) });
            Assert.AreEqual(1, _data.GamesPlayed);
            _data.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Jade) });
            Assert.AreEqual(2, _data.GamesPlayed);
        }

        [Test]
        public void IsShuffleComplete_FalseUntilADomainReachesWinTarget()
        {
            // Default WinTarget = 6. Jade wins each game (+2): 2, 4, 6.
            var game = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) };

            _data.RecordResults(game);
            Assert.IsFalse(_data.IsShuffleComplete, "Jade has 2 (< 6).");
            _data.RecordResults(game);
            Assert.IsFalse(_data.IsShuffleComplete, "Jade has 4 (< 6).");
            _data.RecordResults(game);
            Assert.IsTrue(_data.IsShuffleComplete, "Jade reached 6 (race target).");
        }

        [Test]
        public void IsShuffleComplete_TrueAtGameCap_EvenWithNoWinner()
        {
            _data.WinTarget = 100;   // unreachable within the cap
            _data.MaxGames = 2;

            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) });
            Assert.IsFalse(_data.IsShuffleComplete, "1 game played, cap is 2.");

            _data.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Gold), Row(3, Domains.Jade) });
            Assert.IsTrue(_data.IsShuffleComplete, "Hit the 2-game cap, so the shuffle ends.");
        }

        [Test]
        public void ResolveWinTarget_OverridesSerializedWinTarget_ForShuffleComplete()
        {
            // The End Game Conditions tool is the authority: MaelstromController stamps the resolved
            // race-to-N target via ResolveWinTarget. A tool value of 3 must end the shuffle at 3 even
            // though the serialized fallback WinTarget is still 6.
            _data.ResolveWinTarget(3);
            Assert.AreEqual(3, _data.EffectiveWinTarget, "Resolved tool value wins over the serialized fallback.");

            var game = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) };

            _data.RecordResults(game);                                   // Jade 2
            Assert.IsFalse(_data.IsShuffleComplete, "Jade has 2 (< 3).");
            _data.RecordResults(game);                                   // Jade 4
            Assert.IsTrue(_data.IsShuffleComplete, "Jade reached 4 (>= the resolved target 3).");
        }

        [Test]
        public void EffectiveWinTarget_FallsBackToSerializedWinTarget_WhenUnresolved()
        {
            // Pure data SO (no MaelstromController run) → no tool value resolved → use the field.
            Assert.AreEqual(_data.WinTarget, _data.EffectiveWinTarget,
                "Until ResolveWinTarget runs, EffectiveWinTarget mirrors the serialized fallback.");

            _data.ResolveWinTarget(0);   // non-positive clears the override
            Assert.AreEqual(_data.WinTarget, _data.EffectiveWinTarget,
                "A non-positive resolve clears the override (back to the serialized fallback).");
        }

        [Test]
        public void ResetRuntime_ClearsStandingsAndGamesPlayed_KeepsIntensityCeiling()
        {
            _data.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) });
            _data.IsActive = true;
            _data.CurrentGameIndex = 2;
            _data.IntensityCeiling = 4;

            _data.ResetRuntime();

            Assert.AreEqual(0, _data.Standings.Count);
            Assert.AreEqual(0, _data.CurrentGameIndex);
            Assert.AreEqual(0, _data.GamesPlayed, "GamesPlayed resets for a fresh shuffle.");
            Assert.IsFalse(_data.IsActive);
            Assert.AreEqual(4, _data.IntensityCeiling,
                "IntensityCeiling persists - Play Again routes through ResetRuntime and must keep it.");
        }

        [Test]
        public void EffectiveSeatCount_IsTheLobbyField_CappedAtSeatCount()
        {
            Assert.AreEqual(_data.SeatCount, _data.EffectiveSeatCount,
                "Nothing captured: the tournament seats its maximum.");

            _data.FieldSize = 2;
            Assert.AreEqual(2, _data.EffectiveSeatCount,
                "A 1v1 built in the lobby stays a 1v1 - it is not padded to four with balanced AI.");

            _data.FieldSize = 9;
            Assert.AreEqual(_data.SeatCount, _data.EffectiveSeatCount, "Capped at SeatCount.");

            _data.FieldSize = 3;
            _data.ResetRuntime();
            Assert.AreEqual(3, _data.EffectiveSeatCount,
                "The field persists through ResetRuntime, so Play Again keeps it.");
        }

        [Test]
        public void PointsForPlace_MapsTableAndZeroesOutOfRange()
        {
            Assert.AreEqual(2, _data.PointsForPlace(1));
            Assert.AreEqual(1, _data.PointsForPlace(2));
            Assert.AreEqual(0, _data.PointsForPlace(3));
            Assert.AreEqual(0, _data.PointsForPlace(4), "Beyond the table scores 0.");
            Assert.AreEqual(0, _data.PointsForPlace(0), "Non-positive place scores 0.");
        }

        [Test]
        public void PointsForPlacement_LastPlaceAlwaysEarnsLastTableEntry()
        {
            // 3 domains: identical to the raw table {2,1,0}.
            Assert.AreEqual(2, _data.PointsForPlacement(1, 3));
            Assert.AreEqual(1, _data.PointsForPlacement(2, 3));
            Assert.AreEqual(0, _data.PointsForPlacement(3, 3));

            // 2 domains: the loser is LAST → the table's last entry (0), not the 2nd-place 1.
            Assert.AreEqual(2, _data.PointsForPlacement(1, 2));
            Assert.AreEqual(0, _data.PointsForPlacement(2, 2), "2-domain loser earns nothing.");

            // Degenerate single-domain round keeps 1st-place points (guarded, never last-mapped).
            Assert.AreEqual(2, _data.PointsForPlacement(1, 1));
        }

        [Test]
        public void CrystalsForDomain_ReturnsThisGamePlacementReward()
        {
            var results = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Gold) };

            Assert.AreEqual(2, _data.CrystalsForDomain(results, Domains.Jade), "1st-place domain earns 2.");
            Assert.AreEqual(1, _data.CrystalsForDomain(results, Domains.Ruby), "2nd-place domain earns 1.");
            Assert.AreEqual(0, _data.CrystalsForDomain(results, Domains.Gold), "3rd-place domain earns 0.");
        }

        [Test]
        public void CrystalsForDomain_UsesBestPlayerRank()
        {
            // FALLBACK path: Jade holds the worst AND the best player; its best (rank 1) makes it
            // 1st → 2. Ruby is LAST of the two placed domains → 0 (last place never pays).
            var results = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Jade) };

            Assert.AreEqual(2, _data.CrystalsForDomain(results, Domains.Jade));
            Assert.AreEqual(0, _data.CrystalsForDomain(results, Domains.Ruby), "2-domain loser earns 0.");
        }

        [Test]
        public void CrystalsForDomain_WithExplicitPlacement_MatchesTheFold()
        {
            // Same Scurry-regression shape as the RecordResults test: the explicit team-total order
            // must drive the Scoreboard's reward badge/wallet exactly like the standings fold.
            var results = new[]
            {
                Row(1, Domains.Jade), Row(2, Domains.Ruby), Row(3, Domains.Ruby), Row(4, Domains.Jade),
            };
            var placement = new[] { Domains.Ruby, Domains.Jade };

            Assert.AreEqual(2, _data.CrystalsForDomain(results, Domains.Ruby, placement), "Team-total winner earns 2.");
            Assert.AreEqual(0, _data.CrystalsForDomain(results, Domains.Jade, placement), "Team-total loser earns 0.");
        }

        [Test]
        public void CrystalsForDomain_DomainAbsentOrNullResults_ReturnsZero()
        {
            var results = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) };

            Assert.AreEqual(0, _data.CrystalsForDomain(results, Domains.Gold), "Gold didn't play → 0.");
            Assert.AreEqual(0, _data.CrystalsForDomain(null, Domains.Jade), "Null results → 0.");
        }

        // ── The draw bag (no mode repeats inside a shuffle) ───────────────────

        [Test]
        public void DrawBag_MarksDrawnAndRefills()
        {
            var a = ScriptableObject.CreateInstance<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            var b = ScriptableObject.CreateInstance<CosmicShore.ScriptableObjects.SO_ArcadeGame>();

            Assert.IsFalse(_data.HasBeenDrawn(a), "A fresh bag has dealt nothing.");

            _data.MarkDrawn(a);
            _data.MarkDrawn(a);   // idempotent - one deal, not two entries
            Assert.IsTrue(_data.HasBeenDrawn(a), "A dealt mode is out of the bag.");
            Assert.IsFalse(_data.HasBeenDrawn(b), "An undealt mode is still drawable.");
            Assert.AreEqual(1, _data.DrawnGames.Count, "Marking twice must not double-enter.");

            _data.RefillDrawBag();
            Assert.IsFalse(_data.HasBeenDrawn(a), "A refilled bag makes every mode drawable again.");

            Object.DestroyImmediate(a);
            Object.DestroyImmediate(b);
        }

        [Test]
        public void DrawBag_ResetRuntime_StartsAFreshBag()
        {
            // Play Again routes through ResetRuntime - a stale bag there would make the new
            // shuffle skip modes it has not actually played.
            var a = ScriptableObject.CreateInstance<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            _data.MarkDrawn(a);

            _data.ResetRuntime();

            Assert.IsFalse(_data.HasBeenDrawn(a), "ResetRuntime clears the bag.");
            Object.DestroyImmediate(a);
        }

        [Test]
        public void DrawBag_NullIsNeverDealt()
        {
            _data.MarkDrawn(null);
            Assert.AreEqual(0, _data.DrawnGames.Count, "A null card is not a dealt mode.");
            Assert.IsFalse(_data.HasBeenDrawn(null), "Null is never 'already drawn'.");
        }

        // ── Intensity tiers: four EXCLUSIVE buckets (Garrett, 2026-11-16) ────────────────────
        // 1 Beginner, 2 Great, 3 Good, 4 Floor. A run at intensity N deals only tier N - the old
        // cumulative ladder dealt tiers 1..N, which would put every Beginner game into a Floor run.

        CosmicShore.ScriptableObjects.SO_ArcadeGame MakeGame(string name)
        {
            var g = ScriptableObject.CreateInstance<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            g.name = name;
            _games.Add(g);
            return g;
        }

        readonly List<CosmicShore.ScriptableObjects.SO_ArcadeGame> _games = new();

        static MaelstromIntensityTier Tier(int intensity, params CosmicShore.ScriptableObjects.SO_ArcadeGame[] games) =>
            new MaelstromIntensityTier { Intensity = intensity, Games = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame>(games) };

        [Test]
        public void GamesInTier_DealsOnlyThatTier_NotTheLowerOnes()
        {
            var beginner = MakeGame("Beginner");
            var great = MakeGame("Great");
            var floor = MakeGame("Floor");
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { beginner, great, floor };
            _data.IntensityTiers = new List<MaelstromIntensityTier> { Tier(1, beginner), Tier(2, great), Tier(4, floor) };

            CollectionAssert.AreEqual(new[] { beginner }, _data.GamesInTier(1));
            CollectionAssert.AreEqual(new[] { great }, _data.GamesInTier(2),
                "Intensity 2 deals the Great bucket only - not Beginner's games as well.");
            CollectionAssert.AreEqual(new[] { floor }, _data.GamesInTier(4),
                "The Floor run deals the floor, never the polished tiers below it.");
        }

        [Test]
        public void GamesInTier_EmptyOrMissingBucket_FallsBackToTheWholeQueue()
        {
            var a = MakeGame("A");
            var b = MakeGame("B");
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { a, b };
            _data.IntensityTiers = new List<MaelstromIntensityTier> { Tier(1, a), Tier(3) };

            CollectionAssert.AreEqual(new[] { a, b }, _data.GamesInTier(3),
                "An empty bucket must not leave the mode unable to draw.");
            CollectionAssert.AreEqual(new[] { a, b }, _data.GamesInTier(2),
                "An intensity no tier names falls back the same way.");
        }

        [Test]
        public void GamesInTier_DropsTierEntriesNotOnTheQueue_AndKeepsQueueOrder()
        {
            var a = MakeGame("A");
            var b = MakeGame("B");
            var stray = MakeGame("Stray");
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { a, b };
            _data.IntensityTiers = new List<MaelstromIntensityTier> { Tier(4, b, stray, a) };

            CollectionAssert.AreEqual(new[] { a, b }, _data.GamesInTier(4));
        }

        [Test]
        public void UnlockIntensityOf_IsTheLowestBucketListingIt_OrZero()
        {
            var a = MakeGame("A");
            var b = MakeGame("B");
            var none = MakeGame("None");
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { a, b, none };
            _data.IntensityTiers = new List<MaelstromIntensityTier> { Tier(4, a), Tier(3, b), Tier(1, b) };

            Assert.AreEqual(4, _data.UnlockIntensityOf(a));
            Assert.AreEqual(1, _data.UnlockIntensityOf(b), "A game in two buckets reports the lower one.");
            Assert.AreEqual(0, _data.UnlockIntensityOf(none));
            Assert.IsTrue(_data.IsInTier(b, 3));
            Assert.IsFalse(_data.IsInTier(a, 1));
        }

        // ── Game sets (Shombith, 2026-11-28; the Rev 147 A board) ────────────────────────────
        // The host picks All, Time, Mass-Space, Charge or the curated squad; intensity 1-3 deal 6, 8, 9 of it at
        // random and intensity 4 deals every game of it. The rounds are drawn from the dealt set.

        CosmicShore.ScriptableObjects.SO_ArcadeGame MakeGame(string name, ArcadeCategory category,
                                                             params SO_Vessel[] hulls)
        {
            var g = MakeGame(name);
            g.Vessels = new List<SO_Vessel>(hulls);
            _categories[g] = category;
            return g;
        }

        readonly Dictionary<CosmicShore.ScriptableObjects.SO_ArcadeGame, ArcadeCategory> _categories = new();

        void UseCategories() => _data.CategoryResolver = g => _categories.TryGetValue(g, out var c) ? c : ArcadeCategory.Party;

        [Test]
        public void Takes_ElementSetsTakeTheirCategory_AllTakesEverything_SquadTakesNoParty()
        {
            Assert.IsTrue(MaelstromGameSets.Takes(MaelstromGameSet.Time, ArcadeCategory.Time, false));
            Assert.IsFalse(MaelstromGameSets.Takes(MaelstromGameSet.Time, ArcadeCategory.Charge, false));
            Assert.IsTrue(MaelstromGameSets.Takes(MaelstromGameSet.MassSpace, ArcadeCategory.MassSpace, false));
            Assert.IsTrue(MaelstromGameSets.Takes(MaelstromGameSet.Charge, ArcadeCategory.Charge, false));
            Assert.IsTrue(MaelstromGameSets.Takes(MaelstromGameSet.All, ArcadeCategory.Party, false),
                "All is every card in the pool, Party games included.");
            Assert.IsTrue(MaelstromGameSets.Takes(MaelstromGameSet.CuratedSquad, ArcadeCategory.Charge, true));
            Assert.IsFalse(MaelstromGameSets.Takes(MaelstromGameSet.CuratedSquad, ArcadeCategory.Party, true),
                "The squad deals its vessels' Time, Mass-Space and Charge games, never a Party game.");
            Assert.IsFalse(MaelstromGameSets.Takes(MaelstromGameSet.CuratedSquad, ArcadeCategory.Time, false),
                "A card no squad vessel flies is not the squad's.");
        }

        [Test]
        public void SizeAt_IsSixEightNineAll_AndNeverMoreThanTheSetHolds()
        {
            var sizes = new List<int> { 6, 8, 9, 0 };
            Assert.AreEqual(6, MaelstromGameSets.SizeAt(sizes, 1, 23));
            Assert.AreEqual(8, MaelstromGameSets.SizeAt(sizes, 2, 23));
            Assert.AreEqual(9, MaelstromGameSets.SizeAt(sizes, 3, 23));
            Assert.AreEqual(23, MaelstromGameSets.SizeAt(sizes, 4, 23), "0 deals the whole set.");
            Assert.AreEqual(5, MaelstromGameSets.SizeAt(sizes, 3, 5), "A set smaller than the size deals all of it.");
            Assert.AreEqual(0, MaelstromGameSets.SizeAt(sizes, 1, 0));
        }

        [Test]
        public void Deal_PicksDistinctGames_InPoolOrder_AndDiffersBySeed()
        {
            var pool = new List<int>();
            for (int i = 0; i < 20; i++) pool.Add(i);

            var a = MaelstromGameSets.Deal(pool, 6, new System.Random(1));
            var b = MaelstromGameSets.Deal(pool, 6, new System.Random(2));

            Assert.AreEqual(6, a.Count);
            CollectionAssert.AllItemsAreUnique(a);
            CollectionAssert.IsOrdered(a, "The dealt games keep the pool's order.");
            CollectionAssert.AreNotEqual(a, b, "Another seed deals another set.");
            CollectionAssert.AreEqual(pool, MaelstromGameSets.Deal(pool, 99, new System.Random(3)),
                "Asking for more than the pool deals the whole pool.");
        }

        [Test]
        public void GamesInSet_FiltersTheQueue_BySetAndSquad()
        {
            var squirrel = ScriptableObject.CreateInstance<SO_Vessel>();
            var manta = ScriptableObject.CreateInstance<SO_Vessel>();
            var skim = MakeGame("Skim", ArcadeCategory.Time, squirrel);
            var joust = MakeGame("Joust", ArcadeCategory.Charge, squirrel);
            var bloom = MakeGame("Bloom", ArcadeCategory.MassSpace, manta);
            var scurry = MakeGame("Scurry", ArcadeCategory.Party, squirrel);
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { skim, joust, bloom, scurry };
            _data.CuratedSquad = new List<SO_Vessel> { squirrel };
            UseCategories();

            CollectionAssert.AreEqual(new[] { skim }, _data.GamesInSet(MaelstromGameSet.Time));
            CollectionAssert.AreEqual(new[] { bloom }, _data.GamesInSet(MaelstromGameSet.MassSpace));
            CollectionAssert.AreEqual(new[] { skim, joust, bloom, scurry }, _data.GamesInSet(MaelstromGameSet.All));
            CollectionAssert.AreEqual(new[] { skim, joust }, _data.GamesInSet(MaelstromGameSet.CuratedSquad));

            Object.DestroyImmediate(squirrel);
            Object.DestroyImmediate(manta);
        }

        [Test]
        public void Deal_SetsTheGameSet_EmptiesTheBag_AndIsWhatTheRoundsDrawFrom()
        {
            var queue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            for (int i = 0; i < 12; i++) queue.Add(MakeGame("T" + i, ArcadeCategory.Time));
            for (int i = 0; i < 3; i++) queue.Add(MakeGame("C" + i, ArcadeCategory.Charge));
            _data.GameQueue = queue;
            _data.GameSetSizes = new List<int> { 6, 8, 9, 0 };
            UseCategories();
            _data.MarkDrawn(queue[0]);

            var dealt = _data.Deal(MaelstromGameSet.Time, 1, new System.Random(7));

            Assert.AreEqual(MaelstromGameSet.Time, _data.GameSet);
            Assert.AreEqual(6, dealt.Count);
            Assert.AreEqual(0, _data.DrawnGames.Count, "A new deal is a fresh bag.");
            foreach (var g in dealt) Assert.AreEqual(ArcadeCategory.Time, _categories[g]);
            Assert.IsTrue(_data.HasDealFor(MaelstromGameSet.Time, 1));
            Assert.IsFalse(_data.HasDealFor(MaelstromGameSet.Time, 2), "Another intensity deals another size.");
            CollectionAssert.AreEqual(dealt, _data.GamesForIntensity(1), "The rounds draw from the dealt set.");
            Assert.AreEqual(12, _data.GamesForIntensity(4).Count, "Intensity 4 deals every Time game.");
            Assert.AreEqual(3, _data.SetSizeAt(MaelstromGameSet.Charge, 3), "Three Charge games deal three at I3.");
        }

        [Test]
        public void GamesForThisField_LeavesOutAGameWithTooFewSeats()
        {
            var big = MakeGame("Big", ArcadeCategory.Party);
            var three = MakeGame("Three", ArcadeCategory.Party);
            big.MaxPlayersAllowed = 4;
            three.MaxPlayersAllowed = 3;
            _data.GameQueue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame> { big, three };
            UseCategories();
            _data.Deal(MaelstromGameSet.All, 4, new System.Random(1));

            _data.FieldSize = 4;
            CollectionAssert.AreEqual(new[] { big }, _data.GamesForThisField(4));
            _data.FieldSize = 3;
            CollectionAssert.AreEquivalent(new[] { big, three }, _data.GamesForThisField(4));

            big.MaxPlayersAllowed = 3;
            _data.FieldSize = 4;
            Assert.AreEqual(2, _data.GamesForThisField(4).Count, "Nothing fits: a round must still be drawn.");
        }

        [Test]
        public void Deal_KeepsItsSet_AcrossResetRuntime()
        {
            var queue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            for (int i = 0; i < 10; i++) queue.Add(MakeGame("M" + i, ArcadeCategory.MassSpace));
            _data.GameQueue = queue;
            UseCategories();

            var dealt = _data.Deal(MaelstromGameSet.MassSpace, 2, new System.Random(3));
            _data.ResetRuntime();

            Assert.AreEqual(MaelstromGameSet.MassSpace, _data.GameSet, "Play Again plays the same set.");
            CollectionAssert.AreEqual(dealt, _data.DealtGames);
        }

        [Test]
        public void Mask_RoundTrips_AndSaysWhenAPositionDoesNotFit()
        {
            var positions = new List<int> { 0, 5, 63, 64, 82, 127 };
            Assert.IsTrue(MaelstromGameSets.ToMask(positions, out ulong lo, out ulong hi));
            CollectionAssert.AreEqual(positions, MaelstromGameSets.FromMask(lo, hi));

            Assert.IsFalse(MaelstromGameSets.ToMask(new[] { 3, MaelstromGameSets.MaskCapacity }, out lo, out hi),
                "A position past the mask is reported, not silently dropped.");
            CollectionAssert.AreEqual(new[] { 3 }, MaelstromGameSets.FromMask(lo, hi));
        }

        [Test]
        public void ApplyDeal_GivesAGuestExactlyTheHostsDeal()
        {
            var queue = new List<CosmicShore.ScriptableObjects.SO_ArcadeGame>();
            for (int i = 0; i < 70; i++) queue.Add(MakeGame("G" + i, i % 2 == 0 ? ArcadeCategory.Time : ArcadeCategory.Charge));
            _data.GameQueue = queue;
            _data.GameSetSizes = new List<int> { 6, 8, 9, 0 };
            UseCategories();

            var hostDeal = _data.Deal(MaelstromGameSet.Time, 3, new System.Random(11));
            Assert.IsTrue(_data.DealtMask(out ulong lo, out ulong hi));

            // The guest's copy of the asset: same queue, its own deal before the host's arrives.
            _data.Deal(MaelstromGameSet.Charge, 1, new System.Random(99));
            _data.MarkDrawn(queue[1]);
            _data.ApplyDeal(MaelstromGameSet.Time, 3, lo, hi);

            Assert.AreEqual(MaelstromGameSet.Time, _data.GameSet);
            CollectionAssert.AreEqual(hostDeal, _data.DealtGames, "The guest lists the host's games, in queue order.");
            Assert.IsTrue(_data.HasDealFor(MaelstromGameSet.Time, 3), "Nothing is dealt again on the guest.");
            Assert.AreEqual(0, _data.DrawnGames.Count, "A new deal is a fresh bag.");
        }
    }
}
#endif
