using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Lightweight NetworkBehaviour that relays arcade game configuration UI state
    /// between host and clients. The host configures PC + DC + intensity privately
    /// on Screen 1 (ConfigurationDetailView). When the host clicks "Confirm
    /// Configuration", the server commits DC into shared game state, resets every
    /// human's NetDomain to Jade, and broadcasts a single ClientRpc to open the
    /// modal directly at GameDetailView on every client.
    ///
    /// Each player (host and clients) then independently selects their domain and
    /// vessel from GameDetailView, then presses Start to confirm. Once all human
    /// players have confirmed, the host automatically launches the game.
    ///
    /// Place on a scene-level GameObject in Menu_Main alongside the existing
    /// ServerPlayerVesselInitializer hierarchy.
    ///
    /// <para>
    /// <b>The open lobby is replicated STATE, not a one-shot message.</b> Open / close /
    /// intensity / roster used to travel as ClientRpcs, and a ClientRpc reaches exactly the
    /// clients that are synchronized at the instant it is sent: a guest still inside Netcode
    /// scene synchronization when the host opened a card had the RPC deferred and then dropped
    /// (the "[Deferred OnSpawn]" lines in a joiner's log), and a guest who joined AFTER the
    /// host opened a card was never told at all - so the client sat on the lava lamp while the
    /// host looked at a lobby, and "come out of the card and click it again" was the only way
    /// to reach them. <see cref="LobbySnapshot"/> in a server-written NetworkVariable is the
    /// whole answer: every peer holds the current lobby, a late joiner receives it with the
    /// spawn and applies it in <see cref="OnNetworkSpawn"/>, and the C# events this class has
    /// always raised are now DERIVED by diffing the previous value against the new one, so the
    /// modal did not have to change. The ready-up count stays an RPC - it is a transient
    /// acknowledgement, not a fact a late joiner needs to catch up on.
    /// </para>
    /// </summary>
    public class ArcadeConfigSyncManager : NetworkBehaviour
    {
        /// <summary>
        /// Scene-unique resolution handle. This lives on the network-spawned "Game" object in
        /// Menu_Main, and the arcade card grid needs to reach it from a prefab that cannot carry
        /// a scene reference. Resolution ONLY - every notification still travels as one of the
        /// C# events below, matching the rest of this class, rather than through a static.
        /// </summary>
        public static ArcadeConfigSyncManager Instance { get; private set; }

        [Inject] GameDataSO gameData;

        [Inject] SO_GameList gameList;

        /// <summary>
        /// One party member's standing request to play a game mode - the arcade card chip.
        /// The avatar id travels WITH the pick rather than being looked up per peer, because a
        /// pick can arrive before that member's Player object has replicated its NetAvatarId and
        /// a chip that renders blank for a second reads as a bug.
        /// </summary>
        public struct ArcadeGamePick : INetworkSerializable, System.IEquatable<ArcadeGamePick>
        {
            public ulong ClientId;
            public int GameMode;
            public int AvatarId;

            public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
            {
                serializer.SerializeValue(ref ClientId);
                serializer.SerializeValue(ref GameMode);
                serializer.SerializeValue(ref AvatarId);
            }

            public bool Equals(ArcadeGamePick other) =>
                ClientId == other.ClientId && GameMode == other.GameMode && AvatarId == other.AvatarId;
        }

        NetworkList<ArcadeGamePick> _gamePicks;

        /// <summary>
        /// Raised on every peer whenever the set of standing game picks changes. The arcade grid
        /// redraws its chips from <see cref="GamePicks"/>.
        /// </summary>
        public event System.Action OnGamePicksChanged;

        /// <summary>Every party member's standing pick. Empty outside a party.</summary>
        public IReadOnlyList<ArcadeGamePick> GamePicks => _gamePicksView;
        readonly List<ArcadeGamePick> _gamePicksView = new();

        /// <summary>
        /// The host's open lobby as one value: which card, at what intensity, how many seats,
        /// how many domains, and which domains the host has placed an AI on. <c>Generation</c>
        /// climbs on every OPEN so a close-and-reopen of the same card still reads as a new
        /// open on a peer that never saw the close. AI placements ride as eight fixed slots
        /// rather than an array so the struct stays unmanaged (a NetworkVariable compares and
        /// copies it by value): a match seats at most <c>ArcadeGameConfigureModal.MaxArenaSeats</c>
        /// (6, an arena card; every other card stops at <c>MaxMatchSeats</c>, 4), and one of those
        /// is always the host, so six slots is one more than can ever be used. Eight since 2026-11-17, when every
        /// game opened to nine vessels (Garrett: at most three a team, Docs/ArcadeRestructure/PLAN.md): one host and
        /// eight AI. It was four until
        /// the arena went to six seats - and a fifth placement was then TRUNCATED here, so the
        /// guests' roster silently disagreed with the host's.
        /// </summary>
        public struct LobbySnapshot : INetworkSerializable, System.IEquatable<LobbySnapshot>
        {
            public const int MaxAiSlots = 8;

            public int  Generation;
            public bool IsOpen;
            public int  GameMode;
            public int  Intensity;
            public int  PlayerCount;
            public int  MaxPlayers;
            public int  DomainCount;
            /// <summary>
            /// How many HUMANS the host counts in the party. Replicated because the two peers
            /// answer it from different sources otherwise - the host off Netcode's connected
            /// clients (ground truth) and a guest off <c>HostConnectionDataSO.PartyMembers</c>,
            /// a presence-lobby list polled every 3s that a guest frequently sees as 1. The
            /// roster derives its AI seat count as <c>PlayerCount - humans</c>, so a guest that
            /// under-counts humans draws phantom AI avatars nobody ever spawns.
            /// </summary>
            public int  HumanCount;
            /// <summary>
            /// How well the AI flies (<c>CosmicShore.Data.AIDifficulty</c> as an int), the host's
            /// pick on the launch panel. Replicated so a guest's panel shows the bots it is about
            /// to race, and an int (not the enum) so the struct stays a plain value every
            /// reflection test can mutate. 0 = unset; readers resolve it through
            /// <c>AIDifficultyRules.Resolve</c>.
            /// </summary>
            public int  AIDifficulty;
            public int  AiCount;
            public int  Ai0, Ai1, Ai2, Ai3, Ai4, Ai5, Ai6, Ai7;
            /// <summary>The hull picked for each placed AI (VesselClassType as int; 0 = Random,
            /// no pick), parallel to the domain slots - so every peer's chips show the hull a
            /// teammate picked for an ally.</summary>
            public int  AiV0, AiV1, AiV2, AiV3, AiV4, AiV5, AiV6, AiV7;
            /// <summary>Each placed AI's own difficulty (<c>CosmicShore.Data.AIDifficulty</c> as int; 0 = none of its
            /// own, it flies <see cref="AIDifficulty"/>), parallel to the domain slots - so every peer's pedestals
            /// show the level each bot will race at. Protocol version 19.</summary>
            public int  AiD0, AiD1, AiD2, AiD3, AiD4, AiD5, AiD6, AiD7;
            /// <summary>How an ARENA card's seats get their hulls (<c>CosmicShore.Data.VesselSelectionMode</c> as an
            /// int; 0 = unset, read as Pick through <c>VesselSelectionRules.Resolve</c>). The host's pick on the
            /// Vessels row, which replaced the arena cards' intensity row. Protocol version 27.</summary>
            public int  VesselSelection;
            /// <summary>The draft's turn: 0 while no draft is running, 1..N the turn being picked, -1 once every seat
            /// has a hull. Only meaningful while <see cref="VesselSelection"/> is Draft.</summary>
            public int  DraftTurn;
            /// <summary>Whose turn it is: an AI seat (<see cref="DraftAiOrdinal"/>) or a human (<see cref="DraftClient"/>).</summary>
            public bool DraftSeatIsAi;
            /// <summary>The client id of the human whose turn it is.</summary>
            public ulong DraftClient;
            /// <summary>The placed-AI ordinal whose turn it is.</summary>
            public int  DraftAiOrdinal;
            /// <summary>Server time (<c>NetworkManager.ServerTime.Time</c>) at which the turn runs out and the seat is
            /// given a random free hull.</summary>
            public double DraftTurnEndsAt;
            /// <summary>The Maelstrom's game set (<c>CosmicShore.Data.MaelstromGameSet</c> as an int), the host's pick on
            /// the Games row. Only meaningful on the Maelstrom card. Protocol version 42.</summary>
            public int  MaelstromGameSet;
            /// <summary>The intensity the host dealt <see cref="MaelstromGameSet"/> at, 1..4; 0 while nothing is dealt.</summary>
            public int  MaelstromDealIntensity;
            /// <summary>The host's dealt games as a mask over <c>MaelstromDataSO.GameQueue</c> positions: 0-63 here,
            /// 64-127 in <see cref="MaelstromDealtHi"/> (<c>MaelstromGameSets.ToMask</c>). The games themselves travel,
            /// not a seed, so every guest lists exactly what the host will draw from.</summary>
            public ulong MaelstromDealtLo;
            /// <summary>Queue positions 64-127 of the host's dealt games.</summary>
            public ulong MaelstromDealtHi;
            /// <summary>The domain the host's weekly challenge flies (<c>Domains</c> as an int), 0 on an ordinary card.
            /// Every guest is held to it, as the host is. Protocol version 60.</summary>
            public int  ChallengeDomain;

            /// <summary>True once the host has dealt a Maelstrom set into this lobby.</summary>
            public bool HasMaelstromDeal => MaelstromDealIntensity > 0;

            /// <summary>True while a draft turn is being picked.</summary>
            public bool DraftRunning => DraftTurn > 0;

            public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
            {
                serializer.SerializeValue(ref Generation);
                serializer.SerializeValue(ref IsOpen);
                serializer.SerializeValue(ref GameMode);
                serializer.SerializeValue(ref Intensity);
                serializer.SerializeValue(ref PlayerCount);
                serializer.SerializeValue(ref MaxPlayers);
                serializer.SerializeValue(ref DomainCount);
                serializer.SerializeValue(ref HumanCount);
                serializer.SerializeValue(ref AIDifficulty);
                serializer.SerializeValue(ref AiCount);
                serializer.SerializeValue(ref Ai0);
                serializer.SerializeValue(ref Ai1);
                serializer.SerializeValue(ref Ai2);
                serializer.SerializeValue(ref Ai3);
                serializer.SerializeValue(ref Ai4);
                serializer.SerializeValue(ref Ai5);
                serializer.SerializeValue(ref Ai6);
                serializer.SerializeValue(ref Ai7);
                serializer.SerializeValue(ref AiV0);
                serializer.SerializeValue(ref AiV1);
                serializer.SerializeValue(ref AiV2);
                serializer.SerializeValue(ref AiV3);
                serializer.SerializeValue(ref AiV4);
                serializer.SerializeValue(ref AiV5);
                serializer.SerializeValue(ref AiV6);
                serializer.SerializeValue(ref AiV7);
                serializer.SerializeValue(ref AiD0);
                serializer.SerializeValue(ref AiD1);
                serializer.SerializeValue(ref AiD2);
                serializer.SerializeValue(ref AiD3);
                serializer.SerializeValue(ref AiD4);
                serializer.SerializeValue(ref AiD5);
                serializer.SerializeValue(ref AiD6);
                serializer.SerializeValue(ref AiD7);
                serializer.SerializeValue(ref VesselSelection);
                serializer.SerializeValue(ref DraftTurn);
                serializer.SerializeValue(ref DraftSeatIsAi);
                serializer.SerializeValue(ref DraftClient);
                serializer.SerializeValue(ref DraftAiOrdinal);
                serializer.SerializeValue(ref DraftTurnEndsAt);
                serializer.SerializeValue(ref MaelstromGameSet);
                serializer.SerializeValue(ref MaelstromDealIntensity);
                serializer.SerializeValue(ref MaelstromDealtLo);
                serializer.SerializeValue(ref MaelstromDealtHi);
                serializer.SerializeValue(ref ChallengeDomain);
            }

            public bool Equals(LobbySnapshot o) =>
                Generation == o.Generation && IsOpen == o.IsOpen && GameMode == o.GameMode &&
                Intensity == o.Intensity && PlayerCount == o.PlayerCount && MaxPlayers == o.MaxPlayers &&
                DomainCount == o.DomainCount && HumanCount == o.HumanCount &&
                AIDifficulty == o.AIDifficulty && ChallengeDomain == o.ChallengeDomain && SameAi(o) && SameSelection(o) && SameMaelstromDeal(o);

            /// <summary>The Maelstrom's game set and dealt games are the same on both.</summary>
            public bool SameMaelstromDeal(LobbySnapshot o) =>
                MaelstromGameSet == o.MaelstromGameSet && MaelstromDealIntensity == o.MaelstromDealIntensity &&
                MaelstromDealtLo == o.MaelstromDealtLo && MaelstromDealtHi == o.MaelstromDealtHi;

            /// <summary>The Vessels row and the draft's turn are the same on both.</summary>
            public bool SameSelection(LobbySnapshot o) =>
                VesselSelection == o.VesselSelection && DraftTurn == o.DraftTurn && DraftSeatIsAi == o.DraftSeatIsAi &&
                DraftClient == o.DraftClient && DraftAiOrdinal == o.DraftAiOrdinal &&
                DraftTurnEndsAt.Equals(o.DraftTurnEndsAt);

            public bool SameAi(LobbySnapshot o) =>
                AiCount == o.AiCount && Ai0 == o.Ai0 && Ai1 == o.Ai1 && Ai2 == o.Ai2 && Ai3 == o.Ai3 &&
                Ai4 == o.Ai4 && Ai5 == o.Ai5 && Ai6 == o.Ai6 && Ai7 == o.Ai7 &&
                AiV0 == o.AiV0 && AiV1 == o.AiV1 && AiV2 == o.AiV2 && AiV3 == o.AiV3 &&
                AiV4 == o.AiV4 && AiV5 == o.AiV5 && AiV6 == o.AiV6 && AiV7 == o.AiV7 &&
                AiD0 == o.AiD0 && AiD1 == o.AiD1 && AiD2 == o.AiD2 && AiD3 == o.AiD3 &&
                AiD4 == o.AiD4 && AiD5 == o.AiD5 && AiD6 == o.AiD6 && AiD7 == o.AiD7;

            /// <summary>One-line summary for logs and the multiplayer debug overlay.</summary>
            public override string ToString() =>
                $"gen={Generation} open={IsOpen} mode={GameMode} pc={PlayerCount} humans={HumanCount} " +
                $"domains={DomainCount} ai={AiCount}[{string.Join(",", PlacedAiDomains())}]";

            /// <summary>The placed AI domains as the modal consumes them (Domains as ints, placement order).</summary>
            public int[] PlacedAiDomains()
            {
                int n = Mathf.Clamp(AiCount, 0, MaxAiSlots);
                var result = new int[n];
                for (int i = 0; i < n; i++) result[i] = Slot(i);
                return result;
            }

            public void SetPlacedAiDomains(int[] placed)
            {
                int n = placed == null ? 0 : Mathf.Min(placed.Length, MaxAiSlots);
                if (placed != null && placed.Length > MaxAiSlots)
                    CSDebug.LogWarning($"[ArcadeConfigSync] {placed.Length} placed AI exceed the {MaxAiSlots} replicated slots - truncating.");
                AiCount = n;
                Ai0 = n > 0 ? placed[0] : 0;
                Ai1 = n > 1 ? placed[1] : 0;
                Ai2 = n > 2 ? placed[2] : 0;
                Ai3 = n > 3 ? placed[3] : 0;
                Ai4 = n > 4 ? placed[4] : 0;
                Ai5 = n > 5 ? placed[5] : 0;
                Ai6 = n > 6 ? placed[6] : 0;
                Ai7 = n > 7 ? placed[7] : 0;
            }

            int Slot(int i) => i switch { 0 => Ai0, 1 => Ai1, 2 => Ai2, 3 => Ai3, 4 => Ai4, 5 => Ai5, 6 => Ai6, _ => Ai7 };

            /// <summary>The ally-hull picks, one per placed AI (VesselClassType as ints).</summary>
            public int[] PlacedAiVessels()
            {
                int n = Mathf.Clamp(AiCount, 0, MaxAiSlots);
                var result = new int[n];
                for (int i = 0; i < n; i++) result[i] = VesselSlot(i);
                return result;
            }

            /// <summary>Write the ally-hull picks. Entries past <c>AiCount</c> are ignored when
            /// read; a short or null array leaves the rest at Random (0).</summary>
            public void SetPlacedAiVessels(int[] vessels)
            {
                int n = vessels == null ? 0 : Mathf.Min(vessels.Length, MaxAiSlots);
                AiV0 = n > 0 ? vessels[0] : 0;
                AiV1 = n > 1 ? vessels[1] : 0;
                AiV2 = n > 2 ? vessels[2] : 0;
                AiV3 = n > 3 ? vessels[3] : 0;
                AiV4 = n > 4 ? vessels[4] : 0;
                AiV5 = n > 5 ? vessels[5] : 0;
                AiV6 = n > 6 ? vessels[6] : 0;
                AiV7 = n > 7 ? vessels[7] : 0;
            }

            int VesselSlot(int i) => i switch { 0 => AiV0, 1 => AiV1, 2 => AiV2, 3 => AiV3, 4 => AiV4, 5 => AiV5, 6 => AiV6, _ => AiV7 };

            /// <summary>Each placed AI's own difficulty (AIDifficulty as ints, 0 = the card's).</summary>
            public int[] PlacedAiDifficulties()
            {
                int n = Mathf.Clamp(AiCount, 0, MaxAiSlots);
                var result = new int[n];
                for (int i = 0; i < n; i++) result[i] = DifficultySlot(i);
                return result;
            }

            /// <summary>Write the per-AI difficulties. Entries past <c>AiCount</c> are ignored when read; a short or
            /// null array leaves the rest at 0 (the card's difficulty).</summary>
            public void SetPlacedAiDifficulties(int[] difficulties)
            {
                int n = difficulties == null ? 0 : Mathf.Min(difficulties.Length, MaxAiSlots);
                AiD0 = n > 0 ? difficulties[0] : 0;
                AiD1 = n > 1 ? difficulties[1] : 0;
                AiD2 = n > 2 ? difficulties[2] : 0;
                AiD3 = n > 3 ? difficulties[3] : 0;
                AiD4 = n > 4 ? difficulties[4] : 0;
                AiD5 = n > 5 ? difficulties[5] : 0;
                AiD6 = n > 6 ? difficulties[6] : 0;
                AiD7 = n > 7 ? difficulties[7] : 0;
            }

            int DifficultySlot(int i) => i switch { 0 => AiD0, 1 => AiD1, 2 => AiD2, 3 => AiD3, 4 => AiD4, 5 => AiD5, 6 => AiD6, _ => AiD7 };
        }

        /// <summary>Server-written; every peer reads. See the class summary for why this is state.</summary>
        readonly NetworkVariable<LobbySnapshot> _lobby = new(
            default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);

        /// <summary>The lobby as this peer currently sees it. <c>IsOpen</c> false outside a lobby.</summary>
        public LobbySnapshot CurrentLobby => _lobby.Value;

        readonly HashSet<ulong> _readyClients = new();

        /// <summary>
        /// The human head-count the host committed with. The LIVE expectation is
        /// <see cref="ExpectedHumanCount"/>: a guest who joins the party after the host opened
        /// the card is a human whose ready press the launch must wait for, and one who leaves
        /// must stop being waited on - so the count is read off the connected clients at every
        /// check rather than frozen at commit.
        /// </summary>
        int _committedHumanCount;

        int ExpectedHumanCount
        {
            get
            {
                var nm = NetworkManager.Singleton;
                int connected = SpectatorSession.CountHumanClients(nm);
                return Mathf.Max(_committedHumanCount, connected);
            }
        }

        // Server-side single-shot guard. Host spam-clicking the Confirm button on
        // Screen 1 must not re-broadcast the open RPC, re-write gameData, or
        // re-reset NetDomains (which would silently yank a client's just-made
        // domain pick back to Jade). Reset on modal close so the next session
        // can commit fresh.
        bool _isCommitted;

        /// <summary>
        /// Raised on clients when the host commits configuration (Screen 1 → Screen 2).
        /// Args: gameMode, intensity, playerCount, maxPlayers, domainCount
        /// </summary>
        public event System.Action<int, int, int, int, int> OnConfigOpenedOnClient;

        /// <summary>
        /// Raised on all clients when the host closes/cancels the config modal.
        /// </summary>
        public event System.Action OnConfigClosedOnClient;

        /// <summary>
        /// Raised on all instances (host + clients) when a player confirms ready.
        /// Args: readyCount, totalExpected
        /// </summary>
        public event System.Action<int, int> OnPlayerReadyCountChanged;

        /// <summary>
        /// Raised on all instances when every human player has confirmed ready.
        /// The host uses this to auto-launch the game.
        /// </summary>
        public event System.Action OnAllPlayersReady;

        /// <summary>
        /// Raised on clients when the host moves the intensity row while the lobby is open.
        /// Arg: intensity. The preview microgame itself is deliberately UNSYNCED - each machine
        /// flies its own local satellite - but intensity decides WHICH arena that is, so a
        /// client's modal follows the host's number and rebuilds (or exits) its own preview.
        /// </summary>
        public event System.Action<int> OnIntensityChangedOnClient;

        /// <summary>
        /// Raised on clients when the host picks a different AI difficulty while the lobby is
        /// open. Arg: the difficulty as an int (<c>CosmicShore.Data.AIDifficulty</c>). A lobby
        /// that OPENS carries its difficulty in <see cref="CurrentLobby"/>, which the open
        /// handler reads directly - this is only the change.
        /// </summary>
        public event System.Action<int> OnAIDifficultyChangedOnClient;

        /// <summary>
        /// Raised on clients when the host moves the Vessels row or the draft moves to its next turn. The modal reads
        /// the mode and the turn off <see cref="CurrentLobby"/>.
        /// </summary>
        public event System.Action OnVesselSelectionChangedOnClient;

        /// <summary>
        /// Raised on clients when the lobby opens with a Maelstrom deal, or the host picks another game set, deals again
        /// or moves the intensity (each intensity deals its own size). The Maelstrom panel reads the set and the games off
        /// <see cref="CurrentLobby"/> and lists exactly the host's deal.
        /// </summary>
        public event System.Action OnMaelstromDealChangedOnClient;

        /// <summary>
        /// The host's latest Maelstrom deal, kept even while no lobby is open: the panel deals when the card is bound,
        /// which can be before <see cref="CommitConfiguration"/> opens the lobby, and the open must carry it.
        /// </summary>
        int _hostMaelstromGameSet, _hostMaelstromDealIntensity;
        ulong _hostMaelstromDealtLo, _hostMaelstromDealtHi;

        /// <summary>
        /// Raised on clients when the host reshapes the roster mid-lobby - an AI placed on a
        /// domain, or one kicked. Args: playerCount, domainCount, placed AI domains (as ints,
        /// in placement order), so a client's tile chips redraw in real time to exactly what
        /// the host is looking at.
        /// </summary>
        public event System.Action<int, int, int[], int[], int[]> OnRosterChangedOnClient;

        /// <summary>
        /// Raised on the HOST when a pilot asks to step an ally AI's hull (the launch panel's
        /// ally chip). Args: requesting client id, AI ordinal, direction (+1 / -1). The host's
        /// modal owns the roster, so it decides - the seat must be on the requester's domain -
        /// and re-broadcasts through <see cref="NotifyRosterChanged"/>.
        /// </summary>
        public event System.Action<ulong, int, int> OnAllyVesselCycleRequested;

        /// <summary>
        /// HOST: a pilot asked to put an AI in a given hull (the shared vessel panel). Args: requesting client
        /// id, AI ordinal, hull (VesselClassType as int). The host's modal decides, as for
        /// <see cref="OnAllyVesselCycleRequested"/>, and re-broadcasts through <see cref="NotifyRosterChanged"/>.
        /// </summary>
        public event System.Action<ulong, int, int> OnAIVesselSetRequested;

        void Awake()
        {
            Instance = this;
            // Constructed in Awake, never in a field initializer: a NetworkList must exist
            // before OnNetworkSpawn and must not be re-made on a re-spawn.
            _gamePicks ??= new NetworkList<ArcadeGamePick>();
        }

        // OVERRIDE, never a new method. NetworkBehaviour.OnDestroy is what disposes the
        // NetworkVariables and NetworkLists this class collected - and this class owns a
        // NetworkList<ArcadeGamePick>, whose backing storage is a PERSISTENT native allocation.
        // Declared without `override` it HID the base (CS0114), so that teardown never ran and
        // the list's native memory leaked once per manager - which is what Unity's
        // "Persistent allocates N individual allocations" leak report is made of.
        public override void OnDestroy()
        {
            if (Instance == this) Instance = null;
            base.OnDestroy();
        }

        public override void OnNetworkSpawn()
        {
            if (_gamePicks != null) _gamePicks.OnListChanged += HandleGamePicksChanged;

            // Late join: OnListChanged does not fire for entries that existed before this peer
            // subscribed, so read the standing picks by hand. A joiner should walk in seeing
            // which cards the party is already queuing for.
            RebuildGamePicksView();
            OnGamePicksChanged?.Invoke();

            _lobby.OnValueChanged += HandleLobbyChanged;

            // Late join: the initial value arrives WITH the spawn and OnValueChanged does not fire
            // for it. A guest who connected while the host was already sitting in a card is
            // pulled into that card here - the case the one-shot open RPC could never reach.
            if (!IsServer)
                ApplyLobbyDelta(default, _lobby.Value);

            if (IsServer && NetworkManager != null)
            {
                NetworkManager.OnClientDisconnectCallback += HandleClientDisconnected;
                NetworkManager.OnClientConnectedCallback  += HandleClientConnected;
            }
        }

        public override void OnNetworkDespawn()
        {
            if (_gamePicks != null) _gamePicks.OnListChanged -= HandleGamePicksChanged;
            _lobby.OnValueChanged -= HandleLobbyChanged;

            if (IsServer && NetworkManager != null)
            {
                NetworkManager.OnClientDisconnectCallback -= HandleClientDisconnected;
                NetworkManager.OnClientConnectedCallback  -= HandleClientConnected;
            }

            // The party is gone; nothing should keep drawing its chips.
            _gamePicksView.Clear();
            OnGamePicksChanged?.Invoke();
        }

        // ─────────────────────────────────────────────────────────────────────
        //  Game picks - "this party member wants to play THIS card"
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// True when this peer is a CLIENT in a live party - the one case in which tapping an
        /// arcade card must NOT open the configure modal, because only the host configures.
        ///
        /// Read off the transport, not <c>HostConnectionDataSO.IsPartyHost</c>: that flag is the
        /// party layer's bookkeeping (HostConnectionService sets it when this peer creates its own
        /// Relay session and clears it on joining someone else's), so it lags the transport across
        /// a join/leave and is never set on an offline host. NetworkManager answers the question
        /// actually being asked - "is somebody else the server?". Under the locked EAGER-Relay
        /// design a solo player IS the server, so this is also correctly false offline and in
        /// single player.
        /// </summary>
        public static bool IsPartyClient
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return nm != null && nm.IsListening && !nm.IsServer;
            }
        }

        /// <summary>
        /// Ask the host to record (or withdraw) this peer's interest in a game mode. A second
        /// request for the SAME mode withdraws it, so the card the player is standing on is a
        /// toggle. Safe to call on the host: it is a no-op there, because a host opens the card
        /// rather than queuing for it.
        /// </summary>
        public void RequestGamePick(int gameMode, int avatarId)
        {
            if (!IsSpawned || !IsPartyClient) return;
            RequestGamePick_ServerRpc(gameMode, avatarId);
        }

        [ServerRpc(RequireOwnership = false)]
        void RequestGamePick_ServerRpc(int gameMode, int avatarId, ServerRpcParams rpcParams = default)
        {
            if (!IsServer || _gamePicks == null) return;
            ulong clientId = rpcParams.Receive.SenderClientId;

            for (int i = 0; i < _gamePicks.Count; i++)
            {
                if (_gamePicks[i].ClientId != clientId) continue;

                // Same card twice = withdraw. Any other card = move the chip, because a member
                // wants ONE game at a time and two chips for one player would misreport the
                // party's appetite to the host.
                if (_gamePicks[i].GameMode == gameMode) _gamePicks.RemoveAt(i);
                else _gamePicks[i] = new ArcadeGamePick { ClientId = clientId, GameMode = gameMode, AvatarId = avatarId };
                return;
            }

            _gamePicks.Add(new ArcadeGamePick { ClientId = clientId, GameMode = gameMode, AvatarId = avatarId });
        }

        /// <summary>
        /// Drops every standing pick. Called when the host actually commits a configuration -
        /// the request has been answered, so the board resets for the next round rather than
        /// leaving stale chips on cards nobody is waiting for any more.
        /// </summary>
        public void ClearGamePicks()
        {
            if (!IsServer || _gamePicks == null || _gamePicks.Count == 0) return;
            _gamePicks.Clear();
        }

        /// <summary>
        /// A member who leaves must not leave a ghost chip behind. Server-side; the list change
        /// replicates the removal to everyone still here.
        /// </summary>
        void HandleClientDisconnected(ulong clientId)
        {
            if (!IsServer) return;
            if (_gamePicks != null)
            {
                for (int i = _gamePicks.Count - 1; i >= 0; i--)
                    if (_gamePicks[i].ClientId == clientId)
                        _gamePicks.RemoveAt(i);
            }

            // A member who leaves mid-lobby is neither ready nor expected any more.
            if (_isCommitted && (_readyClients.Remove(clientId) || _lobby.Value.IsOpen))
            {
                // The commit-time head-count is a FLOOR for members still connecting, never a
                // reason to keep waiting on somebody who has left. Without this clamp
                // ExpectedHumanCount stayed Max(committed, connected) = the committed count after
                // a departure, so the re-decide below could never pass: four in the lobby, three
                // press Start, the fourth leaves, and the lobby sat at 3/4 forever (B20's lobby
                // half; found by Tools/Build/prisma_party_scenarios T4-lobby, 2026-10-08).
                // NGO removes the id from ConnectedClientsIds before this callback runs
                // (NetworkConnectionManager.OnClientDisconnectFromServer), so this is the
                // post-departure count.
                _committedHumanCount = Mathf.Min(_committedHumanCount,
                    SpectatorSession.CountHumanClients(NetworkManager.Singleton));

                RepublishHumanCount();
                SyncReadyCount_ClientRpc(_readyClients.Count, ExpectedHumanCount);

                // ...and the gate is then RE-DECIDED. This used to only re-announce the count, on
                // the reasoning that "a launch is something a PRESS causes, never a departure" -
                // which is a fair instinct and left a hang: three in the lobby, two press Ready,
                // the third leaves, and the gate is now satisfied (2/2) with nothing left to
                // evaluate it. Nobody can press again either - ConfirmReady is not a toggle, so a
                // player who already pressed early-returns - so the lobby sits at 2/2 forever and
                // the host has to close the card and start over.
                //
                // Launching here is not a surprise: every remaining player has explicitly pressed
                // Ready, and the only reason it had not started is a player who is now gone. The
                // departure does not CAUSE the launch; it removes the last thing blocking one the
                // others already asked for.
                if (_readyClients.Count > 0)
                    EvaluateLobbyReadyGate($"client {clientId} left");
            }
        }

        /// <summary>
        /// Launches if every expected human has confirmed. Called on a Ready press and on a
        /// departure - see <see cref="HandleClientDisconnected"/> for why the second caller exists.
        /// </summary>
        void EvaluateLobbyReadyGate(string because)
        {
            if (!IsServer || !_isCommitted) return;

            int expected = ExpectedHumanCount;
            // Every re-decision is traced, the hold as much as the launch: a gate that holds in
            // silence is how B20's lobby half went unseen (MultiplayerMiniGameControllerBase's
            // match gate logs the same line).
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[ArcadeConfigSync] Lobby gate ({because}): {_readyClients.Count}/{expected}");
            if (expected <= 0 || _readyClients.Count < expected) return;

            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[ArcadeConfigSync] All players ready ({because}) - launching game");
            AllPlayersReady_ClientRpc();
        }

        /// <summary>
        /// A member who joins mid-lobby raises the head-count the launch waits for; tell every
        /// peer so the ready lights show the new denominator. (The joiner's own modal opens off
        /// the replicated <see cref="LobbySnapshot"/> in its OnNetworkSpawn.)
        /// </summary>
        void HandleClientConnected(ulong clientId)
        {
            if (!IsServer || !_isCommitted) return;
            RepublishHumanCount();
            SyncReadyCount_ClientRpc(_readyClients.Count, ExpectedHumanCount);
        }

        /// <summary>
        /// Re-state the party's human head-count into the open lobby. Called whenever a member
        /// joins or leaves, so a guest's roster stops drawing an AI seat for a human who has
        /// arrived (and starts drawing one for a human who has gone).
        /// </summary>
        void RepublishHumanCount()
        {
            if (!IsServer) return;
            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen) return;
            int humans = Mathf.Max(1, SpectatorSession.CountHumanClients(NetworkManager.Singleton));
            if (snapshot.HumanCount == humans) return;
            snapshot.HumanCount = humans;
            _lobby.Value = snapshot;
        }

        void HandleGamePicksChanged(NetworkListEvent<ArcadeGamePick> _)
        {
            RebuildGamePicksView();
            OnGamePicksChanged?.Invoke();
        }

        void RebuildGamePicksView()
        {
            _gamePicksView.Clear();
            if (_gamePicks == null) return;
            for (int i = 0; i < _gamePicks.Count; i++) _gamePicksView.Add(_gamePicks[i]);
        }

        /// <summary>
        /// Whether the LOCAL peer is the one who picked this mode - what the card reads to mark
        /// a chip as "yours" rather than a teammate's.
        /// </summary>
        public bool LocalPlayerPicked(int gameMode)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsListening) return false;
            for (int i = 0; i < _gamePicksView.Count; i++)
                if (_gamePicksView[i].ClientId == nm.LocalClientId && _gamePicksView[i].GameMode == gameMode)
                    return true;
            return false;
        }

        #region Host → Client: Config commit / close

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host when the host clicks
        /// "Confirm Configuration" on Screen 1. Commits PC + DC + intensity
        /// before broadcasting modal-open to clients:
        ///   1. Writes gameData.RequestedDomainCount so Player.RequestSetDomain_ServerRpc
        ///      validates against the live value from now on.
        ///   2. Resets every human's NetDomain to Jade so GameDetailView opens
        ///      with all chips on the Jade tile across every client.
        ///   3. Writes the open lobby into the replicated <see cref="LobbySnapshot"/> -
        ///      every client (present or arriving later) opens the modal at
        ///      GameDetailView with the back button hidden, tiles outside
        ///      [0..DC-1] dimmed/non-interactable.
        ///
        /// Idempotent - repeated calls (host spam-clicks Confirm) short-circuit
        /// at the _isCommitted gate.
        /// </summary>
        public void CommitConfiguration(int gameMode, int intensity, int playerCount,
                                        int maxPlayers, int humanCount, int domainCount,
                                        int aiDifficulty, int challengeDomain = 0)
        {
            if (!IsServer) return;

            // The guard suppresses a REPEAT of the card that is already open, never a DIFFERENT
            // one. It used to be a bare bool, and every close route that did not run the modal's
            // own OnCloseModal - gamepad B, ScreenSwitcher.CloseAllModals on freestyle entry,
            // ForceCloseImmediate - left it latched true with the lobby still marked open. The
            // host then picked another card, this method returned on its first line, and every
            // guest sat looking at the previous card with nothing able to move them off it. The
            // modal now notifies on its OWN close event so that leak is closed at the source;
            // keying the guard on the card as well means a missed close can never re-open it.
            if (_isCommitted && _lobby.Value.IsOpen && _lobby.Value.GameMode == gameMode &&
                _lobby.Value.ChallengeDomain == challengeDomain) return;
            _isCommitted = true;

            _readyClients.Clear();
            _committedHumanCount = humanCount;

            if (gameData != null)
            {
                gameData.RequestedDomainCount = domainCount;

                // A new card: the last launch's held domains are history, and the Jade reset below must not read
                // as a pilot moved off them.
                gameData.LaunchDomains.Clear();

                foreach (var ip in gameData.Players)
                {
                    if (ip is Player pl && !pl.NetIsAI.Value)
                        pl.NetDomain.Value = Domains.Jade;
                }
            }

            // The party's requests have been answered - drop the chips so the grid does not
            // keep advertising a vote that is now history.
            ClearGamePicks();

            // One value, replicated: open the lobby on every peer that is here AND every peer
            // that arrives later. Generation climbs so a reopen after a close is a new open even
            // on a client that never saw the close land.
            var previous = _lobby.Value;
            _lobby.Value = new LobbySnapshot
            {
                Generation  = previous.Generation + 1,
                IsOpen      = true,
                GameMode    = gameMode,
                Intensity   = intensity,
                PlayerCount = playerCount,
                MaxPlayers  = maxPlayers,
                DomainCount = domainCount,
                HumanCount  = Mathf.Max(1, SpectatorSession.CountHumanClients(NetworkManager.Singleton)),
                AIDifficulty = aiDifficulty,
                ChallengeDomain = challengeDomain,
            };
            if (gameMode == (int)GameModes.Maelstrom) WriteHostMaelstromDeal();
        }

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host when the modal closes
        /// (back button or cancel - NOT game start). Re-arms the commit guard so
        /// the next configuration session can broadcast.
        /// </summary>
        public void NotifyConfigClosed()
        {
            if (!IsServer) return;
            _isCommitted = false;
            _readyClients.Clear();

            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen) return;
            snapshot.IsOpen = false;
            _lobby.Value = snapshot;
        }

        // ── Replicated lobby → the client-side events ────────────────────────

        void HandleLobbyChanged(LobbySnapshot previous, LobbySnapshot next)
        {
            if (IsServer) return; // The host drew all of it locally
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[ArcadeConfigSync] t={Time.realtimeSinceStartup:F1} client lobby {previous} -> {next}");
            ApplyLobbyDelta(previous, next);
        }

        /// <summary>
        /// Turns a change of the replicated lobby into the events the modal has always listened
        /// to. An OPEN (closed→open, or a new generation) is the open event followed by the
        /// roster, so a late joiner also sees the AI the host has already placed; a CLOSE is the
        /// close event; anything else is the intensity and/or roster moving under an open lobby.
        /// </summary>
        void ApplyLobbyDelta(LobbySnapshot previous, LobbySnapshot next)
        {
            if (next.IsOpen && (!previous.IsOpen || previous.Generation != next.Generation))
            {
                RaiseOpened(next);
                return;
            }

            if (!next.IsOpen)
            {
                if (previous.IsOpen) OnConfigClosedOnClient?.Invoke();
                return;
            }

            if (previous.Intensity != next.Intensity)
                OnIntensityChangedOnClient?.Invoke(next.Intensity);

            if (previous.AIDifficulty != next.AIDifficulty)
                OnAIDifficultyChangedOnClient?.Invoke(next.AIDifficulty);

            if (!previous.SameSelection(next))
                OnVesselSelectionChangedOnClient?.Invoke();

            if (!previous.SameMaelstromDeal(next))
                OnMaelstromDealChangedOnClient?.Invoke();

            // HumanCount is not carried by the event - a client reads it off CurrentLobby - but a
            // change to it still reshapes the roster (seats minus humans is the AI count), so it
            // has to be one of the things that asks for a redraw.
            if (previous.PlayerCount != next.PlayerCount || previous.DomainCount != next.DomainCount ||
                previous.HumanCount != next.HumanCount || !previous.SameAi(next))
                OnRosterChangedOnClient?.Invoke(next.PlayerCount, next.DomainCount, next.PlacedAiDomains(), next.PlacedAiVessels(),
                                                next.PlacedAiDifficulties());
        }

        void RaiseOpened(LobbySnapshot lobby)
        {
            int subscriberCount = OnConfigOpenedOnClient?.GetInvocationList().Length ?? 0;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[ArcadeConfigSync] Lobby open on client - gameMode={lobby.GameMode}, gen={lobby.Generation}, subscribers={subscriberCount}");

            if (subscriberCount == 0)
                CSDebug.LogWarning("[ArcadeConfigSync] No subscribers on OnConfigOpenedOnClient - modal will not open now. " +
                                 "ArcadeGameConfigureModal.OnEnable re-reads CurrentLobby when it subscribes, so it catches up then.");

            OnConfigOpenedOnClient?.Invoke(lobby.GameMode, lobby.Intensity, lobby.PlayerCount, lobby.MaxPlayers, lobby.DomainCount);

            if (lobby.AiCount > 0)
                OnRosterChangedOnClient?.Invoke(lobby.PlayerCount, lobby.DomainCount, lobby.PlacedAiDomains(), lobby.PlacedAiVessels(),
                                                lobby.PlacedAiDifficulties());

            OnVesselSelectionChangedOnClient?.Invoke();

            if (lobby.HasMaelstromDeal)
                OnMaelstromDealChangedOnClient?.Invoke();
        }

        /// <summary>
        /// For a subscriber that attached AFTER the lobby value landed (the modal re-enabling):
        /// re-deliver the current open lobby to it. No-op on the host and when nothing is open.
        /// </summary>
        public void ReplayLobbyToSubscribers()
        {
            if (!IsSpawned || IsServer) return;
            var lobby = _lobby.Value;
            if (lobby.IsOpen) RaiseOpened(lobby);
        }

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host whenever the intensity changes while
        /// the lobby is open, so every client's modal - and its own local preview - follows.
        /// </summary>
        public void NotifyIntensityChanged(int intensity)
        {
            if (!IsServer) return;
            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen || snapshot.Intensity == intensity) return;
            snapshot.Intensity = intensity;
            _lobby.Value = snapshot;
        }

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host whenever the AI difficulty changes while
        /// the lobby is open, so every guest's panel shows the bots they are about to race.
        /// </summary>
        public void NotifyAIDifficultyChanged(int aiDifficulty)
        {
            if (!IsServer) return;
            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen || snapshot.AIDifficulty == aiDifficulty) return;
            snapshot.AIDifficulty = aiDifficulty;
            _lobby.Value = snapshot;
        }

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host when the Vessels row moves or the draft turns over, so every
        /// guest's panel shows the mode and whose turn it is. <paramref name="draftTurn"/> follows
        /// <see cref="LobbySnapshot.DraftTurn"/>.
        /// </summary>
        public void NotifyVesselSelectionChanged(int vesselSelection, int draftTurn, bool draftSeatIsAi,
                                                 ulong draftClient, int draftAiOrdinal, double draftTurnEndsAt)
        {
            if (!IsServer) return;
            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen) return;
            snapshot.VesselSelection = vesselSelection;
            snapshot.DraftTurn = draftTurn;
            snapshot.DraftSeatIsAi = draftSeatIsAi;
            snapshot.DraftClient = draftClient;
            snapshot.DraftAiOrdinal = draftAiOrdinal;
            snapshot.DraftTurnEndsAt = draftTurnEndsAt;
            if (snapshot.SameSelection(_lobby.Value)) return;
            _lobby.Value = snapshot;
        }

        /// <summary>
        /// Called by the Maelstrom launch panel on the host whenever it deals (a set picked, Deal again, a new intensity),
        /// so every guest lists the same games. Remembered while no lobby is open, and written into the lobby when it
        /// opens on the Maelstrom card.
        /// </summary>
        public void NotifyMaelstromDeal(int gameSet, int intensity, ulong dealtLo, ulong dealtHi)
        {
            if (!IsServer) return;
            _hostMaelstromGameSet = gameSet;
            _hostMaelstromDealIntensity = intensity;
            _hostMaelstromDealtLo = dealtLo;
            _hostMaelstromDealtHi = dealtHi;
            if (_lobby.Value.IsOpen && _lobby.Value.GameMode == (int)GameModes.Maelstrom) WriteHostMaelstromDeal();
        }

        void WriteHostMaelstromDeal()
        {
            var snapshot = _lobby.Value;
            snapshot.MaelstromGameSet = _hostMaelstromGameSet;
            snapshot.MaelstromDealIntensity = _hostMaelstromDealIntensity;
            snapshot.MaelstromDealtLo = _hostMaelstromDealtLo;
            snapshot.MaelstromDealtHi = _hostMaelstromDealtHi;
            if (snapshot.SameMaelstromDeal(_lobby.Value)) return;
            _lobby.Value = snapshot;
        }

        /// <summary>
        /// Called by ArcadeGameConfigureModal on the host after every Add AI placement or kick,
        /// so clients' chips follow the host's roster live rather than freezing at the counts
        /// the open RPC carried.
        /// </summary>
        public void NotifyRosterChanged(int playerCount, int domainCount, int[] placedAiDomains,
                                        int[] placedAiVessels = null, int[] placedAiDifficulties = null)
        {
            if (!IsServer) return;
            var snapshot = _lobby.Value;
            if (!snapshot.IsOpen) return;
            snapshot.PlayerCount = playerCount;
            snapshot.DomainCount = domainCount;
            snapshot.SetPlacedAiDomains(placedAiDomains);
            snapshot.SetPlacedAiVessels(placedAiVessels);
            snapshot.SetPlacedAiDifficulties(placedAiDifficulties);
            if (snapshot.Equals(_lobby.Value)) return;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[ArcadeConfigSync] t={Time.realtimeSinceStartup:F1} host roster {_lobby.Value} -> {snapshot}");
            _lobby.Value = snapshot;
        }

        /// <summary>
        /// Ask the host to step ally AI <paramref name="aiOrdinal"/>'s hull by
        /// <paramref name="direction"/>. The host raises <see cref="OnAllyVesselCycleRequested"/>
        /// for itself; a guest sends it over the wire. The host validates either way.
        /// </summary>
        public void RequestAllyVesselCycle(int aiOrdinal, int direction)
        {
            if (!IsSpawned) return;
            if (IsServer)
                OnAllyVesselCycleRequested?.Invoke(NetworkManager.Singleton.LocalClientId, aiOrdinal, direction);
            else
                RequestAllyVesselCycle_ServerRpc(aiOrdinal, direction);
        }

        [ServerRpc(RequireOwnership = false)]
        void RequestAllyVesselCycle_ServerRpc(int aiOrdinal, int direction, ServerRpcParams rpcParams = default)
        {
            if (!IsServer || !_lobby.Value.IsOpen) return;
            OnAllyVesselCycleRequested?.Invoke(rpcParams.Receive.SenderClientId, aiOrdinal, direction);
        }

        /// <summary>
        /// Ask the host to put AI <paramref name="aiOrdinal"/> in <paramref name="hull"/> - a tap on the shared
        /// vessel panel's hull strip while that AI's seat is selected. The host decides under the same rules as
        /// a cycle (<see cref="OnAIVesselSetRequested"/>), so a guest can only set their own team's allies and
        /// a hull another pilot or AI holds is refused.
        /// </summary>
        public void RequestAIVessel(int aiOrdinal, VesselClassType hull)
        {
            if (!IsSpawned) return;
            if (IsServer)
                OnAIVesselSetRequested?.Invoke(NetworkManager.Singleton.LocalClientId, aiOrdinal, (int)hull);
            else
                RequestAIVessel_ServerRpc(aiOrdinal, (int)hull);
        }

        [ServerRpc(RequireOwnership = false)]
        void RequestAIVessel_ServerRpc(int aiOrdinal, int hull, ServerRpcParams rpcParams = default)
        {
            if (!IsServer || !_lobby.Value.IsOpen) return;
            OnAIVesselSetRequested?.Invoke(rpcParams.Receive.SenderClientId, aiOrdinal, hull);
        }

        #endregion

        #region Ready-up system

        /// <summary>
        /// Called by ArcadeGameConfigureModal when ANY player (host or client)
        /// presses the Start/Confirm button to lock in their team + vessel choices.
        /// Clients send a ServerRpc; the host confirms locally.
        /// </summary>
        public void ConfirmLocalPlayerReady()
        {
            if (IsServer)
            {
                // Host confirms directly
                HandlePlayerReady(NetworkManager.Singleton.LocalClientId);
            }
            else
            {
                ConfirmReady_ServerRpc();
            }
        }

        [ServerRpc(RequireOwnership = false)]
        void ConfirmReady_ServerRpc(ServerRpcParams rpcParams = default)
        {
            HandlePlayerReady(rpcParams.Receive.SenderClientId);
        }

        void HandlePlayerReady(ulong clientId)
        {
            if (!_readyClients.Add(clientId))
                return; // Already confirmed

            int expected = ExpectedHumanCount;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[ArcadeConfigSync] Player {clientId} confirmed ready ({_readyClients.Count}/{expected})");

            // Notify all clients of the updated ready count
            SyncReadyCount_ClientRpc(_readyClients.Count, expected);

            EvaluateLobbyReadyGate($"client {clientId} pressed Ready");
        }

        [ClientRpc]
        void SyncReadyCount_ClientRpc(int readyCount, int totalExpected)
        {
            OnPlayerReadyCountChanged?.Invoke(readyCount, totalExpected);
        }

        [ClientRpc]
        void AllPlayersReady_ClientRpc()
        {
            OnAllPlayersReady?.Invoke();
        }

        #endregion

        #region Utility

        /// <summary>
        /// Helper for clients to look up an SO_ArcadeGame by its GameModes int value.
        /// Returns null if not found.
        /// </summary>
        public SO_ArcadeGame FindGameByMode(int gameModeInt)
        {
            if (gameList == null || gameList.Games == null) return null;
            var mode = (GameModes)gameModeInt;
            foreach (var game in gameList.Games)
            {
                if (game != null && game.Mode == mode)
                    return game;
            }
            return null;
        }

        #endregion
    }
}
