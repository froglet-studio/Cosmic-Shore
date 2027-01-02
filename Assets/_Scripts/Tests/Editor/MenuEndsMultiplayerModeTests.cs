#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Soap;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Arriving in Menu_Main, or re-running the boot chain (Reconnect), ends multiplayer mode on this machine.
    ///
    /// WHY THIS MATTERS: MultiplayerSetup starts a match setup on ANY sign-in while GameDataSO.IsMultiplayerMode is
    /// set. A plain return from a match used to leave it set, so signing in again from the menu shut the menu's host
    /// down to look for a match. Reconnect can be pressed inside a match, and signs in before the menu loads.
    /// </summary>
    [TestFixture]
    public class MenuEndsMultiplayerModeTests
    {
        const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;

        readonly List<Object> _made = new();

        T Track<T>(T o) where T : Object { _made.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _made)
                if (o) Object.DestroyImmediate(o);
            _made.Clear();
        }

        [Test]
        public void ConfiguringTheMenu_ClearsMultiplayerMode_AndKeepsTheSessionKind([Values] bool offline)
        {
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            gameData.selectedVesselClass = Track(ScriptableObject.CreateInstance<VesselClassTypeVariable>());
            gameData.SelectedIntensity = Track(ScriptableObject.CreateInstance<IntVariable>());
            gameData.IsMultiplayerMode = true;
            gameData.IsOfflineSession = offline;

            // Inactive, so no Unity message runs: the step Start runs first is called directly.
            var host = Track(new GameObject("Menu"));
            host.SetActive(false);
            var menu = host.AddComponent<MainMenuController>();
            typeof(MainMenuController).GetField("_gameData", Private)!.SetValue(menu, gameData);
            typeof(MainMenuController).GetField("_playerOrigins", Private)!.SetValue(menu, new[] { host.transform });

            typeof(MainMenuController).GetMethod("ConfigureMenuGameData", Private)!.Invoke(menu, null);

            Assert.IsFalse(gameData.IsMultiplayerMode, "a sign-in in the menu would start a match setup there");
            Assert.AreEqual(offline, gameData.IsOfflineSession, "leaving a match does not change online or offline");
        }

        [Test]
        public void Reconnect_FromAMatch_ClearsMultiplayerMode_BeforeTheBootChainSignsIn()
        {
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            gameData.IsMultiplayerMode = true;
            bool? modeAtBoot = null;
            var reconnect = new ReconnectService(gameData, null, null, new StubTransition(), null, null, null,
                resetPartyLayer: () => UniTask.CompletedTask,
                loadScene: _ => { modeAtBoot = gameData.IsMultiplayerMode; return UniTask.CompletedTask; });

            var run = reconnect.ReconnectAsync();

            Assert.AreEqual(UniTaskStatus.Succeeded, run.Status);
            Assert.AreEqual(false, modeAtBoot, "the auth scene's sign-in would start a match setup there");
        }

        sealed class StubTransition : INetworkTransitionService
        {
            public UniTask<bool> ShutdownAsync(float timeoutSeconds, CancellationToken ct) => UniTask.FromResult(true);
            public UniTask<bool> WaitForClientConnectionAsync(float timeoutSeconds, CancellationToken ct) => UniTask.FromResult(true);
            public UniTask<bool> WaitForSceneSyncAsync(string sceneName, float timeoutSeconds, CancellationToken ct) => UniTask.FromResult(true);
            public void ClearStaleReferences() { }
        }
    }
}
#endif
