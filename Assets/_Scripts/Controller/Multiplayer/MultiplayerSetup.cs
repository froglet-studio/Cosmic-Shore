using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using Unity.Services.Authentication;
using Unity.Services.Multiplayer;
using CosmicShore.Utility;
using Reflex.Attributes;
using CosmicShore.ScriptableObjects;
#if UNITY_EDITOR
using Unity.Multiplayer.PlayMode;
using Unity.Netcode.Transports.UTP;
#endif
namespace CosmicShore.Gameplay
{
    public class MultiplayerSetup : MonoBehaviour
    {
        const string PLAYER_NAME_PROPERTY_KEY = "playerName";
        const string GAME_MODE_PROPERTY_KEY   = "gameMode";
        const string MAX_PLAYERS_PROPERTY_KEY = "maxPlayers";
        // The reason both link-loss paths (a transport failure, Relay's "not connected") hand the host-loss recovery.
        const string ConnectionLostReason = "Connection lost";

        [Inject] GameDataSO gameData;
        [Inject] AuthenticationDataVariable authenticationDataVariable;
        AuthenticationData authenticationData => authenticationDataVariable.Value;

        private NetworkManager networkManager;
        private bool _hostStartInProgress;

        [Inject] UgsRequestPolicy _requestPolicy;
        bool _requestPolicyFallbackLogged;

        /// <summary>
        /// The one UGS retry / back-off policy (AppManager DI). A missing injection is loud - a
        /// [Inject] that stays null is a dead feature, never a quiet default - but the match
        /// launch still proceeds on the default settings rather than stranding the player.
        /// </summary>
        UgsRequestPolicy Policy
        {
            get
            {
                if (_requestPolicy == null)
                {
                    if (!_requestPolicyFallbackLogged)
                    {
                        _requestPolicyFallbackLogged = true;
                        CSDebug.LogError("[MultiplayerSetup] UgsRequestPolicy was not injected - check AppManager DI registration. Using default settings.");
                    }
                    _requestPolicy = UgsRequestPolicy.CreateDefault();
                }
                return _requestPolicy;
            }
        }


        private void Start()
        {
            // B36: every load of an online session records Load Time Insights by itself (LoadInsights.ShouldRecord).
            // Online = this NetworkManager is listening and the session is not the offline local host.
            CosmicShore.Utility.PerformanceBenchmark.LoadInsights.OnlineProvider = () =>
                this && networkManager != null && networkManager.IsListening && !(gameData != null && gameData.IsOfflineSession);

            if (authenticationDataVariable == null)
            {
                CSDebug.LogError("[MultiplayerSetup] authenticationDataVariable was not injected - check AppManager DI registration.");
                return;
            }

            authenticationData.OnSignedIn.OnRaised += OnAuthenticationSignedIn;

            // If already authenticated (e.g. Bootstrap auth completed before Start),
            // start the host immediately. An OFFLINE session never signs in, so the
            // offline flag is an alternate entry into the same flow - the offline gate
            // inside OnAuthenticationSignedIn takes it from there.
            if (authenticationData.IsSignedIn || gameData.IsOfflineSession)
            {
                OnAuthenticationSignedIn();
            }
        }

        // B60: Relay told this machine it is "not connected" (RelayNotConnectedWatch). One bool read on a normal frame.
        private void Update()
        {
            if (RelayNotConnectedWatch.TryConsumeDrop()) OnRelaySaysNotConnected();
        }

        private void OnDisable()
        {
            if (authenticationDataVariable == null) return;

            authenticationData.OnSignedIn.OnRaised -= OnAuthenticationSignedIn;

            if (networkManager != null)
            {
                networkManager.ConnectionApprovalCallback -= OnConnectionApprovalCallback;
                networkManager.OnClientDisconnectCallback -= OnClientDisconnect;
                networkManager.OnTransportFailure         -= OnTransportFailure;
                networkManager.OnServerStarted            -= SpectatorSession.ServerClear;
                UnhookJoinTrace(networkManager);
            }
        }

