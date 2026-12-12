#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Editor;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Old play-test reports leave the bugledger branch and the machine once their result is secured (Yash, 2026-12-12),
    /// and the AI's learning corpus never does (<see cref="BugHuntReportRetention"/>).
    /// </summary>
    public class BugHuntReportRetentionTests
    {
        const string Root = "BugLedger/shared/reports/yskha/";
        static readonly DateTime Now = new(2026, 12, 12, 12, 0, 0, DateTimeKind.Utc);

        [Test]
        public void OldDiagnostic_IsPruned_RecentOneStays()
        {
            var old = Root + "crash/Crash-20261016-153826.log";
            var recent = Root + "crash/Crash-20261210-224819.log";

            var prune = BugHuntReportRetention.ToPrune(new[] { old, recent }, Now);

            Assert.IsTrue(prune.Contains(old), "past the 14-day window");
            Assert.IsFalse(prune.Contains(recent));
        }

        [Test]
        public void ASeries_KeepsItsNewestTwo()
        {
            var a = Root + "load/load_MinigameSlingshot_20261210_010502_87bb3b1e122d.json";
            var b = Root + "load/load_MinigameSlingshot_20261211_010502_aaaaaaaaaaaa.json";
            var c = Root + "load/load_MinigameSlingshot_20261212_010502_bbbbbbbbbbbb.json";
            var other = Root + "load/load_Menu_Main_20261209_051630_cccccccccccc.json";

            var prune = BugHuntReportRetention.ToPrune(new[] { a, b, c, other }, Now);

            CollectionAssert.AreEquivalent(new[] { a }, prune,
                "the latest Slingshot load and the one it is compared with stay; another scene is its own series");
        }

        [Test]
        public void NetLogs_OfEachPlayer_AreTheirOwnSeries()
        {
            Assert.AreNotEqual(BugHuntReportRetention.SeriesOf(Root + "net/net_20261121_004655_main.json"),
                               BugHuntReportRetention.SeriesOf(Root + "net/net_20261121_004655_player2.json"));
            Assert.AreEqual(BugHuntReportRetention.SeriesOf(Root + "net/net_20261121_004655_main.json"),
                            BugHuntReportRetention.SeriesOf(Root + "net/net_20261205_101010_main.json"));
        }

        [Test]
        public void Flights_FunCards_AndTheLedger_AreNeverPruned()
        {
            var flight = Root + "flights/flight_Bloomrush_Manta_20261026_045005.json";
            var fun = Root + "fun/funcard_Slingshot_Stoat_20261010_233458.json";
            var ledger = Root + "ledger/validation.log";

            var prune = BugHuntReportRetention.ToPrune(new[] { flight, fun, ledger }, Now);

            Assert.IsEmpty(prune, "the AI learns from every flight; fun cards are sign-offs; the trail is replaced in place");
        }

        [Test]
        public void AFileWithNoStamp_IsKept()
        {
            Assert.IsEmpty(BugHuntReportRetention.ToPrune(new[] { Root + "perf/notes.json" }, Now));
        }

        [Test]
        public void TheRuleIsStable_APrunedFileStaysPruned()
        {
            var paths = new List<string>
            {
                Root + "perf/capture_Menu_Main_S2_20261208_031901.json",
                Root + "perf/capture_Menu_Main_S2_20261209_031901.json",
                Root + "perf/capture_Menu_Main_S2_20261210_031901.json",
            };
            var first = BugHuntReportRetention.ToPrune(paths, Now);
            var second = BugHuntReportRetention.ToPrune(paths, Now);
            CollectionAssert.AreEquivalent(first, second, "a file the rule drops is never re-sent on the next send");
            Assert.AreEqual(1, first.Count);
        }
    }
}
#endif
