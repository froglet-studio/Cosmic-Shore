#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B56 (Docs/PartySystem/BUGS.md): every crystal and spend changed the profile, and every profile change saved the
    /// party player record. Dragun's machine sent 336-456 saves in a burst, all refused (429), on 3-4 Dec 2026.
    /// </summary>
    [TestFixture]
    public class IdentitySaveCoalescerTests
    {
        DateTime _now = new(2026, 12, 4, 0, 0, 0, DateTimeKind.Utc);
        readonly List<string> _saves = new();
        UniTaskCompletionSource<bool> _pending;
        bool _result = true;

        IdentitySaveCoalescer Make() { _saves.Clear(); return new IdentitySaveCoalescer(() => _now); }

        UniTask<bool> Save(string session, string name, int avatar)
        {
            _saves.Add($"{session}:{name}:{avatar}");
            return _pending != null ? _pending.Task : UniTask.FromResult(_result);
        }

        [Test]
        public void ACrystalBurst_WithTheSameIdentity_SavesOnce()
        {
            var c = Make();
            for (int i = 0; i < 300; i++) c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            Assert.AreEqual(1, _saves.Count, "before the fix: 300 saves");
            Assert.AreEqual(299, c.Skipped);
        }

        [Test]
        public void ARename_IsSaved_AndANewSessionIsSavedAgain()
        {
            var c = Make();
            c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            c.RequestAsync("party-1", "Dragoon", 3, Save).Forget();
            c.RequestAsync("party-1", "Dragoon", 4, Save).Forget();
            c.RequestAsync("party-2", "Dragoon", 4, Save).Forget();
            CollectionAssert.AreEqual(new[] { "party-1:Dragun:3", "party-1:Dragoon:3", "party-1:Dragoon:4", "party-2:Dragoon:4" }, _saves);
        }

        [Test]
        public void ChangesDuringASave_AreMerged_AndOnlyTheLatestFollows()
        {
            var c = Make();
            _pending = new UniTaskCompletionSource<bool>();
            c.RequestAsync("party-1", "A", 1, Save).Forget();
            c.RequestAsync("party-1", "B", 1, Save).Forget();
            c.RequestAsync("party-1", "C", 1, Save).Forget();
            Assert.AreEqual(1, _saves.Count, "one save at a time");

            var first = _pending;
            _pending = null;
            first.TrySetResult(true);
            CollectionAssert.AreEqual(new[] { "party-1:A:1", "party-1:C:1" }, _saves, "B was never needed");
        }

        [Test]
        public void AFailedSave_IsNotRetriedOnEveryCrystal_UntilTheWaitPasses()
        {
            var c = Make();
            _result = false;
            for (int i = 0; i < 50; i++) c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            Assert.AreEqual(1, _saves.Count, "before the fix every crystal retried a refused save");

            _now += IdentitySaveCoalescer.RetryAfterFailure;
            _result = true;
            c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            Assert.AreEqual(2, _saves.Count, "tried again once after the wait, then held");
        }

        [Test]
        public void AFailedSave_DoesNotHoldBackARename()
        {
            var c = Make();
            _result = false;
            c.RequestAsync("party-1", "Dragun", 3, Save).Forget();
            _result = true;
            c.RequestAsync("party-1", "Dragoon", 3, Save).Forget();
            Assert.AreEqual(2, _saves.Count);
        }
    }
}
#endif
