#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Mass-Space build games on the volume books (Garrett, 2026-12-09; <see cref="MassSpaceBooks"/>,
    /// <see cref="ScoringMetric.VolumeBooks"/>): a books rule reads each pilot's replicated VC + VD, a standing rule is
    /// unchanged, and the whistle clears the books for a books rule only.
    /// </summary>
    [TestFixture]
    public class MassSpaceBooksTests
    {
        readonly List<Object> _made = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _made) if (o) Object.DestroyImmediate(o);
            _made.Clear();
        }

        RoundStats Pilot(string name, Domains domain)
        {
            var go = new GameObject(name);
            _made.Add(go);
            var s = go.AddComponent<RoundStats>();
            s.Name = name;
            s.Domain = domain;
            return s;
        }

        HaulScoringRuleSO Rule(ScoringMetric metric)
        {
            var rule = ScriptableObject.CreateInstance<HaulScoringRuleSO>();
            _made.Add(rule);
            typeof(ScoringRuleSO).GetField("metric", BindingFlags.Instance | BindingFlags.NonPublic).SetValue(rule, metric);
            return rule;
        }

        GameDataSO Game(params IRoundStats[] pilots)
        {
            var g = ScriptableObject.CreateInstance<GameDataSO>();
            _made.Add(g);
            g.RoundStatsList = new List<IRoundStats>(pilots);
            return g;
        }

        [Test]
        public void TheBooksMetric_ReadsTheReplicatedLine_Rounded_NeverBelowZero()
        {
            var a = Pilot("A", Domains.Jade);
            a.BooksTotal = 41.6f;
            Assert.AreEqual(42, ScoringMetrics.Read(a, ScoringMetric.VolumeBooks));
            a.BooksTotal = -3f;
            Assert.AreEqual(0, ScoringMetrics.Read(a, ScoringMetric.VolumeBooks));
        }

        [Test]
        public void Standing_FollowsTheRule_BooksOrVolumeStanding()
        {
            var a = Pilot("A", Domains.Jade);
            a.BooksTotal = 900f;
            a.VolumeRemaining = 300f;
            var books = Rule(ScoringMetric.VolumeBooks);
            var standing = Rule(ScoringMetric.VolumeRemaining);
            Assert.AreEqual(900f, MassSpaceBooks.Standing(a, books));
            Assert.AreEqual(300f, MassSpaceBooks.Standing(a, standing), "Glasshouse and Ice Shelf keep volume standing");

            MassSpaceBooks.SetStanding(a, books, 1000f);
            MassSpaceBooks.SetStanding(a, standing, 350f);
            Assert.AreEqual(1000f, a.BooksTotal);
            Assert.AreEqual(350f, a.VolumeRemaining);
        }

        [Test]
        public void TheWhistle_ClearsTheBooks_ForABooksRuleOnly()
        {
            var a = Pilot("A", Domains.Jade);
            var b = Pilot("B", Domains.Ruby);
            var game = Game(a, b);
            game.VolumeLedger.AddCreated("A", 50f);
            game.VolumeLedger.SetZone(_ => false);
            a.BooksTotal = 50f;

            MassSpaceBooks.OpenRound(game, Rule(ScoringMetric.VolumeRemaining));
            Assert.AreEqual(1, game.VolumeLedger.Count, "a standing rule leaves the books alone");

            MassSpaceBooks.OpenRound(game, Rule(ScoringMetric.VolumeBooks));
            Assert.AreEqual(0, game.VolumeLedger.Count, "a books round counts only what is built and taken in it");
            Assert.IsFalse(game.VolumeLedger.HasZone, "no active cell has a nucleus here, so no zone is set; in a match the zone is the nucleus");
            Assert.AreEqual(0f, a.BooksTotal);
        }

        [Test]
        public void ABooksRule_RanksDomainsByVcPlusVd_AndTwoTeamsKeepTheStandingWinner()
        {
            // A builds 100 and smashes 40 of B's 70: A's books 140, B's 70; standing A 100 vs B 30. Same winner, and the
            // gap in books (70) is the gap in standing (70), as the plan's two-team check says.
            var a = Pilot("A", Domains.Jade);
            var b = Pilot("B", Domains.Ruby);
            var game = Game(a, b);
            var books = game.VolumeLedger;
            books.AddCreated("A", 100f);
            books.AddCreated("B", 70f);
            books.BookLoss("B", Domains.Ruby, "A", Domains.Jade, 40f);
            a.BooksTotal = books.Get("A").Total;
            b.BooksTotal = books.Get("B").Total;

            var rule = Rule(ScoringMetric.VolumeBooks);
            Assert.AreEqual(140, rule.DomainValue(game, Domains.Jade));
            Assert.AreEqual(70, rule.DomainValue(game, Domains.Ruby));
            Assert.AreEqual(books.Get("A").Remaining - books.Get("B").Remaining, a.BooksTotal - b.BooksTotal, 1e-3f);
        }
    }
}
#endif
