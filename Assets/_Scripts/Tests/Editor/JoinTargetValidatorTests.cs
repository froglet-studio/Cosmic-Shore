#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// JoinTargetValidator Tests - the zero-request pre-flight that runs before an Accept / Join /
    /// Spectate tears the local host down (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md §3.7).
    ///
    /// WHY THIS MATTERS:
    /// A refusal here costs the player a toast; a wrong refusal costs them a join they could have
    /// made, and a missed refusal costs them their own session plus a scene-reload bounce. Both
    /// directions are pinned, including the "unknown list passes" rule - a null OnlinePlayers must
    /// never read as "nobody is online".
    /// </summary>
    [TestFixture]
    public class JoinTargetValidatorTests
    {
        private static PartyPlayerData Player(string id, string session, int count = 1, int max = 4, string match = "", string name = "Pilot") =>
            new PartyPlayerData(id, name, 0, count, max, match, session);

        private static JoinTargetVerdict Validate(IEnumerable<PartyPlayerData> online, string target, string session, bool spectate = false, bool offline = false, string expectMessageContains = null)
        {
            var verdict = JoinTargetValidator.Validate(online, target, session, spectate, offline, out var message);
            if (verdict == JoinTargetVerdict.Ok) Assert.IsEmpty(message);
            else
            {
                Assert.IsNotEmpty(message, "every refusal carries a player-facing sentence");
                if (expectMessageContains != null) StringAssert.Contains(expectMessageContains, message);
            }
            return verdict;
        }

        [SetUp]
        public void ForgetDrops() => DroppedPartySession.ResetForPlay();

        [TearDown]
        public void ForgetDropsAfter() => DroppedPartySession.ResetForPlay();

        // ── B58: a bounced member advertised the dead party until it re-hosted ─────────────────────────────

        [Test]
        public void B58_ABouncedMember_AdvertisesAPartyOfOneAndNoSession_AtOnce()
        {
            // The publish reads the roster (still 4) and the session reference (still the dead one) at the bounce.
            Assert.AreEqual(4, DroppedPartySession.AdvertisedCount("DEAD", 4), "before the bounce the row is the party's");
            Assert.AreEqual("DEAD", DroppedPartySession.Advertised("DEAD"));

            DroppedPartySession.Mark("DEAD");

            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount("DEAD", 4), "a party of one, whatever the roster still holds");
            Assert.AreEqual(string.Empty, DroppedPartySession.Advertised("DEAD"), "no session to join");
        }

        [Test]
        public void B58_TheRowStaysSolo_WhileTheRecoveryHoldsNoSession()
        {
            DroppedPartySession.Mark("DEAD");
            // The recovery drops the session reference before the roster is reset: the old count must not come back.
            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount(null, 4));
            Assert.AreEqual(string.Empty, DroppedPartySession.Advertised(null));
        }

        [Test]
        public void B58_TheNewSoloParty_IsAdvertisedAsUsual()
        {
            DroppedPartySession.Mark("DEAD");
            Assert.AreEqual("NEW", DroppedPartySession.Advertised("NEW"));
            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount("NEW", 1));
            Assert.AreEqual(3, DroppedPartySession.AdvertisedCount("NEW", 3), "and it grows as usual");
        }

        [Test]
        public void B58_AfterTheRecovery_ARejoinOfTheSameSession_IsAdvertised()
        {
            DroppedPartySession.Mark("S1");
            DroppedPartySession.RecoveryEnded();
            Assert.AreEqual("S1", DroppedPartySession.Advertised("S1"));
            Assert.AreEqual(4, DroppedPartySession.AdvertisedCount("S1", 4));
        }

        [Test]
        public void B58_NoSessionAtTheBounce_ChangesNothing()
        {
            DroppedPartySession.Mark(null);
            DroppedPartySession.Mark(string.Empty);
            Assert.AreEqual(2, DroppedPartySession.AdvertisedCount(null, 2));
            Assert.AreEqual("S1", DroppedPartySession.Advertised("S1"));
            Assert.IsFalse(DroppedPartySession.SawDrop(string.Empty));
        }

        [Test]
        public void B58_ALeaveOnPurpose_VacatesOurRow_UntilANewSessionIsLive()
        {
            // 8 Dec: Dragun, the host, left at 501.6 s and his new solo party was up at 519.1 s; his row kept the old
            // party for those 17.5 s. A leave now vacates the row at once, as a bounce does.
            DroppedPartySession.MarkVacated("LEFT");
            Assert.AreEqual(string.Empty, DroppedPartySession.Advertised("LEFT"), "no session to join while leaving");
            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount("LEFT", 4), "a party of one while leaving");
            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount(null, 4), "also between the leave and the new session");
            Assert.AreEqual("SOLO", DroppedPartySession.Advertised("SOLO"), "the new solo session is advertised as usual");
            Assert.AreEqual(1, DroppedPartySession.AdvertisedCount("SOLO", 1));

            DroppedPartySession.RecoveryEnded();
            Assert.AreEqual("LEFT", DroppedPartySession.Advertised("LEFT"), "a later rejoin of that party is advertised");
        }

        [Test]
        public void B58_ALeaveOnPurpose_IsNotADrop_ThePartyMayGoOn()
        {
            // The party a guest leaves goes on with the others: a full row of it is still full, not "no longer available".
            DroppedPartySession.MarkVacated("S1");
            Assert.IsFalse(DroppedPartySession.SawDrop("S1"));
            Assert.AreEqual(JoinTargetVerdict.PartyFull,
                Validate(new[] { Player("A", "S1", count: 4, max: 4) }, "A", "S1", expectMessageContains: "is full"));
        }

        [Test]
        public void B58_NoSessionAtTheLeave_ChangesNothing()
        {
            DroppedPartySession.MarkVacated(null);
            DroppedPartySession.MarkVacated(string.Empty);
            Assert.AreEqual(3, DroppedPartySession.AdvertisedCount("S1", 3));
            Assert.AreEqual("S1", DroppedPartySession.Advertised("S1"));
        }

        [Test]
        public void B58_TheDropIsRemembered_ForTheWindow_PastTheRecovery()
        {
            var t0 = new System.DateTime(2026, 12, 5, 19, 0, 0, System.DateTimeKind.Utc);
            DroppedPartySession.Mark("DEAD", t0);
            DroppedPartySession.RecoveryEnded();
            Assert.IsTrue(DroppedPartySession.SawDrop("DEAD", t0.AddSeconds(20)), "the Join of 5 Dec came 19 s after the bounce");
            Assert.IsFalse(DroppedPartySession.SawDrop("OTHER", t0.AddSeconds(20)));
            Assert.IsFalse(DroppedPartySession.SawDrop("DEAD", t0 + DroppedPartySession.RecentWindow + System.TimeSpan.FromSeconds(1)));
        }

        [Test]
        public void B58_AStaleFullRow_OfThePartyWeSawEnd_SaysEnded_NeverFull()
        {
            // 5 Dec: the row still read 4/4 with the dead session 19 s after the host left; the Join was refused "full".
            var staleRow = new[] { Player("A", "DEAD", count: 4, max: 4, name: "Soncub") };
            DroppedPartySession.Mark("DEAD");

            Assert.AreEqual(JoinTargetVerdict.SessionChanged,
                Validate(staleRow, "A", "DEAD", expectMessageContains: "Soncub's party is no longer available"));
        }

        [Test]
        public void B58_AFullParty_WeDidNotSeeEnd_IsStillFull()
        {
            DroppedPartySession.Mark("DEAD");
            Assert.AreEqual(JoinTargetVerdict.PartyFull,
                Validate(new[] { Player("A", "S1", count: 4, max: 4) }, "A", "S1", expectMessageContains: "is full"));
        }

        [Test]
        public void B58_APartyWeDropped_ThatShowsASeat_IsStillJoinable()
        {
            // Our own link dropped and the party lives on at 3/4: the drop never blocks a Join or a Rejoin.
            DroppedPartySession.Mark("S1");
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(new[] { Player("A", "S1", count: 3, max: 4) }, "A", "S1"));
        }

        [Test]
        public void HappyPath_TargetOnlineSameSessionWithRoom_IsOk() =>
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(new[] { Player("A", "S1", count: 2, max: 4) }, "A", "S1"));

        [Test]
        public void OfflineSession_RefusedBeforeAnythingElse() =>
            Assert.AreEqual(JoinTargetVerdict.OfflineSession, Validate(new[] { Player("A", "S1") }, "A", "S1", offline: true, expectMessageContains: "Offline"));

        [Test]
        public void EmptySessionId_IsNoSession() =>
            Assert.AreEqual(JoinTargetVerdict.NoSession, Validate(new[] { Player("A", "S1") }, "A", "", expectMessageContains: "joinable"));

        [Test]
        public void NullOnlineList_IsUnknownAndPasses() =>
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(null, "A", "S1"));

        [Test]
        public void TargetNotInLobby_IsTargetOffline() =>
            Assert.AreEqual(JoinTargetVerdict.TargetOffline, Validate(new[] { Player("B", "S2") }, "A", "S1", expectMessageContains: "no longer online"));

        [Test]
        public void TargetAdvertisesAnotherSession_IsSessionChanged() =>
            Assert.AreEqual(JoinTargetVerdict.SessionChanged, Validate(new[] { Player("A", "S9", name: "Ada") }, "A", "S1", expectMessageContains: "Ada's party is no longer available"));

        [Test]
        public void TargetAdvertisesNoSession_IsSessionChanged()
        {
            // A spectator or an offline peer publishes an empty partySession - nothing to join.
            Assert.AreEqual(JoinTargetVerdict.SessionChanged, Validate(new[] { Player("A", "") }, "A", "S1"));
        }

        // ── B29, the Accept case (defect 5 of the five-process runs) ────────────────────────────
        // Right after a host drop the sender re-creates its session and invites at once. The invite
        // used to be published ALONE, so a poll read the new invite next to the sender's OLD
        // partySession, and this pre-flight refused a valid invite as "no longer available".

        [Test]
        public void AFreshInvite_NextToAStaleAdvertisement_WasRefused()
        {
            // The failure mode itself, pinned: the invite names S2 while the row still says S1.
            Assert.AreEqual(JoinTargetVerdict.SessionChanged,
                Validate(new[] { Player("C", "S1", name: "PilotC") }, "C", "S2", expectMessageContains: "no longer available"));
        }

        [Test]
        public void AnInvitePublish_CarriesTheSessionItNames_SoTheAcceptPreFlightPasses()
        {
            var props = HostConnectionService.InvitePublicationProperties("line naming S2", "S2");
            Assert.AreEqual(2, props.Count, "the invite lines and the advertisement, in one save");
            Assert.AreEqual("line naming S2", props[Const("INVITE_PAYLOADS_KEY")]);
            Assert.AreEqual("S2", props[Const("PARTY_SESSION_KEY")]);
            // What the invitee's next poll reads for the sender, whenever it lands after that save.
            var sender = Player("C", props[Const("PARTY_SESSION_KEY")], name: "PilotC");
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(new[] { sender }, "C", "S2"));
        }

        [Test]
        public void AnInvitePublish_WithNoLiveSession_AdvertisesNone()
        {
            var props = HostConnectionService.InvitePublicationProperties(null, null);
            Assert.AreEqual(string.Empty, props[Const("INVITE_PAYLOADS_KEY")]);
            Assert.AreEqual(string.Empty, props[Const("PARTY_SESSION_KEY")]);
        }

        private static string Const(string name) =>
            (string)typeof(HostConnectionService)
                .GetField(name, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!
                .GetRawConstantValue();

        [Test]
        public void FullParty_IsPartyFull() =>
            Assert.AreEqual(JoinTargetVerdict.PartyFull, Validate(new[] { Player("A", "S1", count: 4, max: 4, name: "Ada") }, "A", "S1", expectMessageContains: "Ada's party is full"));

        [Test]
        public void UnknownPartyMax_DoesNotRefuse()
        {
            // partyMax 0 is "not published yet", not "no seats".
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(new[] { Player("A", "S1", count: 7, max: 0) }, "A", "S1"));
        }

        [Test]
        public void Spectate_TargetInMatch_WithASeat_IsOk() =>
            Assert.AreEqual(JoinTargetVerdict.Ok, Validate(new[] { Player("A", "S1", count: 3, max: 4, match: "Dogfight") }, "A", "S1", spectate: true));

        [Test]
        public void Spectate_FullParty_IsPartyFull() =>
            // A spectator takes a seat in the party's session, whose seat count is the party size.
            Assert.AreEqual(JoinTargetVerdict.PartyFull, Validate(new[] { Player("A", "S1", count: 4, max: 4, match: "Dogfight", name: "Ada") }, "A", "S1", spectate: true, expectMessageContains: "Ada's party is full"));

        [Test]
        public void Spectate_TargetNotInMatch_IsNotInMatch() =>
            Assert.AreEqual(JoinTargetVerdict.NotInMatch, Validate(new[] { Player("A", "S1", name: "Ada") }, "A", "S1", spectate: true, expectMessageContains: "Ada is not in a match"));

        [Test]
        public void Spectate_EmptySessionId_HasSpectateWording() =>
            Assert.AreEqual(JoinTargetVerdict.NoSession, Validate(new[] { Player("A", "S1") }, "A", "", spectate: true, expectMessageContains: "spectate"));

        [Test]
        public void MissingDisplayName_FallsBackToThatPilot() =>
            Assert.AreEqual(JoinTargetVerdict.PartyFull, Validate(new[] { Player("A", "S1", count: 4, max: 4, name: "") }, "A", "S1", expectMessageContains: "That pilot's party is full"));

        [Test]
        public void VerdictValues_AreStable()
        {
            // Serialization / analytics may persist the verdict; the numbers must not drift.
            Assert.AreEqual(0, (int)JoinTargetVerdict.Ok);
            Assert.AreEqual(1, (int)JoinTargetVerdict.OfflineSession);
            Assert.AreEqual(2, (int)JoinTargetVerdict.NoSession);
            Assert.AreEqual(3, (int)JoinTargetVerdict.TargetOffline);
            Assert.AreEqual(4, (int)JoinTargetVerdict.SessionChanged);
            Assert.AreEqual(5, (int)JoinTargetVerdict.PartyFull);
            Assert.AreEqual(6, (int)JoinTargetVerdict.NotInMatch);
        }
    }
}
#endif
