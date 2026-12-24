using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the picked seat's card under the lineup (ConfigureSeatCard;
    // Docs/MENU_REDESIGN_B.md section 259, the Rev 164 boards). It is a view of the roster the lineup draws; a press
    // comes back here and goes through the same methods a domain pick and an AI placement always used.
    public partial class ArcadeGameConfigureModal
    {
        readonly int[] _teamCounts = new int[3];

        void WireSeatCard(ArcadeLaunchPanel panel)
        {
            if (!panel) return;
            if (panel.SeatCard) panel.SeatCard.OnDomainPicked += HandleSeatDomainPicked;
            if (panel.SeatCard && panel.SeatCard.Crew)
            {
                panel.SeatCard.Crew.OnSeatPressed += HandleCrewSeatPressed;
                panel.SeatCard.Crew.OnInvitePressed += HandleCrewInvitePressed;
            }
        }

        void UnwireSeatCard(ArcadeLaunchPanel panel)
        {
            if (!panel) return;
            if (panel.SeatCard) panel.SeatCard.OnDomainPicked -= HandleSeatDomainPicked;
            if (panel.SeatCard && panel.SeatCard.Crew)
            {
                panel.SeatCard.Crew.OnSeatPressed -= HandleCrewSeatPressed;
                panel.SeatCard.Crew.OnInvitePressed -= HandleCrewInvitePressed;
            }
        }

        /// <summary>The picked seat's place in <see cref="_lineupSeats"/>: the selected AI's, else your own; -1 when
        /// neither is seated yet.</summary>
        int PickedLineupSeat()
        {
            int own = -1;
            for (int i = 0; i < _lineupSeats.Count; i++)
            {
                var seat = _lineupSeats[i];
                if (seat.Kind == ConfigureSeatLineup.SeatKind.Ai)
                {
                    if (_vesselSeat != OwnVesselSeat && seat.AiOrdinal == _vesselSeat) return i;
                }
                else if (seat.IsLocal) own = i;
            }
            return own;
        }

        /// <summary>Draw the card from the roster the lineup was just handed.</summary>
        void RefreshSeatCard(ConfigureSeatLineup lineup)
        {
            if (!_activePanel) return;
            int teams = TeamsOnCard;

            var card = _activePanel.SeatCard;
            if (card)
            {
                System.Array.Clear(_teamCounts, 0, _teamCounts.Length);
                foreach (var seat in _lineupSeats)
                {
                    int t = System.Array.IndexOf(TeamOrder, seat.Domain);
                    if (t >= 0) _teamCounts[t]++;
                }

                int picked = PickedLineupSeat();
                var state = new ConfigureSeatCard.State
                {
                    Teams = teams, Counts = _teamCounts, SetByChallenge = _weeklyChallengeLocked,
                };
                if (picked >= 0)
                {
                    var seat = _lineupSeats[picked];
                    bool ai = seat.Kind == ConfigureSeatLineup.SeatKind.Ai;
                    state.SeatNumber = picked + 1;
                    state.Name = lineup.SeatName(seat);
                    state.Role = lineup.SeatStatus(seat);
                    state.Domain = seat.Domain;
                    state.CanChangeTeam = seat.CanChangeTeam;
                    state.ShowDifficulty = ai && !IsClientMode && _selectedGame != null && _activePanel.HasAIDifficultyRow;
                    state.ShowCrew = ShowCrewStage(card.Crew, picked);
                }
                card.Show(state);
                ShowAIDifficultyForEditedSeat();
            }
        }

        /// <summary>A team tile on the seat card: your own seat picks your domain; an AI's (host) moves the placement.</summary>
        void HandleSeatDomainPicked(Domains domain)
        {
            int picked = PickedLineupSeat();
            if (picked < 0) return;
            var seat = _lineupSeats[picked];
            if (!seat.CanChangeTeam || seat.Domain == domain) return;
            if (!CardSeatsTeam(domain)) return;

            if (seat.Kind == ConfigureSeatLineup.SeatKind.Human) HandleDomainSelected(domain);
            else MoveAiToDomain(seat.AiOrdinal, domain);
        }
    }
}
