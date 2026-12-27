using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE CLAIM (taking the cell, the voyage's fourth beat). A world turns to the squad only when the squad lays a real
    /// claim in its nucleus (<see cref="TryPacify"/>: share, volume and seconds in the nucleus), and until 2026-12-15 only
    /// the Squirrel's cultivator role ever did that work: a squad of Sparrow, Rhino and Manta escorted seven hostile worlds
    /// in the E020 shoot and turned none, even with the line lowered to a fifth. So a squad with no cultivator sends ONE
    /// seat (the last) to weave mass through the nucleus whenever the Ark is in a hostile world that is calm enough
    /// (<c>ai.claim.whenThreatsBelow</c>), and calls it back to its role the moment the threats rise or the world turns.
    /// The errand rides <see cref="ArkEscortPilot.Errand"/>, so the hull's role keeps pressing its abilities and a voyage
    /// that sets its own duties (<c>VoyageRun</c>) replaces it.
    /// </summary>
    public sealed partial class ArkEscortRun
    {
        /// <summary>Give <paramref name="pilot"/> the claim errand, unless a voyage already set errands on it.</summary>
        void OfferClaim(ArkEscortPilot pilot)
        {
            if (!pilot || pilot.Errand != null) return;
            pilot.Errand = ClaimErrand;
            pilot.GoalOf = ClaimGoal;
        }

        // The destroyer's raze (ArkEscortRun.Raze.cs) rides the same errand: either duty sends the seat to the core.
        ArkEscortErrand ClaimErrand(ArkEscortPilot pilot) =>
            IsClaiming(pilot) || IsRazing(pilot) ? ArkEscortErrand.Goal : ArkEscortErrand.None;

        /// <summary>True while <paramref name="pilot"/> is the squad's claim seat and the current world wants claiming.</summary>
        bool IsClaiming(ArkEscortPilot pilot)
        {
            if (!pilot || !EscortGeneRegistry.ClaimWithoutCultivator.On || _report == null) return false;
            if (!_escort || _escort.PacifyShare <= 0f) return false;
            if (pilot.Seat != ClaimSeat()) return false;
            var cell = CurrentCell;
            if (!cell || !cell.HasNucleusControlZone) return false;
            if (_leg < 0 || _leg >= _report.LegReports.Count || _leg >= _cellOfLeg.Length || _cellOfLeg[_leg] != cell)
                return false;
            var r = _report.LegReports[_leg];
            if (!r.Hostile || r.Pacified) return false;
            var ctx = _context_;
            return ctx == null || ctx.Threats.Count < EscortGeneRegistry.ClaimWhenThreatsBelow.Int;
        }

        /// <summary>The seat that claims: the last armed seat, or none (-1) when a cultivator (the Squirrel) flies with the
        /// squad and does this work itself.</summary>
        int ClaimSeat()
        {
            int seat = -1;
            for (int i = 0; i < _pilots.Count; i++)
            {
                var p = _pilots[i];
                if (!p || p.Role == null) continue;
                if (p.Role is SquirrelRole) return -1;
                if (p.Seat > seat) seat = p.Seat;
            }
            return seat;
        }

        /// <summary>A lap of the nucleus inside its control zone, tilted so the mass laid fills it as a shell, not a ring.</summary>
        Vector3 ClaimGoal(ArkEscortPilot pilot)
        {
            if (IsRazing(pilot)) return RazeGoal(pilot);
            var cell = CurrentCell;
            Vector3 here = pilot ? pilot.transform.position : Vector3.zero;
            if (!cell) return here;
            Vector3 centre = cell.transform.position;
            if (!cell.IsInsideNucleus(here)) return centre;
            float radius = cell.NucleusWorldRadius * EscortGeneRegistry.DutyFillRadius;
            float period = Mathf.Max(1f, EscortGeneRegistry.ClaimWeavePeriod);
            float a = Mathf.Repeat(Time.time / period, 1f) * 360f;
            float tilt = Mathf.Sin(Time.time / (period * 2.7f) * Mathf.PI * 2f) * 50f;   // the lap's plane rocks: a shell
            var lap = Quaternion.AngleAxis(tilt, Vector3.right) * Quaternion.AngleAxis(a, Vector3.up);
            return centre + lap * (Vector3.forward * radius);
        }

        /// <summary>The leash a claiming seat needs: to the far side of the nucleus.</summary>
        float ClaimLeash(float leash)
        {
            var cell = CurrentCell;
            var ark = Ark;
            if (!cell || !ark) return leash;
            float toNucleus = (cell.transform.position - ark.Position).magnitude + cell.NucleusWorldRadius
                              + EscortGeneRegistry.SquirrelNucleusLeashExtra;
            return Mathf.Max(leash, toNucleus);
        }
    }
}
