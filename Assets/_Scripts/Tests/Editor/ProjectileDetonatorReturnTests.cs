#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A projectile goes back to its pool ONCE per flight. <c>ProjectileDetonatorSO</c> returns a
    /// detonating round after a delay, and several detonations can be committed on one flight: a
    /// Sparrow missile inside two or three prisms in one physics step commits one per prism. Only
    /// the first of them may return the round: the pool's guard refuses any later return with
    /// "Projectile already released! Should not call twice!", and the bug ledger files that error.
    ///
    /// <para>The detonator is driven with no delays here, so each call runs through to its return
    /// line at once. The state that line then reads (the same flight generation, the round already
    /// pooled) is the one the delayed continuations met in play.</para>
    ///
    /// <para>Under an <c>Editor/</c> folder per CLAUDE.md.</para>
    /// </summary>
    public class ProjectileDetonatorReturnTests
    {
        const string AlreadyReleased = "Projectile already released! Should not call twice!";
        const BindingFlags NonPublicInstance = BindingFlags.NonPublic | BindingFlags.Instance;

        GameObject _root;
        ProjectileFactory _factory;
        ProjectileDetonatorSO _detonator;

        [SetUp]
        public void SetUp()
        {
            // One INACTIVE root holds everything, so no Awake or OnEnable runs by itself in the
            // Editor's edit mode or in an engine that always plays: the pool is woken by hand, once.
            _root = new GameObject(nameof(ProjectileDetonatorReturnTests));
            _root.SetActive(false);

            var template = Child("Round template").AddComponent<Projectile>();

            var pool = Child("Pool").AddComponent<ProjectilePoolManager>();
            var poolBase = typeof(GenericPoolManager<Projectile>);
            Set(pool, poolBase, "prefab", template);
            Set(pool, poolBase, "defaultCapacity", 0);
            Set(pool, poolBase, "enableBufferMaintenance", false);
            var awake = poolBase.GetMethod("Awake", NonPublicInstance);
            Assert.IsNotNull(awake, "GenericPoolManager.Awake was renamed - update this test");
            awake.Invoke(pool, null);

            _factory = Child("Factory").AddComponent<ProjectileFactory>();
            Set(_factory, typeof(ProjectileFactory), "_pools",
                new Dictionary<ProjectileType, ProjectilePoolManager> { [ProjectileType.Normal] = pool });

            _detonator = ScriptableObject.CreateInstance<ProjectileDetonatorSO>();
        }

        [TearDown]
        public void TearDown()
        {
            Object.DestroyImmediate(_detonator);
            Object.DestroyImmediate(_root);
        }

        GameObject Child(string name)
        {
            var child = new GameObject(name);
            child.transform.SetParent(_root.transform, false);
            return child;
        }

        static void Set(object target, Type declaring, string field, object value)
        {
            var info = declaring.GetField(field, NonPublicInstance);
            Assert.IsNotNull(info, $"{declaring.Name}.{field} was renamed - update this test");
            info.SetValue(target, value);
        }

        /// <summary>A round out of the pool, as a gun takes one at fire time.</summary>
        Projectile TakeRound()
        {
            var round = _factory.GetProjectile(0, Vector3.zero, Quaternion.identity);
            Assert.IsNotNull(round, "the pool handed out nothing");
            round.Initialize(_factory, Domains.Jade, null, 0f);
            Assert.IsTrue(round.gameObject.activeSelf, "a round out of the pool is active");
            return round;
        }

        /// <summary>One detonation with no explosion and no delay: it runs to its return line now.</summary>
        void Detonate(Projectile round) => _detonator.Detonate(new ProjectileDetonatorSO.Request
        {
            Projectile = round,
            Position = round.transform.position,
            Rotation = round.transform.rotation,
        });

        [Test]
        public void SeveralDetonationsOfOneFlight_ReturnTheRoundOnce()
        {
            var round = TakeRound();

            // Three prisms entered in one physics step: three detonations of the same flight.
            Detonate(round);
            Assert.IsFalse(round.gameObject.activeSelf, "the first detonation returns the round");
            Detonate(round);
            Detonate(round);

            LogAssert.NoUnexpectedReceived();   // no refused second release
            Assert.AreSame(round, TakeRound(), "the round went back to its pool");
            Assert.AreNotSame(round, TakeRound(), "and went back once: the pool holds it one time");
        }

        [Test]
        public void ADetonationStandsDown_WhenItsFlightHasAlreadyGoneHome()
        {
            var round = TakeRound();

            // Someone else returns the round while a detonation waits: the missile prefab's own
            // round-end listener calls ReturnToFactory on every missile still out.
            round.ReturnToFactory();
            Detonate(round);

            LogAssert.NoUnexpectedReceived();
            Assert.IsFalse(round.gameObject.activeSelf, "the round stays pooled");
        }

        [Test]
        public void ThePoolStillRefusesASecondRelease()
        {
            var round = TakeRound();
            round.ReturnToFactory();

            // The guard is the backstop for every OTHER caller and must keep reporting them.
            LogAssert.Expect(LogType.Error, AlreadyReleased);
            round.ReturnToFactory();

            Assert.AreSame(round, TakeRound(), "the refused release left the round pooled");
            Assert.AreNotSame(round, TakeRound(), "and pushed no second entry for it");
        }
    }
}
#endif
