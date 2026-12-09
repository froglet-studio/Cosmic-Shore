using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the crew stage on the seat card (ConfigureCrewStage; Docs/MENU_REDESIGN_B.md
    // Rev 170 B, "On the hull", picked by Shombith 2026-12-08). For a vessel with crew seats (SO_Vessel.CrewSeats: the
    // Orca's Helm, Sniper, Fast gun and Bomb) the picked pilot's hull is drawn with whoever sits at each seat; a press on a
    // free seat seats the local person there (Player.RequestCrewPick, decided by LobbyCrew on the server). The match
    // seats them as the hulls spawn (Player.ApplyLobbyCrew; LocalCrewStation for an own-hull gunner seat).
    public partial class ArcadeGameConfigureModal
    {
        // Parallel to _lineupSeats: the person on each seat (null for an AI) and the hull it flies.
        readonly List<Player> _lineupPilots = new();
        readonly List<SO_Vessel> _lineupHulls = new();

        readonly List<ConfigureCrewStage.SeatView> _crewViews = new();
        readonly List<LobbyCrew.Member> _crewMembers = new();
        int _crewSignature;

        /// <summary>Draw the crew stage for the picked lineup seat; false (stage hidden) for a hull without crew seats.</summary>
        bool ShowCrewStage(ConfigureCrewStage stage, int picked)
        {
            if (!stage || picked < 0 || picked >= _lineupHulls.Count || picked >= _lineupPilots.Count) return false;
            var hull = _lineupHulls[picked];
            if (!hull || !hull.HasCrewSeats) return false;

            var helm = _lineupPilots[picked];
            var local = LocalOwnedPlayerQuiet();
            bool editable = !_weeklyChallengeLocked && !_localPlayerReady && local && local.IsSpawned;
            ReadCrewMembers();
            int seats = Mathf.Min(hull.CrewSeats.Length, stage.Capacity);
            var dataService = PlayerDataService.Instance;

            _crewViews.Clear();
            for (int i = 0; i < seats; i++)
            {
                var card = hull.CrewSeats[i];
                var view = new ConfigureCrewStage.SeatView { Seat = card.Name, Element = card.ElementLabel, Anchor = card.Anchor, Ai = true };
                if (helm)
                {
                    int at = LobbyCrew.Occupant(helm.OwnerClientId, i, _crewMembers);
                    var who = at >= 0 ? HumanByClient(_crewMembers[at].Client) : null;
                    if (who)
                    {
                        view.Ai = false;
                        view.Occupant = who.Name;
                        view.Face = dataService != null ? dataService.GetAvatarSprite(who.NetAvatarId.Value) : null;
                        view.You = who == local;
                    }
                    else if (editable)
                    {
                        view.CanSit = CanSitHere(local, helm, i, seats);
                    }
                }
                _crewViews.Add(view);
            }

            stage.Show(hull.SquadImage ? hull.SquadImage : hull.IconActive, _lineupSeats[picked].Domain, _crewViews);
            return true;
        }

        /// <summary>A free seat the local person may take: their own helm back, a gunner seat of their own hull, or a
        /// gunner seat of a friend's hull (<see cref="LobbyCrew.CanSit"/>).</summary>
        bool CanSitHere(Player local, Player helm, int seat, int seats)
        {
            if (helm == local) return seat == 0 ? local.CrewPick.Aboard : LobbyCrew.CanSit(local.OwnerClientId, local.OwnerClientId, seat, seats, _crewMembers);
            return LobbyCrew.CanSit(local.OwnerClientId, helm.OwnerClientId, seat, seats, _crewMembers);
        }

        /// <summary>A seat on the crew stage was pressed: sit there.</summary>
        void HandleCrewSeatPressed(int seat)
        {
            int picked = PickedLineupSeat();
            if (picked < 0 || picked >= _lineupPilots.Count || picked >= _lineupHulls.Count) return;
            var helm = _lineupPilots[picked];
            var hull = _lineupHulls[picked];
            var local = LocalOwnedPlayerQuiet();
            if (!helm || !local || !hull || !hull.HasCrewSeats || _weeklyChallengeLocked || _localPlayerReady) return;
            int seats = hull.CrewSeats.Length;
            ReadCrewMembers();
            if (!CanSitHere(local, helm, seat, seats)) return;
            local.RequestCrewPick(helm.OwnerClientId, seat, seats);
        }

        /// <summary>Leaving the window takes the local person's own helm back.</summary>
        void ReleaseCrewPick()
        {
            var self = LocalOwnedPlayerQuiet();
            if (self && self.IsSpawned && self.CrewPick.Aboard) self.RequestCrewPick(self.OwnerClientId, 0, 0);
        }

        /// <summary>Redraw the lineup and the card when anyone's crew pick changes (a friend sitting down on another machine).</summary>
        void TickCrewPicks()
        {
            if (!_activePanel || gameData == null) return;
            int sig = 17;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value)
                    sig = sig * 31 + p.NetCrewPick.Value.GetHashCode() + (int)p.OwnerClientId;
            if (sig == _crewSignature) return;
            _crewSignature = sig;
            RefreshSeatLineup();
        }

        void ReadCrewMembers()
        {
            _crewMembers.Clear();
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value)
                    _crewMembers.Add(new LobbyCrew.Member(p.OwnerClientId, p.NetCrewPick.Value));
        }

        Player HumanByClient(ulong client)
        {
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return null;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value && p.OwnerClientId == client) return p;
            return null;
        }
    }
}
