using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Gameplay;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.SceneManagement;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Reflex.Attributes;

namespace CosmicShore.Gameplay
{
    public abstract class MultiplayerMiniGameControllerBase : MiniGameControllerBase
    {
        [Inject] private SceneTransitionManager _sceneTransitionManager;
        [Inject] private CosmicShore.Core.SceneLoader _sceneLoader;
        [Inject] private HostConnectionDataSO _hostConnectionData;

        protected virtual int InitDelayMs => 1000;
        private bool _isResetting;

        [Header("Element ladder (I3 team crystals)")]
        [Tooltip("Crystals of the game's element each team gets from I3 up (the standard element ladder, " +
                 "ElementLadderCrystals; Garrett 2026-11-16). Each is taken only by its team and regrows. 0 turns the " +
                 "rung off for this mode.")]
        [SerializeField, Min(0)] int ladderCrystalsPerTeam = 4;

        [Tooltip("Seconds after a team's ladder crystal is taken before it grows back in the same place.")]
        [SerializeField, Min(0.5f)] float ladderCrystalRegrowSeconds = 12f;

        /// <summary>The I3 rung's crystals per team (<see cref="ElementLadderCrystals"/>).</summary>
        public int LadderCrystalsPerTeam => ladderCrystalsPerTeam;

        /// <summary>The I3 rung's regrow delay (<see cref="ElementLadderCrystals"/>).</summary>
        public float LadderCrystalRegrowSeconds => ladderCrystalRegrowSeconds;

        /// <summary>
        /// True for a mode that lays its own team crystals at I3 (Harvest, Shatterplane), so the platform's
        /// <see cref="ElementLadderCrystals"/> stands down.
        /// </summary>
        public virtual bool LaysOwnLadderCrystals => false;

        /// <summary>
        /// Where the I3 rung puts <paramref name="team"/>'s <paramref name="count"/> crystals, drawn from
        /// <paramref name="rng"/> (the same stream on every peer). Default: scattered through the cell between the
        /// nucleus and the membrane. A mode with a better answer (a race: beside its rings) overrides it.
        /// </summary>
        public virtual void CollectLadderCrystalPoints(Domains team, int count, System.Random rng, List<Vector3> into)
        {
            var cell = FindAnyObjectByType<Cell>();
            if (!cell) return;
            float outer = cell.MembraneRadius * 0.8f;
            float inner = Mathf.Min(outer * 0.5f, cell.NucleusWorldRadius * 1.5f);
            ElementLadderCrystals.ScatterInShell(cell.transform.position, inner, outer, count, rng, into);
        }

        /// <summary>
        /// When true, Play Again performs a full network scene reload instead of an in-place reset.
        /// Override to true in game modes where the environment doesn't fully reset in-place
        /// (e.g., SkimRace with flora/fauna spawning).
        /// </summary>
        protected virtual bool UseSceneReloadForReplay => false;

        /// <summary>
        /// Guest: a new match's scene is here, so what the host sent for the LAST one no longer counts. Only the host runs
        /// <see cref="GameDataSO.ResetRuntimeData"/> between matches; without this a guest's cell finds the old world, course
        /// and "synced" flag still set, chooses before the new config lands, and keeps the old arena for the whole match.
        /// </summary>
        public static void ForgetHostConfig(GameDataSO gameData)
        {
            gameData.GameConfigSynced = false;
            gameData.CourseVariant = -1;
            gameData.World = null;
        }

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();

            RearmGameStartStatsReset();   // fresh scene = fresh game

            // Before the host's config for THIS match can arrive: Netcode holds an object's messages until it has spawned.
            if (!IsServer) ForgetHostConfig(gameData);

            // Fair play (Threat Board T4, T9): every peer reports each match to the server.
            if (CosmicShore.Core.MatchReportGate.IsActive) MatchReporter.Attach(gameObject, gameData);

            LoadInsights.Mark($"Game controller spawned ({GetType().Name}, IsServer={IsServer})");

            if (IsServer)
            {
                gameData.OnMiniGameTurnEnd.OnRaised += HandleTurnEnd;
                gameData.OnSessionStarted.OnRaised += SubscribeToSessionEvents;

                // The ready gate is re-decided when the ROSTER changes, not only when somebody
                // presses - otherwise a player leaving mid-wait strands everyone else at the ready
                // screen permanently. See EvaluateReadyGate.
                if (NetworkManager.Singleton != null)
                    NetworkManager.Singleton.OnClientDisconnectCallback += HandleClientDisconnectedForReadyGate;

                StampMatchEnvelope();

                // The course variant, drawn ONCE per match before the broadcast below carries it (a Cell that
                // chooses its config by it waits for this; see CellTypeChoiceOptions.CourseVariantWise). A mode
                // may already have drawn it on the way here (Regatta's start line asks for the circuit during
                // the spawn chain), so an existing draw stands.
                if (gameData.CourseVariant < 0) gameData.CourseVariant = DrawCourseVariant();

                // The world the host picked for this match, for the same broadcast (Cell.World.cs builds it).
                gameData.DrawWorld();

                // The server IS the authority, so its config is synced by definition. Set before
                // the broadcast: Cell.AssignConfig gates its (sticky) IntensityWise choice on this
                // flag, and on the host that choice can happen at any point after this frame.
                gameData.GameConfigSynced = true;

                // Sync game config to all clients now that we're in the game scene.
                // Previously this was done by SceneLoader via ClientRpc before scene load,
                // but SceneLoader is now a plain MonoBehaviour (no RPCs).
                VesselStartingElements.Pack(gameData.StartingElements,
                    out var startClasses, out var startIntensities, out var startLevels);
                SyncGameConfigToClients_ClientRpc(
                    gameData.SceneName,
                    (int)gameData.GameMode,
                    gameData.IsMultiplayerMode,
                    (int)gameData.selectedVesselClass.Value,
                    gameData.SelectedIntensity.Value,
                    gameData.SelectedPlayerCount.Value,
                    gameData.RequestedAIBackfillCount,
                    gameData.RequestedDomainCount,
                    gameData.IsMaelstromMode,
                    gameData.ComebackRatePerScoreDeficit,
                    gameData.MatchId,
                    gameData.PartyId,
                    gameData.InviteTriggered,
                    gameData.IsArenaMatch,
                    startClasses, startIntensities, startLevels,
                    gameData.CourseVariant,
                    gameData.DrawWorld()
                );
            }

