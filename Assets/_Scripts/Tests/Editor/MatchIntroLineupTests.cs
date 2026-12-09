using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The match intro's title-card line-up (Frogma Rev 186 "Match intro", Docs/MENU_REDESIGN_B.md section 268.11):
    /// the order (team by team, Jade first, you first in your team), the row's fit and the rise beat, and the
    /// shipped config asset.
    /// </summary>
    public class MatchIntroLineupTests
    {
        const string AssetPath = "Assets/Resources/MatchIntroLineup.asset";

        static List<int> Indices(List<MatchIntroLineupLayout.Seat> seats)
        {
            var list = new List<int>();
            foreach (var s in seats) list.Add(s.Index);
            return list;
        }

        [Test]
        public void Order_JadeFirst_ThenRuby_YouFirstInYourTeam()
        {
            var teams = new List<Domains> { Domains.Ruby, Domains.Jade, Domains.Ruby, Domains.Jade, Domains.Jade, Domains.Ruby };
            var seats = MatchIntroLineupLayout.Order(teams, localIndex: 4);
            CollectionAssert.AreEqual(new[] { 4, 1, 3, 0, 2, 5 }, Indices(seats));
            Assert.IsTrue(seats[0].IsYou);
        }

        [Test]
        public void Order_IsStable_ForTheSameRoster()
        {
            var teams = new List<Domains> { Domains.Gold, Domains.Blue, Domains.Ruby, Domains.Jade };
            CollectionAssert.AreEqual(new[] { 3, 2, 1, 0 }, Indices(MatchIntroLineupLayout.Order(teams, -1)));
        }

        [Test]
        public void Fit_ThreeVThree_KeepsTheBoardsCard()
        {
            var seats = MatchIntroLineupLayout.Order(
                new List<Domains> { Domains.Jade, Domains.Jade, Domains.Jade, Domains.Ruby, Domains.Ruby, Domains.Ruby }, 0);
            var row = MatchIntroLineupLayout.Fit(seats, 1776f, 244f, 395f, 42f, 52f);
            Assert.AreEqual(244f, row.CardWidth, 1e-3f);
            Assert.AreEqual(395f, row.CardHeight, 1e-3f);
            Assert.AreEqual(2, row.Teams.Count);
            Assert.AreEqual(Domains.Jade, row.Teams[0].Team);
            Assert.AreEqual(3, row.Teams[0].Count);
            // two card gaps per team and one team gap: 6 * 244 + 4 * 42 + 52
            Assert.AreEqual(6 * 244f + 4 * 42f + 52f, row.Width, 1e-3f);
            Assert.AreEqual(3 * 244f + 2 * 42f, row.Teams[0].Width, 1e-3f);
            Assert.AreEqual(row.CardX[3], row.Teams[1].X, 1e-3f);
        }

        [Test]
        public void Fit_NineVessels_ShrinksToTheWidth_KeepingTheAspect()
        {
            var teams = new List<Domains>();
            foreach (var d in new[] { Domains.Jade, Domains.Ruby, Domains.Blue })
                for (int i = 0; i < 3; i++) teams.Add(d);
            var row = MatchIntroLineupLayout.Fit(MatchIntroLineupLayout.Order(teams, -1), 1776f, 244f, 395f, 42f, 52f);
            Assert.Less(row.CardWidth, 244f);
            Assert.AreEqual(1776f, row.Width, 0.01f);
            Assert.AreEqual(395f / 244f, row.CardHeight / row.CardWidth, 1e-4f);
            Assert.AreEqual(3, row.Teams.Count);
        }

        [Test]
        public void Rise_OneBeatApart_EasedOut()
        {
            Assert.AreEqual(0f, MatchIntroLineupLayout.Rise(1, 0.1f, 0.15f, 0.45f));
            Assert.AreEqual(1f, MatchIntroLineupLayout.Rise(0, 0.45f, 0.15f, 0.45f), 1e-5f);
            Assert.Greater(MatchIntroLineupLayout.Rise(0, 0.1f, 0.15f, 0.45f), 0.1f / 0.45f);   // eased out: ahead of linear
            Assert.AreEqual(0.15f * 5 + 0.45f + 2.6f, MatchIntroLineupLayout.Duration(6, 0.15f, 0.45f, 2.6f), 1e-5f);
            Assert.AreEqual(0f, MatchIntroLineupLayout.Duration(0, 0.15f, 0.45f, 2.6f));
        }

        [Test]
        public void ShippedAsset_LoadsFromResources_WithEveryWord()
        {
            var style = AssetDatabase.LoadAssetAtPath<MatchIntroLineupSO>(AssetPath);
            Assert.IsNotNull(style, AssetPath);
            Assert.AreSame(style, MatchIntroLineupSO.Load());
            Assert.IsTrue(style.Enabled);
            Assert.IsNotEmpty(style.Heading);
            foreach (var d in new[] { Domains.Jade, Domains.Ruby, Domains.Blue, Domains.Gold })
                Assert.IsNotEmpty(style.TeamName(d), d.ToString());
            Assert.IsNotNull(style.HeadingFont);
            Assert.IsNotNull(style.LabelFont);
        }
    }
}
