using System;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The launch panel's one-team rule (<c>ArcadeGameConfigureModal.OneTeamRule.cs</c>): a mode that cannot end
    /// without an opponent does not start while every seat is on one domain. Four humans who never change team are
    /// all on Jade with no AI, and a Riposte match between them never ends (2026-12-01). Since 2026-12-03 the host
    /// can remove every AI, so a solo host reaches a one-team lobby on every card, and the rule covers every mode
    /// whose end condition only an opponent can bring about.
    /// </summary>
    public class OneTeamStartRuleTests
    {
        [TestCase(GameModes.Riposte)]
        [TestCase(GameModes.Maelstrom)]
        [TestCase(GameModes.Joust)]
        [TestCase(GameModes.DogFight)]
        [TestCase(GameModes.Broadside)]
        [TestCase(GameModes.Undertow)]
        public void EveryoneOnOneTeam_HoldsStart(GameModes mode)
        {
            Assert.IsTrue(ArcadeGameConfigureModal.OneTeamHoldsStart(mode,
                new[] { Domains.Jade, Domains.Jade, Domains.Jade, Domains.Jade }));
        }

        [TestCase(GameModes.Riposte)]
        [TestCase(GameModes.Maelstrom)]
        [TestCase(GameModes.DogFight)]
        public void ASoloHost_HoldsStart(GameModes mode)
        {
            Assert.IsTrue(ArcadeGameConfigureModal.OneTeamHoldsStart(mode, new[] { Domains.Jade }));
        }

        [TestCase(GameModes.Riposte)]
        [TestCase(GameModes.Maelstrom)]
        [TestCase(GameModes.Joust)]
        public void ASecondTeam_LetsItStart(GameModes mode)
        {
            Assert.IsFalse(ArcadeGameConfigureModal.OneTeamHoldsStart(mode,
                new[] { Domains.Jade, Domains.Jade, Domains.Jade, Domains.Ruby }));
        }

        [TestCase(GameModes.Spearline)]
        [TestCase(GameModes.Palisade)]
        [TestCase(GameModes.Cleave)]
        [TestCase(GameModes.Hijack)]
        [TestCase(GameModes.Tollway)]
        public void AModeThatCanEndWithoutAnOpponent_KeepsItsOneTeamLobby(GameModes mode)
        {
            Assert.IsFalse(ArcadeGameConfigureModal.OneTeamHoldsStart(mode, new[] { Domains.Jade, Domains.Jade }));
            Assert.IsFalse(ArcadeGameConfigureModal.OneTeamHoldsStart(mode, new[] { Domains.Jade }));
        }

        [Test]
        public void EveryPilotForThemselves_HoldsStartWhileTwoShareAColour()
        {
            Assert.IsTrue(ArcadeGameConfigureModal.SharedColourHoldsStart(GameModes.Hotseat,
                new[] { Domains.Jade, Domains.Jade, Domains.Ruby }));
            Assert.IsFalse(ArcadeGameConfigureModal.SharedColourHoldsStart(GameModes.Hotseat,
                new[] { Domains.Jade, Domains.Ruby, Domains.Gold }));
            Assert.IsFalse(ArcadeGameConfigureModal.SharedColourHoldsStart(GameModes.BroodRush,
                new[] { Domains.Jade, Domains.Jade }), "a team game keeps its teams");
        }

        static readonly string[] Rosters =
        {
            "Assets/_SO_Assets/Games/GameLists/ArcadeGames.asset",
            "Assets/_SO_Assets/Games/GameLists/ArenaGames.asset",
        };

        static readonly Regex ScriptGuid = new(@"m_Script: \{fileID: 11500000, guid: ([0-9a-f]{32})");

        /// <summary>
        /// The list in <c>NeedsTwoTeams</c> is kept by hand, so this reads every listed card's scene: a mode whose
        /// scene carries a turn monitor that only an opponent can satisfy (the vessel-vs-vessel score of
        /// <see cref="CombatPointTurnMonitorBase"/>, or <see cref="NetworkJoustCollisionTurnMonitor"/>'s jousts)
        /// must be on it, or a solo host starts a match that never ends.
        /// </summary>
        [Test]
        public void EveryModeThatEndsOnlyAgainstAnOpponent_HoldsAOneTeamStart()
        {
            var missing = new List<string>();
            int checkedScenes = 0;
            foreach (var rosterPath in Rosters)
            {
                var roster = AssetDatabase.LoadAssetAtPath<SO_GameList>(rosterPath);
                Assert.IsNotNull(roster, $"{rosterPath} is missing");
                foreach (var card in roster.Games)
                {
                    if (!card || string.IsNullOrEmpty(card.SceneName)) continue;
                    string scenePath = FindScene(card.SceneName);
                    if (scenePath == null) continue;
                    checkedScenes++;

                    foreach (Match m in ScriptGuid.Matches(File.ReadAllText(scenePath)))
                    {
                        var script = AssetDatabase.LoadAssetAtPath<MonoScript>(AssetDatabase.GUIDToAssetPath(m.Groups[1].Value));
                        Type type = script ? script.GetClass() : null;
                        if (type == null || !EndsOnlyAgainstAnOpponent(type)) continue;
                        if (!ArcadeGameConfigureModal.NeedsTwoTeams(card.Mode))
                            missing.Add($"{card.DisplayName} ({card.Mode}, {type.Name})");
                        break;
                    }
                }
            }

            Assert.Greater(checkedScenes, 20, "the rosters' scenes were not found, so nothing was checked");
            Assert.IsEmpty(missing, "these modes end only against an opponent but can start with one team " +
                                    "(add them to ArcadeGameConfigureModal.NeedsTwoTeams): " + string.Join("; ", missing));
        }

        [Test]
        public void TheSceneCheck_FindsTheOpponentOnlyMonitors()
        {
            Assert.IsTrue(EndsOnlyAgainstAnOpponent(typeof(DogFightPointTurnMonitor)));
            Assert.IsTrue(EndsOnlyAgainstAnOpponent(typeof(NetworkJoustCollisionTurnMonitor)));
            Assert.IsFalse(EndsOnlyAgainstAnOpponent(typeof(RaceGateTurnMonitor)), "a race ends with one pilot");
            Assert.IsFalse(EndsOnlyAgainstAnOpponent(typeof(NetworkTimeBasedTurnMonitor)), "a clock ends with one pilot");
        }

        static bool EndsOnlyAgainstAnOpponent(Type type) =>
            typeof(CombatPointTurnMonitorBase).IsAssignableFrom(type) ||
            typeof(NetworkJoustCollisionTurnMonitor).IsAssignableFrom(type);

        static string FindScene(string sceneName)
        {
            foreach (var guid in AssetDatabase.FindAssets($"t:Scene {sceneName}"))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (Path.GetFileNameWithoutExtension(path) == sceneName) return path;
            }
            return null;
        }
    }
}
