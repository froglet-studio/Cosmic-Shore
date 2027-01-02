#if UNITY_EDITOR
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using UnityEngine;
using FakeSession = CosmicShore.Tests.PartyPushAndVoidedReadTests.FakeSession;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B68 (Docs/PartySystem/BUGS.md): a guest dropped just before a launch left no reason in either log. Each way out
    /// of a party now writes one, and a kick never reads like a removal by the service.
    /// </summary>
    [TestFixture]
    public class PartyDropReasonsTests
    {
        readonly List<Object> _made = new();
        T Track<T>(T o) where T : Object { _made.Add(o); return o; }

        [SetUp] public void SetUp() => NetSessionRecorder.Reset();

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _made) if (o) Object.DestroyImmediate(o);
            _made.Clear();
            NetSessionRecorder.Reset();
        }

        // ── The guest ──────────────────────────────────────────────────────────────────────────

        [Test]
        public void ClosedLink_SaysWhichEndClosedIt()
        {
            Assert.AreEqual("by this machine", PartyDropReasons.ForClosedLink(true, null));
            Assert.AreEqual("by the host, or timed out; bye", PartyDropReasons.ForClosedLink(false, "bye"));
        }

        [Test]
        public void SessionLoss_KeepsTheFirstReason_AndIsTakenOnce()
        {
            var loss = new SessionLossReport();
            loss.Note("removed");
            loss.Note("deleted");
            Assert.AreEqual("removed", loss.Take());
            Assert.IsNull(loss.Take());
        }

        [Test]
        public void RemovedFromTheSession_IsMarkedOnce_AndBeforeOurOwnLeave()
        {
            var svc = SessionService(out var fake);
            fake.Raise("RemovedFromSession");
            svc.LeaveAsync().GetAwaiter().GetResult();   // the recovery's leave, here ahead of the next poll

            // Only the first two: this fake's leave can fail and add the staleMembership mark, which is not under test.
            CollectionAssert.AreEqual(
                new[] { $"sessionLost {PartyDropReasons.RemovedByOthers}", "sessionLeft guest" }, Marks().Take(2));
        }

        [Test]
        public void RemovedFromTheSession_IsMarkedByTheNextPoll_WithoutWaitingForALeave()
        {
            var svc = SessionService(out var fake);
            fake.Raise("RemovedFromSession");
            svc.ConsumeRosterChanged();
            svc.ConsumeRosterChanged();
            AssertMarks($"sessionLost {PartyDropReasons.RemovedByOthers}");
        }

        [Test]
        public void OurOwnLeave_IsNotReportedAsALoss()
        {
            var svc = SessionService(out var fake);
            fake.OnLeave = () => fake.Raise("RemovedFromSession");
            svc.LeaveAsync().GetAwaiter().GetResult();
            Assert.AreEqual("sessionLeft guest", Marks()[0]);
            Assert.IsFalse(Marks().Any(m => m.StartsWith("sessionLost")), string.Join(" | ", Marks()));
        }

        // ── The host ───────────────────────────────────────────────────────────────────────────

        [Test]
        public void RosterRemoval_SaysWhetherTheServiceStatedIt()
        {
            var data = NewData();
            var members = new PartyMemberService(data, new SoapPartyEventBus(data));
            var session = FakeSession.Create(out _);   // an empty roster

            members.SyncFromSession(session, "me", new HashSet<string> { "p2" }, serverRead: false);
            AssertMarks($"partyGone Two: {PartyDropReasons.SaidGone}");

            NetSessionRecorder.Reset();
            data.PartyMembers.Add(new PartyPlayerData("p2", "Two", 1));
            members.SyncFromSession(session, "me");
            Assert.IsEmpty(Marks(), "one short read removes nobody, so it says nothing");
            members.SyncFromSession(session, "me");
            StringAssert.Contains("missing from 2 party reads", Marks().Single());
        }

        [Test]
        public void AKick_NamesWhoAsked_AndIsNotAlsoAServiceRemoval()
        {
            var data = NewData();
            data.IsPartyHost = true;
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            var members = new PartyMemberService(data, new SoapPartyEventBus(data));
            // Inactive, so Awake never runs (AbsenceStrikesTests' pattern).
            var go = Track(new GameObject("HostConnectionService (test)"));
            go.SetActive(false);
            var hcs = go.AddComponent<HostConnectionService>();
            SetField(hcs, "connectionData", data);
            SetField(hcs, "_partySessionService", new PartySessionService(data, gameData, null));

            hcs.KickPartyMemberAsync("p2").GetAwaiter().GetResult();
            members.SyncFromSession(FakeSession.Create(out _), "me", new HashSet<string> { "p2" });

            AssertMarks($"partyKick Two: by {nameof(AKick_NamesWhoAsked_AndIsNotAlsoAServiceRemoval)}");
        }

        // ── Helpers ────────────────────────────────────────────────────────────────────────────

        PartySessionService SessionService(out FakeSession fake)
        {
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            var svc = new PartySessionService(NewData(), gameData, null);
            var session = FakeSession.Create(out fake);
            gameData.ActiveSession = session;
            svc.Attach(session);
            return svc;
        }

        HostConnectionDataSO NewData()
        {
            var data = Track(ScriptableObject.CreateInstance<HostConnectionDataSO>());
            data.PartyMembers  = Track(ScriptableObject.CreateInstance<ScriptableListPartyPlayerData>());
            data.LocalPlayerId = "me";
            data.PartyMembers.Add(new PartyPlayerData("p2", "Two", 1));
            return data;
        }

        /// <summary>Compared as one string, so a failure prints the marks themselves.</summary>
        static void AssertMarks(params string[] expected) =>
            Assert.AreEqual(string.Join(" | ", expected), string.Join(" | ", Marks()));

        static string[] Marks() =>
            NetSessionRecorder.BuildRecord().lifecycle.Select(m => $"{m.e} {m.detail}").ToArray();

        static void SetField(object target, string name, object value) =>
            target.GetType().GetField(name, BindingFlags.NonPublic | BindingFlags.Instance).SetValue(target, value);
    }
}
#endif