        // --------------------------
        // Join trace
        // --------------------------

        // A join that fails at "Netcode client never connected" has exactly two silent halves:
        // the host's approval + synchronize send, and the client's synchronize + scene load.
        // Neither side logged either, so a failed join produced nothing but the bounce. These
        // hooks log the connection and scene-event milestones on BOTH sides - a handful of lines
        // per join, never per frame - so the next failing log names the half that stalled.
        NetworkSceneManager _tracedSceneManager;

        void HookJoinTrace(NetworkManager nm)
        {
            nm.OnClientConnectedCallback += OnClientConnectedTrace;
            nm.OnServerStarted           += OnNetworkStartedTrace;
            nm.OnClientStarted           += OnNetworkStartedTrace;
            nm.OnServerStopped           += OnNetworkStoppedTrace;
            nm.OnClientStopped           += OnNetworkStoppedTrace;
        }

        void UnhookJoinTrace(NetworkManager nm)
        {
            nm.OnClientConnectedCallback -= OnClientConnectedTrace;
            nm.OnServerStarted           -= OnNetworkStartedTrace;
            nm.OnClientStarted           -= OnNetworkStartedTrace;
            nm.OnServerStopped           -= OnNetworkStoppedTrace;
            nm.OnClientStopped           -= OnNetworkStoppedTrace;
            if (_tracedSceneManager != null)
            {
                _tracedSceneManager.OnSceneEvent -= OnSceneEventTrace;
                _tracedSceneManager = null;
            }
        }

        void OnNetworkStartedTrace()
        {
            var nm = networkManager;
            if (nm == null) return;
            // The scene manager is rebuilt on every Start*, so re-hook per start.
            var sm = nm.SceneManager;
            if (sm != null && !ReferenceEquals(sm, _tracedSceneManager))
            {
                if (_tracedSceneManager != null) _tracedSceneManager.OnSceneEvent -= OnSceneEventTrace;
                _tracedSceneManager = sm;
                sm.OnSceneEvent += OnSceneEventTrace;
            }
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[NetTrace] Network started - IsHost={nm.IsHost} IsServer={nm.IsServer} IsClient={nm.IsClient} " +
                        $"activeScene={UnityEngine.SceneManagement.SceneManager.GetActiveScene().name} " +
                        $"sceneCount={UnityEngine.SceneManagement.SceneManager.sceneCount}");
            MarkNetworkConfig(nm);
        }

        // B35 (Docs/PartySystem/BUGS.md): the host refuses a client whose NetworkConfig hash differs
        // ("NetworkConfig mismatch") and says nothing about which part. Each peer's test log records
        // its own hash and the prefab keys inside it, so two logs of one failed join name the prefab
        // the editors disagree on. Once per Netcode start (a host fires both started events).
        string _markedNetworkConfig;

        void MarkNetworkConfig(NetworkManager nm)
        {
            var config = nm.NetworkConfig;
            if (config?.Prefabs?.NetworkPrefabOverrideLinks == null) return;
            var keys = config.Prefabs.NetworkPrefabOverrideLinks
                .Select(kv => (kv.Key, kv.Value?.Prefab ? kv.Value.Prefab.name : null));
            string detail = DescribeNetworkConfig(config.GetConfig(), keys);
            if (detail == _markedNetworkConfig) return;
            _markedNetworkConfig = detail;
            NetSessionRecorder.Mark("netConfig", detail);
        }

        /// <summary>
        /// "hash=&lt;16 hex&gt; prefabs=&lt;n&gt; &lt;key&gt;:&lt;name&gt; ...", keys sorted as Netcode hashes them.
        /// </summary>
        internal static string DescribeNetworkConfig(ulong configHash, IEnumerable<(uint key, string name)> prefabKeys)
        {
            var sorted = prefabKeys.OrderBy(p => p.key).ToList();
            var sb = new System.Text.StringBuilder(32 + sorted.Count * 24);
            sb.Append("hash=").Append(configHash.ToString("x16")).Append(" prefabs=").Append(sorted.Count);
            foreach (var (key, name) in sorted)
                sb.Append(' ').Append(key).Append(':').Append(string.IsNullOrEmpty(name) ? "?" : name);
            return sb.ToString();
        }

