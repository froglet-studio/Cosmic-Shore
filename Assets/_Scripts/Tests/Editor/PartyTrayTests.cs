#if UNITY_EDITOR
using CosmicShore.UI;
using NUnit.Framework;
using Status = CosmicShore.UI.OnlineInfoEntry.Status;
using JoinMode = CosmicShore.UI.OnlineInfoEntry.JoinMode;
using Group = CosmicShore.UI.FriendsListPanel.OnlineGroupKind;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Rev 40 E, the friends tray (Docs/MENU_REDESIGN_B.md section 107): one verb per online row in one slot, rows
    /// grouped by that verb, and the party card's summary line built from authored words.
    /// </summary>
    [TestFixture]
    public class PartyTrayTests
    {
        // ── One verb per row ───────────────────────────────────────────────────────────────────

        [Test]
        public void ASoloPilotInTheMenu_RowSaysInvite_ButJoinStaysForTheProfileCard()
        {
            // Every pilot in the menu hosts their own eager party, so the old row offered INVITE and JOIN side by side.
            // The row now shows INVITE alone; Join stays on its state so the profile card can offer it (2026-10-31).
            Assert.AreEqual((true, JoinMode.Join), FriendsListPanel.OneVerb(Status.Online, JoinMode.Join));
            Assert.AreEqual((true, false, false), KitOnlineRow.VisibleParts(true, true, true, false, preferInvite: true),
                "the row's one button is INVITE");
            Assert.AreEqual((false, false, true), KitOnlineRow.VisibleParts(true, true, true, true, preferInvite: true),
                "an invite out still shows only Cancel");
        }

        [Test]
        public void APilotInAnotherParty_IsJoined_NotInvited()
        {
            Assert.AreEqual((false, JoinMode.Join), FriendsListPanel.OneVerb(Status.InLobby, JoinMode.Join));
            Assert.AreEqual((false, JoinMode.JoinDisabled), FriendsListPanel.OneVerb(Status.LobbyFull, JoinMode.JoinDisabled));
        }

        [Test]
        public void APilotInAMatch_IsSpectated()
        {
            Assert.AreEqual((false, JoinMode.Spectate), FriendsListPanel.OneVerb(Status.InMatch, JoinMode.Spectate));
        }

        [Test]
        public void TheRowShowsOneButton_CancelThenJoinThenInvite()
        {
            Assert.AreEqual((false, false, true), KitOnlineRow.VisibleParts(true, true, true, true), "an invite out: only Cancel");
            Assert.AreEqual((false, true, false), KitOnlineRow.VisibleParts(true, true, true, false), "INVITE and SPECTATE overlapped");
            Assert.AreEqual((true, false, false), KitOnlineRow.VisibleParts(true, true, false, false));
            Assert.AreEqual((false, false, false), KitOnlineRow.VisibleParts(true, false, false, false), "nothing to do: no button");
            Assert.AreEqual((true, true, false), KitOnlineRow.VisibleParts(false, true, true, false), "off: every verb, as before");
        }

        // ── Groups ─────────────────────────────────────────────────────────────────────────────

        [Test]
        public void RowsAreGroupedByWhatCanBeDoneWithThem()
        {
            Assert.AreEqual(Group.InTheMenu, FriendsListPanel.GroupFor(Status.Online, false));
            Assert.AreEqual(Group.JoinTheirParty, FriendsListPanel.GroupFor(Status.InLobby, false));
            Assert.AreEqual(Group.JoinTheirParty, FriendsListPanel.GroupFor(Status.LobbyFull, false));
            Assert.AreEqual(Group.InAMatch, FriendsListPanel.GroupFor(Status.InMatch, false));
            Assert.AreEqual(Group.YouInvited, FriendsListPanel.GroupFor(Status.Online, true), "an invite out wins over the status");
        }

        // ── The molecule grows from the host (section 109) ──────────────────────────────────────

        [Test]
        public void TheRing_IsTheMembersAndOneOpenSocket()
        {
            Assert.AreEqual(1, ArcadeLobbyList.RingSeats(1, 4), "alone: the host and one socket");
            Assert.AreEqual(2, ArcadeLobbyList.RingSeats(2, 4), "one member and a socket");
            Assert.AreEqual(3, ArcadeLobbyList.RingSeats(3, 4));
            Assert.AreEqual(3, ArcadeLobbyList.RingSeats(4, 4), "full: no socket");
            Assert.AreEqual(4, ArcadeLobbyList.RingSeats(4, 6), "not fixed to four: a six-seat panel shows three members and a socket");
            Assert.AreEqual(5, ArcadeLobbyList.RingSeats(6, 6), "and all five round the host when full");
            Assert.AreEqual(0, ArcadeLobbyList.RingSeats(1, 1));
        }

        [Test]
        public void TheRing_SpreadsEvenly_AndThreeIsTheOldTriangle()
        {
            Assert.AreEqual(270f, ArcadeLobbyList.MoleculeAngle(0, 1), 1e-4, "one seat straight below the host");
            Assert.AreEqual(180f, ArcadeLobbyList.MoleculeAngle(0, 2), 1e-4);
            Assert.AreEqual(0f, ArcadeLobbyList.MoleculeAngle(1, 2), 1e-4);
            CollectionAssert.AreEqual(new[] { 150f, 270f, 30f },
                new[] { ArcadeLobbyList.MoleculeAngle(0, 3), ArcadeLobbyList.MoleculeAngle(1, 3), ArcadeLobbyList.MoleculeAngle(2, 3) },
                "author_menu_arcade.MOL_ANGLES: the prefab's full-party ring");
        }

        // ── Rev 172 A: the crown and the right verb (section 267) ──────────────────────────────

        [Test]
        public void TheCrown_StandsTheSeatsInOneRowUnderTheHost()
        {
            Assert.AreEqual(new UnityEngine.Vector2(0f, -150f), ArcadeLobbyList.CrownSeat(0, 1, 124f, 150f), "one seat straight below");
            Assert.AreEqual(new UnityEngine.Vector2(-62f, -150f), ArcadeLobbyList.CrownSeat(0, 2, 124f, 150f));
            Assert.AreEqual(new UnityEngine.Vector2(62f, -150f), ArcadeLobbyList.CrownSeat(1, 2, 124f, 150f));
            Assert.AreEqual(new UnityEngine.Vector2(-124f, -150f), ArcadeLobbyList.CrownSeat(0, 3, 124f, 150f));
            Assert.AreEqual(new UnityEngine.Vector2(124f, -150f), ArcadeLobbyList.CrownSeat(2, 3, 124f, 150f));
        }

        [Test]
        public void TheCrownRow_IsCentredUnderThePanel_WithTheHostBesideItsName()
        {
            // The host stands 56 left of the row's centre so its name fits beside the halo; the row stays centred.
            Assert.AreEqual(new UnityEngine.Vector2(-68f, -170f), ArcadeLobbyList.CrownSeat(0, 3, 124f, 170f, 56f));
            Assert.AreEqual(new UnityEngine.Vector2(56f, -170f), ArcadeLobbyList.CrownSeat(1, 3, 124f, 170f, 56f));
            Assert.AreEqual(new UnityEngine.Vector2(180f, -170f), ArcadeLobbyList.CrownSeat(2, 3, 124f, 170f, 56f));
        }

        [Test]
        public void ABond_RunsRimToRing_NeverUnderAnAvatar()
        {
            ArcadeLobbyList.BondSpan(UnityEngine.Vector2.zero, new UnityEngine.Vector2(0f, -150f), 56f, 40f,
                                     out var start, out float degrees, out float length);
            Assert.AreEqual(0f, start.x, 1e-3);
            Assert.AreEqual(-56f, start.y, 1e-3, "it starts at the host's rim");
            Assert.AreEqual(-90f, degrees, 1e-3, "straight down");
            Assert.AreEqual(54f, length, 1e-3, "and stops at the seat's ring");
        }

        [Test]
        public void YourPartyFull_ALonePilotsRow_ShowsNoJoin()
        {
            // Section 264, bug 1: Invite was turned off for a full party and the row fell through to JOIN.
            Assert.AreEqual((false, false, false), KitOnlineRow.VisibleParts(true, false, true, false, preferInvite: true));
        }

        [Test]
        public void ASentInvite_GivesWay_WhenTheyCannotTakeIt()
        {
            Assert.IsTrue(FriendsListPanel.InviteStillShown(Status.Online));
            Assert.IsTrue(FriendsListPanel.InviteStillShown(Status.InLobby));
            Assert.IsFalse(FriendsListPanel.InviteStillShown(Status.InMatch), "they started a match: Spectate, not Cancel");
            Assert.IsFalse(FriendsListPanel.InviteStillShown(Status.LobbyFull));
            Assert.IsFalse(FriendsListPanel.InviteStillShown(Status.InYourParty));
        }

        [Test]
        public void TheProfileCard_LeadsWithTheRowsVerb()
        {
            Assert.IsTrue(FriendProfilePopup.InviteLeads(true, Status.Online, true), "alone in the menu: Invite first, Join under it");
            Assert.IsFalse(FriendProfilePopup.InviteLeads(true, Status.InLobby, true), "in a party with room: Join first");
            Assert.IsFalse(FriendProfilePopup.InviteLeads(true, Status.Online, false), "nothing to invite to: Join first");
            Assert.IsFalse(FriendProfilePopup.InviteLeads(false, Status.Online, true), "off: the authored places");
        }

        [Test]
        public void AJoin_AsksFirst_OnlyWhenItLeavesAParty()
        {
            Assert.IsFalse(FriendsListPanel.JoinLeavesAParty(1), "alone: nothing to leave");
            Assert.IsTrue(FriendsListPanel.JoinLeavesAParty(2));
        }

        // ── The party card's summary ───────────────────────────────────────────────────────────

        const string Template = "{host} - {seats}";

        string Summary(string host, int open) =>
            ArcadeLobbyList.PartySummary(Template, host, open, "1 seat open", "{count} seats open", "Party full");

        [Test]
        public void TheSummary_SaysWhoHostsAndTheOpenSeats()
        {
            Assert.AreEqual("You host - 1 seat open", Summary("You host", 1));
            Assert.AreEqual("Kai hosts - 3 seats open", Summary("Kai hosts", 3));
            Assert.AreEqual("You host - Party full", Summary("You host", 0));
        }

        [Test]
        public void AnEmptyTemplate_ShowsNothing()
        {
            Assert.AreEqual(string.Empty,
                ArcadeLobbyList.PartySummary(string.Empty, "You host", 2, "1 seat open", "{count} seats open", "Party full"),
                "a line is deleted by blanking its field (CLAUDE.md, player-facing text)");
        }
    }
}
#endif
