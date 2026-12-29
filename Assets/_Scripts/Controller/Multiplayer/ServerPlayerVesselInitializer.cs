using System.Collections.Generic;
using System.Threading;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using Reflex.Core;
using Reflex.Injectors;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Server-side vessel spawner.
    ///
    /// Flow:
    ///   OnNetworkSpawn → subscribe to OnPlayerNetworkSpawnedUlong
    ///   OnPlayerNetworkSpawnedUlong(ownerClientId) → wait for NetworkVariables to sync
    ///   → spawn vessel → server-side init
    ///   → wait → notify existing clients about new player
    ///   → notify new client about all players
    ///
    /// RPCs:
    ///   New client   → InitializeAllPlayersAndVessels_ClientRpc (all pairs)
    ///   Existing clients → InitializeNewPlayerAndVessel_ClientRpc (just the new pair)
    /// </summary>
    [RequireComponent(typeof(NetcodeHooks))]
    public class ServerPlayerVesselInitializer : MonoBehaviour
    {
        [Header("Dependencies")]
        [Inject] protected GameDataSO gameData;
        [Inject] protected Container _container;

        [FormerlySerializedAs("clientPlayerSpawner")]
        [SerializeField] protected ClientPlayerVesselInitializer clientPlayerVesselInitializer;

        [SerializeField] protected VesselPrefabContainer vesselPrefabContainer;

        /// <summary>The vessel-prefab registry this spawner uses. Exposed read-only so display-only
        /// consumers (e.g. the freestyle vessel-changer toy's mini models) can look up a ship prefab
        /// without duplicating the mapping.</summary>
        public VesselPrefabContainer VesselPrefabContainer => vesselPrefabContainer;

        [Header("Spawn Points")]
        [Tooltip("Scene-placed spawn transforms. If set, overrides GameDataSO.SpawnPoses on network spawn.")]
        [SerializeField] protected Transform[] playerSpawnPoints;

        [Tooltip("Ignore the authored spawn transforms and COMPUTE the spawn ring from the cell: " +
                 "players are placed symmetrically on a sphere around the cell centre, all facing " +
                 "it, at the cell nucleus radius + Spawn Distance Outside Nucleus. 4 players get " +
                 "tetrahedral symmetry, 3 an equilateral triangle, 2 opposite ends of one axis.")]
        [SerializeField] protected bool arrangeSpawnPointsAroundCell;

        [Tooltip("How far OUTSIDE the cell nucleus surface each player starts. Only used when " +
                 "Arrange Spawn Points Around Cell is on.")]
        [SerializeField, Min(0f)] protected float spawnDistanceOutsideNucleus = 40f;

        [Tooltip("Floor for the computed spawn-ring radius, for a cell whose 'core' is NOT a " +
                 "nucleus. The ring is max(nucleus radius + Spawn Distance Outside Nucleus, this). " +
                 "Cleave needs it: its cell has no NucleusPrefab (a nucleus control zone would " +
                 "break the mode's fauna diet), so the nucleus radius is 0 and the ring would " +
                 "collapse to the cell centre - INSIDE the 300u cage the players are meant to be " +
                 "attacking from outside. 0 = no floor (every existing scene is unchanged).")]
        [SerializeField, Min(0f)] protected float spawnRingRadiusFloor;

        [Tooltip("Per-INTENSITY override of Spawn Ring Radius Floor - element 0 is intensity 1. " +
                 "Empty (or a 0 entry, or an intensity past the end) falls back to the scalar " +
                 "above, so every existing scene is unchanged. It exists because the floor is one " +
                 "serialized number and a mode whose intensities are different PLACES needs " +
                 "several: Cleave's intensity-1 and -2 arenas are 2,160 units of radius against " +
                 "720 for its 3 and 4, so one ring either spawns a pilot inside the big arenas or " +
                 "parks them 3,000 units away from a speck.")]
        [SerializeField] protected List<float> spawnRingRadiusFloorByIntensity = new();

        [Tooltip("How the computed ring distributes players. Symmetric spreads them over a SPHERE " +
                 "(4 tetrahedral, 3 triangle, 2 antipodal). Equatorial Ring puts everyone on one " +
                 "horizontal circle, evenly spaced, the way Joust authors its points by hand - use " +
                 "it when the arena has a meaningful 'up' or a pole feature, so no player is handed " +
                 "a harder approach than the others. Only used when Arrange Spawn Points Around " +
                 "Cell is on.")]
        [SerializeField] protected CellSpawnFormation.Formation spawnFormation =
            CellSpawnFormation.Formation.Symmetric;

        [Tooltip("The cell whose nucleus the computed spawn ring measures off. Only used when " +
                 "Arrange Spawn Points Around Cell is on.")]
        [SerializeField] protected CellRuntimeDataSO cellData;

        // The computed ring is built ONCE per scene: GameDataSO draws spawn poses from a pool it
        // pops from, so recomputing mid-spawn would refill the pool and hand two players the
        // same pose.
        bool _cellSpawnRingBuilt;

        [Header("Timing")]
        [Tooltip("Delay in ms after OnPlayerNetworkSpawned before reading NetworkVariables.")]
        [SerializeField] protected int preSpawnDelayMs = 200;

        [Tooltip("Delay in ms after vessel spawn before notifying clients.")]
        [SerializeField] protected int postSpawnDelayMs = 200;

        // Whether spawned vessels are destroyed with their scene. Game scenes keep
        // the default (true). Menu_Main overrides to false so a joining client's
        // vessel survives the client's scene-synchronize batching destroy - the same
        // race the AI vessels hit (see ServerPlayerVesselInitializerWithAI).
        protected virtual bool DestroyVesselWithScene => true;

        NetcodeHooks _netcodeHooks;
        protected CancellationTokenSource _cts;

        /// <summary>
        /// Tracks players already processed (keyed by NetworkObjectId).
        /// Using NetworkObjectId because server-owned AI players share the host's OwnerClientId.
        /// </summary>
        protected readonly HashSet<ulong> _processedPlayers = new();

        /// <summary>
        /// Owner client ids for which at least one player was spawned by somebody OTHER than this
        /// spawner's human path (see <see cref="ClaimExternallySpawnedPlayer"/>). Server-owned AI
        /// players share the host's owner id, so their spawn event arrives here looking exactly
        /// like the host's own - this is how the handler tells "already handled elsewhere" from
        /// "a player went missing".
        /// </summary>
        readonly HashSet<ulong> _claimedForeignOwners = new();

        /// <summary>
        /// Players whose persistent state has been re-initialized for THIS scene
        /// (<see cref="Player.PrepareForNewScene"/>, which zeroes RoundStats). Separate from
        /// <see cref="_processedPlayers"/> because that set is removed from on the not-ready
        /// retry path - a player can be processed more than once, but must be reset exactly once.
        /// </summary>
        readonly HashSet<ulong> _preparedForScene = new();

        /// <summary>
        /// How many times the spawn event has been re-armed for a player whose owner-written
        /// values had not replicated yet, keyed by NetworkObjectId. Bounds the re-raise loop.
        /// </summary>
        readonly Dictionary<ulong, int> _spawnReArms = new();

        /// <summary>
        /// Remote HUMAN players by the owner client id they spawned under, so a disconnect can
        /// still identify whose ship to hand to the AI after Netcode has reassigned ownership.
        /// See <see cref="HandleClientDisconnectedForAITakeover"/>.
        /// </summary>
        readonly Dictionary<ulong, Player> _humanPlayersByOwner = new();

        /// <summary>Re-arm budget per player. Each round costs the ~2.2s readiness wait below,
        /// so this covers roughly 13 further seconds of replication delay before giving up.</summary>
        const int MaxSpawnReArms = 6;

        protected virtual void Awake()
        {
            _netcodeHooks = GetComponent<NetcodeHooks>();
            _netcodeHooks.OnNetworkSpawnHook += OnNetworkSpawn;
            _netcodeHooks.OnNetworkDespawnHook += OnNetworkDespawn;
        }

        protected virtual void OnDestroy()
        {
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            if (_netcodeHooks)
            {
                _netcodeHooks.OnNetworkSpawnHook -= OnNetworkSpawn;
                _netcodeHooks.OnNetworkDespawnHook -= OnNetworkDespawn;
            }
        }

        protected virtual void OnNetworkSpawn()
        {
            if (!NetworkManager.Singleton.IsServer)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-5] [ServerVesselInit] OnNetworkSpawn - NOT server, disabling");
                enabled = false;
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] OnNetworkSpawn - IsServer=true, subscribing to OnPlayerNetworkSpawnedUlong. gameData.Players.Count={gameData.Players.Count}");

            // The computed ring needs the cell's nucleus, which the Cell spawns in Initialize -
            // deferred to the first vessel spawn (EnsureSpawnPosesReady) so it can't read a
            // nucleus that doesn't exist yet.
            if (!arrangeSpawnPointsAroundCell && playerSpawnPoints != null && playerSpawnPoints.Length > 0)
                gameData.SetSpawnPositions(playerSpawnPoints);

            _cts = new CancellationTokenSource();
            gameData.OnPlayerNetworkSpawnedUlong.OnRaised += HandlePlayerNetworkSpawned;

            if (ConvertDepartedPlayersToAI && NetworkManager.Singleton != null)
            {
                NetworkManager.Singleton.OnClientDisconnectCallback += HandleClientDisconnectedForAITakeover;
                // The other direction (section 103): a pilot who left and came back takes their seat from the AI.
                NetworkManager.Singleton.OnClientConnectedCallback += HandleClientConnectedForRejoin;
            }

            // Client-pull: answer roster requests from freshly-joined clients.
            clientPlayerVesselInitializer.OnRosterRequested = HandleRosterRequest;

            // Fair play (Threat Board T5): measure guest-owned hulls' speed on the host. Signals only,
            // never kicks; observe-only until ceilings are authored (Docs/AntiCheat/README.md §4.2).
            MovementPlausibilityMonitor.Attach(gameObject, gameData);

            // Process players that were already spawned before this initializer
            // existed (e.g. the host's Player object spawned in the Auth scene
            // before Menu_Main loaded). Their SOAP event was already raised and missed.
            ProcessPreExistingPlayers();
        }

        void ProcessPreExistingPlayers()
        {
            // A scene that adopts nobody keeps nobody: release what the last scene held on to, before anything
            // below queues it (2026-11-20).
            if (!ConvertDepartedPlayersToAI && NetworkManager.Singleton != null)
                ReleaseDepartedHumans(NetworkManager.Singleton);

            // Stage 1: Check gameData.Players (catches players spawned in THIS scene,
            // e.g. AI players whose OnNetworkSpawn() already added them).
            foreach (var p in gameData.Players)
            {
                if (p is Player netPlayer && netPlayer.IsSpawned)
                    HandlePlayerNetworkSpawned(netPlayer.OwnerClientId);
            }

            // Stage 2: Trigger spawn chain for persistent human Players.
            // Player NetworkObjects survive Netcode scene loads (DestroyWithScene=false)
            // but are cleared from gameData.Players by ResetRuntimeData().
            // Their OnNetworkSpawn() won't re-fire, so we initiate the spawn chain here.
            // Actual re-initialization (PrepareForNewScene) happens in
            // HandlePlayerNetworkSpawnedAsync() after the preSpawnDelay, which ensures it runs
            // after any Start()-based list clearing (e.g. scene-placed
            // MultiplayerSetup.DestroyPlayerAndVessel).
            var nm = NetworkManager.Singleton;
            if (nm == null) return;

            foreach (var kvp in nm.ConnectedClients)
            {
                var player = PersistentPlayerOf(nm, kvp.Key);
                if (player == null || _processedPlayers.Contains(player.NetworkObjectId))
                    continue;

                HandlePlayerNetworkSpawned(player.OwnerClientId);
            }
        }

        /// <summary>
        /// The human Player a connected client flies: its Netcode player object, or the human Player it OWNS. The
        /// second case is a pilot who dropped and took their seat back (<see cref="TryReclaimSeat"/>): that connection
        /// was approved with no player object of its own, so the reclaimed Player is owned by it without being its
        /// player object. Reading only the player object skipped that pilot in every scene after the rejoin: no menu
        /// vessel, no seat in the next match, and a Player still flagged to outlive its owner (2026-11-20).
        /// </summary>
        static Player PersistentPlayerOf(NetworkManager nm, ulong clientId)
        {
            if (!nm.ConnectedClients.TryGetValue(clientId, out var client)) return null;

            if (client.PlayerObject != null
                && client.PlayerObject.TryGetComponent<Player>(out var own) && own.IsSpawned)
                return own;

            // Every AI seat is the server's as well: the host's own Player is only ever its player object.
            if (clientId == NetworkManager.ServerClientId || nm.SpawnManager == null) return null;

            foreach (var owned in nm.SpawnManager.GetClientOwnedObjects(clientId))
                if (owned && owned.TryGetComponent<Player>(out var player) && player.IsSpawned && !player.NetIsAI.Value)
                    return player;
            return null;
        }

        /// <summary>
        /// For a scene that does not adopt leavers (the menu, the Maelstrom hub). A game scene flags each remote
        /// human's Player to outlive its owner, so the AI can take the seat. That flag is re-decided here per player,
        /// but only after the pre-spawn wait, and only for a Player this scene's pass reaches. A guest who left before
        /// that (during the return to the menu) stayed behind as a server-owned Player that is neither a person nor an
        /// AI: when they joined again there were two of them, one named "Name (2)", and the leftover showed on the
        /// other machine's roster and scoreboard. So at this scene's start, at once: every human Player still owned by
        /// its client goes back to leaving with its owner, and one already left behind is removed.
        /// </summary>
        void ReleaseDepartedHumans(NetworkManager nm)
        {
            if (nm.SpawnManager == null) return;

            // Without the host's own Player to tell apart, nothing server-owned is safe to remove.
            var hostPlayer = nm.LocalClient != null ? nm.LocalClient.PlayerObject : null;

            List<Player> leftBehind = null;
            foreach (var networkObject in nm.SpawnManager.SpawnedObjectsList)
            {
                if (!networkObject || !networkObject.TryGetComponent<Player>(out var player) || player.NetIsAI.Value)
                    continue;

                if (networkObject.OwnerClientId != NetworkManager.ServerClientId)
                    networkObject.DontDestroyWithOwner = false;
                else if (hostPlayer != null && networkObject != hostPlayer)
                    (leftBehind ??= new List<Player>()).Add(player);
            }

            if (leftBehind == null) return;

            foreach (var player in leftBehind)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                    $"[ServerVesselInit] Removing '{player.NetName.Value}': its pilot left before this scene and nothing here adopts it.");
                if (player.Vessel != null) DespawnVessel(player.Vessel);
                player.NetworkObject.Despawn(true);
            }
        }

        protected virtual void OnNetworkDespawn()
        {
            gameData.OnPlayerNetworkSpawnedUlong.OnRaised -= HandlePlayerNetworkSpawned;
            if (NetworkManager.Singleton != null)
            {
                NetworkManager.Singleton.OnClientDisconnectCallback -= HandleClientDisconnectedForAITakeover;
                NetworkManager.Singleton.OnClientConnectedCallback -= HandleClientConnectedForRejoin;
            }
            if (clientPlayerVesselInitializer != null)
                clientPlayerVesselInitializer.OnRosterRequested = null;
            _processedPlayers.Clear();
            _preparedForScene.Clear();
            _spawnReArms.Clear();
            _humanPlayersByOwner.Clear();
            _cellSpawnRingBuilt = false; // a replay re-spawns the cell; rebuild against the new nucleus

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            // The network is intentionally NOT shut down here. Under the eager-Relay
            // design the party/Relay session persists across every scene transition
            // (game ↔ Menu_Main, replay). Network teardown is owned exclusively by the
            // explicit leave/quit paths (PartyInviteController.LeavePartyAndReturnToMenuAsync,
            // MultiplayerSetup.OnTransportFailure) - never by a vessel spawner's despawn.
        }

        /// <summary>
        /// Called when a Player's OnNetworkSpawn fires. The ownerClientId
        /// identifies which client owns this player. We wait a short delay
        /// for NetworkVariables (NetDomain, NetDefaultVesselType, NetIsAI, NetName)
        /// to replicate, then proceed with vessel spawning.
        /// </summary>
        void HandlePlayerNetworkSpawned(ulong ownerClientId)
        {
            HandlePlayerNetworkSpawnedAsync(ownerClientId, _cts.Token).Forget();
        }

        async UniTaskVoid HandlePlayerNetworkSpawnedAsync(ulong ownerClientId, CancellationToken ct)
        {
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] HandlePlayerNetworkSpawnedAsync - ownerClientId={ownerClientId}, waiting {preSpawnDelayMs}ms for NetworkVariables");
            // Wait for NetworkVariables set in Player.OnNetworkSpawn to sync
            using (LoadInsights.Measure(LoadInsightCategory.ScriptedDelay,
                       $"preSpawnDelayMs before vessel spawn ({preSpawnDelayMs}ms)", isWait: true))
            {
                await UniTask.Delay(preSpawnDelayMs, DelayType.UnscaledDeltaTime, cancellationToken: ct);
            }

            Player player = FindUnprocessedPlayerByOwnerClientId(ownerClientId);
            if (player == null)
            {
                // A SERVER-OWNED Player (AI) shares the host's OwnerClientId, so its spawn event
                // is indistinguishable here from the host's own. Whoever created it has already
                // claimed it (ClaimExternallySpawnedPlayer), so there is genuinely nothing for the
                // human path to do and this is not a fault - only an unclaimed owner is.
                //
                // This is not a rare edge: ProcessPreExistingPlayers calls the handler once per
                // entry in gameData.Players, so a scene with N backfill AI produced N of these
                // warnings on every load. The warning that survives below is the one that was
                // always meant - an owner whose player really did go missing.
                if (_claimedForeignOwners.Contains(ownerClientId))
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                        $"[FLOW-5] [ServerVesselInit] Spawn event for {ownerClientId} " +
                        "resolved to an already-claimed server-owned player - nothing to do.");
                else if (IsOwnersPlayerAlreadyProcessed(ownerClientId))
                    // ProcessPreExistingPlayers can raise the same human twice: stage 1 from
                    // gameData.Players, stage 2 from ConnectedClients, both before the delay above
                    // lets the first one mark the player processed. The first did the work.
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                        $"[FLOW-5] [ServerVesselInit] Spawn event for {ownerClientId} " +
                        "resolved to a player already processed - nothing to do.");
                else
                    CSDebug.LogWarning($"[FLOW-5] [ServerVesselInit] FindUnprocessedPlayerByOwnerClientId({ownerClientId}) returned NULL");
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] Found player: Name={player.NetName.Value}, VesselType={player.NetDefaultVesselType.Value}, NetworkObjectId={player.NetworkObjectId}");

            // Re-initialize the PERSISTENT Player for this scene - exactly once, for every player,
            // whichever way it was found. RoundStats lives on the Player NetworkObject and survives
            // every scene load, so skipping this carries the previous game's stats straight into
            // the new one: players began a match with a non-zero score.
            //
            // This used to live inside FindUnprocessedPlayerByOwnerClientId, on its FALLBACK branch
            // only - so whether a player's score started at zero depended on which lookup branch
            // happened to find them, which is why it hit "some" players and not others. A finder
            // must not mutate; the reset belongs on the processing path where it is unconditional.
            //
            // Server-only by design: Cleanup() writes through the RoundStats property setters,
            // which push the server's zeroes onto the NetworkVariables, and replication clears
            // every client's local mirror. Clients never reset stats themselves.
            if (_preparedForScene.Add(player.NetworkObjectId))
                player.PrepareForNewScene();

            // Domain is server-writable: human players route their selections through
            // Player.RequestSetDomain_ServerRpc (called from DomainSelectionPanel and the
            // arcade configure modal); AI players get their domain set in SpawnAIs().
            // No server assignment needed here in the per-player spawn path.

            if (!_processedPlayers.Add(player.NetworkObjectId))
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] Player {player.NetworkObjectId} already processed, skipping");
                return;
            }

            // Remember who was flying what, so a disconnect can still find them. Netcode reassigns
            // ownership to the server as part of its own cleanup, so by the time our disconnect
            // handler runs the owner id may already be gone - and asking "who owned this?" then is
            // asking a question whose answer has been erased. AI players share the HOST's owner id,
            // so only real remote humans are recorded, or one AI would shadow another.
            bool adoptOnDeparture =
                ConvertDepartedPlayersToAI && !player.NetIsAI.Value && ownerClientId != NetworkManager.ServerClientId;

            // ASSIGNED on every pass, never only raised: the Player object persists across scene
            // loads, so a flag set to true by a game scene used to survive into Menu_Main (whose
            // spawner never adopts), and a guest who then left the party from the menu left a
            // server-owned ghost Player behind - a chip in the configure modal, a "human" in
            // domain balancing, and a re-registered roster entry in every later game.
            if (player.NetworkObject != null && !player.NetIsAI.Value)
                player.NetworkObject.DontDestroyWithOwner = adoptOnDeparture;

            if (adoptOnDeparture)
            {
                _humanPlayersByOwner[ownerClientId] = player;

                // A PLAYER OUTLIVES ITS CONNECTION - but only where somebody will adopt it.
                // RoundStats (the score) lives on this object, and Netcode destroys a client's
                // player object when that client disconnects, so without this a departing pilot
                // takes their score out of their domain's total.
                //
                // Set HERE rather than in Player.OnNetworkSpawn, because the flag and the adoption
                // are one decision and Player cannot see it: the MENU spawner overrides
                // ConvertDepartedPlayersToAI to false, so a Player flagged unconditionally would
                // survive a menu departure with nothing to convert it and no vessel (that one is
                // flagged under the same gate) - a server-owned orphan in gameData.Players,
                // accumulating one per guest who ever left the party. Whoever owns the survival
                // must own the adoption. (The flag itself is assigned above, on every pass.)
            }

            if (!IsReadyToSpawn(player))
            {
                // Vessel type or name hasn't replicated yet. This is expected for:
                //   - Host player: OnNetworkSpawn ran in Auth scene before
                //     MainMenuController.Start() set selectedVesselClass.
                //   - Remote client: NetworkVariables need time to replicate.
                // Retry with backoff, and for the host's own player, apply
                // gameData.selectedVesselClass once it becomes valid.
                const int retryIntervalMs = 100;
                const int maxRetries = 20; // 2 seconds total

                using (LoadInsights.Measure(LoadInsightCategory.Netcode,
                           "Waiting for player NetworkVariables to replicate (retry loop)", isWait: true))
                {
                    for (int i = 0; i < maxRetries; i++)
                    {
                        await UniTask.Delay(retryIntervalMs, DelayType.UnscaledDeltaTime, cancellationToken: ct);

                        // Host owns its own player - push selectedVesselClass when ready
                        if (player.IsOwner
                            && !IsValidVesselType(player.NetDefaultVesselType.Value)
                            && IsValidVesselType(gameData.selectedVesselClass.Value))
                        {
                            player.NetDefaultVesselType.Value = gameData.selectedVesselClass.Value;
                        }

                        if (IsReadyToSpawn(player)) break;
                    }
                }

                if (!IsReadyToSpawn(player))
                {
                    // Still not ready after retries - remove from processed so the deferred spawn
                    // event can retry, and RE-ARM that event. Dropping the processed entry alone
                    // was not enough and silently could not work: the spawn-event latch is
                    // one-shot and this branch is only ever reached AFTER it was spent (the raise
                    // is what started this handler), so the "will retry" below was a promise
                    // nothing could keep. A joining client then never got a vessel, its
                    // OnClientReady never fired, and its 30s join watchdog bounced it back to its
                    // own menu while the host sat there seeing the player object just fine.
                    _processedPlayers.Remove(player.NetworkObjectId);

                    // BOUNDED: re-arming re-raises the event, which re-enters this handler, so an
                    // owner whose values never arrive at all would spin here forever. Each round
                    // costs ~2.2s of real waiting, so a handful of them covers a long link
                    // (~13s on top of the 2s first pass) and then stops. Cleared when the player
                    // finally spawns or despawns, so a later scene starts fresh.
                    _spawnReArms.TryGetValue(player.NetworkObjectId, out int reArms);
                    if (reArms < MaxSpawnReArms)
                    {
                        _spawnReArms[player.NetworkObjectId] = reArms + 1;
                        player.ReArmDeferredSpawnEvent();
                    }
                    else
                    {
                        CSDebug.LogError($"[FLOW-5] [ServerVesselInit] Player {ownerClientId} never became " +
                                       $"spawn-ready after {MaxSpawnReArms} re-arms - giving up. That client " +
                                       "will bounce: its owner-written NetName / vessel type never replicated.");
                    }
                    CSDebug.LogWarning($"[FLOW-5] [ServerVesselInit] Player {ownerClientId} NOT ready after {maxRetries * retryIntervalMs}ms - VesselType={player.NetDefaultVesselType.Value}, Name='{player.NetName.Value}'. Will retry on deferred event.");
                    return;
                }
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] Player ready! Spawning vessel for {player.NetName.Value} (type={player.NetDefaultVesselType.Value})");
            // Readiness reached: this player owes no more re-arms.
            _spawnReArms.Remove(player.NetworkObjectId);
            await OnPlayerReadyToSpawnAsync(player, ct);
        }

        /// <summary>
        /// Builds the cell-relative spawn ring on first use. Players land on a sphere of
        /// <c>nucleus radius + spawnDistanceOutsideNucleus</c> centred on the cell, all facing the
        /// centre, arranged by count: 4 tetrahedral, 3 equilateral triangle, 2 opposite ends of one
        /// axis (see <see cref="CellSpawnFormation"/>). Falls back to the authored transforms if the
        /// cell isn't reachable. No-op unless <c>arrangeSpawnPointsAroundCell</c> is on.
        /// </summary>
        protected void EnsureSpawnPosesReady()
        {
            if (_cellSpawnRingBuilt) return;

            // A mode that owns its own start line gets asked FIRST, and is asked here rather
            // than writing the poses itself - see IPlayerSpawnLine for why that ordering is the
            // whole point. Checked ahead of arrangeSpawnPointsAroundCell because "line everyone
            // up on the first gate" and "spread everyone around the cell" are alternatives, not
            // layers: a mode that answers this has already said the cell ring is not what it
            // wants.
            if (TryInstallModeSpawnLine()) return;

            if (!arrangeSpawnPointsAroundCell) return;

            // NOT cellData.Cell: that is assigned in Cell.Initialize, which runs on
            // OnInitializeGame behind InitDelayMs (1000 ms), while this runs at preSpawnDelayMs
            // (200 ms) and, for AI, at OnNetworkSpawn. FindByRuntimeData reads the registry the
            // Cell joins in OnEnable, so it resolves immediately.
            var cell = Cell.FindByRuntimeData(cellData);

            // Likewise ExpectedNucleusWorldRadius, not NucleusWorldRadius: the nucleus object does
            // not exist yet this early, and a 0 there would put every player at
            // spawnDistanceOutsideNucleus from the cell CENTRE - inside the core.
            float nucleusRadius = cell ? cell.ExpectedNucleusWorldRadius : 0f;

            // A radius floor makes the ring usable for a cell whose core is a STRUCTURE rather
            // than a nucleus (Cleave's cage), where nucleusRadius is legitimately 0. Without a
            // floor that case is indistinguishable from "cell not resolvable yet" below.
            if (nucleusRadius <= 0f && spawnRingRadiusFloor <= 0f)
            {
                // Transient (cell not resolvable yet) - do NOT latch, so a later spawn can still
                // install the real ring. Permanent (a cell with no nucleus configured) - latch,
                // because the authored points are then the only answer there is.
                bool permanent = cell != null && cell.HasConfigAssigned;
                _cellSpawnRingBuilt = permanent;

                CSDebug.LogWarning(
                    "[ServerPlayerVesselInitializer] Arrange Spawn Points Around Cell is on but the " +
                    $"cell nucleus radius is unavailable (cell={(cell ? cell.name : "null")}, " +
                    $"configAssigned={(cell && cell.HasConfigAssigned)}) - using authored spawn points" +
                    (permanent ? "." : " for now; will retry on the next spawn."));

                if (playerSpawnPoints != null && playerSpawnPoints.Length > 0)
                    gameData.SetSpawnPositions(playerSpawnPoints);
                return;
            }

            _cellSpawnRingBuilt = true;

            // Total players in the match (humans + AI backfill) - the formation's symmetry is
            // chosen from this, so a 2-player match gets the axis, not two corners of a tetrahedron.
            int count = gameData.SelectedPlayerCount != null
                ? Mathf.Max(1, gameData.SelectedPlayerCount.Value)
                : Mathf.Max(1, gameData.Players.Count);

            float floor = ResolveSpawnRingRadiusFloor();
            float radius = Mathf.Max(nucleusRadius + spawnDistanceOutsideNucleus, floor);
            // A picked world stands its own structure where this mode's ring would be, so the library says where there is
            // room in it (Cell.World.cs). Symmetric rings only: that is the arrangement the room was measured for.
            float turn = 0f;
            if (spawnFormation == CellSpawnFormation.Formation.Symmetric
                && cell.TryGetWorldStart(count, out float worldRadius, out float worldTurn))
                (radius, turn) = (worldRadius, worldTurn);
            gameData.SetSpawnPoses(
                CellSpawnFormation.Build(count, cell.transform.position, radius, spawnFormation, turn));

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[ServerPlayerVesselInitializer] Spawn ring: {count} players at " +
                        $"{radius:0.#}u (nucleus {nucleusRadius:0.#} + {spawnDistanceOutsideNucleus:0.#}, " +
                        $"floor {floor:0.#}) around {cell.name}, {spawnFormation}.");
        }

        /// <summary>
        /// The spawn-ring floor for the intensity this match is running, falling back to the
        /// scalar <see cref="spawnRingRadiusFloor"/>.
        ///
        /// <para>Reading <c>SelectedIntensity</c> here is safe where <c>Cell.AssignConfig</c>'s
        /// is not: this runs SERVER-side, and the intensity is set before the scene loads. The
        /// race that bites the cell (Docs/ECOSYSTEM.md §28) is a CLIENT computing a value it
        /// should have received.</para>
        ///
        /// <para>A missing or 0 entry means "this rung has nothing to say", not "no floor" — an
        /// author who sizes rung 1 and leaves rung 2 blank gets the scalar, never the centre of
        /// the cell.</para>
        /// </summary>
        float ResolveSpawnRingRadiusFloor()
        {
            if (spawnRingRadiusFloorByIntensity == null || spawnRingRadiusFloorByIntensity.Count == 0)
                return spawnRingRadiusFloor;

            int intensity = gameData != null && gameData.SelectedIntensity != null
                ? gameData.SelectedIntensity.Value : 1;
            int i = Mathf.Clamp(intensity - 1, 0, spawnRingRadiusFloorByIntensity.Count - 1);
            float v = spawnRingRadiusFloorByIntensity[i];
            return v > 0f ? v : spawnRingRadiusFloor;
        }

        /// <summary>Latched once the scene is known to have NO start-line provider, so the
        /// lookup below costs one search per SCENE rather than one per spawn. Deliberately not
        /// latched when a provider exists and merely declines: that is a "not yet", and the next
        /// spawn should ask again.</summary>
        bool _noModeSpawnLine;

        /// <summary>
        /// Ask the scene's mode controller for a start line, and install it if it has one.
        ///
        /// <para>One scene lookup, once per scene, on a path that already latches. Inactive
        /// objects are included for the same reason the turn monitor's lookup does: a controller
        /// that has not been enabled yet is still the scene's controller.</para>
        /// </summary>
        bool TryInstallModeSpawnLine()
        {
            if (_noModeSpawnLine) return false;

            // The scene's mode controller BY TYPE, not a sweep of every MonoBehaviour in a game
            // scene - there is exactly one MiniGameControllerBase per gameplay scene, which is
            // the same assumption MiniGameHUD and Scoreboard already resolve themselves on.
            if (FindFirstObjectByType<MiniGameControllerBase>(FindObjectsInactive.Include)
                is not IPlayerSpawnLine provider)
            {
                _noModeSpawnLine = true;
                return false;
            }

            int count = gameData.SelectedPlayerCount != null
                ? Mathf.Max(1, gameData.SelectedPlayerCount.Value)
                : Mathf.Max(1, gameData.Players.Count);

            if (!provider.TryBuildSpawnPoses(count, out var poses) || poses == null || poses.Length == 0)
                return false;

            _cellSpawnRingBuilt = true;
            gameData.SetSpawnPoses(poses);
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[ServerPlayerVesselInitializer] Start line from " +
                        $"{provider.GetType().Name}: {poses.Length} pilots.");
            return true;
        }

        /// <summary>
        /// Called when a player's vessel type is confirmed.
        /// Spawns the vessel, initializes on server, waits, then notifies clients via RPCs.
        /// Virtual so derived classes (Menu) can add post-init behavior.
        /// </summary>
        protected virtual async UniTask OnPlayerReadyToSpawnAsync(Player player, CancellationToken ct)
        {
            EnsureSpawnPosesReady();

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] OnPlayerReadyToSpawnAsync - SpawnVesselAndInitialize for {player.NetName.Value}");
            SpawnVesselAndInitialize(player.OwnerClientId, player);

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] Vessel spawned. Waiting {postSpawnDelayMs}ms for replication...");
            // Wait for the vessel NetworkObject to fully replicate before telling clients
            using (LoadInsights.Measure(LoadInsightCategory.ScriptedDelay,
                       $"postSpawnDelayMs before NotifyClients ({postSpawnDelayMs}ms)", isWait: true))
            {
                await UniTask.Delay(postSpawnDelayMs, DelayType.UnscaledDeltaTime, cancellationToken: ct);
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5] [ServerVesselInit] NotifyClients for {player.NetName.Value}");
            NotifyClients(player);
        }

        protected void SpawnVesselAndInitialize(ulong clientId, Player player)
        {
            var vesselNO = SpawnVesselForPlayer(clientId, player);
            if (!vesselNO)
                return;

            if (!vesselNO.TryGetComponent(out IVessel vessel))
            {
                CSDebug.LogError("[ServerPlayerVesselInitializer] Spawned vessel missing IVessel component.");
                return;
            }

            clientPlayerVesselInitializer.InitializePlayerAndVessel(player, vessel);
        }

        /// <summary>
        /// Sends RPCs to non-host clients:
        ///   - Existing clients: "initialize just this new pair"
        ///   - New client: "initialize ALL player-vessel pairs"
        /// </summary>
        protected void NotifyClients(Player newPlayer)
        {
            var newClientId = newPlayer.OwnerClientId;
            var hostClientId = NetworkManager.Singleton.LocalClientId;

            // Tell existing non-host clients about the new player-vessel pair
            foreach (var client in NetworkManager.Singleton.ConnectedClientsList)
            {
                if (client.ClientId == newClientId) continue;
                if (client.ClientId == hostClientId) continue;

                var existingTarget = new ClientRpcParams
                {
                    Send = new ClientRpcSendParams { TargetClientIds = new[] { client.ClientId } }
                };
                clientPlayerVesselInitializer.InitializeNewPlayerAndVessel_ClientRpc(
                    newPlayer.PlayerNetId, newPlayer.VesselNetId, existingTarget);
            }

            // Tell the new client to initialize ALL player-vessel pairs.
            if (newClientId != hostClientId)
                SendFullRosterToClient(newClientId);
        }

        /// <summary>
        /// Sends the full current player-vessel roster to a single client via
        /// <see cref="ClientPlayerVesselInitializer.InitializeAllPlayersAndVessels_ClientRpc"/>.
        /// Used both by <see cref="NotifyClients"/> (new-client push) and by the
        /// client-pull <see cref="HandleRosterRequest"/> (reply / heal a dropped push).
        /// Idempotent on the client - already-initialised pairs are skipped.
        /// </summary>
        protected void SendFullRosterToClient(ulong clientId)
        {
            if (clientId == NetworkManager.Singleton.LocalClientId) return;

            var playerIds = new List<ulong>();
            var vesselIds = new List<ulong>();
            foreach (var p in gameData.Players)
            {
                if (p.VesselNetId == 0) continue;
                playerIds.Add(p.PlayerNetId);
                vesselIds.Add(p.VesselNetId);
            }

            var target = new ClientRpcParams
            {
                Send = new ClientRpcSendParams { TargetClientIds = new[] { clientId } }
            };
            clientPlayerVesselInitializer.InitializeAllPlayersAndVessels_ClientRpc(
                playerIds.ToArray(), vesselIds.ToArray(), target);
        }

        /// <summary>
        /// Client-pull entry point (wired to <see cref="ClientPlayerVesselInitializer.OnRosterRequested"/>).
        /// A freshly-joined client asks for the roster from its own OnNetworkSpawn.
        /// Idempotent ensure-then-send: kick the spawn chain if the requester's vessel
        /// hasn't spawned yet, then (re)send the full roster. Heals a dropped one-shot
        /// push and the host's own deferred-spawn edge.
        /// </summary>
        void HandleRosterRequest(ulong requesterClientId)
        {
            if (!NetworkManager.Singleton.IsServer) return;

            // A returning pilot's roster request can beat the connect callback; seat them first either way.
            TryReclaimSeat(requesterClientId);

            var requester = FindPlayerByOwnerClientId(requesterClientId);
            if (requester != null
                && requester.VesselNetId == 0
                && !_processedPlayers.Contains(requester.NetworkObjectId))
            {
                HandlePlayerNetworkSpawned(requesterClientId);
            }

            SendFullRosterToClient(requesterClientId);
        }

        /// <summary>
        /// Finds a spawned Player owned by <paramref name="ownerClientId"/> regardless of
        /// processed-state (unlike <see cref="FindUnprocessedPlayerByOwnerClientId"/>).
        /// </summary>
        Player FindPlayerByOwnerClientId(ulong ownerClientId)
        {
            foreach (var p in gameData.Players)
                if (p is Player netPlayer && netPlayer.IsSpawned && netPlayer.OwnerClientId == ownerClientId)
                    return netPlayer;

            var nm = NetworkManager.Singleton;
            if (nm != null && nm.ConnectedClients.TryGetValue(ownerClientId, out var client))
            {
                var playerObj = client.PlayerObject;
                if (playerObj != null && playerObj.TryGetComponent<Player>(out var player) && player.IsSpawned)
                    return player;
            }
            return null;
        }

        /// <summary>
        /// Adopt a <see cref="Player"/> that some OTHER code spawned - an AI backfill bot, a
        /// freestyle AI companion - so this spawner never tries to give it a second vessel.
        ///
        /// Call it in the SAME frame as <c>NetworkObject.Spawn()</c>. <c>Player.OnNetworkSpawn</c>
        /// raises <c>OnPlayerNetworkSpawnedUlong</c> from inside that call (and again, deferred,
        /// when the owner-written name / vessel type land), so the handler must already see the
        /// player as processed - which the handler's 200ms replication delay is what allows.
        /// </summary>
        protected void ClaimExternallySpawnedPlayer(Player player)
        {
            if (!player) return;
            _processedPlayers.Add(player.NetworkObjectId);
            _preparedForScene.Add(player.NetworkObjectId);
            _claimedForeignOwners.Add(player.OwnerClientId);
        }

        protected NetworkObject SpawnVesselForPlayer(ulong clientId, Player networkPlayer) =>
            SpawnVesselForPlayer(clientId, networkPlayer, ResolveSpawnVesselType(networkPlayer));

        /// <summary>
        /// The vessel class this player actually spawns in, clamped to what the game MODE allows.
        ///
        /// <c>Player.NetDefaultVesselType</c> is an OWNER-write NetworkVariable: every client
        /// writes its own from its own local <c>gameData.selectedVesselClass</c>, and the menu's
        /// vessel-changer toy writes it too. So a client walks into a restricted mode still
        /// wearing the hull it last flew, and the launcher-side clamp in
        /// <c>GameDataSO.SyncFromArcadeGame</c> never sees it - that call only runs on the machine
        /// that pressed Start, and the config ClientRpc lands later than this spawn. A Dolphin
        /// therefore flew Rhino-only Cleave on every client while the AI (whose class comes from
        /// the scene's aiInitializeDatas) correctly spawned Rhinos.
        ///
        /// The SERVER is the only authority that sees every player's request and the mode's rules
        /// at the same time, so the clamp belongs here - same principle as never writing domain
        /// state from client code. Empty <c>AllowedVesselClasses</c> = no restriction.
        /// </summary>
        protected virtual VesselClassType ResolveSpawnVesselType(Player networkPlayer)
        {
            var requested = networkPlayer.NetDefaultVesselType.Value;
            var allowed = ResolveArenaUniqueHull(networkPlayer, gameData.ClampVesselToGame(requested));
            if (allowed == requested) return requested;

            CSDebug.LogWarning(
                $"[ServerPlayerVesselInitializer] {gameData.GameMode} does not allow {requested} " +
                $"(player {networkPlayer.NetName.Value}); spawning {allowed} instead.");

            // Keep the NetworkVariable honest too, or anything that re-reads it later (a respawn,
            // a HUD, telemetry) would disagree with the hull that is actually flying. The server
            // cannot write an owner-write variable directly, so Player routes it to the owner.
            networkPlayer.ServerForceVesselType(allowed);
            return allowed;
        }

        /// <summary>
        /// ARENA backstop: under <see cref="GameDataSO.IsArenaMatch"/> a hull is flown by ONE
        /// pilot. The lobby already enforces that for every human who confirmed a hull there (a
        /// server-arbitrated claim), and the AI draw deals only free hulls - but a pilot can reach
        /// a spawn without having claimed anything (a rematch, a guest who joined after the card
        /// closed), and two such pilots may walk in wearing the same hull. The SERVER sees every
        /// live vessel, so it is the one place that can settle it: first come keeps the hull, a
        /// later arrival is dealt the first free one in the card's own order.
        /// </summary>
        VesselClassType ResolveArenaUniqueHull(Player networkPlayer, VesselClassType wanted)
        {
            if (!gameData.IsArenaMatch) return wanted;

            _arenaHullsInUse.Clear();
            var vessels = gameData.Vessels;
            for (int i = 0; i < vessels.Count; i++)
            {
                var v = vessels[i];
                if (v is not UnityEngine.Object o || !o || v.VesselStatus == null) continue;
                if (ReferenceEquals(v.VesselStatus.Player, networkPlayer)) continue;
                // A card's pinned opponent grid (Regatta's Squirrels) sits outside arena seating:
                // a human who picked that hull keeps it.
                if (gameData.IsPinnedOpponent(v.VesselStatus.Player, v.VesselStatus.VesselType)) continue;
                _arenaHullsInUse.Add(v.VesselStatus.VesselType);
            }

            if (!_arenaHullsInUse.Contains(wanted)) return wanted;
            if (gameData.TryPickFreeHull(wanted, _arenaHullsInUse, out var free))
            {
                CSDebug.LogWarning($"[ServerPlayerVesselInitializer] Arena: {wanted} is already flown; " +
                                   $"{networkPlayer.NetName.Value} spawns in {free}.");
                return free;
            }

            CSDebug.LogWarning($"[ServerPlayerVesselInitializer] Arena: every hull is taken - " +
                               $"{networkPlayer.NetName.Value} shares {wanted}. Seats exceed the card's hulls.");
            return wanted;
        }

        readonly HashSet<VesselClassType> _arenaHullsInUse = new();

        /// <summary>
        /// Whether a player who leaves mid-match is handed to the AI instead of vanishing.
        /// True for game scenes; the MENU overrides it to false, because an abandoned menu vessel
        /// has no match to finish and would just accumulate autopilot ships in the lava lamp.
        /// </summary>
        protected virtual bool ConvertDepartedPlayersToAI => true;

        /// <summary>
        /// A pilot left, dropped or crashed mid-match: the AI takes their ship.
        ///
        /// <para>
        /// Before this, the ship simply disappeared - Netcode destroys a departing client's owned
        /// objects, and both the vessel AND the Player (which carries <c>RoundStats</c>) are owned
        /// by that client. So the arena lost a ship mid-flight with no explanation, the departed
        /// player's contribution stopped counting toward their domain, and every surviving
        /// teammate was quietly playing a different match than the one they started.
        /// </para>
        ///
        /// <para>
        /// Survival is NOT arranged here. Both objects are flagged <c>DontDestroyWithOwner</c> at
        /// spawn, so Netcode keeps them and reassigns ownership to the server on its own. That
        /// ordering matters: this callback runs somewhere inside Netcode's own disconnect cleanup,
        /// and a handler that tried to rescue objects mid-teardown would be racing it. By the time
        /// we get here the objects are already safe and server-owned, and all that is left is to
        /// switch the pilot on - which is safe whenever it happens.
        /// </para>
        ///
        /// <para>
        /// The result is exactly an AI backfill bot, reached from the other direction: a
        /// server-owned Player marked <c>NetIsAI</c>, flying a server-owned vessel under
        /// <see cref="AIPilot"/>. Its <c>RoundStats</c> is untouched, so the score it earned - and
        /// anything the AI earns after - still counts for its domain.
        /// </para>
        /// </summary>
        void HandleClientDisconnectedForAITakeover(ulong clientId)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsServer) return;
            if (clientId == nm.LocalClientId) return;   // the host itself is leaving; nothing to adopt

            if (!_humanPlayersByOwner.TryGetValue(clientId, out var player)) return;
            _humanPlayersByOwner.Remove(clientId);
            if (player == null || !player.IsSpawned) return;

            ConvertPlayerToAI(player, clientId);
        }

        void ConvertPlayerToAI(Player player, ulong departedClientId)
        {
            if (player.NetIsAI.Value) return;   // already an AI - nothing to adopt

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                $"[ServerVesselInit] Client {departedClientId} left mid-match - handing " +
                $"'{player.NetName.Value}' to the AI so the ship stays in the arena and the score keeps counting.");
            NetSessionRecorder.Mark("leaverToAI", player.NetName.Value.ToString());

            // Ownership: Netcode reassigns to the server under DontDestroyWithOwner, but say it
            // explicitly rather than depending on that - an object still owned by a client that no
            // longer exists is authored by nobody.
            if (player.NetworkObject.OwnerClientId != NetworkManager.ServerClientId)
                player.NetworkObject.ChangeOwnership(NetworkManager.ServerClientId);

            player.NetIsAI.Value = true;

            var vessel = player.Vessel;
            if (vessel == null)
            {
                CSDebug.LogWarning(
                    $"[ServerVesselInit] '{player.NetName.Value}' left with no vessel to hand over - " +
                    "score is preserved, but there is no ship to fly.");
                return;
            }

            if (vessel is VesselController vc && vc.IsSpawned &&
                vc.NetworkObject.OwnerClientId != NetworkManager.ServerClientId)
                vc.NetworkObject.ChangeOwnership(NetworkManager.ServerClientId);

            ConfigureDepartedPilotAI(vessel);
            ArmModeSteering(player);
            vessel.ToggleAIPilot(true);

            // Say it out loud. A ship that keeps flying under new management is LESS confusing than
            // one that vanishes, but only if everyone is told - otherwise a pilot who suddenly flies
            // differently reads as a cheat or a bug. Fired on the server; the toast feed is
            // per-peer, so this announces on the host and the ClientRpc below covers the rest.
            AnnouncePilotHandedToAI(player.NetName.Value.ToString(), player.Domain);
        }

        /// <summary>
        /// Give an adopted hull the mode's own AI steering (<see cref="IAIPilotArming"/>: every gate race), as
        /// <c>PilotControl</c> does for a hull handed over by hand. A gate race arms its AI seats once, when the
        /// countdown ends, so a pilot who left after that flew the platform autopilot's own seeking: in Switchback it
        /// circled through the cell centre and never threaded a gate (two-player test, 2026-11-15). A mode without
        /// the interface keeps the platform autopilot.
        /// </summary>
        static void ArmModeSteering(IPlayer player)
        {
            foreach (var controller in FindObjectsByType<MiniGameControllerBase>(FindObjectsSortMode.None))
                if (controller is IAIPilotArming arming && arming.ArmAIPilot(player))
                    return;
        }

        void HandleClientConnectedForRejoin(ulong clientId)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsServer || clientId == nm.LocalClientId) return;
            TryReclaimSeat(clientId);
        }

        /// <summary>
        /// The reverse of <see cref="ConvertPlayerToAI"/> (Docs/MENU_REDESIGN_B.md section 103): a pilot who dropped and
        /// rejoined (approved with a <see cref="MatchRejoin"/> payload, so no new Player was made) takes back the Player
        /// the AI has been flying - its score, its domain, its vessel - instead of entering the match as a second pilot.
        /// Idempotent: the pending rejoin is taken once.
        /// </summary>
        void TryReclaimSeat(ulong clientId)
        {
            if (!MatchRejoin.ServerTake(clientId, out var ugsPlayerId)) return;

            var player = MatchRejoin.FindReclaimableSeat(gameData.Players, ugsPlayerId);
            if (player == null)
            {
                // The seat went between approval and connect (the match ended). Nothing to hand back: let the
                // client's own join watchdog bounce it.
                CSDebug.LogWarning($"[ServerVesselInit] Client {clientId} rejoined but its seat is gone.");
                return;
            }

            NetSessionRecorder.Mark("seatReclaimed", player.NetName.Value.ToString());

            player.NetworkObject.ChangeOwnership(clientId);
            player.NetworkObject.DontDestroyWithOwner = true;
            player.NetIsAI.Value = false;
            _humanPlayersByOwner[clientId] = player;

            var vessel = player.Vessel;
            if (vessel != null)
            {
                vessel.ToggleAIPilot(false);
                if (vessel is VesselController vc && vc.IsSpawned)
                    vc.NetworkObject.ChangeOwnership(clientId);
            }

            // Tell the returning client which pair is now its own (it may have paired it as someone else's), then
            // send the roster so every other pair resolves too. The turn state rides along: the client loaded the
            // scene after the countdown's StartTurn went out, so without it the client would start the match over
            // (cinematic, Ready) while everyone else is racing.
            bool turnRunning = gameData.IsTurnRunning;
            float turnElapsed = turnRunning ? Time.time - gameData.TurnStartTime : 0f;
            if (clientPlayerVesselInitializer != null && clientPlayerVesselInitializer.IsSpawned)
                clientPlayerVesselInitializer.SeatReclaimed_ClientRpc(player.NetworkObjectId, turnRunning, turnElapsed,
                    gameData.RoundsPlayed, gameData.TurnsTakenThisRound, new ClientRpcParams
                {
                    Send = new ClientRpcSendParams { TargetClientIds = new[] { clientId } }
                });
            SendFullRosterToClient(clientId);
        }

        void AnnouncePilotHandedToAI(string playerName, Domains domain)
        {
            GameToastAPI.Post(GameToastSituation.PilotHandedToAI, domain, playerName);
            if (clientPlayerVesselInitializer != null && clientPlayerVesselInitializer.IsSpawned)
                clientPlayerVesselInitializer.AnnouncePilotHandedToAI_ClientRpc(playerName, (int)domain);
        }

        /// <summary>
        /// Hook for the AI-capable subclass to configure the adopted pilot the same way it
        /// configures a backfill bot (mode-aware seeking, skill from intensity). The base spawner
        /// has no AI profile list, so it leaves the pilot on its prefab defaults.
        /// </summary>
        protected virtual void ConfigureDepartedPilotAI(IVessel vessel) { }

        /// <summary>
        /// Could <see cref="SpawnVesselForPlayer"/> actually produce a vessel of this class?
        /// Resolves the prefab and its <c>NetworkObject</c> WITHOUT instantiating anything.
        ///
        /// <para>It exists for one caller shape: a SWAP, which destroys the pilot's current ship
        /// before it builds the next one. When the spawn then fails — an unregistered class, a
        /// prefab whose <c>VesselStatus</c> claims a different type, a missing NetworkObject —
        /// the pilot is left with no vessel at all: no hull, no camera target, input still paused
        /// by the swap. That reads to a player as the game having FROZEN, and nothing in the
        /// console says "swap", because the failure is one LogError about a prefab. Ask first,
        /// and a refused swap costs the pilot nothing.</para>
        ///
        /// <para>Loud on purpose (<c>reportMissing: true</c>): a swap the player asked for and
        /// cannot have is a fault, not a probe — the quiet form belongs to the rosters that ask
        /// "which hulls exist on this build" (<c>ToyVesselRoster.ResolveOffered</c>).</para>
        /// </summary>
        protected bool CanSpawnVesselType(VesselClassType vesselType)
        {
            if (!vesselPrefabContainer.TryGetShipPrefab(vesselType, out Transform shipPrefabTransform))
                return false;
            if (shipPrefabTransform.TryGetComponent(out NetworkObject _)) return true;
            CSDebug.LogError(
                $"[ServerPlayerVesselInitializer] Prefab {shipPrefabTransform.name} has no NetworkObject.");
            return false;
        }

        /// <summary>
        /// Spawns a vessel of the given type, assigns ownership to <paramref name="clientId"/>,
        /// and updates the player's <see cref="Player.NetVesselId"/>.
        /// </summary>
        protected NetworkObject SpawnVesselForPlayer(ulong clientId, Player networkPlayer, VesselClassType vesselType)
        {
            if (!vesselPrefabContainer.TryGetShipPrefab(vesselType, out Transform shipPrefabTransform))
            {
                CSDebug.LogError($"[ServerPlayerVesselInitializer] No prefab for vessel type {vesselType}");
                return null;
            }

            if (!shipPrefabTransform.TryGetComponent(out NetworkObject shipNetworkObject))
            {
                CSDebug.LogError($"[ServerPlayerVesselInitializer] Prefab {shipPrefabTransform.name} missing NetworkObject");
                return null;
            }

            // AI vessels bill to AI Backfill; humans to Vessels & Players.
            var insightCategory = networkPlayer.NetIsAI.Value
                ? LoadInsightCategory.AiBackfill
                : LoadInsightCategory.Vessels;
            using (LoadInsights.Measure(insightCategory, $"Vessel instantiate+inject+spawn ({vesselType})"))
            {
                var networkVessel = Instantiate(shipNetworkObject);
                GameObjectInjector.InjectRecursive(networkVessel.gameObject, _container);

                // A vessel OUTLIVES the pilot who owned it. Netcode destroys a client's owned
                // objects when that client disconnects, so a player who left, dropped or crashed
                // mid-match had their ship blink out of the arena - and their score with it, since
                // RoundStats rides the Player object that goes the same way. Flagged BEFORE the
                // spawn, so survival never depends on our disconnect handler winning a race with
                // Netcode's own cleanup: the objects simply stay, ownership reverts to the server,
                // and ConvertDepartedPlayerToAI (whenever it runs) only has to switch the pilot on.
                // See HandleClientDisconnectedForAITakeover.
                if (ConvertDepartedPlayersToAI)
                    networkVessel.DontDestroyWithOwner = true;

                networkVessel.SpawnWithOwnership(clientId, DestroyVesselWithScene);
                networkPlayer.NetVesselId.Value = networkVessel.NetworkObjectId;
                LoadInsights.Count("Vessels spawned during load");
                return networkVessel;
            }
        }

        /// <summary>
        /// Despawns and destroys a vessel's <see cref="NetworkObject"/>.
        /// Removes it from <see cref="GameDataSO.Vessels"/> tracking.
        /// </summary>
        protected void DespawnVessel(IVessel vessel)
        {
            gameData.Vessels.Remove(vessel);

            if (vessel is VesselController vc && vc.IsSpawned)
                vc.NetworkObject.Despawn(true);
        }

        /// <summary>
        /// Finds the first unprocessed Player owned by the given clientId.
        /// Falls back to NetworkManager.ConnectedClients for persistent Players
        /// that may have been cleared from gameData.Players during scene transition
        /// (by ResetRuntimeData or DestroyPlayerAndVessel).
        ///
        /// PURE LOOKUP - it must not mutate the player it returns. Re-initializing for the new
        /// scene (PrepareForNewScene) used to happen here on the fallback branch only, which made
        /// the RoundStats reset depend on which branch found the player; it now runs
        /// unconditionally in HandlePlayerNetworkSpawnedAsync.
        /// </summary>
        Player FindUnprocessedPlayerByOwnerClientId(ulong ownerClientId)
        {
            foreach (var p in gameData.Players)
            {
                if (p is Player netPlayer
                    && netPlayer.IsSpawned
                    && netPlayer.OwnerClientId == ownerClientId
                    && !_processedPlayers.Contains(netPlayer.NetworkObjectId))
                {
                    return netPlayer;
                }
            }

            // Fallback: discover persistent Player from ConnectedClients.
            // Player may have been cleared from gameData.Players after
            // ProcessPreExistingPlayers() triggered the spawn chain
            // (e.g. scene-placed MultiplayerSetup.Start() → DestroyPlayerAndVessel).
            var nm = NetworkManager.Singleton;
            if (nm == null) return null;

            var player = PersistentPlayerOf(nm, ownerClientId);
            if (player == null || _processedPlayers.Contains(player.NetworkObjectId))
                return null;

            return player;
        }

        bool IsOwnersPlayerAlreadyProcessed(ulong ownerClientId)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null) return false;
            var player = PersistentPlayerOf(nm, ownerClientId);
            return player != null && _processedPlayers.Contains(player.NetworkObjectId);
        }

        /// <summary>
        /// A player is ready to spawn when both vessel type and name are set.
        /// </summary>
        protected bool IsReadyToSpawn(Player player) =>
            IsValidVesselType(player.NetDefaultVesselType.Value)
            && !string.IsNullOrEmpty(player.NetName.Value.ToString());

        protected static bool IsValidVesselType(VesselClassType type) =>
            type != VesselClassType.Random && type != VesselClassType.Any;
    }
}
