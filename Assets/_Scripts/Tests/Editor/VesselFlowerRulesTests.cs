#if UNITY_EDITOR
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary><see cref="VesselFlowerRules"/>: which result lights which petal of the vessel's flower (P8).</summary>
    public class VesselFlowerRulesTests
    {
        [Test]
        public void AWinAtI3_InAnArcadeGame_Earns()
        {
            Assert.IsTrue(VesselFlowerRules.Earns(true, 3, false));
            Assert.IsTrue(VesselFlowerRules.Earns(true, 4, false));
        }

        [Test]
        public void ALoss_ALowerRung_OrAnArenaMatch_EarnsNothing()
        {
            Assert.IsFalse(VesselFlowerRules.Earns(false, 4, false));
            Assert.IsFalse(VesselFlowerRules.Earns(true, 2, false));
            Assert.IsFalse(VesselFlowerRules.Earns(true, 4, true));
        }

        [Test]
        public void MassAndSpaceGames_LightTheOneMassSpacePetal()
        {
            Assert.IsTrue(VesselFlowerRules.TryPetalFor(GameModes.Tollway, null, out var mass));
            Assert.AreEqual(ArcadeCategory.MassSpace, mass);
            Assert.IsTrue(VesselFlowerRules.TryPetalFor(GameModes.BroodRush, null, out var both));
            Assert.AreEqual(ArcadeCategory.MassSpace, both);
        }

        [Test]
        public void PartyGames_LightNoPetal()
        {
            Assert.IsFalse(VesselFlowerRules.TryPetalFor(GameModes.Scurry, null, out _));
            Assert.IsFalse(VesselFlowerRules.TryPetalFor(GameModes.Maelstrom, null, out _));
        }

        [Test]
        public void TheFlowerHasThreePetals_InTimeChargeMassSpaceOrder()
        {
            Assert.AreEqual(3, VesselFlowerRules.Petals.Length);
            Assert.AreEqual(0, VesselFlowerRules.IndexOf(ArcadeCategory.Time));
            Assert.AreEqual(1, VesselFlowerRules.IndexOf(ArcadeCategory.Charge));
            Assert.AreEqual(2, VesselFlowerRules.IndexOf(ArcadeCategory.MassSpace));
            Assert.AreEqual(-1, VesselFlowerRules.IndexOf(ArcadeCategory.Party));
        }
    }
}
#endif
