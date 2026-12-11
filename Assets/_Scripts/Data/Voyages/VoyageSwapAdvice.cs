using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>
    /// The one swap the crew recommends on Your Ark (Frogma Rev 151 D, built on Shombith's "Builld it", 2026-11-29;
    /// Docs/MENU_REDESIGN_B.md section 242): the vessel that, put in one seat, raises the squad's fit for the voyage's ask
    /// the most. A seat's pilot speaks it and a ghost card offers it beside the seats. Only a swap that raises the fit is
    /// offered; ties go to the earlier seat in <c>order</c> (the AI seats before your own) and then to the earlier
    /// candidate (the fleet's order), so the advice never flickers between equal swaps.
    /// </summary>
    public static class VoyageSwapAdvice
    {
        /// <summary>A recommended swap: <see cref="Seat"/> takes candidate <see cref="Candidate"/>, the squad's fit becomes
        /// <see cref="Fit"/> (up by <see cref="Gain"/>), and the new vessel fills the asked <see cref="Fills"/> at
        /// <see cref="Meets"/> (1 on its primary, 0.5 on a lesser archetype).</summary>
        public readonly struct Swap
        {
            public readonly int Seat, Candidate;
            public readonly float Fit, Gain, Meets;
            public readonly VesselArchetype Fills;

            public Swap(int seat, int candidate, float fit, float gain, VesselArchetype fills, float meets)
            {
                Seat = seat;
                Candidate = candidate;
                Fit = fit;
                Gain = gain;
                Fills = fills;
                Meets = meets;
            }
        }

        /// <summary>
        /// The best swap for <paramref name="ask"/>, or false when no allowed swap raises the fit.
        /// </summary>
        /// <param name="ask">The archetype seats the voyage asks for (three).</param>
        /// <param name="seats">Each squad seat's vessel archetypes, primary first (null or empty for none).</param>
        /// <param name="candidates">Each vessel that may be swapped in, by its archetypes, primary first.</param>
        /// <param name="allowed">Whether seat <c>s</c> may take candidate <c>c</c> (owned, not already flown, the seat
        /// yours to change, an AI seat only for a vessel the AI can fly).</param>
        /// <param name="order">The seats to try, in preference order (null: seat order).</param>
        public static bool Best(IReadOnlyList<VesselArchetype> ask, IReadOnlyList<IReadOnlyList<VesselArchetype>> seats,
            IReadOnlyList<IReadOnlyList<VesselArchetype>> candidates, System.Func<int, int, bool> allowed,
            IReadOnlyList<int> order, out Swap swap)
        {
            swap = default;
            if (ask == null || ask.Count == 0 || seats == null || seats.Count == 0 || candidates == null) return false;
            float now = VesselArchetypes.Fit(ask, seats);
            var trial = new List<IReadOnlyList<VesselArchetype>>(seats);
            bool found = false;
            float best = now;
            int count = order?.Count ?? seats.Count;
            for (int o = 0; o < count; o++)
            {
                int seat = order != null ? order[o] : o;
                if (seat < 0 || seat >= seats.Count) continue;
                for (int c = 0; c < candidates.Count; c++)
                {
                    if (allowed != null && !allowed(seat, c)) continue;
                    trial[seat] = candidates[c];
                    float fit = VesselArchetypes.Fit(ask, trial);
                    if (fit > best + 0.001f)
                    {
                        best = fit;
                        var filled = VoyageSeatFill.Assign(ask, trial);
                        int at = VoyageSeatFill.SeatOf(filled, seat);
                        swap = new Swap(seat, c, fit, fit - now, at >= 0 ? filled[at].Archetype : VesselArchetype.None,
                            at >= 0 ? filled[at].Meets : 0f);
                        found = true;
                    }
                }
                trial[seat] = seats[seat];
            }
            return found;
        }
    }
}
