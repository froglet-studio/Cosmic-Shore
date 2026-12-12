using System;
using System.Collections.Generic;
using CosmicShore.UI;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Reflex.Attributes;
using Unity.Collections;
using Unity.Netcode;
using Unity.Services.Authentication;
using UnityEngine;
using UnityEngine.Serialization;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    public partial class Player : NetworkBehaviour, IPlayer
    {
        [FormerlySerializedAs("miniGameData")] [SerializeField]
        GameDataSO gameData;

        [Inject] private PlayerDataService _injectedPlayerDataService;

        // Fallback to static singleton - Netcode-spawned Players (host's own player)
        // bypass Reflex's auto-injection since they're instantiated by NetworkManager,
        // not Instantiate() inside an injected scope.
        private PlayerDataService playerDataService
            => _injectedPlayerDataService != null
                ? _injectedPlayerDataService
                : PlayerDataService.Instance;

        public NetworkVariable<VesselClassType> NetDefaultVesselType = new(VesselClassType.Random, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);
        public NetworkVariable<Domains> NetDomain = new(Domains.Jade, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);
        public NetworkVariable<FixedString128Bytes> NetName = new(string.Empty, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);
        public NetworkVariable<ulong> NetVesselId = new(0, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);
        public NetworkVariable<bool> NetIsAI = new(false, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// The level this AI pilot flies (<see cref="AIDifficulty"/> as an int; 0 = not stamped: a human, or an AI
        /// nobody seated through the launch panel's levels). Server-write, stamped beside
        /// <see cref="GameDataSO.SetAIPilotDifficulty"/> when the bot is seated, so a GUEST can name the level of the
        /// AI it played against on <c>game_completed</c> and <c>match_abandoned</c> (<c>ai_difficulty</c>): before it,
        /// only the machine that seated the bots knew it, and a coop guest sent nothing. Protocol version 43.
        /// </summary>
        public NetworkVariable<int> NetAIDifficulty = new(0, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// True once THIS player's machine has finished building the arena and is past its
        /// connecting screen. Server-write (clients ask via
        /// <see cref="ReportArenaReady_ServerRpc"/>) so every peer can see who is still
        /// loading - the connecting panel's roster greys an un-ready pilot and holds the panel
        /// up until every human has reported. Reset per scene in
        /// <see cref="PrepareForNewScene"/>; an AI is ready by construction (it has no machine
        /// of its own to wait for) and is marked so at spawn.
        /// </summary>
        public NetworkVariable<bool> NetArenaReady = new(false, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);
        public NetworkVariable<int> NetAvatarId = new(0, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);

        /// <summary>
        /// How many SPECTATORS are currently watching this pilot. Server-write, everyone-read,
        /// so the watched pilot's own HUD can say it and any peer could. Written only by
        /// <see cref="ClientPlayerVesselInitializer"/>'s server side from
        /// <see cref="SpectatorSession"/>'s watch book, which is the one place that knows who is
        /// watching whom - a spectator has no Player object of its own to hang the answer on.
        /// Reset per scene like <see cref="NetArenaReady"/>: a stale count would claim an
        /// audience the next match does not have.
        /// </summary>
        public NetworkVariable<int> NetSpectatorCount = new(0, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// True once this player has asked for a REMATCH on the current scoreboard.
        ///
        /// <para>Play Again is host-authoritative - only the host's press restarts the party - so a
        /// client's press is a vote, and a vote nobody can see is a vote nobody acted on. The tally
        /// used to travel as a transient <c>ClientRpc</c> count, which says how many but never WHO,
        /// and is gone the moment it lands. This is the same shape as <see cref="NetArenaReady"/>:
        /// server-write, everyone-read STATE, so any peer joining the answer late still reads it,
        /// and the scoreboard can put a FACE against every vote.</para>
        ///
        /// <para>Written only by <c>MultiplayerMiniGameControllerBase</c>'s rematch ServerRpc, which
        /// keys on the RPC's own sender id - so a client can only ever vote for itself. Cleared per
        /// scene in <see cref="PrepareForNewScene"/> and on every replay: a new match must not open
        /// carrying the last one's votes.</para>
        /// </summary>
        public NetworkVariable<bool> NetRematchVote = new(false, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// The owner's UGS authentication PlayerId - the same key as Cloud Save, Leaderboards
        /// and analytics. Replicated so any peer can build the match roster (player_ids on
        /// game_started) from settled network state rather than from a local party roster,
        /// which would disagree between clients. Empty for AI.
        /// </summary>
        public NetworkVariable<FixedString64Bytes> NetUgsPlayerId = new(string.Empty, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);

        /// <summary>
        /// Round-trip time from the HOST to this player's machine in ms, sampled by the host once a
        /// second from UnityTransport (<see cref="ConnectionQuality.SampleIntervalSeconds"/>). 0 for
        /// the host's own player and for AI. Read by the multiplayer debug overlay; thresholds in
        /// <see cref="ConnectionQuality"/>.
        /// </summary>
        public NetworkVariable<ushort> NetRttMs = new(0, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);
        float _nextRttSampleTime;

        /// <summary>
        /// True once this player has tapped READY in the Maelstrom hub. Same shape as
        /// <see cref="NetRematchVote"/> and <see cref="NetArenaReady"/>: server-write,
        /// everyone-read STATE, so the hub can put a FACE against every ready press rather than
        /// showing a bare tally, and a peer that finishes loading the hub late still reads who
        /// was already waiting on it.
        ///
        /// <para>Written only by <see cref="RequestMaelstromReady_ServerRpc"/>, which keys on the
        /// RPC's own sender - a client can only ever ready ITSELF. Cleared per scene in
        /// <see cref="PrepareForNewScene"/>, so a round never opens carrying the last one's presses.</para>
        /// </summary>
        public NetworkVariable<bool> NetMaelstromReady = new(false, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// The Maelstrom round this peer is waiting on - the drawn mode, its rolled intensity, and
        /// the server time it launches at. Server-write, everyone-read.
        ///
        /// <para><b>Session-wide state on a per-player object, deliberately.</b> The Maelstrom
        /// scene carries no NetworkObject of its own - it is a UI scene, and the one lobby
        /// NetworkBehaviour written for it was never placed, so the ready-up it was supposed to
        /// drive had never run. <see cref="Player"/> is the only thing in that scene that is
        /// already networked and already persistent, so the host writes the SAME ticket onto every
        /// player and any peer reads it off whichever Player it can reach
        /// (<see cref="TryReadMaelstromRound"/>). The redundancy is 11 bytes per player against
        /// the alternative of a new scene object every future Maelstrom scene edit could forget
        /// to place - which is exactly how the old one came to be missing.</para>
        /// </summary>
        public NetworkVariable<MaelstromRoundTicket> NetMaelstromRound =
            new(MaelstromRoundTicket.None, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>
        /// The tournament's AI roster - who the bots are and which team each plays for - written
        /// identically onto every player by the host, for the same reason and over the same
        /// channel as <see cref="NetMaelstromRound"/>. The hub spawns no AI (it is not a match),
        /// so without this a client's roster list shows only the humans and a solo player is told
        /// the field is one pilot when it is four.
        /// </summary>
        public NetworkVariable<MaelstromRosterTicket> NetMaelstromRoster =
            new(MaelstromRosterTicket.None, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>The Maelstrom host started this round without this pilot: the AI flies their seat for this one game
        /// (MaelstromStandInPilot). Server-write; set in the hub, kept by the round's PrepareForNewScene, cleared by the next.</summary>
        public NetworkVariable<bool> NetMaelstromStandIn = new(false, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);
        bool _standInSurvivesNextLoad; // server: the next PrepareForNewScene keeps NetMaelstromStandIn

        /// <summary>
        /// The hull this player has CLAIMED in an arena lobby (<c>SO_ArcadeGame.ArenaRules</c>:
        /// every hull is flown by one pilot). <see cref="VesselClassType.Random"/> = no claim.
        ///
        /// <para>Server-write, because a claim is a CONTEST: two guests can press SELECT VESSEL on
        /// the same hull in the same frame, and only an authority that sees both can hand it to
        /// exactly one. Clients ask through <see cref="RequestArenaHullClaim"/>; the server grants
        /// a hull nobody else holds and silently refuses one somebody does, so a refused pilot
        /// simply never sees their own claim land and the launch modal steps them off it.
        /// Everyone-read, so every lobby's carousel can skip hulls another pilot already holds.
        /// Cleared per scene in <see cref="PrepareForNewScene"/> - a claim is lobby state.</para>
        /// </summary>
        public NetworkVariable<VesselClassType> NetArenaHullClaim =
            new(VesselClassType.Random, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>The hull this player holds in an arena lobby, or Random for none.</summary>
        public VesselClassType ArenaHullClaim => IsSpawned ? NetArenaHullClaim.Value : VesselClassType.Random;

        /// <summary>
        /// Ask to hold <paramref name="hull"/> for this arena lobby (Random releases). Owner-only,
        /// server-arbitrated; see <see cref="NetArenaHullClaim"/>.
        /// </summary>
        public void RequestArenaHullClaim(VesselClassType hull)
        {
            if (!IsSpawned) return;
            if (IsServer) { TryGrantArenaHullClaim(hull, ArenaClaimKind.Chosen); return; }
            if (IsOwner) RequestArenaHullClaim_ServerRpc(hull);
        }

        [ServerRpc]
        void RequestArenaHullClaim_ServerRpc(VesselClassType hull) => TryGrantArenaHullClaim(hull, ArenaClaimKind.Chosen);

        /// <summary>How a hull claim came about, for <see cref="ServerArenaClaimGate"/>.</summary>
        public enum ArenaClaimKind
        {
            /// <summary>The pilot chose the hull (SELECT VESSEL).</summary>
            Chosen = 1,
            /// <summary>The server dealt it (the Random and Squad selection modes).</summary>
            Dealt = 2,
        }

        /// <summary>
        /// HOST: whether a claim may land under the open card's vessel-selection mode (the Vessels row,
        /// <c>CosmicShore.Data.VesselSelectionMode</c>): a chosen hull only in Pick, or on this pilot's own draft turn;
        /// a dealt hull only in Random and Squad. Set by the launch modal while an arena card is open and cleared when it
        /// closes; null lets every claim through (no lobby, or a card without the row). A release always lands.
        /// </summary>
        public static Func<Player, ArenaClaimKind, VesselClassType, bool> ServerArenaClaimGate;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetArenaClaimGate() => ServerArenaClaimGate = null;

        /// <summary>
        /// Ask the server to DEAL this pilot a hull (the Random and Squad selection modes): a random free hull from
        /// <paramref name="preferred"/> (the chosen squad's vessels; empty for Random), else from
        /// <paramref name="fallback"/> (the card's hulls). Owner-only, server-arbitrated like
        /// <see cref="RequestArenaHullClaim"/>; the deal lands as <see cref="NetArenaHullClaim"/>.
        /// </summary>
        public void RequestArenaDealtClaim(VesselClassType[] preferred, VesselClassType[] fallback)
        {
            if (!IsSpawned) return;
            preferred ??= Array.Empty<VesselClassType>();
            fallback ??= Array.Empty<VesselClassType>();
            if (IsServer) { ServerDealArenaHull(preferred, fallback, ArenaClaimKind.Dealt); return; }
            if (IsOwner) RequestArenaDealtClaim_ServerRpc(Array.ConvertAll(preferred, h => (int)h), Array.ConvertAll(fallback, h => (int)h));
        }

        // Ints on the wire: an int[] is the array shape every Netcode version serializes without a custom serializer.
        [ServerRpc]
        void RequestArenaDealtClaim_ServerRpc(int[] preferred, int[] fallback) =>
            ServerDealArenaHull(Array.ConvertAll(preferred ?? Array.Empty<int>(), h => (VesselClassType)h),
                                Array.ConvertAll(fallback ?? Array.Empty<int>(), h => (VesselClassType)h), ArenaClaimKind.Dealt);

        /// <summary>
        /// SERVER: give this pilot a random hull nobody else holds, from <paramref name="preferred"/> first and then
        /// <paramref name="fallback"/>, under <paramref name="kind"/>'s gate. False when the gate refuses, the pilot
        /// already holds a hull, or every candidate is held.
        /// </summary>
        public bool ServerDealArenaHull(IReadOnlyCollection<VesselClassType> preferred, IReadOnlyCollection<VesselClassType> fallback,
                                        ArenaClaimKind kind)
        {
            if (!IsServer || AIHullSeating.IsConcrete(NetArenaHullClaim.Value)) return false;

            var held = HullsHeldByOtherPilots();
            var rng = new System.Random(unchecked(Environment.TickCount * 31 + (int)OwnerClientId));
            if (!VesselSelectionRules.TryDealFromSquad(preferred, fallback, held, rng, out var hull)) return false;
            return TryGrantArenaHullClaim(hull, kind);
        }

        HashSet<VesselClassType> HullsHeldByOtherPilots()
        {
            var held = new HashSet<VesselClassType>();
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return held;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player other && other && other != this && other.IsSpawned &&
                    AIHullSeating.IsConcrete(other.NetArenaHullClaim.Value))
                    held.Add(other.NetArenaHullClaim.Value);
            return held;
        }

        /// <summary>SERVER: grant <paramref name="hull"/> to this pilot when nobody else holds it and the selection
        /// mode allows a <paramref name="kind"/> claim. True when the claim is now this pilot's.</summary>
        public bool TryGrantArenaHullClaim(VesselClassType hull, ArenaClaimKind kind)
        {
            if (!IsServer) return false;

            if (hull is VesselClassType.Random or VesselClassType.Any)
            {
                NetArenaHullClaim.Value = VesselClassType.Random;
                return true;
            }

            if (NetArenaHullClaim.Value == hull) return true;

            if (ServerArenaClaimGate != null && !ServerArenaClaimGate(this, kind, hull))
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    $"[Player] Arena hull claim refused: {NetName.Value} asked for {hull} ({kind}), " +
                    "which the card's vessel selection does not allow now.");
                return false;
            }

            if (HullsHeldByOtherPilots().Contains(hull))
            {
                CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                    $"[Player] Arena hull claim refused: {NetName.Value} asked for {hull}, already held by another pilot.");
                return false;
            }

            NetArenaHullClaim.Value = hull;
            return true;
        }

        // ── Seats and hulls (CrewStations) ─────────────────────────────────────────────────────

        /// <summary>
        /// The station this human holds: a hull and a seat on it, or the default (hull 0) for "flying my own hull". Written
        /// by the server only (<see cref="RequestStation_ServerRpc"/>, <see cref="ReportOwnSeat_ServerRpc"/>), read by every
        /// peer: the ring skips stations other people hold, and a crew leaves a seat a person on another machine holds to
        /// them. See <see cref="CrewStations"/>.
        /// </summary>
        public NetworkVariable<CrewStation> NetStation =
            new(default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        LocalCrewStation _localStation;
        float _nextStationServerTime;   // server-side rate limit on moves (own-seat reports are not limited)
        float _nextStationCheckTime;    // server: how often a station is re-checked against the hulls that exist

        void Update()
        {
            if (IsSpawned && IsServer) KeepStationValid();
            if (IsSpawned && IsServer) KeepCrewPick();
            if (IsSpawned && IsServer) SampleRtt();
            // the person on this machine (IsLocalPilot also covers the legacy un-networked spawn, where only their own
            // hull's seats are in the ring)
            if (!IsLocalPilot || (IsSpawned && !IsLocalUser)) return;
            _localStation ??= new LocalCrewStation(this);
            _localStation.Tick(gameData);
        }

        /// <summary>Host only: refresh <see cref="NetRttMs"/> from the transport once a second.</summary>
        void SampleRtt()
        {
            if (Time.unscaledTime < _nextRttSampleTime) return;
            _nextRttSampleTime = Time.unscaledTime + ConnectionQuality.SampleIntervalSeconds;

            var nm = NetworkManager;
            ushort rtt = 0;
            if (!NetIsAI.Value && nm != null && OwnerClientId != nm.LocalClientId && nm.NetworkConfig.NetworkTransport != null)
                rtt = ConnectionQuality.ToWire(nm.NetworkConfig.NetworkTransport.GetCurrentRtt(OwnerClientId));
            if (NetRttMs.Value != rtt) NetRttMs.Value = rtt;
        }

        /// <summary>A menu parked this person's own hull on its AI (<see cref="CrewSeat.ReturnHumansToHull"/>): a ride ends
        /// and the person is sent home, without this machine taking the autopilot or the pause back from the parker.</summary>
        internal void ReturnStationHome() => _localStation?.ReturnHome();

        /// <summary>Ask the server to move this person to <paramref name="seat"/> on the hull <paramref name="hullId"/>.
        /// Owner only; the server decides (<see cref="CrewStations.Classify"/>).</summary>
        internal void RequestStation(ulong hullId, int seat)
        {
            if (!IsSpawned || !IsOwner) return;
            RequestStation_ServerRpc(hullId, seat);
        }

        /// <summary>Tell the server which seat this person's own crew put them in (0 the helm).</summary>
        internal void ReportOwnSeat(int seat)
        {
            if (!IsSpawned || !IsOwner) return;
            ReportOwnSeat_ServerRpc(seat);
        }

        [ServerRpc] // RequireOwnership = true: a person only ever moves THEMSELVES
        void RequestStation_ServerRpc(ulong hullId, int seat)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (Time.unscaledTime < _nextStationServerTime) return;
            if (NetIsAI.Value || !CrewStations.TryFindHull(hullId, out var hull))
            {
                CSDebug.LogWarning($"[Player] Seat move refused for {NetName.Value}: hull {hullId} is not spawned.");
                return;
            }

            var move = CrewStations.Classify(this, hull, seat, gameData.Players, out var pilot);
            // a rider stays free to change seats on the hull they ride (a crew picked in the lobby rides in every mode)
            bool sameRide = move == CrewStations.Move.Ride && NetStation.Value.Hull == hullId;
            if (move != CrewStations.Move.OwnSeat && !sameRide && !CrewStations.HullHoppingAllowed(gameData))
                move = CrewStations.Move.None;
            if (move == CrewStations.Move.None)
            {
                // a warning, not a verbose line: a refused move looks exactly like a D-pad that does nothing
                CSDebug.LogWarning($"[Player] Seat move refused for {NetName.Value}: seat {seat} of " +
                                   $"{hull.VesselStatus.VesselType} is not free for them.");
                return;
            }

            _nextStationServerTime = Time.unscaledTime + PilotSwap.CooldownSeconds * 0.8f;
            switch (move)
            {
                case CrewStations.Move.OwnSeat:
                    NetStation.Value = seat == 0 ? default : new CrewStation(hullId, seat);
                    break;
                case CrewStations.Move.Ride:
                    NetStation.Value = new CrewStation(hullId, seat);
                    break;
                case CrewStations.Move.TakeHull:
                    // the arena's exchange: the hull this person leaves goes to the one they took it from (an AI, or a
                    // person riding elsewhere), so it is abandoned in its turn - exactly as free as a spawned companion
                    ExecutePilotSwapServer(pilot);
                    NetStation.Value = default;
                    break;
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Player] {NetName.Value} moved to seat {seat} of {hull.VesselStatus.VesselType} ({move}).");
        }

        [ServerRpc]
        void ReportOwnSeat_ServerRpc(int seat)
        {
            if (NetIsAI.Value || Vessel is not UnityEngine.Object own || !own) return;
            var st = NetStation.Value;
            if (!st.IsHome && st.Hull != Vessel.VesselNetId) return;   // riding: the own crew has no say
            if (seat <= 0) { NetStation.Value = default; return; }
            if (seat >= CrewStations.SeatCount(Vessel)) return;
            if (CrewStations.HumanAt(gameData.Players, this, Vessel.VesselNetId, seat))
            {
                CSDebug.LogWarning($"[Player] {NetName.Value}'s crew took seat {seat}, which a rider holds.");
                return;
            }
            NetStation.Value = new CrewStation(Vessel.VesselNetId, seat);
        }

        // Server: a station on a hull that is gone, or on a seat it no longer has, is the own helm again; a station that
        // names the own hull's helm is written as the default.
        void KeepStationValid()
        {
            var st = NetStation.Value;
            if (st.IsHome || Time.unscaledTime < _nextStationCheckTime) return;
            _nextStationCheckTime = Time.unscaledTime + 0.25f;
            bool own = Vessel is UnityEngine.Object o && o && st.Hull == Vessel.VesselNetId;
            if (own && st.Seat == 0) { NetStation.Value = default; return; }
            if (!CrewStations.TryFindHull(st.Hull, out var hull) || st.Seat >= CrewStations.SeatCount(hull))
                NetStation.Value = default;
        }

        // ── Crew relay (CrewRelay): a rider's seat input to the hull's machine, its crew's state back to the riders ──

        /// <summary>From the rider's machine: <paramref name="data"/> for the crew of the hull this person rides.</summary>
        internal void SendCrewInput(ulong hullId, int seat, int[] data)
        {
            if (IsSpawned && IsOwner) CrewInput_ServerRpc(hullId, seat, data);
        }

        [ServerRpc] // RequireOwnership = true: a person only speaks for the seat THEY hold
        void CrewInput_ServerRpc(ulong hullId, int seat, int[] data)
        {
            var st = NetStation.Value;
            if (st.Hull != hullId || st.Seat != seat || !CrewStations.IsRiding(this)) return;
            if (!CrewStations.TryFindHull(hullId, out var hull) || hull is not NetworkBehaviour nb || !nb.IsSpawned) return;
            CrewInput_ClientRpc(hullId, seat, data, CrewRelay.To(nb.OwnerClientId));
        }

        [ClientRpc]
        void CrewInput_ClientRpc(ulong hullId, int seat, int[] data, ClientRpcParams rpc = default) =>
            CrewRelay.DeliverInput(hullId, seat, data);

        /// <summary>From the hull owner's machine (this person's own hull): its crew's state for the hull's riders.</summary>
        internal void SendCrewState(ulong hullId, int[] data)
        {
            if (!IsSpawned) return;
            if (IsServer) BroadcastCrewState(hullId, data);
            else if (IsOwner) CrewState_ServerRpc(hullId, data);
        }

        [ServerRpc]
        void CrewState_ServerRpc(ulong hullId, int[] data)
        {
            // only the machine that owns the hull speaks for its crew
            if (!CrewStations.TryFindHull(hullId, out var hull) || hull is not NetworkBehaviour nb || nb.OwnerClientId != OwnerClientId) return;
            BroadcastCrewState(hullId, data);
        }

        void BroadcastCrewState(ulong hullId, int[] data)
        {
            var riders = CrewRelay.RidersOf(gameData.Players, hullId);
            if (riders.Length > 0) CrewState_ClientRpc(hullId, data, new ClientRpcParams { Send = new ClientRpcSendParams { TargetClientIds = riders } });
        }

        [ClientRpc]
        void CrewState_ClientRpc(ulong hullId, int[] data, ClientRpcParams rpc = default) =>
            CrewRelay.DeliverState(hullId, data);

        // ── Arena pilot swap (PilotSwap) ──────────────────────────────────────────────────────
        float _nextPilotSwapRequestTime;   // owner-side debounce
        float _nextPilotSwapServerTime;    // server-side rate limit
        readonly List<ulong> _teamHullScratch = new();

        /// <summary>
        /// Hand this pilot's hull to the AI and take the next (+1) / previous (-1) AI teammate's
        /// hull round the team's ring (<see cref="PilotSwap"/>). Local human pilot only; a no-op
        /// outside an arena match or when there is no AI teammate. Returns whether a request was
        /// sent - the server still decides.
        /// </summary>
        public bool RequestPilotSwap(int direction)
        {
            if (direction == 0 || !IsLocalUser) return false;
            if (gameData == null || !gameData.IsArenaMatch) return false;
            if (Time.unscaledTime < _nextPilotSwapRequestTime) return false;
            if (Vessel is not UnityEngine.Object hull || !hull) return false;

            PilotSwap.CollectTeamHulls(this, gameData.Players, _teamHullScratch);
            if (!PilotSwap.TryPickRingTarget(_teamHullScratch, Vessel.VesselNetId, direction, out var target))
                return false;

            _nextPilotSwapRequestTime = Time.unscaledTime + PilotSwap.CooldownSeconds;
            RequestPilotSwap_ServerRpc(target);
            return true;
        }

        [ServerRpc] // RequireOwnership = true: a pilot can only ever move THEMSELVES
        void RequestPilotSwap_ServerRpc(ulong targetHullId)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            // Slightly under the client's own debounce, so honest jitter is never refused while a
            // modified client still cannot churn ownership faster than the design allows.
            if (Time.unscaledTime < _nextPilotSwapServerTime) return;

            if (!PilotSwap.TryValidateServer(this, targetHullId, gameData, out var ai, out var refusal))
            {
                // A warning, not a verbose line: a refused swap looks exactly like a D-pad that
                // does nothing, and the refusal reason is the only thing that tells them apart.
                CSDebug.LogWarning($"[Player] Pilot swap refused for {NetName.Value}: {refusal}.");
                return;
            }

            _nextPilotSwapServerTime = Time.unscaledTime + PilotSwap.CooldownSeconds * 0.8f;
            ExecutePilotSwapServer(ai);
        }

        /// <summary>
        /// Server: exchange hulls with <paramref name="ai"/> and apply it on every peer. The caller has already
        /// decided the swap is allowed: <see cref="RequestPilotSwap_ServerRpc"/> through
        /// <see cref="PilotSwap.TryValidateServer"/>, the Third Eye's dev toggle through <see cref="PilotControl"/>.
        /// </summary>
        internal void ExecutePilotSwapServer(Player ai)
        {
            ulong ownHullId = Vessel.VesselNetId;
            ulong targetHullId = ai.Vessel.VesselNetId;
            PilotSwap.TransferOwnershipServer(this, ai);
            NetVesselId.Value = targetHullId;
            ai.NetVesselId.Value = ownHullId;

            ApplyPilotSwap_ClientRpc(ai.NetworkObjectId);
        }

        [ClientRpc]
        void ApplyPilotSwap_ClientRpc(ulong aiPlayerNetId)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.SpawnManager.SpawnedObjects.TryGetValue(aiPlayerNetId, out var aiObj) ||
                !aiObj || !aiObj.TryGetComponent(out Player ai))
            {
                CSDebug.LogWarning($"[Player] Pilot swap for {NetName.Value}: AI player {aiPlayerNetId} is " +
                                   "not spawned on this machine; the hulls stay as they were here.");
                return;
            }

            PilotSwap.ApplyLocal(this, ai, gameData);
        }

        public Domains Domain { get; private set; } = Domains.Jade;

        /// <summary>
        /// Theme data stashed by <see cref="ClientPlayerVesselInitializer"/> at vessel
        /// spawn/swap. Used by <see cref="OnNetDomainChanged"/> to repaint the vessel
        /// when domain replicates after spawn (modal Blue reset, server NormalizeUnassignedHumans,
        /// shape-mode SetDomain, etc).
        /// </summary>
        internal ThemeManagerDataContainerSO _vesselThemeManagerData;

        /// <summary>
        /// Writes the owner's UGS PlayerId once auth is available. Defensive: analytics is
        /// never worth throwing a spawn path over.
        /// </summary>
        void TryWriteUgsPlayerId()
        {
            try
            {
                if (AuthenticationService.Instance != null && AuthenticationService.Instance.IsSignedIn)
                    NetUgsPlayerId.Value = AuthenticationService.Instance.PlayerId;
            }
            catch
            {
                // Auth not ready on this peer - the roster simply omits this player.
            }
        }

        /// <summary>
        /// Changes the player's domain at runtime. Used by shape mode to match
        /// the player's prism color to the collided shape's domain.
        /// </summary>
        public void SetDomain(Domains newDomain)
        {
            Domain = newDomain;
        }

        /// <summary>
        /// Owner-initiated request to change this player's domain.
        /// NetDomain is server-write, so clients route their selections through this RPC.
        /// Validated against <see cref="GameDataSO.IsActiveDomain"/> with the session's
        /// configured <see cref="GameDataSO.RequestedDomainCount"/>; out-of-range picks
        /// are rejected silently.
        /// </summary>
        [ServerRpc] // RequireOwnership = true is the default - only the player's owner may request
        public void RequestSetDomain_ServerRpc(Domains domain)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            // Any PLAYABLE domain is a valid pick - never the RequestedDomainCount slice. The
            // launch UI unlocked all three tiles ("the domain count is a property of how the
            // MATCH is scored, not a gate on which colour a player may fly"), and validating
            // against the count here silently rejected Gold on any card whose count was below 3:
            // the tile highlighted, NetDomain never changed, and the avatar chip - which is
            // NetDomain-event-driven - never travelled. The match still enforces its active set
            // at the RIGHT authority point: NormalizeUnassignedHumans rebalances any human on an
            // inactive domain at spawn. This gate's remaining job is keeping Blue - the "no
            // team" sentinel - out of client hands.
            if (!GameDataSO.IsActiveDomain(domain, GameDataSO.ActiveDomains.Length))
            {
                CSDebug.LogWarning(
                    $"[Player] RequestSetDomain_ServerRpc rejected non-playable domain {domain} for {NetName.Value}");
                return;
            }

            NetDomain.Value = domain;
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountNetVarDirty();
        }

        /// <inheritdoc />
        public bool IsArenaReady => !IsSpawned || NetArenaReady.Value;

        /// <summary>Viewers watching this pilot right now; 0 offline or unspawned.</summary>
        public int SpectatorCount => IsSpawned ? NetSpectatorCount.Value : 0;

        /// <summary>Server-only write of <see cref="NetSpectatorCount"/>. No-op off the server.</summary>
        public void SetSpectatorCountServer(int count)
        {
            if (!IsServer || !IsSpawned) return;
            count = count < 0 ? 0 : count;
            if (NetSpectatorCount.Value != count) NetSpectatorCount.Value = count;
        }

        /// <inheritdoc />
        public bool HasVotedRematch => IsSpawned && NetRematchVote.Value;

        /// <summary>
        /// Server-only write of <see cref="NetRematchVote"/>. No-op off the server - a client
        /// asks through the controller's rematch ServerRpc, which is where the sender's identity
        /// is established.
        /// </summary>
        public void SetRematchVoteServer(bool voted)
        {
            if (!IsServer || !IsSpawned) return;
            if (NetRematchVote.Value != voted) NetRematchVote.Value = voted;
        }

        /// <summary>
        /// Announce that this player's machine has finished loading the arena. Same
        /// owner-detects / server-records round trip as
        /// <see cref="ReportFaunaKill_ServerRpc"/> - the arena is built independently on every
        /// peer (each runs its own spawner), so only the owner can know when ITS build is
        /// done. Idempotent; safe to call every frame.
        /// </summary>
        public void ReportArenaReady()
        {
            if (NetArenaReady.Value) return;
            if (IsServer) NetArenaReady.Value = true;
            else if (IsOwner && IsSpawned) ReportArenaReady_ServerRpc();
        }

        [ServerRpc]
        void ReportArenaReady_ServerRpc() => NetArenaReady.Value = true;

        /// <inheritdoc />
        public bool IsMaelstromReady => IsSpawned && NetMaelstromReady.Value;

        /// <summary>
        /// This pilot's own READY press in the Maelstrom hub. Owner-side entry point: the server
        /// writes straight through, a client asks - and asks on its OWN Player object, which is
        /// what establishes whose press it is. An AI has no button and never calls this.
        /// </summary>
        public void SetMaelstromReady(bool ready)
        {
            if (!IsSpawned) return;
            if (IsServer) { NetMaelstromReady.Value = ready; return; }
            if (IsOwner) RequestMaelstromReady_ServerRpc(ready);
        }

        // RequireOwnership = true is the default, and it is the whole security model here: the
        // only Player a client can send this on is its own, so "who readied" needs no argument
        // and cannot be spoofed.
        [ServerRpc]
        void RequestMaelstromReady_ServerRpc(bool ready) => NetMaelstromReady.Value = ready;

        /// <summary>
        /// Server-only write of <see cref="NetMaelstromRound"/>. No-op off the server. The host
        /// writes the identical ticket onto every player; see the field for why it rides the
        /// player objects rather than a scene object.
        /// </summary>
        public void SetMaelstromRoundServer(MaelstromRoundTicket ticket)
        {
            if (!IsServer || !IsSpawned) return;
            if (!NetMaelstromRound.Value.Equals(ticket)) NetMaelstromRound.Value = ticket;
        }

        public bool IsMaelstromStandIn => IsSpawned && NetMaelstromStandIn.Value;

        /// <summary>Server-only: the round about to load starts without this pilot (<see cref="NetMaelstromStandIn"/>).</summary>
        public void SetMaelstromStandInServer()
        {
            if (!IsServer || !IsSpawned) return;
            NetMaelstromStandIn.Value = true;
            _standInSurvivesNextLoad = true;
        }

        /// <summary>Server-only write of <see cref="NetMaelstromRoster"/>. No-op off the server.</summary>
        public void SetMaelstromRosterServer(MaelstromRosterTicket roster)
        {
            if (!IsServer || !IsSpawned) return;
            if (!NetMaelstromRoster.Value.Equals(roster)) NetMaelstromRoster.Value = roster;
        }

        /// <summary>
        /// Shared gate for every owner-detects / server-records report RPC below: there must be
        /// a RoundStats to credit, and the turn must still be running. A client keeps detecting
        /// for the round trip it takes the turn-end RPC to reach it, so without the turn gate a
        /// hit, kill or steal landed after the server froze the result is credited into the live
        /// RoundStats - which then replicates over the frozen scoreboard. The same gate keeps the
        /// pre-countdown window (arena build, countdown) from scoring through a client.
        /// </summary>
        bool CanCreditReport() =>
            RoundStats != null && gameData != null && gameData.IsTurnRunning;

        /// <summary>
        /// A volume off the wire is credited only when it is a real, finite, non-negative number.
        /// <c>volume &lt; 0f</c> alone lets NaN through (every comparison with NaN is false), and a
        /// single NaN poisons the running volume total, the domain score and every ratio built on
        /// it for the rest of the match.
        /// </summary>
        static bool IsCreditableVolume(float volume) =>
            volume >= 0f && !float.IsInfinity(volume);

        readonly HitReportGuard _hitReportGuard = new();

        /// <summary>
        /// Host: rate-limit this player's prism reports and cap the volume each may claim
        /// (<see cref="HitReportGuard"/>). Returns false when the report must be dropped.
        /// </summary>
        bool PassesHitReportGuard(ref float volume)
        {
            if (!_hitReportGuard.TryConsume(Time.unscaledTimeAsDouble))
            {
                if (_hitReportGuard.Throttled % 100 == 1)
                    CSDebug.LogWarning($"[Player] Prism reports from {NetName.Value} throttled ({_hitReportGuard.Throttled} dropped so far).");
                return false;
            }
            volume = HitReportGuard.ClampVolume(volume);
            return true;
        }

        /// <summary>
        /// Owner-side report that THIS player killed a creature - the fauna counterpart of the
        /// joust round-trip in <c>NetworkVesselImpactor</c>, and the only way a client's kill
        /// can ever score.
        ///
        /// Fauna have no NetworkObject: every peer simulates its OWN swarm and the populations
        /// diverge (Docs/ECOSYSTEM.md §7 caveat 4). So unlike a prism - which exists at the same
        /// place on every peer, letting the server's own physics see a client's ram and record
        /// it - a creature a client just shot may not exist on the server at all. Without this
        /// RPC a client's kills would silently never register, and only the host could win
        /// Wildlife Liberation.
        ///
        /// IDENTITY COMES FROM OWNERSHIP, NOT FROM A STRING. <c>RequireOwnership = true</c> is
        /// the default, and the server credits the RoundStats of the Player object the RPC
        /// arrived on - so a client can only ever credit ITSELF, no matter what it sends.
        /// </summary>
        [ServerRpc]
        public void ReportFaunaKill_ServerRpc()
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;
            RoundStats.LifeformsKilled++;
            CombatHitScoring.CreditCreatureKill(RoundStats, gameData != null ? gameData.ScoringRule : null);
        }

        /// <summary>
        /// Owner-side report that THIS player landed a shot on an opposing vessel - the
        /// gunnery counterpart of <see cref="ReportFaunaKill_ServerRpc"/>, and the only way a
        /// client's hit can ever score.
        ///
        /// Projectiles are NOT networked: a bullet or a skyburst is a pooled local object
        /// spawned by whichever machine's gun fired it, with no NetworkObject and no RPCs of
        /// its own. So unlike a prism ram - which the server's own physics observes, because
        /// the prism sits at the same place on every peer - a shot a client just landed does
        /// not exist on the server at all. Without this RPC a client's hits would silently
        /// never register and only the host could win a dogfight.
        ///
        /// IDENTITY COMES FROM OWNERSHIP, NOT FROM A STRING. <c>RequireOwnership = true</c> is
        /// the default, so the server credits the RoundStats of the Player object the RPC
        /// arrived on - a client can only ever credit itself, whatever it sends. The hit class
        /// travels as an int because that is all the wire needs; it is re-validated here rather
        /// than trusted, since an out-of-range value would otherwise pick a scoring branch by
        /// accident.
        /// </summary>
        [ServerRpc]
        public void ReportCombatHit_ServerRpc(int hitClass, int supersededRank = 0)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;

            // Validate against the DECLARED set rather than testing for one member and
            // collapsing everything else onto Bullet. That earlier shape was a latent
            // un-scoring bug the moment a third class existed: The Bends' Debuff hits arrived
            // from a client as Bullet, landed in the wrong raw counter, and were paid at the
            // mode's gunnery rate - which in that mode is deliberately zero, so a client could
            // fight a whole match and score nothing while the host scored normally. Anything
            // genuinely out of range still falls back to Bullet, which is the point of
            // re-validating here instead of trusting the wire.
            var resolved = System.Enum.IsDefined(typeof(CombatHitClass), hitClass)
                ? (CombatHitClass)hitClass
                : CombatHitClass.Bullet;

            // The rank is clamped rather than trusted: it only ever selects which tier's price
            // is SUBTRACTED, so an out-of-range value from the wire could otherwise make an
            // upgrade pay more than the tier it lands on. 0 means "not an upgrade".
            int superseded = Mathf.Clamp(supersededRank, 0, 3);

            CombatHitScoring.Credit(RoundStats, resolved,
                                    gameData != null ? gameData.ScoringRule : null, superseded);
        }

        /// <summary>
        /// Owner-side report that THIS player's Kabloom cashed <paramref name="count"/> planted
        /// Manta bombs before their fuses ran out — "fuses beaten", Bloomrush's tiebreaker.
        /// Bombs are LOCAL objects on the planter's simulation machine (the projectile model),
        /// so a client's Kabloom does not exist on the server at all and rides the same
        /// owner-detects → server-records round trip as <see cref="ReportFaunaKill_ServerRpc"/>.
        ///
        /// IDENTITY COMES FROM OWNERSHIP: the server credits the RoundStats of the Player the
        /// RPC arrived on, and the count is clamped rather than trusted — the bay caps at 5
        /// and Contagion can stack a board somewhat higher, but no honest Kabloom cashes 32.
        /// </summary>
        [ServerRpc]
        public void ReportFusesBeaten_ServerRpc(int count)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;
            RoundStats.FusesBeaten += Mathf.Clamp(count, 0, 32);
        }

        /// <summary>
        /// Owner-side report that THIS player destroyed a prism of ENVIRONMENT mass - flora, a
        /// fauna body, laid cell structure. The third instance of the same round-trip as
        /// <see cref="ReportFaunaKill_ServerRpc"/> / <see cref="ReportCombatHit_ServerRpc"/>, and
        /// it exists because the assumption those two call out as their exception turns out to
        /// have a second half.
        ///
        /// A prism does NOT always "exist at the same place on every peer". A TRAIL prism does -
        /// it is laid from replicated vessel motion, so the server's own physics sees a client's
        /// ram and records it. Flora and fauna prisms do not: every peer runs its own life
        /// spawner off local <c>Random</c> rolls and the populations diverge by design
        /// (<c>CellNetworkSync</c> class doc; Docs/ECOSYSTEM.md §7 caveat 4). The server's copy
        /// of the cactus a client just shredded is somewhere else entirely, so recording
        /// server-only means a client scores nothing for the whole living world - exactly the
        /// symptom Rampage surfaced, where a client could only ever score off the other pilot's
        /// trail.
        ///
        /// IDENTITY COMES FROM OWNERSHIP, NOT FROM A STRING. <c>RequireOwnership = true</c> is
        /// the default, so the server credits the RoundStats of the Player object the RPC
        /// arrived on. The prism's DOMAIN travels (as an int, all the wire needs) because
        /// hostility is decided from it, and it is re-derived here against this player's own
        /// live domain rather than trusting a client-computed verdict.
        /// </summary>
        [ServerRpc]
        public void ReportEnvironmentPrismDestroyed_ServerRpc(float volume, int prismDomain)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;
            if (!IsCreditableVolume(volume)) return;
            if (!PassesHitReportGuard(ref volume)) return;

            var resolved = System.Enum.IsDefined(typeof(Domains), prismDomain)
                ? (Domains)prismDomain
                : Domains.Blue;

            StatsManager.CreditPrismDestruction(
                RoundStats, volume,
                StatsManager.IsFriendlyEnvironmentPrism(RoundStats.Domain, resolved));
        }

        /// <summary>
        /// OWNER -> SERVER: the vessel this machine simulates just threaded gate
        /// <paramref name="gateIndex"/> of the Switchback course. The fourth member of the same
        /// owner-detects / server-records family as <see cref="ReportFaunaKill_ServerRpc"/>,
        /// <see cref="ReportCombatHit_ServerRpc"/> and
        /// <see cref="ReportEnvironmentPrismDestroyed_ServerRpc"/>, and it exists for the same
        /// structural reason those do: the crossing is detected against a position only the
        /// owning machine simulates at full rate, so a client's gate would otherwise never
        /// register and only the host could finish the course.
        ///
        /// IDENTITY COMES FROM OWNERSHIP, NOT FROM A STRING: <c>RequireOwnership = true</c> is
        /// the default, so the server credits the RoundStats of the Player object the RPC
        /// arrived on and a client can only ever advance ITSELF.
        ///
        /// THE INDEX IS RE-VALIDATED, NOT TRUSTED. It is compared against the server's own copy
        /// of this pilot's progress (<see cref="SwitchThreadScoring.Credit"/>), which is the
        /// same int - the course is ordered, so a pilot's count IS the index of their next gate.
        /// A client claiming the last gate from the starting line fails that test, and so does
        /// a duplicate report of a gate already credited.
        ///
        /// AND THE TURN MUST STILL BE RUNNING. A client keeps detecting for the round trip it
        /// takes SyncTurnEnd_ClientRpc to reach it, so without this gate a crossing made after
        /// the server has already frozen the result gets credited into the live RoundStats -
        /// which then replicates over the value the results snapshot wrote, leaving the frozen
        /// scoreboard and the live domain box disagreeing about a race that is already over.
        /// </summary>
        [ServerRpc]
        public void ReportSwitchThreaded_ServerRpc(int gateIndex)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;
            if (gateIndex < 0) return;

            SwitchThreadScoring.Credit(RoundStats, gateIndex);
        }

        /// <summary>
        /// CLIENT -> SERVER: this machine's owner STOLE a prism (changed its domain rather than
        /// destroying it). One of the same owner-detects / server-records family as
        /// <see cref="ReportFaunaKill_ServerRpc"/>, <see cref="ReportCombatHit_ServerRpc"/> and
        /// <see cref="ReportEnvironmentPrismDestroyed_ServerRpc"/>.
        ///
        /// This closes a gap that predates the Urchin and affects every steal source in the
        /// game (the vessel, skimmer and projectile steal effects, the assemblers, the nudge
        /// shard): <c>StatsManager.PrismStolen</c> opens with <c>if (!_allowRecord) return;</c>
        /// and <c>_allowRecord</c> is false on clients, so a client's steals scored exactly
        /// nothing.
        ///
        /// THE THIEF'S IDENTITY COMES FROM OWNERSHIP: the server credits the RoundStats of the
        /// Player object the RPC arrived on, never a name. **The victim's identity is a
        /// client-supplied name** (<paramref name="victimName"/>), and the server debits that
        /// player's PrismsRemaining/VolumeRemaining with it. That is a deliberate trade, recorded
        /// in Docs/ScoringSystem/BUGS.md B19: without the name a client-side steal never debited
        /// the victim (the server's own detection returns at StatsManager's OwnsAttacker gate
        /// before the debit), and those tallies feed cell control and volume scoring. A forged
        /// name can only lower the remaining-mass tally of a player who is actually on the
        /// roster, and only by the volume the credit half already takes on trust.
        /// </summary>
        [ServerRpc]
        public void ReportPrismStolen_ServerRpc(float volume, FixedString64Bytes victimName)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            if (!CanCreditReport()) return;
            if (!IsCreditableVolume(volume)) return;
            if (!PassesHitReportGuard(ref volume)) return;

            // The legacy counters only: the volume books took this steal from the server's own field (StatsManager.BookSteal).
            StatsManager.CreditPrismSteal(RoundStats, volume);

            var victim = victimName.ToString();
            if (string.IsNullOrEmpty(victim) || gameData == null) return;
            if (gameData.TryGetRoundStats(victim, out IRoundStats victimStats))
                StatsManager.DebitPrismSteal(victimStats, volume);
        }

        /// <summary>
        /// Owner-side request to let one of THIS player's blasts shove the Astro League ball —
        /// the same round-trip family as <see cref="ReportFaunaKill_ServerRpc"/> /
        /// <see cref="ReportCombatHit_ServerRpc"/> /
        /// <see cref="ReportEnvironmentPrismDestroyed_ServerRpc"/>, and for the same structural
        /// reason: explosions are local to the machine that fired them, the ball is
        /// server-simulated, so without this hop "explosions move the ball" would silently mean
        /// "the host's explosions move the ball".
        ///
        /// The DOMAIN is re-derived here from the server's own copy of this player's vessel, so
        /// the claim a blast makes on the ball can never be spoofed; only the geometry rides the
        /// wire, and the ball re-clamps it against its own speed ceiling.
        /// </summary>
        [ServerRpc]
        public void RequestBlastBall_ServerRpc(ulong ballNetId, Vector3 blastOrigin, Vector3 impactVector)
        {
            using var _ = CosmicShore.Utility.PerformanceBenchmark.NetMarkers.RpcDispatch.Auto();
            CosmicShore.Utility.PerformanceBenchmark.NetMarkers.CountRpc();

            var status = Vessel?.VesselStatus;
            if (status == null) return;

            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.SpawnManager.SpawnedObjects.TryGetValue(ballNetId, out var netObj)) return;
            if (netObj == null || !netObj.TryGetComponent(out AstroLeagueBall ball)) return;

            ball.ApplyBlastServer(blastOrigin, impactVector, status.Domain);
        }

        public string Name { get; private set; }
        public int AvatarId { get; private set; }
        // NOTE: PlayerUUID is the DISPLAY NAME, not a unique id - two players can choose the
        // same name. It is load-bearing for AOE block ownership strings, so it is left alone
        // here; UgsPlayerId below is the real identity and should eventually replace it.
        public string PlayerUUID => Name;

        public string UgsPlayerId => NetUgsPlayerId.Value.ToString();
        public ulong PlayerNetId => NetworkObjectId;
        /// <summary>
        /// Remarks, this VesselNetId will be set by server
        /// through a network variable during initialization
        /// of vessel and player.
        /// </summary>
        public ulong VesselNetId { get; private set; }
        public ulong OwnerClientNetId => OwnerClientId;
        IVessel _vessel;

        /// <summary>
        /// This pilot's vessel, or null once that hull has been DESTROYED.
        ///
        /// <para>Self-healing for the same reason as <c>GameDataSO.LocalPlayer</c>:
        /// <see cref="IVessel"/> is an interface, so a reader's `?.` / `!= null` never reaches
        /// <c>UnityEngine.Object</c>'s overloaded null test and a destroyed
        /// <c>VesselController</c> reads as alive, then throws <c>MissingReferenceException</c>
        /// on the first member access. A VESSEL SWAP is the everyday producer — the outgoing
        /// hull is despawned and a failed swap never re-assigns — and the everyday consumer is
        /// an objective provider running from <c>ObjectiveIndicator.LateUpdate</c>, i.e. every
        /// frame forever. <see cref="VesselLiveness.IsAlive(IVessel)"/> is the same predicate
        /// spelled as a caller-side check; this is it applied once, at the handle.</para>
        /// </summary>
        public IVessel Vessel
        {
            get => UnityLiveness.Alive(_vessel) ? _vessel : (_vessel = null);
            private set => _vessel = value;
        }
        public bool IsActive { get; private set; }
        public bool AutoPilotEnabled => Vessel.VesselStatus.AutoPilotEnabled;
        public bool IsInitializedAsAI { get; private set; }

        bool _spawnEventRaised;

        private InputController _inputController;

        /// <summary>
        /// This pilot's input controller, added on demand — or <c>null</c> once THIS Player has
        /// been destroyed. The destroyed guard is not defensive noise: the lazy add reads
        /// <c>gameObject</c>, a native-backed member that throws
        /// <c>MissingReferenceException</c> on a destroyed component, and the reader is
        /// routinely a per-frame loop holding a stale handle — so without it one dead Player
        /// is an unbounded exception storm rather than a null somebody can guard.
        /// </summary>
        public InputController InputController
        {
            get
            {
                if (!this) return null;
                if (!_inputController)
                    _inputController = gameObject.GetOrAdd<InputController>();
                return _inputController;
            }
        }

        private RoundStats _roundStats;

        /// <summary>This pilot's RoundStats, added on demand — or <c>null</c> once THIS Player
        /// has been destroyed, for the reason <see cref="InputController"/> gives.</summary>
        public IRoundStats RoundStats
        {
            get
            {
                if (!this) return null;
                if (!_roundStats)
                    _roundStats = gameObject.GetOrAdd<RoundStats>();
                return _roundStats;
            }
        }
        public IInputStatus InputStatus => InputController ? InputController.InputStatus : null;

        /// <summary>This pilot's root transform, or <c>null</c> once destroyed — the
        /// <c>ITransform</c> member every roster walk reads, and <c>transform</c> is
        /// native-backed (see <see cref="InputController"/>).</summary>
        public Transform Transform => this ? transform : null;
        public bool IsMultiplayerOwner => IsSpawned && IsOwner && !IsInitializedAsAI;
        public bool IsNetworkOwner => IsSpawned && IsOwner;
        public bool IsNetworkClient => IsSpawned && !IsOwner;
        // No offline single-player: every session is a Relay host (solo or party). The local user
        // is the owner of a non-AI Player on this machine - AI shares the host's OwnerClientId, so
        // it is still excluded (IsMultiplayerOwner == IsSpawned && IsOwner && !IsInitializedAsAI).
        public bool IsLocalUser => IsMultiplayerOwner;

        // The human pilot on THIS machine, in every mode. IsLocalUser covers the networked
        // path; the second clause covers the legacy non-networked single-player spawn
        // (PlayerSpawner → InitializeForSinglePlayerMode), where the Player is a plain
        // Instantiate and IsSpawned is false, so IsLocalUser reports false for a human.
        // Platform systems bind on THIS so a mode cannot escape them by spawn path.
        public bool IsLocalPilot => IsLocalUser || (!IsSpawned && !IsInitializedAsAI);
       
        IPlayer.InitializeData InitializeData;
        
        public void InitializeForSinglePlayerMode(IPlayer.InitializeData data, IVessel vessel)
        {
            InitializeData = data;
            IsInitializedAsAI = InitializeData.IsAI;
            // Single-player & legacy menu spawns default to Jade. Multiplayer overrides
            // via NetDomain (server-write) before the vessel is initialized.
            Domain = Domains.Jade;
            Name = InitializeData.PlayerName;
            AvatarId = InitializeData.AvatarId;
            InputController?.Initialize();
            ToggleInputPause(true);
            Vessel = vessel;
            RoundStats.Name = Name;
            RoundStats.Domain = Domain;
        }

        /// <summary>
        /// TODO -> A temp way to initialize in multiplayer, try for better approach.
        /// </summary>
        public void InitializeForMultiplayerMode(IVessel vessel)
        {
            // Client-side counterpart of PrepareForNewScene's stale-subscriber purge:
            // PrepareForNewScene only runs on the server, but every peer's scene
            // objects subscribed to this persistent component locally. Pair-init runs
            // exactly once per player per scene, before any of the new scene's
            // subscribers attach (HUD / monitors / scoring all subscribe at turn
            // start, and AddPlayer raises OnPlayerAdded after this method).
            if (RoundStats is RoundStats statsComponent)
            {
                statsComponent.ClearEventSubscriptions();

                // Re-base this peer's local stat mirrors on the SERVER's values. A client's
                // mirrors drift whenever something assigns a stat locally - a mode's end-of-game
                // snapshot ClientRpc is the common case - and the drift is unhealable, because a
                // later server write of the same value raises no OnValueChanged. Without this a
                // match started with every NON-HOST player still showing the previous game's
                // score; the host was fine because its setters write the mirror and the
                // NetworkVariable together. See RoundStats.SyncLocalMirrorsFromNetwork.
                statsComponent.SyncLocalMirrorsFromNetwork();
            }

            IsInitializedAsAI = NetIsAI.Value;
            Domain = NetDomain.Value;
            Name = ResolveRosterName(); // fair play T7, and unique in the match (RosterNames)
            AvatarId = NetAvatarId.Value;
            Vessel = vessel;

            // RoundStats.Domain is a LOCAL mirror of the player's domain on EVERY peer -
            // Player.NetDomain is the single networked source (RoundStats.n_Domain is retired). Set
            // it on clients too, so a client's own RoundStats.Domain is correct immediately instead
            // of via a lagging second replication.
            RoundStats.Domain = Domain;

            if (!IsServer)
                return;

            RoundStats.Name = Name;

            SetGameObjectName();
        }

        public override void OnNetworkSpawn()
        {
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-4] [Player] OnNetworkSpawn - OwnerClientId={OwnerClientId}, NetworkObjectId={NetworkObjectId}, IsOwner={IsOwner}, IsServer={IsServer}");
            base.OnNetworkSpawn();

            if (!s_spawnedPlayers.Contains(this))
                s_spawnedPlayers.Add(this);
            // A client receives the players in any order, so a namesake with a higher id may have resolved first.
            RefreshNamesakeRosterNames(this);

            // Add to game data early so ServerPlayerVesselInitializer can find us.
            gameData.Players.Add(this);
            CrewStations.GameData = gameData;

            VesselNetId = NetVesselId.Value;

            // Subscribe BEFORE writes so deferred spawn-event logic in
            // OnNetNameValueChanged / OnNetDefaultVesselTypeChanged catches
            // the first client value replication.
            NetDomain.OnValueChanged += OnNetDomainChanged;
            NetIsAI.OnValueChanged += OnNetIsAIChanged;
            NetName.OnValueChanged += OnNetNameValueChanged;
            NetDefaultVesselType.OnValueChanged += OnNetDefaultVesselTypeChanged;
            NetVesselId.OnValueChanged += OnNetVesselIdChanged;
            NetAvatarId.OnValueChanged += OnNetAvatarIdChanged;

            // --- Server writes (server-perm vars) ---
            // Domain is NOT assigned here. Humans default to Jade (the NetDomain
            // initializer); the modal lets each owner pick a real domain via
            // RequestSetDomain_ServerRpc. AI players have their domain written
            // by SpawnAIs() in ServerPlayerVesselInitializerWithAI before vessel spawn.
            if (IsServer)
            {
                NetIsAI.Value = IsInitializedAsAI;
                // An AI has no machine of its own to finish loading, so it is arena-ready by
                // construction - nothing may ever wait on one.
                if (IsInitializedAsAI) NetArenaReady.Value = true;
            }

            // --- Owner writes (owner-perm vars: NetName, NetAvatarId, NetDefaultVesselType) ---
            // Only the local human player writes profile data here.
            // AI players share the host's OwnerClientId (IsOwner=true) but must NOT
            // overwrite their names with the human's profile - the AI spawner sets their
            // names separately after spawn. IsLocalUser filters out AI via !IsInitializedAsAI.
            if (IsLocalUser)
            {
                // A spectator must never own a Player: the host declines to mint one when the
                // spectator approval payload reaches it (SpectatorSession). If one arrived
                // anyway the payload was lost on the wire, and this machine is about to be
                // spawned a vessel into a match it only meant to watch - say so, loudly.
                if (SpectatorSession.IsLocalSpectator)
                    CSDebug.LogError("[Player] A SPECTATOR was handed a Player object - the spectator " +
                                   "approval payload did not reach the host (SpectatorSession). This " +
                                   "client will be spawned as a pilot. See Docs/PartySystem/SPECTATOR.md.");

                if (playerDataService != null && playerDataService.IsInitialized
                    && playerDataService.CurrentProfile != null)
                {
                    NetName.Value = playerDataService.CurrentProfile.Identity.DisplayName;
                    NetAvatarId.Value = playerDataService.CurrentProfile.Identity.AvatarId;
                }
                else if (!string.IsNullOrEmpty(gameData.LocalPlayerDisplayName))
                {
                    NetName.Value = gameData.LocalPlayerDisplayName;
                    NetAvatarId.Value = gameData.LocalPlayerAvatarId;
                }
                else
                {
                    NetName.Value = StripPlayerNameSuffix(AuthenticationService.Instance.PlayerName);
                }

                TryWriteUgsPlayerId();

                // If profile wasn't ready when we spawned, subscribe so NetName updates
                // when the cloud profile finishes loading.
                if (playerDataService != null)
                    playerDataService.OnProfileChanged += HandleProfileLoadedAfterSpawn;

                // Only set vessel type from gameData if the client hasn't already
                // chosen a vessel via the ArcadeGameConfigureModal (which writes
                // directly to NetDefaultVesselType). This preserves per-client
                // vessel selection in multiplayer.
                if (!IsValidVesselTypeForSpawn(NetDefaultVesselType.Value))
                    NetDefaultVesselType.Value = gameData.selectedVesselClass.Value;
            }

            // --- Raise spawn event AFTER all local writes ---
            // Server: only when all required values are populated.
            //   Host player (IsOwner && IsServer): name written above → raise now.
            //   Client player (!IsOwner && IsServer): name empty → deferred to
            //   OnNetNameValueChanged when the client's name replicates.
            // Non-server: raise immediately for client-side pair resolution.
            if (IsServer)
            {
                if (!_spawnEventRaised && IsSpawnReady())
                {
                    _spawnEventRaised = true;
                    gameData.OnPlayerNetworkSpawnedUlong.Raise(OwnerClientId);
                }
            }
            else
            {
                gameData.OnPlayerNetworkSpawnedUlong.Raise(OwnerClientId);
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-4] [Player] OnNetworkSpawn DONE - Name={NetName.Value}, VesselType={NetDefaultVesselType.Value}, Domain={NetDomain.Value}, IsAI={NetIsAI.Value}, SpawnEventRaised={_spawnEventRaised}");

            InputController?.Initialize();
        }

        /// <summary>
        /// Leave the roster on DESTRUCTION as well as on despawn.
        ///
        /// <para><see cref="OnNetworkDespawn"/> is not enough on its own: it never runs for the
        /// non-networked single-player spawn path, nor when the GameObject is destroyed without
        /// a despawn. A Player left in <c>GameDataSO.Players</c> after destruction is a corpse
        /// every roster walk still visits — and those walks read <c>Vessel.Transform</c> from a
        /// per-frame objective provider, so the corpse becomes an unbounded exception storm.
        /// The handles self-heal (<c>LocalPlayer</c>, <c>Vessel</c>); the LIST needs telling,
        /// and this is the one event that always fires.</para>
        /// </summary>
        public override void OnDestroy()
        {
            // NetworkBehaviour.OnDestroy is virtual and does Netcode's own teardown; a plain
            // `void OnDestroy()` here would HIDE it and skip that cleanup.
            s_spawnedPlayers.Remove(this);
            if (gameData)
            {
                gameData.Players.Remove(this);
                gameData.ForgetLocalPlayerIfDestroyed();
            }
            base.OnDestroy();
        }

        /// <summary>
        /// Keeps <see cref="IsInitializedAsAI"/> in step with <see cref="NetIsAI"/> after the
        /// pair is initialised. A departed human is handed to the AI mid-match by flipping
        /// <c>NetIsAI</c> only (ServerPlayerVesselInitializer.ConvertPlayerToAI); without this
        /// the local flag stayed false on the server and on every client, so ready gates,
        /// HUDs, round reset and the AI pilot restart all still treated the ship as a human.
        /// </summary>
        void OnNetIsAIChanged(bool previous, bool current)
        {
            if (IsInitializedAsAI == current) return;
            IsInitializedAsAI = current;
            SetGameObjectName();
        }

        public override void OnNetworkDespawn()
        {
            _spawnEventRaised = false;
            _localStation = null;
            gameData.Players.Remove(this);

            // A pilot leaving frees its place among its namesakes. Not while the whole session is going down:
            // every player despawns then and there is no roster left to keep unique.
            s_spawnedPlayers.Remove(this);
            if (NetworkManager != null && !NetworkManager.ShutdownInProgress)
                RefreshNamesakeRosterNames(this);

            NetDomain.OnValueChanged -= OnNetDomainChanged;
            NetIsAI.OnValueChanged -= OnNetIsAIChanged;
            NetName.OnValueChanged -= OnNetNameValueChanged;
            NetDefaultVesselType.OnValueChanged -= OnNetDefaultVesselTypeChanged;
            NetVesselId.OnValueChanged -= OnNetVesselIdChanged;
            NetAvatarId.OnValueChanged -= OnNetAvatarIdChanged;

            if (playerDataService != null)
                playerDataService.OnProfileChanged -= HandleProfileLoadedAfterSpawn;

            // Drop the theme reference so the next spawn re-stashes a fresh one.
            _vesselThemeManagerData = null;
        }

        /// <summary>
        /// Fires when the cloud profile finishes loading after Player has already spawned.
        /// Updates NetName/NetAvatarId so the in-game name matches the menu username.
        /// Only the owner writes to these NetworkVariables - other clients read via replication.
        /// </summary>
        private void HandleProfileLoadedAfterSpawn(PlayerProfileData profile)
        {
            if (!IsLocalUser || profile == null) return;
            if (string.IsNullOrEmpty(profile.Identity.DisplayName)) return;

            if (NetName.Value.ToString() != profile.Identity.DisplayName)
                NetName.Value = profile.Identity.DisplayName;
            if (NetAvatarId.Value != profile.Identity.AvatarId)
                NetAvatarId.Value = profile.Identity.AvatarId;
        }


        // TODO - Unnecessary usage of two methods, can be replaced with a single method.
        public void ToggleGameObject(bool toggle) => 
            gameObject.SetActive(toggle);

        /// <summary>
        /// Re-initializes a persistent Player for a new game scene.
        /// Player NetworkObjects survive Netcode scene loads (DestroyWithScene=false)
        /// but OnNetworkSpawn() only fires once (initial creation in Auth scene).
        /// This method handles all subsequent scene transitions:
        ///   - Clears stale vessel reference (old vessel destroyed with scene)
        ///   - Updates NetworkVariables to match new game config
        ///   - Syncs local properties from NetworkVariables
        ///   - Re-registers with gameData.Players (cleared by ResetRuntimeData)
        /// Called by ServerPlayerVesselInitializer when discovering persistent Players.
        /// </summary>
        public void PrepareForNewScene()
        {
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-4] [Player] PrepareForNewScene - OwnerClientId={OwnerClientId}, NetworkObjectId={NetworkObjectId}, IsOwner={IsOwner}");
            // Clear stale references from previous scene.
            // Vessels have destroyWithScene=true and are already destroyed.
            Vessel = null;
            IsActive = false;
            VesselNetId = 0;

            // Sever stale per-stats event subscriptions left by the previous scene
            // BEFORE Cleanup() writes zeros - otherwise the zeroing setters raise
            // into destroyed subscribers (a mid-turn exit skips their turn-end
            // cleanup, and their teardown unsubscribes via RoundStatsList, which
            // ResetRuntimeData already cleared). See Docs/ScoringSystem/BUGS.md B15.
            if (RoundStats is RoundStats statsComponent)
                statsComponent.ClearEventSubscriptions();

            // Reset gameplay stats from previous game.
            // Cleanup() zeroes all stats via property setters, which also
            // update NetworkVariables on the server. Name/Domain are re-set below.
            RoundStats.Cleanup();

            // Reset input state (joystick positions, throttle, flags).
            InputStatus?.ResetForReplay();

            // Update owner-writable NetworkVariables to match new game config.
            // Always overwrite vessel type so the menu autopilot uses the configured
            // menuVesselClass (e.g. Squirrel) rather than retaining the game vessel.
            // When launching a new game, ArcadeGameConfigureModal.SyncLocalPlayerVesselType()
            // writes the chosen vessel back to NetDefaultVesselType.
            if (IsOwner)
                NetDefaultVesselType.Value = gameData.selectedVesselClass.Value;

            // Refresh NetName/NetAvatarId from the now-loaded profile.
            // OnNetworkSpawn may have run in the Auth scene before the cloud profile
            // finished loading, leaving NetName = UGS default (e.g. "CuteAwakingLightbulb").
            // By the time we enter a game scene, PlayerDataService is initialized and
            // CurrentProfile holds the menu display name (e.g. "dragon").
            if (IsLocalUser && playerDataService != null && playerDataService.IsInitialized
                && playerDataService.CurrentProfile != null)
            {
                var profile = playerDataService.CurrentProfile;
                if (!string.IsNullOrEmpty(profile.Identity.DisplayName) && NetName.Value.ToString() != profile.Identity.DisplayName)
                    NetName.Value = profile.Identity.DisplayName;
                if (NetAvatarId.Value != profile.Identity.AvatarId)
                    NetAvatarId.Value = profile.Identity.AvatarId;
            }

            // Reset server-writable NetworkVariables.
            if (IsServer)
            {
                NetVesselId.Value = 0;
                // A stale true would let the next match's connecting panel release before that
                // machine had laid a prism - the panel's whole job, skipped, with nothing to
                // show for it. AI carry it true because they have no machine to wait for.
                NetArenaReady.Value = IsInitializedAsAI;
                // Nobody is watching the match that has not started yet. The watch book is
                // re-applied by the new scene's initializer as each viewer re-reports.
                NetSpectatorCount.Value = 0;
                // Last match's rematch votes are not this match's. A stale true would show a
                // face on the next scoreboard for a press nobody made.
                NetRematchVote.Value = false;

                // Same argument one round further on: a hub that opened with last round's READY
                // presses still set would count everybody ready before anyone had looked at the
                // screen, snap the countdown to three seconds and launch. The ticket is cleared
                // with it - the round it described is the one now loading, so by the time anyone
                // reads it again it is a stale answer to a question about the NEXT round.
                NetMaelstromReady.Value = false;
                NetMaelstromRound.Value = MaelstromRoundTicket.None;
                if (_standInSurvivesNextLoad) _standInSurvivesNextLoad = false; // a stand-in lasts ONE round
                else NetMaelstromStandIn.Value = false;
                NetArenaHullClaim.Value = VesselClassType.Random;
                // The lobby crew pick survives (it is the next match's seating); only its use in this scene is new.
                _crewApplied = false;
                _crewTryUntil = 0f;
                // The ROSTER deliberately survives: it is the tournament's, not the round's, and
                // clearing it here would blank every client's field list on the way into a game
                // and again on the way back out - which is the bug this channel exists to fix.
                // It is cleared with the tournament, by MaelstromDataSO.ResetRuntime.
            }

            // Force-sync local properties from NetworkVariables.
            // OnValueChanged callbacks only fire on actual changes;
            // if a value happens to be the same, the local property
            // would remain stale without this explicit sync.
            Domain = NetDomain.Value;
            Name = ResolveRosterName(); // fair play T7, and unique in the match (RosterNames)
            AvatarId = NetAvatarId.Value;

            // Re-register with gameData (cleared by ResetRuntimeData during scene transition)
            if (!gameData.Players.Contains(this))
                gameData.Players.Add(this);
        }

        public void DestroyPlayer()
        {
            if (IsSpawned)
            {
                if (IsServer)
                    NetworkObject.Despawn(true);
                return;
            }
            Destroy(gameObject);
        }

        public void StartPlayer()
        {
            // Vessel can be null on non-host clients when a ClientRpc (e.g. countdown end)
            // arrives before ClientPlayerVesselInitializer has resolved the player-vessel pair.
            // Same transient Netcode state handled by ResetForPlay() below.
            if (Vessel == null)
            {
                CSDebug.LogWarning($"[Player] StartPlayer called on '{Name}' (NetObjId={NetworkObjectId}) " +
                                 "but Vessel is null - vessel pair not yet initialized. Skipping.");
                return;
            }

            ToggleActive(true);
            Vessel.StartVessel();
            ToggleInputIdle(false);

            if (IsNetworkClient)
                return;

            if (IsInitializedAsAI)
            {
                ToggleAIPilot(true);
                ToggleInputPause(true);
            }
            else
                ToggleInputPause(false);
        }
        

        public void ResetForPlay()
        {
            // Vessel can be null for persistent Players between scene transitions
            // (old vessel destroyed with scene, new vessel not yet spawned).
            Vessel?.ResetForPlay();
            ToggleActive(false);

            if (IsNetworkClient)
                return;

            if (IsInitializedAsAI && Vessel != null)
                ToggleAIPilot(false);

            InputStatus?.ResetForReplay();
        }

        public void ChangeVessel(IVessel vessel) =>
            Vessel = vessel;

        void ToggleActive(bool active) =>
            IsActive = active;

        void ToggleAIPilot(bool toggle) => 
            Vessel.ToggleAIPilot(toggle);
        
        void ToggleInputPause(bool toggle) => 
            InputController?.SetPause(toggle);

        void ToggleInputIdle(bool toggle) =>
            InputController?.SetIdle(toggle);
        
        /// <summary>
        /// SERVER: a human moved off the domain they pressed Start on (<see cref="GameDataSO.LaunchDomains"/>) is the
        /// defect of a pilot reaching a match on a domain the panel never showed them on (Yash, 2026-12-13, Slingshot:
        /// shown on Ruby, flew Gold). The server runs this inside the write, so the stack names the writer. Once per
        /// pilot per launch, and only from Start until the turn runs; the spawn seats them back where they launched
        /// either way.
        /// </summary>
        void ReportMoveOffLaunchDomain(Domains newValue)
        {
            // A human is a client's PLAYER OBJECT. A bot shares the host's client id and is written its domain before
            // its NetIsAI flag, so only the player-object test keeps a bot's first domain from reading as the host's move.
            // Only before the turn runs: once the match is under way a domain change is the mode's own (a toy that
            // recolours its pilot), not the launch losing the pick.
            if (!IsServer || !NetworkObject || !NetworkObject.IsPlayerObject || IsInitializedAsAI || NetIsAI.Value ||
                gameData == null || gameData.IsTurnRunning) return;
            var launch = gameData.LaunchDomains;
            if (!launch.Disagrees(OwnerClientId, newValue, out var held) || !launch.ShouldReport(OwnerClientId)) return;
            CSDebug.LogError($"[ArcadeLaunch] {NetName.Value} pressed Start on {held} and was moved to {newValue} by:\n" +
                             System.Environment.StackTrace);
        }

        void OnNetDomainChanged(Domains previousValue, Domains newValue)
        {
            Domain = newValue;
            ReportMoveOffLaunchDomain(newValue);

            // RoundStats.Domain is a LOCAL mirror derived from Player.NetDomain - the single
            // authoritative networked domain source (RoundStats.n_Domain is retired). Update it on
            // EVERY peer here so all consumers (scoreboards, end-game, GameToastAPI colorers) stay
            // correct across initial picks, modal re-picks, and rerolls, without a second
            // RoundStats-level replication that could lag behind.
            if (_roundStats)
                _roundStats.Domain = newValue;

            // (b) Repaint the vessel materials. Skipped pre-spawn (no themeManagerData
            // stashed yet) and on Players whose vessel is null between scene transitions.
            //
            // Vessel is an IVessel - an INTERFACE reference - so `Vessel != null` cannot see a
            // DESTROYED vessel: Unity's fake-null operator only runs through UnityEngine.Object-
            // typed references. A domain pick landing mid-vessel-swap (the modal's tiles are
            // interactive while a preview swaps hulls) therefore repainted a destroyed
            // VesselController from inside the NetworkVariable callback - the
            // MissingReferenceException with no obvious owner. Route the aliveness test through
            // the object type explicitly.
            if (Vessel is UnityEngine.Object vesselObject && vesselObject &&
                _vesselThemeManagerData != null)
                ShipHelper.SetShipProperties(_vesselThemeManagerData, Vessel);
        }
        
        // Every Player spawned on this machine, for the namesake check. GameDataSO.Players is not used: it is
        // cleared on scene transitions and refilled one player at a time, so it can miss a namesake.
        static readonly List<Player> s_spawnedPlayers = new();

        /// <summary>Every Player spawned on this machine (may hold a destroyed entry until the next prune: check it).
        /// Read this instead of searching the scene for players.</summary>
        public static IReadOnlyList<Player> Spawned => s_spawnedPlayers;
        static readonly List<(ulong networkObjectId, string displayName)> s_namesakeScratch = new();

        /// <summary>
        /// This pilot's name for the roster: the display name, made unique among the spawned players by
        /// <see cref="RosterNames"/>. Every machine reaches the same answer from the replicated names and ids.
        /// </summary>
        string ResolveRosterName()
        {
            string display = DisplayNameValidator.ForDisplay(NetName.Value.ToString());
            if (!IsSpawned || string.IsNullOrEmpty(display)) return display;

            s_namesakeScratch.Clear();
            for (int i = s_spawnedPlayers.Count - 1; i >= 0; i--)
            {
                var other = s_spawnedPlayers[i];
                if (!other) { s_spawnedPlayers.RemoveAt(i); continue; }
                if (ReferenceEquals(other, this) || !other.IsSpawned) continue;
                s_namesakeScratch.Add((other.NetworkObjectId,
                    DisplayNameValidator.ForDisplay(other.NetName.Value.ToString())));
            }

            return RosterNames.Compose(display,
                RosterNames.NamesakesBefore(NetworkObjectId, display, s_namesakeScratch),
                gameData ? gameData.DuplicatePlayerNameTemplate : null);
        }

        /// <summary>Re-resolve every other spawned pilot's roster name after <paramref name="changed"/> arrived, renamed or left.</summary>
        static void RefreshNamesakeRosterNames(Player changed)
        {
            for (int i = s_spawnedPlayers.Count - 1; i >= 0; i--)
            {
                var other = s_spawnedPlayers[i];
                if (!other || ReferenceEquals(other, changed) || !other.IsSpawned) continue;

                string resolved = other.ResolveRosterName();
                if (resolved == other.Name) continue;

                other.Name = resolved;
                if (other.TryGetComponent<RoundStats>(out var otherStats))
                    otherStats.Name = resolved;
            }
        }

        void OnNetNameValueChanged(FixedString128Bytes previousValue, FixedString128Bytes newValue)
        {
            Name = ResolveRosterName(); // fair play T7, and unique in the match (RosterNames)

            // Keep the RoundStats identity mirror live. A mid-session rename
            // (menu profile edit -> HandleProfileLoadedAfterSpawn on the owner)
            // replicates NetName to every peer and lands here; without this the
            // scoreboard/HUD identity stays stale until the next scene's
            // pair-init re-sync (InitializeForMultiplayerMode). On the server
            // the setter also replicates RoundStats.n_Name to all peers;
            // on clients it refreshes the local mirror. TryGetComponent (not the
            // GetOrAdd-backed property) so this never adds a NetworkBehaviour to
            // an already-spawned NetworkObject.
            if (TryGetComponent<RoundStats>(out var stats))
                stats.Name = Name;

            // This name arriving or changing can move a same-named pilot's place among its namesakes.
            RefreshNamesakeRosterNames(this);

            TryRaiseDeferredSpawnEvent();
        }

        /// <summary>
        /// Server asks this player to adopt <paramref name="type"/> as its vessel class.
        /// <see cref="NetDefaultVesselType"/> is OWNER-write, so the server cannot set it for a
        /// remote client - it targets the owner with an RPC and the owner performs the write.
        /// Used by <c>ServerPlayerVesselInitializer.ResolveSpawnVesselType</c> so a mode-clamped
        /// hull and the replicated variable can never disagree.
        /// </summary>
        public void ServerForceVesselType(VesselClassType type)
        {
            if (!IsServer) return;

            if (IsOwner)                       // the host's own player - write directly
            {
                if (NetDefaultVesselType.Value != type) NetDefaultVesselType.Value = type;
                return;
            }

            ForceVesselType_ClientRpc(type, new ClientRpcParams
            {
                Send = new ClientRpcSendParams { TargetClientIds = new[] { OwnerClientId } }
            });
        }

        [ClientRpc]
        void ForceVesselType_ClientRpc(VesselClassType type, ClientRpcParams _ = default)
        {
            if (!IsOwner) return;              // only the owner may write an owner-write variable
            if (NetDefaultVesselType.Value != type) NetDefaultVesselType.Value = type;
        }

        void OnNetDefaultVesselTypeChanged(VesselClassType previousValue, VesselClassType newValue)
        {
            TryRaiseDeferredSpawnEvent();
        }

        /// <summary>
        /// Server-only: allow the spawn event to be raised AGAIN for this player, because the
        /// spawner consumed the first one and could not act on it.
        ///
        /// <para><b>This is what makes "will retry on deferred event" true.</b> The latch below is
        /// one-shot, and the sequence that needs a retry is precisely the one that has already
        /// spent it: the event fires, <c>ServerPlayerVesselInitializer</c> waits ~2s for the
        /// owner-written NetName / vessel type to replicate, gives up, drops the player from its
        /// processed set and returns trusting a deferred re-raise - which the latch had made
        /// impossible. Nothing then spawned a vessel for that player, so the joining client's
        /// <c>OnClientReady</c> never fired and its join watchdog bounced it back to its own menu
        /// after 30s, with the host meanwhile SEEING the player object perfectly well. It is
        /// latency-shaped: on a LAN the values land inside the 2s window and this never fires.</para>
        ///
        /// <para>Re-arming rather than removing the latch keeps the property that matters - the
        /// event is raised once per READY transition, never repeatedly - while letting the one
        /// caller who knows the event was wasted ask for another.</para>
        /// </summary>
        public void ReArmDeferredSpawnEvent()
        {
            if (!IsServer) return;
            _spawnEventRaised = false;

            // The values may ALREADY be complete by the time the spawner gives up (they can land
            // during its own retry loop), in which case there is no future replication callback
            // to ride and re-arming alone would strand the player forever.
            TryRaiseDeferredSpawnEvent();
        }

        /// <summary>
        /// Server-only: when a remote client's owner-written values (name, vessel type)
        /// replicate, check if we can now raise the spawn event that was deferred
        /// in OnNetworkSpawn because the owner block was skipped.
        /// </summary>
        void TryRaiseDeferredSpawnEvent()
        {
            if (IsServer && !_spawnEventRaised && IsSpawnReady())
            {
                _spawnEventRaised = true;
                gameData.OnPlayerNetworkSpawnedUlong.Raise(OwnerClientId);
            }
        }

        void OnNetVesselIdChanged(ulong previousValue, ulong newValue)
        {
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[PLAYER] OnNetVesselIdChanged '{Name}' - prev={previousValue}, new={newValue}, IsServer={IsServer}, IsOwner={IsOwner}");
            VesselNetId = newValue;
            if (newValue == 0)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[PLAYER] Clearing Vessel+IsActive on '{Name}' (was VesselId={previousValue})");
                Vessel = null;
                IsActive = false;
            }
        }

        void OnNetAvatarIdChanged(int previousValue, int newValue) =>
            AvatarId = newValue;
        
        bool IsSpawnReady() =>
            IsValidVesselTypeForSpawn(NetDefaultVesselType.Value)
            && !string.IsNullOrEmpty(NetName.Value.ToString());

        /// <summary>
        /// Returns true if the vessel type is a concrete, spawnable vessel
        /// (not Random, Any, or the default enum value).
        /// </summary>
        static bool IsValidVesselTypeForSpawn(VesselClassType type) =>
            type != VesselClassType.Random && type != VesselClassType.Any;

        void SetGameObjectName()
        {
            string playerName;
            if (IsInitializedAsAI)
                playerName = "AI";
            else
                playerName = "Player_" + OwnerClientId;
            gameObject.name = playerName;
        }

        /// <summary>
        /// Strips the "#XXXX" suffix that Unity Authentication appends to PlayerName.
        /// e.g. "MyName#1234" → "MyName"
        /// </summary>
        static string StripPlayerNameSuffix(string ugsName)
        {
            if (string.IsNullOrEmpty(ugsName)) return ugsName;
            int hashIndex = ugsName.LastIndexOf('#');
            return hashIndex > 0 ? ugsName.Substring(0, hashIndex) : ugsName;
        }
    }
}