            // CLIENT: ask for the config rather than only hoping to catch the server's broadcast.
            // That broadcast is fired from the SERVER's OnNetworkSpawn - the instant the SERVER
            // finished loading the scene - with no ack, no retry and no NetworkVariable fallback,
            // and NGO only holds a message for an object that has not spawned yet for
            // SpawnTimeout (10s). A client on a long link loading a heavy scene can miss that
            // window entirely, and then it never learns the intensity: Cell.AssignConfig latches
            // its sticky IntensityWise choice on GameConfigSynced, so the client silently BUILDS
            // A DIFFERENT ARENA than the host for the whole match. The pull mirrors
            // ClientPlayerVesselInitializer's roster pull and closes the race in the one
            // direction that matters, because a client always spawns before it can ask.
            if (!IsServer)
                RequestGameConfig_ServerRpc();

            // REQUIRED for every party game: the elemental comeback system. Scene-authored
            // instances are respected; a scene that forgot one gets it created and configured
            // for this game mode (comeback runs locally on every machine, so this executes on
            // host and clients alike). Its deficit is the mode's own ScoringRuleSO.DomainValue;
            // UseGolfRules travels with it only for the legacy rule-less Score fallback.
            //
            // The comeback reads gameData.ScoringRule, and GameDataSO outlives the scene - so a
            // rule-less legacy mode launched after a rule-scored one would otherwise inherit the
            // PREVIOUS mode's rule and catch up on its stat. Every subclass that has a rule
            // publishes it immediately after this base call returns, so clearing here costs none
            // of them anything.
            gameData.ScoringRule = null;
            ElementalComebackSystem.EnsureExists(gameObject, gameData, UseGolfRules);

            InitializeAfterDelay().Forget();
        }

        public override void OnNetworkDespawn()
        {
            if (IsServer)
            {
                gameData.OnMiniGameTurnEnd.OnRaised -= HandleTurnEnd;
                gameData.OnSessionStarted.OnRaised -= SubscribeToSessionEvents;

                if (NetworkManager.Singleton != null)
                    NetworkManager.Singleton.OnClientDisconnectCallback -= HandleClientDisconnectedForReadyGate;
            }
            ResetReadyGate();
            ResetRematchVotes();

            // A replay fade still armed (the vessel never readied) must not outlive this
            // controller: GameDataSO does, and the next scene's OnClientReady would call into it.
            gameData.OnClientReady.OnRaised -= FadeFromBlackOnReplay;
            
            UnsubscribeFromSessionEvents();
            
            base.OnNetworkDespawn();
        }

        // ---------------- Session Management ----------------

        void SubscribeToSessionEvents()
        {
            if (gameData.ActiveSession == null)
                return;
                
            gameData.ActiveSession.Deleted += UnsubscribeFromSessionEvents;
            gameData.ActiveSession.PlayerLeaving += OnPlayerLeavingFromSession;
        }

        void UnsubscribeFromSessionEvents()
        {
            if (gameData.ActiveSession == null)
                return;
                
            gameData.ActiveSession.Deleted -= UnsubscribeFromSessionEvents;
            gameData.ActiveSession.PlayerLeaving -= OnPlayerLeavingFromSession;
        }

        /// <summary>
        /// Called when a player leaves the session.
        /// Override to handle player disconnection logic.
        /// </summary>
        protected virtual void OnPlayerLeavingFromSession(string clientId) 
        {
            // Base implementation does nothing
        }

        /// <summary>
        /// Runs Initialize() after a small delay (server only).
        /// </summary>
        async UniTaskVoid InitializeAfterDelay()
        {
            // The arena build is ANNOUNCED from here until InitializeGame has started it: the connecting
            // panel can come up inside the InitDelayMs wait, and without this bracket its arena-ready gate
            // sees nothing pending and can release on an empty arena. Its 4 s minimum used to hide that
            // window; the bracket lets the minimum shrink (Docs/MENU_REDESIGN_B.md section 99.3).
            PrismTrailBuilder.BeginArenaBuild();
            bool buildAnnounced = true;
            try
            {
                // On replay scene reload, fade in once the player vessel is ready.
                // Runs on ALL machines (server + clients) since each needs to fade their own overlay.
                //
                // Subscribed BEFORE the InitDelayMs wait, not after it: on a reload the persistent
                // human Players are re-processed at the vessel initializer's OnNetworkSpawn and the
                // host's vessel spawns after preSpawnDelayMs (~200 ms; a client's pair lands after
                // postSpawnDelayMs too), so OnClientReady fires inside the 1000 ms window.
                // Subscribed after it, the fade was missed and Play Again left the screen black.
                // The fade itself still waits for InitializeGame below, so it never reveals the
                // scene earlier than before.
                _replayGameInitialized = false;
                _replayFadeDeferred = false;
                if (gameData.IsReplayReload)
                {
                    gameData.IsReplayReload = false;
                    gameData.OnClientReady.OnRaised -= FadeFromBlackOnReplay;
                    gameData.OnClientReady.OnRaised += FadeFromBlackOnReplay;
                }

                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-7] [MultiplayerMiniGameBase] InitializeAfterDelay - waiting {InitDelayMs}ms, IsServer={IsServer}");
                using (LoadInsights.Measure(LoadInsightCategory.ScriptedDelay,
                           $"InitDelayMs gate before InitializeGame ({InitDelayMs}ms)", isWait: true))
                {
                    // Bound to this controller: destroyed inside the wait (a client bounced by host
                    // loss, a quick quit), InitializeGame would otherwise fire into the NEXT scene's
                    // listeners and the server branch would run on a dead controller.
                    await UniTask.Delay(InitDelayMs, DelayType.UnscaledDeltaTime,
                        cancellationToken: this.GetCancellationTokenOnDestroy());
                }

                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-7] [MultiplayerMiniGameBase] Calling gameData.InitializeGame(). Players.Count={gameData.Players.Count}");
                using (LoadInsights.Measure(LoadInsightCategory.GameFlow,
                           "InitializeGame raise (inline listeners: cell, spawn adapters, HUD…)"))
                {
                    gameData.InitializeGame();
                }
                buildAnnounced = false;
                PrismTrailBuilder.EndArenaBuild();

