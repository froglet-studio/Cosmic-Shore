using System;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What a Frenzy changes about the vessels inside it. Each cell picks its own (<c>Cell.frenzyVesselRules</c>).</summary>
    [Flags]
    public enum FrenzyVesselRule
    {
        None = 0,
        /// <summary>No vessel lays trail inside the cell.</summary>
        StopTrails = 1,
        /// <summary>A pilot's steal destroys the prism instead of taking it.</summary>
        StealsDestroy = 2,
        /// <summary>A pilot's weapons hit their own domain's prisms, whatever the weapon or an upgrade would spare.</summary>
        FriendlyFire = 4,
        All = StopTrails | StealsDestroy | FriendlyFire,
    }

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
        /// <summary>True when the cell containing <paramref name="at"/> is in a Frenzy and applies <paramref name="rule"/>.</summary>
        public static bool Applies(FrenzyVesselRule rule, Vector3 at)
        {
            var cell = Cell.FindCellContaining(at);
            return cell && cell.AppliesFrenzyRule(rule);
        }

        /// <summary>No vessel lays trail at <paramref name="at"/>.</summary>
        public static bool HoldsTrail(Vector3 at) => Applies(FrenzyVesselRule.StopTrails, at);

        /// <summary>A pilot's weapon at <paramref name="at"/> hits their own domain's prisms.</summary>
        public static bool ForcesFriendlyFire(Vector3 at) => Applies(FrenzyVesselRule.FriendlyFire, at);

        /// <summary>
        /// A pilot's steal: in a Frenzy cell that turns steals into destruction, <paramref name="prism"/> is destroyed (by
        /// <paramref name="impact"/>, credited to the pilot) instead of changing hands. Returns true when it was destroyed.
        /// Every vessel steal goes through here; a creature's or a structure's ownership change does not.
        /// </summary>
        public static bool StealOrDestroy(Prism prism, string playerName, Domains domain, Vector3 impact, bool superSteal = false)
        {
            if (!prism) return false;
            if (Applies(FrenzyVesselRule.StealsDestroy, prism.transform.position))
            {
                prism.Damage(impact, domain, playerName);
                return true;
            }
            prism.Steal(playerName, domain, superSteal);
            return false;
        }
    }
}
