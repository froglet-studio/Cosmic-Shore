#if UNITY_EDITOR
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Yash's Slingshot race of 2026-12-30, 05:29 (flight_Slingshot_Stoat_20261230_052906): he flew Gold with an AI on
    /// Gold beside him and one on Jade, after three races on Ruby, and had not meant to pick Gold.
    ///
    /// <para>The race is what the card launches when a Gold press lands on the pilot's own seat while the third seat
    /// was filled with Add AI: Add AI names no team, yet its seat was kept as placed by hand and did not move away.
    /// No red line was logged, because the panel really did show Gold at Start.</para>
    /// </summary>
    public class LaunchColourPickTests
    {
        ArcadeLaunchRig _rig;

        [OneTimeSetUp]
        public void StandUp()
        {
            if (!ArcadeLaunchRig.Supported)
                Assert.Ignore("Needs an engine in Play mode: run it with Tools/Build/prisma_edit_mode_tests/run.sh.");
            _rig = new ArcadeLaunchRig();
        }

        [OneTimeTearDown]
        public void TakeDown() => _rig?.Dispose();

        [SetUp]
        public void Reset()
        {
            _rig.ForgetLaunches();
            _rig.ReturnToMenu();
            _rig.TakeErrors();
        }

        SO_ArcadeGame Slingshot => _rig.ArcadeGames.Games.First(c => c && c.Mode == GameModes.Slingshot);

        static string Teams(ArcadeLaunchTerms terms) =>
            string.Join(",", terms.humans.Select(h => h.domain).Concat(terms.ai.Select(a => a.domain)));

        /// <summary>The evening's setup: three seats, the third from Add AI, the pilot on Ruby; launched once.</summary>
        void LaunchOnRubyThenComeBack()
        {
            _rig.Open(Slingshot);
            _rig.TapSeatCardTeam(Domains.Ruby);
            Assert.IsTrue(_rig.TapAddAiOnLineup());
            Assert.AreEqual("Ruby,Jade,Gold", Teams(_rig.Shown()), "the three-colour race");
            Assert.IsTrue(_rig.PressStart());
            _rig.LoadGameScene();
            Assert.AreEqual("Ruby,Jade,Gold", Teams(_rig.Seated()));
            _rig.ReturnToMenu();
            _rig.Open(Slingshot);
            Assert.AreEqual("Ruby,Jade,Gold", Teams(_rig.Shown()), "the card opens on what flew");
        }

        [Test]
        public void AGoldPress_AfterAddAi_StillFliesThreeColours()
        {
            LaunchOnRubyThenComeBack();
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual("Gold,Jade,Ruby", Teams(_rig.Shown()), "the added AI leaves the colour the pilot took");
            Assert.IsTrue(_rig.PressStart());
            _rig.LoadGameScene();
            Assert.AreEqual("Gold,Jade,Ruby", Teams(_rig.Seated()));
            Assert.IsEmpty(_rig.TakeErrors());
        }

        [Test]
        public void ARosterRememberedByAnOlderBuild_StillFliesThreeColours()
        {
            _rig.Open(Slingshot);
            _rig.TapSeatCardTeam(Domains.Ruby);
            _rig.TapAddAiOnLineup();
            _rig.Config.AIPlacedByHand[1] = true;   // what Add AI wrote until 2026-12-30, on every host's disk now
            Assert.IsTrue(_rig.PressStart());
            _rig.ReturnToMenu();
            _rig.Open(Slingshot);
            Assert.AreEqual("Ruby,Jade,Gold", Teams(_rig.Shown()));

            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual("Gold,Jade,Ruby", Teams(_rig.Shown()));
        }

        [Test]
        public void AnAllyPutThereOnPurpose_StaysAndIsRemembered()
        {
            _rig.Open(Slingshot);
            _rig.TapSeatCardTeam(Domains.Ruby);
            _rig.TapAddAiOnLineup();
            _rig.TapAiSeat(1);
            _rig.TapSeatCardTeam(Domains.Ruby);
            Assert.AreEqual("Ruby,Jade,Ruby", Teams(_rig.Shown()), "the host moved the second AI beside them");
            Assert.IsTrue(_rig.PressStart());
            _rig.ReturnToMenu();
            _rig.Open(Slingshot);
            Assert.AreEqual("Ruby,Jade,Ruby", Teams(_rig.Shown()), "remembered beside the pilot");

            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual("Gold,Jade,Ruby", Teams(_rig.Shown()), "an AI the host placed does not move with the pilot");
        }

        [Test]
        public void TheHostsOwnChange_MovesNoOtherAi()
        {
            _rig.Open(Slingshot);
            _rig.TapSeatCardTeam(Domains.Ruby);
            _rig.TapAddAiOnLineup();
            _rig.TapAiSeat(0);
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual("Ruby,Gold,Gold", Teams(_rig.Shown()), "one against two: the seat already on Gold stays");

            _rig.Close();
            _rig.Open(Slingshot);
            _rig.TapSeatCardTeam(Domains.Ruby);
            _rig.TapAddAiOnLineup();
            Assert.IsTrue(_rig.TapKickAi(0));
            Assert.AreEqual("Ruby,Gold", Teams(_rig.Shown()), "removing one AI leaves the other where it stood");
        }

        [Test]
        public void ThreeAiOnOneTeam_AllComeBack()
        {
            // The card opens on one domain, which seats three pilots at most: with every AI on Jade the remembered
            // roster was counted against that and lost its last AI.
            var rampage = _rig.ArcadeGames.Games.First(c => c && c.Mode == GameModes.Rampage);
            _rig.Open(rampage);
            _rig.TapSeatCardTeam(Domains.Ruby);
            while (_rig.AiSeatCount < 3 && _rig.TapAddAiOnLineup()) { }
            for (int i = 0; i < 3; i++)
            {
                _rig.TapAiSeat(i);
                _rig.TapSeatCardTeam(Domains.Jade);
            }
            Assert.AreEqual("Ruby,Jade,Jade,Jade", Teams(_rig.Shown()));
            Assert.IsTrue(_rig.PressStart());
            _rig.ReturnToMenu();
            _rig.Open(rampage);
            Assert.AreEqual("Ruby,Jade,Jade,Jade", Teams(_rig.Shown()));
        }

        [Test]
        public void TheLaunch_SaysWhatPickedThePilotsColour()
        {
            LaunchOnRubyThenComeBack();
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.IsTrue(_rig.PressStart());
            StringAssert.IsMatch(@"^remembered Ruby -\d+\.\ds, press Gold -\d+\.\ds$", _rig.GameData.LaunchDomains.LocalPicks);

            _rig.ReturnToMenu();
            Assert.IsEmpty(_rig.GameData.LaunchDomains.LocalPicks, "the menu forgets the launch");
        }
    }
}
#endif