        void OnNetworkStoppedTrace(bool wasHost)
        {
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[NetTrace] Network stopped (wasHost={wasHost}).");
            _markedNetworkConfig = null;
            if (_tracedSceneManager != null)
            {
                _tracedSceneManager.OnSceneEvent -= OnSceneEventTrace;
                _tracedSceneManager = null;
            }
        }

        void OnClientConnectedTrace(ulong clientId)
        {
            var nm = networkManager;
            if (nm == null || !CSDebug.IsVerbose(CSLogChannel.NetworkFlow)) return;
            string peers = nm.IsServer ? $" connected={nm.ConnectedClientsIds.Count}" : string.Empty;
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[NetTrace] Client {clientId} connected (synchronized) - seen by {(nm.IsServer ? "server" : "client")}{peers}.");
        }

        void OnSceneEventTrace(SceneEvent e)
        {
            // A guest's notice that the host is changing scene: hand the trail back in slices while the new scene
            // loads in the background, so the pools' release at the scene change has little left for the load's
            // frame (B45). The host's own pools started at the SOAP scene-transition event, which a guest never gets.
            if (e.SceneEventType == SceneEventType.Load
                && e.LoadSceneMode == UnityEngine.SceneManagement.LoadSceneMode.Single
                && networkManager != null && !networkManager.IsServer)
                InteractivePrismPoolManager.BeginReleaseAllForSceneExit();

            if (!CSDebug.IsVerbose(CSLogChannel.NetworkFlow)) return;
            string done = e.ClientsThatCompleted != null ? $" completed={e.ClientsThatCompleted.Count}" : string.Empty;
            string late = e.ClientsThatTimedOut != null && e.ClientsThatTimedOut.Count > 0 ? $" timedOut={e.ClientsThatTimedOut.Count}" : string.Empty;
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[NetTrace] SceneEvent {e.SceneEventType} scene='{e.SceneName}' mode={e.LoadSceneMode} client={e.ClientId}{done}{late}");
        }

        // --------------------------
        // Session Bootstrapping
        // --------------------------

        // Synchronous by design: nothing here is awaited. ExecuteMultiplayerSetup is the only
        // async work and it is explicitly fire-and-forget, so wrapping this in an async
        // UniTaskVoid added a state machine without changing when any of it ran.
        void OnAuthenticationSignedIn()
        {
            // OFFLINE session (Steam offline mode - see OfflineModeService): the local
            // loopback host IS the session. Never shut it down for matchmaking, and never
            // touch UGS. Wire the Netcode callbacks (idempotent - the scene-placed copy in
            // each game scene needs them too) and, in a game scene, raise SessionStarted so
            // the app state machine reaches InGame exactly as it does online.
            if (gameData.IsOfflineSession)
            {
                EnsureNetcodeCallbacksWired();
                if (gameData.IsMultiplayerMode)
                    gameData.InvokeSessionStarted();
                return;
            }

            EnsureHostStarted();

            if (gameData.IsMultiplayerMode)
            {
                // DestroyPlayerAndVessel() was removed here because it races with
                // ServerPlayerVesselInitializerWithAI.SpawnAIs(). Both run during
                // scene Start(): SpawnAIs() adds AI to gameData.Players, then this
                // method destroys them. Scene-transition cleanup already happens via
                // SceneLoader.LoadSceneAsync() → ResetRuntimeData() + destroyWithScene.
                ExecuteMultiplayerSetup().Forget();
            }
        }

