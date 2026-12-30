using System;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The pilot a game seats (<see cref="ModePilots"/>): the callsign has a sight that is built and a pilot
    /// in the catalog the game's hull can fly, or the row seats nobody.</summary>
    [TestFixture]
    public class ModePilotsTests
    {
        [Test]
        public void ScarabRally_SeatsNeedle_WhoseSightMarksGateRings()
        {
            Assert.AreEqual(PilotVision.Needle, ModePilots.SightFor(GameModes.ScarabRally));
            Assert.IsInstanceOf<NeedleSight>(PilotSightProviders.For(PilotVision.Needle));
        }

        [Test]
        public void EverySeatedCallsign_HasABuiltSight_AndAPilotInTheCatalog()
        {
            var catalog = PilotArtifactCatalogSO.Load();
            Assert.IsNotNull(catalog, "the pilot and artifact catalog");
            foreach (GameModes mode in Enum.GetValues(typeof(GameModes)))
            {
                var sight = ModePilots.SightFor(mode);
                if (sight == PilotVision.None) continue;
                Assert.IsNotNull(PilotSightProviders.For(sight), $"{mode} seats {sight}, whose sight is not built");
                bool found = false;
                foreach (var pilot in catalog.Pilots) found |= pilot && pilot.Vision == sight;
                Assert.IsTrue(found, $"{mode} seats {sight}, and no pilot in the catalog carries it");
            }
        }

        [Test]
        public void AGameWithNoRow_KeepsTheHangarsPilot() =>
            Assert.AreEqual(PilotVision.None, ModePilots.SightFor(GameModes.Random));
    }
}
