#if UNITY_EDITOR
using System;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B61 (Docs/PartySystem/BUGS.md): Play stopped while a party session was being created. The create then
    /// failed in edit mode ("SessionException: Cannot start when Singleton is not set", Bug Ledger E-81100c14a5;
    /// "There is no allocation", E-56cc81fb44) and nothing awaited it, so the console showed an exception for a
    /// stop. <see cref="PartySessionCreateGuard"/> drops a failure that follows the stop and keeps every other.
    /// </summary>
    [TestFixture]
    public class PartySessionCreateGuardTests
    {
        static UniTask Fails() => UniTask.FromException(new InvalidOperationException("Cannot start when Singleton is not set."));

        [Test]
        public void AFailureAfterPlayStopped_IsDropped()
        {
            bool playing = true;
            var run = PartySessionCreateGuard.RunAsync(() => { playing = false; return Fails(); }, () => playing);

            Assert.AreEqual(UniTaskStatus.Succeeded, run.Status, "the stop is not a fault: nothing is thrown");
            Assert.IsFalse(run.GetAwaiter().GetResult(), "and nobody claims a session");
        }

        [Test]
        public void AFailureWhilePlayRuns_IsThrownToTheCaller()
        {
            // Negative control: a real failed create must still reach the boot's retry and the invite's catch.
            var run = PartySessionCreateGuard.RunAsync(Fails, () => true);

            Assert.AreEqual(UniTaskStatus.Faulted, run.Status);
            Assert.Throws<InvalidOperationException>(() => run.GetAwaiter().GetResult());
        }

        [Test]
        public void ASessionCreatedWhilePlayRuns_IsClaimed()
        {
            int creates = 0;
            var run = PartySessionCreateGuard.RunAsync(() => { creates++; return UniTask.CompletedTask; }, () => true);

            Assert.IsTrue(run.GetAwaiter().GetResult());
            Assert.AreEqual(1, creates);
        }

        [Test]
        public void ASessionCreatedAfterPlayStopped_IsNotClaimed()
        {
            bool playing = true;
            var run = PartySessionCreateGuard.RunAsync(() => { playing = false; return UniTask.CompletedTask; }, () => playing);

            Assert.IsFalse(run.GetAwaiter().GetResult(), "no host flag, no roster, no InParty in edit mode");
        }

        [Test]
        public void NoCreateIsStarted_OncePlayHasStopped()
        {
            int creates = 0;
            var run = PartySessionCreateGuard.RunAsync(() => { creates++; return UniTask.CompletedTask; }, () => false);

            Assert.IsFalse(run.GetAwaiter().GetResult());
            Assert.AreEqual(0, creates, "the shutdown before the create took seconds and Play stopped in them");
        }

        [Test]
        public void NoPartySessionYet_IsItsOwnException_SoTheInviteWarnsAndTheUiStillResets()
        {
            // B63 (E-30eeaa1351, E-b61b021245): the friends panel catches System.Exception and reads Message.
            Exception e = new PartySessionNotReadyException();
            Assert.IsInstanceOf<InvalidOperationException>(e, "callers that caught the old type still catch it");
            Assert.AreEqual("Party session unavailable.", e.Message);
        }
    }
}
#endif