        /// <summary>
        /// Ensures the Bootstrap NetworkManager exists and has this component's Netcode
        /// callbacks (connection approval, client disconnect, transport failure) registered.
        /// Idempotent - re-wires only when the NetworkManager instance changed. Public
        /// because the OFFLINE local host (OfflineModeService) needs the same callback set
        /// before StartHost: the NetworkManager prefab ships ConnectionApproval on, and a
        /// host with no approval callback times out its own local client.
        /// </summary>
        /// <returns>False when no NetworkManager exists (logged); true otherwise.</returns>
        public bool EnsureNetcodeCallbacksWired()
        {
            // NetworkManager should already exist from Bootstrap (DontDestroyOnLoad).
            var nm = NetworkManager.Singleton;
            if (nm == null)
            {
                CSDebug.LogError("[MultiplayerSetup] NetworkManager.Singleton is null - it should exist from the Bootstrap scene.");
                return false;
            }

            // Re-cache and wire callbacks if the NetworkManager instance changed.
            if (networkManager != nm)
            {
                if (networkManager != null)
                {
                    networkManager.ConnectionApprovalCallback -= OnConnectionApprovalCallback;
                    networkManager.OnClientDisconnectCallback -= OnClientDisconnect;
                    networkManager.OnTransportFailure         -= OnTransportFailure;
                    networkManager.OnServerStarted            -= SpectatorSession.ServerClear;
                    UnhookJoinTrace(networkManager);
                }

                networkManager = nm;
                nm.ConnectionApprovalCallback += OnConnectionApprovalCallback;
                nm.OnClientDisconnectCallback += OnClientDisconnect;
                nm.OnTransportFailure         += OnTransportFailure;
                // Client ids restart from 1 on every server start, so the spectator registry
                // must not carry a previous session's ids into the next one.
                nm.OnServerStarted            -= SpectatorSession.ServerClear;
                nm.OnServerStarted            += SpectatorSession.ServerClear;
                HookJoinTrace(nm);
                // Already listening when wired (the offline host, an editor re-entry): the
                // start callback has fired, so hook the live scene manager by hand.
                if (nm.IsListening) OnNetworkStartedTrace();
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-1] [MultiplayerSetup] Wired Netcode callbacks to NetworkManager");
            }

            return true;
        }

        /// <summary>
        /// Ensures the NetworkManager has Netcode callbacks registered and
        /// starts the host exactly once. The NetworkManager lives in the
        /// Bootstrap scene as DontDestroyOnLoad and must already exist.
        /// Subsequent calls are no-ops while the host is already listening.
        /// </summary>
        void EnsureHostStarted()
        {
            // Guard against concurrent calls (e.g. OnSignedIn event + IsSignedIn
            // check both firing before the first call completes).
            if (_hostStartInProgress)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-1] [MultiplayerSetup] EnsureHostStarted SKIPPED (already in progress)");
                return;
            }
            _hostStartInProgress = true;
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-1] [MultiplayerSetup] EnsureHostStarted START");

            try
            {
                if (!EnsureNetcodeCallbacksWired())
                    return;

                var nm = networkManager;

                if (nm.IsListening)
                {
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-1] [MultiplayerSetup] Network already running (IsListening=true), skipping StartHost");
                    return;
                }

#if UNITY_EDITOR
                // MPPM clones run as separate editor processes on the same machine.
                // Each starts its own local host, so they need unique ports to avoid
                // bind conflicts. Relay transport handles actual multiplayer connections.
                if (!CurrentPlayer.IsMainEditor)
                {
                    if (nm.TryGetComponent(out UnityTransport transport))
                    {
                        var tags = CurrentPlayer.Tags;
                        var tagKey = tags != null && tags.Count > 0 ? string.Join("-", tags) : "clone";
                        ushort port = (ushort)(7778 + (ushort)(Math.Abs(tagKey.GetHashCode()) % 100));
                        transport.SetConnectionData("127.0.0.1", port, "0.0.0.0");
                        CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] MPPM clone '{tagKey}' - local host port {port}.");
                    }
                }
