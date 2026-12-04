using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Voyages Milestone 1 (Shombith, 2026-11-16): the crew's job voyages are locked but a short list (the way home, and
    /// Crystal Run, the one crew job picked to make good first), and the vessel a seat names is the one the pilot flies in the voyage.
    /// </summary>
    public class VoyageMilestoneOneTests
    {
        static VoyageJob Job(string templateId) => new() { TemplateId = templateId };

        [Test]
        public void Jobs_AreLockedByDefault_ButTheWayHomeAndSalvage()
        {
            var settings = ScriptableObject.CreateInstance<VoyageToyDefinitionSO>();
            try
            {
                Assert.IsTrue(settings.IsJobOpen(Job(VoyageRules.ReturnJobId)), "Sail home must stay open.");
                // Shombith, 2026-11-29: "Remove the Crystal Ark mission" - the Heist and the Leviathan sail in its place.
                Assert.IsFalse(settings.IsJobOpen(Job(VoyageToyDefinitionSO.CrystalRunJobId)), "The Crystal Run still sails.");
                Assert.IsTrue(settings.IsJobOpen(new VoyageJob { TemplateId = VoyageToyDefinitionSO.HeistJobId, VoyageId = "voyage.heist.undertow" }),
                    "A named Heist is locked.");
                Assert.IsFalse(settings.IsJobOpen(Job("job.hunt.sighting")), "A crew job sails while jobs are locked.");
                // Milestone 2: a built type's named voyage sails (Hold the Core), the news-brought job of its template does not.
                Assert.IsTrue(settings.IsJobOpen(new VoyageJob { TemplateId = "job.defence.aid", VoyageId = "voyage.hold.ironmouth" }),
                    "A named voyage is locked.");
                Assert.IsFalse(settings.IsJobOpen(Job("job.defence.aid")), "The news-brought hold sails while jobs are locked.");
                Assert.IsFalse(settings.IsJobOpen(null));
            }
            finally
            {
                Object.DestroyImmediate(settings);
            }
        }

        [Test]
        public void ShippedSettings_LockEveryJobBarTheOpenList()
        {
            var settings = VoyageToyDefinitionSO.Load();
            Assert.IsNotNull(settings, "No shipped voyage settings.");
            Assert.IsTrue(settings.IsJobOpen(Job(VoyageRules.ReturnJobId)), "The shipped settings lock Sail home.");
            Assert.IsFalse(settings.IsJobOpen(Job("job.not.on.the.list")), "The shipped settings do not lock jobs.");
        }

        [Test]
        public void TheArkEscort_IsLockedByDefaultAndInTheShippedSettings()
        {
            // Shombith, 2026-11-21: Beta Phase 1 sails the Crystal Run; the escort shows locked and cannot be opened.
            var settings = ScriptableObject.CreateInstance<VoyageToyDefinitionSO>();
            try
            {
                Assert.IsFalse(settings.IsEscortOpen, "The Ark escort sails by default.");
            }
            finally
            {
                Object.DestroyImmediate(settings);
            }
            Assert.IsFalse(VoyageToyDefinitionSO.EscortSails(), "The shipped settings let the Ark escort sail.");
        }

        [Test]
        public void ALockedJob_DoesNotSetSail()
        {
            Assert.IsFalse(VoyageLaunch.Begin(VoyageLaunchRequest.ForJob(Job("job.not.on.the.list"))));
            Assert.IsNull(VoyageLaunch.Pending, "A refused launch left a pending voyage behind.");
        }

        [Test]
        public void SeatHull_IsTheLocalSeatsVessel()
        {
            var squad = new SavedSquad("s", new SquadSlot(VesselClassType.Sparrow, Element.Charge),
                new SquadSlot(VesselClassType.Squirrel, Element.Mass), new SquadSlot(VesselClassType.Dolphin, Element.Space));
            Assert.AreEqual(VesselClassType.Sparrow, VoyageLaunch.SeatHull(squad), "The leader's own squad flies seat 1.");

            squad.OwnerId = "friend";
            squad.MySeat = 2;
            Assert.AreEqual(VesselClassType.Dolphin, VoyageLaunch.SeatHull(squad), "A joined squad flies the seat the player holds.");
            Assert.AreEqual(default(VesselClassType), VoyageLaunch.SeatHull(null));
        }
    }
}
