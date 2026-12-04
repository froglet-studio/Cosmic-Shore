#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using Unity.Services.Multiplayer;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The party recovery fixes from the four-player test of 2026-10-30 (Docs/PartySystem/BUGS.md B39-B42): a dead
    /// session stops being offered, a stale lobby membership is recognised, and a host with others in its party cannot
    /// end it by pressing Join or Spectate.
    /// </summary>
    [TestFixture]
    public class PartyRecoveryTests
    {
        readonly List<Object> _made = new();
        T Track<T>(T o) where T : Object { _made.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _made) if (o) Object.DestroyImmediate(o);
            _made.Clear();
        }

        // ── DeadPartySessions ──────────────────────────────────────────────────────────────────

        [Test]
        public void DeadSession_IsDeadForItsLifetime_ThenOfferedAgain()
        {
            var t0 = new DateTime(2026, 10, 30, 23, 59, 0, DateTimeKind.Utc);
            DeadPartySessions.Mark("kyoki-session", t0);

            Assert.IsTrue(DeadPartySessions.IsDead("kyoki-session", t0.AddMinutes(1)));
            Assert.IsFalse(DeadPartySessions.IsDead("another-session", t0.AddMinutes(1)), "only the session that failed");
            Assert.IsFalse(DeadPartySessions.IsDead("kyoki-session", t0 + DeadPartySessions.Lifetime + TimeSpan.FromSeconds(1)));
        }

        [Test]
        public void DeadSession_EmptyIdIsNeverDead()
        {
            DeadPartySessions.Mark(string.Empty);
            DeadPartySessions.Mark(null);
            Assert.IsFalse(DeadPartySessions.IsDead(string.Empty));
            Assert.AreEqual(string.Empty, DeadPartySessions.Live(string.Empty));
        }

        [Test]
        public void DeadSession_LiveClearsTheAdvertisement()
        {
            DeadPartySessions.Mark("gone-1");
            Assert.AreEqual(string.Empty, DeadPartySessions.Live("gone-1"), "a dead session is advertised as none, so the row offers no Join");
            Assert.AreEqual("alive-1", DeadPartySessions.Live("alive-1"));
        }

        // ── StaleLobbyMembership ───────────────────────────────────────────────────────────────

        [Test]
        public void AlreadyMember_IsRecognisedAnywhereInTheChain()
        {
            var conflict = new SessionException("[Error: SessionConflict] [Message: player is already a member of the lobby]",
                SessionError.SessionConflict, null);
            Assert.IsTrue(StaleLobbyMembership.IsAlreadyMember(conflict));
            Assert.IsTrue(StaleLobbyMembership.IsAlreadyMember(new Exception("join failed", new Exception("Player is ALREADY A MEMBER"))));
            Assert.IsFalse(StaleLobbyMembership.IsAlreadyMember(new Exception("lobby not found")));
            Assert.IsFalse(StaleLobbyMembership.IsAlreadyMember(null));
        }

        [Test]
        public void FailedJoin_LeavesAMembershipUnlessRefusedAtTheDoor()
        {
            Assert.IsTrue(StaleLobbyMembership.MayHaveLeftAMembership(
                new SessionException("Failed to join allocation", SessionError.Unknown, new Exception("Not Found: join code not found"))),
                "the lobby took us, the Relay did not: we are still listed");
            Assert.IsFalse(StaleLobbyMembership.MayHaveLeftAMembership(new SessionException("lobby is full", SessionError.Unknown, null)));
            Assert.IsFalse(StaleLobbyMembership.MayHaveLeftAMembership(new OperationCanceledException()));
        }

        // The join rule itself, with the removal and the wait recorded (B40 again, 2026-12-02: Garrett's and Will's first
        // press cleared the membership, was refused "already a member" again and went red; the second press joined).

        static SessionException AlreadyMember() =>
            new SessionException("[Error: SessionConflict] [Message: player is already a member of the lobby]",
                SessionError.SessionConflict, null);

        int _joins, _removes;
        readonly List<int> _waits = new();

        int RunJoin(int alreadyMemberRefusals, bool leaveOnFailure = true, Exception otherFailure = null)
        {
            _joins = 0; _removes = 0; _waits.Clear();
            return StaleLobbyMembership.JoinAsync("lobby-1", () =>
                {
                    _joins++;
                    if (_joins <= alreadyMemberRefusals) throw AlreadyMember();
                    if (otherFailure != null) throw otherFailure;
                    return UniTask.FromResult(5);
                },
                leaveOnFailure, "Test",
                () => { _removes++; return UniTask.FromResult(true); },
                ms => { _waits.Add(ms); return UniTask.CompletedTask; }).GetAwaiter().GetResult();
        }

        [Test]
        public void StaleJoin_ClearedOnce_JoinsOnTheSecondTry()
        {
            Assert.AreEqual(5, RunJoin(alreadyMemberRefusals: 1));
            Assert.AreEqual(2, _joins);
            Assert.AreEqual(1, _removes);
            Assert.IsEmpty(_waits, "the first clear does not wait");
        }

        [Test]
        public void StaleJoin_StillListedAfterTheFirstClear_ClearsAgainAfterASettle_AndJoins()
        {
            // The 2026-12-02 shape. Before the fix this threw on the second refusal and left the membership in place.
            Assert.AreEqual(5, RunJoin(alreadyMemberRefusals: 2));
            Assert.AreEqual(3, _joins);
            Assert.AreEqual(2, _removes);
            CollectionAssert.AreEqual(new[] { StaleLobbyMembership.SettleMs }, _waits);
        }

        [Test]
        public void StaleJoin_ListedThroughEveryClear_LeavesNothingBehind()
        {
            Assert.Throws<SessionException>(() => RunJoin(alreadyMemberRefusals: 99));
            Assert.AreEqual(StaleLobbyMembership.MaxClears + 1, _joins, "one join per clear, plus the first");
            Assert.AreEqual(StaleLobbyMembership.MaxClears + 1, _removes, "every clear, and one more so the next press starts clean");
        }

        [Test]
        public void StaleJoin_PresenceJoin_DoesNotRemoveAfterItsLastClear()
        {
            Assert.Throws<SessionException>(() => RunJoin(alreadyMemberRefusals: 99, leaveOnFailure: false));
            Assert.AreEqual(StaleLobbyMembership.MaxClears, _removes);
        }

        [Test]
        public void StaleJoin_OtherFailure_RemovesOnce_FullDoesNot()
        {
            var deadRelay = new SessionException("Failed to join allocation", SessionError.Unknown, new Exception("Not Found: join code not found"));
            Assert.Throws<SessionException>(() => RunJoin(alreadyMemberRefusals: 0, otherFailure: deadRelay));
            Assert.AreEqual(1, _joins);
            Assert.AreEqual(1, _removes);

            Assert.Throws<SessionException>(() => RunJoin(alreadyMemberRefusals: 0, otherFailure: new SessionException("lobby is full", SessionError.Unknown, null)));
            Assert.AreEqual(0, _removes, "a full party never took us");
        }

        // ── A host's own party ─────────────────────────────────────────────────────────────────

        [Test]
        public void HostWithOthers_WouldEndItsParty_SoloHostWouldNot()
        {
            var data = Track(ScriptableObject.CreateInstance<HostConnectionDataSO>());
            data.PartyMembers = Track(ScriptableObject.CreateInstance<ScriptableListPartyPlayerData>());
            data.IsPartyHost = true;
            data.PartyMembers.Add(new PartyPlayerData("me", "Me", 0));
            Assert.IsFalse(PartyInviteController.WouldEndOwnParty(data), "the eager solo host: nobody else to bounce");

            data.PartyMembers.Add(new PartyPlayerData("p2", "Shombith", 0));
            Assert.IsTrue(PartyInviteController.WouldEndOwnParty(data), "Caleb's spectate on 2026-10-30 bounced Shombith");

            data.IsPartyHost = false;
            Assert.IsFalse(PartyInviteController.WouldEndOwnParty(data), "a guest's join ends nobody else's party");
            Assert.IsFalse(PartyInviteController.WouldEndOwnParty(null));
        }
    }
}
#endif
