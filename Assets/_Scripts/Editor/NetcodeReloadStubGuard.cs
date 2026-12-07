using System.Reflection;
using Unity.Netcode;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Clears the half-built Netcode managers a script reload leaves on the Bootstrap scene's
    /// NetworkManager, before a Play run can trip over them.
    ///
    /// <c>NetworkManager.SceneManager</c> and <c>NetworkManager.SpawnManager</c> are null until the
    /// network starts. Both types are <c>[Serializable]</c>, so when the editor reloads scripts it
    /// writes each null back as an object made WITHOUT its constructor: non-null, with every
    /// collection inside it null. This project enters Play with Reload Scene off, so that object
    /// rides into the run. A run that never starts the network (it stops at sign-in, say) then
    /// exits through <c>NetworkManager.OnApplicationQuit</c>, whose <c>SceneManager?.Dispose()</c>
    /// walks the null <c>SceneEventDataStore</c>: the NullReferenceException of Bug Ledger
    /// E-46ca22c3ef, and its neighbour in <c>NetworkObject.OnDestroy</c> (null
    /// <c>SpawnManager.SpawnedObjects</c>). A player build has no script reload and never sees it.
    ///
    /// A manager on a NetworkManager that is not listening is never a real one: Netcode builds
    /// both in <c>Initialize</c> on the way to listening and nulls both in its shutdown.
    ///
    /// READER of the scene (it writes no asset), so it records nothing in the tool ledger.
    /// </summary>
    [InitializeOnLoad]
    public static class NetcodeReloadStubGuard
    {
        static readonly MethodInfo SetSceneManager =
            typeof(NetworkManager).GetProperty(nameof(NetworkManager.SceneManager))?.GetSetMethod(true);

        static readonly MethodInfo SetSpawnManager =
            typeof(NetworkManager).GetProperty(nameof(NetworkManager.SpawnManager))?.GetSetMethod(true);

        static readonly object[] NullArgument = { null };

        static NetcodeReloadStubGuard()
        {
            EditorApplication.playModeStateChanged += OnPlayModeStateChanged;
        }

        static void OnPlayModeStateChanged(PlayModeStateChange state)
        {
            // Both ends of the entry: the reload made the stubs in edit mode, and entering Play
            // with Reload Scene off may write the scene's objects back once more.
            if (state != PlayModeStateChange.ExitingEditMode &&
                state != PlayModeStateChange.EnteredPlayMode)
                return;

            foreach (var manager in Object.FindObjectsByType<NetworkManager>(
                         FindObjectsInactive.Include, FindObjectsSortMode.None))
                ClearStubs(manager);
        }

        /// <summary>
        /// Nulls the scene and spawn managers of a NetworkManager that is not listening.
        /// Returns how many it cleared.
        /// </summary>
        public static int ClearStubs(NetworkManager manager)
        {
            if (!manager || manager.IsListening)
                return 0;

            if (SetSceneManager == null || SetSpawnManager == null)
            {
                Debug.LogWarning(
                    "[NetcodeReloadStubGuard] NetworkManager.SceneManager or SpawnManager has no setter " +
                    "in this Netcode version; the guard does nothing. See the class comment.");
                return 0;
            }

            int cleared = 0;
            if (manager.SceneManager != null)
            {
                SetSceneManager.Invoke(manager, NullArgument);
                cleared++;
            }

            if (manager.SpawnManager != null)
            {
                SetSpawnManager.Invoke(manager, NullArgument);
                cleared++;
            }

            return cleared;
        }
    }
}
