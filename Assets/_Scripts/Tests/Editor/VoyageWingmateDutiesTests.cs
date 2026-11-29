using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The vanilla six's voyage AI (Shombith, 2026-11-29): every one of them can sit in an AI seat, and the
    /// wingmates' Bounty and Hold the Core duties (<see cref="VoyageWingmateDuties"/>).</summary>
    public class VoyageWingmateDutiesTests
    {
        static readonly VesselClassType[] Vanilla =
        {
            VesselClassType.Squirrel, VesselClassType.Sparrow, VesselClassType.Dolphin,
            VesselClassType.Thresher, VesselClassType.TigerMoth, VesselClassType.Swordfish,
        };

        [Test]
        public void EveryVanillaVessel_HasAnEscortRole()
        {
            foreach (var v in Vanilla)
            {
                Assert.IsTrue(ArkEscortRoles.HasRole(v), v.ToString());
                Assert.IsNotInstanceOf<HeartChaserRole>(ArkEscortRoles.Create(v), v.ToString());
            }
        }

        [Test]
        public void Bounty_BreachesWhenOpen_HuntsOtherwise_FirstSeatGuardsUnderAttack()
        {
            Assert.AreEqual(VoyageDuty.Breach, VoyageWingmateDuties.Bounty(0, true, 3, true, true));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Bounty(1, false, 2, true, true));
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Bounty(0, false, 2, true, true));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Bounty(0, false, 2, true, false));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Bounty(0, false, 2, false, true));
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Bounty(1, false, 0, false, true),
                "every hull silenced: nothing to hunt, the role guards until she opens");
        }

        [Test]
        public void Hold_CultivatorsFill_OthersHuntTheCrew_GuardTheWave_FillWhenNotYours()
        {
            Assert.AreEqual(VoyageDuty.Fill, VoyageWingmateDuties.Hold(VesselRole.Cultivator, true, 2, true));
            Assert.AreEqual(VoyageDuty.Hunt, VoyageWingmateDuties.Hold(VesselRole.Destroyer, true, 1, true));
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Hold(VesselRole.Destroyer, false, 0, true));
            Assert.AreEqual(VoyageDuty.Fill, VoyageWingmateDuties.Hold(VesselRole.Destroyer, false, 0, false));
            Assert.AreEqual(VoyageDuty.Role, VoyageWingmateDuties.Hold(VesselRole.Guardian, true, 0, false));
        }

        [Test]
        public void HuntIndex_SpreadsSeats_FillAngle_SpacesThem()
        {
            Assert.AreEqual(-1, VoyageWingmateDuties.HuntIndex(0, 0));
            Assert.AreEqual(0, VoyageWingmateDuties.HuntIndex(2, 2));
            Assert.AreEqual(1, VoyageWingmateDuties.HuntIndex(1, 3));
            Assert.AreEqual(120f, VoyageWingmateDuties.FillAngle(1, 0f, 10f), 1e-3f);
            Assert.AreEqual(90f, VoyageWingmateDuties.FillAngle(0, 2.5f, 10f), 1e-3f);
        }
    }
}
