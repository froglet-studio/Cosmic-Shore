using System.Collections.Generic;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The swap the crew recommends on Your Ark (Frogma Rev 151 D; <see cref="VoyageSwapAdvice"/>): only a swap that raises
    /// the fit, the biggest raise, the AI seats before yours on a tie, and never a swap the seat may not take.
    /// </summary>
    public class VoyageSwapAdviceTests
    {
        static readonly VesselArchetype[] Escort = { VesselArchetype.Nuke, VesselArchetype.Sapper, VesselArchetype.Enhancer };
        static readonly VesselArchetype[] Defence = { VesselArchetype.Pumper, VesselArchetype.Sapper, VesselArchetype.Nuke };

        static readonly VesselArchetype[] Sparrow = { VesselArchetype.Sapper, VesselArchetype.Harraser, VesselArchetype.Builder };
        static readonly VesselArchetype[] Squirrel = { VesselArchetype.Pumper, VesselArchetype.Harraser };
        static readonly VesselArchetype[] Dolphin = { VesselArchetype.Nuke, VesselArchetype.Harraser, VesselArchetype.Pumper };
        static readonly VesselArchetype[] TigerMoth = { VesselArchetype.Pumper, VesselArchetype.Enhancer };

        static readonly IReadOnlyList<VesselArchetype>[] Default = { Sparrow, Squirrel, Dolphin };

        [Test]
        public void Escort_TigerMothForTheSquirrel_RaisesTheFitByHalf()
        {
            var candidates = new IReadOnlyList<VesselArchetype>[] { TigerMoth };
            Assert.IsTrue(VoyageSwapAdvice.Best(Escort, Default, candidates, null, new[] { 1, 2, 0 }, out var swap));
            Assert.AreEqual(1, swap.Seat, "the Squirrel's seat fills no ask");
            Assert.AreEqual(0, swap.Candidate);
            Assert.AreEqual(2.5f, swap.Fit);
            Assert.AreEqual(0.5f, swap.Gain);
            Assert.AreEqual(VesselArchetype.Enhancer, swap.Fills);
            Assert.AreEqual(0.5f, swap.Meets, "Enhancer is the Tiger Moth's secondary");
        }

        [Test]
        public void ASwapThatRaisesNothing_IsNotOffered()
        {
            // Every seat of the defence ask is met fully by the default squad's best assignment but one: Squirrel is the
            // Pumper. A second Squirrel adds nothing.
            var candidates = new IReadOnlyList<VesselArchetype>[] { Squirrel };
            Assert.AreEqual(3f, VesselArchetypes.Fit(Defence, Default));
            Assert.IsFalse(VoyageSwapAdvice.Best(Defence, Default, candidates, null, null, out _));
        }

        [Test]
        public void AForbiddenSwap_IsNeverOffered()
        {
            var candidates = new IReadOnlyList<VesselArchetype>[] { TigerMoth };
            Assert.IsFalse(VoyageSwapAdvice.Best(Escort, Default, candidates, (seat, c) => seat != 1, null, out _),
                "only the Squirrel's seat gains, and it is not the player's to change");
        }

        [Test]
        public void OnATie_TheEarlierSeatInTheOrderWins()
        {
            // Two empty seats: the Sparrow in either raises the fit by one. The order puts the AI seat (2) before yours (0).
            var seats = new IReadOnlyList<VesselArchetype>[] { null, Dolphin, null };
            var candidates = new IReadOnlyList<VesselArchetype>[] { Sparrow };
            Assert.IsTrue(VoyageSwapAdvice.Best(Escort, seats, candidates, null, new[] { 2, 1, 0 }, out var swap));
            Assert.AreEqual(2, swap.Seat);
            Assert.IsTrue(VoyageSwapAdvice.Best(Escort, seats, candidates, null, null, out swap));
            Assert.AreEqual(0, swap.Seat, "with no order, seat order");
        }

        [Test]
        public void NoAsk_NoAdvice()
        {
            var candidates = new IReadOnlyList<VesselArchetype>[] { TigerMoth };
            Assert.IsFalse(VoyageSwapAdvice.Best(System.Array.Empty<VesselArchetype>(), Default, candidates, null, null, out _));
        }
    }
}
