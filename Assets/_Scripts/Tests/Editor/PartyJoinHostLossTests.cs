#if UNITY_EDITOR
using System;
using System.Reflection;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B69 (Docs/PartySystem/BUGS.md): on 2026-12-29 a party's host left while the joiner's UGS call was still
    /// returning. The loss was queued, and the join then waited its whole 30 s for a client that had already stopped.
    /// The losses here go through the real <see cref="PartyInviteController.HandleHostLossAsync"/>.
    /// </summary>
    [TestFixture]
    public class PartyJoinHostLossTests
    {
        const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;

        GameObject _go;
        PartyInviteController _controller;
        bool _netcodeRunning;

        [SetUp]
        public void SetUp()
        {
            EditModeLifecycle.EnsureMainThreadDispatcherInitialized();
            _netcodeRunning = true;
            PartyInviteController.IsNetcodeRunning = () => _netcodeRunning;
            _go = new GameObject("PartyInviteController (test)");
            _controller = _go.AddComponent<PartyInviteController>();
            var transitioning = typeof(PartyInviteController).GetField("_transitioning", Private);
            Assert.IsNotNull(transitioning, "PartyInviteController._transitioning exists");
            transitioning.SetValue(_controller, true); // a join is running
        }

        [TearDown]
        public void TearDown()
        {
            if (_go) Object.DestroyImmediate(_go);
            PartyInviteController.IsNetcodeRunning = PartyInviteController.NetcodeIsRunning;
        }

        static MethodInfo Method(string name)
        {
            var m = typeof(PartyInviteController).GetMethod(name, Private);
            Assert.IsNotNull(m, $"PartyInviteController.{name} exists");
            return m;
        }

        void Frame() => Method("Update").Invoke(_controller, null);

        void ReportHostLoss() => _controller.HandleHostLossAsync("Host disconnected").GetAwaiter().GetResult();

        UniTask<bool> Wait(Func<CancellationToken, UniTask<bool>> wait, CancellationToken ct = default) =>
            (UniTask<bool>)Method("WaitUnlessHostLostAsync").Invoke(_controller, new object[] { wait, ct });

        [Test]
        public void HostLostBeforeTheWaitBegan_EndsTheJoinWithoutWaiting()
        {
            // The recorded order: connected, host gone, client stopped, and only then the connection wait.
            ReportHostLoss();
            _netcodeRunning = false;
            bool waited = false;

            var ex = Assert.Throws<JoinHostLostException>(() =>
                Wait(_ => { waited = true; return UniTask.FromResult(false); }).GetAwaiter().GetResult());
            Assert.AreEqual("Host disconnected", ex.Reason);
            Assert.IsFalse(waited, "the 30 s wait is never started");
        }

        [Test]
        public void OurOwnShutdown_DoesNotEndTheJoin()
        {
            ReportHostLoss(); // the disconnect our own shutdown raises at the start of every join
            Method("ArmJoinHostLoss").Invoke(_controller, null);
            _netcodeRunning = false; // the SDK has not started the client yet

            Assert.IsTrue(Wait(_ => UniTask.FromResult(true)).GetAwaiter().GetResult());
        }

        [Test]
        public void LossOfAnAttemptTheJoinHasReplaced_DoesNotEndTheJoin()
        {
            ReportHostLoss();
            _netcodeRunning = true; // the second attempt's client is up
            Assert.IsTrue(Wait(_ => UniTask.FromResult(true)).GetAwaiter().GetResult());
        }

        [Test]
        public void AnOrdinaryTimeout_StaysAnOrdinaryFailure()
        {
            _netcodeRunning = false;
            Assert.IsFalse(Wait(_ => UniTask.FromResult(false)).GetAwaiter().GetResult(), "no loss reported: the caller's own timeout path");
        }

        [TestCase(false, TestName = "HostLostDuringTheWait_EndsIt_WhenTheWaitThrowsOnCancel")]
        [TestCase(true, TestName = "HostLostDuringTheWait_EndsIt_WhenTheWaitReturnsFalseOnCancel")]
        public void HostLostDuringTheWait_EndsIt(bool swallowsCancel)
        {
            async UniTask<bool> NeverConnects(CancellationToken ct)
            {
                var never = new UniTaskCompletionSource<bool>();
                try { return await never.Task.AttachExternalCancellation(ct); }
                catch (OperationCanceledException) when (swallowsCancel) { return false; }
            }

            Exception thrown = null;
            bool ended = false;
            async UniTaskVoid Run()
            {
                try { await Wait(NeverConnects); }
                catch (Exception e) { thrown = e; }
                finally { ended = true; }
            }

            Run().Forget();
            Frame();
            Assert.IsFalse(ended, "the join waits while its host is there (negative control)");

            ReportHostLoss();
            Frame();
            Assert.IsFalse(ended, "Netcode is still stopping");

            _netcodeRunning = false;
            Frame();
            Assert.IsTrue(ended, "the wait ends the frame Netcode has stopped, not at its time limit");
            Assert.IsInstanceOf<JoinHostLostException>(thrown);
        }
    }
}
#endif