                // The replay fade-in, if OnClientReady already arrived during the wait.
                _replayGameInitialized = true;
                if (_replayFadeDeferred)
                {
                    _replayFadeDeferred = false;
                    RevealAfterReplayReload();
                }

                // Transition ApplicationStateMachine: LoadingGame → InGame, on EVERY peer.
                // Without this, the loading screen overlay persists because no
                // scene-placed MultiplayerSetup fires InvokeSessionStarted(). The app state is
                // local to each machine, so a client needs its own raise: when only the server
                // raised it, every guest sat in LoadingGame for the whole match and logged
                // "Invalid transition: LoadingGame → GameOver" at each game's end (Yash's guest,
                // every match of the 2026-12-02 test with Caleb). The raise's one other listener,
                // SubscribeToSessionEvents, is subscribed on the server only.
                // Safe: ApplicationStateMachine validates transitions and no-ops on invalid ones.
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-7] [MultiplayerMiniGameBase] InvokeSessionStarted (AppState → InGame), IsServer={IsServer}");
                gameData.InvokeSessionStarted();

                if (!IsServer)
                {
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-7] [MultiplayerMiniGameBase] Not server, skipping round setup");
                    return;
                }

                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-7] [MultiplayerMiniGameBase] Server: SetupNewRound()");
                SetupNewRound();
            }
            catch (OperationCanceledException)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-7] [MultiplayerMiniGameBase] InitializeAfterDelay CANCELLED");
                // Task was cancelled, ignore
            }
            finally
            {
                // A wait cancelled (or a throw) before InitializeGame must not wedge the next gate.
                if (buildAnnounced) PrismTrailBuilder.EndArenaBuild();
            }
        }
        
        /// <summary>
        /// Host-only: stamps the identifiers that group players into one game instance.
        /// Runs once per game launch, before the config broadcast.
        ///
        /// player_ids is deliberately NOT stamped here - at OnNetworkSpawn the roster has not
        /// settled. It is derived at game_started from replicated Player NetworkObjects and
        /// sorted, so every peer computes the same set from the same replicated state.
        /// See Docs/Analytics/DATA_ARCHITECTURE.md §6.
        /// </summary>
        void StampMatchEnvelope()
        {
            gameData.MatchId = Guid.NewGuid().ToString("N");
            gameData.PartyId = ResolvePartyId();
            gameData.InviteTriggered = _hostConnectionData != null && _hostConnectionData.PartyFormedByInvite;
        }

        /// <summary>
        /// The Relay party session id, shared by everyone in the session. Falls back to the
        /// match id for a solo session with no active session object, so the field is never
        /// empty and solo games do not all collapse into one group.
        /// </summary>
        string ResolvePartyId()
        {
            var session = gameData.ActiveSession;
            if (session != null && !string.IsNullOrEmpty(session.Id))
                return session.Id;

            return gameData.MatchId;
        }

        // ---------------- Turn & Round Flow ----------------

        protected override void OnCountdownTimerEnded()
        {
            if (!IsServer)
                return;
                
            // Server activates players and starts turn
            OnCountdownTimerEnded_ClientRpc();
        }
        
        [ClientRpc]
        void OnCountdownTimerEnded_ClientRpc()
        {
            // THE GAME STARTS HERE, so the score starts here. Zero every player's stats before
            // the first turn begins: StatsManager has no turn gate, so it has been recording
            // since the scene's network spawn - through the arena build, the vessel spawns and
            // the countdown. Without this a match could start with players already above zero.
            //
            // Once per GAME, not per turn: modes with several turns per round accumulate across
            // them deliberately, and wiping at every countdown would erase earlier turns.
            //
            // Runs on every peer (this is the ClientRpc, not the server-only branch above) so a
            // client's local mirror is cleared too - the server's replicated zero only fires
            // OnValueChanged when the value actually changes, so it cannot fix a client that
            // drifted on its own.
            ZeroStatsForGameStartOnce();

            // The standard element ladder's I3 rung: each team's own crystals of the game's element, laid locally and
            // identically on every peer (ElementLadderCrystals; nothing below I3, on an arena card or in a mode that
            // lays its own).
            ElementLadderCrystals.EnsureOn(this, gameData).Lay();

            gameData.SetPlayersActive();
            gameData.StartTurn();
            EnsureLocalHumanCanMove();
        }

        /// <summary>
        /// Defensive: after replay, <see cref="Player.StartPlayer"/> sometimes
        /// races with the pair-initialization pipeline and the Paused NetworkVariable
        /// write from <see cref="Player.ResetForPlay"/> (Paused=true) isn't reliably
        /// cleared before input is needed on a non-host client. Explicitly drive
        /// the local human's input state to active here so the client can move
        /// their vessel as soon as the turn starts.
        /// </summary>
        protected void EnsureLocalHumanCanMove()
        {
            var local = gameData.LocalPlayer;
            if (local == null || local.IsInitializedAsAI) return;

            var inputController = local.InputController;
            if (inputController == null) return;

            inputController.SetPause(false);
            inputController.SetIdle(false);

            if (local.Vessel != null)
                local.Vessel.VesselStatus.IsStationary = false;
        }
        
        /// <summary>
        /// Handles turn end event from server.
        /// </summary>
        void HandleTurnEnd()
        {
            if (!IsServer)
                return;

            SyncTurnEnd_ClientRpc();
            ExecuteServerTurnEnd();
        }
        
        [ClientRpc]
        void SyncTurnEnd_ClientRpc()
        {
            if (!IsServer)
                gameData.InvokeGameTurnConditionsMet();

            if (ShouldResetPlayersOnTurnEnd)
                gameData.ResetPlayers();

            OnTurnEndedCustom();
        }
        
        void ExecuteServerTurnEnd()
        {
            gameData.TurnsTakenThisRound++;

            if (gameData.TurnsTakenThisRound >= numberOfTurnsPerRound)
                ExecuteServerRoundEnd();
            else 
                SetupNewTurn();
        }

        void ExecuteServerRoundEnd()
        {
            if (!IsServer)
                return;
            
            // Notify all clients
            SyncRoundEnd_ClientRpc();
            gameData.RoundsPlayed++;
            gameData.InvokeMiniGameRoundEnd();
            
            OnRoundEndedCustom();
            
            if (HasEndGame && gameData.RoundsPlayed >= numberOfRounds)
                ExecuteServerGameEnd();
            else
                SetupNewRound();
        }

        [ClientRpc]
        void SyncRoundEnd_ClientRpc()
        {
            if (IsServer) return;
            gameData.RoundsPlayed++;
            gameData.InvokeMiniGameRoundEnd();
            OnRoundEndedCustom();
        }
        
        void ExecuteServerGameEnd()
        {
            if (!IsServer)
                return;
                
            SyncGameEnd_ClientRpc();
        }
        
        [ClientRpc]
        void SyncGameEnd_ClientRpc()
        {
            // The match is over: nothing to rejoin (section 103). A Maelstrom is not over - the next round follows -
            // so a guest keeps the TOURNAMENT on file instead, and a crash or a Leave between rounds can come back.
            if (gameData.IsMaelstromMode && !IsServer) MatchRejoin.Remember(gameData.PartyId, GameModes.Maelstrom);
            else MatchRejoin.Forget();
            if (!ShowEndGameSequence) return;

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules); 
            
            gameData.InvokeWinnerCalculated();
            gameData.InvokeMiniGameEnd();
        }

        protected override void SetupNewTurn()
        {
            base.SetupNewTurn();
            
            if (IsServer)
                ShowReadyButton_ClientRpc();
        }
        
        protected override void SetupNewRound()
        {
            base.SetupNewRound();

            // On the first round (RoundsPlayed==0), MiniGameHUD controls
            // ReadyButton visibility after the pre-game cinematic finishes.
            // On subsequent rounds, show it immediately.
            if (IsServer && gameData.RoundsPlayed > 0)
                ShowReadyButton_ClientRpc();
        }
        
        [ClientRpc]
        void ShowReadyButton_ClientRpc()
        {
            RaiseToggleReadyButtonEvent(true);
        }

        // ---------------- Rematch vote ----------------

        /// <summary>
        /// How many players have asked for a rematch on the current scoreboard.
        ///
        /// <para>
        /// Play Again is host-authoritative - one player's replay forces everyone into it - so a
        /// client's press cannot BE the restart. But hiding the button left a client with no way to
        /// say "again", which is the most common thing anybody wants to say at a scoreboard, and it
        /// put the host in the position of guessing. So a client's press is a VOTE: it is recorded,
        /// announced to everyone as a toast, and the host decides.
        /// </para>
        ///
        /// <para>The record used to be a server-side <c>HashSet</c> of client ids here, with only
        /// the COUNT broadcast. That answered "how many" and never "who", so the host got a number
        /// on a button and a toast that had already scrolled away - and the set was a second place
        /// a disconnect had to be pruned from. The vote now lives on the VOTER
        /// (<see cref="Player.NetRematchVote"/>): the identity is replicated state every peer can
        /// read and draw a face from, the count is a derivation that cannot drift from it, and a
        /// leaver drops out for free when their Player despawns and leaves the roster.</para>
        /// </summary>
        public int RematchVoteCount
        {
            get
            {
                int votes = 0;
                var players = gameData != null ? gameData.Players : null;
                if (players == null) return 0;
                for (int i = 0; i < players.Count; i++)
                {
                    var p = players[i];
                    if (p == null || p.IsInitializedAsAI) continue;
                    if (p.HasVotedRematch) votes++;
                }
                return votes;
            }
        }

        /// <summary>Raised on every peer when the tally changes, so the host's button can react.</summary>
        public event System.Action<int, int> OnRematchVotesChanged;

        [ServerRpc(RequireOwnership = false)]
        internal void RequestRematch_ServerRpc(string playerName, int domain, ServerRpcParams rpcParams = default)
        {
            if (!IsServer) return;

            // Keyed on the RPC's OWN sender id, never on anything the client sent, so a client can
            // only ever vote for itself - the same rule the stat-report round trips follow.
            var voter = FindVoter(rpcParams.Receive.SenderClientId);
            if (voter == null)
            {
                CSDebug.LogWarning($"[MultiplayerController] Rematch vote from client {rpcParams.Receive.SenderClientId} has no Player - ignored.");
                return;
            }

            // A player leaning on the button votes once: the flag IS the dedupe.
            if (voter.HasVotedRematch) return;
            voter.SetRematchVoteServer(true);

            int humans = SpectatorSession.CountHumanClients(NetworkManager.Singleton);
            AnnounceRematchVote_ClientRpc(playerName, domain, RematchVoteCount, humans);
        }

        /// <summary>
        /// A guest's NEXT on a Maelstrom scoreboard (Shombith, 2026-12-08). The party moves on the host's Continue,
        /// so like a rematch press this is a vote: the same per-Player flag, counted on the host's button. It never
        /// raises the rematch toast - nobody asked for this game again. The flag is cleared when this controller
        /// despawns, which the next round's load does.
        /// </summary>
        [ServerRpc(RequireOwnership = false)]
        internal void RequestNextRound_ServerRpc(ServerRpcParams rpcParams = default)
        {
            if (!IsServer) return;

            var voter = FindVoter(rpcParams.Receive.SenderClientId);
            if (voter == null)
            {
                CSDebug.LogWarning($"[MultiplayerController] Next vote from client {rpcParams.Receive.SenderClientId} has no Player - ignored.");
                return;
            }
            if (voter.HasVotedRematch) return;
            voter.SetRematchVoteServer(true);

            AnnounceVoteTally_ClientRpc(RematchVoteCount, SpectatorSession.CountHumanClients(NetworkManager.Singleton));
        }

        [ClientRpc]
        void AnnounceVoteTally_ClientRpc(int votes, int humans) => OnRematchVotesChanged?.Invoke(votes, humans);

        /// <summary>
        /// The Player behind a connection. Resolved through the connection's own
        /// <c>PlayerObject</c> first because that is exact: AI share the HOST's OwnerClientId, so
        /// a roster scan on owner id alone can hand back a bot for the host's own vote.
        /// </summary>
        Player FindVoter(ulong clientId)
        {
            var nm = NetworkManager.Singleton;
            if (nm != null && nm.ConnectedClients.TryGetValue(clientId, out var client))
            {
                var playerObj = client.PlayerObject;
                if (playerObj != null && playerObj.TryGetComponent<Player>(out var owned) && owned.IsSpawned)
                    return owned;
            }

            var players = gameData != null ? gameData.Players : null;
            if (players == null) return null;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p.IsSpawned && !p.IsInitializedAsAI && p.OwnerClientId == clientId)
                    return p;
            return null;
        }

        [ClientRpc]
        void AnnounceRematchVote_ClientRpc(string playerName, int domain, int votes, int humans)
        {
            GameToastAPI.Post(GameToastSituation.RematchRequested, (Domains)domain,
                playerName, votes.ToString(), humans.ToString());
            OnRematchVotesChanged?.Invoke(votes, humans);
        }

        /// <summary>
        /// Clears the tally - a new game is not carrying the last one's votes. Server-side the
        /// flags themselves are cleared (they are replicated state, so a stale one would put a
        /// face on the next scoreboard); every peer drops its local view through the event.
        /// </summary>
        protected void ResetRematchVotes()
        {
            if (IsServer)
            {
                var players = gameData != null ? gameData.Players : null;
                if (players != null)
                    for (int i = 0; i < players.Count; i++)
                        if (players[i] is Player p) p.SetRematchVoteServer(false);
            }

            OnRematchVotesChanged?.Invoke(0, 0);
        }

        // ---------------- Ready gate (shared) ----------------

        /// <summary>
        /// WHICH clients have pressed Ready this turn, server-side.
        ///
        /// <para>
        /// This lives on the BASE because it was written twice - once in
        /// <c>MultiplayerDomainGamesController</c>, once in the retired <c>CoOpWildlifeBlitzMiniGame</c> - and
        /// both copies carried the same two defects. Two copies of a rule is how the second one
        /// gets forgotten, and a third mode would have written a third.
        /// </para>
        ///
        /// <para>
        /// Defect 1: both kept a bare COUNT, so a double-press (a rebound tap, or a Ready button
        /// not yet hidden on a laggy client) satisfied the gate on behalf of somebody who had not
        /// pressed, and the match started without them. Keying on the sender makes a press
        /// idempotent.
        /// </para>
        ///
        /// <para>
        /// Defect 2, the expensive one: the gate was only ever evaluated INSIDE the press RPC,
        /// against a human count read live at that instant. So when a player left, dropped or
        /// crashed while the others were waiting on them, the comparison that would now pass was
        /// never run again. Three humans, two pressed, the third leaves - and the remaining two sit
        /// at the ready screen FOREVER: the match cannot start, nothing logs, nothing times out.
        /// A count is a snapshot of an answer; the ROSTER is the question, and it keeps changing -
        /// so the gate is re-decided whenever the roster does.
        /// </para>
        /// </summary>
        readonly HashSet<ulong> _readyClients = new();

        /// <summary>Records a Ready press. Idempotent per client.</summary>
        protected void MarkClientReady(ulong clientId)
        {
            if (!IsServer) return;
            _readyClients.Add(clientId);
        }

        /// <summary>Clears the gate - a new turn/round starts with nobody ready.</summary>
        protected void ResetReadyGate()
        {
            _readyClients.Clear();
        }

        /// <summary>
        /// Re-decides whether the turn can start, from the CURRENT roster. Called on every Ready
        /// press AND on every client disconnect. Calls <see cref="OnAllPlayersReady"/> exactly once
        /// per satisfied gate, then clears it.
        /// </summary>
        protected void EvaluateReadyGate(string because)
        {
            if (!IsServer) return;

            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsListening) return;

            // A running turn has no gate to pass: it opened before the countdown and closes at the next turn.
            if (gameData.IsTurnRunning) return;

            // Departed clients are pruned rather than trusted: the set is keyed on client id and a
            // stale entry would let the gate pass on behalf of somebody who is gone.
            _readyClients.RemoveWhere(id => !IsClientConnected(nm, id));

            // Connected clients minus SPECTATORS: humans who own a Ready button (AI never connect,
            // viewers never press).
            int humanCount = SpectatorSession.CountHumanClients(nm);

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                $"[FLOW-9] [{GetType().Name}] Ready gate ({because}): {_readyClients.Count}/{humanCount}");

            // humanCount can legitimately reach 0 - the last human left and only AI remain. Starting
            // a countdown for nobody is worse than holding, and this host is on its way out anyway.
            if (humanCount <= 0) return;

            if (_readyClients.Count < humanCount) return;

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                $"[FLOW-9] [{GetType().Name}] All players ready - starting countdown.");
            NetSessionRecorder.Mark("readyGate", $"{GetType().Name}: {because}");
            _readyClients.Clear();
            OnAllPlayersReady();
        }

        /// <summary>What a mode does once every human has pressed Ready. Server-side.</summary>
        protected virtual void OnAllPlayersReady() { }

        /// <summary>
        /// Is <paramref name="clientId"/> still in the server's connected roster? False for a null
        /// NetworkManager, so a caller need not null-check first.
        /// </summary>
        /// <remarks>
        /// Deliberately an indexed scan rather than <c>nm.ConnectedClientsIds.Contains(id)</c>.
        /// <c>ConnectedClientsIds</c> is an <see cref="IReadOnlyList{T}"/>, whose <c>Contains</c>
        /// lives in <c>System.Linq</c> - which this file does not import. Without it the compiler
        /// binds to <c>MemoryExtensions.Contains(ReadOnlySpan&lt;char&gt;, ...)</c> and fails with a
        /// missing <c>comparisonType</c> argument: an error that names a SPAN API for a LIST call
        /// and points at neither the collection nor the absent using. Indexing needs no using,
        /// allocates no enumerator, and matches <see cref="SpectatorSession.CountHumanClients"/>,
        /// which walks the same roster the same way.
        /// </remarks>
        static bool IsClientConnected(NetworkManager nm, ulong clientId)
        {
            if (nm == null) return false;
            var ids = nm.ConnectedClientsIds;
            for (int i = 0; i < ids.Count; i++)
                if (ids[i] == clientId) return true;
            return false;
        }

        void HandleClientDisconnectedForReadyGate(ulong clientId)
        {
            if (!IsServer) return;

            // Netcode fires this BEFORE the id leaves ConnectedClientsIds on some paths, so drop it
            // here as well as in the prune - the gate must never count a departed player's vote.
            _readyClients.Remove(clientId);
            EvaluateReadyGate($"client {clientId} disconnected");
        }

        // ---------------- Reset / Replay Logic ----------------

        protected override void OnResetForReplay()
        {
            // A replay is a new GAME: re-arm the game-start zeroing so the next countdown
            // clears whatever the finished match left behind.
            RearmGameStartStatsReset();
        }

        /// <summary>
        /// Entry point for Scoreboard / PauseMenu "Play Again" button.
        /// Only the host can trigger a replay - all clients are forced to follow.
        /// </summary>
        public override void RequestReplay()
        {
            if (!IsServer)
            {
                CSDebug.LogWarning("[MultiplayerController] RequestReplay ignored - only the host can restart the game.");
                return;
            }
            ExecuteReplaySequence();
        }

        void ExecuteReplaySequence()
        {
            if (_isResetting) return;
            _isResetting = true;

            // The votes asked for THIS replay and it is now happening. Cleared here rather than in
            // either branch below because only one of them reloads the scene (which would clear
            // them via PrepareForNewScene) - the in-place path keeps the same Player objects.
            ResetRematchVotes();

            if (UseSceneReloadForReplay && IsServer)
                ExecuteSceneReloadReplay().Forget();
            else
                ResetForReplay_ClientRpc();
        }

        /// <summary>
        /// Full scene reload path for Play Again. Fades to black on all clients,
        /// clears vessel references, then reloads the scene via Netcode.
        /// All environment objects (flora, fauna, track, crystals) are destroyed
        /// with the scene and recreated fresh on reload.
        /// </summary>
        private async UniTaskVoid ExecuteSceneReloadReplay()
        {
            try
            {
                gameData.IsReplayReload = true;

                // Fade to black on all clients before scene reload
                PrepareForSceneReload_ClientRpc();

                // Wait for fade to complete. Bound to this controller: destroyed inside the wait
                // (a quit, a host loss), the reload never happens, so the replay flag is put back
                // rather than left set for the next session to read.
                if (await UniTask.Delay(500, DelayType.UnscaledDeltaTime, cancellationToken: this.GetCancellationTokenOnDestroy())
                                 .SuppressCancellationThrow())
                {
                    gameData.IsReplayReload = false;
                    return;
                }

                foreach (var player in gameData.Players)
                {
                    if (player is Player netPlayer && netPlayer.IsSpawned)
                        netPlayer.NetVesselId.Value = 0;
                }

                // AI players/vessels are spawned with destroyWithScene=false and must be
                // explicitly despawned before the reload, otherwise SpawnAIs creates duplicates.
                // Despawn players before vessels - same order as SceneLoader.ClearPlayerVesselReferences.
                for (int i = gameData.Players.Count - 1; i >= 0; i--)
                {
                    if (gameData.Players[i] is Player aiPlayer
                        && aiPlayer.IsSpawned
                        && aiPlayer.NetIsAI.Value)
                    {
                        aiPlayer.NetworkObject.Despawn(true);
                    }
                }

                // A vessel a guest owns is taken back first and goes once the guest's writes to it have
                // landed, so none of them reaches a host that no longer has it (B53, SceneExitDespawn).
                var vesselObjects = new List<NetworkObject>(gameData.Vessels.Count);
                for (int i = gameData.Vessels.Count - 1; i >= 0; i--)
                {
                    if (gameData.Vessels[i] is VesselController vc && vc.IsSpawned)
                        vesselObjects.Add(vc.NetworkObject);
                }
                await SceneExitDespawn.DespawnAsync(vesselObjects, this.GetCancellationTokenOnDestroy());
                if (!this)
                {
                    gameData.IsReplayReload = false;
                    return;
                }
                gameData.Vessels.Clear();

                gameData.ResetRuntimeData();

                // Server-authoritative scene reload - all clients follow automatically
                var nm = NetworkManager.Singleton;
                if (nm != null && nm.IsServer && nm.SceneManager != null)
                {
                    CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[MultiplayerController] Scene reload replay - loading {gameData.SceneName}");
                    nm.SceneManager.LoadScene(gameData.SceneName, LoadSceneMode.Single);
                }
            }
            finally
            {
                // Release the gate regardless of outcome. On the happy path the scene
                // reload destroys this NetworkBehaviour anyway; on exception paths this
                // prevents the button from being permanently bricked.
                _isResetting = false;
            }
        }

        [ClientRpc]
        private void PrepareForSceneReload_ClientRpc()
        {
            _isResetting = false;
            gameData.IsReplayReload = true;
            _sceneTransitionManager?.SetFadeImmediate(1f);
        }

        /// <summary>
        /// Covers every peer's screen with the opaque scene-transition splash before the
        /// host tears the session down for a return to Menu_Main. Called by
        /// SceneLoader.ReturnToMainMenu ahead of the vessel/AI despawns and the Netcode
        /// scene switch - RPCs and despawn messages share the reliable channel, so every
        /// client is covered before anything visibly disappears. The host's screen is
        /// already covered by SceneLoader directly (the RPC also lands on the host, where
        /// the repeat SetFadeImmediate is a no-op). The replay path's equivalent is
        /// PrepareForSceneReload_ClientRpc.
        /// </summary>
        public void BroadcastReturnToMenuVeil()
        {
            if (!IsServer || !IsSpawned) return;
            ShowReturnToMenuVeil_ClientRpc();
        }

        [ClientRpc]
        void ShowReturnToMenuVeil_ClientRpc()
        {
            _sceneTransitionManager?.SetFadeImmediate(1f);

            // This RPC is where a REAL client's screen goes black, and until now nothing watched
            // what happened next: the veil goes fully opaque here and only lifts when Menu_Main
            // finishes loading. If the host's networked scene load never completes for this client,
            // the veil stays up with no timeout, no error and no way out but killing the game.
            //
            // SceneLoader's own defer guards cannot cover this. They are reached through SOAP
            // events, and a SOAP raise is local - so on separate machines a client never runs
            // ReturnToMainMenu at all; those guards only fire for MPPM virtual players sharing one
            // GameDataSO in one process. This is the call site that protects a shipped build.
            //
            // The host is excluded because it DRIVES the load - it cannot be waiting on itself, and
            // bouncing it would tear down the party it is trying to move.
            if (!IsServer)
            {
                _sceneLoader?.ArmClientMenuReturnWatchdog("Return to menu (host-driven)");
                // Behind the veil now: take this machine's copy of the world down in slices while the host
                // does the same and holds the load for it (SceneLoader.DrainSceneForExitAsync).
                _sceneLoader?.BeginSceneExitDrain();
            }
        }

        // Play Again (scene reload): OnClientReady can arrive before InitializeGame has run, and
        // the fade waits for whichever of the two comes second.
        bool _replayGameInitialized;
        bool _replayFadeDeferred;

        private void FadeFromBlackOnReplay()
        {
            gameData.OnClientReady.OnRaised -= FadeFromBlackOnReplay;

            if (!_replayGameInitialized)
            {
                _replayFadeDeferred = true;
                return;
            }

            RevealAfterReplayReload();
        }

        private void RevealAfterReplayReload()
        {
            // Play Again reloads bypass SceneLoader.LoadSceneAsync entirely, so
            // neither host nor clients would ever take the scheduled scene-change
            // GC on repeated replays. This runs on every peer with the overlay
            // still opaque and the reloaded scene up — the covered moment to take
            // the full collect and reset the mid-gameplay collection clock.
            GC.Collect();

            _sceneTransitionManager?.FadeFromBlack().Forget();
        }

        [ClientRpc]
        void ResetForReplay_ClientRpc()
        {
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, "[MultiplayerController] Resetting environment for replay");
            _isResetting = false;

            gameData.ResetStatsDataForReplay();
            gameData.ResetPlayers();

            // A rematch is a new GAME, so the round/turn counters start from zero on EVERY peer.
            // This in-place path (OnlineDuelForTheCellController, which CoOp Wildlife Blitz runs
            // on, does not reload the scene) reset the scores but not these two, so the rematch
            // started with the previous game's RoundsPlayed: it ended early, and
            // OnlineDuelForTheCellController.SetupNewRound saw
            // RoundsPlayed > 0 on the first round and swapped vessels straight away (BH-1.6).
            // Only the two counters - GameDataSO.ResetRuntimeDataForReplay also clears
            // GameConfigSynced and the spawn poses, which a live multiplayer session must keep.
            gameData.RoundsPlayed = 0;
            gameData.TurnsTakenThisRound = 0;

            // Snap player camera to the vessel's new spawn position after
            // ResetPlayers teleported it, clearing any stale cinematic position.
            if (CameraManager.Instance)
                CameraManager.Instance.SnapPlayerCameraToTarget();

            if (gameData.OnResetForReplay != null)
                gameData.OnResetForReplay.Raise();
            else
                CSDebug.LogError("[MultiplayerController] OnResetForReplay Event missing!");

            OnResetForReplayCustom();
            RaiseToggleReadyButtonEvent(true);

            if (IsServer)
                ResetServerRoundAfterDelay().Forget();
        }

        async UniTaskVoid ResetServerRoundAfterDelay()
        {
            if (await UniTask.Delay(100, cancellationToken: this.GetCancellationTokenOnDestroy()).SuppressCancellationThrow()) return;
            SetupNewRound();
        }

        protected virtual void OnResetForReplayCustom() { }

        /// <summary>
        /// The course-pool entry this match lays, drawn once on the server before the game config is broadcast,
        /// or -1 for a mode whose course is not a pool (the default). Regatta deals from its
        /// <c>RegattaCoursePoolSO</c>; the value reaches every client in <c>SyncGameConfigToClients_ClientRpc</c> as
        /// <c>GameDataSO.CourseVariant</c>.
        /// </summary>
        protected virtual int DrawCourseVariant() => -1;

        // ---------------- Game Config Sync ----------------

        /// <summary>
        /// A client is here and wants the config. Answered directly to the caller rather than
        /// re-broadcast, so a late joiner cannot re-run every other client's LoadInsights header.
        /// Idempotent by construction: the payload is the host's live GameDataSO, and applying it
        /// twice writes the same values.
        /// </summary>
        [ServerRpc(RequireOwnership = false)]
        void RequestGameConfig_ServerRpc(ServerRpcParams rpcParams = default)
        {
            if (!IsServer) return;

            var target = new ClientRpcParams
            {
                Send = new ClientRpcSendParams
                {
                    TargetClientIds = new[] { rpcParams.Receive.SenderClientId }
                }
            };

            VesselStartingElements.Pack(gameData.StartingElements,
                out var startClasses, out var startIntensities, out var startLevels);
            SyncGameConfigToClients_ClientRpc(
                gameData.SceneName,
                (int)gameData.GameMode,
                gameData.IsMultiplayerMode,
                (int)gameData.selectedVesselClass.Value,
                gameData.SelectedIntensity.Value,
                gameData.SelectedPlayerCount.Value,
                gameData.RequestedAIBackfillCount,
                gameData.RequestedDomainCount,
                gameData.IsMaelstromMode,
                gameData.ComebackRatePerScoreDeficit,
                gameData.MatchId,
                gameData.PartyId,
                gameData.InviteTriggered,
                gameData.IsArenaMatch,
                startClasses, startIntensities, startLevels,
                gameData.CourseVariant,
                gameData.DrawWorld(),
                target
            );
        }

        readonly List<VesselStartingElements> _startingElementsScratch = new();

        /// <summary>
        /// Seed every vessel this machine already holds from the freshly published starting
        /// element table. Idempotent: a vessel with no row is left alone, and one already seeded
        /// at spawn is seeded again with the same numbers. Elements are per-machine state, so
        /// applying to replicas as well as the local hull is harmless and keeps every peer's
        /// reading of a remote pilot's levels consistent with the host's.
        /// </summary>
        void ReapplyStartingElementsToLiveVessels()
        {
            var vessels = gameData.Vessels;
            for (int i = 0; i < vessels.Count; i++)
            {
                var vessel = vessels[i];
                if (vessel?.VesselStatus == null) continue;
                if (gameData.TryGetStartingElements(vessel.VesselStatus.VesselType, out var levels))
                    vessel.SetResourceLevels(levels);
            }
        }

        /// <summary>
        /// Syncs the host's game configuration to all clients in the game scene.
        /// Called by OnNetworkSpawn on the server so clients have correct GameDataSO
        /// values (intensity, player count, AI backfill, etc.) before initialization.
        /// </summary>
        [ClientRpc]
        void SyncGameConfigToClients_ClientRpc(
            string sceneName, int gameMode, bool isMultiplayer,
            int vesselClass, int intensity, int playerCount, int aiBackfillCount,
            int domainCount, bool isMaelstrom, float comebackRate,
            string matchId, string partyId, bool inviteTriggered,
            bool isArenaMatch,
            int[] startClasses, int[] startIntensities, float[] startLevels,
            int courseVariant,
            string world,
            ClientRpcParams rpcParams = default)
        {
            if (IsServer) return;

            // Match envelope: echoed verbatim, never recomputed. Every client must emit the
            // SAME identifiers on game_started or the analytics GROUP BY fragments.
            gameData.MatchId = matchId;
            gameData.PartyId = partyId;
            gameData.InviteTriggered = inviteTriggered;

            // A guest remembers the match it is in, so a drop or a restart can offer to rejoin it (section 103).
            if (isMultiplayer && !SpectatorSession.IsLocalSpectator)
                MatchRejoin.Remember(partyId, (GameModes)gameMode);

            gameData.SceneName = sceneName;
            gameData.GameMode = (GameModes)gameMode;
            gameData.IsMultiplayerMode = isMultiplayer;
            gameData.selectedVesselClass.Value = (VesselClassType)vesselClass;
            gameData.SelectedIntensity.Value = intensity;
            gameData.SelectedPlayerCount.Value = playerCount;
            gameData.RequestedAIBackfillCount = aiBackfillCount;
            gameData.RequestedDomainCount = domainCount;
            gameData.IsMaelstromMode = isMaelstrom;
            gameData.ComebackRatePerScoreDeficit = comebackRate;
            gameData.IsArenaMatch = isArenaMatch;   // arena seating: unique hulls + pilot swap

            // The course-pool entry the host drew (-1: this mode has no pool). Before GameConfigSynced below,
            // because a CourseVariantWise Cell makes its sticky config choice the moment that flag is true.
            gameData.CourseVariant = courseVariant;

            // The world this match is played in (empty: the mode's own arena), before the flag for the same reason.
            gameData.World = world ?? string.Empty;

            // The card's per-hull starting element levels (SO_ArcadeGame.StartingElements). A
            // client never runs SyncFromArcadeGame, and element levels are simulated on the
            // machine that OWNS a vessel and never replicate - so without this a guest's own
            // hull would race at rest while the host's replica of it carried the handicap.
            // Re-applied to any vessel already initialised on this machine, because a client's
            // pending player/vessel pairs can resolve before this RPC lands.
            VesselStartingElements.Unpack(startClasses, startIntensities, startLevels, _startingElementsScratch);
            gameData.PublishStartingElements(_startingElementsScratch);
            ReapplyStartingElementsToLiveVessels();

            // Clients began recording before these values replicated — refresh the report header
            // with the authoritative config now that it has arrived.
            LoadInsights.Mark("Game config received from server");
            LoadInsights.SetGameContext(
                sceneName, ((GameModes)gameMode).ToString(), intensity, playerCount,
                Mathf.Max(0, playerCount - aiBackfillCount), aiBackfillCount, isMultiplayer);

            // LAST: everything above is now authoritative on this client. Cell.AssignConfig
            // refuses to make its sticky IntensityWise choice until this is true, because the
            // intensity it reads arrives in this very RPC and a cell that latched before it would
            // build a different arena than the host for the whole match.
            gameData.GameConfigSynced = true;
        }
    }
}