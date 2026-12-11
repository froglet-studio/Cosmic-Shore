using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>What a decided job writes beyond its board: the chronicle of the pilot who brought it and the relic it
    /// brings aboard. Every way a job is decided (arriving, a Bounty, a Heist, the Lamplighter...) calls both.</summary>
    public sealed partial class VoyageRun
    {
        /// <summary>The pilot who brought the job carries it in their chronicle (Docs/Pilots/INVENTORY.md §3.1).</summary>
        static void Chronicle(VoyageRules.Resolution r)
        {
            if (r == null || string.IsNullOrEmpty(r.ChronicleLine) || string.IsNullOrEmpty(r.PilotId)) return;
            if (!PilotLoadoutStore.TryGetPilot(r.PilotId, out var person) || person == null) return;
            person.AddChronicle(r.ChronicleLine);
            AccountInventoryStore.Save();
        }

        /// <summary>A relic that came aboard rides in the Ark's hold like any find (DEPTH.md §5): at stake until home.</summary>
        void Relic(VoyageRules.Resolution r)
        {
            if (r == null || string.IsNullOrEmpty(r.RelicId)) return;
            var hold = _sea && _sea.Ark ? _sea.Ark.Hold : null;
            if (hold) hold.Stow(r.RelicId);
            Banner(TemplateText.Fill(Lines.Relic, "relic", r.RelicName));
        }
    }
}
