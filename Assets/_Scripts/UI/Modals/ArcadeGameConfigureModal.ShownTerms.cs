using CosmicShore.Data;
using CosmicShore.Gameplay;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: what the panel SHOWS now, as launch terms (ArcadeLaunchTerms), for the
    // checks that hold the launch to it (ArcadeLaunchFidelityMatrixTests; the mode smoke runner's "shown" stage).
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>
        /// What the open panel shows the player now: the intensity its row lights, the seats its lineup was last
        /// handed (each pilot's domain and hull, each AI's level where the card names one) and the domain count.
        /// Read from what was DRAWN - the lit button and the lineup's own seats - never re-derived from the config,
        /// so a panel that was not redrawn after a change shows up as a difference from the launch.
        /// A hull is Random where the seat shows none decided; an AI's level is 0 where its pedestal names none.
        /// </summary>
        internal ArcadeLaunchTerms ShownTerms()
        {
            var terms = new ArcadeLaunchTerms
            {
                intensity = config != null ? config.Intensity : 0,
                domainCount = config != null ? config.DomainCount : 0,
            };

            foreach (var button in ActiveIntensityButtons)
                if (button && button.isActiveAndEnabled && button.IsActiveLevel && button.IsSelected)
                {
                    terms.intensity = button.Intensity;
                    break;
                }

            for (int i = 0; i < _lineupSeats.Count; i++)
            {
                var seat = _lineupSeats[i];
                var vessel = i < _lineupHulls.Count ? _lineupHulls[i] : null;
                var hull = vessel ? vessel.Class : VesselClassType.Random;
                if (seat.Kind == ConfigureSeatLineup.SeatKind.Ai)
                    terms.ai.Add(new ArcadeLaunchTerms.Ai
                    {
                        ordinal = seat.AiOrdinal, domain = seat.Domain, level = seat.Difficulty, hull = hull,
                    });
                else
                {
                    var pilot = i < _lineupPilots.Count ? _lineupPilots[i] : null;
                    terms.humans.Add(new ArcadeLaunchTerms.Human
                    {
                        clientId = pilot ? pilot.OwnerClientId : 0UL, domain = seat.Domain, hull = hull,
                    });
                }
            }

            terms.seatCount = _lineupSeats.Count;
            return terms;
        }
    }
}
