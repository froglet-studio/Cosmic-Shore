using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the picked seat's card under the lineup and the team set-ups above it
    // (ConfigureSeatCard, ConfigureTeamPresets; Docs/MENU_REDESIGN_B.md section 259, the Rev 164 boards). Both are
    // views of the roster the lineup draws; a press comes back here and goes through the same methods a domain
    // pick and an AI placement always used.
    public partial class ArcadeGameConfigureModal
    {
        readonly int[] _teamCounts = new int[3];
        readonly List<List<Domains>> _presetTeams = new();
        readonly List<Domains> _presetDeal = new();
        readonly List<int> _presetTeamIndices = new();
        readonly List<int> _humansPerTeam = new();

        void WireSeatCard(ArcadeLaunchPanel panel)
        {
            if (!panel) return;
            if (panel.SeatCard) panel.SeatCard.OnDomainPicked += HandleSeatDomainPicked;
            if (panel.TeamPresets) panel.TeamPresets.OnPreset += HandleTeamPreset;
        }

        void UnwireSeatCard(ArcadeLaunchPanel panel)
        {
            if (!panel) return;
            if (panel.SeatCard) panel.SeatCard.OnDomainPicked -= HandleSeatDomainPicked;
            if (panel.TeamPresets) panel.TeamPresets.OnPreset -= HandleTeamPreset;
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

        /// <summary>Draw the card and the set-ups from the roster the lineup was just handed.</summary>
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
                var state = new ConfigureSeatCard.State { Teams = teams, Counts = _teamCounts };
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
                }
                card.Show(state);
                ShowAIDifficultyForEditedSeat();
            }

            var presets = _activePanel.TeamPresets;
            if (presets)
            {
                int lit = -1;
                for (int k = 0; k < TeamPresetDeal.Count; k++)
                {
                    while (_presetTeams.Count <= k) _presetTeams.Add(new List<Domains>());
                    DealAis((TeamPreset)k, _presetDeal);
                    if (lit < 0 && _presetDeal.Count > 0 && SameDeal(_presetDeal)) lit = k;

                    var drawn = _presetTeams[k];
                    drawn.Clear();
                    for (int t = 0; t < TeamOrder.Length; t++)
                    {
                        foreach (var seat in _lineupSeats)
                            if (seat.Kind == ConfigureSeatLineup.SeatKind.Human && seat.Domain == TeamOrder[t]) drawn.Add(TeamOrder[t]);
                        foreach (var domain in _presetDeal)
                            if (domain == TeamOrder[t]) drawn.Add(domain);
                    }
                }
                bool pressable = !IsClientMode && !_weeklyChallengeLocked && !_localPlayerReady && teams > 1 &&
                                 _aiSeatDomains.Count > 0;
                presets.Show(_presetTeams, lit, pressable);
            }
        }

        /// <summary>The team each AI seat takes under <paramref name="preset"/>, in ordinal order
        /// (<see cref="TeamPresetDeal"/> is the rule).</summary>
        void DealAis(TeamPreset preset, List<Domains> deal)
        {
            int teams = Mathf.Clamp(TeamsOnCard, 1, TeamOrder.Length);
            _humansPerTeam.Clear();
            for (int t = 0; t < teams; t++) _humansPerTeam.Add(0);
            int mine = 0;
            foreach (var seat in _lineupSeats)
            {
                if (seat.Kind != ConfigureSeatLineup.SeatKind.Human) continue;
                int t = System.Array.IndexOf(TeamOrder, seat.Domain);
                if (t < 0 || t >= teams) continue;
                _humansPerTeam[t]++;
                if (seat.IsLocal) mine = t;
            }

            TeamPresetDeal.Deal(preset, _humansPerTeam, mine, _aiSeatDomains.Count, _presetTeamIndices);
            deal.Clear();
            foreach (int t in _presetTeamIndices) deal.Add(TeamOrder[t]);
        }

        bool SameDeal(List<Domains> deal)
        {
            if (deal.Count != _aiSeatDomains.Count) return false;
            for (int i = 0; i < deal.Count; i++)
                if (deal[i] != _aiSeatDomains[i]) return false;
            return true;
        }

        /// <summary>A team tile on the seat card: your own seat picks your domain; an AI's (host) moves the placement.</summary>
        void HandleSeatDomainPicked(Domains domain)
        {
            int picked = PickedLineupSeat();
            if (picked < 0) return;
            var seat = _lineupSeats[picked];
            if (!seat.CanChangeTeam || seat.Domain == domain) return;
            if (System.Array.IndexOf(TeamOrder, domain) >= TeamsOnCard) return;

            if (seat.Kind == ConfigureSeatLineup.SeatKind.Human) HandleDomainSelected(domain);
            else MoveAiToDomain(seat.AiOrdinal, domain);
        }

        /// <summary>Host only. A team set-up was pressed: every placed AI takes the team it deals.</summary>
        void HandleTeamPreset(int index)
        {
            if (index < 0 || index >= TeamPresetDeal.Count) return;
            if (IsClientMode || config == null || _selectedGame == null || _weeklyChallengeLocked || _localPlayerReady) return;

            DealAis((TeamPreset)index, _presetDeal);
            bool changed = false;
            for (int i = 0; i < config.AIDomains.Count && i < _presetDeal.Count; i++)
            {
                if (config.AIDomains[i] == Domains.Blue || config.AIDomains[i] == _presetDeal[i]) continue;
                config.AIDomains[i] = _presetDeal[i];
                changed = true;
            }
            if (!changed) return;

            if (audioSystem) audioSystem.PlayMenuAudio(MenuAudioCategory.OptionClick);
            config.DomainCount = Mathf.Max(config.DomainCount, DomainPrefixCount(config.AIDomains));
            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            BroadcastRosterToClients();
        }
    }
}
