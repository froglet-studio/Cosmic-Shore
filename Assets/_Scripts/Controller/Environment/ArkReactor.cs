using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark's reactor rules (<see cref="CosmicShore.ScriptableObjects.ArkReactorSO"/>): the omni crystal aboard powers
    /// the hull's regrowth at a FIXED RATE, one prism a beat, into the hull's worst wound (or the empty slot nearest the reactor). Pure functions, so
    /// the rules are testable without a scene.
    /// </summary>
    public static class ArkReactor
    {
        /// <summary>
        /// The fixed-rate clock: true when a beat is due at <paramref name="now"/>, advancing <paramref name="next"/> by one
        /// period. A clock more than a period behind (a stall, a hitch, a hull that had nothing to regrow) snaps forward
        /// instead of paying the missed beats back in a burst: the rate is fixed, never banked.
        /// </summary>
        public static bool Beat(ref float next, float now, float period)
        {
            if (now < next) return false;
            period = Mathf.Max(0.01f, period);
            next = now - next >= period ? now + period : next + period;
            return true;
        }

        /// <summary>
        /// The fleet rule for where an Ark heals (Garrett, 2026-11-16: "the ark should only regenerate inside a cell
        /// nucleus under control of the ark's domain"): true only when the Ark is inside a cell's nucleus control zone
        /// and its own domain holds that nucleus's claim. A cell without a nucleus, open space, an unclaimed nucleus or
        /// one another domain holds never heals it.
        /// </summary>
        public static bool MayRegrowIn(Domains arkDomain, bool hasNucleus, bool insideNucleus, bool claimed, Domains claimant) =>
            hasNucleus && insideNucleus && claimed && claimant == arkDomain;

        /// <summary>
        /// The Frenzy rule over every healing path (Garrett, 2026-12-01: "during a frenzy, NO ark can heal from the
        /// nucleus, even when the cell is under their domain's control"): an Ark in a cell that is in
        /// <see cref="CellPhase.Frenzy"/> never regrows, whatever a run's own reading (<paramref name="runOverride"/>,
        /// <c>Ark.RegrowOverride</c>) or the fleet rule (<paramref name="fleetRule"/>, <see cref="MayRegrowIn"/>) says.
        /// Outside a Frenzy the run's reading wins when it has one, else the fleet rule.
        /// </summary>
        public static bool MayHeal(CellPhase cellPhase, bool? runOverride, bool fleetRule) =>
            cellPhase != CellPhase.Frenzy && (runOverride ?? fleetRule);

        /// <summary>
        /// Where the next plate grows (Gbox fix01b, 2026-12-16: plates grew beside the reactor, off-frame, while a 40-plate
        /// bite stayed open, so regrowth never read on screen): into the WOUND, the densest cluster of empty slots within
        /// <paramref name="radius"/>, from its rim inward, so a hole visibly closes. Ties go to the slot nearer
        /// <paramref name="reactor"/>. A radius of 0 keeps the old order (<see cref="NearestEmpty"/>). -1 when nothing is
        /// empty. <paramref name="positions"/> and <paramref name="empty"/> are parallel, in one space. One beat reads
        /// holes x slots distances (tens of holes x a few hundred slots), once a beat.
        /// </summary>
        public static int WoundEmpty(IReadOnlyList<Vector3> positions, IReadOnlyList<bool> empty, Vector3 reactor, float radius)
        {
            if (radius <= 0f) return NearestEmpty(positions, empty, reactor);
            int n = Mathf.Min(positions.Count, empty.Count);
            float r2 = radius * radius;

            // The wound: the empty slot with the most empty slots around it (ties: nearer the reactor).
            int centre = -1, most = -1;
            float centreSqr = float.PositiveInfinity;
            for (int i = 0; i < n; i++)
            {
                if (!empty[i]) continue;
                int holes = 0;
                for (int j = 0; j < n; j++)
                    if (empty[j] && (positions[j] - positions[i]).sqrMagnitude <= r2) holes++;
                float d = (positions[i] - reactor).sqrMagnitude;
                if (holes > most || holes == most && d < centreSqr)
                {
                    most = holes;
                    centre = i;
                    centreSqr = d;
                }
            }
            if (centre < 0) return -1;

            // Its rim: the empty slot in the wound with the most plating around it, so the hole closes from the edge in.
            int best = -1, seated = -1;
            float bestSqr = float.PositiveInfinity;
            for (int i = 0; i < n; i++)
            {
                if (!empty[i] || (positions[i] - positions[centre]).sqrMagnitude > r2) continue;
                int plates = 0;
                for (int j = 0; j < n; j++)
                    if (!empty[j] && (positions[j] - positions[i]).sqrMagnitude <= r2) plates++;
                float d = (positions[i] - reactor).sqrMagnitude;
                if (plates > seated || plates == seated && d < bestSqr)
                {
                    seated = plates;
                    best = i;
                    bestSqr = d;
                }
            }
            return best;
        }

        /// <summary>
        /// The empty slot nearest <paramref name="reactor"/>, or -1 when none is empty (the regrowth's order before the
        /// wound rule, and its order still when <c>woundRadius</c> is 0).
        /// </summary>
        public static int NearestEmpty(IReadOnlyList<Vector3> positions, IReadOnlyList<bool> empty, Vector3 reactor)
        {
            int best = -1;
            float bestSqr = float.PositiveInfinity;
            int n = Mathf.Min(positions.Count, empty.Count);
            for (int i = 0; i < n; i++)
            {
                if (!empty[i]) continue;
                float d = (positions[i] - reactor).sqrMagnitude;
                if (d < bestSqr)
                {
                    bestSqr = d;
                    best = i;
                }
            }
            return best;
        }
    }
}
