using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the pilots drawn as a lineup of pedestals (ConfigureSeatLineup,
    // Docs/MENU_REDESIGN_B.md section 74). The lineup is a view of the SAME roster the domain tiles' chips show;
    // what a pilot does on it comes back here and goes through the methods the tiles always used.
    public partial class ArcadeGameConfigureModal
    {
        // The seats the lineup was last handed, so its "seat N moved team" maps back to a pilot or a placement.
        readonly List<ConfigureSeatLineup.Seat> _lineupSeats = new();

        // The domain each AI seat was drawn under by RefreshAIPreviewChips, in ordinal order: a guest's AI seats
        // are not placed (the host holds the placements), so the chips' balanced draw is the only record of them.
        readonly List<Domains> _aiSeatDomains = new();

        void WireSeatLineup(ConfigureSeatLineup lineup)
        {
            if (!lineup) return;
            lineup.OnAddAiRequested += AddAiToLeastFilledTeam;
            lineup.OnKickRequested += HandleKickAIRequested;
            lineup.OnSeatPicked += HandleSeatPicked;
        }

        void UnwireSeatLineup(ConfigureSeatLineup lineup)
        {
            if (!lineup) return;
            lineup.OnAddAiRequested -= AddAiToLeastFilledTeam;
            lineup.OnKickRequested -= HandleKickAIRequested;
            lineup.OnSeatPicked -= HandleSeatPicked;
        }

        /// <summary>Hand the active panel's lineup the roster as it stands. Cheap; a no-op without a lineup.</summary>
        void RefreshSeatLineup()
        {
            var lineup = _activePanel ? _activePanel.SeatLineup : null;
            if (!lineup || config == null || gameData == null) return;

            _lineupSeats.Clear();
            _lineupPilots.Clear();
            _lineupHulls.Clear();
            ulong localId = NetworkManager.Singleton ? NetworkManager.Singleton.LocalClientId : 0UL;
            var dataService = PlayerDataService.Instance;
            bool editable = !DomainSetByChallenge && !_localPlayerReady;
            // Rev 25 (section 79): every pilot stands on the hull they fly, and where the card's hulls are picked a
            // press on a seat points the shared vessel strip at it - the seat rows' hull taps, drawn on the lineup.
            // Rev 164 (section 259): a press on a seat picks it for the card under the lineup - your own seat always,
            // an AI's for the host (its team, its difficulty where the card offers one) or an ally's hull on a guest.
            var humanDomains = HumanDomains();

            foreach (var ip in gameData.Players)
            {
                if (ip is not Player p || !p || p.NetIsAI.Value) continue;
                bool isLocal = p.OwnerClientId == localId;
                var hull = isLocal ? LocalSeatVessel() : CardVessel(PilotHull(p));
                _lineupPilots.Add(p);
                _lineupHulls.Add(HullOrOnly(hull));
                _lineupSeats.Add(new ConfigureSeatLineup.Seat
                {
                    Kind = ConfigureSeatLineup.SeatKind.Human,
                    Name = p.Name,
                    Avatar = dataService != null ? dataService.GetAvatarSprite(p.NetAvatarId.Value) : null,
                    Domain = p.NetDomain.Value,
                    IsLocal = isLocal,
                    IsHost = p.OwnerClientId == NetworkManager.ServerClientId,
                    AiOrdinal = -1,
                    CanChangeTeam = isLocal && editable,
                    Hull = HullIcon(hull),
                    CanPickVessel = isLocal,
                    EditingVessel = isLocal && _vesselSeat == OwnVesselSeat,
                });
            }

            // Each AI seat shows what the launch will write for it (ArcadeSeatTerms): its placement and the level it
            // flies, read from the config the launch reads, never a copy drawn earlier.
            for (int i = 0; i < _aiSeatDomains.Count; i++)
            {
                bool placed = ArcadeSeatTerms.IsPlaced(config.AIDomains, i);
                var domain = ArcadeSeatTerms.ShownAiDomain(config.AIDomains, i, _aiSeatDomains[i]);
                bool host = !IsClientMode && placed;
                var pick = AllyHullPickerAvailable ? config.AIVesselAt(i) : VesselClassType.Random;
                bool pickable = MaySelectAiSeat(i);
                var aiHull = CardVessel(AIHullSeating.SeatHull(OpponentHull, domain, humanDomains, pick));
                _lineupPilots.Add(null);
                _lineupHulls.Add(HullOrOnly(aiHull));
                _lineupSeats.Add(new ConfigureSeatLineup.Seat
                {
                    Kind = ConfigureSeatLineup.SeatKind.Ai,
                    Domain = domain,
                    AiOrdinal = i,
                    CanChangeTeam = host && editable,
                    CanKick = host && CanKickAi,
                    Hull = HullIcon(aiHull),
                    CanPickVessel = pickable,
                    EditingVessel = pickable && _vesselSeat == i,
                    Difficulty = ArcadeSeatTerms.ShownAiDifficulty(config, i, SeatDifficultyAvailable),
                });
            }

            int ceiling = MatchSeatCeiling;
            bool canAdd = !IsClientMode && editable && _lineupSeats.Count < ceiling;
            lineup.Show(_lineupSeats, ceiling, canAdd);
            RefreshSeatCard(lineup);
        }

        /// <summary>A seat was pressed: the shared vessel strip picks that seat's hull (your own, or an AI's).</summary>
        void HandleSeatPicked(int seatIndex)
        {
            if (seatIndex < 0 || seatIndex >= _lineupSeats.Count) return;
            var seat = _lineupSeats[seatIndex];
            if (!seat.CanPickVessel) return;
            SelectVesselSeat(seat.Kind == ConfigureSeatLineup.SeatKind.Ai ? seat.AiOrdinal : OwnVesselSeat);
        }

        /// <summary>The hull the local pilot has on the strip now (picked, claimed or not).</summary>
        SO_Vessel LocalSeatVessel() =>
            _availableShipIndex >= 0 && _availableShipIndex < _availableShips.Count ? _availableShips[_availableShipIndex] : null;

        /// <summary>Another pilot's hull as this machine knows it: their arena claim, else the hull they last flew.</summary>
        static VesselClassType PilotHull(Player p) =>
            AIHullSeating.IsConcrete(p.ArenaHullClaim) ? p.ArenaHullClaim : p.NetDefaultVesselType.Value;

        /// <summary>A seat's hull icon; a card with one hull shows that hull on every seat whose own is not decided.</summary>
        Sprite HullIcon(SO_Vessel vessel)
        {
            vessel = HullOrOnly(vessel);
            return vessel ? vessel.IconActive : null;
        }

        /// <summary>A seat's hull; a card with one hull gives that hull to every seat whose own is not decided.</summary>
        SO_Vessel HullOrOnly(SO_Vessel vessel) => !vessel && _availableShips.Count == 1 ? _availableShips[0] : vessel;

        /// <summary>
        /// The teams a pilot may step through on this card: the Jade → Ruby → Gold prefix the card allows
        /// (<see cref="SO_ArcadeGame.MaxDomainsAllowed"/>). Not the player-count bound - a solo pilot may still
        /// pick their colour, as the domain tiles always let them.
        /// </summary>
        int TeamsOnCard => _selectedGame
            ? Mathf.Clamp(_selectedGame.MaxDomainsAllowed, MinDomainsForGame, MaxSupportedDomains)
            : MaxSupportedDomains;

        static readonly Domains[] TeamOrder = { Domains.Jade, Domains.Ruby, Domains.Gold };

        /// <summary>
        /// Whether the open card seats pilots on <paramref name="domain"/>: one of its first
        /// <see cref="TeamsOnCard"/> teams. The match's spawn re-seats a human it finds anywhere else
        /// (<c>ServerPlayerVesselInitializerWithAI.SeatHumansForMatch</c>: a pick widens the match only up to the
        /// mode's own limit) and the scoring counts only those teams, so the panel offers no other.
        /// </summary>
        bool CardSeatsTeam(Domains domain)
        {
            int team = System.Array.IndexOf(TeamOrder, domain);
            return team >= 0 && team < TeamsOnCard;
        }

        /// <summary>
        /// Host only. Move a placed AI to <paramref name="domain"/> - the placement list is the roster, so the
        /// seat simply changes team where it stands; nothing else re-balances. A moved seat is placed by hand from
        /// then on (<see cref="ArcadeGameConfigSO.AIPlacedByHand"/>).
        /// </summary>
        void MoveAiToDomain(int ordinal, Domains domain)
        {
            if (IsClientMode || config == null || _selectedGame == null || _weeklyChallengeLocked) return;
            if (ordinal < 0 || ordinal >= config.AIDomains.Count) return;
            if (!CardSeatsTeam(domain)) return;

            config.SyncAIVesselSlots();
            config.AIDomains[ordinal] = domain;
            config.AIPlacedByHand[ordinal] = true;   // the host chose this seat's team: it no longer follows the humans
            // As Add AI does: a placement declares the domain in the match.
            config.DomainCount = Mathf.Max(config.DomainCount, DomainPrefixCount(config.AIDomains));
            KeepSeatsWhereTheHostSeesThem();
            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            BroadcastRosterToClients();
        }

        /// <summary>
        /// Add AI from the lineup: the AI joins the team with the fewest pilots (Shombith, 2026-10-26). A tie goes
        /// to a team other than your own, then to the first in Jade, Ruby, Gold order. The panel chose that team, not
        /// the host, so the seat is a default seat: a pilot who then changes colour does not land on it (Yash,
        /// 2026-12-30, Slingshot: he flew Gold beside the AI that Add AI had put on Gold).
        /// </summary>
        void AddAiToLeastFilledTeam()
        {
            if (IsClientMode || config == null || _selectedGame == null) return;

            int count = Mathf.Max(1, TeamsOnCard);
            var tally = new int[count];
            foreach (var seat in _lineupSeats)
            {
                int i = System.Array.IndexOf(TeamOrder, seat.Domain);
                if (i >= 0 && i < count) tally[i]++;
            }

            var local = LocalOwnedPlayerQuiet();
            var mine = local ? local.NetDomain.Value : Domains.Blue;
            int best = 0;
            for (int i = 1; i < count; i++)
            {
                bool fewer = tally[i] < tally[best];
                bool tieAwayFromMine = tally[i] == tally[best] && TeamOrder[best] == mine && TeamOrder[i] != mine;
                if (fewer || tieAwayFromMine) best = i;
            }
            AddAiToDomain(TeamOrder[best], teamChosen: false);
        }

        /// <summary>The domain each human in the lobby stands on, one entry a human.</summary>
        List<Domains> EachHumansDomain()
        {
            var domains = new List<Domains>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) domains.Add(p.NetDomain.Value);
            return domains;
        }

        /// <summary>The host changed the roster: no other AI seat hops teams because of it
        /// (<see cref="ArcadeSeatTerms.KeepSeatsWhereTheHostSeesThem"/>).</summary>
        void KeepSeatsWhereTheHostSeesThem()
        {
            if (gameData == null) return;
            config.SyncAIVesselSlots();
            ArcadeSeatTerms.KeepSeatsWhereTheHostSeesThem(config.AIDomains, config.AIPlacedByHand, EachHumansDomain(),
                                                          config.DomainCount);
        }
    }
}
