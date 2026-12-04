namespace CosmicShore.Core
{
    /// <summary>
    /// Single source of truth for all UGS Cloud Save keys and analytics event names.
    /// Each key maps to one ICloudDataRepository in the UGSDataService.
    /// </summary>
    public static class UGSKeys
    {
        // ── Cloud Save ──
        // Naming standard: SCREAMING_SNAKE_CASE keys, PascalCase JSON fields, epoch-ms UTC
        // timestamps, "{Mode}:{Intensity}" composite dictionary keys, and a SchemaVersion on
        // every root model. See Docs/Analytics/DATA_ARCHITECTURE.md §2.
        //
        // VESSEL_STATS was merged into HANGAR_DATA (one record per vessel) and
        // PLAYER_STATS_PROFILE became MODE_STATS (one uniform record per mode:intensity).
        //
        // AI training data (HumanFlightRecorder flights): read Docs/AI_SYSTEM/AI_DATA_IN_UGS.md before adding a key for
        // it. Keep it whole (lossless compression only) and check with Yash or Garrett first.
        //
        // Reserved, NO WRITER on this build (Backend Codex 2026-11-29; kept for the systems that will own them):
        // CAPTAIN_PROGRESS (its repository is never constructed), TRAINING_PROGRESS, EPISODE_PROGRESS, LOADOUT_DATA,
        // QUEST_GRAPH_PROGRESS. A key here is not proof the data reaches the cloud: check UGSDataService for a repository
        // that loads AND saves it. GAME_MODE_PROGRESSION and DRILL_PROGRESS write only once ProgressionBackendGate is on.
        public const string PlayerProfile         = "PLAYER_PROFILE";
        public const string ModeStats             = "MODE_STATS";
        public const string GameModeProgression   = "GAME_MODE_PROGRESSION";
        public const string HangarData            = "HANGAR_DATA";
        public const string CaptainProgress       = "CAPTAIN_PROGRESS";
        public const string TrainingProgress      = "TRAINING_PROGRESS";
        public const string WeeklyChallenge        = "WEEKLY_CHALLENGE";
        public const string EpisodeProgress       = "EPISODE_PROGRESS";
        public const string PlayerSettings        = "PLAYER_SETTINGS";
        public const string Squad                 = "SQUAD_DATA";
        /// <summary>PUBLIC player data: the squads a player made and the seats they hold in friends' (SquadDirectory).</summary>
        public const string SquadsPublic          = "SQUADS_PUBLIC";
        public const string Loadout               = "LOADOUT_DATA";
        /// <summary>The account's unique pilots and artifacts, its captain and Hangar picks (Docs/Pilots/INVENTORY.md §4).</summary>
        public const string Inventory             = "ACCOUNT_INVENTORY";
        public const string QuestGraph            = "QUEST_GRAPH_PROGRESS";
        public const string DrillProgress         = "DRILL_PROGRESS";
        public const string ReplayIndex           = "REPLAY_INDEX";
        /// <summary>A plain copy of the device's galaxy (VoyageStore), newer copy wins (Backend Codex step 11).</summary>
        public const string VoyageState           = "VOYAGE_STATE";
        /// <summary>Painting counters: strokes done and times finished (PaintingProgressStore); the prisms stay local.</summary>
        public const string PaintingProgress      = "PAINTING_PROGRESS";

        // ── Analytics Events ──
        // Every event (and its parameters) must also be declared in the UGS
        // dashboard Event Manager, or the backend silently discards it.

        // Phase 1 - foundation
        public const string EventPlayAgain     = "play_again_pressed";
        public const string EventGameStarted   = "game_started";
        public const string EventGameCompleted = "game_completed";
        public const string EventSessionEnded  = "session_ended";
        public const string EventUiAction      = "ui_action";

        // Phase 2 - activation
        public const string EventGameFirstLaunched = "game_first_launched";
        public const string EventMenuReady         = "menu_ready";
        public const string EventFreestyleEntered  = "freestyle_entered";
        public const string EventModeUnlocked      = "mode_unlocked";
        public const string EventIntensityUnlocked = "intensity_unlocked";
        public const string EventSettingChanged    = "setting_changed";
        public const string EventFtueStepCompleted  = "ftue_step_completed";
        public const string EventFtuePhaseCompleted = "ftue_phase_completed";
        public const string EventFtueCompleted      = "ftue_completed";

        // Phase 2 - Freestyle (the Toybox). Froglet Analytics ONLY (2026-11-06): both events are
        // "sinks": ["froglet"] in Docs/Analytics/EVENT_SCHEMA.json, and UgsAnalyticsSink drops them,
        // so UGS needs no Event Manager row for either.
        public const string EventFreestyleEnded         = "freestyle_ended";
        public const string EventFreestyleVesselChanged = "freestyle_vessel_changed";

        // Phase 2 - economy
        public const string EventCrystalsEarned        = "crystals_earned";
        public const string EventCrystalsSpent         = "crystals_spent";
        public const string EventCrystalSpendBlocked   = "crystal_spend_blocked";
        public const string EventVesselUnlocked        = "vessel_unlocked";
        public const string EventCrystalBalanceSnapshot = "crystal_balance_snapshot";

        // Phase 2 - social
        public const string EventFriendRequestSent     = "friend_request_sent";
        public const string EventFriendRequestReceived = "friend_request_received";
        public const string EventFriendAdded           = "friend_added";
        public const string EventPartyInviteSent       = "party_invite_sent";
        public const string EventPartyInviteReceived   = "party_invite_received";
        public const string EventPartyJoined           = "party_joined";
        public const string EventMinigameFavorited     = "minigame_favorited";
        public const string EventShareTriggered        = "share_triggered";

        // Phase 2 - retention
        public const string EventQuestCompleted   = "quest_completed";
        public const string EventRepeatedGameFail = "repeated_game_fail";

        // Phase 3 - observability
        public const string EventCloudSaveFailed = "cloud_save_failed";

        // ── Analytics parameters added 2026-11-06 ──
        // The Froglet-only ones (element, element_secondary on game_started / game_completed,
        // vessel_class on freestyle_entered) are stripped by UgsAnalyticsSink before UGS sees them.
        public const string ParamElement            = "element";
        public const string ParamElementSecondary   = "element_secondary";
        public const string ParamVesselClass        = "vessel_class";
        public const string ParamFromVesselClass    = "from_vessel_class";
        public const string ParamVesselsFlown       = "vessels_flown";
        public const string ParamSeconds            = "seconds";
        public const string ParamSecondsInFreestyle = "seconds_in_freestyle";
        public const string ParamSecondsSinceLaunch = "seconds_since_launch";

        // ── Analytics parameters added 2026-11-07: the match setup on game_started ──
        // From the LOCAL player's side (AnalyticsServiceFacade.DomainComposition), so the Overview
        // can split solo / co-op / competitive / teams vs AI. Froglet-only: UgsAnalyticsSink strips all five.
        public const string ParamDomain               = "domain";
        public const string ParamHumansOnMyDomain     = "humans_on_my_domain";
        public const string ParamHumansOnOtherDomains = "humans_on_other_domains";
        public const string ParamAiOnMyDomain         = "ai_on_my_domain";
        public const string ParamAiOnOtherDomains     = "ai_on_other_domains";

        // ── 2026-11-07, round 3: sessions, balance, quits, invites, errors ──
        // Every event and parameter below is Froglet Analytics ONLY ("sinks": ["froglet"] in
        // Docs/Analytics/EVENT_SCHEMA.json): UgsAnalyticsSink drops the three events and strips the
        // parameters, so UGS needs no Event Manager row for any of them.
        public const string EventSessionStarted   = "session_started";
        public const string EventMatchAbandoned   = "match_abandoned";
        public const string EventClientException  = "client_exception";

        // ── 2026-12-02: signed_in (Froglet Analytics only, the console's Sign-ins page) ──
        public const string EventSignedIn         = "signed_in";
        public const string ParamProvider         = "provider";
        public const string ParamAccountType      = "account_type";
        public const string ParamHow              = "how";

        // session_started / session_ended
        public const string ParamSessionId        = "session_id";
        public const string ParamLaunchKind       = "launch_kind";
        public const string ParamSessionSeconds   = "session_seconds";

        // game_completed (match_abandoned carries ai_difficulty too)
        public const string ParamScore            = "score";
        public const string ParamPlacement        = "placement";
        public const string ParamPlayersInMatch   = "players_in_match";
        public const string ParamAiDifficulty     = "ai_difficulty";
        public const string ParamBehindBy         = "behind_by";

        // match_abandoned
        public const string ParamElapsedSeconds   = "elapsed_seconds";
        public const string ParamFlightTimeSeconds = "flight_time_seconds";
        public const string ParamReason           = "reason";
        public const string ParamScoreAtQuit      = "score_at_quit";
        public const string ParamPlacementAtQuit  = "placement_at_quit";

        // party_invite_sent / party_invite_received / party_joined
        public const string ParamInviteId         = "invite_id";
        public const string ParamInviterId        = "inviter_id";

        // client_exception
        public const string ParamExceptionType    = "exception_type";
        public const string ParamTopFrame         = "top_frame";
        public const string ParamScene            = "scene";
        public const string ParamMessageHash      = "message_hash";
        public const string ParamCount            = "count";
    }
}
