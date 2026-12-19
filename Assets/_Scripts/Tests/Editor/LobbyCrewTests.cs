#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="LobbyCrew"/> - the lobby's crew rules (Docs/MENU_REDESIGN_B.md Rev 170 B, Docs/UI/specs/crew-seats.md).
    /// The server checks every seat pick with <see cref="LobbyCrew.CanSit"/>, so these rules are what keep two people off
    /// one gun, a rider off a hull whose person rides elsewhere, and a helm from leaving the hull others sit on.
    /// </summary>
    public class LobbyCrewTests
    {
        const ulong A = 1, B = 2, C = 3, D = 4;
        const int Orca = 4;

        static LobbyCrew.Member Own(ulong client) => new(client, default);
        static LobbyCrew.Member On(ulong client, ulong helm, int seat) => new(client, new CrewPick(helm, seat));

        [Test]
        public void Default_IsOwnHelm()
        {
            CrewPick pick = default;
            Assert.IsFalse(pick.Aboard);
            Assert.IsFalse(pick.RidesWith(A));
            Assert.AreEqual(new CrewPick(), default(CrewPick));
        }

        [Test]
        public void Equality_IgnoresHelmAndSeatWhenNotAboard()
        {
            var a = new CrewPick { Aboard = false, Helm = 7, Seat = 2 };
            Assert.AreEqual(default(CrewPick), a);
            Assert.AreEqual(new CrewPick(B, 2), new CrewPick(B, 2));
            Assert.AreNotEqual(new CrewPick(B, 2), new CrewPick(B, 3));
            Assert.AreNotEqual(new CrewPick(B, 2), new CrewPick(C, 2));
        }

        [Test]
        public void CanSit_OnAFriendsGunnerSeat()
        {
            var m = new[] { Own(A), Own(B) };
            Assert.IsTrue(LobbyCrew.CanSit(A, B, 1, Orca, m));
            Assert.IsTrue(LobbyCrew.CanSit(A, B, 3, Orca, m));
        }

        [Test]
        public void CanSit_RefusesTheHelmAndSeatsPastTheHull()
        {
            var m = new[] { Own(A), Own(B) };
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 0, Orca, m), "the helm is the hull's own person's");
            Assert.IsFalse(LobbyCrew.CanSit(A, B, Orca, Orca, m));
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 1, 1, m), "a one-seat hull takes no crew");
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 1, LobbyCrew.MaxSeats + 1, m));
        }

        [Test]
        public void CanSit_RefusesASeatSomeoneHolds()
        {
            var m = new[] { Own(A), Own(B), On(C, B, 2) };
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 2, Orca, m));
            Assert.IsTrue(LobbyCrew.CanSit(A, B, 1, Orca, m));
            Assert.IsTrue(LobbyCrew.CanSit(C, B, 2, Orca, m), "your own seat stays yours");
        }

        [Test]
        public void CanSit_RefusesAHullWhosePersonRidesElsewhere()
        {
            var m = new[] { Own(A), On(B, C, 1), Own(C) };
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 2, Orca, m), "no chains");
        }

        [Test]
        public void CanSit_RefusesLeavingAHullOthersRide()
        {
            var m = new[] { Own(A), On(B, A, 1), Own(C) };
            Assert.IsFalse(LobbyCrew.CanSit(A, C, 1, Orca, m));
            Assert.IsTrue(LobbyCrew.CanSit(A, A, 2, Orca, m), "the helm may still take a gun on their own hull");
        }

        [Test]
        public void CanSit_RefusesAHelmNotInTheLobby()
        {
            var m = new[] { Own(A) };
            Assert.IsFalse(LobbyCrew.CanSit(A, D, 1, Orca, m));
            Assert.IsFalse(LobbyCrew.CanSit(A, B, 1, Orca, null));
        }

        [Test]
        public void Occupant_NamesWhoSitsWhere()
        {
            var m = new[] { Own(A), On(B, A, 2), On(C, A, 3) };
            Assert.AreEqual(0, LobbyCrew.Occupant(A, 0, m));
            Assert.AreEqual(-1, LobbyCrew.Occupant(A, 1, m), "an empty seat is the AI's");
            Assert.AreEqual(1, LobbyCrew.Occupant(A, 2, m));
            Assert.AreEqual(2, LobbyCrew.Occupant(A, 3, m));
        }

        [Test]
        public void Occupant_HelmOnOwnGunLeavesTheHelmToTheAI()
        {
            var m = new[] { On(A, A, 1) };
            Assert.AreEqual(-1, LobbyCrew.Occupant(A, 0, m));
            Assert.AreEqual(0, LobbyCrew.Occupant(A, 1, m));
        }

        [Test]
        public void Aboard_CountsTheHullsPeople()
        {
            var m = new[] { Own(A), On(B, A, 1), On(C, A, 2), Own(D) };
            Assert.AreEqual(3, LobbyCrew.Aboard(A, m));
            Assert.AreEqual(1, LobbyCrew.Aboard(D, m));
            Assert.AreEqual(0, LobbyCrew.Aboard(B, m));
        }
    }
}
#endif
