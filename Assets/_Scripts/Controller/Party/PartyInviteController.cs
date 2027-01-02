using System;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine.SceneManagement;
using Reflex.Attributes;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Thin orchestrator for party invite transitions.  Sequences the Netcode
    /// host→client handoff when a player accepts an invite, and the local-host
    /// restart on leave or failed transition.
    ///
    /// <para>
    /// NM lifecycle mechanics (shutdown, wait-for-connect, wait-for-scene-sync)
    /// live in <see cref="NetworkTransitionService"/>, injected via Reflex DI.
    /// This class owns only the accept/decline/leave orchestration and the
    /// <see cref="_transitioning"/> guard (test-reflected - must stay here).
    /// </para>
    ///
    /// Place on the same persistent GameObject as <see cref="HostConnectionService"/>.
    /// Lifetime: DontDestroyOnLoad MonoBehaviour.
    /// Thread-safety: main-thread only.
    /// </summary>
    public class PartyInviteController : MonoBehaviour
    {
        // ─────────────────────────────────────────────────────────────────────
        // Inspector / Injected fields
        // ─────────────────────────────────────────────────────────────────────

        [Header("SOAP Data")]
        [SerializeField] private HostConnectionDataSO connectionData;

        [Tooltip("Toast after a join that UGS refused because the party has no free seat. Empty shows no toast.")]
        [SerializeField, TextArea] private string partyFullToast = "That party is full.";

        [Tooltip("Toast after a join whose party ended before we got in (its lobby is gone: the host left or the invite was stale). Empty shows no toast.")]
        [SerializeField, TextArea] private string partyEndedToast = "That party has ended.";

        [Tooltip("Toast when a join did not finish: no answer within the join time limit, the connection never came up, or the game never became ready. Empty shows nothing.")]
        [SerializeField, TextArea] private string joinFailedToast = "Couldn't join - returned to your menu.";

        [Tooltip("Toast when a HOST with other pilots in their party presses Join or Spectate on someone else. Joining tears " +
                 "down this machine's host, which ended the party for everyone in it without a word (2026-10-30: Caleb's " +
                 "spectate bounced Shombith, his join bounced two more). Empty shows no toast (the join is still refused).")]
        [SerializeField, TextArea] private string leavePartyFirstToast = "You are hosting a party. Leave it first - joining another one would end it for everyone in it.";

        [Tooltip("Toast when the party we tried to join runs a different version of the game: its members publish another " +
                 "Netcode protocol, or none (a build from before the version gate). Tokens: {name} (the other pilot), " +
                 "{otherVersion} (their protocol, or the label below), {yourVersion} (ours). Empty shows no toast " +
                 "(the join is still refused).")]
        [SerializeField, TextArea] private string protocolMismatchToast =
            "{name} is on a different version of the game ({otherVersion}; yours is {yourVersion}). Update your game to play together.";

        [Tooltip("{otherVersion} in the toast above when the other build publishes no version at all (it is older than the version gate).")]
        [SerializeField] private string protocolUnpublishedLabel = "an older version";

        [Tooltip("{name} in the toast above when the other pilot's name is not known.")]
        [SerializeField] private string protocolUnknownPilotName = "That pilot";

        [Header("Timing")]
        // The initializers below equal what PartyServices.prefab SERIALIZES (5 / 10 / 30), so a reader
        // of this file is not misled: a serialized field's initializer is not its shipped value.
        // Bootstrap.unity additionally overrides connectionTimeoutSeconds to 30 on its PartyServices
        // instance, so the live connect wait is 30 s there. Nest rule (REVIEW_INVITE_AND_RESILIENCE.md
        // §5.5): UTP's connect window (MaxConnectAttempts × ConnectTimeoutMS = 10 × 1 s on
        // NetworkManager.prefab) must end BEFORE this wait does, and WaitForClientConnectionAsync now
        // returns the moment the transport gives up rather than sitting out the remainder.
        [Tooltip("Max time (seconds) to wait for NetworkManager shutdown.")]
        [SerializeField] private float shutdownTimeoutSeconds = 5f;

        [Tooltip("Max time (seconds) to wait for client connection after joining party session. Must exceed UTP's connect window (MaxConnectAttempts × ConnectTimeoutMS on NetworkManager.prefab) so the transport gives up first.")]
        [SerializeField] private float connectionTimeoutSeconds = 10f;

        [Tooltip("Max seconds to wait for the local player's vessel to initialise (OnClientReady fires) after joining. On timeout the client bounces back to its own solo menu.")]
        [SerializeField] private float joinReadyTimeoutSeconds = 30f;

        [Inject] private GameDataSO gameData;
        [Inject] private SceneTransitionManager _sceneTransitionManager;
        [Inject] private SceneLoader _sceneLoader;
        [Inject] private SceneNameListSO _sceneNames;

        // ─────────────────────────────────────────────────────────────────────
        // State
        // ─────────────────────────────────────────────────────────────────────

        private CancellationTokenSource _cts;

        // _transitioning is reflected by tests - field name must not change.
        private bool _transitioning;

        /// <summary>
        /// A host loss (transport failure, the host leaving) reported WHILE another transition ran. It used to be dropped
        /// ("HandleHostLoss ignored - already transitioning"): on 2026-10-30 Garrett's re-host died ("server didn't answer
        /// any BIND message") inside his own bounce, the drop was ignored, and he sat in a dead party until he joined
        /// someone by hand. Now it is kept and acted on when the running transition ends (<see cref="EndTransition"/>).
        /// </summary>
        private string _pendingHostLoss;

        /// <summary>
        /// The host loss reported since the running join shut down this machine's own network, or null. Cleared by
        /// <see cref="ArmJoinHostLoss"/>, so the disconnect our own shutdown raises never counts against the join (B69).
        /// </summary>
        private string _joinHostLoss;

        /// <summary>Cancels the join wait running now (<see cref="WaitUnlessHostLostAsync"/>); null when none runs.</summary>
        private CancellationTokenSource _joinWaitCts;

        /// <summary>Times of the bounces <see cref="EndTransition"/> started, so a Relay that keeps refusing us cannot loop for ever.</summary>
        private readonly System.Collections.Generic.Queue<float> _queuedBounceTimes = new();
        private const int   MaxQueuedBouncesPerWindow = 3;
        private const float QueuedBounceWindowSeconds = 90f;

        [Tooltip("Seconds a Join, Spectate or Rejoin pressed while another transition (most often a bounce back to the menu) " +
                 "is running waits for it to finish before giving up. It used to be ignored at once: the Rejoin offer appears " +
                 "the moment a guest is bounced, and pressing it then did nothing (2026-10-30).")]
        [SerializeField] private float waitForTransitionSeconds = 20f;

        /// <summary>
        /// True while a host-to-client transition is in progress.
        /// UI should disable invite buttons during this time.
        /// </summary>
        public bool IsTransitioning => _transitioning;

        // ─────────────────────────────────────────────────────────────────────
        // Services (injected via Reflex DI)
        // ─────────────────────────────────────────────────────────────────────

        [Inject] private INetworkTransitionService _networkTransition;

        // ─────────────────────────────────────────────────────────────────────
        // Singleton
        // ─────────────────────────────────────────────────────────────────────

        public static PartyInviteController Instance { get; private set; }

        // ─────────────────────────────────────────────────────────────────────
        // Unity Lifecycle
        // ─────────────────────────────────────────────────────────────────────

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            // [Inject] fields (_networkTransition, gameData) are populated by Reflex
            // between Awake and Start - do not access them here.
        }

        // Checked each frame rather than in HandleHostLossAsync: Netcode raises the loss while it is still stopping.
        void Update()
        {
            if (_joinWaitCts != null && JoinLostItsHost) _joinWaitCts.Cancel();
        }

        void OnDestroy()
        {
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            if (Instance == this)
                Instance = null;
        }

        // ─────────────────────────────────────────────────────────────────────
        // Public API: Accept Invite (Recipient Side)
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Accept-invite flow:
        ///   1.  Shutdown local NetworkManager host.
        ///   1b. Clear stale SOAP refs the shutdown left behind.
        ///   2.  Join the inviter's party session via UGS (Relay transport auto-configures).
        ///   3.  Wait for Netcode client connection (honored - bounce on failure).
        ///   4.  Gate on OnClientReady (the local vessel initialised). The client-pull
        ///       retry loop in ClientPlayerVesselInitializer drives convergence; this is
        ///       the terminal watchdog. On timeout, bounce back to the player's own solo
        ///       menu so the splash can never stay stuck.
        ///   5.  Raise OnPartyJoinCompleted so Party Area UI refreshes.
        /// </summary>
        public async UniTask AcceptInviteAsync(PartyInviteData invite)
        {
            if (_transitioning)
            {
                CSDebug.LogWarning("[PartyInviteController] Already transitioning - ignoring duplicate accept.");
                return;
            }
            // Pre-flight BEFORE any teardown: a stale invite (sender left, party filled, session
            // recreated) is resolved with a toast while our own session and menu are still intact,
            // instead of after the shutdown + join failure + scene-reload bounce.
            if (!PreflightOrToast(invite.HostPlayerId, invite.PartySessionId, asSpectator: false, fromInvite: true))
            {
                if (HostConnectionService.Instance != null)
                    await HostConnectionService.Instance.DeclineInviteAsync(); // clears the stale row
                return;
            }
            // B55: the invite is good but the party layer cannot begin a join yet. The invite is kept (not
            // declined, not resolved), so it can be accepted again a moment later.
            if (PartyLayerBusyToast("accept")) return;

            _transitioning = true;
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = new CancellationTokenSource();
            var ct = _cts.Token;

            // TODO(NetworkMonitor.BoostPolling): if a NetworkMonitor.BoostPolling(int s)
            // hook is added, call it here
            // to tighten reachability polling for the duration of the accept flow.
            // Improves the `sinceChange=...` resolution in any NetDiag log emitted
            // by a catch in this flow. Exception classification works without it.

            // Cover the screen immediately so the user does not see the old menu
            // state during NM shutdown + UGS join + Relay connect.
            // SceneLoader.OnSceneLoaded re-arms this on Menu_Main load; it is
            // idempotent at alpha=1, so calling it here is always safe.
            _sceneTransitionManager?.SetFadeImmediate(1f);

            // Bug B fix: arm the splash fade-out trigger before the join flow starts.
            // SceneLoader only auto-subscribes FadeFromSplashOnReady when Menu_Main
            // loads (via OnSceneLoaded), but accepting an invite does NOT trigger a
            // scene reload on the joining client - Netcode just synchronises
            // NetworkObjects against the host's already-loaded Menu_Main. Without
            // re-arming here, the joining client's OnClientReady raise (after their
            // Player+Vessel pair is initialised) has no subscriber and the splash
            // stays opaque forever.
            _sceneLoader?.ArmSplashFadeOnNextClientReady();

            // Unpause immediately - ScreenSwitcher pauses on non-HOME screens,
            // and the accept flow needs Update() ticking so the UGS SDK's
            // internal lobby state stays synchronized with WebSocket deltas.
            // Without this, LobbyPatcher crashes with ArgumentOutOfRangeException.
            PauseSystem.TogglePauseGame(false);

            try
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Starting direct-join accept flow");

                // Step 1: Shutdown the local NetworkManager.
                // .AsMainThread() guarantees each cross-thread await resumes on
                // Unity's main thread (see UniTaskExtensions.cs).
                await _networkTransition.ShutdownAsync(shutdownTimeoutSeconds, ct).AsMainThread();

                // Step 1b: Clear stale SOAP references the NM shutdown left behind.
                // Player.OnNetworkDespawn removes from gameData.Players but leaves
                // LocalPlayer and Vessels pointing at destroyed objects.
                _networkTransition.ClearStaleReferences();
                ArmJoinHostLoss();

                // Step 2: Join the inviter's party session via HostConnectionService.
                if (HostConnectionService.Instance == null)
                {
                    CSDebug.LogError("[PartyInviteController] HostConnectionService not available.");
                    return;
                }

                await HostConnectionService.Instance.AcceptInviteAsync(invite).AsMainThread();

                // gameData.ActiveSession IS HCS.PartySession (single backing field
                // - see Docs/PartySystem/ARCHITECTURE.md Q4). The accept
                // path inside HCS already updated the shared ref via PartySessionService.

                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Joined party session via UGS.");

                // Step 3: Wait for Netcode client connection - HONOR the result.
                // A false here means Netcode never connected (a real failure), so
                // bounce immediately rather than proceeding into a guaranteed hang.
                bool connected = await WaitUnlessHostLostAsync(
                    waitCt => _networkTransition.WaitForClientConnectionAsync(connectionTimeoutSeconds, waitCt), ct);
                if (!connected)
                {
                    CSDebug.LogError("[PartyInviteController] Netcode client never connected - bouncing to solo menu.");
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }
                if (!LandedAsClientOf(invite.PartySessionId, "accept, after connect"))
                {
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Netcode client connected.");

                // Step 4: GATE ON THE TRUE SUCCESS SIGNAL.
                // OnClientReady fires from ClientPlayerVesselInitializer.InitializePair
                // once the LOCAL player's vessel is wired. The client-pull retry loop
                // (ClientPlayerVesselInitializer) drives convergence even if the host's
                // one-shot bootstrap RPC was dropped; this is the terminal watchdog.
                // On timeout, bounce back to the player's own solo menu - the splash
                // can never stay stuck.
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Awaiting client-ready (local vessel initialized)");
                bool ready = await WaitUnlessHostLostAsync(
                    waitCt => WaitForClientReadyAsync(joinReadyTimeoutSeconds, waitCt), ct);
                if (!ready)
                {
                    CSDebug.LogError("[PartyInviteController] OnClientReady never fired within budget - bouncing to solo menu.");
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }
                // B55: "ready" is any local vessel, this machine's own menu vessel included. Asked again, so a
                // NetworkManager that became our own host during the wait does not count as a join.
                if (!LandedAsClientOf(invite.PartySessionId, "accept, after ready"))
                {
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }

                // Step 5: success - refresh the joiner's party UI. Isolated try/catch
                // so a listener throwing can't roll the succeeded join into recovery.
                try
                {
                    connectionData.OnPartyJoinCompleted.Raise();
                    HostConnectionService.Instance?.ForceRefreshNow();
                }
                catch (Exception postEx)
                {
                    CSDebug.LogWarning(
                        $"[PartyInviteController] Post-accept signal failed " +
                        $"({postEx.GetType().Name}): {postEx.Message} - " +
                        "accept already succeeded, continuing.");
                }

                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Accept flow completed successfully.");
            }
            catch (OperationCanceledException)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Accept flow cancelled.");
            }
            catch (JoinHostLostException lost)
            {
                await BounceFromLostJoinAsync("accept", lost);
            }
            catch (ProtocolMismatchException pm)
            {
                // The inviter's party runs another version of the game (NetProtocol): left before the Netcode
                // connection, so the player is told to update instead of seeing a generic bounce.
                await UniTask.Yield(PlayerLoopTiming.Update);
                await BounceToSoloMenuAsync(ProtocolMismatchMessage(pm));
            }
            catch (UgsCallTimedOutException timedOut)
            {
                // B51: the join never answered within its time limit (PartySessionService.JoinByIdAsync). Back to
                // our own menu, told why, instead of a "joining" that never ends.
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogWarning($"[PartyInviteController] {timedOut.Message}");
                await BounceToSoloMenuAsync(joinFailedToast);
            }
            catch (PartyJoinRefusedException refused)
            {
                // B55: the party layer became busy between the pre-flight and the join (PartyJoinTurns.
                // BeginJoinOrThrow). The other party was never touched; our own host is already down, so back to
                // our own menu with the failed-join line.
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogWarning($"[PartyInviteController] {refused.Message}");
                await BounceToSoloMenuAsync(joinFailedToast);
            }
            catch (Exception e) when (UgsRequestPolicy.Classify(e) is UgsFailureClass.Full or UgsFailureClass.Gone)
            {
                // Full: the party filled between our pre-flight and the join (two players pressing Join
                // on a 3/4 party): the session's seat count IS the party size, so UGS refused us.
                // Gone: the party ended first - its host left, or the invite / presence entry was stale
                // ("SessionNotFound: lobby not found"). Both are expected refusals, not faults - back to
                // our own menu with the reason.
                await UniTask.Yield(PlayerLoopTiming.Update);
                if (UgsRequestPolicy.Classify(e) == UgsFailureClass.Gone) MarkSessionDead(invite.PartySessionId, "accept");
                await BounceToSoloMenuAsync(UgsRequestPolicy.Classify(e) == UgsFailureClass.Full ? partyFullToast : partyEndedToast);
            }
            catch (Exception e)
            {
                // Timeout / cancel continuations can land on the thread pool.
                // Yield one frame on PlayerLoop.Update to land on Unity's main thread
                // before touching SOAP / GameObjects in the recovery path.
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogError($"[PartyInviteController] Accept flow failed " +
                               $"({e.GetType().Name}): {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                await RecoverFromFailedTransitionAsync();
            }
            finally
            {
                EndTransition();
            }
        }

        // ─────────────────────────────────────────────────────────────────────
        // Public API: Direct join / Spectate (no invite)
        // ─────────────────────────────────────────────────────────────────────

        [Header("Spectate")]
        [Tooltip("Max seconds, after the Netcode client connects, to wait for the watched match's " +
                 "scene to sync and its first vessel to bind before the spectator bounces back to " +
                 "its own solo menu. Covers the host-driven scene load plus the roster pull.")]
        [SerializeField] private float spectateReadyTimeoutSeconds = 45f;

        /// <summary>
        /// The online row's JOIN button: join <paramref name="target"/>'s party directly, with no
        /// invite. The same shutdown → join → connect → client-ready → bounce sequence as
        /// <see cref="AcceptInviteAsync"/> (kept as a sibling rather than a refactor of that
        /// hardened path), differing only in the session join it performs
        /// (<see cref="HostConnectionService.JoinPartyDirectAsync"/>).
        /// </summary>
        public UniTask JoinPartyAsync(PartyPlayerData target)
        {
            if (!PreflightOrToast(target.PlayerId, target.PartySessionId, asSpectator: false))
                return UniTask.CompletedTask;
            if (PartyLayerBusyToast("join")) return UniTask.CompletedTask;
            return RunClientJoinAsync(
                $"direct-join -> {target.DisplayName}",
                expectLocalVessel: true,
                joinSession: () => HostConnectionService.Instance.JoinPartyDirectAsync(target),
                afterConnected: null,
                targetSessionId: target.PartySessionId);
        }

        /// <summary>
        /// The online row's SPECTATE button: connect to the match <paramref name="target"/> is
        /// playing as a viewer. Arms the spectator approval payload BEFORE the join so the host
        /// mints no Player object for us (<see cref="SpectatorSession"/>), joins the session with
        /// the spectator property (<see cref="HostConnectionService.JoinAsSpectatorAsync"/>), and
        /// then hands over to <see cref="SpectatorController"/>, which owns the camera, the overlay
        /// and the exit. The success gate is "watching a vessel", never OnClientReady - a
        /// spectator has no local vessel, so that event never fires for it.
        /// </summary>
        public UniTask SpectateAsync(PartyPlayerData target)
        {
            if (!PreflightOrToast(target.PlayerId, target.PartySessionId, asSpectator: true))
                return UniTask.CompletedTask;
            if (PartyLayerBusyToast("spectate")) return UniTask.CompletedTask;
            return RunClientJoinAsync(
                $"spectate -> {target.DisplayName}",
                expectLocalVessel: false,
                joinSession: () =>
                {
                    SpectatorSession.BeginLocal(target);
                    return HostConnectionService.Instance.JoinAsSpectatorAsync(target.PartySessionId);
                },
                afterConnected: ct =>
                {
                    var controller = SpectatorController.Begin(target, gameData, _sceneTransitionManager, _sceneNames);
                    return controller.WaitUntilWatchingAsync(spectateReadyTimeoutSeconds, ct);
                },
                targetSessionId: target.PartySessionId);
        }

        /// <summary>
        /// REJOIN a running match this player dropped out of (Docs/MENU_REDESIGN_B.md section 103): join the session
        /// <paramref name="member"/> is still playing, announcing the rejoin in the approval payload so the host hands
        /// back the seat the AI has been flying (<see cref="MatchRejoin"/>). The same shutdown → join → connect → ready
        /// → bounce sequence as Join; "ready" is the reclaimed pair resolving as this machine's own. A refusal (the seat
        /// is gone) lands back on Home like any failed join, and the remembered match is forgotten either way.
        /// </summary>
        public async UniTask RejoinMatchAsync(PartyPlayerData member, string ugsPlayerId)
        {
            if (!PreflightOrToast(member.PlayerId, member.PartySessionId, asSpectator: false))
            {
                MatchRejoin.Forget();
                return;
            }
            // B55: a Rejoin pressed while this machine's own party session is still being created (the first
            // seconds after boot). Nothing is torn down and the match stays remembered, so Home offers it again.
            if (PartyLayerBusyToast("rejoin")) return;
            long startedTicks = DateTime.UtcNow.Ticks;
            try
            {
                await RunClientJoinAsync(
                    $"rejoin -> {member.DisplayName}",
                    expectLocalVessel: true,
                    joinSession: () =>
                    {
                        MatchRejoin.ArmApprovalPayload(ugsPlayerId);
                        return HostConnectionService.Instance.JoinPartyDirectAsync(member);
                    },
                    afterConnected: null,
                    targetSessionId: member.PartySessionId);
            }
            finally
            {
                MatchRejoin.ClearApprovalPayload();
                // A seat handed back re-remembers the match (ClientPlayerVesselInitializer.ClaimReclaimedSeatAsync); a
                // record still older than this attempt means the rejoin did not land, so it is not offered again.
                if (!MatchRejoin.TryLoad(out var after) || after.savedAtUtcTicks < startedTicks) MatchRejoin.Forget();
            }
        }

        /// <summary>
        /// The zero-request pre-flight shared by Accept, Join and Spectate
        /// (<see cref="HostConnectionService.TryValidateJoinTarget"/>). A refusal shows the reason
        /// on the live menu's toast and returns false with NOTHING torn down. No service is
        /// treated as a refusal - the flow then surfaces the real error itself.
        /// </summary>
        private bool PreflightOrToast(string targetPlayerId, string sessionId, bool asSpectator, bool fromInvite = false)
        {
            var hcs = HostConnectionService.Instance;
            if (hcs == null) return true;
            if (!fromInvite && WouldEndOwnParty(connectionData))
            {
                CSDebug.LogWarning("[PartyInviteController] Refused before teardown: we host a party with other pilots in it.");
                NetSessionRecorder.Mark("refused", "hosting a party with others");
                Notice(leavePartyFirstToast, ToastKind.Refusal);
                return false;
            }
            if (hcs.TryValidateJoinTarget(targetPlayerId, sessionId, asSpectator, out var refusal)) return true;
            CSDebug.LogWarning($"[PartyInviteController] Refused before teardown: {refusal}");
            NetSessionRecorder.Mark("refused", refusal);
            Notice(refusal, ToastKind.Refusal);
            return false;
        }

        /// <summary>
        /// B55: asked after <see cref="PreflightOrToast"/> and before any teardown. True when the party layer cannot
        /// begin a join right now (<see cref="PartyJoinTurns.CanBeginJoin"/>: this machine's own party session
        /// is still being created, or another join is in flight). The press then costs the authored failed-join
        /// toast and nothing else: no shutdown, no session left, and the invite or the rejoin offer is kept.
        /// </summary>
        private bool PartyLayerBusyToast(string flow)
        {
            var hcs = HostConnectionService.Instance;
            if (hcs == null || hcs.StateMachine.Turns.CanBeginJoin) return false;
            var state = hcs.StateMachine.CurrentState;
            CSDebug.LogWarning($"[PartyInviteController] {flow} refused before teardown: the party layer cannot begin a join yet ({state}).");
            NetSessionRecorder.Mark("refused", $"{flow}: party layer {state}");
            Notice(joinFailedToast, ToastKind.Refusal);
            return true;
        }

        /// <summary>
        /// B55: whether the join really landed (<see cref="PartyJoinGate.JoinedAsClientOf"/>): this machine is a
        /// Netcode client, not a server, and the session it holds is the one it asked for. The connection wait and
        /// the ready wait both passed on 2026-12-03 for a machine that was its own host again. A false is logged
        /// here; the caller bounces, which leaves the session held and returns the pilot to a solo menu.
        /// </summary>
        private bool LandedAsClientOf(string targetSessionId, string label)
        {
            var nm = NetworkManager.Singleton;
            bool connectedClient = nm != null && nm.IsConnectedClient;
            bool server          = nm != null && nm.IsServer;
            string heldId        = gameData.ActiveSession?.Id;
            if (PartyJoinGate.JoinedAsClientOf(connectedClient, server, heldId, targetSessionId)) return true;

            bool otherSession = !string.IsNullOrEmpty(heldId) && !string.IsNullOrEmpty(targetSessionId) &&
                                !string.Equals(heldId, targetSessionId, StringComparison.Ordinal);
            CSDebug.LogError(
                $"[PartyInviteController] {label}: not a client of the party it joined " +
                $"(connectedClient={connectedClient}, server={server}, holdsAnotherSession={otherSession}) - bouncing to solo menu.");
            NetSessionRecorder.Mark("joinNotLanded", $"{label}: connectedClient={connectedClient} server={server} otherSession={otherSession}");
            return false;
        }

        /// <summary>
        /// Shared body of the two no-invite joins. Mirrors <see cref="AcceptInviteAsync"/> step
        /// for step; the two flags say what a SUCCESSFUL join looks like (a local vessel, or a
        /// spectator watching one). Every failure lands in the same bounce.
        /// </summary>
        private async UniTask RunClientJoinAsync(
            string label,
            bool expectLocalVessel,
            Func<UniTask> joinSession,
            Func<CancellationToken, UniTask<bool>> afterConnected,
            string targetSessionId = null)
        {
            if (_transitioning && !await WaitForTransitionEndAsync(waitForTransitionSeconds))
            {
                CSDebug.LogWarning($"[PartyInviteController] Still transitioning after {waitForTransitionSeconds:0} s - ignoring {label}.");
                if (!IsPlaying() || this == null) return;
                NetSessionRecorder.Mark("refused", $"{label}: another transition still running");
                Notice(joinFailedToast, ToastKind.Refusal);
                return;
            }

            _transitioning = true;
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = new CancellationTokenSource();
            var ct = _cts.Token;

            _sceneTransitionManager?.SetFadeImmediate(1f);
            // Only a join that ENDS in a local vessel may arm the OnClientReady fade: for a
            // spectator that event never comes, and SpectatorController fades the veil itself
            // once it is watching something.
            if (expectLocalVessel)
                _sceneLoader?.ArmSplashFadeOnNextClientReady();
            PauseSystem.TogglePauseGame(false);

            try
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] Starting {label}");

                await _networkTransition.ShutdownAsync(shutdownTimeoutSeconds, ct).AsMainThread();
                _networkTransition.ClearStaleReferences();
                ArmJoinHostLoss();

                if (HostConnectionService.Instance == null)
                {
                    CSDebug.LogError("[PartyInviteController] HostConnectionService not available.");
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }

                await joinSession().AsMainThread();
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] {label}: joined session via UGS.");

                bool connected = await WaitUnlessHostLostAsync(
                    waitCt => _networkTransition.WaitForClientConnectionAsync(connectionTimeoutSeconds, waitCt), ct);
                if (!connected)
                {
                    CSDebug.LogError($"[PartyInviteController] {label}: Netcode client never connected - bouncing to solo menu.");
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }
                if (!LandedAsClientOf(targetSessionId, $"{label}, after connect"))
                {
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }

                bool ready = expectLocalVessel
                    ? await WaitUnlessHostLostAsync(waitCt => WaitForClientReadyAsync(joinReadyTimeoutSeconds, waitCt), ct)
                    : afterConnected == null || await WaitUnlessHostLostAsync(afterConnected, ct);
                if (!ready)
                {
                    CSDebug.LogError($"[PartyInviteController] {label}: never became ready within budget - bouncing to solo menu.");
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }
                // B55: asked again after the ready wait (any local vessel passes it, our own menu vessel included).
                if (!LandedAsClientOf(targetSessionId, $"{label}, after ready"))
                {
                    await BounceToSoloMenuAsync(joinFailedToast);
                    return;
                }

                if (expectLocalVessel)
                {
                    try
                    {
                        connectionData.OnPartyJoinCompleted.Raise();
                        HostConnectionService.Instance?.ForceRefreshNow();
                    }
                    catch (Exception postEx)
                    {
                        CSDebug.LogWarning(
                            $"[PartyInviteController] Post-join signal failed " +
                            $"({postEx.GetType().Name}): {postEx.Message} - join already succeeded, continuing.");
                    }
                }

                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] {label} completed successfully.");
            }
            catch (OperationCanceledException)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] {label} cancelled.");
            }
            catch (JoinHostLostException lost)
            {
                await BounceFromLostJoinAsync(label, lost);
            }
            catch (ProtocolMismatchException pm)
            {
                await UniTask.Yield(PlayerLoopTiming.Update);
                await BounceToSoloMenuAsync(ProtocolMismatchMessage(pm));
            }
            catch (UgsCallTimedOutException timedOut)
            {
                // B51: the join never answered within its time limit (PartySessionService.JoinByIdAsync). Back to
                // our own menu, told why, instead of a "joining" that never ends.
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogWarning($"[PartyInviteController] {timedOut.Message}");
                await BounceToSoloMenuAsync(joinFailedToast);
            }
            catch (PartyJoinRefusedException refused)
            {
                // B55: the party layer became busy between the pre-flight and the join (PartyJoinTurns.
                // BeginJoinOrThrow). The other party was never touched; our own host is already down, so back to
                // our own menu with the failed-join line.
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogWarning($"[PartyInviteController] {refused.Message}");
                await BounceToSoloMenuAsync(joinFailedToast);
            }
            catch (Exception e) when (UgsRequestPolicy.Classify(e) is UgsFailureClass.Full or UgsFailureClass.Gone)
            {
                // Full: the party filled between our pre-flight and the join (two players pressing Join
                // on a 3/4 party): the session's seat count IS the party size, so UGS refused us.
                // Gone: the party ended first - its host left, or the invite / presence entry was stale
                // ("SessionNotFound: lobby not found"). Both are expected refusals, not faults - back to
                // our own menu with the reason.
                await UniTask.Yield(PlayerLoopTiming.Update);
                if (UgsRequestPolicy.Classify(e) == UgsFailureClass.Gone) MarkSessionDead(targetSessionId, label);
                await BounceToSoloMenuAsync(UgsRequestPolicy.Classify(e) == UgsFailureClass.Full ? partyFullToast : partyEndedToast);
            }
            catch (Exception e)
            {
                await UniTask.Yield(PlayerLoopTiming.Update);
                CSDebug.LogError($"[PartyInviteController] {label} failed ({e.GetType().Name}): {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                await RecoverFromFailedTransitionAsync();
            }
            finally
            {
                EndTransition();
            }
        }

        /// <summary>
        /// Decline the pending invite. Dismisses the popup and clears the invite.
        /// </summary>
        public async UniTask DeclineInviteAsync()
        {
            if (HostConnectionService.Instance != null)
                await HostConnectionService.Instance.DeclineInviteAsync();
        }

        /// <summary>
        /// Client-side "Leave Lobby": disconnects from the host's party session and
        /// returns to Menu_Main, then restarts a local host so the player can send or
        /// accept new invites.
        /// </summary>
        /// <param name="offerRejoin">
        /// The player is leaving something that goes on without them (a running match, a Maelstrom between
        /// rounds): remember it, so the menu offers to rejoin it (section 103, <see cref="MatchRejoin"/>) instead of
        /// treating the press as final. A Leave pressed by accident costs a trip to the menu, not the tournament
        /// (Shombith, 2026-12-08). Read before the teardown below clears the session.
        /// </param>
        public async UniTask LeavePartyAndReturnToMenuAsync(bool offerRejoin = false)
        {
            string rejoinSessionId = offerRejoin ? gameData?.ActiveSession?.Id : null;
            var rejoinMode = gameData != null && gameData.IsMaelstromMode ? GameModes.Maelstrom
                           : gameData != null ? gameData.GameMode : GameModes.Maelstrom;

            if (_transitioning)
            {
                CSDebug.LogWarning("[PartyInviteController] Already transitioning - ignoring leave lobby.");
                return;
            }

            _transitioning = true;
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = new CancellationTokenSource();
            var ct = _cts.Token;

            // B58, the leaver's half: our row stops advertising the party we are leaving now, not when the re-host is up.
            AdvertiseSoloNow(dropped: false);

            // Cover the screen immediately - NM shutdown + solo Relay creation
            // takes 1-3s and the user should not see the frozen lava-lamp state.
            _sceneTransitionManager?.SetFadeImmediate(1f);
            PauseSystem.TogglePauseGame(false);

            try
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Starting leave-lobby flow");

                // A spectator leaves through this very path (its overlay's close button, the
                // watched match ending). Disarm before the solo session below starts a host.
                SpectatorSession.EndLocal();
                // Leaving on purpose: nothing to rejoin, unless what was left goes on (offerRejoin).
                if (!string.IsNullOrEmpty(rejoinSessionId)) MatchRejoin.Remember(rejoinSessionId, rejoinMode);
                else MatchRejoin.Forget();

                // Mirror cold-boot exactly: tear down vessel/Player/SOAP refs →
                // leave UGS session → shut down NM → load Menu_Main locally (NM is
                // down, so Unity SceneManager, not Netcode) → recreate solo Relay
                // session. EnsurePartySessionAsync auto-starts NM via the UGS SDK
                // and the persistent host Player respawns into the freshly-loaded
                // Menu_Main, where the (also freshly-mounted) scene-placed
                // ServerPlayerVesselInitializer catches it exactly once. One vessel,
                // no orphan, no band-aid. See Docs/PartySystem/BUGS.md B3.b for
                // the architectural rationale this replaces.
                if (gameData != null)
                {
                    gameData.DestroyPlayerAndVessel();
                    gameData.ResetRuntimeData();
                }

                var hcs = HostConnectionService.Instance;
                if (hcs != null)
                    await hcs.LeavePartySessionAsync().AsMainThread();
                if (PlayEnded("leave-lobby flow")) return;

                await _networkTransition.ShutdownAsync(shutdownTimeoutSeconds, ct).AsMainThread();
                _networkTransition.ClearStaleReferences();
                if (PlayEnded("leave-lobby flow")) return;

                await SceneManager.LoadSceneAsync(_sceneNames.MainMenuScene, LoadSceneMode.Single)
                    .ToUniTask(cancellationToken: ct);
                if (PlayEnded("leave-lobby flow")) return;

                if (hcs != null)
                    await hcs.EnsurePartySessionAsync().AsMainThread();

                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Leave-lobby flow completed.");
            }
            catch (OperationCanceledException)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Leave-lobby flow cancelled.");
            }
            catch (Exception e)
            {
                // Timeout / cancel continuations can land on the thread pool.
                // Yield onto PlayerLoop.Update to land on Unity's main thread.
                await UniTask.Yield(PlayerLoopTiming.Update);
                if (PlayEnded("leave-lobby flow")) return;
                CSDebug.LogError($"[PartyInviteController] Leave-lobby flow failed " +
                               $"({e.GetType().Name}): {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
                await RecoverFromFailedTransitionAsync();
            }
            finally
            {
                DroppedPartySession.RecoveryEnded();
                EndTransition();
            }
        }

        /// <summary>
        /// Settings > REGION: re-creates this player's SOLO party session in the Relay region now chosen
        /// (<see cref="RelayRegionPreference"/>). A Relay allocation cannot change region, so the session is rebuilt
        /// through the one cold-boot sequence a solo host already takes when it leaves a party (fade, leave the
        /// session, shut Netcode down, reload Menu_Main, create the session again; <see cref="LeavePartyAndReturnToMenuAsync"/>).
        /// The caller checks that nobody else is in the party: a guest would be dropped.
        /// </summary>
        public UniTask MoveSoloHostToChosenRegionAsync()
        {
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[PartyInviteController] Moving the solo party session to region {(RelayRegionPreference.IsAuto ? "auto" : RelayRegionPreference.RegionId)}.");
            return LeavePartyAndReturnToMenuAsync();
        }

        // ─────────────────────────────────────────────────────────────────────
        // Public API: Host-side Transition
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Previously transitioned the local host from local-only to Relay-based.
        /// Now a no-op: the Relay-backed party session is created at startup by
        /// <see cref="HostConnectionService"/>, so no transition is needed.
        /// Kept for API compatibility.
        /// </summary>
        public UniTask TransitionToPartyHostAsync()
        {
            if (HostConnectionService.Instance?.PartySession != null)
            {
                CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Party session already active - no transition needed.");
                return UniTask.CompletedTask;
            }

            CSDebug.LogWarning("[PartyInviteController] No party session at invite time - invites may fail.");
            return UniTask.CompletedTask;
        }

        // ─────────────────────────────────────────────────────────────────────
        // Internal: Error Recovery
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Waits for the true end-to-end join success signal - <see cref="GameDataSO.OnClientReady"/>,
        /// raised once the local player's vessel is initialised. Returns false on timeout
        /// (the caller then bounces to the solo menu). Re-checks the resolved local pair
        /// around the subscribe to close the race where OnClientReady fires first.
        /// </summary>
        private async UniTask<bool> WaitForClientReadyAsync(float timeoutSeconds, CancellationToken ct)
        {
            if (gameData.LocalPlayer?.Vessel != null) return true;

            var tcs = new UniTaskCompletionSource();
            void OnReady() => tcs.TrySetResult();
            gameData.OnClientReady.OnRaised += OnReady;
            try
            {
                if (gameData.LocalPlayer?.Vessel != null) return true; // re-check after subscribe

                using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
                timeoutCts.CancelAfter(TimeSpan.FromSeconds(timeoutSeconds));
                // CancelAfter fires on a timer thread, so a timeout would resume the caller there and its bounce
                // (NetSessionRecorder, the toast, the scene) would throw off the main thread. Found by the
                // automatic host/join run of 2026-11-22: "get_realtimeSinceStartupAsDouble can only be called
                // from the main thread", and the joiner never got back to its own menu.
                await tcs.Task.AttachExternalCancellation(timeoutCts.Token).AsMainThread();
                return true;
            }
            catch (OperationCanceledException) when (!ct.IsCancellationRequested)
            {
                return false; // budget elapsed without OnClientReady - terminal timeout
            }
            finally
            {
                gameData.OnClientReady.OnRaised -= OnReady;
            }
        }

        /// <summary>Starts a join's host-loss record, once this machine's own network is down and before the join begins.</summary>
        private void ArmJoinHostLoss() => _joinHostLoss = null;

        private bool JoinLostItsHost => PartyJoinGate.JoinLostItsHost(_joinHostLoss != null, IsNetcodeRunning());

        /// <summary>
        /// Runs one of a join's waits (connected, ready, watching) and ends it as soon as the join has lost its host, by
        /// throwing <see cref="JoinHostLostException"/>. B69: on 2026-12-29 the host left while the UGS join call was
        /// still returning, so the client had connected AND stopped before the connection wait began. That wait ends
        /// early only when it sees the client run and then stop, so it sat out its whole 30 s with the loss queued.
        /// </summary>
        private async UniTask<bool> WaitUnlessHostLostAsync(Func<CancellationToken, UniTask<bool>> wait, CancellationToken ct)
        {
            if (JoinLostItsHost) throw new JoinHostLostException(_joinHostLoss);

            using var waitCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            _joinWaitCts = waitCts; // Update cancels it on a host loss
            bool succeeded = false;
            try { succeeded = await wait(waitCts.Token).AsMainThread(); }
            catch (OperationCanceledException) when (waitCts.IsCancellationRequested && !ct.IsCancellationRequested) { }
            finally { _joinWaitCts = null; }

            // Asked of the token too: some waits answer a cancel with false instead of throwing
            // (SpectatorController.WaitUntilWatchingAsync).
            bool endedByLoss = waitCts.IsCancellationRequested && !ct.IsCancellationRequested;
            if (endedByLoss || (!succeeded && JoinLostItsHost)) throw new JoinHostLostException(_joinHostLoss);
            return succeeded;
        }

        /// <summary>
        /// The one bounce of a join that lost its host. It answers the queued host loss too, so
        /// <see cref="EndTransition"/> does not start a second bounce with a second message for the same loss.
        /// </summary>
        private async UniTask BounceFromLostJoinAsync(string label, JoinHostLostException lost)
        {
            CSDebug.LogError($"[PartyInviteController] {label}: {lost.Message} Bouncing to solo menu.");
            NetSessionRecorder.Mark("joinHostLost", $"{label}: {lost.Reason}");
            _pendingHostLoss = null;
            await BounceToSoloMenuAsync(joinFailedToast);
        }

        /// <summary>
        /// Public entry for HOST-LOSS recovery: a client whose host left/disconnected
        /// (or whose transport failed) bounces to its OWN solo menu + host, exactly like a
        /// failed join. Routed here from <c>MultiplayerSetup.OnClientDisconnect</c> /
        /// <c>OnTransportFailure</c> (genuine per-machine Netcode signals) instead of the
        /// <c>OnSessionEnded → SceneLoader.HandleActiveSessionEnd</c> path, whose
        /// "defer to server" guard waits on the now-dead server and hangs the client.
        /// Works from the lava-lamp menu AND any game scene (recovery always returns to
        /// Menu_Main). Idempotent via <see cref="_transitioning"/> so the
        /// OnClientDisconnect + OnTransportFailure double-fire on a hard host drop runs a
        /// single recovery. See Docs/PartySystem/BUGS.md B10.
        /// </summary>
        public async UniTask HandleHostLossAsync(string reason)
        {
            if (_transitioning)
            {
                // Kept, not dropped: EndTransition acts on it if the link is still down when this transition ends.
                // A join in its waits reads _joinHostLoss and ends now (WaitUnlessHostLostAsync).
                _pendingHostLoss = reason;
                _joinHostLoss    = reason;
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] HandleHostLoss queued - a transition is running ({reason}).");
                return;
            }

            _transitioning = true;
            try
            {
                // Hygiene: clear our stale joined_party presence property (it still points at
                // the dead host's session) so no future host sees a dangling "I'm in your
                // party" claim - the same clear the deliberate Leave path performs.
                // Fire-and-forget: the presence lobby is a separate UGS session that survives
                // the recovery teardown, and B8 fix 1 already makes a stale value inert, so
                // recovery must not block on the write. See Docs/PartySystem/BUGS.md B10.
                HostConnectionService.Instance?.ClearJoinedPartyAsync().Forget();

                // A guest whose link broke mid-match keeps the match it was in, so Home can offer to rejoin it
                // (section 103). A no-op when no match was remembered.
                MatchRejoin.MarkDropped();

                AdvertiseSoloNow(dropped: true);
                try { await BounceToSoloMenuAsync(reason); }
                finally { DroppedPartySession.RecoveryEnded(); }
            }
            finally
            {
                EndTransition();
            }
        }

        /// <summary>
        /// Entry for a DEFINITE server-side loss of this machine's own party session
        /// (<c>HostConnectionService.HandleDefiniteSessionGoneAsync</c>): rebuild the solo session the same way every
        /// other route back to a solo menu does (<see cref="RecoverFromFailedTransitionAsync"/>: the player and vessel
        /// destroyed, the runtime data reset, the network shut down, Menu_Main reloaded, THEN the solo session).
        ///
        /// <para>It used to restart the host IN PLACE on the live menu. The scene's spawner then never caught the new
        /// host Player (<c>FindUnprocessedPlayerByOwnerClientId(0) returned NULL</c>), so nothing paired it and
        /// <c>gameData</c> kept the dead session's players. Launched from that menu, a Thresher Time match seated the
        /// pilot who had picked Jade on Gold, with no Jade column on the scoreboard (Yash, 2026-11-07; BUGS.md B48).</para>
        ///
        /// <para>Silent: a solo player whose session was reaped has nothing to be told (the caller raises the
        /// host-connection-lost notice when a real party dropped). False when a transition is already running: it owns
        /// the session and makes its own.</para>
        /// </summary>
        public async UniTask<bool> RecoverFromSessionGoneAsync()
        {
            if (_transitioning) return false;
            _transitioning = true;
            try
            {
                NetSessionRecorder.Mark("bounce", "party session gone server-side");
                // A recovery lands on HOME, never on the launch panel of a lobby that no longer exists (MenuReturnCard).
                CosmicShore.UI.MenuReturnCard.Clear();
                AdvertiseSoloNow(dropped: true);
                try { await RecoverFromFailedTransitionAsync(); }
                finally { DroppedPartySession.RecoveryEnded(); }
                return true;
            }
            finally
            {
                EndTransition();
            }
        }

        /// <summary>
        /// Our party just ended under us (the host dropped, or the session is gone server-side) and the new solo party
        /// is seconds away: tell the presence lobby NOW that we are a party of one with no session to join. Without it
        /// the row kept the dead party ("4/4") until the re-host finished, 6-20 s later, and a Join on us in that window
        /// was refused "party is full" (Docs/PartySystem/BUGS.md B58). One change-gated presence write through the
        /// usual publish (the lobby mutex, <c>LobbyPropertyWriter</c>, <c>UgsRequestPolicy</c>); fire-and-forget, as
        /// the presence lobby outlives the party teardown and the recovery must not wait on it.
        /// <para><paramref name="dropped"/>: true for a bounce (the party ended under us; the Join pre-flight remembers
        /// it), false for a leave on purpose (the party usually goes on, so only our own row changes).</para>
        /// </summary>
        private static void AdvertiseSoloNow(bool dropped)
        {
            var hcs = HostConnectionService.Instance;
            if (!hcs) return;
            string sessionId = hcs.PartySession?.Id;
            // Both ignore an empty id; the publish still goes out (the refresh tick that would send it is paused for
            // the whole transition).
            if (dropped) DroppedPartySession.Mark(sessionId);
            else DroppedPartySession.MarkVacated(sessionId);
            NetSessionRecorder.Mark("advertiseSolo", dropped ? "bounce" : "leave");
            hcs.PublishPresenceImmediateAsync().Forget();
        }

        /// <summary>
        /// Terminal "bounce": return the player to their own functional solo menu via
        /// <see cref="RecoverFromFailedTransitionAsync"/>, then surface the notice toast.
        /// Guarantees a failed join / host-loss never ends in a permanent splash hang.
        /// </summary>
        private async UniTask BounceToSoloMenuAsync(string toastMessage)
        {
            CSDebug.LogWarning($"[PartyInviteController] Bouncing to solo menu: {toastMessage}");
            NetSessionRecorder.Mark("bounce", toastMessage);
            // A bounce lands on HOME with its notice, never on the launch panel of a match the party
            // it was launched with can no longer play (MenuReturnCard).
            CosmicShore.UI.MenuReturnCard.Clear();
            await RecoverFromFailedTransitionAsync();
            // Show the notice AFTER recovery: the toast's container belongs to the scene, so one raised
            // before the Menu_Main reload goes with the old scene. See Docs/PartySystem/BUGS.md B10.
            Notice(toastMessage, ToastKind.Error);
        }

        /// <summary>
        /// Shows one of this controller's lines on the menu's toast (<see cref="ToastNotificationAPI"/>, the one the
        /// friends panel uses). They used to go to a <c>ToastChannel</c> field that was never assigned on
        /// PartyServices.prefab, and whose only listener (ToastHolder) sits on five vessel prefabs, never in
        /// Menu_Main: every refusal before teardown and every bounce notice showed nothing (found 2026-12-28).
        /// An empty line shows nothing.
        /// </summary>
        private static void Notice(string line, ToastKind kind)
        {
            if (!string.IsNullOrEmpty(line)) ToastNotificationAPI.Show(line, kind);
        }

        /// <summary>The authored "update your game" line for a party that runs another protocol (empty template: no toast).</summary>
        private string ProtocolMismatchMessage(ProtocolMismatchException pm) =>
            TemplateText.Fill(protocolMismatchToast,
                "name",         string.IsNullOrEmpty(pm.RemoteName) ? protocolUnknownPilotName : pm.RemoteName,
                "otherVersion", string.IsNullOrEmpty(pm.RemoteVersion) ? protocolUnpublishedLabel : pm.RemoteVersion,
                "yourVersion",  pm.LocalVersion);

        /// <summary>
        /// Ends a transition. A host loss reported while it ran is acted on now if the link is still down (the transition
        /// itself may have replaced the dead link, in which case there is nothing to do).
        /// </summary>
        private void EndTransition()
        {
            _transitioning = false;
            if (_pendingHostLoss == null) return;
            string reason = _pendingHostLoss;
            _pendingHostLoss = null;
            if (!IsPlaying() || this == null) return;
            if (IsNetworkLinkUp())
            {
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] Queued host loss ({reason}) needs nothing: the link is up again.");
                return;
            }

            float now = Time.unscaledTime;
            while (_queuedBounceTimes.Count > 0 && now - _queuedBounceTimes.Peek() > QueuedBounceWindowSeconds)
                _queuedBounceTimes.Dequeue();
            if (_queuedBounceTimes.Count >= MaxQueuedBouncesPerWindow)
            {
                CSDebug.LogWarning($"[PartyInviteController] The link dropped again ({reason}) after {MaxQueuedBouncesPerWindow} " +
                                   $"recoveries in {QueuedBounceWindowSeconds:0} s - stopping here; the party presence rejoin keeps trying.");
                return;
            }
            _queuedBounceTimes.Enqueue(now);
            CSDebug.LogWarning($"[PartyInviteController] The link dropped during a transition ({reason}) and is still down - recovering now.");
            HandleHostLossAsync(reason).Forget();
        }

        /// <summary>True while this machine's Netcode link is live: a listening host, or a client still connected to one.</summary>
        internal static bool IsNetworkLinkUp()
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsListening || nm.ShutdownInProgress) return false;
            return nm.IsServer || nm.IsConnectedClient;
        }

        /// <summary>
        /// Whether Netcode is running on this machine, connected or still connecting. Tests substitute it.
        /// </summary>
        internal static Func<bool> IsNetcodeRunning { get; set; } = NetcodeIsRunning;

        internal static bool NetcodeIsRunning()
        {
            var nm = NetworkManager.Singleton;
            return nm != null && nm.IsListening && !nm.ShutdownInProgress;
        }

        /// <summary>Waits up to <paramref name="seconds"/> (unscaled) for the running transition to end. True when it did.</summary>
        private async UniTask<bool> WaitForTransitionEndAsync(float seconds)
        {
            CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Another transition is running - waiting for it to finish.");
            float until = Time.unscaledTime + Mathf.Max(0f, seconds);
            while (_transitioning && Time.unscaledTime < until)
            {
                await UniTask.Yield(PlayerLoopTiming.Update);
                if (!IsPlaying() || this == null) return false;
            }
            return !_transitioning;
        }

        /// <summary>
        /// A join into <paramref name="sessionId"/> found its party gone (its lobby deleted, or a Relay allocation that died
        /// with a frozen host): stop offering it on this machine (<see cref="DeadPartySessions"/>) and refresh the online list.
        /// </summary>
        private static void MarkSessionDead(string sessionId, string label)
        {
            if (string.IsNullOrEmpty(sessionId)) return;
            DeadPartySessions.Mark(sessionId);
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] {label}: session {sessionId} is gone - no longer offered here.");
            HostConnectionService.Instance?.ForceRefreshNow();
        }

        /// <summary>
        /// True when a no-invite join (Join, Spectate, Rejoin) from this machine would end a party other pilots are in:
        /// we host it and it holds more than us. Pure on the party data, so it is tested without a network.
        /// </summary>
        internal static bool WouldEndOwnParty(HostConnectionDataSO data) =>
            data != null && data.IsPartyHost && !data.IsSpectating &&
            data.PartyMembers != null && data.PartyMembers.Count > 1;

        /// <summary>
        /// Whether Play is running. Tests substitute it; it is Unity's own flag otherwise. In the editor a Stop that
        /// is already requested counts as ended: <c>Application.isPlaying</c> stays true until Play has torn down,
        /// and in that window UniTask resumes the awaiting flow from the editor's update loop, where a scene load
        /// returns null (Bug Ledger E-0de9ec6c70 again on belac's 2026-11-06 Regatta, past the B38 guard).
        /// </summary>
        internal static Func<bool> IsPlaying { get; set; } = UnityIsPlaying;

        internal static bool UnityIsPlaying()
        {
#if UNITY_EDITOR
            if (!UnityEditor.EditorApplication.isPlayingOrWillChangePlaymode) return false;
#endif
            return Application.isPlaying;
        }

        /// <summary>
        /// True once Play has stopped or this controller is gone, so the flow that awaited must stop
        /// (B38, Docs/PartySystem/BUGS.md). The recovery and the leave-lobby flow await the party leave and
        /// the Netcode shutdown (seconds, with a timeout) before loading Menu_Main; when Play stopped in that
        /// window, the load ran in edit mode and threw ("This can only be used during play mode", Bug Ledger
        /// E-41b7610878; on Unity 6000.3 a null operation, "Value cannot be null. Parameter name:
        /// asyncOperation", E-0de9ec6c70), and the solo session after it would have been created in edit
        /// mode, where nothing ever leaves it.
        /// </summary>
        private bool PlayEnded(string flow)
        {
            if (IsPlaying() && this != null) return false;
            CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] Play ended during the {flow} - stopping it.");
            return true;
        }

        /// <summary>
        /// Restarts the local NetworkManager host so the user returns to a functional
        /// menu state after a failed transition.
        /// </summary>
        private async UniTask RecoverFromFailedTransitionAsync()
        {
            // Recovery may be entered from a thread-pool continuation; land on
            // PlayerLoop.Update to guarantee main thread before touching anything.
            await UniTask.Yield(PlayerLoopTiming.Update);
            if (PlayEnded("recovery")) return;
            CSDebug.LogVerbose(CSLogChannel.Party, "[PartyInviteController] Attempting recovery - recreating solo Relay session");

            // A spectate that failed or lost its host must not leave the approval payload armed:
            // the solo session recreated below would otherwise present it to ITSELF on start.
            SpectatorSession.EndLocal();

            try
            {
                // Failed-transition cleanup: explicitly destroy the local
                // player+vessel left behind by the half-completed accept. The
                // decomposed sequence below then mirrors cold-boot exactly - see
                // LeavePartyAndReturnToMenuAsync for the architectural rationale.
                if (gameData != null)
                {
                    gameData.DestroyPlayerAndVessel();
                    gameData.ResetRuntimeData();
                }

                var hcs = HostConnectionService.Instance;
                if (hcs != null)
                    await hcs.LeavePartySessionAsync().AsMainThread();
                if (PlayEnded("recovery")) return;

                await _networkTransition.ShutdownAsync(shutdownTimeoutSeconds, CancellationToken.None).AsMainThread();
                _networkTransition.ClearStaleReferences();
                if (PlayEnded("recovery")) return;

                await SceneManager.LoadSceneAsync(_sceneNames.MainMenuScene, LoadSceneMode.Single)
                    .ToUniTask();
                if (PlayEnded("recovery")) return;

                if (hcs != null)
                    await hcs.EnsurePartySessionAsync().AsMainThread();
            }
            catch (Exception e)
            {
                if (PlayEnded("recovery")) return;
                CSDebug.LogError($"[PartyInviteController] Recovery failed ({e.GetType().Name}): {e}");
                CSDebug.LogVerbose(CSLogChannel.Party, $"[PartyInviteController] NetDiag: class={CosmicShore.Utility.NetworkDiagnostics.ClassifyException(e)} | {CosmicShore.Utility.NetworkDiagnostics.GetSnapshot()}");
            }
        }
    }
}
