using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Shombith, 2026-12-08: "archive all the other voyages except the ark racing and stop showing them in the UI". An
    /// archived type is kept whole but shown nowhere and refused at launch (VoyageToyDefinitionSO.archivedVoyageTypes).
    /// </summary>
    public class VoyageArchiveTests
    {
        [Test]
        public void ShippedSettings_ArchiveEveryVoyageTypeButTheArkRace()
        {
            var settings = VoyageToyDefinitionSO.Load();
            Assert.IsNotNull(settings, "No shipped voyage settings.");
            var types = settings.Content ? settings.Content.Content?.VoyageTypes : null;
            Assert.IsNotNull(types, "No voyage types in the shipped content.");
            foreach (var info in types)
            {
                if (info == null) continue;
                bool race = info.Type == VoyageToyDefinitionSO.RaceJobId;
                Assert.AreEqual(!race, settings.IsArchived(info.Type),
                    race ? "The Ark Race is archived." : $"{info.Type} still shows.");
            }
        }

        [Test]
        public void TheWayHome_AndNothing_AreNeverArchived()
        {
            var settings = ScriptableObject.CreateInstance<VoyageToyDefinitionSO>();
            try
            {
                Assert.IsFalse(settings.IsArchived(VoyageRules.ReturnJobId), "Sail home is archived.");
                Assert.IsFalse(settings.IsArchived(null));
                Assert.IsFalse(settings.IsArchived(string.Empty));
                Assert.IsFalse(settings.IsArchived(VoyageToyDefinitionSO.RaceJobId), "The Ark Race is archived by default.");
                Assert.IsTrue(settings.IsArchived(NamedVoyage.EscortType), "The escort shows by default.");
                Assert.IsTrue(settings.IsArchived(VoyageToyDefinitionSO.CrystalRunJobId), "The Crystal Run shows by default.");
            }
            finally
            {
                Object.DestroyImmediate(settings);
            }
        }

        [Test]
        public void AnArchivedVoyage_DoesNotSail_TheArkRaceDoes()
        {
            Assert.IsFalse(VoyageToyDefinitionSO.JobSails(new VoyageJob
                { TemplateId = VoyageToyDefinitionSO.HeistJobId, VoyageId = "voyage.heist.undertow" }), "An archived Heist sails.");
            Assert.IsFalse(VoyageToyDefinitionSO.JobSails(new VoyageJob
                { TemplateId = VoyageToyDefinitionSO.SalvageJobId }), "An archived Salvage sails.");
            Assert.IsTrue(VoyageToyDefinitionSO.JobSails(new VoyageJob
                { TemplateId = VoyageToyDefinitionSO.RaceJobId, VoyageId = VoyageToyDefinitionSO.TollmoorCrossingId }),
                "The Ark Race no longer sails.");
            Assert.IsTrue(VoyageToyDefinitionSO.JobSails(new VoyageJob { TemplateId = VoyageRules.ReturnJobId }), "Sail home is refused.");
        }
    }
}
