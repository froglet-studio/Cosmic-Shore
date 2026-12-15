using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Friction's AI seat order (<see cref="FrictionHunterVesselInitializer"/>): the launch panel's AI seats are the
    /// Squirrel racers and come first, so racer j is the base's seat j and reads the panel's seat-j picks; the Rhino
    /// hunters follow, each on its own stalking-ring slot counted from zero.
    /// </summary>
    public class FrictionRacerSeatTests
    {
        [Test]
        public void TheRacersTakeTheFirstSeats_TheHuntersTheRest()
        {
            // Three racers, then the pack.
            Assert.IsFalse(FrictionHunterVesselInitializer.IsHunterSeat(0, 3));
            Assert.IsFalse(FrictionHunterVesselInitializer.IsHunterSeat(2, 3));
            Assert.IsTrue(FrictionHunterVesselInitializer.IsHunterSeat(3, 3));
            Assert.IsTrue(FrictionHunterVesselInitializer.IsHunterSeat(7, 3));

            // No racers asked for: every seat is a hunter (and a nonsense negative count means none).
            Assert.IsTrue(FrictionHunterVesselInitializer.IsHunterSeat(0, 0));
            Assert.IsTrue(FrictionHunterVesselInitializer.IsHunterSeat(0, -2));
        }

        [Test]
        public void AHuntersRingSlot_CountsFromTheFirstHunter_NotTheFirstSeat()
        {
            Assert.AreEqual(0, FrictionHunterVesselInitializer.HunterRingSlot(3, 3));
            Assert.AreEqual(4, FrictionHunterVesselInitializer.HunterRingSlot(7, 3));

            // Control: with no racers the slot IS the seat, as it was when the pack was the whole roster.
            Assert.AreEqual(2, FrictionHunterVesselInitializer.HunterRingSlot(2, 0));
        }
    }
}
