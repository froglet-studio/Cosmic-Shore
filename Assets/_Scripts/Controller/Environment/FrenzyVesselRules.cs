using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The vessel side of a Frenzy (Garrett, 2026-12-17): "cultivation outstrips destruction, so the role of destroyers is
    /// to prevent or deal with a frenzy". While a cell is in <see cref="CellPhase.Frenzy"/>, the vessels inside it stop
    /// laying trail, a steal destroys the prism instead of taking it, and friendly fire is back on, so a squad can bring
    /// the Frenzy down alongside the fauna (which already eat every colour in a Frenzy, LightFauna). The phase is the
    /// cell's replicated one, so every peer agrees. Each lookup is one pass over the active cells: call it on a contact
    /// or a few times a second, never every frame per prism.
    /// </summary>
    public static class FrenzyVesselRules
    {
        /// <summary>
        /// True when the cell containing <paramref name="at"/> is in a Frenzy. Every cell applies all three rules: only a
        /// party game breaks the rules of the HyperSea (Garrett, 2026-12-19), so no cell or mode opts out.
        /// </summary>
        public static bool InFrenzy(Vector3 at)
        {
            var cell = Cell.FindCellContaining(at);
            return cell && cell.IsInFrenzy;
        }

        /// <summary>No vessel lays trail at <paramref name="at"/>.</summary>
        public static bool HoldsTrail(Vector3 at) => InFrenzy(at);

        /// <summary>A pilot's weapon at <paramref name="at"/> hits their own domain's prisms.</summary>
        public static bool ForcesFriendlyFire(Vector3 at) => InFrenzy(at);

        /// <summary>
        /// A pilot's steal: in a Frenzy cell <paramref name="prism"/> is destroyed (by
        /// <paramref name="impact"/>, credited to the pilot) instead of changing hands. Returns true when it was destroyed.
        /// Every vessel steal goes through here; a creature's or a structure's ownership change does not.
        /// </summary>
        public static bool StealOrDestroy(Prism prism, string playerName, Domains domain, Vector3 impact, bool superSteal = false)
        {
            if (!prism) return false;
            if (InFrenzy(prism.transform.position))
            {
                prism.Damage(impact, domain, playerName);
                return true;
            }
            prism.Steal(playerName, domain, superSteal);
            return false;
        }
    }
}
