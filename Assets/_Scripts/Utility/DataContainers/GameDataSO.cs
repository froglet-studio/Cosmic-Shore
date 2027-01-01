using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Gameplay;
using CosmicShore.Data;
using CosmicShore.Soap;
using Unity.Netcode;
using Unity.Services.Multiplayer;
using UnityEngine;
using UnityEngine.Serialization;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using CosmicShore.Core;
using IPlayer = CosmicShore.Gameplay.IPlayer;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Every MiniGame in the project should use the same asset of this SO.
    /// It connects MiniGameBase with SceneLoader, StatsManager, TurnMonitor, Arcade, MultiplayerSetup and others.
    /// </summary>
    [CreateAssetMenu(
        fileName = "DataContainer_" + nameof(GameDataSO),
        menuName = "ScriptableObjects/Data Containers/" + nameof(GameDataSO))]
    public class GameDataSO : ScriptableObject
    {
        // Events - Maybe later it will be better to change all Actions to ScriptableEvent of SOAP
        public ScriptableEventNoParam OnLaunchGame;
        public ScriptableEventBool OnSceneTransition;
        public ScriptableEventNoParam OnSessionStarted;
        public ScriptableEventNoParam OnInitializeGame;
        public ScriptableEventNoParam OnMiniGameRoundStarted;
        public ScriptableEventNoParam OnClientReady;
        public ScriptableEventNoParam OnMiniGameTurnStarted;
        public ScriptableEventNoParam OnMiniGameTurnEnd;
        public ScriptableEventNoParam OnMiniGameRoundEnd;
        public ScriptableEventNoParam OnMiniGameEnd;
        public ScriptableEventNoParam OnWinnerCalculated;
        public ScriptableEventNoParam OnResetForReplay;
        public ScriptableEventNoParam OnSessionEnded;
        public ScriptableEventUlong OnPlayerNetworkSpawnedUlong;
        public ScriptableEventNoParam OnVesselNetworkSpawned;
        public ScriptableEventUlong OnPlayerPairInitialized;

        /// <summary>
        /// A vessel landed a shot on an opposing vessel. Raised by the combat-hit impact
        /// effects on whichever machine simulated the shot (projectiles are local objects, so
        /// that is the shooter's machine) and consumed by the single-writer
        /// <c>StatsManager.CombatHitLanded</c>, which arbitrates server-vs-client attribution.
        ///
        /// It lives HERE rather than on the effect assets' own serialized field alone, or on a
        /// field of StatsManager, because StatsManager already carries this object in every
        /// scene - so gunnery records everywhere with nothing per-scene to wire, the same
        /// reasoning that moved the fauna-kill channel onto CellRuntimeDataSO.
        /// </summary>
        public ScriptableEventCombatHitStats OnCombatHitLanded;

        public event Action<string, Domains> OnPlayerAdded;

        /// <summary>
        /// Raised on every peer when the server-synced per-domain metric sums change (see
        /// <see cref="SetDomainMetricSum"/>). The in-game multiplayer HUD listens so its domain boxes
        /// display the SERVER's authoritative sums verbatim instead of each client re-summing
        /// per-player stats (which can freeze for a client's own player when its own RoundStats
        /// replication lags).
        /// </summary>
        public event Action OnDomainMetricSumsChanged;

        [Header("UI Flow")]
        public ScriptableEventNoParam OnShowGameEndScreen;
        
        // Local player config / state
        public VesselClassTypeVariable selectedVesselClass;
        public IntVariable VesselClassSelectedIndex;
        public IntVariable SelectedPlayerCount;
        public IntVariable SelectedIntensity;

        /// <summary>
        /// Switchback testing: fly each intensity's fixed Blast Run seed (45_501-45_504, <c>SwitchbackBlastRun.FixedSeed</c>)
        /// instead of a random course, so runs can be compared. Set by the launch panel's SEED: RANDOM / FIXED button
        /// (ArcadeGameConfigureModal.SwitchbackSeedPicker.cs).
        /// </summary>
        [NonSerialized] public bool SwitchbackFixedSeed;
        public ResourceCollection ResourceCollection;
        public ThemeManagerDataContainerSO ThemeManagerData;
        
        
        // Game Config / State
        public string SceneName;
        public GameModes GameMode;
        public string LocalPlayerDisplayName;

        [Tooltip("How a pilot is named when an earlier pilot in the same match already has the same display name. " +
                 "Tokens: {name} the display name, {number} the pilot's place among the namesakes (2, 3, ...). " +
                 "Keep {number} in it: the roster keys pilots by name, so two pilots must never read the same.")]
        [SerializeField] string duplicatePlayerNameTemplate = "{name} ({number})";
        public string DuplicatePlayerNameTemplate => duplicatePlayerNameTemplate;
        public int LocalPlayerAvatarId;
        public bool IsWeeklyChallenge;
        public bool IsTraining;
        public bool IsMission;
        public bool IsMultiplayerMode;

        /// <summary>
        /// True once the AUTHORITATIVE game config exists on THIS peer: immediately on the server,
        /// and on arrival of <c>MultiplayerMiniGameControllerBase.SyncGameConfigToClients_ClientRpc</c>
        /// on a client.
        ///
        /// <para><see cref="Cell.AssignConfig"/> gates its IntensityWise choice on this, and must.
        /// That choice reads <see cref="SelectedIntensity"/> - a value only the server can send a
        /// client - and it is STICKY: the first pass latches <c>runtime.Config</c> and no later
        /// correction can re-roll it. A client's cell bootstraps off its FIRST CRYSTAL
        /// (<c>OnCellItemsUpdated</c> → lazy Initialize, ~400 ms after scene load), which can beat
        /// the config broadcast; the SOAP variable's default is 0, so the clamp silently yields
        /// index 0 and that client plays intensity 1's arena for the whole match while the host
        /// plays the one that was chosen. Silent, not an error.</para>
        ///
        /// <c>[NonSerialized]</c> because it is per-session truth about replication, never
        /// authored; cleared on every runtime reset so a replay or a new scene re-arms the gate.
        /// </summary>
        [NonSerialized] public bool GameConfigSynced;

        /// <summary>
        /// Which entry of the mode's course POOL this match lays (0-based), or -1 when none has been drawn - a mode
        /// with no pool keeps -1 for good. SERVER authority: the host draws it once per match
        /// (<c>MultiplayerMiniGameControllerBase.DrawCourseVariant</c>, Regatta's <c>RegattaCoursePoolSO</c>) and
        /// <c>SyncGameConfigToClients_ClientRpc</c> carries it, so a Cell choosing by it
        /// (<c>CellTypeChoiceOptions.CourseVariantWise</c>) builds the same circuit on every machine. Cleared on every
        /// runtime reset, like <see cref="GameConfigSynced"/>, so each match draws afresh.
        /// </summary>
        [NonSerialized] public int CourseVariant = -1;

        /// <summary>
        /// The world the host picked on the launch panel for <see cref="WorldPickFor"/>: a config name out of
        /// <see cref="WorldLibrarySO"/>, <see cref="WorldLibrarySO.Surprise"/>, or empty for the mode's own arena. A pick is
        /// a launch setting: it outlives the scene load, so "play again" keeps it.
        /// </summary>
        [NonSerialized] public string WorldPick;

        /// <summary>The mode the pick was made for. A match of any other mode (a Maelstrom round) ignores it.</summary>
        [NonSerialized] public GameModes WorldPickFor;

        /// <summary>
        /// The world this match is played in, as a <see cref="WorldLibrarySO"/> config name: empty = the mode's own arena,
        /// null = not known yet on this machine. SERVER authority, like <see cref="CourseVariant"/>: drawn once per match by
        /// <see cref="DrawWorld"/>, carried by <c>SyncGameConfigToClients_ClientRpc</c>, cleared on every runtime reset.
        /// </summary>
        [NonSerialized] public string World;

        /// <summary>Server: settle which world this match is played in, once. Whoever needs it first asks (the spawn ring
        /// can ask before the mode's controller has spawned), and an existing answer stands.</summary>
        public string DrawWorld()
        {
            if (World != null) return World;
            var library = WorldLibrarySO.Load();
            // A watched replay is played where it was recorded, whatever was picked last.
            string pick = WorldOverride.Forced ??
                          (IsMaelstromMode || IsWeeklyChallenge || WorldPickFor != GameMode ? string.Empty : WorldPick);
            World = library ? library.Draw(GameMode, pick, UnityEngine.Random.value) : string.Empty;
            return World;
        }

        /// <summary>
        /// True while a Maelstrom session is in progress (set by
        /// <see cref="CosmicShore.Gameplay.MaelstromController"/> at tournament start,
        /// cleared on tournament end / exit). A peer of the other game-context flags
        /// above. Read by the <see cref="CosmicShore.UI.Scoreboard"/> to swap the
        /// per-game lobby buttons for the tournament Continue flow, and synced to
        /// clients via <see cref="CosmicShore.Gameplay.MultiplayerMiniGameControllerBase"/>'s
        /// config RPC so every peer in a minigame scene knows it is inside a tournament.
        /// Like the other context flags it is NOT reset by <see cref="ResetRuntimeData"/>
        /// (it must survive the per-game scene loads); it is cleared in
        /// <see cref="ResetAllData"/> as a quit/session-end safety net.
        /// </summary>
        public bool IsMaelstromMode;

        /// <summary>
        /// True while this session is running as an OFFLINE LOCAL HOST - NetworkManager started
        /// on 127.0.0.1 by <see cref="CosmicShore.Core.OfflineModeService"/> because UGS
        /// auth / Relay could not be reached (Steam offline mode). Everything downstream runs
        /// byte-identically to a solo online session; this flag exists so the online-only
        /// plumbing (matchmaking, party Relay creation) stands down instead of tearing the
        /// local host out from under a running game.
        ///
        /// Single writer: <see cref="CosmicShore.Core.OfflineModeService"/>. Deliberately NOT
        /// cleared by <see cref="ResetRuntimeData"/> or <see cref="ResetAllData"/> - the offline
        /// session lasts until the app restarts (re-entering online mid-session requires a full
        /// re-boot of the party layer; see Docs/OFFLINE_MODE.md §5.1).
        /// [NonSerialized] so a play-mode session can never bake the flag into the asset.
        /// </summary>
        [NonSerialized] public bool IsOfflineSession;

        /// <summary>
        /// Number of AI players to backfill in multiplayer when not enough
        /// human players are present.
        /// A value of 0 means no AI backfill (all human or solo-mode AI logic applies).
        /// </summary>
        public int RequestedAIBackfillCount;

        /// <summary>
        /// The DOMAINS the host hand-placed AI into (the launch panel's Add AI mode), in
        /// placement order. The AI spawner seats bot i in entry i and falls back to its
        /// balanced pick past the end of the list - so an empty list is exactly the old
        /// auto-balanced behaviour, and the list never needs to cover the whole backfill
        /// count. Host-side only: the spawner runs on the server, which is the machine that
        /// configured the launch. [NonSerialized] like the offline flag so a play-mode
        /// session can never bake a roster into the asset.
        /// </summary>
        [NonSerialized] public List<Domains> RequestedAIDomains = new();

        /// <summary>Replace the placed-AI domain list (cleared when <paramref name="domains"/>
        /// is null). The launch pipeline's counterpart to <see cref="ConfigurePlayerCounts"/>.</summary>
        public void SetRequestedAIDomains(IReadOnlyList<Domains> domains)
        {
            RequestedAIDomains.Clear();
            if (domains != null) RequestedAIDomains.AddRange(domains);
        }

        /// <summary>
        /// Where each human stood when the launch panel's Start was pressed - the match seats them there
        /// (<see cref="LaunchDomainLock"/>). [NonSerialized] like the AI roster: launch state, never baked into the asset.
        /// </summary>
        [NonSerialized] public readonly LaunchDomainLock LaunchDomains = new();

        /// <summary>
        /// How well the AI flies this match - the host's pick on the launch panel, written by the
        /// launch pipeline beside <see cref="RequestedAIDomains"/> and read on the server where the
        /// AI is installed (the Skim Race pilot first; <see cref="AIDifficultyRules.IsOfferedFor"/>
        /// lists the modes that read it). Independent of intensity: intensity is the map,
        /// difficulty is the opponent. Pre-launch config like the AI domains, so it survives
        /// <see cref="ResetRuntimeData"/> into the game scene (and its replay reloads) and is
        /// reset only by <see cref="ResetAllData"/>. [NonSerialized] for the same reason the
        /// domain list is: a play-mode session must never bake a setting into the asset.
        /// </summary>
        [NonSerialized] public AIDifficulty RequestedAIDifficulty = AIDifficultyRules.Default;

        /// <summary>
        /// The HULLS picked for the AI seats on the launch panel (a teammate's for an ally, the
        /// host's for any seat), parallel to <see cref="RequestedAIDomains"/> (entry i is bot i).
        /// <see cref="VesselClassType.Random"/> - and anything past the end of the list - means "no
        /// pick": an opponent seat then flies <see cref="OpponentAIVesselClass"/> when the card pins
        /// one, any other seat draws from the card (<see cref="AIHullSeating.SeatHull"/>). Host-side, [NonSerialized], same
        /// lifetime as the domain list.
        /// </summary>
        [NonSerialized] public List<VesselClassType> RequestedAIVessels = new();

        /// <summary>
        /// Each AI seat's OWN difficulty, picked on the launch panel with that AI's pedestal selected, parallel to
        /// <see cref="RequestedAIDomains"/> (entry i is bot i). 0 - and anything past the end - means none of its own:
        /// the seat flies <see cref="RequestedAIDifficulty"/>. Host-side, [NonSerialized], same lifetime as the
        /// domain list.
        /// </summary>
        [NonSerialized] public List<AIDifficulty> RequestedAIDifficulties = new();

        /// <summary>Replace the per-seat difficulties (cleared when <paramref name="difficulties"/> is null).</summary>
        public void SetRequestedAIDifficulties(IReadOnlyList<AIDifficulty> difficulties)
        {
            RequestedAIDifficulties.Clear();
            if (difficulties != null) RequestedAIDifficulties.AddRange(difficulties);
        }

        /// <summary>The difficulty AI seat <paramref name="seat"/> flies: its own pick, else the match's.</summary>
        public AIDifficulty RequestedAIDifficultyAt(int seat) => AIDifficultyRules.ForSeat(
            seat >= 0 && seat < RequestedAIDifficulties.Count ? RequestedAIDifficulties[seat] : 0, RequestedAIDifficulty);

        // The level each spawned AI PILOT flies, by its Player's network id: stamped by the server when it seats
        // the bot, read by every AI that installs a handicap later (a gate race arming its racers, the Skim Race
        // pilot), so per-seat difficulty reaches them without each re-deriving the seat order. Server-side.
        [NonSerialized] readonly Dictionary<ulong, AIDifficulty> _aiPilotDifficulty = new();

        /// <summary>Record the level AI pilot <paramref name="playerNetId"/> flies (server, when it is seated).</summary>
        public void SetAIPilotDifficulty(ulong playerNetId, AIDifficulty difficulty) =>
            _aiPilotDifficulty[playerNetId] = AIDifficultyRules.Resolve(difficulty);

        /// <summary>The level <paramref name="player"/> flies: the one stamped when it was seated, else the
        /// match's (a human's hull handed to the AI, a seat nobody stamped).</summary>
        public AIDifficulty AIDifficultyFor(IPlayer player) =>
            player != null && _aiPilotDifficulty.TryGetValue(player.PlayerNetId, out var d)
                ? d : AIDifficultyRules.Resolve(RequestedAIDifficulty);

        /// <summary>Replace the ally-hull picks (cleared when <paramref name="vessels"/> is null).</summary>
        public void SetRequestedAIVessels(IReadOnlyList<VesselClassType> vessels)
        {
            RequestedAIVessels.Clear();
            if (vessels != null) RequestedAIVessels.AddRange(vessels);
        }

        /// <summary>
        /// The hull every OPPONENT AI flies this match (<see cref="SO_ArcadeGame.OpponentAIVessel"/>),
        /// or <see cref="VesselClassType.Random"/> when the card pins none. Published by
        /// <see cref="SyncFromArcadeGame"/> on the host - only the server spawns AI and settles
        /// arena hulls, so no client ever needs it. Pre-launch config like
        /// <see cref="AllowedVesselClasses"/>: deliberately NOT cleared by ResetRuntimeData().
        /// </summary>
        [NonSerialized] public VesselClassType OpponentAIVesselClass = VesselClassType.Random;

        /// <summary>
        /// Whether <paramref name="player"/> is an AI flying the card's pinned opponent hull on a
        /// domain no human flies. Such a hull sits OUTSIDE arena seating: a grid of identical
        /// opponents is the card's choice, and it must never bump a human or an ally off a hull.
        /// </summary>
        public bool IsPinnedOpponent(IPlayer player, VesselClassType hull)
        {
            if (!AIHullSeating.IsConcrete(OpponentAIVesselClass) || hull != OpponentAIVesselClass) return false;
            if (player is not Player p || !p || !p.NetIsAI.Value) return false;
            return AIHullSeating.IsOpponentSeat(OpponentAIVesselClass, p.NetDomain.Value, CollectHumanDomains());
        }

        /// <summary>Every domain at least one human in <see cref="Players"/> flies.</summary>
        public HashSet<Domains> CollectHumanDomains()
        {
            var domains = new HashSet<Domains>();
            if (Players == null) return domains;
            foreach (var ip in Players)
                if (ip is Player p && p && !p.NetIsAI.Value)
                    domains.Add(p.NetDomain.Value);
            return domains;
        }

        /// <summary>
        /// Levels of ALL FOUR elements a trailing player/team gains per unit of score deficit
        /// behind first place - this game's comeback strength, authored on SO_ArcadeGame and
        /// synced from the launch pipeline (host) / config RPC (clients). Read every tick by
        /// the required ElementalComebackSystem; the comeback layer never lifts an element
        /// above level 10. 0 = comeback disabled for this game.
        /// </summary>
        public float ComebackRatePerScoreDeficit = 1f;

        /// <summary>
        /// Number of domains configured by the host (1-3).
        /// 1 = Jade only, 2 = Jade + Ruby, 3 = Jade + Ruby + Gold.
        /// Used by AI spawning to assign AI to the correct domains and by
        /// <see cref="IsActiveDomain"/> to validate domain picks server-side.
        /// </summary>
        [FormerlySerializedAs("RequestedTeamCount")]
        public int RequestedDomainCount = 3;

        /// <summary>
        /// Whether the current game uses golf-style scoring (lower = better).
        /// Set by <see cref="SortRoundStats"/> during end-game flow.
        /// </summary>
        public bool IsGolfRules { get; private set; }

        // ── Server-synced per-domain metric sums (in-game HUD) ───────────────────
        // MultiplayerDomainGamesController computes ScoringMetrics.SumByDomain for each active domain
        // on the server and replicates it; SetDomainMetricSum runs on every peer from the
        // NetworkVariable callback. Indexed by ActiveDomains order (Jade, Ruby, Gold).
        readonly int[] _domainMetricSums = new int[3];

        /// <summary>Server-synced summed metric (crystals / jousts) for an active domain; 0 if not active.</summary>
        public int GetDomainMetricSum(Domains domain)
        {
            int i = System.Array.IndexOf(ActiveDomains, domain);
            return (i >= 0 && i < _domainMetricSums.Length) ? _domainMetricSums[i] : 0;
        }

        /// <summary>
        /// Writes one synced domain sum (called on every peer from the controller's NetworkVariable
        /// callback) and raises <see cref="OnDomainMetricSumsChanged"/> when it actually changes.
        /// </summary>
        public void SetDomainMetricSum(Domains domain, int value)
        {
            int i = System.Array.IndexOf(ActiveDomains, domain);
            if (i < 0 || i >= _domainMetricSums.Length) return;
            if (_domainMetricSums[i] == value) return;
            _domainMetricSums[i] = value;
            OnDomainMetricSumsChanged?.Invoke();
        }

        // ── Match envelope (SERVER authority; replicated by SyncGameConfigToClients_ClientRpc) ──
        // Stamped once by the host so every client emits an IDENTICAL identifier set on
        // game_started. See Docs/Analytics/DATA_ARCHITECTURE.md §6.

        /// <summary>Unique per game instance. The "same game instance" grouping key.</summary>
        [NonSerialized] public string MatchId = "";

        /// <summary>
        /// The Relay party session id: stable across consecutive matches by the same party.
        /// Sent ALONGSIDE MatchId, not instead of it - grouping on the session alone would
        /// collapse three back-to-back games into one, and grouping on the match alone would
        /// lose "the same people stayed together". The organic-rematch query needs both.
        /// </summary>
        [NonSerialized] public string PartyId = "";

        /// <summary>Whether this party was formed through a formal invite rather than presence.</summary>
        [NonSerialized] public bool InviteTriggered;

        /// <summary>
        /// Server-authoritative winner name, written by game controllers in their
        /// SyncFinalScores_ClientRpc. Read by EndGameControllers after OnWinnerCalculated fires.
        /// Reset automatically in <see cref="ResetRuntimeData"/> and <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public string WinnerName = "";

        /// <summary>
        /// Server-authoritative winning team. Set alongside <see cref="WinnerName"/> by
        /// game controllers in their final-score ClientRpc. In team/co-op modes, any
        /// player whose Domain equals this value is on the winning team.
        /// Reset automatically in <see cref="ResetRuntimeData"/> and <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public Domains WinnerDomain = Domains.Blue;

        /// <summary>
        /// Single source of truth for the final ranked results (per-player, sorted, with
        /// 1-based <see cref="ScoreResult.Rank"/>). Produced once per game end by the mode:
        /// server-side in networked modes (and assembled identically on each client from the
        /// already-synced score arrays), or locally in single-player. Every end-game surface
        /// - scoreboard banner + cards, end-game cinematic, crystal reward - reads this.
        /// <see cref="WinnerName"/>/<see cref="WinnerDomain"/> are a thin derived view over
        /// <c>Results[0]</c> (see <see cref="SetResults"/>). Empty until the mode computes
        /// results. Reset in <see cref="ResetRuntimeData"/> and <see cref="ResetRuntimeDataForReplay"/>.
        /// See Docs/ScoringSystem/REFACTOR.md R10.
        /// </summary>
        [NonSerialized] public List<ScoreResult> Results = new();

        /// <summary>
        /// The match's volume books (created / destroyed per pilot, Garrett 2026-11-18). The server writes them as
        /// prisms change hands; a mode that shows them sends the lines to its clients at the end. Cleared with the
        /// round stats.
        /// </summary>
        [NonSerialized] public readonly VolumeLedger VolumeLedger = new();

        /// <summary>
        /// Sets <see cref="Results"/> (reusing the same list instance so existing references
        /// stay valid) and derives <see cref="WinnerName"/>/<see cref="WinnerDomain"/> from
        /// the top row ONLY when the mode has not already written them. The domain modes set
        /// the authoritative winner (highest DOMAIN metric sum, via their final-score ClientRpc)
        /// BEFORE calling this - deriving over it from <c>Results[0]</c> (the best INDIVIDUAL)
        /// mis-credited team games whenever the top individual sat on a losing domain (e.g. a
        /// 2v2 Crystal Capture where a losing-team player tied the top score - the losing team
        /// saw VICTORY). Call once per game end on the server and on each client.
        /// </summary>
        public void SetResults(IEnumerable<ScoreResult> results)
        {
            Results.Clear();
            if (results != null)
                Results.AddRange(results);

            if (Results.Count > 0)
            {
                if (string.IsNullOrEmpty(WinnerName))
                    WinnerName = Results[0].Name;
                if (WinnerDomain == Domains.Blue)
                    WinnerDomain = Results[0].Domain;
            }
        }

        /// <summary>
        /// The resolved crystal collection target for the current session.
        /// Written by <see cref="NetworkCrystalCollisionTurnMonitor"/> in StartMonitor (server),
        /// synced to clients via NetworkVariable.OnValueChanged.
        /// Read by game controllers for scoring calculations.
        /// Reset automatically in <see cref="ResetRuntimeData"/> and <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public int CrystalTargetCount;

        /// <summary>
        /// The resolved joust-collision target for the current session - the per-domain
        /// joust sum that ends a Joust turn. Published by <see cref="NetworkJoustCollisionTurnMonitor"/>
        /// in StartMonitor on every peer (a scene constant, identical across clients). Read by
        /// the Joust controller to format the "N Jousts Left" loser line into
        /// <see cref="ScoreResult.ScoreText"/>. Reset in <see cref="ResetRuntimeData"/> and
        /// <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public int JoustTargetCount;

        /// <summary>
        /// The resolved goal target for the current Astro League session - the per-domain
        /// goal sum that triggers the mercy-rule finish. Published by
        /// <see cref="AstroLeagueController"/> in OnNetworkSpawn on the server and synced to
        /// clients via its match-config ClientRpc (a settings constant, identical across
        /// clients). Read by <see cref="AstroLeagueScoringRuleSO"/> for the end condition and
        /// the "remaining" readout. Reset in <see cref="ResetRuntimeData"/> and
        /// <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public int GoalTargetCount;

        /// <summary>
        /// The resolved hostile-prism destruction target for the current Rampage session -
        /// the per-domain <see cref="IRoundStats.HostilePrismsDestroyed"/> sum that ends the
        /// turn. Published by <see cref="RampagePrismTurnMonitor"/> in StartMonitor (server),
        /// synced to clients via NetworkVariable.OnValueChanged. Read by
        /// <see cref="CosmicShore.Gameplay.RampageScoringRuleSO"/> for the end condition and
        /// the "remaining" readout. Reset in <see cref="ResetRuntimeData"/> and
        /// <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public int PrismTargetCount;

        /// <summary>
        /// The resolved fauna-kill target for the current Wildlife Liberation session - the
        /// per-domain <see cref="IRoundStats.LifeformsKilled"/> SUM that ends the turn.
        /// Published by <c>WildlifeKillTurnMonitor</c> in StartMonitor (server), synced to
        /// clients via NetworkVariable.OnValueChanged. Read by
        /// <see cref="CosmicShore.Gameplay.WildlifeLiberationScoringRuleSO"/> for the end
        /// condition and the "remaining" readout. Reset in <see cref="ResetRuntimeData"/> and
        /// <see cref="ResetRuntimeDataForReplay"/>.
        /// </summary>
        [NonSerialized] public int LifeformTargetCount;

        /// <summary>
        /// The resolved gunnery point target for the current Dog Fight session - the per-domain
        /// <see cref="IRoundStats.CombatPoints"/> sum that ends the turn. Published by
        /// <c>DogFightPointTurnMonitor</c> in StartMonitor (server), synced to clients via
        /// NetworkVariable.OnValueChanged. Read by
        /// <see cref="CosmicShore.Gameplay.DogFightScoringRuleSO"/> for the end condition and
        /// the "remaining" readout. Reset in <see cref="ResetRuntimeData"/> and
        /// <see cref="ResetRuntimeDataForReplay"/>.
        ///
        /// Unlike <see cref="LifeformTargetCount"/> this is a DOMAIN sum: Dog Fight is a team
        /// race, so a wingman's rockets shorten your match.
        /// </summary>
        [NonSerialized] public int CombatPointTargetCount;

        /// <summary>
        /// How many gates the Switchback course has - the number a pilot must thread to finish
        /// it. Published by <c>RaceGateTurnMonitor</c> in StartMonitor (server), synced to
        /// clients via NetworkVariable.OnValueChanged, and read by
        /// <see cref="CosmicShore.Gameplay.GateRaceScoringRuleSO"/> for the end condition and
        /// the "remaining" readout.
        ///
        /// Unlike every other target here it is compared against ONE PILOT's count rather than a
        /// domain sum: all pilots fly the same course, so a domain finishes when its lead runner
        /// does (GateRaceScoringRuleSO.DomainValue folds by max).
        /// </summary>
        [NonSerialized] public int SwitchTargetCount;

        /// <summary>
        /// The active scoring strategy for the current mode, published by the mode's controller
        /// in OnNetworkSpawn (drag the matching <see cref="CosmicShore.Gameplay.ScoringRuleSO"/>
        /// asset onto the controller). Read by the network turn monitors for the end condition
        /// and the "remaining" readout (and, in later commits, the scoreboard + end-game
        /// cinematic), and by ElementalComebackSystem, whose deficit IS this rule's DomainValue.
        /// Transient - re-published on every (re)spawn, so it is intentionally NOT cleared by the
        /// reset methods; MultiplayerMiniGameControllerBase.OnNetworkSpawn nulls it just before
        /// the subclass publishes, so a rule-less mode can never inherit the previous mode's.
        /// </summary>
        [NonSerialized] public ScoringRuleSO ScoringRule;

        /// <summary>
        /// Syncs essential game identity fields from an <see cref="SO_ArcadeGame"/> asset.
        /// Must be called before <see cref="InvokeGameLaunch"/> so that SceneLoader
        /// and ServerPlayerVesselInitializerWithAI see correct values.
        /// </summary>
        public void SyncFromArcadeGame(SO_ArcadeGame game)
        {
            if (game == null)
            {
                CSDebug.LogError("[GameDataSO] SyncFromArcadeGame - game is null.");
                return;
            }

            SceneName = game.SceneName;
            GameMode = game.Mode;
            IsMultiplayerMode = game.IsMultiplayer;
            ComebackRatePerScoreDeficit = game.ComebackRatePerScoreDeficit;

            // Publish the mode's legal hulls BEFORE clamping, so the clamp and every later
            // server-side check read the same list. Deliberately NOT cleared by
            // ResetRuntimeData(): like RequestedAIBackfillCount this is pre-launch config that
            // must survive SceneLoader.LoadSceneAsync() into the game scene, where the vessel
            // spawner reads it.
            AllowedVesselClasses.Clear();
            if (game.Vessels != null)
                for (int i = 0; i < game.Vessels.Count; i++)
                    if (game.Vessels[i] != null)
                        AllowedVesselClasses.Add(game.Vessels[i].Class);
            AIDrawClasses.Clear();
            if (game.AIVessels != null)
                foreach (var hull in game.AIVessels)
                    if (hull) AIDrawClasses.Add(hull.Class);

            // The mode's HARD team-shape limit, published for the same reason as the hull list:
            // it was authored on SO_ArcadeGame and read only by the launch modal, so nothing
            // server-side could tell "the host chose two domains" (a preference) from "this mode
            // has exactly two goals" (a rule). Astro League and Brood Rush pin it to 2.
            MaxDomainsForGame = Mathf.Clamp(game.MaxDomainsAllowed, 1, ActiveDomains.Length);

            // Arena seating (unique hulls + mid-match pilot swap), published for the same reason:
            // the rule is authored on the card and ENFORCED by the server-side spawner and the
            // pilot-swap RPC, neither of which can see the card. Shipped to clients by the config
            // sync RPC so a guest's swap gesture knows whether it means anything here.
            IsArenaMatch = game.ArenaRules;

            // The card's pinned opponent hull (Regatta: the Squirrel), host-side only.
            OpponentAIVesselClass = game.OpponentAIVessel ? game.OpponentAIVessel.Class : VesselClassType.Random;

            // The card's per-hull starting element levels, published for the same reason as the
            // hull list and shipped to every client by the config sync RPC: element levels are
            // simulated on the machine that OWNS a vessel and never replicate, so the guest's own
            // vessel has to be seeded from the same table the host seeds its replica from.
            // A card that authors no table gets the standard element ladder's (ElementLadder): I1 at rest, I2-I4
            // at level 5 in the game's element. Resolved HERE, on the launching machine, so it rides the same
            // config-sync arrays and a guest can never derive a different answer.
            PublishStartingElements(ResolveStartingElements(game));

            ClampSelectedVesselToGame(game);
        }

        /// <summary>
        /// The CURRENT card's per-hull starting element levels
        /// (<see cref="SO_ArcadeGame.StartingElements"/>), published by
        /// <see cref="SyncFromArcadeGame"/> on the host and by the config sync RPC on a client.
        /// Empty means every hull starts at rest (the menu, an arena card with no table, a card at I1). A card that
        /// authors no table publishes the standard element ladder's (<see cref="ElementLadder"/>).
        /// Pre-launch config like <see cref="AllowedVesselClasses"/>: deliberately NOT cleared by
        /// ResetRuntimeData(), because it has to survive the scene load into the game scene where
        /// the vessels that read it spawn.
        /// </summary>
        public readonly List<VesselStartingElements> StartingElements = new();

        readonly List<VesselStartingElements> _ladderScratch = new();

        /// <summary>
        /// The table this card launches with: its own when it authors any row (it then owns every hull and rung),
        /// none for an arena card (Regatta and Broadside solve their handicaps from balance models, and arena cards
        /// play at one intensity), and otherwise the standard element ladder's default
        /// (<see cref="ElementLadder.AppendDefaultStartingElements"/>) over the card's hulls.
        /// </summary>
        IList<VesselStartingElements> ResolveStartingElements(SO_ArcadeGame game)
        {
            if (game.StartingElements is { Count: > 0 } || game.ArenaRules) return game.StartingElements;
            _ladderScratch.Clear();
            if (ModePreviewLibrarySO.TryGenres(game.Mode, out var primary, out var secondary))
                ElementLadder.AppendDefaultStartingElements(AllowedVesselClasses, primary, secondary, _ladderScratch);
            return _ladderScratch;
        }

        /// <summary>Replace the published starting-element table. Single writers: the card sync
        /// on the host, the config RPC on a client, the menu's reset.</summary>
        public void PublishStartingElements(IList<VesselStartingElements> table)
        {
            StartingElements.Clear();
            if (table == null) return;
            for (int i = 0; i < table.Count; i++)
                StartingElements.Add(table[i]);
        }

        /// <summary>
        /// The element levels a hull of <paramref name="vesselClass"/> starts THIS match at, at
        /// the selected intensity. False when the card authors no row for it - the caller then
        /// leaves the vessel at rest rather than writing zeros over a seed some other path made.
        /// </summary>
        public bool TryGetStartingElements(VesselClassType vesselClass, out ResourceCollection levels)
        {
            int intensity = SelectedIntensity != null ? SelectedIntensity.Value : 1;
            return VesselStartingElements.TryResolve(StartingElements, vesselClass, intensity, out levels);
        }

        /// <summary>
        /// The most domains the CURRENT mode allows (<see cref="SO_ArcadeGame.MaxDomainsAllowed"/>),
        /// published by <see cref="SyncFromArcadeGame"/>. Distinct from
        /// <see cref="RequestedDomainCount"/>, which is the host's PREFERENCE within it: a pilot's
        /// domain pick may widen the count up to this, never past it.
        ///
        /// Defaults to the full playable set, which is also the state in Menu_Main before any game
        /// has been launched. Like <see cref="AllowedVesselClasses"/> it is pre-launch config and is
        /// deliberately NOT cleared by ResetRuntimeData() - it has to survive the scene load into
        /// the game scene, where the spawner reads it.
        /// </summary>
        [NonSerialized] public int MaxDomainsForGame = 3;

        /// <summary>
        /// True when the CURRENT card plays by <see cref="SO_ArcadeGame.ArenaRules"/>: every hull
        /// is flown by exactly one pilot, and a human may swap into an AI teammate's hull mid-match
        /// (<c>PilotSwap</c>). Published by <see cref="SyncFromArcadeGame"/> on the host and by the
        /// config sync RPC on a client. Pre-launch config like <see cref="AllowedVesselClasses"/>:
        /// deliberately NOT cleared by ResetRuntimeData(), because the spawner that enforces it
        /// runs in the game scene.
        /// </summary>
        [NonSerialized] public bool IsArenaMatch;

        /// <summary>
        /// The first hull this game permits that is NOT in <paramref name="inUse"/>, preferring
        /// <paramref name="preferred"/> when it is itself free - the one answer to "which hull
        /// may this pilot have" under <see cref="IsArenaMatch"/>. Order is the card's own list
        /// order, so identical inputs give identical answers on every machine. False when every
        /// permitted hull is taken (more seats than hulls, which the launch modal's
        /// <see cref="SO_ArcadeGame.MaxSeats"/> exists to prevent).
        /// </summary>
        public bool TryPickFreeHull(VesselClassType preferred, ICollection<VesselClassType> inUse,
                                    out VesselClassType hull) =>
            TryPickFreeHull(AllowedVesselClasses, preferred, inUse, out hull);

        /// <summary>Pure core of <see cref="TryPickFreeHull(VesselClassType, ICollection{VesselClassType}, out VesselClassType)"/>,
        /// separated so it can be tested without a GameDataSO.</summary>
        public static bool TryPickFreeHull(IList<VesselClassType> allowed, VesselClassType preferred,
                                           ICollection<VesselClassType> inUse, out VesselClassType hull)
        {
            hull = preferred;
            bool IsFree(VesselClassType t) => inUse == null || !inUse.Contains(t);

            bool preferredLegal = preferred != VesselClassType.Any && preferred != VesselClassType.Random &&
                                  (allowed == null || allowed.Count == 0 || allowed.Contains(preferred));
            if (preferredLegal && IsFree(preferred)) return true;

            if (allowed == null) return false;
            for (int i = 0; i < allowed.Count; i++)
            {
                if (!IsFree(allowed[i])) continue;
                hull = allowed[i];
                return true;
            }
            return false;
        }

        /// <summary>
        /// The vessel classes the CURRENT game permits (<see cref="SO_ArcadeGame.Vessels"/>),
        /// published by <see cref="SyncFromArcadeGame"/>. Empty means "no restriction" - which is
        /// also the state in Menu_Main before any game has been launched.
        /// </summary>
        public readonly List<VesselClassType> AllowedVesselClasses = new();

        /// <summary>The hulls an AI seat nobody picked for draws from (<see cref="SO_ArcadeGame.AIVessels"/>); empty: any of
        /// <see cref="AllowedVesselClasses"/>. Published with it, for the same reason.</summary>
        public readonly List<VesselClassType> AIDrawClasses = new();

        /// <summary>
        /// Returns <paramref name="requested"/> when this game permits it, otherwise the game's
        /// first authored vessel (for a single-vessel mode, THE mode's vessel). An empty
        /// <see cref="AllowedVesselClasses"/> means no restriction and returns the input
        /// unchanged, so this is safe to call from a shared spawn path.
        ///
        /// Exists because <see cref="selectedVesselClass"/> is NOT the whole story in
        /// multiplayer: <c>Player.NetDefaultVesselType</c> is an OWNER-write NetworkVariable that
        /// each client sets from its OWN local config (and from the menu's vessel-changer toy), so
        /// a client walks into a restricted mode still wearing the hull it last flew. Clamping
        /// only the launcher's selectedVesselClass fixed the host and left every client wrong -
        /// which is why the SERVER re-clamps at spawn.
        /// </summary>
        public VesselClassType ClampVesselToGame(VesselClassType requested)
        {
            if (AllowedVesselClasses.Count == 0) return requested;
            for (int i = 0; i < AllowedVesselClasses.Count; i++)
                if (AllowedVesselClasses[i] == requested)
                    return requested;
            return AllowedVesselClasses[0];
        }

        /// <summary>
        /// Forces <see cref="selectedVesselClass"/> into the set this game actually allows
        /// (<see cref="SO_ArcadeGame.Vessels"/>). `Vessels` was previously only the UI's list of
        /// CHOICES: nothing validated the selection at launch, so a vessel picked in an earlier
        /// game persisted into a mode that does not permit it - a Dolphin flew Cleave, which is
        /// Rhino-only, while its AI opponents correctly spawned Rhinos (their class comes from
        /// the scene's own aiInitializeDatas).
        ///
        /// Enforced HERE, at the one call every launch path funnels through, rather than in the
        /// configure modal: the modal's ship picker is only one entry point (rematch, the
        /// Maelstrom chain, and a launch whose vessel screen was never opened all bypass it),
        /// and a per-mode fork would have to be repeated for every restricted-vessel game.
        /// A single-vessel game therefore cannot be entered in the wrong hull by any route.
        /// </summary>
        void ClampSelectedVesselToGame(SO_ArcadeGame game)
        {
            if (selectedVesselClass == null || AllowedVesselClasses.Count == 0) return;

            var current = selectedVesselClass.Value;
            var clamped = ClampVesselToGame(current);
            if (clamped == current) return;

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch, $"[GameDataSO] {game.Mode} does not allow {current}; " +
                      $"clamping selected vessel to {clamped}.");
            selectedVesselClass.Value = clamped;
            if (VesselClassSelectedIndex != null)
                VesselClassSelectedIndex.Value = (int)clamped;
        }

        /// <summary>
        /// Single source of truth for player count configuration at game launch.
        /// Computes and stores both SelectedPlayerCount and RequestedAIBackfillCount atomically.
        /// Minimum player counts are enforced upstream by SO_ArcadeGame.MinPlayersAllowed via the UI.
        /// </summary>
        /// <param name="totalDesired">Total players the user selected (human + AI)</param>
        /// <param name="humanCount">Number of human players in the party</param>
        public void ConfigurePlayerCounts(int totalDesired, int humanCount)
        {
            int aiBackfill = Mathf.Max(0, totalDesired - humanCount);

            SelectedPlayerCount.Value = totalDesired;
            RequestedAIBackfillCount = aiBackfill;

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch, $"[GameDataSO] ConfigurePlayerCounts - total={totalDesired}, humans={humanCount}, AI={aiBackfill}");
        }


        public List<IPlayer> Players = new();
        public List<IVessel> Vessels = new();
        public List<IRoundStats> RoundStatsList = new();
        public List<DomainStats> DomainStatsList = new();
        public HashSet<Transform> SlowedShipTransforms = new();
        public float TurnStartTime;
        public bool IsTurnRunning { get; private set; }
        public Pose[] SpawnPoses { get; private set; }
        List<Pose> _playerSpawnPoseList = new ();
        IPlayer _localPlayer;
        IRoundStats _localRoundStats;

        /// <summary>
        /// The local pilot's Player, or null once it has been DESTROYED.
        ///
        /// <para>Self-healing on purpose. <see cref="IPlayer"/> is an interface, so `?.` and
        /// `!= null` at a reader never reach <c>UnityEngine.Object</c>'s overloaded null test
        /// and a destroyed Player reads as alive — then throws <c>MissingReferenceException</c>
        /// on the first member access. This asset is also a ScriptableObject, so in the Editor
        /// the field survives play-mode exit and the NEXT session starts holding the LAST
        /// session's corpse.</para>
        ///
        /// <para>Roughly sixty runtime sites read this handle, most of them with `?.` and many
        /// of them per frame (every turn monitor's display path, every objective provider
        /// through <c>ObjectiveIndicator.LateUpdate</c>, <c>MiniGameHUD.Update</c>, the toys).
        /// Each was individually reasonable and all of them were wrong the same way, turning
        /// one destroyed Player into an unbounded per-frame exception storm that ate the frame
        /// rate. Fixing the HANDLE fixes every reader at once and covers the next one for free;
        /// <c>PruneDestroyedRosterEntries</c> already did exactly this for the LISTS and simply
        /// never covered these two singletons.</para>
        /// </summary>
        public IPlayer LocalPlayer
        {
            get => UnityLiveness.Alive(_localPlayer) ? _localPlayer : (_localPlayer = null);
            private set => _localPlayer = value;
        }

        /// <summary>The local pilot's RoundStats, or null once destroyed — the sibling of
        /// <see cref="LocalPlayer"/> and null for exactly the same reasons (a destroyed
        /// <c>RoundStats</c> is a MonoBehaviour behind an interface).</summary>
        public IRoundStats LocalRoundStats
        {
            get => UnityLiveness.Alive(_localRoundStats) ? _localRoundStats : (_localRoundStats = null);
            private set => _localRoundStats = value;
        }
        public ISession ActiveSession { get; set; }

        // ── One Play is one session (B33, Docs/PartySystem/BUGS.md) ─────────────────────
        // The project enters Play WITHOUT a domain reload (EditorSettings: Enter Play Mode Options),
        // and this asset outlives Play in the Editor, so ActiveSession and IsOfflineSession carried
        // the previous Play's values into the next one. A second Play then started "in" a party
        // session whose lobby was already gone: PartySessionService.CreateAsync returned early on the
        // non-null reference, the party went InParty with nothing hosted, and the boot's Relay wait
        // retried for ~30 s until a refresh noticed the dead session (Caleb's log, 2026-10-16). Both
        // are reset when Play starts - the point a player build's process starts - as the other
        // runtime-only state in this project is (SpectatorSession.ResetStatics and friends).

        static readonly List<GameDataSO> s_loaded = new();

        void OnEnable()
        {
            if (!s_loaded.Contains(this)) s_loaded.Add(this);
        }

        void OnDisable() => s_loaded.Remove(this);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ClearSessionStateFromLastPlay()
        {
            foreach (var data in s_loaded.ToArray())
                data.ClearPlaySessionState();
        }

        /// <summary>
        /// Forgets the session state a previous Play left behind and leaves that session in the
        /// background, so its lobby stops advertising a party nobody can join. Returns the session it
        /// dropped (null when there was none). In a player build there never is one at startup.
        /// </summary>
        internal ISession ClearPlaySessionState()
        {
            var carried = ActiveSession;
            ActiveSession = null;
            IsOfflineSession = false;
            if (carried != null) LeaveCarriedSessionAsync(carried);
            return carried;
        }

        static async void LeaveCarriedSessionAsync(ISession carried)
        {
            try
            {
                if (carried.IsHost) await carried.AsHost().DeleteAsync();
                else await carried.LeaveAsync();
            }
            catch (Exception e)
            {
                // Usually already gone server-side; either way nothing here can use it any more.
                CSDebug.LogVerbose(CSLogChannel.Party, $"[GameDataSO] Leaving the session carried from the last Play failed: {e.Message}");
            }
        }
        public int TurnsTakenThisRound { get; set; }
        public int RoundsPlayed { get; set; }

        /// <summary>
        /// Set by MultiplayerMiniGameControllerBase before a scene-reload replay.
        /// Used to control fade-in timing after the reload completes.
        /// </summary>
        [NonSerialized] public bool IsReplayReload;
        
        // -----------------------------------------------------------------------------------------
        // Initialization / Lifecycle

        
        public void InitializeGame()
        {
            InvokeInitializeGame();
        }

        public void DestroyPlayerAndVessel()
        {
            if (Players == null || Players.Count == 0)
                return;

            for (int i = Players.Count - 1; i >= 0; i--)
            {
                Players[i].Vessel?.DestroyVessel();
                Players[i].DestroyPlayer();
            }

            Players.Clear();
        }

        public void StartTurn()
        {
            IsTurnRunning = true;
            TurnStartTime = Time.time;

            // Control has just been handed to the player (countdown ended, players activated).
            // This is the start point for flight_time_seconds.
            FlightClock.OnTurnStarted();

            InvokeTurnStarted();
        }

        /// <summary>
        /// Joins a turn that is already running: a pilot who rejoined the match (<c>MatchRejoin</c>,
        /// Docs/MENU_REDESIGN_B.md section 103) loaded the scene after the countdown's <see cref="StartTurn"/> had
        /// gone out to everybody else. The turn clock is set back by the time the turn has run, so race timers read
        /// the same here as on the other peers. Nothing is zeroed - the scores carried on through the drop - and
        /// the flight clock starts now, because this pilot has flown only since they came back.
        /// No-op when a turn is already running here.
        /// </summary>
        public void JoinRunningTurn(float elapsedSeconds)
        {
            if (IsTurnRunning) return;
            IsTurnRunning = true;
            TurnStartTime = Time.time - Mathf.Max(0f, elapsedSeconds);
            FlightClock.OnTurnStarted();
            InvokeTurnStarted();
        }

        public void InvokeGameLaunch()
        {
            // Load Time Insights: a game launch is the recording trigger; every peer raises this
            // (clients for the splash), so hosts and MPPM virtual players all self-record. The
            // calls are no-ops unless Record Insight Mode is armed (see LoadInsights).
            PerformanceBenchmark.LoadInsights.BeginLoad($"Game launch — {GameMode} → {SceneName}");
            PerformanceBenchmark.LoadInsights.SetGameContext(
                SceneName,
                GameMode.ToString(),
                SelectedIntensity != null ? SelectedIntensity.Value : 0,
                SelectedPlayerCount != null ? SelectedPlayerCount.Value : 0,
                SelectedPlayerCount != null ? Mathf.Max(0, SelectedPlayerCount.Value - RequestedAIBackfillCount) : 0,
                RequestedAIBackfillCount,
                IsMultiplayerMode);
            OnLaunchGame?.Raise();
        }
        public void InvokeSceneTransition(bool param) => OnSceneTransition?.Raise(param);
        public void InvokeSessionStarted()
        {
            PerformanceBenchmark.LoadInsights.Mark("Session started (app state → InGame)");
            OnSessionStarted?.Raise();
        }
        public void InvokeInitializeGame() => OnInitializeGame?.Raise();
        public void InvokeClientReady()
        {
            // Load Time Insights milestone: client ready = splash clearing into the connecting
            // panel. The recording itself completes later, when the arena finishes laying and
            // the connecting screen ends (MiniGameHUD.HandleClientReady) - the panel hold IS
            // load time; the cinematic/Ready/countdown after it are not.
            PerformanceBenchmark.LoadInsights.MarkVisualReady();
            OnClientReady?.Raise();
        }
        public void InvokeMiniGameRoundStarted() => OnMiniGameRoundStarted?.Raise();
        public void InvokeTurnStarted()
        {
            // Fallback endpoint only: no-op when the recording already completed at
            // arena-complete (MiniGameHUD.HandleClientReady, the normal path). Catches flows
            // without a MiniGameHUD where that endpoint never fires.
            PerformanceBenchmark.LoadInsights.CompleteLoad("Playable - turn started (fallback endpoint; arena-complete never fired)");
            OnMiniGameTurnStarted?.Raise();
        }

        public void InvokeGameTurnConditionsMet()
        {
            IsTurnRunning = false;
            FlightClock.OnTurnEnded();
            OnMiniGameTurnEnd?.Raise();
        }
        
        public void InvokeMiniGameRoundEnd() => OnMiniGameRoundEnd?.Raise();
        /// <summary>
        /// Ends the game. The flight clock is settled BEFORE the SOAP raise so every
        /// subscriber - analytics, stats reporters, the profile - reads the same final
        /// FlightClock.LastGameSeconds regardless of subscription order.
        /// </summary>
        public void InvokeMiniGameEnd()
        {
            FlightClock.EndGame();
            OnMiniGameEnd?.Raise();
        }
        public void InvokeWinnerCalculated() => OnWinnerCalculated?.Raise();
        public void InvokeOnSessionEnded() => OnSessionEnded?.Raise();
        public void InvokeShowGameEndScreen() => OnShowGameEndScreen?.Raise();

        public void InvokePlayerNetworkSpawned(ulong ownerClientId) => OnPlayerNetworkSpawnedUlong.Raise(ownerClientId);
        public void InvokeVesselNetworkSpawned() => OnVesselNetworkSpawned.Raise();
        public void InvokePlayerPairInitialized(ulong playerNetObjId) => OnPlayerPairInitialized?.Raise(playerNetObjId);

        public void ResetForReplay()
        {
            ResetStatsDataForReplay();
            ResetPlayers();
            ResetRuntimeDataForReplay();
            OnResetForReplay?.Raise();
        }

        public void ResetRuntimeData()
        {
            IsTurnRunning = false;
            GameConfigSynced = false;
            CourseVariant = -1;
            World = null;

            // Scene teardown / mid-game exit: abandon the flight clock without publishing a
            // time, so an abandoned game cannot leak its seconds into the next one.
            FlightClock.AbortGame();
            Players.Clear();
            Vessels.Clear();
            SlowedShipTransforms.Clear();
            RoundStatsList.Clear();
            DomainStatsList.Clear();
            TurnStartTime = 0f;
            RoundsPlayed = 0;
            TurnsTakenThisRound = 0;
            _playerSpawnPoseList.Clear();
            LocalPlayer = null;
            LocalRoundStats = null;
            WinnerName = "";
            WinnerDomain = Domains.Blue;
            Results.Clear();
            CrystalTargetCount = 0;
            JoustTargetCount = 0;
            GoalTargetCount = 0;
            PrismTargetCount = 0;
            LifeformTargetCount = 0;
            CombatPointTargetCount = 0;
            SwitchTargetCount = 0;
            System.Array.Clear(_domainMetricSums, 0, _domainMetricSums.Length);
            // Note: RequestedAIBackfillCount, RequestedDomainCount and RequestedAIDifficulty
            // are intentionally NOT reset here. They are pre-launch config values set by
            // ArcadeGameConfigureModal and must survive the ResetRuntimeData() call
            // in SceneLoader.LoadSceneAsync() so the game scene can read them.
            // They are reset in ResetAllData() instead.
        }

        /// <summary>
        /// Narrower reset used by the party-join transition (NetworkTransitionService.
        /// ClearStaleReferences) after the client's local NetworkManager shuts down.
        /// The shutdown despawned the client's own Player/Vessel NetworkObjects, but
        /// the lists keep managed references to the destroyed components - including
        /// the menu session's RoundStats entries (the menu populates RoundStatsList
        /// via AddPlayer exactly like a game does). A destroyed RoundStats keeps its
        /// managed Name, so it wins AddPlayer's name-keyed dedup and SHADOWS the live
        /// component for every name-keyed consumer on this client (ready-feed color,
        /// final-score sync, per-domain sums) - frozen at the pre-party state (Jade).
        /// Clear the roster lists; the party session's pair-init re-adds live entries.
        /// Round/turn counters are NOT touched (no game round was entered).
        /// </summary>
        public void ResetRuntimeDataForPartyJoin()
        {
            Players.Clear();
            Vessels.Clear();
            RoundStatsList.Clear();
            DomainStatsList.Clear();
            LocalPlayer = null;
            LocalRoundStats = null;
        }

        void ResetRuntimeDataForReplay()
        {
            IsTurnRunning = false;
            GameConfigSynced = false;
            CourseVariant = -1;
            FlightClock.AbortGame();
            TurnStartTime = 0f;
            RoundsPlayed = 0;
            TurnsTakenThisRound = 0;
            _playerSpawnPoseList.Clear();
            WinnerName = "";
            WinnerDomain = Domains.Blue;
            Results.Clear();
            CrystalTargetCount = 0;
            JoustTargetCount = 0;
            GoalTargetCount = 0;
            PrismTargetCount = 0;
            LifeformTargetCount = 0;
            CombatPointTargetCount = 0;
            SwitchTargetCount = 0;
            System.Array.Clear(_domainMetricSums, 0, _domainMetricSums.Length);
        }

        public void ResetStatsDataForReplay()
        {
            if (RoundStatsList == null || RoundStatsList.Count == 0)
            {
                CSDebug.LogError("Cannot Replay game mode, no round stats data found!");
                return;
            }

            CleanupAllRoundStats();
        }

        /// <summary>
        /// Zero every player's stats at the moment a GAME starts (the first turn's countdown
        /// ending), so nothing accrued during setup can be part of the score.
        ///
        /// This is needed because scoring is live from the moment the scene's StatsManager
        /// network-spawns - there is no turn gate on <c>StatsManager</c> - while the window
        /// between that and the first turn is long: the arena builds (Cleave lays 10-20k prisms),
        /// vessels spawn, and the countdown runs. Anything destroyed in that window used to land
        /// in a player's score, so a match could visibly start with someone above zero.
        ///
        /// Deliberately called on EVERY peer, not just the server. The server's writes replicate,
        /// but a NetworkVariable only raises OnValueChanged when the value actually CHANGES - so a
        /// client whose local mirror had drifted (its StatsManager records until OnNetworkSpawn
        /// flips _allowRecord off) would keep a stale non-zero readout that the server's zero
        /// could never correct. Clearing locally on each peer closes that.
        ///
        /// Unlike <see cref="ResetStatsDataForReplay"/> an empty roster is NOT an error here:
        /// a solo-with-no-AI scene legitimately reaches its first countdown with nothing to zero.
        /// </summary>
        public void ResetStatsForGameStart() => CleanupAllRoundStats();

        void CleanupAllRoundStats()
        {
            VolumeLedger.Clear();
            PetalLedger.Reset();
            if (RoundStatsList == null) return;

            for (int i = 0, count = RoundStatsList.Count; i < count; i++)
            {
                RoundStatsList[i]?.Cleanup();
                // The scoreboard's per-pilot telemetry (Docs/ScoringSystem/BUGS.md B21) starts the game empty too.
                if (RoundStatsList[i] is RoundStats rs && rs) rs.ClearVesselStats();
            }
        }
        
        public void ResetAllData()
        {
            GameMode = GameModes.Random;
            IsMultiplayerMode = false;
            // ActiveSession is intentionally NOT reset here. Under the "Always
            // InParty" model the field is the single source of truth for the
            // live UGS Relay session reference (shared with HCS via
            // PartySessionService); nulling it would orphan the live Relay.
            // The locked invariant: ActiveSession is only nulled by intentional
            // leave paths (PartySessionService.LeaveAsync / OnTransportFailure
            // after Delete/Leave). See Docs/PartySystem/ARCHITECTURE.md (Locked design).
            selectedVesselClass.Value = VesselClassType.Manta;
            VesselClassSelectedIndex.Value = 1;
            SelectedPlayerCount.Value = 1;
            SelectedIntensity.Value = 1;
            SwitchbackFixedSeed = false;
            WorldPick = null;
            RequestedAIBackfillCount = 0;
            RequestedAIDomains.Clear();
            LaunchDomains.Clear();
            RequestedAIDifficulty = AIDifficultyRules.Default;
            RequestedAIVessels.Clear();
            RequestedAIDifficulties.Clear();
            _aiPilotDifficulty.Clear();
            RequestedDomainCount = 3;
            IsMaelstromMode = false;

            IsReplayReload = false;

            ResetRuntimeData();
            DestroyPlayerAndVessel();
        }

        /// <summary>
        /// Make <paramref name="p"/> this machine's player WITHOUT re-adding it: a pilot who rejoined a match takes back a
        /// Player that is already in <see cref="Players"/> (it was being flown by the AI), so <see cref="AddPlayer"/>'s
        /// reset and re-pose would undo the match it is rejoining (section 103).
        /// </summary>
        public void ClaimLocalPlayer(IPlayer p)
        {
            if (p == null) return;
            LocalPlayer = p;
            LocalRoundStats = p.RoundStats;
        }

        public void AddPlayer(IPlayer p)
        {
            if (p == null)
                return;

            PruneDestroyedRosterEntries();

            // Avoid duplicates by Name
            if (Players.All(player => player.Name != p.Name))
                Players.Add(p);

            // A same-name RoundStats that is NOT this player's live component is a
            // stale shadow from a previous session (e.g. the pre-party solo Player,
            // despawned by the invite-accept NetworkManager shutdown). Name-keyed
            // consumers - ready-feed color, final-score sync, per-domain sums - must
            // resolve the LIVE component, so the shadow is replaced. Unity defers
            // Destroy to end of frame, so this also covers shadows the destroyed-
            // object prune above cannot see yet.
            for (int i = RoundStatsList.Count - 1; i >= 0; i--)
            {
                var rs = RoundStatsList[i];
                if (rs != null && rs.Name == p.Name && !ReferenceEquals(rs, p.RoundStats))
                {
                    CSDebug.LogWarning($"[GameDataSO] Replacing stale RoundStats entry for '{p.Name}' with the live component.");
                    RoundStatsList.RemoveAt(i);
                }
            }

            if (RoundStatsList.All(rs => rs.Name != p.Name))
                RoundStatsList.Add(p.RoundStats);

            if (p.IsLocalUser)
            {
                LocalPlayer = p;
                LocalRoundStats = p.RoundStats;
            }

            p.ResetForPlay();

            if (!NetworkManager.Singleton || NetworkManager.Singleton.IsServer)
                p.SetPoseOfVessel(GetRandomSpawnPose());

            OnPlayerAdded?.Invoke(p.Name, p.RoundStats?.Domain ?? Domains.Blue);
        }
        
        public void SortRoundStats(bool golfRules)
        {
            IsGolfRules = golfRules;
            if (golfRules)
                RoundStatsList.Sort((score1, score2) => score1.Score.CompareTo(score2.Score));
            else
                RoundStatsList.Sort((score1, score2) => score2.Score.CompareTo(score1.Score));
        }

        public void SortDomainStats(bool golfRules)
        {
            if (golfRules)
                DomainStatsList.Sort((score1, score2) => score1.Score.CompareTo(score2.Score));
            else
                DomainStatsList.Sort((score1, score2) => score2.Score.CompareTo(score1.Score));
        }

        public void CalculateDomainStats(bool golfRules)
        {
            if (DomainStatsList == null)
                DomainStatsList = new List<DomainStats>();
            else
                DomainStatsList.Clear();

            if (RoundStatsList == null || RoundStatsList.Count == 0)
                return;

            // Sum per-domain
            var totals = new Dictionary<Domains, float>();

            foreach (var roundStat in RoundStatsList)
            {
                if (totals.TryGetValue(roundStat.Domain, out var current))
                    totals[roundStat.Domain] = current + roundStat.Score;
                else
                    totals.Add(roundStat.Domain, roundStat.Score);
            }

            // Convert to DomainStatsList
            foreach (var kvp in totals)
            {
                var score = kvp.Value;
                
                DomainStatsList.Add(new DomainStats
                {
                    Domain = kvp.Key,
                    Score = score,
                });
            }

            SortDomainStats(golfRules);
        }

        public bool IsLocalDomain(Domains domain) =>
            LocalPlayer != null && domain == LocalPlayer.Domain;

        /// <summary>
        /// True when the local player's domain tops <see cref="DomainStatsList"/>, which
        /// <see cref="CalculateDomainStats"/> leaves sorted best-first - the same entry the
        /// scoreboard banner names. <paramref name="stats"/> is the local domain's entry.
        ///
        /// It used to compare the local domain against its OWN entry, which is true whenever the
        /// local domain fielded anyone: both Duel pilots got VICTORY and the WinMatch quest.
        /// </summary>
        public bool IsLocalDomainWinner(out DomainStats stats)
        {
            stats = default;
            if (LocalPlayer == null || DomainStatsList == null || DomainStatsList.Count == 0)
                return false;

            foreach (var stat in DomainStatsList)
            {
                if (stat.Domain != LocalPlayer.Domain) continue;
                stats = stat;
                break;
            }
            return DomainStatsList[0].Domain == LocalPlayer.Domain;
        }

        // ----- Domain aggregation helpers (per-domain sums for team-based scoring) -----

        public int SumCrystalsCollectedByDomain(Domains domain)
        {
            int sum = 0;
            for (int i = 0, count = RoundStatsList.Count; i < count; i++)
            {
                var s = RoundStatsList[i];
                if (s != null && s.Domain == domain) sum += s.CrystalsCollected;
            }
            return sum;
        }
        
        public void SetPlayersActive()
        {
            foreach (var player in Players)
                player.StartPlayer();
        }

        public void SetNonOwnerPlayersActiveInNewClient()
        {
            foreach (var player in Players.Where(player => !player.IsMultiplayerOwner))
                player.StartPlayer();
        }

        public void SetNewPlayerActive(string playerName)
        {
            foreach (var player in Players.Where(player => player.Name.Equals(playerName)))
                player.StartPlayer();
        }

        public void ResetPlayers()
        {
            foreach (var player in Players)
            {
                player.ResetForPlay();
                
                if (!NetworkManager.Singleton || NetworkManager.Singleton.IsServer)
                    player.SetPoseOfVessel(GetRandomSpawnPose());
            }
        }
        
        /// <summary>
        /// Drops roster entries whose underlying UnityEngine.Object has been destroyed
        /// (e.g. the client's pre-party Player after the invite-accept NetworkManager
        /// shutdown). Destroyed components keep their managed state - Name still
        /// matches - so without pruning they shadow live entries in the name-keyed
        /// dedup and lookups. Plain C# stats (edit-mode test fakes) are not
        /// UnityEngine.Objects and pass through untouched.
        /// </summary>
        public void PruneDestroyedRosterEntries()
        {
            for (int i = Players.Count - 1; i >= 0; i--)
                if (!UnityLiveness.Alive(Players[i]))
                    Players.RemoveAt(i);

            for (int i = RoundStatsList.Count - 1; i >= 0; i--)
                if (!UnityLiveness.Alive(RoundStatsList[i]))
                    RoundStatsList.RemoveAt(i);

            for (int i = Vessels.Count - 1; i >= 0; i--)
                if (!UnityLiveness.Alive(Vessels[i]))
                    Vessels.RemoveAt(i);
        }

        /// <summary>
        /// Drop the local handles if the objects behind them are gone. The getters already
        /// self-heal on READ, so this exists for the one thing a lazy getter cannot do: let a
        /// dying <c>Player</c> hand the reference back at the moment of death rather than
        /// leaving it for whoever reads next. Cheap and idempotent — reading the two properties
        /// IS the check.
        /// </summary>
        public void ForgetLocalPlayerIfDestroyed()
        {
            _ = LocalPlayer;
            _ = LocalRoundStats;
        }

        /// <summary>
        /// Remove a player (by display name) from Players & RoundStatsList and fix LocalPlayer if needed.
        /// </summary>
        public bool RemovePlayerData(string playerName)
        {
            if (string.IsNullOrEmpty(playerName))
                return false;

            // Remove from Players
            int removedPlayers = Players.RemoveAll(p => p != null && p.Name == playerName);

            // Remove from RoundStats
            int removedStats = RoundStatsList.RemoveAll(rs => rs != null && rs.Name == playerName);

            // Fix LocalPlayer if it was the removed one
            if (LocalPlayer != null && LocalPlayer.Name == playerName)
                LocalPlayer = Players.Count > 0 ? Players[0] : null;

            // Optional: also stop their vessel spawning if any dangling reference exists (defensive)
            // No-op here because Players list holds the references.

            return (removedPlayers + removedStats) > 0;
        }
        
        public void SwapVessels()
        {
            var player0 = Players[0];
            var player1 = Players[1];
            
            var vessel0 = player0.Vessel;
            var vessel1 = player1.Vessel;
            
            player0.ChangeVessel(vessel1);
            player1.ChangeVessel(vessel0);
            
            vessel0.ChangePlayer(player1);
            vessel1.ChangePlayer(player0);
        }
        
        // -----------------------------------------------------------------------------------------
        // Queries / Scores

        public (Domains Team, float Volume) GetControllingTeamStatsBasedOnVolumeRemaining()
        {
            var top = RoundStatsList
                .OrderByDescending(rs => rs.VolumeRemaining)
                .FirstOrDefault();

            return top is null ? (Domains.Jade, 0f) : (top.Domain, top.VolumeRemaining);
        }
        
        public List<IRoundStats> GetSortedListInDecendingOrderBasedOnVolumeRemaining() =>
            RoundStatsList.OrderByDescending(r => r.VolumeRemaining).ToList();

        public bool TryGetLocalPlayerStats(out IPlayer player, out IRoundStats roundStats)
        {
            player = LocalPlayer;
            roundStats = player != null ? FindByName(player.Name) : null;
            return player != null && roundStats != null;
        }

        /// <summary>
        /// Can be true or false
        /// </summary>
        /// <returns>
        /// true if roundstats found, false other wise
        /// </returns>
        public bool TryGetRoundStats(string playerName, out IRoundStats roundStats)
        {
            roundStats = FindByName(playerName);
            return roundStats != null;
        }

        public float GetTotalVolume() => RoundStatsList.Sum(stats => stats.VolumeRemaining);

        public Vector4 GetTeamVolumes()
        {
            float jade = VolumeOf(Domains.Jade);
            float ruby = VolumeOf(Domains.Ruby);
            float blue = VolumeOf(Domains.Blue);
            float gold = VolumeOf(Domains.Gold);
            return new Vector4(jade, ruby, blue, gold);
        }

        public bool TryGetWinner(out IRoundStats roundStats, out bool won)
        {
            roundStats = null;
            won = false;
            if (RoundStatsList is null || RoundStatsList.Count == 0)
            {
                CSDebug.LogError("No round stats found to calculate winner!");
                return false;
            }

            if (!TryGetLocalPlayerStats(out IPlayer _, out roundStats))
            {
                CSDebug.LogError("No round stats of active player found!");
                return false;   
            }
            
            if (roundStats.Name == RoundStatsList[0].Name)
                won = true;

            return true;
        }
        
        /// <summary>
        /// Set the spawn poses directly, for callers that COMPUTE the arrangement instead of reading
        /// authored scene transforms (see <see cref="Utility.CellSpawnFormation"/>, which places
        /// players symmetrically around the cell nucleus). Resets the draw pool, exactly like
        /// <see cref="SetSpawnPositions"/>.
        /// </summary>
        public void SetSpawnPoses(Pose[] poses)
        {
            if (poses == null || poses.Length == 0)
            {
                CSDebug.LogError("[GameDataSO] SetSpawnPoses called with no poses.");
                return;
            }

            SpawnPoses = poses;
            _playerSpawnPoseList?.Clear();
            _playerSpawnPoseList = new List<Pose>(poses);
        }

        public void SetSpawnPositions(Transform[] spawnTransforms)
        {
            if (spawnTransforms == null)
            {
                CSDebug.LogError("[ServerPlayerVesselInitializer] PlayerSpawnPoints array not set or empty.");
                return;
            }
            
            SpawnPoses = new Pose[spawnTransforms.Length];
            for (int i = 0, count = spawnTransforms.Length; i < count; i++)
            {
                SpawnPoses[i] = new Pose
                {
                    position = spawnTransforms[i].position,
                    rotation = spawnTransforms[i].rotation
                };
            }
            
            if (SpawnPoses == null || SpawnPoses.Length == 0)
            {
                CSDebug.LogError("[ServerPlayerVesselInitializer] PlayerSpawnPoints array not set or empty.");
                return;
            }

            _playerSpawnPoseList?.Clear();
            _playerSpawnPoseList = new List<Pose>(SpawnPoses.ToList());
        }
        
        public bool TryGetPlayerByOwnerClientId(ulong clientId, out IPlayer player)
        {
            player = null;
            foreach (var p in Players)
            {
                if (p is UnityEngine.Object obj && !obj) continue;
                if (p.OwnerClientNetId == clientId)
                {
                    player = p;
                    return true;
                }
            }

            CSDebug.LogError($"No player found {clientId}");
            return false;
        }

        public bool TryGetPlayerByNetworkObjectId(ulong playerId, out IPlayer player)
        {
            player = null;
            foreach (var p in Players)
            {
                if (p is UnityEngine.Object obj && !obj) continue;
                if (p.PlayerNetId == playerId)
                {
                    player = p;
                    return true;
                }
            }

            return false;
        }

        public bool TryGetVesselByNetworkObjectId(ulong netVesselId, out IVessel vessel)
        {
            vessel = null;
            foreach (var v in Vessels)
            {
                if (v is UnityEngine.Object obj && !obj) continue;
                if (v.VesselNetId == netVesselId)
                {
                    vessel = v;
                    return true;
                }
            }

            return false;
        }
        
        Pose GetRandomSpawnPose()
        {
            if (_playerSpawnPoseList == null || _playerSpawnPoseList.Count == 0)
            {
                if (SpawnPoses == null || SpawnPoses.Length == 0)
                {
                    CSDebug.LogError("[GameDataSO] SpawnPoses is null or empty - returning default pose at origin.");
                    return new Pose(Vector3.zero, Quaternion.identity);
                }
                _playerSpawnPoseList = new List<Pose>(SpawnPoses.Length);
                _playerSpawnPoseList = SpawnPoses.ToList();
            }

            int index = UnityEngine.Random.Range(0, _playerSpawnPoseList.Count);
            var spawnPoint = _playerSpawnPoseList[index];
            _playerSpawnPoseList.RemoveAt(index);
            return spawnPoint;
        }
        
        // -----------------------------------------------------------------------------------------
        // Domain Balancing

        /// <summary>
        /// All playable domains in priority order. The active set for a session
        /// is the contiguous slice <c>ActiveDomains[0..DC-1]</c> where DC is
        /// <see cref="RequestedDomainCount"/>: DC=1 → Jade only, DC=2 → Jade+Ruby,
        /// DC=3 → Jade+Ruby+Gold. Tie-break order for AI placement is the same.
        /// Blue is intentionally absent - it's the "no team / neutral" sentinel
        /// and never a playable assignment.
        /// </summary>
        public static readonly Domains[] ActiveDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };

        /// <summary>
        /// True iff <paramref name="d"/> is one of the first <paramref name="dc"/>
        /// entries of <see cref="ActiveDomains"/>. Single source of truth used by
        /// the modal (tile dimming), Player RPC (domain pick validation), and
        /// AI placement (active-set membership).
        /// </summary>
        public static bool IsActiveDomain(Domains d, int dc)
        {
            int clampedDc = Mathf.Clamp(dc, 1, ActiveDomains.Length);
            for (int i = 0; i < clampedDc; i++)
                if (ActiveDomains[i] == d) return true;
            return false;
        }

        /// <summary>
        /// Counts non-AI players per active domain. Returns a fresh dictionary
        /// keyed by every entry in <paramref name="activeDomains"/>, with zero
        /// entries for domains no human has picked. Humans whose
        /// <see cref="Player.NetDomain"/> is outside the active set are not
        /// counted (caller handles them via NormalizeUnassignedHumans).
        /// </summary>
        public static Dictionary<Domains, int> BuildHumanCounts(
            IEnumerable<Player> humans,
            IList<Domains> activeDomains)
        {
            var counts = new Dictionary<Domains, int>(activeDomains.Count);
            foreach (var d in activeDomains) counts[d] = 0;
            foreach (var h in humans)
            {
                if (h == null || h.NetIsAI.Value) continue;
                var d = h.NetDomain.Value;
                if (counts.ContainsKey(d)) counts[d]++;
            }
            return counts;
        }

        // -----------------------------------------------------------------------------------------
        // Helpers (private)

        // Index loops, not LINQ, deliberately. `RoundStatsList.FirstOrDefault(rs => ...)`
        // allocates THREE objects per call on a List<T> reached through IEnumerable<T>:
        // a display class capturing the parameter, the Func<> delegate, and a boxed
        // List<T>.Enumerator. That is fine once a frame and not fine here —
        // FindByName is on the per-prism-DEATH path (StatsManager.PrismDestroyed looks
        // up BOTH the attacker and the victim for every prism destroyed), so a
        // 2,400-death AOE frame paid ~4,800 of these lookups and their garbage. The
        // list is a handful of entries; a linear scan was always the right shape.
        IRoundStats FindByTeam(Domains domain)
        {
            for (int i = 0, n = RoundStatsList.Count; i < n; i++)
            {
                var rs = RoundStatsList[i];
                if (rs != null && rs.Domain == domain) return rs;
            }
            return null;
        }

        IRoundStats FindByName(string name)
        {
            for (int i = 0, n = RoundStatsList.Count; i < n; i++)
            {
                var rs = RoundStatsList[i];
                if (rs != null && rs.Name == name) return rs;
            }
            return null;
        }

        float VolumeOf(Domains domain) =>
            FindByTeam(domain)?.VolumeRemaining ?? 0f;
    }
}