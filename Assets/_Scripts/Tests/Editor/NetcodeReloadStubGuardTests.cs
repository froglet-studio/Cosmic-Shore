#if UNITY_EDITOR
using System.Runtime.Serialization;
using CosmicShore.Editor;
using NUnit.Framework;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// NetcodeReloadStubGuard Tests - a script reload leaves the Bootstrap NetworkManager holding a scene
    /// manager and a spawn manager made without their constructors (Bug Ledger E-46ca22c3ef).
    ///
    /// WHY THIS MATTERS:
    /// The guard reaches two private setters of a package type. A Netcode upgrade that renames or removes
    /// them would turn the guard into a no-op with only a warning; this test fails instead. The stubs are
    /// planted the way the editor makes them: an object whose constructor never ran.
    /// </summary>
    [TestFixture]
    public class NetcodeReloadStubGuardTests
    {
        GameObject _host;
        NetworkManager _manager;

        [SetUp]
        public void SetUp()
        {
            _host = new GameObject("NetcodeReloadStubGuardTests");
            _manager = _host.AddComponent<NetworkManager>();
        }

        [TearDown]
        public void TearDown() => Object.DestroyImmediate(_host);

        static void Plant<T>(NetworkManager manager, string propertyName)
        {
            var setter = typeof(NetworkManager).GetProperty(propertyName)?.GetSetMethod(true);
            Assert.IsNotNull(setter, $"NetworkManager.{propertyName} has no setter in this Netcode version");
            setter.Invoke(manager, new[] { FormatterServices.GetUninitializedObject(typeof(T)) });
        }

        [Test]
        public void ClearStubs_OnAManagerThatIsNotListening_NullsBothManagers()
        {
            Plant<NetworkSceneManager>(_manager, nameof(NetworkManager.SceneManager));
            Plant<NetworkSpawnManager>(_manager, nameof(NetworkManager.SpawnManager));
            Assert.IsNotNull(_manager.SceneManager);
            Assert.IsNotNull(_manager.SpawnManager);

            int cleared = NetcodeReloadStubGuard.ClearStubs(_manager);

            Assert.AreEqual(2, cleared);
            Assert.IsNull(_manager.SceneManager);
            Assert.IsNull(_manager.SpawnManager);
        }

        [Test]
        public void ClearStubs_OnACleanManager_ClearsNothing()
        {
            Assert.AreEqual(0, NetcodeReloadStubGuard.ClearStubs(_manager));
        }

        [Test]
        public void ClearStubs_OnNull_ClearsNothing()
        {
            Assert.AreEqual(0, NetcodeReloadStubGuard.ClearStubs(null));
        }
    }
}
#endif
