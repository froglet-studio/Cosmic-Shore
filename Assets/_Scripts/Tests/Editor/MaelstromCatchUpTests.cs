#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Soap;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A pilot who left a Maelstrom and came back to the hub loads it as a fresh start (round 1, empty standings),
    /// and every peer decides the summary from its OWN folded standings. The host's snapshot has to make the
    /// returning pilot's copy the host's, through the same JSON the wire carries, or the two disagree on who leads
    /// and on when the race is over.
    /// </summary>
    [TestFixture]
    public class MaelstromCatchUpTests
    {
        readonly List<Object> _owned = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _owned) if (o) Object.DestroyImmediate(o);
            _owned.Clear();
        }

        MaelstromDataSO MakeData()
        {
            var d = ScriptableObject.CreateInstance<MaelstromDataSO>();
            d.OnMaelstromStarted = MakeEvent();
            d.OnGameResultRecorded = MakeEvent();
            d.OnStandingsChanged = MakeEvent();
            d.OnMaelstromCompleted = MakeEvent();
            d.PointsByPlace = new List<int> { 2, 1, 0 };
            _owned.Add(d);
            return d;
        }

        ScriptableEventNoParam MakeEvent()
        {
            var e = ScriptableObject.CreateInstance<ScriptableEventNoParam>();
            _owned.Add(e);
            return e;
        }

        static ScoreResult Row(int rank, Domains domain) =>
            new ScoreResult(rank, $"P{rank}", domain, 0f, string.Empty, null);

        MaelstromDataSO HostAfterTwoRounds()
        {
            var host = MakeData();
            host.IsActive = true;
            host.IntensityCeiling = 3;
            host.FieldSize = 4;
            host.ResolveWinTarget(6);
            host.RecordResults(new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) }, modeDisplayName: "Skim Race", intensity: 2);
            host.RecordResults(new[] { Row(1, Domains.Ruby), Row(2, Domains.Jade) }, modeDisplayName: "Joust", intensity: 3);
            return host;
        }

        [Test]
        public void Returning_Pilot_Gets_The_Hosts_Tournament_Through_The_Wire_Format()
        {
            var host = HostAfterTwoRounds();
            var guest = MakeData();
            guest.IsActive = true;          // the fresh start its hub load ran
            guest.IntensityCeiling = 1;

            string json = MaelstromCatchUp.ToJson(MaelstromCatchUp.Capture(host));
            Assert.IsTrue(MaelstromCatchUp.Apply(guest, MaelstromCatchUp.FromJson(json)));

            Assert.AreEqual(2, guest.GamesPlayed);
            Assert.AreEqual(3, guest.IntensityCeiling);
            Assert.AreEqual(4, guest.FieldSize);
            Assert.AreEqual(6, guest.EffectiveWinTarget);
            Assert.AreEqual(host.Standings.Count, guest.Standings.Count);
            for (int i = 0; i < host.Standings.Count; i++)
            {
                Assert.AreEqual(host.Standings[i].Domain, guest.Standings[i].Domain);
                Assert.AreEqual(host.Standings[i].TotalPoints, guest.Standings[i].TotalPoints);
                CollectionAssert.AreEqual(host.Standings[i].Placements, guest.Standings[i].Placements);
            }
            Assert.AreEqual(2, guest.History.Count);
            Assert.AreEqual("Joust", guest.History[1].ModeDisplayName);
            CollectionAssert.AreEqual(host.History[1].DomainOrder, guest.History[1].DomainOrder);
        }

        [Test]
        public void Next_Round_Folds_Identically_On_Host_And_Returning_Pilot()
        {
            var host = HostAfterTwoRounds();
            var guest = MakeData();
            MaelstromCatchUp.Apply(guest, MaelstromCatchUp.FromJson(MaelstromCatchUp.ToJson(MaelstromCatchUp.Capture(host))));

            var round3 = new[] { Row(1, Domains.Jade), Row(2, Domains.Ruby) };
            host.RecordResults(round3);
            guest.RecordResults(round3);

            Assert.AreEqual(host.GamesPlayed, guest.GamesPlayed);
            Assert.AreEqual(host.IsShuffleComplete, guest.IsShuffleComplete);
            var h = host.BuildSortedStandings();
            var g = guest.BuildSortedStandings();
            for (int i = 0; i < h.Count; i++)
            {
                Assert.AreEqual(h[i].Domain, g[i].Domain);
                Assert.AreEqual(h[i].TotalPoints, g[i].TotalPoints);
            }
        }

        [Test]
        public void A_Snapshot_Never_Aliases_The_Hosts_Records()
        {
            var host = HostAfterTwoRounds();
            var snapshot = MaelstromCatchUp.Capture(host);
            snapshot.Standings[0].TotalPoints += 100;
            snapshot.History.Clear();

            Assert.AreNotEqual(snapshot.Standings[0].TotalPoints, host.Standings[0].TotalPoints);
            Assert.AreEqual(2, host.History.Count);
        }

        [Test]
        public void A_Tournament_With_No_Rounds_Played_Changes_Nothing()
        {
            var guest = MakeData();
            guest.IntensityCeiling = 2;
            Assert.IsFalse(MaelstromCatchUp.Apply(guest, new MaelstromCatchUp.Snapshot { IntensityCeiling = 4 }));
            Assert.AreEqual(2, guest.IntensityCeiling);
            Assert.IsFalse(MaelstromCatchUp.Apply(guest, null));
        }
    }
}
#endif
