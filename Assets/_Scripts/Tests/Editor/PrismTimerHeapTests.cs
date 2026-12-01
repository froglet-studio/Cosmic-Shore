using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The PrismTimerManager contract the 2026-12-01 heap rewrite must keep: what fires, that a
    /// cancel (or a destroyed owner) suppresses it, that a callback scheduling with delay 0 fires
    /// on the NEXT update (callbacks run after the scan), that a shield re-schedule supersedes the
    /// old timer, and that equal-time entries fire in schedule order.
    /// </summary>
    public class PrismTimerHeapTests
    {
        readonly List<Object> _spawned = new();
        PrismTimerManager _mgr;

        static readonly MethodInfo s_update =
            typeof(PrismTimerManager).GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic);

        void Tick() => s_update.Invoke(_mgr, null);

        GameObject Owner(string n = "owner")
        {
            var go = new GameObject(n);
            _spawned.Add(go);
            return go;
        }

        [SetUp]
        public void SetUp()
        {
            var go = Owner("PTM");
            _mgr = go.AddComponent<PrismTimerManager>();
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _spawned) if (o) Object.DestroyImmediate(o);
            _spawned.Clear();
        }

        [Test]
        public void DueAction_FiresOnce_PendingDoesNot()
        {
            var o = Owner();
            int due = 0, later = 0;
            _mgr.ScheduleAction(o, 0f, () => due++);
            _mgr.ScheduleAction(o, 1e6f, () => later++);
            Tick(); Tick();
            Assert.AreEqual(1, due);
            Assert.AreEqual(0, later);
            Assert.AreEqual(1, _mgr.ScheduledActionCount);
        }

        [Test]
        public void Cancel_SuppressesEveryActionOfThatOwnerOnly()
        {
            var a = Owner("a"); var b = Owner("b");
            int fa = 0, fb = 0;
            _mgr.ScheduleAction(a, 0f, () => fa++);
            _mgr.ScheduleAction(a, 0f, () => fa++);
            _mgr.ScheduleAction(b, 0f, () => fb++);
            _mgr.CancelScheduledActions(a);
            Tick();
            Assert.AreEqual(0, fa);
            Assert.AreEqual(1, fb);
            Assert.AreEqual(0, _mgr.ScheduledActionCount);
        }

        [Test]
        public void ScheduleAfterCancel_UsesANewStamp()
        {
            var a = Owner();
            int old = 0, fresh = 0;
            _mgr.ScheduleAction(a, 0f, () => old++);
            _mgr.CancelScheduledActions(a);
            _mgr.ScheduleAction(a, 0f, () => fresh++);
            Tick();
            Assert.AreEqual(0, old);
            Assert.AreEqual(1, fresh);
        }

        [Test]
        public void DestroyedOwner_CallbackNeverRuns()
        {
            var a = Owner();
            int fired = 0;
            _mgr.ScheduleAction(a, 0f, () => fired++);
            Object.DestroyImmediate(a);
            Tick();
            Assert.AreEqual(0, fired);
            Assert.AreEqual(0, _mgr.ScheduledActionCount);
        }

        [Test]
        public void ScheduleFromCallback_FiresNextUpdate()
        {
            var a = Owner();
            int inner = 0;
            _mgr.ScheduleAction(a, 0f, () => _mgr.ScheduleAction(a, 0f, () => inner++));
            Tick();
            Assert.AreEqual(0, inner, "a delay-0 schedule from a callback must wait for the next update");
            Tick();
            Assert.AreEqual(1, inner);
        }

        [Test]
        public void EqualTimes_FireInScheduleOrder_AndArgOverloadPassesOwnerAndArg()
        {
            var a = Owner();
            var order = new List<float>();
            System.Action<Object, float> cb = (o, f) => { Assert.AreSame(a, o); order.Add(f); };
            for (int i = 0; i < 10; i++) _mgr.ScheduleAction(a, 0f, cb, i);
            Tick();
            CollectionAssert.AreEqual(new float[] { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 }, order);
        }

        [Test]
        public void ThrowingCallback_DoesNotStopTheOthers()
        {
            var a = Owner();
            int after = 0;
            UnityEngine.TestTools.LogAssert.Expect(LogType.Error, new System.Text.RegularExpressions.Regex("Scheduled action threw"));
            _mgr.ScheduleAction(a, 0f, () => throw new System.InvalidOperationException("boom"));
            _mgr.ScheduleAction(a, 0f, () => after++);
            Tick();
            Assert.AreEqual(1, after);
        }

        [Test]
        public void MassCancel_CompactsTheHeap_AndSurvivorsStillFire()
        {
            var owners = new List<GameObject>();
            for (int i = 0; i < 3000; i++) owners.Add(Owner("o" + i));
            int fired = 0;
            System.Action cb = () => fired++;
            foreach (var o in owners) _mgr.ScheduleAction(o, 0f, cb);
            for (int i = 0; i < owners.Count; i++) if (i % 10 != 0) _mgr.CancelScheduledActions(owners[i]);
            Tick();
            Assert.AreEqual(300, fired);
            Assert.AreEqual(0, _mgr.ScheduledActionCount);
        }

        [Test]
        public void ShieldReschedule_SupersedesAndCancelClears()
        {
            var t = Owner("shield").AddComponent<PrismStateManager>();
            _mgr.ScheduleShieldDeactivation(t, 1e6f);
            _mgr.ScheduleShieldDeactivation(t, 1e6f);
            Assert.AreEqual(1, _mgr.ShieldTimerCount);
            _mgr.CancelTimers(t);
            Assert.AreEqual(0, _mgr.ShieldTimerCount);
            Tick();
        }
    }
}
