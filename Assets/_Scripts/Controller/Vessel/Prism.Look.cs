using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The prism's PAINT, apart from whose it is (<see cref="PrismLook"/>): its domain's own, or the scenery paint of
    /// a mode's environment (set pieces, ruins, a cell's plants and creatures), which the worn
    /// <c>SceneryLookSO</c> draws in shades of the Blue domain with a tint of the owner's colour. Photons only: the
    /// domain still decides every rule. Held by <see cref="PrismTeamManager"/>, which resolves the materials.
    /// </summary>
    public partial class Prism
    {
        /// <summary>The paint this prism wears.</summary>
        public PrismLook Look => teamManager ? teamManager.Look : PrismLook.Domain;

        /// <summary>State the paint, with no transition (see <see cref="PrismTeamManager.SetLook"/>).</summary>
        public void SetLook(PrismLook look)
        {
            if (teamManager) teamManager.SetLook(look);
        }
    }
}
