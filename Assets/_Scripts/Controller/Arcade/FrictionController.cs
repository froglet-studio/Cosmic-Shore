using System.Linq;
using System.Threading;
using Cysharp.Threading.Tasks;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.Rendering;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Soap;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Friction: Skim-Race-style crystal collection under Joust-style hunter pressure.
    /// Reach the per-intensity crystal target before time runs out or every human player
    /// is eliminated by the Rhino hunters. Modeled directly on SkimRaceController for the
    /// track/seed/replay plumbing, with hunter-elimination and storm-hazard handling added.
    ///
    /// Scoring is delegated to <see cref="FrictionScoringRuleSO"/> like every other mode: the
    /// rule owns the end condition the crystal monitor polls, the "remaining" readout the goal
    /// stack draws, the per-player scores and the ranked results the scoreboard shows. This
    /// controller only decides WHICH of the three end conditions fired and replicates that.
    /// </summary>
    public class FrictionController : MultiplayerDomainGamesController
    {
        [Header("Course")]
        [SerializeField] SegmentSpawner segmentSpawner;
        [SerializeField] int baseNumberOfSegments = 10;
        [SerializeField] int baseStraightLineLength = 400;
        [SerializeField] bool scaleNumberOfSegmentsWithIntensity = true;
        [SerializeField] bool scaleLengthWithIntensity = true;

        [Header("Seed")]
        [SerializeField] int seed = 0;

        [Header("Storm (Intensity 3-4)")]
        [Tooltip("URP fog/color-grading Volume — weight ramps up from Intensity 2 to 4. Purely visual.")]
        [SerializeField] Volume stormVolume;
        [SerializeField] int stormRampStartIntensity = 2;
        [SerializeField] int stormRampFullIntensity = 4;

        [Header("Lightning (Intensity 4)")]
        [SerializeField] FrictionLightningStrikeController lightningController;
        [SerializeField] int lightningMinIntensity = 4;

        [Header("Hunter Catch Penalty")]
        [Tooltip("Lives a pilot starts the run with, per intensity: element 0 is I1, element 3 is I4. " +
                 "A Rhino catch costs one; at zero they are eliminated and AllHumansEliminatedTurnMonitor " +
                 "ends the run. An intensity past the end of the list uses the last entry.")]
        [SerializeField] int[] livesByIntensity = { 3, 3, 2, 1 };

        [Tooltip("Lives one catch costs. The gore's own same-victim cooldown (1.4s on " +
                 "VesselCombatHitByGore) paces it, so this is per SCORED hit, not per frame of contact.")]
        [SerializeField, Min(1)] int livesPerCatch = 1;

        [Tooltip("Drag Event_CombatHitStats.asset — the channel VesselCombatHitBySkimmerEffectSO raises " +
                 "a scored contact on, the same one StatsManager scores from. A catch costs a life ONLY " +
                 "for a hit admitted there, which is what keeps the petals and the life one event.")]
        [SerializeField] ScriptableEventCombatHitStats onCombatHitLanded;

        [Tooltip("Drag Resources/Channels/CatchLivesChannel.asset — the goal stack draws it as a quiet " +
                 "row under the objective. WITHOUT it a catch is untrackable: Friction's rule scores " +
                 "CRYSTALS, so a gore's combat points are counted and never shown, and Lives reaches no " +
                 "other UI in the project. Published per-machine from the LOCAL pilot's own stats.")]
        [SerializeField] ScriptableEventString localLivesChannel;

        [Header("Rewards")]
        [Tooltip("Auto-unlocked in the local Hangar when the local player wins at max intensity.")]
        [SerializeField] SO_Vessel rhinoUnlockReward;
        [SerializeField] int rhinoUnlockAtIntensity = 4;

        [Header("Turn Monitors")]
        [Tooltip("Shared with TurnMonitorController — reused here to check *why* the turn ended, since all three Friction monitors OR-trigger the same OnTurnEndedCustom callback.")]
        [SerializeField] AllHumansEliminatedTurnMonitor allHumansEliminatedMonitor;

        [Header("Scoring")]
        [Tooltip("Drag FrictionScoringRule.asset - the per-mode scoring strategy (end condition, " +
                 "remaining readout, scores, results, reveal). Published to GameDataSO.ScoringRule " +
                 "on spawn; the shared crystal monitor and the HUD goal stack both read it there.")]
        [SerializeField] ScoringRuleSO rule;

        [Header("Hunter Activation")]
        [Tooltip("At or below this intensity the hunters hold position when the countdown ends and only start pursuing once a human collects their first crystal. Above it they engage immediately. Set to 0 to always engage immediately.")]
        [SerializeField] int hunterDormancyMaxIntensity = 2;

        [Tooltip("Raised server-side by OmniCrystalImpactor whenever a vessel collects a crystal — the trigger that wakes dormant hunters.")]
        [SerializeField] ScriptableEventCrystalStats onCrystalCollected;

        [Header("Hunter Pursuit")]
        [Tooltip("How the Rhino hunters chase, harass and catch the Squirrels (FRICTION_HUNTER_AI.md). " +
                 "Untick 'Use Hunter Pilot' to hand them back to the platform autopilot.")]
        [SerializeField] FrictionHunterTuning hunterTuning = new();

        int Intensity => Mathf.Max(1, gameData.SelectedIntensity.Value);

        readonly FrictionHunterPilot _hunterPilot = new();
        bool _huntersDormant;
        bool _matchEnded;
        bool _reachedTarget;
        FrictionOutcome _outcome = FrictionOutcome.TimeExpired;
        bool _trackSpawned;
        CancellationTokenSource _seedPollCts;
        readonly NetworkVariable<int> _netTrackSeed = new(0);

        /// <summary>
        /// How the run finished. Server-authoritative, replicated to every client by
        /// <see cref="SyncFinalResults_ClientRpc"/>. The end-game headline itself comes from
        /// <see cref="FrictionScoringRuleSO.BuildReveal"/> off replicated GameDataSO state;
        /// this is the controller's own record of the cause (the Rhino unlock gates on it).
        /// </summary>
        public FrictionOutcome Outcome => _outcome;

        /// <summary>True only when a player actually reached the crystal target.</summary>
        public bool ReachedTarget => _reachedTarget;

        protected override bool UseGolfRules => true;
        protected override bool UseSceneReloadForReplay => true;

        // Friction handles end-game through OnTurnEndedCustom (server-side outcome detection) →
        // SyncFinalResults_ClientRpc, which calls InvokeWinnerCalculated + InvokeMiniGameEnd.
        // Suppress the base controller's turn→round→game flow so we don't get a duplicate
        // InvokeMiniGameEnd from SyncGameEnd_ClientRpc.
        protected override bool HasEndGame => false;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.ScoringRule = rule;

            // The lives row's channel is found the way the goal stack finds it - Resources - when the
            // scene leaves the field empty. It MUST resolve before the turn starts: BindLocalLivesRow
            // runs inside OnMiniGameTurnStarted, and a throw there stops every listener after it,
            // including the one that starts the turn monitors - which is how the clock and the crystal
            // goal vanished from Friction's HUD (2026-12-14).
            if (localLivesChannel == null)
                localLivesChannel = Resources.Load<ScriptableEventString>(LocalLivesChannelPath);
            if (localLivesChannel == null)
                CSDebug.LogError($"[FrictionController] No lives channel: assign localLivesChannel or keep " +
                                 $"Resources/{LocalLivesChannelPath}.asset. The lives row will not draw.");

            numberOfRounds = 1;
            numberOfTurnsPerRound = 1;
            _matchEnded = false;
            _reachedTarget = false;
            _huntersDormant = false;
            _outcome = FrictionOutcome.TimeExpired;

            if (segmentSpawner) segmentSpawner.ExternalResetControl = true;

            _netTrackSeed.OnValueChanged += OnTrackSeedChanged;

            if (IsServer)
            {
                SpawnTrackEarly().Forget();

                // Hunter dormancy is decided and applied server-side only: AI vessels are
                // server-owned, so their pilots and movement never run on remote clients
                // (Player.StartPlayer early-returns there) and the frozen transform
                // replicates through the vessel's NetworkTransform like any other.
                gameData.OnMiniGameTurnStarted.OnRaised += HandleTurnStartedForLives;
                gameData.OnMiniGameTurnStarted.OnRaised += HandleTurnStartedForHunters;
                onCrystalCollected.OnRaised += HandleCrystalCollectedForHunters;
                onCombatHitLanded.OnRaised += HandleCombatHitForCatchPenalty;
            }
            else if (_netTrackSeed.Value != 0)
            {
                SpawnTrackLocally(_netTrackSeed.Value);
            }
            else
            {
                StartSeedPoll();
            }

            // EVERY PEER, outside the server/client chain above: Lives replicates, and each machine
            // must show its OWN pilot's count. Bound at turn start because LocalRoundStats does not
            // exist yet here — the player-vessel pair resolves later.
            gameData.OnMiniGameTurnStarted.OnRaised += BindLocalLivesRow;

            ApplyStormVisuals();
        }

        public override void OnNetworkDespawn()
        {
            CancelSeedPoll();
            _netTrackSeed.OnValueChanged -= OnTrackSeedChanged;
            gameData.OnMiniGameTurnStarted.OnRaised -= HandleTurnStartedForLives;
            gameData.OnMiniGameTurnStarted.OnRaised -= HandleTurnStartedForHunters;
            onCrystalCollected.OnRaised -= HandleCrystalCollectedForHunters;
            onCombatHitLanded.OnRaised -= HandleCombatHitForCatchPenalty;
            gameData.OnMiniGameTurnStarted.OnRaised -= BindLocalLivesRow;
            DetachLocalLivesRow();
            _hunterPilot.Disarm();
            lightningController?.Deactivate();
            base.OnNetworkDespawn();
        }

        /// <summary>Server, once a frame while the turn runs: the hunters' steering points. A dormant hunter
        /// (autopilot off) is skipped inside the pilot, so dormancy and pursuit do not fight.</summary>
        void Update()
        {
            if (!IsServer || _matchEnded || !_hunterPilot.IsArmed) return;
            if (gameData == null || !gameData.IsTurnRunning) return;
            _hunterPilot.Tick();
        }

        // ── Lives ─────────────────────────────────────────────────────────

        /// <summary>
        /// Server: deals every pilot this intensity's lives as the turn starts. It must run on
        /// <c>OnMiniGameTurnStarted</c> and not in <see cref="OnCountdownTimerEnded"/>: the countdown
        /// ClientRpc zeroes every stat for the game start (<c>ZeroStatsForGameStartOnce</c> ->
        /// <c>IRoundStats.Cleanup</c>, which sets Lives to 0) AFTER that override ran, so lives dealt
        /// there were wiped and every run began on 0, the first catch eliminating. StartTurn raises
        /// this event after the zero, in the same RPC.
        /// </summary>
        void HandleTurnStartedForLives()
        {
            if (!IsServer) return;

            int lives = LivesForIntensity(livesByIntensity, Intensity);
            foreach (var stats in gameData.RoundStatsList)
            {
                stats.Lives = lives;
                stats.IsEliminated = false;
            }
        }

        /// <summary>
        /// Lives for an intensity from a per-intensity table (index 0 is I1). An intensity past the
        /// end uses the last entry; an empty table, or an entry below 1, deals one life.
        /// </summary>
        public static int LivesForIntensity(int[] table, int intensity)
        {
            if (table is not { Length: > 0 }) return 1;
            int index = Mathf.Clamp(intensity - 1, 0, table.Length - 1);
            return Mathf.Max(1, table[index]);
        }

        // ── Hunter dormancy ───────────────────────────────────────────────

        /// <summary>
        /// <see cref="GameDataSO.SetPlayersActive"/> starts every player — hunters
        /// included — the instant the countdown ends. At the low intensities we put them
        /// straight back to sleep here rather than special-casing hunters inside the
        /// shared activation sweep. Hooked to OnMiniGameTurnStarted (raised by
        /// StartTurn, immediately after SetPlayersActive in the same ClientRpc) so the
        /// ordering holds regardless of when the host executes that RPC locally.
        /// </summary>
        void HandleTurnStartedForHunters()
        {
            if (!IsServer || Intensity > hunterDormancyMaxIntensity) return;

            _huntersDormant = true;
            ApplyHunterDormancy(true);
            CSDebug.Log($"[FrictionController] Intensity {Intensity}: hunters dormant until first crystal.");
        }

        /// <summary>
        /// Wakes the pack on the first crystal a human takes. Hunters seek players rather
        /// than crystals, but a Rhino can still clip one in passing — and the Squirrel racers
        /// fly the Skim Race pilot, which takes its first crystal within seconds of the start.
        /// Checking only "not a hunter" let a racer end the low intensities' quiet start before
        /// the person had flown to a crystal, so the collector must be a human.
        /// </summary>
        void HandleCrystalCollectedForHunters(CrystalStats crystalStats)
        {
            if (!IsServer || !_huntersDormant) return;
            if (!gameData.Players.Any(p => p != null && p.Name == crystalStats.PlayerName && !p.IsInitializedAsAI)) return;

            _huntersDormant = false;
            ApplyHunterDormancy(false);
            CSDebug.Log($"[FrictionController] {crystalStats.PlayerName} took the first crystal — hunters engaging.");
        }

        void ApplyHunterDormancy(bool dormant)
        {
            foreach (var player in gameData.Players)
            {
                if (!IsHunter(player)) continue;

                // IsStationary is the project's established freeze idiom (see
                // ShapeDrawingManager / SinglePlayerFreestyleController): VesselTransformer
                // and AIPilot both early-return on it, so the hunter holds its spawn slot.
                // The pilot toggle stops the ability and target-seek coroutines outright.
                player.Vessel.VesselStatus.IsStationary = dormant;
                player.Vessel.ToggleAIPilot(!dormant);
            }
        }

        // ── Tracking the catch ─────────────────────────────────────────────

        /// <summary>
        /// WITHOUT THIS A WORKING PENALTY IS INVISIBLE, which is how it was reported: "the Rhino
        /// catches the player, nothing seems to happen."
        ///
        /// <para>A catch takes petals, silences, scores combat points and costs a life — and Friction
        /// could show none of it. Its <c>ScoringRuleSO</c> races CRYSTALS, so the combat points
        /// <c>StatsManager</c> credits are never read by its scoreboard, and <see cref="IRoundStats.Lives"/>
        /// reaches no UI anywhere in the project. All a caught pilot saw was petals leaving the hull and
        /// about a second of silence, with no number anywhere that moved.</para>
        ///
        /// <para>PER MACHINE, from the LOCAL pilot's own stats. Lives is a NetworkVariable whose change
        /// callback fires on every peer, so the row needs no server round trip — and must not be published
        /// BY the server, or a guest would read the host's count. Bound at turn start because
        /// <c>LocalRoundStats</c> is not resolved at network spawn.</para>
        /// </summary>
        void BindLocalLivesRow()
        {
            DetachLocalLivesRow();

            _watchedLives = gameData.LocalRoundStats;
            if (_watchedLives == null) return;

            _watchedLives.OnLivesChanged += HandleLocalLivesChanged;
            PublishLocalLives(_watchedLives.Lives);
        }

        void HandleLocalLivesChanged(IRoundStats stats) => PublishLocalLives(stats?.Lives ?? 0);

        /// <summary>
        /// The lives row is a quiet extra; it must never take the turn start down with it. A missing
        /// channel was already reported loudly at spawn, so here it is skipped.
        /// </summary>
        void PublishLocalLives(int lives)
        {
            if (localLivesChannel != null) localLivesChannel.Raise(lives.ToString());
        }

        /// <summary>Resources path of the lives channel; the same asset <c>GoalStack</c> listens on.</summary>
        const string LocalLivesChannelPath = "Channels/CatchLivesChannel";

        /// <summary>
        /// Detach from the EXACT stat we subscribed to, not from whatever is in the roster now.
        /// <c>RoundStats</c> lives on the PERSISTENT Player object, so a stat survives this scene; the
        /// roster lists are cleared before this scene's objects are destroyed, so a detach that re-walked
        /// <c>RoundStatsList</c> would detach from nothing and leak this delegate into the next match.
        /// </summary>
        void DetachLocalLivesRow()
        {
            if (_watchedLives != null) _watchedLives.OnLivesChanged -= HandleLocalLivesChanged;
            _watchedLives = null;
        }

        IRoundStats _watchedLives;

        // ── The catch penalty ──────────────────────────────────────────────

        /// <summary>
        /// THE PENALTY FOR BEING CAUGHT, and it rides a hit somebody else already decided.
        ///
        /// <para>A catch is the Rhino's own gore: <c>VesselCombatHitBySkimmerEffectSO</c> admits it
        /// through <see cref="CombatHitDrain.TryAdmit"/>, the gore take knocks the victim's petals
        /// loose, the hit silences them for what it is worth, and the whole event is published on
        /// this channel. Friction adds its own stake — a life — by LISTENING to that, rather than
        /// by running a second contact effect of its own.</para>
        ///
        /// <para>That is not a refactor for tidiness, it is what makes the penalty legal and
        /// correct. PvP is petals only (LOCKED, Garrett 2026-10-10) and immunity from the score is
        /// the same as immunity from the theft, so a life taken OUTSIDE that gate would mean a
        /// warded pilot keeping every petal and still losing a life. Riding the admitted hit also
        /// means the gore's 1.4s same-victim cooldown paces the life loss (no second invulnerability
        /// window to keep in step), and a contact the gore REFUSED — too slow to ram, or a rival
        /// backing into a hunter — costs nothing at all.</para>
        ///
        /// <para>Server-only: the reporter already elected one machine to speak for the contact
        /// (<c>requireOwningMachine</c>), and <see cref="IRoundStats.Lives"/> replicates from the
        /// server, so this must not also run on a client's own replay of the same hit.</para>
        /// </summary>
        void HandleCombatHitForCatchPenalty(CombatHitStats hit)
        {
            if (!IsServer || _matchEnded) return;

            // Only a HUNTER's hit is a catch. A human cannot be hit by another human here (Friction
            // seats one domain of humans against the Blue pack), but the test is on the tag rather
            // than on the domain so it stays true if the mode ever seats two human domains.
            if (!IsHunterName(hit.ShooterName)) return;
            if (IsHunterName(hit.VictimName)) return;

            var victim = gameData.RoundStatsList.FirstOrDefault(s => s.Name == hit.VictimName);
            if (victim == null || victim.IsEliminated) return;

            victim.Lives = Mathf.Max(0, victim.Lives - livesPerCatch);

            if (victim.Lives > 0)
            {
                CSDebug.Log($"[FrictionController] {hit.VictimName} caught by {hit.ShooterName} — " +
                            $"{victim.Lives} left.");
                return;
            }

            victim.IsEliminated = true;
            CSDebug.Log($"[FrictionController] {hit.VictimName} caught by {hit.ShooterName} — eliminated.");
        }

        /// <summary>
        /// Identifies hunters by the <see cref="FrictionHunterTag"/> that
        /// FrictionHunterVesselInitializer stamps on each spawned hunter vessel — the same
        /// marker the hunter-only impact effects use — rather than by Domain or vessel
        /// class, both of which can change independently of hunter status.
        /// </summary>
        public static bool IsHunter(IPlayer player) =>
            player?.Vessel != null
            && player.Vessel.Transform.TryGetComponent<FrictionHunterTag>(out _);

        bool IsHunterName(string playerName) =>
            gameData.Players.Any(p => p.Name == playerName && IsHunter(p));

        // ── Track spawning (mirrors HexRaceController) ────────────────────

        void OnTrackSeedChanged(int previousValue, int newValue)
        {
            if (newValue != 0)
                SpawnTrackLocally(newValue);
        }

        void StartSeedPoll()
        {
            CancelSeedPoll();
            _seedPollCts = CancellationTokenSource.CreateLinkedTokenSource(destroyCancellationToken);
            WaitForTrackSeed(_seedPollCts.Token).Forget();
        }

        void CancelSeedPoll()
        {
            _seedPollCts?.Cancel();
            _seedPollCts?.Dispose();
            _seedPollCts = null;
        }

        async UniTaskVoid WaitForTrackSeed(CancellationToken ct)
        {
            try
            {
                for (int i = 0; i < 50; i++)
                {
                    await UniTask.Delay(100, DelayType.UnscaledDeltaTime, cancellationToken: ct);

                    if (_trackSpawned) return;

                    if (_netTrackSeed.Value != 0)
                    {
                        SpawnTrackLocally(_netTrackSeed.Value);
                        return;
                    }
                }

                CSDebug.LogWarning("[FrictionController] Client poll: timed out after 5s waiting for track seed.");
            }
            catch (System.OperationCanceledException)
            {
                // Network despawn or object destroyed — expected
            }
        }

        async UniTaskVoid SpawnTrackEarly()
        {
            await UniTask.Delay(1500, DelayType.UnscaledDeltaTime);
            if (!IsServer || _trackSpawned) return;

            int generatedSeed = (seed != 0) ? seed : Random.Range(int.MinValue, int.MaxValue);
            _netTrackSeed.Value = generatedSeed;
            SpawnTrack_ClientRpc(generatedSeed);
        }

        [ClientRpc]
        void SpawnTrack_ClientRpc(int trackSeed) => SpawnTrackLocally(trackSeed);

        protected override void OnCountdownTimerEnded()
        {
            if (!IsServer) return;

            if (_netTrackSeed.Value == 0)
            {
                int generatedSeed = (seed != 0) ? seed : Random.Range(int.MinValue, int.MaxValue);
                _netTrackSeed.Value = generatedSeed;
            }
            SpawnTrack_ClientRpc(_netTrackSeed.Value);

            // Lives are dealt at turn start (HandleTurnStartedForLives), after the game-start zero.

            if (lightningController && Intensity >= lightningMinIntensity)
                lightningController.Activate();

            base.OnCountdownTimerEnded();

            // After the base call: the hunters exist and are started. A hunter the dormancy hook then parks (I1-I2)
            // keeps its steering hooks; the pilot skips it until it wakes.
            _hunterPilot.Arm(gameData, hunterTuning, Intensity, Vector3.zero);
        }

        void SpawnTrackLocally(int trackSeed)
        {
            if (_trackSpawned || !segmentSpawner) return;

            segmentSpawner.Seed = trackSeed;
            segmentSpawner.NumberOfSegments = scaleNumberOfSegmentsWithIntensity
                ? baseNumberOfSegments * Intensity
                : baseNumberOfSegments;
            segmentSpawner.StraightLineLength = scaleLengthWithIntensity
                ? baseStraightLineLength / Intensity
                : baseStraightLineLength;
            segmentSpawner.Initialize();
            _trackSpawned = true;
        }

        void ApplyStormVisuals()
        {
            if (!stormVolume) return;
            stormVolume.weight = Mathf.InverseLerp(stormRampStartIntensity, stormRampFullIntensity, Intensity);
        }

        // ── Server-authoritative outcome detection ─────────────────────────

        /// <summary>
        /// Friction combines three OR-triggered TurnMonitors (crystal target, time limit,
        /// all-humans-eliminated) into one callback, so unlike HexRace/Joust (single
        /// monitor each) we must re-check which condition is actually true here.
        /// Priority: reaching the crystal target wins outright, even if time/elimination
        /// technically also became true on the same frame.
        /// </summary>
        protected override void OnTurnEndedCustom()
        {
            base.OnTurnEndedCustom();
            if (!IsServer || _matchEnded) return;
            _hunterPilot.Disarm();

            // Domain-aggregated, like SkimRace: the first active domain whose summed crystals
            // reach the target wins together. The hunters are Blue - never an active domain -
            // so a crystal one clips in passing cannot win for anyone.
            if (rule.IsObjectiveReached(gameData, out var winningDomain))
            {
                HandleWin(winningDomain);
                return;
            }

            // Re-use the same monitor the TurnMonitorController already runs, rather than
            // duplicating its human-vs-AI RoundStats query here.
            bool allEliminated = allHumansEliminatedMonitor && allHumansEliminatedMonitor.CheckForEndOfTurn();
            HandleLoss(allEliminated);
        }

        void HandleWin(Domains winningDomain)
        {
            _matchEnded = true;
            _reachedTarget = true;
            float finishTime = gameData.LocalRoundStats?.Score ?? 0f;

            // Representative winner name = best individual contributor on the winning domain.
            // Display strings only - VICTORY/DEFEAT attribution is by WinnerDomain.
            var winnerRep = gameData.RoundStatsList
                .Where(s => s.Domain == winningDomain)
                .OrderByDescending(s => s.CrystalsCollected)
                .FirstOrDefault();

            // Winning domain = finish time; everyone else = crystals-left sentinel (the rule owns it).
            rule.AssignScores(gameData, winningDomain, finishTime);

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);
            SyncFinalResultsSnapshot(winnerRep?.Name ?? "", winningDomain, FrictionOutcome.TargetReached);
        }

        void HandleLoss(bool allEliminated)
        {
            _matchEnded = true;
            CSDebug.Log($"[FrictionController] Run ended without reaching target={rule.TargetFor(gameData)}. Cause={(allEliminated ? "all humans eliminated" : "time expired")}");

            // No winner: Domains.Blue is the project's "no team" sentinel, so end-game screens
            // (and anything else reading WinnerDomain) correctly report that nobody won rather
            // than crowning whoever happened to rank first. With no player on Blue the rule
            // hands the whole roster the crystals-left sentinel, so the scoreboard still ranks
            // teams by how close they got.
            rule.AssignScores(gameData, Domains.Blue, 0f);

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);
            SyncFinalResultsSnapshot("", Domains.Blue,
                allEliminated ? FrictionOutcome.AllHumansEliminated : FrictionOutcome.TimeExpired);
        }

        protected override void SetupNewRound()
        {
            if (_matchEnded) return;
            base.SetupNewRound();
        }

        void SyncFinalResultsSnapshot(string winnerName, Domains winnerDomain, FrictionOutcome outcome)
        {
            var list = gameData.RoundStatsList;
            int count = list.Count;

            var names = new FixedString64Bytes[count];
            var scores = new float[count];
            var domains = new int[count];
            var crystals = new int[count];

            for (int i = 0; i < count; i++)
            {
                names[i] = new FixedString64Bytes(list[i].Name);
                scores[i] = list[i].Score;
                domains[i] = (int)list[i].Domain;
                crystals[i] = list[i].CrystalsCollected;
            }

            SyncFinalResults_ClientRpc(names, scores, domains, crystals,
                new FixedString64Bytes(winnerName), (int)winnerDomain, (int)outcome);
        }

        [ClientRpc]
        void SyncFinalResults_ClientRpc(
            FixedString64Bytes[] names,
            float[] scores,
            int[] domains,
            int[] crystalsCollected,
            FixedString64Bytes winnerName,
            int winnerDomain,
            int outcome)
        {
            for (int i = 0; i < names.Length; i++)
            {
                string n = names[i].ToString();
                var stat = gameData.RoundStatsList.FirstOrDefault(s => s.Name == n);
                if (stat == null) continue;

                stat.Score = scores[i];
                stat.Domain = (Domains)domains[i];
                stat.CrystalsCollected = crystalsCollected[i];
            }

            _outcome = (FrictionOutcome)outcome;
            _reachedTarget = _outcome == FrictionOutcome.TargetReached;

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);

            // SetResults BEFORE the winner is written, never after. SetResults reads an empty
            // WinnerName / a Blue WinnerDomain as "the mode never set it" and fills both from
            // Results[0] - but on a run the clock (or the hunters) ended, Blue/"" IS the answer:
            // nobody reached the crystal target. Written the other way round, whoever led at the
            // buzzer was crowned, so a Squirrel holding one crystal when time ran out won the
            // match (VICTORY reveal, scoreboard banner, analytics "won"). The timer is a way to
            // LOSE, not a way to win; only the crystal target wins.
            gameData.SetResults(rule.BuildResults(gameData));
            gameData.WinnerName = winnerName.ToString();
            gameData.WinnerDomain = (Domains)winnerDomain;

            TryAwardRhinoUnlock();

            gameData.InvokeWinnerCalculated();
            gameData.InvokeMiniGameEnd();
        }

        /// <summary>
        /// Auto-unlocks Rhino in the local player's Hangar the first time they win a
        /// Friction match at the configured max intensity. Simplification: this checks
        /// "won at max intensity" rather than tracking completion of all 4 intensities
        /// across separate matches, since no cross-match progress tracker exists for
        /// Friction (or any other mode) yet.
        /// </summary>
        void TryAwardRhinoUnlock()
        {
            // _reachedTarget (not just "WinnerName is set") gates this — a loss still
            // populates WinnerName/WinnerDomain with the best-scoring player so the
            // Scoreboard can rank everyone, but that's not an actual win.
            if (!_reachedTarget || !rhinoUnlockReward || Intensity < rhinoUnlockAtIntensity) return;

            var localName = gameData.LocalPlayer?.Name;
            if (string.IsNullOrEmpty(localName) || localName != gameData.WinnerName) return;

            if (rhinoUnlockReward.IsLocked)
                VesselUnlockSystem.UnlockVessel(rhinoUnlockReward);
        }
    }
}
