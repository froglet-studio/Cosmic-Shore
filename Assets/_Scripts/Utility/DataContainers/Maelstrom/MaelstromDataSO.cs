using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Soap;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// One cumulative tournament standing, keyed by <see cref="Domains"/> (team). Carries the
    /// running placement-crystal total plus the per-game finishing places so the scoreboard/summary
    /// can show history and break ties. Scoring is per-DOMAIN: each game ranks the active domains
    /// and awards <see cref="MaelstromDataSO.PointsByPlace"/> by place.
    /// </summary>
    [System.Serializable]
    public class MaelstromDomainStanding
    {
        public Domains Domain;

        /// <summary>Running sum of placement crystals across the games played so far.</summary>
        public int TotalPoints;

        /// <summary>1-based finishing place for each completed game, in play order.</summary>
        public List<int> Placements = new();

        /// <summary>Best (lowest) finishing place achieved so far; int.MaxValue if none yet.</summary>
        public int BestPlacement
        {
            get
            {
                int best = int.MaxValue;
                for (int i = 0; i < Placements.Count; i++)
                    if (Placements[i] < best) best = Placements[i];
                return best;
            }
        }
    }

    /// <summary>
    /// Display snapshot of one player's finish in a single tournament round, captured at game-end
    /// into <see cref="MaelstromDataSO.History"/>. Needed because the Maelstrom hub / summary is a
    /// UI-only scene where <c>GameDataSO.Players</c> and <c>GameDataSO.Results</c> are already cleared
    /// by the per-scene reset - the snapshot preserves everything the round cards and the lobby player
    /// list need to render without those live objects.
    /// </summary>
    [System.Serializable]
    public class MaelstromPlayerSnapshot
    {
        public string Name;
        public Domains Domain;

        /// <summary>Profile-icon id for humans (resolve via SO_ProfileIconList); AI use the AI profile list by Name (-1 = none).</summary>
        public int AvatarId = -1;
        public bool IsAI;

        /// <summary>1-based finishing rank within this round (1 = best).</summary>
        public int Rank;

        /// <summary>Mode-formatted primary score string for this round (e.g. "01:24:30", "12 Crystals").</summary>
        public string ScoreText;

        /// <summary>Optional mode-formatted secondary stat for this round, or null.</summary>
        public string Secondary;
    }

    /// <summary>
    /// One completed tournament round, captured at game-end. Drives the Maelstrom hub's per-round
    /// scroll cards and the final summary. <see cref="DomainOrder"/> is the per-domain placement
    /// (index 0 = 1st), so the points each domain earned this round are
    /// <c>PointsForPlacement(i + 1, DomainOrder.Count)</c> (last place always 0).
    /// </summary>
    [System.Serializable]
    public class MaelstromRoundRecord
    {
        /// <summary>1-based round number, equal to GamesPlayed at the time it was recorded.</summary>
        public int RoundNumber;

        /// <summary>Player-facing name of the mode that was played (revealed after the fact).</summary>
        public string ModeDisplayName;

        /// <summary>The intensity this round was played at.</summary>
        public int Intensity;

        /// <summary>Players who finished this round, ranked best-first.</summary>
        public List<MaelstromPlayerSnapshot> Players = new();

        /// <summary>Active domains ordered by placement this round (index 0 = 1st place).</summary>
        public List<Domains> DomainOrder = new();

        /// <summary>The domain that placed 1st this round (Blue if unknown).</summary>
        public Domains WinningDomain =>
            DomainOrder != null && DomainOrder.Count > 0 ? DomainOrder[0] : Domains.Blue;
    }

    /// <summary>
    /// One AI opponent's identity for the whole tournament: who they are and which team they play
    /// for. Dealt once, in the hub before the first round (<c>MaelstromController.ApplyRoster</c>),
    /// and replayed into every later round.
    /// </summary>
    [System.Serializable]
    public class MaelstromAISeat
    {
        /// <summary>Profile name - also the key the summary resolves the bot's face from.</summary>
        public string Name;

        /// <summary>The team this bot plays for, for every round of the tournament.</summary>
        public Domains Domain;
    }

    /// <summary>
    /// One Maelstrom intensity's game BUCKET: exactly the modes a run at this intensity deals.
    ///
    /// <para>Tiers are EXCLUSIVE, not a cumulative ladder (Garrett, 2026-11-16): 1 Beginner (games a
    /// new player can pick up and play), 2 Great (so polished we are afraid to change them), 3 Good
    /// (already very fun, we want feedback), 4 Floor (everything else, played to find the games to
    /// raise). A run at intensity N draws only tier N. A mode may be listed in several tiers ("once
    /// we empty 4 we can refill it with everything"); today every arcade card is in exactly one.
    /// The tiers are written by <c>Tools/Build/maelstrom_tiers.py --write</c> from measured
    /// evidence and people's verdicts (Docs/MaelstromSystem/INTENSITY_TIERS.md) - not by hand.</para>
    /// </summary>
    [System.Serializable]
    public class MaelstromIntensityTier
    {
        [Tooltip("The Maelstrom intensity that deals these modes.")]
        [Range(1, 4)] public int Intensity = 1;

        [Tooltip("Every mode a run at this intensity can draw (this tier only - tiers do not " +
                 "accumulate). Every mode listed here must also be in GameQueue - that list stays " +
                 "the full roster the hub and the loading splash read.")]
        public List<SO_ArcadeGame> Games = new();
    }

    // ORDER IS LOAD-BEARING HERE. An attribute binds to the next DECLARATION, and a doc
    // comment is not one - so when MaelstromIntensityTier was inserted between this file's
    // [CreateAssetMenu] and MaelstromDataSO, the attribute silently re-bound to the tier.
    // Unity then reported it ignored (the tier is not a ScriptableObject) and, the part no
    // warning states, MaelstromDataSO LOST its Assets > Create entry. The tier is declared
    // first so the attribute and its class stay adjacent.
    /// <summary>
    /// SOAP data container for a Maelstrom session - the single source of truth for
    /// the game lineup, the cumulative per-domain standings, and the placement-points
    /// table. Authored once as an asset (lineup + points table); the runtime fields
    /// (<see cref="IsActive"/>, <see cref="CurrentGameIndex"/>, <see cref="Standings"/>,
    /// <see cref="MaelstromAISeats"/>) are reduced locally on every peer by
    /// <c>MaelstromController</c> from the already-synced <see cref="GameDataSO.Results"/>,
    /// so no extra networking is needed (identical inputs → identical standings).
    ///
    /// See Docs/MaelstromSystem/ARCHITECTURE.md.
    /// </summary>
    [CreateAssetMenu(
        fileName = "DataContainer_" + nameof(MaelstromDataSO),
        menuName = "ScriptableObjects/Data Containers/" + nameof(MaelstromDataSO))]
    public class MaelstromDataSO : ScriptableObject
    {
        [Header("Lineup")]
        [Tooltip("The POOL a round is drawn from - the host picks a random entry per round (no " +
                 "immediate repeat), so serialized order is display order only (the hub's pool " +
                 "string), never play order. EVERY arcade card (ArcadeGames.asset minus Maelstrom " +
                 "itself), written by Tools/Build/maelstrom_tiers.py --write. Which of them a given " +
                 "run can draw is the game set dealt from it (GameSetSizes), not this list.\n\n" +
                 "Adding a mode: it must be a domain-scored multiplayer mode whose ScoringRuleSO " +
                 "can ResolvePlacementOrder, its scene must be in Build Settings, and its card's " +
                 "player/domain range must contain the Maelstrom card's (2-4 players, 2+ domains). " +
                 "A VESSEL-LOCKED mode is fine and needs no extra wiring - GameDataSO." +
                 "SyncFromArcadeGame publishes the card's Vessels list and clamps the lobby pick, " +
                 "so the round forces its own hull.")]
        public List<SO_ArcadeGame> GameQueue = new();

        [Tooltip("The four game BUCKETS over that pool, one per intensity: 1 Beginner, 2 Great, 3 Good, 4 Floor " +
                 "(Garrett, 2026-11-16). Since 2026-11-28 the draw no longer reads them: a Maelstrom deals from the " +
                 "game set the host picks (GameSetSizes). They are kept as the measured verdict on each game " +
                 "(GamesInTier, the pool rows' tier line).\n\n" +
                 "Written by Tools/Build/maelstrom_tiers.py --write (Docs/MaelstromSystem/" +
                 "INTENSITY_TIERS.md); `--check` fails when this list drifts from it.")]
        public List<MaelstromIntensityTier> IntensityTiers = new();

        [Header("Game sets")]
        [Tooltip("How many games a Maelstrom deals at each intensity, from the game set the host picks in the launch " +
                 "panel (All, Time, Mass-Space, Charge, Curated squad): element 0 is intensity 1. 0 deals every game of " +
                 "the set. The deal is random, made when the set or intensity is picked (or Deal again is pressed); the " +
                 "rounds are then drawn from it by the bag, and each round still rolls its own intensity in [1..N].\n\n" +
                 "Shombith, 2026-11-28 (the Rev 147 A board, Docs/MENU_REDESIGN_B.md section 236): 6, 8, 9, all.")]
        public List<int> GameSetSizes = new() { 6, 8, 9, 0 };

        [Tooltip("The curated squad (a TEST set): a Maelstrom on it deals only the Time, Mass-Space and Charge games " +
                 "of these vessels. Shombith, 2026-11-28: Squirrel, Sparrow, Thresher, Swordfish, Tiger Moth, Dolphin.")]
        public List<SO_Vessel> CuratedSquad = new();

        [Tooltip("Scene loaded as the tournament lobby/intro (the SO_ArcadeGame card for " +
                 "the tournament points here). Its load is the per-peer 'tournament started' signal.")]
        public string LobbySceneName = "Maelstrom";

        [Tooltip("This meta-mode's OWN Arcade card (ArcadeGameMaelstrom.asset). Its DisplayName is the " +
                 "player-facing name of the mode (currently \"Maelstrom\") and is the SINGLE SOURCE of that " +
                 "name: the Arcade grid card AND the in-scene title (MaelstromSceneView) both read it. To " +
                 "rename the mode for players, change ONLY that card's DisplayName. See " +
                 "Docs/ShuffleSystem/ARCHITECTURE.md (\"Renaming the mode\").")]
        public SO_ArcadeGame ModeCard;

        [Header("Scoring")]
        [Tooltip("Placement crystals by DOMAIN finishing place: element 0 = 1st-place domain, 1 = 2nd, " +
                 "2 = 3rd. Places beyond the table score 0, and the LAST-placed domain of a round " +
                 "always earns the last entry (0) whatever the domain count - so a 2-domain game pays " +
                 "{2,0}, never {2,1} (losing must not pay toward the race target). Shuffle awards {2,1,0}.")]
        public List<int> PointsByPlace = new() { 2, 1, 0 };

        [Tooltip("FALLBACK race target only - used when the End Game Conditions tool asset is missing. " +
                 "The authority is FrogletTools > Game Modes > End Game Conditions (Maelstrom - Win Target); " +
                 "read EffectiveWinTarget, not this field. First DOMAIN whose cumulative placement " +
                 "crystals reach the target wins the shuffle (with {2,1,0} per game, 6 ≈ three dominant finishes).")]
        public int WinTarget = 6;

        [Tooltip("Hard cap on games played so a stalemate still ends (e.g. a 6-6-2 split). The shuffle " +
                 "ends when a domain hits WinTarget OR this many games have been played, whichever first.")]
        public int MaxGames = 7;

        [Header("Pacing")]
        [Tooltip("Minimum seconds the between-game loading splash holds the running standings before the " +
                 "next game begins loading, so players can actually read the summary. The host drives the " +
                 "dwell; clients follow the held scene load. Applies ONLY mid-run (a game has finished and " +
                 "the shuffle isn't decided) - the first launch and the load into the final results summary " +
                 "are never delayed. See MaelstromController.MinLoadSplashDwellSeconds.")]
        public float BetweenGameSummaryDwellSeconds = 2f;

        [Header("SOAP Events")]
        public ScriptableEventNoParam OnMaelstromStarted;
        public ScriptableEventNoParam OnGameResultRecorded;
        public ScriptableEventNoParam OnStandingsChanged;
        public ScriptableEventNoParam OnMaelstromCompleted;

        // ── Runtime state (never serialized into the asset) ──────────────────────

        /// <summary>True from tournament start until it ends / is exited.</summary>
        [System.NonSerialized] public bool IsActive;

        /// <summary>
        /// Pool index (into <see cref="GameQueue"/>) of the game currently loaded / just finished.
        /// With the randomized lineup this tracks WHICH mode is loaded (for repeat-avoidance), not
        /// progress - game count is <see cref="GamesPlayed"/>.
        /// </summary>
        [System.NonSerialized] public int CurrentGameIndex;

        /// <summary>Number of games whose results have been folded so far this shuffle.</summary>
        [System.NonSerialized] public int GamesPlayed;

        /// <summary>
        /// The modes already DRAWN this shuffle — the bag. A shuffle deals every mode in the
        /// drawable pool once before any mode comes round again (<c>MaelstromController.DrawNextRound</c>
        /// draws from the pool MINUS this list, and only refills it when the bag empties), so
        /// "no game repeats itself" is a property of the draw rather than of a lucky roll.
        /// Host-only state: the draw is host-only, so nothing replicates it and nothing reads it
        /// off a client.
        /// </summary>
        [System.NonSerialized] public List<SO_ArcadeGame> DrawnGames = new();

        /// <summary>
        /// Per-game intensity ceiling (X) captured from the lobby-chosen intensity at tournament
        /// start; each game draws a random intensity in [1..X]. Persists across <see cref="ResetRuntime"/>
        /// so Play Again keeps the same ceiling (it is re-captured only on a fresh start from the lobby).
        /// </summary>
        [System.NonSerialized] public int IntensityCeiling;

        /// <summary>
        /// The game set the host picked in the launch panel. Like <see cref="IntensityCeiling"/> it survives
        /// <see cref="ResetRuntime"/>, so Play Again plays the same set.
        /// </summary>
        [System.NonSerialized] public MaelstromGameSet GameSet;

        /// <summary>
        /// The games this Maelstrom deals: a random <see cref="GameSetSizes"/>-sized pick of <see cref="GameSet"/>,
        /// made by <see cref="Deal"/>. The rounds are drawn from it (<see cref="GamesForIntensity"/>). Host-only, like
        /// the bag; it survives <see cref="ResetRuntime"/> so Play Again keeps the set it was dealt.
        /// </summary>
        [System.NonSerialized] public List<SO_ArcadeGame> DealtGames = new();

        [System.NonSerialized] MaelstromGameSet _dealtSet;
        [System.NonSerialized] int _dealtIntensity;

        /// <summary>
        /// Answers a card's arcade category. Null reads <see cref="ModePreviewLibrarySO.CategoryOf"/>, the game's own
        /// answer; a test sets it so no Resources library is needed.
        /// </summary>
        [System.NonSerialized] public System.Func<SO_ArcadeGame, ArcadeCategory> CategoryResolver;

        /// <summary>
        /// The tournament's AI opponents, seeded the first time a round backfills and reused for
        /// every round after it (see <c>ServerPlayerVesselInitializerWithAI</c>).
        ///
        /// <para><b>A bot is a name AND a team.</b> This used to be a list of names only, and the
        /// name half worked - the roster kept its names, and because the summary resolves an AI's
        /// face by name, it kept its faces too. The DOMAIN was recomputed from scratch every round
        /// by the balanced-placement pick, which reads the live human distribution: the moment a
        /// pilot changed domain between rounds, the bots re-balanced around them and "Nomad" was
        /// on Ruby in round 1 and Gold in round 2. Across a tournament scored per DOMAIN that is
        /// worse than cosmetic - the opponent you were racing is now a team-mate - so the seat
        /// carries both and is dealt once.</para>
        ///
        /// <para>What deliberately does NOT persist is the bot's HULL: fifteen of the sixteen pool
        /// modes lock to one vessel, so the ship has to change with the round. A bot is its name,
        /// its face and its colours, exactly like a human pilot.</para>
        /// </summary>
        [System.NonSerialized] public List<MaelstromAISeat> MaelstromAISeats = new();

        [Header("Roster")]
        [SerializeField, Range(1, 4), Tooltip(
            "The MOST pilots a Maelstrom round seats. The field itself is the lobby the host " +
            "built (humans plus the AI they placed, captured once at the start - FieldSize), so a " +
            "1v1 stays a 1v1 for the whole tournament; this caps it. It is fixed across rounds " +
            "either way: a tournament whose field size changed between rounds would be scoring a " +
            "different game each time.")]
        int seatCount = 4;

        /// <summary>The most pilots a round of a Maelstrom seats (humans + AI).</summary>
        public int SeatCount => Mathf.Clamp(seatCount, 1, 4);

        /// <summary>
        /// The lobby's seat count (humans + the AI the host placed), captured once at a fresh start
        /// from the launch. 0 means none was captured. Like <see cref="IntensityCeiling"/> it survives
        /// <see cref="ResetRuntime"/>, so Play Again keeps the same field.
        ///
        /// <para>It used to be ignored: every round seated <see cref="SeatCount"/> and padded the seats
        /// the host left empty with balanced AI, whose Jade-Ruby-Gold tie-break turned the default solo
        /// 1v1 (you on Jade, an AI on Ruby) into Jade, Ruby, Gold, Ruby - "two on Ruby whatever teams I
        /// make" (Shombith, 2026-11-26).</para>
        /// </summary>
        [System.NonSerialized] public int FieldSize;

        /// <summary>
        /// The pilots every round of this tournament seats: <see cref="FieldSize"/>, kept between the
        /// card's minimum and <see cref="SeatCount"/>; <see cref="SeatCount"/> when nothing was captured.
        /// </summary>
        public int EffectiveSeatCount
        {
            get
            {
                if (FieldSize <= 0) return SeatCount;
                int min = ModeCard != null ? Mathf.Clamp(ModeCard.MinPlayersAllowed, 1, SeatCount) : 1;
                return Mathf.Clamp(FieldSize, min, SeatCount);
            }
        }

        [SerializeField, Tooltip(
            "The profile list AI seats are named and faced from. Held HERE rather than read off " +
            "the game scene's spawner because the roster is dealt in the HUB, before any game " +
            "scene exists - and the summary resolves a bot's face by name, so the name has to be " +
            "one this list can answer for.")]
        SO_AIProfileList aiProfileList;

        /// <summary>The profile list <see cref="MaelstromAISeats"/> are dealt from. May be null.</summary>
        public SO_AIProfileList AIProfileList => aiProfileList;

        /// <summary>Cumulative standings, keyed by domain (team).</summary>
        [System.NonSerialized] public List<MaelstromDomainStanding> Standings = new();

        /// <summary>
        /// Per-round completed-game history, captured at game-end by <see cref="RecordResults"/>.
        /// Survives the per-scene <c>GameDataSO.ResetRuntimeData</c>, so the Maelstrom hub/summary
        /// can render the full per-player roster and per-round cards.
        /// </summary>
        [System.NonSerialized] public List<MaelstromRoundRecord> History = new();

        /// <summary>
        /// The upcoming pool game's display name and the intensity rolled for it, stamped by the host's
        /// random draw (<c>MaelstromController.DrawNextRound</c>) so the between-game
        /// loading splash can name what's loading. Host-side only (clients never draw); left empty on
        /// peers/games where no draw has run, so the splash simply omits the "up next" line.
        /// </summary>
        [System.NonSerialized] public string NextGameName;
        [System.NonSerialized] public int NextGameIntensity;

        /// <summary>
        /// The round the hub is standing in front of: the drawn mode's <see cref="GameQueue"/>
        /// index (-1 = nothing drawn) and the intensity rolled for it.
        ///
        /// <para>The draw used to happen at LAUNCH, deliberately, so the upcoming mode stayed
        /// hidden until its connecting panel. The hub now previews that mode - it stands the
        /// arena and lets people fly it while the countdown runs - so the pick has to exist
        /// several seconds earlier, and has to be the same pick on every peer. It is drawn once
        /// per hub visit by the host (<c>MaelstromController.PrepareNextRound</c>), replicated as
        /// a <see cref="MaelstromRoundTicket"/>, and mirrored here on every peer so the rest of
        /// this asset's readers never have to care which side of the wire they are on.</para>
        ///
        /// <para>Cleared at launch: once the scene is loading, the pending round IS the current
        /// one, and a stale pending index would have the next hub preview the round just played.</para>
        /// </summary>
        [System.NonSerialized] public int PendingGameIndex = -1;
        [System.NonSerialized] public int PendingIntensity;

        /// <summary>The drawn-but-not-yet-launched mode, or null when nothing is pending.</summary>
        public SO_ArcadeGame PendingGame =>
            GameQueue != null && PendingGameIndex >= 0 && PendingGameIndex < GameQueue.Count
                ? GameQueue[PendingGameIndex]
                : null;

        /// <summary>Forget the pending draw (launch, reset, or a ticket that cleared).</summary>
        public void ClearPendingRound()
        {
            PendingGameIndex = -1;
            PendingIntensity = 0;
        }

        public int GameCount => GameQueue?.Count ?? 0;

        /// <summary>
        /// Player-facing mode name - the mode card's DisplayName (e.g. "Maelstrom"); falls back to
        /// "Maelstrom" if <see cref="ModeCard"/> is unwired. Single source for titles/headers, used by
        /// the scene view and <see cref="MaelstromStandingsFormatter"/>.
        /// </summary>
        public string ModeName =>
            ModeCard != null && !string.IsNullOrEmpty(ModeCard.DisplayName) ? ModeCard.DisplayName : "Maelstrom";

        /// <summary>
        /// Runtime win target stamped by <see cref="ResolveWinTarget"/> at tournament start (0 until then).
        /// Never serialized - re-resolved on every fresh shuffle. See <see cref="EffectiveWinTarget"/>.
        /// </summary>
        [System.NonSerialized] int _resolvedWinTarget;

        /// <summary>
        /// The win target actually used at runtime ("race to N"): the value resolved from the End Game
        /// Conditions tool at tournament start (see <see cref="ResolveWinTarget"/> /
        /// <c>MaelstromController.StartMaelstromInternal</c>), falling back to the serialized
        /// <see cref="WinTarget"/> until then (and in pure unit tests). Use this everywhere - the win
        /// check (<see cref="IsShuffleComplete"/>) and the UI race-rule text - so the displayed target
        /// and the actual target can't drift. See the /EndGameConditions skill.
        /// </summary>
        public int EffectiveWinTarget => _resolvedWinTarget > 0 ? _resolvedWinTarget : WinTarget;

        /// <summary>
        /// Stamp the runtime win target, resolved by <c>MaelstromController</c> from the End Game
        /// Conditions tool (Tools &gt; Cosmic Shore &gt; End Game Conditions). Called once per shuffle
        /// start on every peer from the same committed asset, so <see cref="IsShuffleComplete"/> stays
        /// deterministic across the party. A non-positive value clears the override (falls back to
        /// <see cref="WinTarget"/>).
        /// </summary>
        public void ResolveWinTarget(int target) => _resolvedWinTarget = Mathf.Max(0, target);

        public bool IsLastGame =>
            GameQueue != null && GameQueue.Count > 0 && CurrentGameIndex >= GameQueue.Count - 1;

        public bool IsComplete =>
            GameQueue != null && CurrentGameIndex >= GameQueue.Count;

        /// <summary>
        /// True once the shuffle is over: a domain reached <see cref="EffectiveWinTarget"/> (race to N,
        /// authored in the End Game Conditions tool), or the <see cref="MaxGames"/> cap was hit. Reduced
        /// from the synced standings + <see cref="GamesPlayed"/>, so it evaluates identically on every
        /// peer. Drives the controller's switch from "next random game" to "load the summary".
        /// </summary>
        public bool IsShuffleComplete
        {
            get
            {
                if (MaxGames > 0 && GamesPlayed >= MaxGames) return true;
                int target = EffectiveWinTarget;
                for (int i = 0; i < Standings.Count; i++)
                    if (Standings[i].TotalPoints >= target) return true;
                return false;
            }
        }

        public SO_ArcadeGame CurrentGame =>
            (GameQueue != null && CurrentGameIndex >= 0 && CurrentGameIndex < GameQueue.Count)
                ? GameQueue[CurrentGameIndex]
                : null;

        /// <summary>
        /// Resolves the queue index of a scene by name (used by the controller to keep
        /// <see cref="CurrentGameIndex"/> in lock-step with the loaded scene on every peer).
        /// Returns -1 if the scene is not one of the queued games.
        /// </summary>
        public int IndexOfSceneName(string sceneName)
        {
            if (GameQueue == null || string.IsNullOrEmpty(sceneName)) return -1;
            for (int i = 0; i < GameQueue.Count; i++)
                if (GameQueue[i] != null && GameQueue[i].SceneName == sceneName)
                    return i;
            return -1;
        }

        /// <summary>
        /// The modes a Maelstrom at <paramref name="intensity"/> draws its rounds from: the games dealt from
        /// <see cref="GameSet"/> (<see cref="DealtGames"/>), dealt now when nothing was dealt for this set and
        /// intensity yet. Replaced the intensity tiers as the draw's pool on 2026-11-28 (Shombith, Rev 147 A);
        /// <see cref="GamesInTier"/> still answers what the tiers say.
        /// </summary>
        public List<SO_ArcadeGame> GamesForIntensity(int intensity)
        {
            if (!HasDealFor(GameSet, intensity))
                Deal(GameSet, intensity, new System.Random(Random.Range(int.MinValue, int.MaxValue)));
            return new List<SO_ArcadeGame>(DealtGames);
        }

        /// <summary>The arcade category of <paramref name="game"/> (<see cref="CategoryResolver"/>).</summary>
        public ArcadeCategory CategoryOf(SO_ArcadeGame game)
        {
            if (game == null) return ArcadeCategory.None;
            return CategoryResolver != null ? CategoryResolver(game) : ModePreviewLibrarySO.CategoryOf(game.Mode);
        }

        /// <summary>True when <paramref name="game"/> flies one of the <see cref="CuratedSquad"/>'s vessels.</summary>
        public bool FliesSquadVessel(SO_ArcadeGame game)
        {
            if (game?.Vessels == null || CuratedSquad == null) return false;
            foreach (var vessel in game.Vessels)
                if (vessel != null && CuratedSquad.Contains(vessel)) return true;
            return false;
        }

        /// <summary>True when <paramref name="game"/> belongs to <paramref name="set"/>.</summary>
        public bool IsInSet(SO_ArcadeGame game, MaelstromGameSet set) =>
            game != null && MaelstromGameSets.Takes(set, CategoryOf(game), FliesSquadVessel(game));

        /// <summary>Every game of <paramref name="set"/> on the <see cref="GameQueue"/>, in queue order.</summary>
        public List<SO_ArcadeGame> GamesInSet(MaelstromGameSet set)
        {
            var result = new List<SO_ArcadeGame>();
            if (GameQueue == null) return result;
            foreach (var game in GameQueue)
                if (IsInSet(game, set) && IsInThisBuildsPool(game)) result.Add(game);
            return result;
        }

        /// <summary>
        /// The games of <paramref name="set"/> in this build's intensity bucket: the browser build deals the
        /// whole bucket of <see cref="WebBuildScopeSO.MaelstromTiers"/> (Shombith, 2026-11-21: Time games only,
        /// 2 / 4 / 6 / 8 by intensity), so its deal is the bucket, not a random pick of the set.
        /// </summary>
        List<SO_ArcadeGame> WebBucket(MaelstromGameSet set, int intensity)
        {
            var result = new List<SO_ArcadeGame>();
            foreach (var game in GamesInTier(intensity))
                if (IsInSet(game, set)) result.Add(game);
            return result;
        }

        /// <summary>How many games <paramref name="set"/> deals at <paramref name="intensity"/>.</summary>
        public int SetSizeAt(MaelstromGameSet set, int intensity) => WebToybox.IsBuild
            ? WebBucket(set, intensity).Count
            : MaelstromGameSets.SizeAt(GameSetSizes, intensity, GamesInSet(set).Count);

        /// <summary>True when <see cref="DealtGames"/> was dealt from <paramref name="set"/> at <paramref name="intensity"/>.</summary>
        public bool HasDealFor(MaelstromGameSet set, int intensity) =>
            DealtGames.Count > 0 && _dealtSet == set && _dealtIntensity == Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);

        /// <summary>
        /// Deal a fresh random set: <see cref="SetSizeAt"/> games of <paramref name="set"/>, picked by
        /// <paramref name="rng"/>. It becomes <see cref="GameSet"/> and <see cref="DealtGames"/>, and empties the bag,
        /// so the next round is drawn from the new set.
        /// </summary>
        public List<SO_ArcadeGame> Deal(MaelstromGameSet set, int intensity, System.Random rng)
        {
            int level = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);
            GameSet = set;
            _dealtSet = set;
            _dealtIntensity = level;
            if (WebToybox.IsBuild)
                DealtGames = WebBucket(set, level);
            else
            {
                var pool = GamesInSet(set);
                DealtGames = MaelstromGameSets.Deal(pool, MaelstromGameSets.SizeAt(GameSetSizes, level, pool.Count), rng);
            }
            DrawnGames.Clear();
            return new List<SO_ArcadeGame>(DealtGames);
        }

        /// <summary>
        /// The dealt set as a mask over <see cref="GameQueue"/> positions, for the host to replicate
        /// (<c>ArcadeConfigSyncManager.LobbySnapshot</c>). False when a dealt game is missing from the queue or sits past
        /// <see cref="MaelstromGameSets.MaskCapacity"/>.
        /// </summary>
        public bool DealtMask(out ulong lo, out ulong hi)
        {
            var indices = new List<int>(DealtGames.Count);
            bool all = true;
            foreach (var game in DealtGames)
            {
                int index = GameQueue != null ? GameQueue.IndexOf(game) : -1;
                if (index < 0) { all = false; continue; }
                indices.Add(index);
            }
            return MaelstromGameSets.ToMask(indices, out lo, out hi) && all;
        }

        /// <summary>
        /// A guest takes the host's deal: <paramref name="set"/> at <paramref name="intensity"/>, the games the mask
        /// names (<see cref="DealtMask"/>). Nothing is rolled here, so every peer lists the same games; positions past the
        /// queue are skipped. Empties the bag, as <see cref="Deal"/> does.
        /// </summary>
        public void ApplyDeal(MaelstromGameSet set, int intensity, ulong lo, ulong hi)
        {
            GameSet = set;
            _dealtSet = set;
            _dealtIntensity = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);
            DealtGames = new List<SO_ArcadeGame>();
            foreach (int index in MaelstromGameSets.FromMask(lo, hi))
                if (GameQueue != null && index < GameQueue.Count && GameQueue[index] != null)
                    DealtGames.Add(GameQueue[index]);
            DrawnGames.Clear();
        }

        /// <summary>
        /// The modes the <see cref="IntensityTiers"/> bucket for <paramref name="intensity"/> lists (tiers are
        /// EXCLUSIVE: 1 Beginner, 2 Great, 3 Good, 4 Floor), in pool order, with anything not in
        /// <see cref="GameQueue"/> dropped. No longer the draw's pool (that is the game set, since 2026-11-28).
        ///
        /// <para>With no tiers authored, or an EMPTY bucket for this intensity, this returns the whole
        /// queue — the legacy pool.</para>
        /// </summary>
        public List<SO_ArcadeGame> GamesInTier(int intensity)
        {
            var result = new List<SO_ArcadeGame>();
            if (GameQueue == null) return result;

            var tiers = ActiveTiers;
            if (tiers != null && tiers.Count > 0)
            {
                int level = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);
                foreach (var game in GameQueue)
                    if (game != null && IsInTier(game, level)) result.Add(game);

                if (result.Count > 0) return result;
            }

            // The legacy whole-queue pool - in the browser build only the cards it carries, because a draw
            // of any other card would load a scene the build does not have.
            foreach (var game in GameQueue)
                if (game != null && WebToybox.Offers(game)) result.Add(game);
            return result;
        }

        /// <summary>
        /// The buckets this build deals from: <see cref="WebBuildScopeSO.MaelstromTiers"/> in the browser build
        /// (Shombith, 2026-11-21: Time games only, 2 / 4 / 6 / 8 by intensity), <see cref="IntensityTiers"/>
        /// everywhere else.
        /// </summary>
        public List<MaelstromIntensityTier> ActiveTiers
        {
            get
            {
                if (!WebToybox.IsBuild) return IntensityTiers;
                var scope = WebBuildScopeSO.Load();
                return scope ? scope.MaelstromTiers : null;
            }
        }

        /// <summary>
        /// True when this build's Maelstrom can ever deal <paramref name="game"/>, so a roster list (the launch
        /// panel's pool, the hub's pool count) leaves out what this build does not carry. Every queued card
        /// outside the browser build, where a card in no bucket still shows, greyed.
        /// </summary>
        public bool IsInThisBuildsPool(SO_ArcadeGame game) =>
            game != null && (!WebToybox.IsBuild || UnlockIntensityOf(game) > 0);

        /// <summary>True when the <paramref name="intensity"/> bucket lists <paramref name="game"/>.</summary>
        public bool IsInTier(SO_ArcadeGame game, int intensity)
        {
            var tiers = ActiveTiers;
            if (game == null || tiers == null) return false;
            foreach (var tier in tiers)
                if (tier?.Games != null && Mathf.Clamp(tier.Intensity, 1, 4) == intensity && tier.Games.Contains(game))
                    return true;
            return false;
        }

        /// <summary>True when <paramref name="game"/> has already been dealt out of this shuffle's bag.</summary>
        public bool HasBeenDrawn(SO_ArcadeGame game) => game != null && DrawnGames.Contains(game);

        /// <summary>Records a drawn mode so the bag cannot deal it again until it is refilled.</summary>
        public void MarkDrawn(SO_ArcadeGame game)
        {
            if (game != null && !DrawnGames.Contains(game)) DrawnGames.Add(game);
        }

        /// <summary>Refills the bag (every drawable mode is available again).</summary>
        public void RefillDrawBag() => DrawnGames.Clear();

        /// <summary>
        /// The lowest intensity whose bucket deals <paramref name="game"/> (its tier, while every card
        /// is in exactly one), or 0 when no tier lists it (it is never drawn — the honest answer, and
        /// what lets the launch panel grey it out rather than promise it).
        ///
        /// <para>With no tiers authored every queued mode answers 1, matching the legacy pool.</para>
        /// </summary>
        public int UnlockIntensityOf(SO_ArcadeGame game)
        {
            if (game == null) return 0;
            var tiers = ActiveTiers;
            if (tiers == null || tiers.Count == 0) return WebToybox.Offers(game) ? 1 : 0;

            int best = 0;
            foreach (var tier in tiers)
            {
                if (tier?.Games == null) continue;
                if (!tier.Games.Contains(game)) continue;

                int level = Mathf.Clamp(tier.Intensity, 1, 4);
                if (best == 0 || level < best) best = level;   // the lowest bucket that lists it
            }
            return best;
        }

        /// <summary>Placement points for a 1-based finishing place (out-of-table = 0).</summary>
        public int PointsForPlace(int oneBasedPlace)
        {
            if (PointsByPlace == null) return 0;
            int idx = oneBasedPlace - 1;
            if (idx < 0 || idx >= PointsByPlace.Count) return 0;
            return PointsByPlace[idx];
        }

        /// <summary>
        /// Placement points for a 1-based place among <paramref name="placedDomainCount"/> ranked
        /// domains. Identical to <see cref="PointsForPlace"/> except that the LAST-placed domain
        /// always earns the table's last entry (0 with {2,1,0}), whatever the domain count - losing
        /// must never pay. With 3 domains that's the unchanged {2,1,0}; with 2 domains the loser
        /// earns 0 (not the 2nd-place 1, which let a team race to the win target on losses alone
        /// and broke "win a game = 2 points, lose = nothing").
        /// </summary>
        public int PointsForPlacement(int oneBasedPlace, int placedDomainCount)
        {
            if (PointsByPlace == null || PointsByPlace.Count == 0) return 0;
            if (placedDomainCount > 1 && oneBasedPlace == placedDomainCount)
                return PointsByPlace[PointsByPlace.Count - 1];
            return PointsForPlace(oneBasedPlace);
        }

        /// <summary>
        /// Clears all runtime state for a fresh tournament. Lineup + points table (the
        /// authored fields) are untouched.
        /// </summary>
        public void ResetRuntime()
        {
            IsActive = false;
            CurrentGameIndex = 0;
            GamesPlayed = 0;
            DrawnGames.Clear();
            ClearPendingRound();
            NextGameName = null;
            NextGameIntensity = 0;
            _resolvedWinTarget = 0;   // re-resolved from the End Game Conditions tool at the next start
            Standings.Clear();
            History.Clear();
            MaelstromAISeats.Clear();
            // IntensityCeiling is intentionally NOT cleared - it is a config value captured at the
            // fresh start (lobby load) and must survive Play Again's reset (which routes through here).
            // GameSet and DealtGames are kept for the same reason: Play Again plays the set it was dealt.
        }

        /// <summary>
        /// Folds one finished game's ranked, per-player results into the cumulative PER-DOMAIN
        /// standings. Domain placement comes from <paramref name="domainPlacementOrder"/> when the
        /// caller supplies it - <c>MaelstromController</c> passes the mode's authoritative
        /// TEAM-total order (<c>ScoringRuleSO.ResolvePlacementOrder</c>, summed metric per domain) so
        /// a team can never outplace a team that out-collected it via one strong individual. Without
        /// it (edit-mode tests / legacy callers) placement falls back to
        /// <see cref="GetDomainPlacementOrder"/> (best player rank per domain). Places are awarded
        /// <see cref="PointsByPlace"/> via <see cref="PointsForPlacement"/> (last place always earns
        /// the table's last entry - 0). Called on EVERY peer from the controller's
        /// <c>OnMiniGameEnd</c> handler; <paramref name="results"/> is the already-synced
        /// <see cref="GameDataSO.Results"/>, so all peers converge on identical standings with no
        /// extra networking.
        /// </summary>
        /// <param name="playerSnapshots">Optional per-player display snapshot for this round's history
        /// (carries avatar/AI metadata the bare <paramref name="results"/> lacks). When null, the
        /// snapshot is rebuilt from <paramref name="results"/> alone (no avatar/AI info).</param>
        /// <param name="modeDisplayName">Player-facing name of the mode just played (for the round card).</param>
        /// <param name="intensity">Intensity this round was played at (for the round card).</param>
        /// <param name="domainPlacementOrder">Authoritative per-domain finishing order (index 0 = 1st),
        /// typically the mode rule's team-total placement. Sanitized against <paramref name="results"/>:
        /// domains that fielded no player are dropped, domains missing from the order are appended.</param>
        public void RecordResults(IReadOnlyList<ScoreResult> results,
                                  List<MaelstromPlayerSnapshot> playerSnapshots = null,
                                  string modeDisplayName = null,
                                  int intensity = 0,
                                  IReadOnlyList<Domains> domainPlacementOrder = null)
        {
            if (results == null || results.Count == 0) return;

            var ordered = BuildPlacement(results, domainPlacementOrder);

            // Award placement crystals by domain place (1st = PointsByPlace[0], …, last = 0) + history.
            for (int place = 0; place < ordered.Count; place++)
            {
                var standing = FindOrCreate(ordered[place]);
                standing.TotalPoints += PointsForPlacement(place + 1, ordered.Count);
                standing.Placements.Add(place + 1);
            }

            GamesPlayed++;

            // Per-round history snapshot - survives the per-scene reset so the Maelstrom hub/summary
            // (a UI-only scene where gameData.Players/Results are already cleared) can render the full
            // roster and per-round cards. Falls back to building from `results` alone when the caller
            // supplies no snapshots, so history is always recorded (incl. from edit-mode tests).
            History.Add(new MaelstromRoundRecord
            {
                RoundNumber = GamesPlayed,
                ModeDisplayName = modeDisplayName ?? string.Empty,
                Intensity = intensity,
                DomainOrder = new List<Domains>(ordered),
                Players = playerSnapshots ?? BuildSnapshotsFromResults(results),
            });

            OnGameResultRecorded.Raise();
            OnStandingsChanged.Raise();
        }

        /// <summary>
        /// Builds bare per-player snapshots from ranked <paramref name="results"/> alone (no avatar/AI
        /// metadata). Used as the fallback when <see cref="RecordResults"/> is called without an
        /// enriched snapshot list (e.g. edit-mode tests).
        /// </summary>
        static List<MaelstromPlayerSnapshot> BuildSnapshotsFromResults(IReadOnlyList<ScoreResult> results)
        {
            var list = new List<MaelstromPlayerSnapshot>(results.Count);
            for (int i = 0; i < results.Count; i++)
            {
                var r = results[i];
                list.Add(new MaelstromPlayerSnapshot
                {
                    Name = r.Name,
                    Domain = r.Domain,
                    Rank = r.Rank,
                    ScoreText = r.ScoreText,
                    Secondary = r.Secondary,
                    AvatarId = -1,
                    IsAI = false,
                });
            }
            return list;
        }

        /// <summary>
        /// Resolves the per-domain finishing order for one game: the caller-supplied authoritative
        /// order (team-total placement from the mode rule) sanitized against <paramref name="results"/>,
        /// falling back to <see cref="GetDomainPlacementOrder"/> when none is supplied. Sanitizing
        /// keeps the fold robust to a stale/foreign order: only domains that actually fielded a
        /// player stay, and any result-domain the order missed is appended (in fallback order) so
        /// no team is ever dropped from the standings.
        /// </summary>
        List<Domains> BuildPlacement(IReadOnlyList<ScoreResult> results, IReadOnlyList<Domains> supplied)
        {
            var fallback = GetDomainPlacementOrder(results);
            if (supplied == null || supplied.Count == 0) return fallback;

            var ordered = new List<Domains>(fallback.Count);
            for (int i = 0; i < supplied.Count; i++)
                if (fallback.Contains(supplied[i]) && !ordered.Contains(supplied[i]))
                    ordered.Add(supplied[i]);

            for (int i = 0; i < fallback.Count; i++)
                if (!ordered.Contains(fallback[i]))
                    ordered.Add(fallback[i]);

            return ordered;
        }

        /// <summary>
        /// FALLBACK ordering of the active domains from one game's ranked, per-player
        /// <paramref name="results"/> alone: a domain's place = the best (lowest) player
        /// <see cref="ScoreResult.Rank"/>; domains are sorted by that ascending, ties broken by enum
        /// order (Jade→Ruby→Gold) so every peer agrees. Element 0 is 1st place. Used when no
        /// authoritative team-total order is supplied (edit-mode tests / legacy callers) - the live
        /// game path passes <c>ScoringRuleSO.ResolvePlacementOrder</c> instead, because best player
        /// rank can misplace teams in modes whose results rank individuals (a losing team's player
        /// tying the top score outplaced the team that actually won).
        /// </summary>
        public List<Domains> GetDomainPlacementOrder(IReadOnlyList<ScoreResult> results)
        {
            var ordered = new List<Domains>();
            if (results == null || results.Count == 0) return ordered;

            // Each domain's place = the best (lowest) Rank among its players.
            var bestRankByDomain = new Dictionary<Domains, int>();
            for (int i = 0; i < results.Count; i++)
            {
                var r = results[i];
                if (!bestRankByDomain.TryGetValue(r.Domain, out var best) || r.Rank < best)
                    bestRankByDomain[r.Domain] = r.Rank;
            }

            ordered.AddRange(bestRankByDomain.Keys);
            ordered.Sort((a, b) =>
            {
                int byRank = bestRankByDomain[a].CompareTo(bestRankByDomain[b]);
                return byRank != 0 ? byRank : ((int)a).CompareTo((int)b);
            });
            return ordered;
        }

        /// <summary>
        /// The placement crystals a domain earns from one game's ranked <paramref name="results"/> -
        /// i.e. its per-game <c>{2,1,0}</c> via <see cref="PointsByPlace"/> (last place always 0,
        /// see <see cref="PointsForPlacement"/>). Returns 0 if the domain did not play. Computed
        /// straight from <paramref name="results"/> (no dependency on <see cref="RecordResults"/>
        /// having run first), so the Scoreboard can read the local player's per-game reward
        /// regardless of event ordering. Pass <paramref name="domainPlacementOrder"/> (the mode
        /// rule's team-total placement) whenever available so the reward matches the standings fold.
        /// </summary>
        public int CrystalsForDomain(IReadOnlyList<ScoreResult> results, Domains domain,
                                     IReadOnlyList<Domains> domainPlacementOrder = null)
        {
            if (results == null || results.Count == 0) return 0;
            var ordered = BuildPlacement(results, domainPlacementOrder);
            int idx = ordered.IndexOf(domain);
            return idx >= 0 ? PointsForPlacement(idx + 1, ordered.Count) : 0;
        }

        /// <summary>
        /// Standings sorted best-first: highest total points, tie-broken by best single
        /// placement (lower place number wins), then by domain enum order (Jade→Ruby→Gold)
        /// for cross-peer determinism.
        /// </summary>
        public List<MaelstromDomainStanding> BuildSortedStandings()
        {
            var sorted = new List<MaelstromDomainStanding>(Standings);
            sorted.Sort((a, b) =>
            {
                int byPoints = b.TotalPoints.CompareTo(a.TotalPoints);
                if (byPoints != 0) return byPoints;

                int byBest = a.BestPlacement.CompareTo(b.BestPlacement);
                if (byBest != 0) return byBest;

                return ((int)a.Domain).CompareTo((int)b.Domain);
            });
            return sorted;
        }

        MaelstromDomainStanding FindOrCreate(Domains domain)
        {
            for (int i = 0; i < Standings.Count; i++)
                if (Standings[i].Domain == domain)
                    return Standings[i];

            var created = new MaelstromDomainStanding { Domain = domain };
            Standings.Add(created);
            return created;
        }
    }
}
