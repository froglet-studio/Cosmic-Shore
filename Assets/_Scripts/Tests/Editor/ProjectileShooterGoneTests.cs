#if UNITY_EDITOR
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A round in the air outlives its shooter: the vessel, and the projectile factory on it, are
    /// destroyed at a scene change, a leave or a host drop, and every detached round still flying
    /// then ends its flight with no pool to go back to. That is not a fault and must log nothing:
    /// the 11 Dec 2026 Maelstrom test (<c>gradi+belac+will-20261211_231425</c>) logged the "No
    /// projectile factory" warning 394 times, in seven bursts of 32-74: at scene changes, at a guest's
    /// leave and at the host drop.
    /// A round that was never GIVEN a factory is a wiring fault and keeps its warning.
    ///
    /// <para>Under an <c>Editor/</c> folder per CLAUDE.md.</para>
    /// </summary>
    public class ProjectileShooterGoneTests
    {
        const string NoFactory = "No projectile factory found to release projectile!";

        GameObject _root;

        [SetUp]
        public void SetUp()
        {
            // An INACTIVE root, so no Awake or OnEnable runs by itself in edit mode.
            _root = new GameObject(nameof(ProjectileShooterGoneTests));
            _root.SetActive(false);
        }

        [TearDown]
        public void TearDown() => Object.DestroyImmediate(_root);

        T Child<T>(string name) where T : Component
        {
            var child = new GameObject(name);
            child.transform.SetParent(_root.transform, false);
            return child.AddComponent<T>();
        }

        [Test]
        public void Read_TellsALiveFactoryAGoneOneAndNone()
        {
            var factory = Child<ProjectileFactory>("Factory");
            Assert.AreEqual(ProjectileHome.State.Pool, ProjectileHome.Read(factory));

            Object.DestroyImmediate(factory.gameObject);
            Assert.AreEqual(ProjectileHome.State.ShooterGone, ProjectileHome.Read(factory),
                "a destroyed factory is not the same as none");

            Assert.AreEqual(ProjectileHome.State.NeverGiven, ProjectileHome.Read(null));
        }

        [Test]
        public void ARoundWhoseShooterIsGone_LeavesWithoutAWord()
        {
            var factory = Child<ProjectileFactory>("Factory");
            var round = Child<Projectile>("Round");
            round.Initialize(factory, Domains.Jade, null, 0f);

            Object.DestroyImmediate(factory.gameObject);   // the vessel went while the round flew
            round.ReturnToFactory();

            LogAssert.NoUnexpectedReceived();
            Assert.IsTrue(round == null, "the round left the scene");
        }

        [Test]
        public void ARoundNeverGivenAFactory_StillReportsIt()
        {
            var round = Child<Projectile>("Round");

            LogAssert.Expect(LogType.Warning, NoFactory);
            round.ReturnToFactory();

            Assert.IsTrue(round == null, "the round left the scene");
        }
    }
}
#endif
