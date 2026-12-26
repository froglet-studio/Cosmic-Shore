#if UNITY_EDITOR
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The unreleased Dolphin Mass-Space prototype (DOLPHINMASSSPACE.md): what its scene and assets must say for Brood
    /// Rush's unchanged wave scoring to be able to run in it.
    ///
    /// <para>These read AUTHORED content only. They cannot show that a wave scores, that a claim changes hands, or that
    /// no unowned prism appears during play: a starved creature leaves its skeleton, which is normal ecology.</para>
    /// </summary>
    [TestFixture]
    public class DolphinMassSpaceTests
    {
        const string ScenePath = "Assets/_Scenes/Multiplayer Scenes/MinigameDolphinMassSpace.unity";
        const string CardPath = "Assets/_SO_Assets/Games/ArcadeGameDolphinMassSpace.asset";
        const string RulePath = "Assets/_SO_Assets/Scoring Rules/DolphinMassSpaceScoringRule.asset";
        const string CellDir = "Assets/_SO_Assets/Cell Configs/Dolphin Mass Space Cell/";
        const string ConfigPath = CellDir + "Dolphin Mass Space Cell Config.asset";
        const string BroodRushConfigPath =
            "Assets/_SO_Assets/Cell Configs/Nucleus Rush Cell/Nucleus Rush Cell Config.asset";
        const string RampageConfigDir = "Assets/_SO_Assets/Cell Configs/Rampage Cell/";
        const string ScriptsDir = "Assets/_Scripts/Controller/";
        const string WaveEventPath = "Assets/_SO_Assets/Cell Data/Event_OnFaunaWaveSpawned.asset";

        static string Scene() => File.ReadAllText(ScenePath).Replace("\r\n", "\n");

        static T Load<T>(string path) where T : Object
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            Assert.IsTrue(asset, $"missing or not a {typeof(T).Name}: {path}");
            return asset;
        }

        static string GuidOf(string path)
        {
            string guid = AssetDatabase.AssetPathToGUID(path);
            Assert.IsNotEmpty(guid, $"no GUID for {path}");
            return guid;
        }

        static int Count(string text, string value) => Regex.Matches(text, Regex.Escape(value)).Count;

        static CellConfigDataSO Config() => Load<CellConfigDataSO>(ConfigPath);

        [Test]
        public void TheScene_HasOneRandomCell_WithOnlyThePrototypesConfig()
        {
            // The Random choice (0) runs the spawner that raises the wave event; IntensityWise never raises it.
            var block = Regex.Match(Scene(),
                @"  CellConfigs:\n((?:  - \{[^\n]*\}\n)*)  cellTypeChoiceOptions: (\d+)\n");
            Assert.IsTrue(block.Success, "the scene's Cell block was not found");
            Assert.AreEqual("0", block.Groups[2].Value, "the cell must be Random (0)");

            var configs = Regex.Matches(block.Groups[1].Value, "guid: ([0-9a-f]{32})");
            Assert.AreEqual(1, configs.Count, "the cell must have exactly one config");
            Assert.AreEqual(GuidOf(ConfigPath), configs[0].Groups[1].Value, "the cell must use the prototype's own config");
            Assert.AreEqual(1, Count(Scene(), "m_Script: {fileID: 11500000, guid: " +
                GuidOf(ScriptsDir + "Environment/Cell.cs")), "the scene must have exactly one Cell");
        }

        [Test]
        public void TheScene_UsesNoOtherGamesCellConfig()
        {
            string scene = Scene();
            StringAssert.DoesNotContain(GuidOf(BroodRushConfigPath), scene, "Brood Rush's cell config is still wired");
            for (int i = 1; i <= 4; i++)
                StringAssert.DoesNotContain(GuidOf($"{RampageConfigDir}Rampage Cell Config {i}.asset"), scene,
                    $"Rampage's cell config {i} is wired");
        }

        [Test]
        public void TheScene_HasExactlyOneWaveScorer()
        {
            // Two listeners on the wave event would score every wave twice.
            string scene = Scene();
            string script = "m_Script: {fileID: 11500000, guid: ";
            Assert.AreEqual(1, Count(scene, script + GuidOf(ScriptsDir + "Arcade/BroodRushController.cs")),
                "the scene must have exactly one BroodRushController");
            Assert.AreEqual(1, Count(scene, script + GuidOf(ScriptsDir + "Arcade/TurnMonitors/BroodRushWaveTurnMonitor.cs")),
                "the scene must have exactly one BroodRushWaveTurnMonitor");
            Assert.AreEqual(1, Count(scene, GuidOf(WaveEventPath)), "the wave event must be wired exactly once");
            Assert.AreEqual(1, Count(scene, GuidOf(RulePath)), "the prototype's own rule must be wired exactly once");
        }

        [Test]
        public void TheCell_HasARealNucleus()
        {
            Assert.IsTrue(Config().NucleusPrefab, "without a nucleus there is no claim, so no wave can score");
        }

        [Test]
        public void TheCell_AuthorsNoPrisms()
        {
            var config = Config();
            Assert.IsFalse(config.EnvironmentPrefab, "an environment would lay prisms no pilot owns");
            Assert.IsTrue(config.CellModifiers == null || config.CellModifiers.Count == 0, "the cell must have no modifiers");

            var serialized = new SerializedObject(config);
            foreach (string field in new[] { "MembranePrefab", "NucleusPrefab", "CytoplasmPrefab" })
            {
                var property = serialized.FindProperty(field);
                Assert.IsNotNull(property, $"CellConfigDataSO has no serialized {field}");
                var reference = property.objectReferenceValue;
                GameObject prefab = reference is UnityEngine.Component component ? component.gameObject : reference as GameObject;
                Assert.IsTrue(prefab, $"{field} is not wired");
                Assert.IsEmpty(prefab.GetComponentsInChildren<Prism>(true), $"{field} contains a prism");
            }
        }

        [Test]
        public void TheScene_PlacesNoPrisms()
        {
            string scene = Scene();
            StringAssert.DoesNotContain(GuidOf(ScriptsDir + "Vessel/Prism.cs"), scene);
            StringAssert.DoesNotContain(GuidOf(ScriptsDir + "Environment/HealthPrism.cs"), scene);

            foreach (Match match in Regex.Matches(scene, @"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})"))
            {
                string path = AssetDatabase.GUIDToAssetPath(match.Groups[1].Value);
                var prefab = Load<GameObject>(path);
                Assert.IsEmpty(prefab.GetComponentsInChildren<Prism>(true), $"{path} places a prism in the scene");
            }
        }

        [Test]
        public void TheSpawnProfile_HasNoFlora_AndExactlyOneSpecies()
        {
            // The GO restart runs the first flora batch again, and the wave event is raised once per species.
            var profile = Config().SpawnProfile;
            Assert.IsTrue(profile, "the cell has no spawn profile");
            Assert.IsTrue(profile.SupportedFloras == null || profile.SupportedFloras.Count == 0, "the cell must have no flora");
            Assert.AreEqual(1, profile.SupportedFaunas.Count, "the cell must have exactly one fauna species");

            var species = profile.SupportedFaunas[0];
            Assert.IsTrue(species && species.FaunaPrefab, "the species or its prefab is missing");
            StringAssert.StartsWith(CellDir, AssetDatabase.GetAssetPath(profile), "the profile must be the prototype's own");
            StringAssert.StartsWith(CellDir, AssetDatabase.GetAssetPath(species), "the species must be the prototype's own");
        }

        [Test]
        public void TheCard_IsDolphinOnly_AtIntensityOne_AndNotAnArenaCard()
        {
            var card = Load<SO_ArcadeGame>(CardPath);
            Assert.AreEqual(GameModes.DolphinMassSpace, card.Mode);
            Assert.AreEqual(Path.GetFileNameWithoutExtension(ScenePath), card.SceneName);
            Assert.IsFalse(card.GolfScoring, "more broods is better");
            Assert.AreEqual(1, card.MinIntensity, "the prototype is intensity 1 only");
            Assert.AreEqual(1, card.MaxIntensity, "the prototype is intensity 1 only");
            Assert.IsFalse(card.ArenaRules, "arena rules would allow only one Dolphin in the whole match");
            Assert.IsEmpty(card.StartingElements, "intensity 1 has no starting levels");
            Assert.AreEqual(1, card.Vessels.Count, "the card must list one vessel");
            Assert.AreEqual(VesselClassType.Dolphin, card.Vessels.Single().Class);
            Assert.AreEqual(2, card.MinDomainsAllowed);
            Assert.AreEqual(3, card.MaxDomainsAllowed);
            Assert.AreEqual(9, card.MaxSeats, "three teams of three");
        }

        [Test]
        public void EverySceneAITemplate_FliesTheDolphin()
        {
            var classes = Regex.Matches(Scene(), @"  - vesselClass: (\d+)\n");
            Assert.AreEqual(4, classes.Count, "the scene must keep its four AI templates");
            foreach (Match match in classes)
                Assert.AreEqual(((int)VesselClassType.Dolphin).ToString(), match.Groups[1].Value);
        }

        [Test]
        public void TheRule_ThePreview_AndTheGenre_Agree()
        {
            var rule = Load<BroodRushScoringRuleSO>(RulePath);
            Assert.AreEqual(ScoringMetric.Goals, rule.Metric);
            Assert.IsFalse(rule.GolfRules);

            var library = Resources.Load<ModePreviewLibrarySO>(ModePreviewLibrarySO.ResourcePath);
            Assert.IsTrue(library, "the preview library is missing");
            var preview = library.Resolve(GameModes.DolphinMassSpace);
            Assert.IsTrue(preview, "the prototype has no registered preview");
            Assert.AreEqual(rule.Metric, preview.ObjectiveMetric, "the preview must show the metric the rule scores");
            Assert.AreEqual(Config(), preview.PreviewCell, "the preview must show the scene's cell");

            // Goals alone reads as a Time game; the prototype's own row makes it Mass and Space.
            Assert.IsTrue(ModeGenre.TryElementsFor(GameModes.DolphinMassSpace, preview.ObjectiveMetric,
                out var primary, out var secondary));
            Assert.AreEqual(Element.Mass, primary);
            Assert.AreEqual(Element.Space, secondary);
        }

        [Test]
        public void TheCard_IsOnTheMasterList_ButOnNeitherGrid()
        {
            const string lists = "Assets/_SO_Assets/Games/GameLists/";
            var card = Load<SO_ArcadeGame>(CardPath);
            Assert.AreEqual(1, Load<SO_GameList>(lists + "OrganicRematchGames.asset").Games.Count(g => g == card),
                "seating and guests find the card through the master list");
            CollectionAssert.DoesNotContain(Load<SO_GameList>(lists + "ArcadeGames.asset").Games, card,
                "the prototype is unreleased");
            CollectionAssert.DoesNotContain(Load<SO_GameList>(lists + "ArenaGames.asset").Games, card,
                "the prototype is unreleased");
        }
    }
}
#endif