#endif

                // Host startup is delegated to HostConnectionService which creates a
                // Relay-backed party session (via CreateSessionAsync + WithRelayNetwork).
                // When Relay is unreachable, AuthenticationSceneController falls back to
                // OfflineModeService, which starts a plain 127.0.0.1 local host instead
                // (Docs/OFFLINE_MODE.md).
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-1] [MultiplayerSetup] Callbacks wired. Waiting for HostConnectionService to start Relay host.");
            }
            finally
            {
                _hostStartInProgress = false;
            }
        }

        private async UniTaskVoid ExecuteMultiplayerSetup()
        {
            // If a party session was already handed off (from the invite/party system),
            // skip shutdown and matchmaking - the Relay transport is already active
            // and both host and client are connected through it.
            if (gameData.ActiveSession != null)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Using existing party session {gameData.ActiveSession.Id}");
                gameData.InvokeSessionStarted();
                return;
            }

            // Shutdown the local host before creating a Relay-based multiplayer session.
            // This is the single intentional transition from local to Relay transport.
            if (networkManager != null && networkManager.IsListening)
            {
                networkManager.Shutdown();
                await UniTask.WaitUntil(() => !networkManager.IsListening);
            }

            // Netcode adopts every un-spawned NetworkObject in the scene the moment this
            // machine becomes a server or a client (see NetworkSceneObjectGuard).
            NetworkSceneObjectGuard.Sweep("before game session create/join");

            // Query sessions for this game mode & player count
            var sessions = await QuerySessions();

            // Filter to sessions that look joinable
            var candidates = sessions?
                .Where(IsJoinableSessionInfo)
                .OrderBy(s => s.Created) // older first; tweak if you like
                .ToList() ?? new List<ISessionInfo>();

            // Try to join the first joinable; if race-filled, keep trying others
            if (candidates.Count > 0 && await TryJoinFirstAvailable(candidates))
                return;

            // Nothing joinable → create a fresh host session
            await StartSessionAsHost();
        }

        // Try join loop that handles race conditions (session fills between query and join)
        private async UniTask<bool> TryJoinFirstAvailable(IList<ISessionInfo> candidates)
        {
            foreach (var s in candidates)
            {
                try
                {
                    await JoinSessionAsClientById(s.Id);
                    return true;
                }
                catch (SessionException sx)
                {
                    CSDebug.LogWarning($"[MultiplayerSetup] Join failed for {s.Id}: {sx.Message} - trying next.");
                    continue;
                }
                catch (Exception ex)
                {
                    CSDebug.LogWarning($"[MultiplayerSetup] Unexpected join error for {s.Id}: {ex.Message} - trying next.");
                    continue;
                }
            }
            return false;
        }

        // Decide if a session is joinable based on info
        private bool IsJoinableSessionInfo(ISessionInfo info)
        {
            if (info == null) return false;

            // Defensive: prefer sessions that are not private/locked and have room
            var hasRoom   = (info.MaxPlayers > 0) && (info.AvailableSlots > 0);
            var notLocked = !info.IsLocked;
            var notPrivate= !info.HasPassword;

            return hasRoom && notLocked && notPrivate;
        }

        private async UniTask StartSessionAsHost()
        {
            var playerProperties  = await GetPlayerProperties();
            var sessionProperties = GetSessionProperties();

            // Hosted in the player's chosen Relay region (Settings > REGION; Auto when none), falling back to Auto once.
            var (session, _) = await RelayRegionPreference.CreateWithFallbackAsync(region =>
            {
                var sessionOpts = new SessionOptions
                {
                    MaxPlayers        = gameData.SelectedPlayerCount.Value,
                    IsLocked          = false,
                    IsPrivate         = false,
                    PlayerProperties  = playerProperties,
                    SessionProperties = sessionProperties
                }.WithRelayNetwork(region);
                return Policy.ExecuteAsync("match:create",
                    () => LobbyReadPacer.DuringSdkSessionCallAsync(
                        async () => await MultiplayerService.Instance.CreateSessionAsync(sessionOpts).AsMainThread()));
            }, "match:create");
            gameData.ActiveSession = session;

            gameData.InvokeSessionStarted();
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Created session {gameData.ActiveSession.Id} with GameMode = {gameData.GameMode}");
        }

        private async UniTask JoinSessionAsClientById(string sessionId)
        {
            var playerProperties = await GetPlayerProperties();

            var joinOpts = new JoinSessionOptions
            {
                PlayerProperties = playerProperties
            };

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Joining session {sessionId}");
            gameData.ActiveSession = await Policy.ExecuteAsync($"match:join:{sessionId}",
                () => LobbyReadPacer.DuringSdkSessionCallAsync(
                    async () => await MultiplayerService.Instance.JoinSessionByIdAsync(sessionId, joinOpts).AsMainThread()));
        }

        // --------------------------
        // Query Sessions (filtered by GameMode, seat count and protocol)
        // --------------------------
        private async UniTask<IList<ISessionInfo>> QuerySessions()
        {
            var gameModeString = gameData.GameMode.ToString();
            var maxPlayers     = gameData.SelectedPlayerCount.Value.ToString();

            // Only sessions made by a build that speaks this build's Netcode protocol (NetProtocol): an old build's
            // session (bare game mode, no protocol) and a newer build's both miss this filter, so the two never meet
            // and the host never has to refuse us with "NetworkConfig mismatch" (B35, launch blocker 6).
            var queryOptions = new QuerySessionsOptions();
            queryOptions.FilterOptions.AddRange(NetProtocol.MatchFilters(gameModeString, maxPlayers, NetProtocol.LocalTag));

            var results = await Policy.ExecuteAsync("match:query",
                async () => await MultiplayerService.Instance.QuerySessionsAsync(queryOptions).AsMainThread());
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Queried {results.Sessions.Count} sessions for GameMode {gameModeString}");
            return results.Sessions;
        }

        // --------------------------
        // NGO Connection Hooks
        // --------------------------

        private void OnConnectionApprovalCallback(NetworkManager.ConnectionApprovalRequest request,
                                                  NetworkManager.ConnectionApprovalResponse response)
        {
            // Last chance to clear stray NetworkObjects before THIS guest synchronizes.
            //
            // The other sweeps all run at a session's START, which covers what existed then and
            // nothing created since. But the index collision that breaks synchronization throws
            // "the moment a host starts OR A CLIENT SYNCHRONIZES" (NetworkSceneObjectGuard's own
            // words), and a host sitting in Menu_Main keeps creating objects for as long as it is
            // up - so a host that took its first guest cleanly could still be poisoned by the
            // time the second one knocked. That is Docs/PartySystem/BUGS.md B5: host + 1 worked,
            // anything after it failed, and the host stayed broken for the rest of the session.
            //
            // Approval is the right hook because it is the last server-side moment before the
            // guest synchronizes, it runs exactly once per join (never per frame), and Sweep is
            // non-destructive to anything live: it skips spawned objects and strips only the
            // DUPLICATES of a hash, keeping one. The producers that leaked here are fixed at
            // source (CellLifeSpawnerBase); this is what makes the NEXT one survivable instead
            // of session-ending.
            if (NetworkManager.Singleton != null && NetworkManager.Singleton.IsServer)
                NetworkSceneObjectGuard.Sweep($"before approving client {request.ClientNetworkId} (host pre-synchronize)");

            // A SPECTATOR announces itself in the approval payload and gets NO Player object -
            // see SpectatorSession. The host's own local connection is never a spectator, whatever
            // its payload says: a stale token could only have been armed by a spectate this machine
            // has since abandoned.
            bool isLocalHost = request.ClientNetworkId == NetworkManager.ServerClientId;
            bool spectator   = !isLocalHost && SpectatorSession.IsSpectatorPayload(request.Payload);
            if (spectator)
            {
                SpectatorSession.ServerRegister(request.ClientNetworkId);
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Approved client {request.ClientNetworkId} as a SPECTATOR (no player object).");
            }

            // A REJOIN (section 103, MatchRejoin) announces the player's UGS id: when the host still holds their seat
            // (their Player, handed to the AI when they dropped), no new Player is made - the seat is handed back on
            // connect (ServerPlayerVesselInitializer.TryReclaimSeat). A rejoin with no seat left is refused here, so
            // the client fails fast and lands back on its menu instead of joining a match it has no ship in.
            bool rejoin = false;
            if (!isLocalHost && !spectator && MatchRejoin.TryParsePayload(request.Payload, out var rejoinUgsId))
            {
                bool hasSeat = MatchRejoin.FindReclaimableSeat(gameData != null ? gameData.Players : null, rejoinUgsId) != null;
                // A Maelstrom between rounds holds no seat for a pilot who left (the hub adopts nobody), but the
                // tournament goes on: the hub takes them back as an ordinary joiner and catches them up.
                if (!hasSeat && MaelstromController.Instance is { TakesBackReturningPilot: true })
                {
                    NetSessionRecorder.Mark("rejoinToHub", request.ClientNetworkId.ToString());
                }
                else if (!hasSeat)
                {
                    NetSessionRecorder.Mark("rejoinRefused", request.ClientNetworkId.ToString());
                    response.Approved = false;
                    response.Reason   = "rejoin: the match has no seat to give back";
                    return;
                }
                else
                {
                    rejoin = true;
                    MatchRejoin.ServerRegister(request.ClientNetworkId, rejoinUgsId);
                }
            }

            NetSessionRecorder.Mark("clientApproved",
                spectator ? $"{request.ClientNetworkId} spectator" : rejoin ? $"{request.ClientNetworkId} rejoin" : request.ClientNetworkId.ToString());
            response.Approved           = true;
            response.CreatePlayerObject = !spectator && !rejoin;
            response.Position           = Vector3.zero;
            response.Rotation           = Quaternion.identity;
            response.PlayerPrefabHash   = null;
        }

        private void OnClientDisconnect(ulong clientId)
        {
            if (networkManager == null) return;

            if (networkManager.IsHost)
            {
                if (clientId != networkManager.LocalClientId)
                {
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Client {clientId} disconnected from host.");
                    NetSessionRecorder.Mark("clientLeft", clientId.ToString());
                    SpectatorSession.ServerUnregister(clientId);
                    MatchRejoin.ServerUnregister(clientId);
                    // Netcode backstop for hard drops (client crash) that may beat the
                    // graceful UGS ISession.PlayerLeaving. Only the Netcode clientId is
                    // available here (no UGS PlayerId), so this reconciles the roster;
                    // invite cleanup is handled by the PlayerLeaving handler / poll.
                    HostConnectionService.Instance?.ReconcilePartyMembersNow();
                }
                return;
            }

            if (clientId == networkManager.LocalClientId)
            {
                string closed = PartyDropReasons.ForClosedLink(networkManager.ShutdownInProgress, networkManager.DisconnectReason);
                NetSessionRecorder.Mark("linkClosed", closed);
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[MultiplayerSetup] Link to the host closed {closed} - bouncing to solo menu.");
                // Host-loss recovery: re-establish our OWN solo host in Menu_Main (works
                // from the lava-lamp menu AND any game scene). Routed through the proven
                // self-rescue instead of gameData.InvokeOnSessionEnded() →
                // SceneLoader.HandleActiveSessionEnd, whose defer-to-server guard hangs the
                // client when the server is gone. See Docs/PartySystem/BUGS.md B10.
                if (PartyInviteController.Instance != null)
                    PartyInviteController.Instance.HandleHostLossAsync("Host disconnected").Forget();
                else
                    gameData.InvokeOnSessionEnded(); // fallback: legacy path
            }
        }

        // --------------------------
        // Player Properties
        // --------------------------
        private async UniTask<Dictionary<string, PlayerProperty>> GetPlayerProperties()
        {
            var playerName = await AuthenticationService.Instance.GetPlayerNameAsync().AsMainThread();

            return new Dictionary<string, PlayerProperty>
            {
                { PLAYER_NAME_PROPERTY_KEY, new PlayerProperty(playerName, VisibilityPropertyOptions.Member) },
            };
        }

        private Dictionary<string, SessionProperty> GetSessionProperties()
        {
            string gameMode   = gameData.GameMode.ToString();
            string maxPlayers = gameData.SelectedPlayerCount.Value.ToString();
            // The game mode is published scoped to this build's protocol, with the protocol beside it, so only a build
            // that can play with this one finds the session (QuerySessions, NetProtocol.MatchFilters).
            return NetProtocol.MatchSessionProperties(
                GAME_MODE_PROPERTY_KEY, gameMode, MAX_PLAYERS_PROPERTY_KEY, maxPlayers, NetProtocol.LocalTag);
        }

        // --------------------------
        // Relay "not connected" (B60)
        // --------------------------
        // A client the host has already dropped (its game froze past the host's 10 s timeout, B36) does not hear
        // about it: Netcode raises nothing, and the transport keeps sending for its own 10 s disconnect timeout while
        // Relay answers every packet "not connected" (about 800 errors). The link cannot come back, so leave now
        // through the same host-loss recovery the timeout would reach 10 s later. A host ignores it: it gets the
        // same answer for a guest that has just left.
        private void OnRelaySaysNotConnected()
        {
            var nm = networkManager != null ? networkManager : NetworkManager.Singleton;
            if (nm == null || !RelayNotConnectedWatch.MeansThisClientWasDropped(nm.IsListening, nm.IsClient, nm.IsServer))
                return;

            CSDebug.LogWarning("[Net] Relay answers 'not connected': the host has already dropped this player. " +
                               "Leaving now instead of waiting out the transport's 10 s timeout (Docs/PartySystem/BUGS.md B60).");
            NetSessionRecorder.Mark("relayDrop", FrameStallWatch.RecordRelayDrop() + "; client, Relay answered 'not connected'");

            if (PartyInviteController.Instance != null)
                PartyInviteController.Instance.HandleHostLossAsync(ConnectionLostReason).Forget();
            else
                gameData.InvokeOnSessionEnded(); // fallback: legacy path, as in OnClientDisconnect
        }

        // --------------------------
        // Transport Failure Handler
        // --------------------------
        // Netcode raises this on the main thread, but the UGS awaits below hand the
        // continuation to the ThreadPool unless each one carries .AsMainThread() - and
        // everything after them (networkManager.Shutdown, the scene reload, the SOAP
        // raises inside HandleHostLossAsync) is main-thread-only. This handler is wired
        // at sign-in (EnsureNetcodeCallbacksWired), so it is live in Menu_Main, where a
        // transport hiccup while partied is exactly the "random crash" shape
        // Docs/THREADING.md exists to prevent.
        private async void OnTransportFailure()
        {
            try
            {
                CSDebug.LogWarning("[Net] Transport failure - bouncing to solo menu.");
                // B36: Relay drops a player it has not heard from for ~10 s, and the transport only pings
                // from the main thread. Name the freeze this drop most likely followed, if any.
                NetSessionRecorder.Mark("relayDrop", FrameStallWatch.RecordRelayDrop());

                // Same self-rescue as host-loss: tear down, shut down NM, reload Menu_Main,
                // and recreate our OWN solo host (EnsurePartySessionAsync). The legacy path
                // below shut NM down but never recreated the solo session, leaving a hostless
                // menu. See Docs/PartySystem/BUGS.md B10.
                if (PartyInviteController.Instance != null)
                {
                    await PartyInviteController.Instance.HandleHostLossAsync(ConnectionLostReason);
                    return;
                }

                // Fallback (PartyInviteController unavailable): legacy teardown.
                if (gameData.ActiveSession != null)
                {
                    if (gameData.ActiveSession.IsHost)
                        await gameData.ActiveSession.AsHost().DeleteAsync().AsMainThread();
                    else
                        await gameData.ActiveSession.LeaveAsync().AsMainThread();

                    gameData.ActiveSession = null;
                }

                if (networkManager != null)
                    networkManager.Shutdown();

                await UniTask.Delay(500, DelayType.UnscaledDeltaTime);
                gameData.InvokeOnSessionEnded();
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[Net] Transport failure handling error: {e}");
            }
        }
    }
}
