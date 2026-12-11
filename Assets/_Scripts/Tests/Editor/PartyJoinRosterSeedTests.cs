#if UNITY_EDITOR
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using Unity.Services.Multiplayer;
using UnityEngine;
using Object = UnityEngine.Object;
using RosterPlayer = CosmicShore.Tests.AbsenceStrikesTests.RosterPlayer;
using RosterSession = CosmicShore.Tests.AbsenceStrikesTests.RosterSession;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B57 (Docs/PartySystem/BUGS.md): a pilot who joined a party saw only themselves and the host in the
    /// party tree for 17-20 s. The join seeded those two rows and left the rest to the safety poll, and the
    /// session raises no PlayerJoined for players who were there before us.
    ///
    /// WHY: the roster a joiner sees must come from the join's own snapshot, at the join. A test on one
    /// machine with two players cannot show it: the host is the only other member there.
    /// </summary>
    [TestFixture]
    public class PartyJoinRosterSeedTests
    {
        readonly List<Object> _made = new();
        T Track<T>(T o) where T : Object { _made.Add(o); return o; }

        HostConnectionDataSO _data;
        PartyMemberService _members;

        [SetUp]
        public void SetUp()
        {
            _data = Track(ScriptableObject.CreateInstance<HostConnectionDataSO>());
            _data.PartyMembers = Track(ScriptableObject.CreateInstance<ScriptableListPartyPlayerData>());
            _data.LocalPlayerId = "me";
            _data.LocalDisplayName = "Me";
            _members = new PartyMemberService(_data, new SoapPartyEventBus(_data));
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _made) if (o) Object.DestroyImmediate(o);
            _made.Clear();
        }

        [Test]
        public void FourPlayerSnapshot_SeedsFourMembers_AtTheJoin()
        {
            var session = Session("host", "p2", "p3", "me");

            bool whole = _members.SeedFromJoinedSession(session, new PartyPlayerData("host", "Host", 0));

            Assert.IsTrue(whole, "the snapshot held the pilot we joined through");
            CollectionAssert.AreEquivalent(new[] { "me", "host", "p2", "p3" }, Ids(),
                "every member of the joined session is in the party tree at the join, not on the next safety poll");
            Assert.AreEqual("me", _data.PartyMembers[0].PlayerId, "the local player is still seeded first");
        }

        [Test]
        public void TheRosterBeforeTheJoin_IsReplaced()
        {
            _data.PartyMembers.Add(new PartyPlayerData("old", "Old", 0));

            _members.SeedFromJoinedSession(Session("host", "me"), new PartyPlayerData("host", "Host", 0));

            CollectionAssert.AreEquivalent(new[] { "me", "host" }, Ids(), "the party we left is not carried over");
        }

        [Test]
        public void ASpectator_IsNotSeated()
        {
            var session = Session("host", "me");
            ((RosterSession)(object)session).Players.Add(Player("watcher", spectator: true));

            _members.SeedFromJoinedSession(session, new PartyPlayerData("host", "Host", 0));

            CollectionAssert.DoesNotContain(Ids(), "watcher");
        }

        [Test]
        public void ShortSnapshot_StillSeatsThePilotClicked_AndSaysSo()
        {
            // The snapshot holds only us: the caller must bring the next server read forward.
            bool whole = _members.SeedFromJoinedSession(Session("me"), new PartyPlayerData("host", "Host", 0));

            Assert.IsFalse(whole, "a snapshot without the pilot we joined through is short");
            CollectionAssert.AreEquivalent(new[] { "me", "host" }, Ids());
        }

        [Test]
        public void NullSession_SeatsTheLocalPlayerAndThePilotClicked()
        {
            bool whole = _members.SeedFromJoinedSession(null, new PartyPlayerData("host", "Host", 0));

            Assert.IsFalse(whole);
            CollectionAssert.AreEquivalent(new[] { "me", "host" }, Ids());
        }

        [Test]
        public void BothJoinPaths_SeedFromTheSession()
        {
            // The defect was at the call sites: each seeded two rows by hand. Hold them to the one seam.
            string source = System.IO.File.ReadAllText("Assets/_Scripts/Controller/Party/HostConnectionService.cs");
            int calls = source.Split(new[] { "_memberService.SeedFromJoinedSession(" }, System.StringSplitOptions.None).Length - 1;
            Assert.AreEqual(2, calls, "AcceptInviteAsync and JoinPartyDirectAsync both seed from the joined session's snapshot");
        }

        List<string> Ids()
        {
            var ids = new List<string>();
            foreach (var m in _data.PartyMembers) ids.Add(m.PlayerId);
            return ids;
        }

        static ISession Session(params string[] playerIds)
        {
            var session = RosterSession.Create(out var roster);
            foreach (var id in playerIds) roster.Players.Add(Player(id));
            return session;
        }

        static IReadOnlyPlayer Player(string id, bool spectator = false)
        {
            var proxy = DispatchProxy.Create<IReadOnlyPlayer, RosterPlayer>();
            var p = (RosterPlayer)(object)proxy;
            p.IdValue = id;
            p.PropertiesValue["displayName"] = new PlayerProperty(id, VisibilityPropertyOptions.Public);
            if (spectator)
                p.PropertiesValue[PartySessionService.SPECTATOR_KEY] = new PlayerProperty("1", VisibilityPropertyOptions.Public);
            return proxy;
        }
    }
}
#endif
