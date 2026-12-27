using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE RAZE (play test, 2026-12-24): the squad's destroyer tears the rivals out of a hostile world's core. Garrett's
    /// squad is a guardian on the Ark, a cultivator growing mass and a destroyer breaking the enemy's; in three escorts the
    /// Dolphin seat only hunted creatures with crystal cones, and the escort worlds gave it no crystal to fire (picked up 0
    /// in every run, 10,000+ choices with none usable). Now that a rival crew holds each hostile core
    /// (<see cref="OpenHolders"/>), the destroyer has a job of its own: while the Ark is calm enough
    /// (<c>ai.raze.whenThreatsBelow</c>) and the rivals still hold real mass in the core (<c>ai.raze.minRivalVolume</c>),
    /// the Dolphin seat flies through the rival prisms nearest it in the nucleus, which breaks them by the same impact
    /// rules every vessel flies by, and comes back to the Ark the moment the threats rise or the world turns. The errand
    /// rides <see cref="ArkEscortPilot.Errand"/> beside the claim errand, so the hull's role keeps pressing its abilities.
    /// </summary>
    public sealed partial class ArkEscortRun
    {
        const float RazeRechooseSeconds = 0.5f;

        readonly List<Prism> _razeHits = new();
        readonly Dictionary<ArkEscortPilot, (Prism prism, float until)> _razeTargets = new();

        /// <summary>True while <paramref name="pilot"/> is the squad's destroyer and the current world's core holds rival mass.</summary>
        bool IsRazing(ArkEscortPilot pilot)
        {
            if (!pilot || pilot.Role is not DolphinRole || !EscortGeneRegistry.RazeOn.On || _report == null) return false;
            var cell = CurrentCell;
            if (!cell || !cell.HasNucleusControlZone) return false;
            if (_leg < 0 || _leg >= _report.LegReports.Count || _leg >= _cellOfLeg.Length || _cellOfLeg[_leg] != cell)
                return false;
            var r = _report.LegReports[_leg];
            if (!r.Hostile || r.Pacified) return false;
            var ctx = _context_;
            if (ctx != null && ctx.Threats.Count >= EscortGeneRegistry.RazeWhenThreatsBelow.Int) return false;
            return RivalVolume(cell, SquadDomain) >= EscortGeneRegistry.RazeMinRivalVolume;
        }

        /// <summary>The nearest rival prism inside the nucleus, re-chosen twice a second; the nucleus centre when none is found.</summary>
        Vector3 RazeGoal(ArkEscortPilot pilot)
        {
            var cell = CurrentCell;
            Vector3 here = pilot ? pilot.transform.position : Vector3.zero;
            if (!cell) return here;
            if (_razeTargets.TryGetValue(pilot, out var t) && t.prism && !t.prism.destroyed && Time.time < t.until)
                return t.prism.transform.position;
            var prism = NearestRivalPrism(cell, here, SquadDomain);
            _razeTargets[pilot] = (prism, Time.time + RazeRechooseSeconds);
            return prism ? prism.transform.position : cell.transform.position;
        }

        Prism NearestRivalPrism(Cell cell, Vector3 from, Domains squad)
        {
            var index = PrismSpatialIndex.Instance;
            if (index == null) return null;
            Vector3 centre = cell.transform.position;
            float radius = Mathf.Max(50f, cell.NucleusWorldRadius);
            index.QuerySphere(centre, radius, _razeHits);
            Prism best = null;
            float bd = float.PositiveInfinity;
            foreach (var q in _razeHits)
            {
                if (!q || q.destroyed || q is HealthPrism || q.Domain == squad || q.Domain == Domains.Blue) continue;
                float d = (q.transform.position - from).sqrMagnitude;
                if (d < bd) { bd = d; best = q; }
            }
            _razeHits.Clear();
            return best;
        }

        /// <summary>The control volume in <paramref name="cell"/>'s core held by anyone but the squad and the neutral domain.</summary>
        static float RivalVolume(Cell cell, Domains squad)
        {
            float v = 0f;
            foreach (Domains d in System.Enum.GetValues(typeof(Domains)))
                if (d != squad && d != Domains.Blue) v += cell.GetControlVolume(d);
            return v;
        }
    }
}
