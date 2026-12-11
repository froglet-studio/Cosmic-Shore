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
    /// old timer, and the order the flat lists defined among entries due together: shields newest
    /// schedule first, and one owner's actions together, newest schedule first, whatever their end
    /// times. A NaN delay never fires and never blocks another timer. The order BETWEEN owners is
    /// not part of the contract and is not tested.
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
        public void EqualTimes_OneOwnerFiresNewestFirst_AndArgOverloadPassesOwnerAndArg()
        {
            var a = Owner();
            var order = new List<float>();
            System.Action<Object, float> cb = (o, f) => { Assert.AreSame(a, o); order.Add(f); };
            for (int i = 0; i < 10; i++) _mgr.ScheduleAction(a, 0f, cb, i);
            Tick();
            CollectionAssert.AreEqual(new float[] { 9, 8, 7, 6, 5, 4, 3, 2, 1, 0 }, order);
        }

        [Test]
        public void OneOwnersDueActions_StayTogetherNewestFirst_WhateverTheirEndTimes()
        {
            var a = Owner("a"); var b = Owner("b");
            var order = new List<string>();
            // By end time the heap gives a0, a2, b0, a1: b0 is between a's actions, and so is its schedule.
            _mgr.ScheduleAction(a, -3f, () => order.Add("a0"));
            _mgr.ScheduleAction(b, -1.5f, () => order.Add("b0"));
            _mgr.ScheduleAction(a, -1f, () => order.Add("a1"));
            _mgr.ScheduleAction(a, -2f, () => order.Add("a2"));
            Tick();

            Assert.AreEqual(4, order.Count);
            CollectionAssert.Contains(order, "b0");
            int first = order.IndexOf("a2");
            Assert.That(first, Is.InRange(0, 1), "a's three actions must run together");
            CollectionAssert.AreEqual(new[] { "a2", "a1", "a0" }, order.GetRange(first, 3));
        }

        // Schedule order: N = a NaN delay, F = finite and due. Unguarded, "NF" starts with NaN at the
        // heap's root and in "FFN" the first pop moves it there; both block the finite timer left.
        // "FNF" never puts it there: it checks the result, not that the guard exists.
        [TestCase("NF")]
        [TestCase("FFN")]
        [TestCase("FNF")]
        public void NaNAction_NeverFires_AndBlocksNothing(string schedule)
        {
            int finite = 0, nan = 0, expected = 0;
            foreach (char c in schedule)
            {
                if (c == 'N') { _mgr.ScheduleAction(Owner("nan"), float.NaN, () => nan++); continue; }
                _mgr.ScheduleAction(Owner("finite"), 0f, () => finite++);
                expected++;
            }
            Tick(); Tick();
            Assert.AreEqual(expected, finite);
            Assert.AreEqual(0, nan);
            Assert.AreEqual(1, _mgr.ScheduledActionCount, "the NaN action stays scheduled");
        }

        [TestCase("NF")]
        [TestCase("FFN")]
        [TestCase("FNF")]
        public void NaNShield_NeverFires_AndBlocksNothing(string schedule)
        {
            var finite = new List<PrismStateManager>();
            foreach (char c in schedule)
            {
                var t = Shield(c == 'N' ? "nan" : "finite");
                _mgr.ScheduleShieldDeactivation(t, c == 'N' ? float.NaN : 0f);
                if (c == 'F') finite.Add(t);
            }
            CollectionAssert.AreEquivalent(finite, _mgr.CollectDueShields(Time.time + 1e6f));
            CollectionAssert.IsEmpty(_mgr.CollectDueShields(Time.time + 1e6f));
            Assert.AreEqual(1, _mgr.ShieldTimerCount, "the NaN timer stays scheduled");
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

        PrismStateManager Shield(string n) => Owner(n).AddComponent<PrismStateManager>();

        [Test]
        public void DueShields_ComeNewestScheduleFirst_WhateverTheirEndTimes()
        {
            var a = Shield("a"); var b = Shield("b"); var c = Shield("c");
            _mgr.ScheduleShieldDeactivation(a, 3f);
            _mgr.ScheduleShieldDeactivation(b, 1f);
            _mgr.ScheduleShieldDeactivation(c, 2f);
            CollectionAssert.AreEqual(new[] { c, b, a }, _mgr.CollectDueShields(Time.time + 10f));
            Assert.AreEqual(0, _mgr.ShieldTimerCount);
        }

        [Test]
        public void DueShields_AReplacedTimerCountsAsTheNewestAndComesOnce()
        {
            var a = Shield("a"); var b = Shield("b"); var c = Shield("c");
            _mgr.ScheduleShieldDeactivation(a, 3f);
            _mgr.ScheduleShieldDeactivation(b, 1f);
            _mgr.ScheduleShieldDeactivation(c, 2f);
            _mgr.ScheduleShieldDeactivation(a, 1.5f);
            CollectionAssert.AreEqual(new[] { a, c, b }, _mgr.CollectDueShields(Time.time + 10f));
            CollectionAssert.IsEmpty(_mgr.CollectDueShields(Time.time + 10f));
        }

        [Test]
        public void ShieldReschedule_SupersedesAndCancelClears()
        {
            var t = Shield("shield");
            _mgr.ScheduleShieldDeactivation(t, 1e6f);
            _mgr.ScheduleShieldDeactivation(t, 1e6f);
            Assert.AreEqual(1, _mgr.ShieldTimerCount);
            _mgr.CancelTimers(t);
            Assert.AreEqual(0, _mgr.ShieldTimerCount);
            Tick();
        }
    }
}
