using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The worlds any listed mode can be played in (Docs/WORLDS_IN_MODES.md): the pick, the draw, a mode's own
    /// life in a borrowed world, and what is laid beside live play.</summary>
    public class WorldLibraryTests
    {
        static WorldLibrarySO Library => WorldLibrarySO.Load();

        [TearDown]
        public void ClearPin() => WorldOverride.Forced = null;

        [Test]
        public void TheShippedLibrary_HoldsBuildableWorlds_AndEveryModeOnce()
        {
            Assert.IsTrue(Library);
            Assert.Greater(Library.Worlds.Count, 0);
            var names = new HashSet<string>();
            foreach (var world in Library.Worlds)
            {
                Assert.IsTrue(world.Config, "a world with no cell");
                Assert.IsTrue(world.Config.EnvironmentPrefab, world.Config.name);
                Assert.IsTrue(names.Add(world.Config.name), world.Config.name);
                Assert.Greater(world.Prisms, 0, world.Config.name);
                for (int pilots = 1; pilots <= 9; pilots++)
                    Assert.IsTrue(WorldLibrarySO.TryGetStart(world, pilots, out _, out _), $"{world.Config.name}, {pilots} pilots");
                Assert.IsFalse(WorldLibrarySO.TryGetStart(world, 10, out _, out _));
            }
            var scenes = new HashSet<string>();
            foreach (var mode in Library.Modes)
            {
                Assert.IsTrue(scenes.Add(mode.Scene), mode.Scene);
                Assert.AreSame(mode, Library.ModeFor(mode.Game));
                Assert.AreSame(mode, Library.ModeForScene(mode.Scene));
            }
            Assert.IsNull(Library.ModeForScene("Menu_Main"));
            Assert.IsNull(Library.ModeForScene("Voyage"));
        }

        [Test]
        public void ADraw_IsTheOwnArenaUnlessAWorldWasPickedForAListedMode()
        {
            string some = Library.Worlds[0].Config.name;
            Assert.IsEmpty(Library.Draw(GameModes.Broadside, null, 0.5));
            Assert.IsEmpty(Library.Draw(GameModes.Broadside, "No such cell", 0.5));
            Assert.IsEmpty(Library.Draw(GameModes.Regatta, some, 0.5), "a race's arena is its course");
            Assert.AreEqual(some, Library.Draw(GameModes.Broadside, some, 0.5));
            Assert.AreEqual(some, Library.Draw(GameModes.Broadside, WorldLibrarySO.Surprise, 0d));
            Assert.AreEqual(Library.Worlds[^1].Config.name, Library.Draw(GameModes.Broadside, WorldLibrarySO.Surprise, 1d));
        }

        [Test]
        public void ThePicker_GoesRoundEveryChoiceAndBack()
        {
            var seen = new HashSet<string>();
            string pick = string.Empty;
            for (int i = 0; i < Library.Worlds.Count + 2; i++)
            {
                Assert.IsTrue(seen.Add(pick), pick);
                Assert.IsNotEmpty(Library.LabelFor(pick));
                Assert.AreEqual(pick, Library.Step(Library.Step(pick, 1), -1));
                pick = Library.Step(pick, 1);
            }
            Assert.IsEmpty(pick, "round to the mode's own arena");
        }

        [Test]
        public void OneMatchHasOneWorld_AndAPickNeverLeaksIntoAnotherMode()
        {
            var data = ScriptableObject.CreateInstance<GameDataSO>();
            string some = Library.Worlds[0].Config.name;
            data.GameMode = GameModes.Broadside;
            data.WorldPick = WorldLibrarySO.Surprise;
            data.WorldPickFor = GameModes.Broadside;
            string drawn = data.DrawWorld();
            Assert.IsNotEmpty(drawn);
            for (int i = 0; i < 8; i++) Assert.AreEqual(drawn, data.DrawWorld());

            data.World = null;
            data.WorldPick = some;
            data.GameMode = GameModes.DogFight;
            Assert.IsEmpty(data.DrawWorld());

            data.World = null;
            data.WorldPickFor = GameModes.DogFight;
            data.IsMaelstromMode = true;
            Assert.IsEmpty(data.DrawWorld(), "a Maelstrom round plays its own arena");
            Object.DestroyImmediate(data);
        }

        [Test]
        public void AWatchedReplay_IsPlayedInTheWorldItWasRecordedIn()
        {
            var data = ScriptableObject.CreateInstance<GameDataSO>();
            string recorded = Library.Worlds[0].Config.name;
            data.GameMode = GameModes.Broadside;
            data.WorldPick = Library.Worlds[1].Config.name;   // left over from the last match
            data.WorldPickFor = GameModes.Broadside;

            WorldOverride.Forced = recorded;
            Assert.AreEqual(recorded, data.DrawWorld());

            data.World = null;
            WorldOverride.Forced = recorded + " for Some Arena";   // a mode that keeps its own life records this name
            Assert.AreEqual(recorded, data.DrawWorld());

            data.World = null;
            WorldOverride.Forced = "Some Arena";
            Assert.IsEmpty(data.DrawWorld(), "a match in the mode's own arena replays there, whatever was picked last");

            data.World = null;
            WorldOverride.Forced = null;
            Assert.AreEqual(data.WorldPick, data.DrawWorld(), "and the next match is played as picked");
            Object.DestroyImmediate(data);
        }

        [Test]
        public void AGuestForgetsTheLastMatchsConfig()
        {
            var data = ScriptableObject.CreateInstance<GameDataSO>();
            data.World = Library.Worlds[0].Config.name;
            data.CourseVariant = 3;
            data.GameConfigSynced = true;
            MultiplayerMiniGameControllerBase.ForgetHostConfig(data);
            Assert.IsNull(data.World, "null, not empty: empty would mean the mode's own arena is known");
            Assert.AreEqual(-1, data.CourseVariant);
            Assert.IsFalse(data.GameConfigSynced);
            Object.DestroyImmediate(data);
        }

        [Test]
        public void AModeThatKeepsItsOwnLife_KeepsItsProfileAndItsCalm()
        {
            var own = ScriptableObject.CreateInstance<CellConfigDataSO>();
            own.name = "Own";
            own.SpawnProfile = ScriptableObject.CreateInstance<SpawnProfileSO>();
            own.PhaseThresholds = new CellPhaseThresholds
            {
                RestlessEnter = 500, RestlessExit = 400, FrenzyEnter = 1500, FrenzyExit = 1200,
                RestlessEnterVolume = 400, RestlessExitVolume = 300, FrenzyEnterVolume = 1500, FrenzyExitVolume = 1200,
            };
            var world = Library.Worlds[0];
            var keeps = new WorldLibrarySO.Mode { KeepsOwnLife = true };
            var made = Library.ConfigFor(keeps, world, own);
            Assert.AreSame(own.SpawnProfile, made.SpawnProfile);
            Assert.AreSame(world.Config.EnvironmentPrefab, made.EnvironmentPrefab);
            Assert.AreEqual(400 + world.Volume, made.PhaseThresholds.RestlessEnterVolume, 1f);
            Assert.AreEqual(500 + world.Prisms, made.PhaseThresholds.RestlessEnter);
            Assert.AreEqual(500, own.PhaseThresholds.RestlessEnter, "the mode's own cell is untouched");
            Assert.AreSame(made, Library.ConfigFor(keeps, world, own), "made once");
            Assert.AreSame(world, Library.Find(made.name), "a replay finds the world again");
            Assert.AreSame(world.Config, Library.ConfigFor(new WorldLibrarySO.Mode(), world, own));
            Object.DestroyImmediate(made);
            Object.DestroyImmediate(own.SpawnProfile);
            Object.DestroyImmediate(own);
        }

        [Test]
        public void ALightWorldIsLaidWhole_AndAHeavyOneThinnedOnlyAsFarAsItMust()
        {
            Assert.AreEqual(1, PrismLayDecimation.StrideFor(11000, 4));
            Assert.AreEqual(2, PrismLayDecimation.StrideFor(20000, 4));
            Assert.AreEqual(4, PrismLayDecimation.StrideFor(200000, 4));
            Assert.AreEqual(1, PrismLayDecimation.StrideFor(200000, 1));
            foreach (var world in Library.Worlds)
                Assert.LessOrEqual(PrismLayDecimation.StrideFor(world.Prisms, 4), 2, $"{world.Config.name} is a scatter of dots in a voyage");
        }

        [Test]
        public void ATurnedRing_KeepsItsRadiusAndFacesTheCentre()
        {
            var centre = new Vector3(10f, 20f, 30f);
            var plain = CellSpawnFormation.Build(4, centre, 700f);
            var turned = CellSpawnFormation.Build(4, centre, 700f, CellSpawnFormation.Formation.Symmetric, 30f);
            for (int i = 0; i < 4; i++)
            {
                Assert.AreEqual(700f, (turned[i].position - centre).magnitude, 0.01f);
                Assert.Less(Vector3.Angle(turned[i].rotation * Vector3.forward, centre - turned[i].position), 0.1f);
                Assert.Greater((turned[i].position - plain[i].position).magnitude, 1f);
            }
        }
    }
}
