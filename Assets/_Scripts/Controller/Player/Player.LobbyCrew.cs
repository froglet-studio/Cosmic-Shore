using System.Collections.Generic;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // The lobby crew (Docs/MENU_REDESIGN_B.md Rev 170 B, Docs/UI/specs/crew-seats.md): the seat a person picked on the
    // configure window's crew stage, held on the person, checked by LobbyCrew and applied once a match spawns the hulls.
    public partial class Player
    {
        /// <summary>
        /// The seat this person picked in the lobby (the configure window's crew stage): a gunner seat on a friend's
        /// hull, or on their own; the default is their own helm. Server-written through <see cref="RequestCrewPick"/>
        /// (<see cref="LobbyCrew.CanSit"/>), read by every lobby to draw who sits where. Lobby state that lasts the
        /// match: the server seats a rider on their friend's hull once both hulls are spawned (<see cref="ApplyLobbyCrew"/>),
        /// and an own-hull gunner seat is taken on the person's own machine (<see cref="LocalCrewStation"/>). Cleared when the
        /// person leaves the configure window or the hull leaves the lobby.
        /// </summary>
        public NetworkVariable<CrewPick> NetCrewPick =
            new(default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>The seat picked in the lobby, or the default (own helm) when not spawned.</summary>
        public CrewPick CrewPick => IsSpawned ? NetCrewPick.Value : default;

        // server: the lobby crew pick has been applied to this scene's hulls (reset per scene)
        bool _crewApplied;
        float _crewTryUntil;
        float _nextCrewCheckTime;

        // ── Lobby crew (LobbyCrew): the seat picked in the configure window ─────────────────────────────

        /// <summary>
        /// Ask to sit at <paramref name="seat"/> of the hull <paramref name="helm"/>'s person flies (their client id; this
        /// person's own for a gunner seat of their own hull). Seat 0 of the own hull, or a seat on a hull of fewer than two
        /// seats, takes the own helm back. <paramref name="seatCount"/> is the card's hull's seats, as the window knows
        /// them. Owner only; the server decides (<see cref="LobbyCrew.CanSit"/>).
        /// </summary>
        public void RequestCrewPick(ulong helm, int seat, int seatCount)
        {
            if (!IsSpawned) return;
            if (IsServer) { ServerSetCrewPick(helm, seat, seatCount); return; }
            if (IsOwner) RequestCrewPick_ServerRpc(helm, seat, seatCount);
        }

        [ServerRpc] // RequireOwnership = true: a person only ever seats THEMSELVES
        void RequestCrewPick_ServerRpc(ulong helm, int seat, int seatCount) => ServerSetCrewPick(helm, seat, seatCount);

        void ServerSetCrewPick(ulong helm, int seat, int seatCount)
        {
            if (!IsServer || NetIsAI.Value) return;
            if (helm == OwnerClientId && seat <= 0) { NetCrewPick.Value = default; return; }
            if (!CrewStations.MenuLive && gameData != null && gameData.IsTurnRunning) return;   // the lobby's, not a match's

            var members = LobbyCrewMembers();
            if (!LobbyCrew.CanSit(OwnerClientId, helm, seat, seatCount, members))
            {
                CSDebug.LogWarning($"[Player] Crew seat refused for {NetName.Value}: seat {seat} of client {helm}'s hull is not free.");
                return;
            }
            NetCrewPick.Value = new CrewPick(helm, seat);
            // a crew is one team: the rider flies under their helm's colour
            if (helm != OwnerClientId && FindHuman(helm) is { } h && NetDomain.Value != h.NetDomain.Value)
                NetDomain.Value = h.NetDomain.Value;
        }

        /// <summary>Every person's pick, for <see cref="LobbyCrew"/>.</summary>
        List<LobbyCrew.Member> LobbyCrewMembers()
        {
            var list = new List<LobbyCrew.Member>();
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return list;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value)
                    list.Add(new LobbyCrew.Member(p.OwnerClientId, p.NetCrewPick.Value));
            return list;
        }

        Player FindHuman(ulong client)
        {
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return null;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value && p.OwnerClientId == client) return p;
            return null;
        }

        // Server: a pick on the hull of someone who left, or who now rides elsewhere, is the own helm again; a rider keeps
        // their helm's colour; in a match, a rider is seated on the friend's hull once both hulls are spawned.
        void KeepCrewPick()
        {
            var pick = NetCrewPick.Value;
            if (!pick.Aboard || Time.unscaledTime < _nextCrewCheckTime) return;
            _nextCrewCheckTime = Time.unscaledTime + 0.25f;
            if (!pick.RidesWith(OwnerClientId)) return;

            var helm = FindHuman(pick.Helm);
            if (!helm || helm.NetCrewPick.Value.RidesWith(helm.OwnerClientId))
            {
                NetCrewPick.Value = default;
                return;
            }
            if (CrewStations.MenuLive)
            {
                if (NetDomain.Value != helm.NetDomain.Value) NetDomain.Value = helm.NetDomain.Value;
                return;
            }
            ApplyLobbyCrew(helm, pick.Seat);
        }

        /// <summary>
        /// SERVER, in a match: sit this person at <paramref name="seat"/> of <paramref name="helm"/>'s hull, once, as the
        /// swap gesture's ride would (<see cref="CrewStations.Classify"/>: same domain, a crew that takes riders, the seat
        /// free). Their own hull is parked on its AI on their machine, exactly as a ride in freestyle parks it.
        /// </summary>
        void ApplyLobbyCrew(Player helm, int seat)
        {
            if (_crewApplied || NetIsAI.Value || gameData == null) return;
            if (Vessel is not UnityEngine.Object own || !own || helm.Vessel is not UnityEngine.Object ride || !ride) return;
            var move = CrewStations.Classify(this, helm.Vessel, seat, gameData.Players, out _);
            if (move != CrewStations.Move.Ride)
            {
                // the hulls may still be settling (a crew not yet built, a domain still balancing): try for a few seconds
                if (_crewTryUntil <= 0f) _crewTryUntil = Time.unscaledTime + 5f;
                if (Time.unscaledTime < _crewTryUntil) return;
                _crewApplied = true;
                CSDebug.LogWarning($"[Player] Lobby crew seat {seat} on {helm.NetName.Value}'s hull could not be taken ({move}).");
                return;
            }
            _crewApplied = true;
            NetStation.Value = new CrewStation(helm.Vessel.VesselNetId, seat);
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[Player] {NetName.Value} rides seat {seat} of {helm.NetName.Value}'s hull (lobby crew).");
        }
    }
}
