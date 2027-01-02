# Scene & Game Mode Reference

Comprehensive documentation of all Unity scenes, game modes, and their related systems in Cosmic Shore. Last updated June 2026.

---

## Naming: "Lava Lamp" and "Freestyle" are the same thing

The open-ended flying experience hosted in **Menu_Main** has two names depending on
perspective: when you are *viewing* it from the menu (autopilot vessels drifting behind
the UI) it is called the **lava lamp**; when you are *playing* it (tap the crystal,
take control) it is called **freestyle**. One system, two names — there is no separate
freestyle game.

A standalone arcade game called "Freestyle" (`GameModes.Freestyle = 7`,
`MinigameFreestyle.unity`, `SinglePlayerFreestyleController`) used to exist. It was a
vestige of the pre-lava-lamp era and has been removed — do not reintroduce it. Its
scored shape-drawing flow was **deleted 2026-08-25** (`ShapeDrawingManager` C15 —
unreachable after the scene went; migrating it would have shipped an untested clock
path). Recover from git if a scored minigame is wanted. `SegmentSpawner` + spawnable
shapes + `ShapeDefinition` remain (SkimRace live; painting toy is the successor).
Its multiplayer sibling, `MultiplayerFreestyle (28)` (`MinigameFreestyleMultiplayer_Gameplay.unity`,
`MultiplayerFreestyleController`, card `ArcadeGameMultiplayerFreestyle.asset`), was the prototype
that grew into the Menu_Main lava lamp, freestyle, toybox and lobby. It was **removed 2026-10-08**
with its scene, controller, card and mode preview; ID 28 stays reserved. Do not reintroduce it.
`OnlineDuelForTheCell (29)` (`MinigameDuelForCellMultiplayer_Gameplay.unity`, card
`ArcadeGameOnlineDuelForTheCell.asset`) followed the same day: Brood Rush replaced it. Its controller
stays reserved; `OnlineDuelForTheCellController` was on no scene and was retired 2026-10-25 (`Docs/Reports/DEAD_CODE_M8.md`). ID 29 stays reserved.

**2026-10-13:** the 2v2 CoOp vs AI (30) and CoOp Wildlife Blitz (32) scenes were dropped from the build
list, and their cards plus the 21 legacy cards that named no existing scene were moved to
`_SO_Assets/Games/_Archive/` (guids kept, so the class and training assets that point at them still
resolve). IDs 30 and 32 stay in the enum and no menu reaches them; `TrainingAutoLauncher` still names both, so an AI-training run pointed at either now fails to load its scene (follow-up).

---

## Scene Inventory

### Core Application Scenes

| Scene | Build Order | Path | Purpose |
|---|---|---|---|
| **Bootstrap** | 0 (must be first) | `_Scenes/Bootstrap.unity` | App entry point: DI registration, platform config, auth start, splash |
| **Authentication** | 1 | `_Scenes/Authentication.unity` | Auth UI, cached session check, NetworkManager host start |
| **Menu_Main** | 2 | `_Scenes/Menu_Main.unity` | Main menu with networked autopilot vessel, screen navigation |
| **SplashScreen** | — | `_Scenes/SplashScreen.unity` | Optional splash screen (`SplashToAuthFlow`, which routed it, was on no scene and was retired 2026-10-25) |

### Single-Player Game Scenes

| Scene | Path | Game Mode | Controller |
|---|---|---|---|
| ~~MinigameDuelForTheCell~~ | retired 2026-09 | `DuelForTheCell (8)` | replaced by `MinigameDuelForCellMultiplayer_Gameplay`, itself retired 2026-10 (Brood Rush replaced the duel) |
| ~~MinigameWildlifeBlitz~~ | retired 2026-09 | `WildlifeBlitz (26)` | scene deleted; its co-op successor `MinigameWildlifeBlitzMultuplayerCoOp` was itself deleted 2026-10 (BH-5.7) |

### Multiplayer Game Scenes

| Scene | Path | Game Mode | Controller |
|---|---|---|---|
| **MinigameSkimRace** | `_Scenes/Multiplayer Scenes/` | `SkimRace (33)` | `SkimRaceController` |
| **MinigameScurryMultiplayer_Gameplay** | `_Scenes/Multiplayer Scenes/` | `Scurry (35)` | `ScurryController` |
| **MinigameJoust_Gameplay** | `_Scenes/Multiplayer Scenes/` | `Joust (34)` | `JoustController` |
| ~~MinigameWildlifeBlitzMultuplayerCoOp~~ | deleted 2026-10 (BH-5.5 unlisted it, BH-5.7 deleted scene + controller; bleeding-edge separately took it out of the build 2026-10-13, Garrett's call, DESIGN_CALLS 12.3) | `CoOpWildlifeBlitz (32)` | *(controller deleted; its card is archived in `_SO_Assets/Games/_Archive/`)* |
| **MinigameAstroLeague** | `_Scenes/Multiplayer Scenes/` | `AstroLeague (37)` | `AstroLeagueController` |
| **MinigameBroodRush** | `_Scenes/Multiplayer Scenes/` | `BroodRush (38)` | `BroodRushController` |
| **MinigameHotseat** | `_Scenes/Multiplayer Scenes/` | `Hotseat (130)` | `HotseatController` |
| **MinigameRampage** | `_Scenes/Multiplayer Scenes/` | `Rampage (2)` | `RampageController` |
| **MinigameCleave** | `_Scenes/Multiplayer Scenes/` | `Cleave (39)` | `CleaveController` |
| **MinigameWildlifeLiberation** | `_Scenes/Multiplayer Scenes/` | `WildlifeLiberation (40)` | `WildlifeLiberationController` |
| **MinigameDogFight** | `_Scenes/Multiplayer Scenes/` | `DogFight (41)` | `DogFightController` |
| **MinigameBends** | `_Scenes/Multiplayer Scenes/` | `Bends (42)` | `BendsController` |
| **MinigameScarabScramble** | `_Scenes/Multiplayer Scenes/` | `ScarabScramble (43)` | `ScarabScrambleController` |
| **MinigameSalvo** | `_Scenes/Multiplayer Scenes/` | `Salvo (44)` | `SalvoController` |
| **MinigameSwitchback** | `_Scenes/Multiplayer Scenes/` | `Switchback (45)` | `SwitchbackController` |
| **MinigameHijack** | `_Scenes/Multiplayer Scenes/` | `Hijack (46)` | `HijackController` |
| **MinigameRailrush** | `_Scenes/Multiplayer Scenes/` | `Railrush (124)` | `RailrushController` |
| **MinigameMarionette** | `_Scenes/Multiplayer Scenes/` | `Marionette (126)` | `MarionetteController` |
| **MinigameGorge** | `_Scenes/Multiplayer Scenes/` | `Gorge (127)` | `GorgeController` |
| **MinigameTollway** | `_Scenes/Multiplayer Scenes/` | `Tollway (48)` | `TollwayController` |
| **MinigameWreckingBall** | `_Scenes/Multiplayer Scenes/` | `WreckingBall (54)` | `WreckingBallController` |
| **MinigameUndertow** | `_Scenes/Multiplayer Scenes/` | `Undertow (55)` | `UndertowController` |
| **MinigameHeadlong** | `_Scenes/Multiplayer Scenes/` | `Headlong (49)` | `HeadlongController` |
| **MinigameBreakwater** | `_Scenes/Multiplayer Scenes/` | `Breakwater (50)` | `BreakwaterController` |
| **MinigameSkein** | `_Scenes/Multiplayer Scenes/` | `Skein (51)` | `SkeinController` |
| **MinigameBloomrush** | `_Scenes/Multiplayer Scenes/` | `Bloomrush (52)` | `BloomrushController` |
| **MinigameRedline** | `_Scenes/Multiplayer Scenes/` | `Redline (53)` | `RedlineController` |
| **MinigameGrizzlyCharge** | `_Scenes/Singleplayer Scenes/` | `GrizzlyCharge (62)` | `DogFightController` |
| **MinigameGrizzlyTime** | `_Scenes/Multiplayer Scenes/` | `GrizzlyTime (63)` | `GrizzlyTimeController` |
| **MinigameSlingshot** | `_Scenes/Multiplayer Scenes/` | `Slingshot (64)` | `SlingshotController` |
| **MinigameWarpline** | `_Scenes/Multiplayer Scenes/` | `Warpline (65)` | `WarplineController` |
| **MinigameThresherTime** | `_Scenes/Multiplayer Scenes/` | `ThresherTime (66)` | `ThresherTimeController` |
| **MinigameWrasseRun** | `_Scenes/Multiplayer Scenes/` | `WrasseRun (68)` | `WrasseRunController` |
| **MinigameScarabRally** | `_Scenes/Multiplayer Scenes/` | `ScarabRally (72)` | `ScarabRallyController` |
| **MinigameThornline** | `_Scenes/Multiplayer Scenes/` | `Thornline (79)` | `ThornlineController` |
| **MinigameDecoyRun** | `_Scenes/Multiplayer Scenes/` | `DecoyRun (80)` | `DecoyRunController` |
| **MinigamePerchRun** | `_Scenes/Multiplayer Scenes/` | `PerchRun (81)` | `PerchRunController` |
| **MinigameSlipLine** | `_Scenes/Multiplayer Scenes/` | `SlipLine (82)` | `SlipLineController` |
| **MinigameBreach** | `_Scenes/Multiplayer Scenes/` | `Breach (83)` | `BreachController` |
| **MinigameSerpentTime** | `_Scenes/Multiplayer Scenes/` | `SerpentTime (73)` | `SerpentTimeController` |
| **MinigameBrittleStarTime** | `_Scenes/Multiplayer Scenes/` | `BrittleStarTime (74)` | `BrittleStarTimeController` |
| **MinigameLanternRun** | `_Scenes/Multiplayer Scenes/` | `Lantern Run (75)` | `LanternRunController` |
| **MinigameRegatta** | `_Scenes/Multiplayer Scenes/` | `Regatta (56)` | `RegattaController` |
| **MinigameBroadside** | `_Scenes/Multiplayer Scenes/` | `Broadside (57)` | `BroadsideController` |
| **MinigameWaystation** | `_Scenes/Multiplayer Scenes/` | `Waystation (58)` | `WaystationController` |
| **MinigameDustup** | `_Scenes/Multiplayer Scenes/` | `Dustup (59)` | `DustupController` |
| **MinigameSerpentHood** | `_Scenes/Multiplayer Scenes/` | `SerpentHood (77)` | `SerpentHoodController` |
| **MinigameJackstraw** | `_Scenes/Multiplayer Scenes/` | `Jackstraw (85)` | `JackstrawController` |
| **MinigameBullrush** | `_Scenes/Multiplayer Scenes/` | `Bullrush (121)` | `BullrushController` |
| **MinigameWindrow** | `_Scenes/Multiplayer Scenes/` | `Windrow (122)` | `WindrowController` |
| **MinigameLandslide** | `_Scenes/Multiplayer Scenes/` | `Landslide (123)` | `LandslideController` |
| **MinigameFlatline** | `_Scenes/Multiplayer Scenes/` | `Flatline (84)` | `FlatlineController` |
| **MinigameKelpwood** | `_Scenes/Multiplayer Scenes/` | `Kelpwood (86)` | `KelpwoodController` |
| **MinigameCorona** | `_Scenes/Multiplayer Scenes/` | `Corona (87)` | `CoronaController` |
| **MinigameStandoff** | `_Scenes/Multiplayer Scenes/` | `Standoff (125)` | `StandoffController` |
| **MinigameHarvest** | `_Scenes/Multiplayer Scenes/` | `Harvest (88)` | `HarvestController` |
| **MinigameGlasshouse** | `_Scenes/Multiplayer Scenes/` | `Glasshouse (89)` | `GlasshouseController` |
| **MinigameChum** | `_Scenes/Multiplayer Scenes/` | `Chum (91)` | `ChumController` |
| **MinigameStarweave** | `_Scenes/Multiplayer Scenes/` | `Starweave (92)` | `StarweaveController` |
| **MinigameHaul** | `_Scenes/Multiplayer Scenes/` | `Haul (93)` | `HaulController` |
| **MinigameHedgerow** | `_Scenes/Multiplayer Scenes/` | `Hedgerow (94)` | `HedgerowController` |
| **MinigameLongshot** | `_Scenes/Multiplayer Scenes/` | `Longshot (95)` | `LongshotController` |
| **MinigameShatterplane** | `_Scenes/Multiplayer Scenes/` | `Shatterplane (90)` | `ShatterplaneController` |
| **MinigamePodHunt** | `_Scenes/Multiplayer Scenes/` | `PodHunt (99)` | `PodHuntController` |
| **MinigameIceShelf** | `_Scenes/Multiplayer Scenes/` | `IceShelf (100)` | `IceShelfController` |
| **MinigameDepthCharge** | `_Scenes/Multiplayer Scenes/` | `DepthCharge (101)` | `DepthChargeController` |
| **MinigameLarder** | `_Scenes/Multiplayer Scenes/` | `Larder (102)` | `LarderController` |
| **MinigameThornbush** | `_Scenes/Multiplayer Scenes/` | `Thornbush (103)` | `ThornbushController` |
| **MinigameLancefall** | `_Scenes/Multiplayer Scenes/` | `Lancefall (104)` | `LancefallController` |
| **MinigameFlitstrike** | `_Scenes/Multiplayer Scenes/` | `Flitstrike (108)` | `FlitstrikeController` |
| **MinigameHoneycomb** | `_Scenes/Multiplayer Scenes/` | `Honeycomb (109)` | `HoneycombController` |
| **MinigameWoodpecker** | `_Scenes/Multiplayer Scenes/` | `Woodpecker (110)` | `WoodpeckerController` |
| **MinigameStingherd** | `_Scenes/Multiplayer Scenes/` | `Stingherd (117)` | `StingherdController` |
| **MinigameTrawl** | `_Scenes/Multiplayer Scenes/` | `Trawl (118)` | `TrawlController` |
| **MinigameSentry** | `_Scenes/Multiplayer Scenes/` | `Sentry (105)` | `SentryController` |
| **MinigameWarren** | `_Scenes/Multiplayer Scenes/` | `Warren (106)` | `WarrenController` |
| **MinigameCaveIn** | `_Scenes/Multiplayer Scenes/` | `CaveIn (107)` | `CaveInController` |
| **MinigameCleanerRam** | `_Scenes/Multiplayer Scenes/` | `CleanerRam (111)` | `CleanerRamController` |
| **MinigameReefbuild** | `_Scenes/Multiplayer Scenes/` | `Reefbuild (112)` | `ReefbuildController` |
| **MinigameBlastline** | `_Scenes/Multiplayer Scenes/` | `Blastline (113)` | `BlastlineController` |
| **MinigameSnap** | `_Scenes/Multiplayer Scenes/` | `Snap (114)` | `SnapController` |
| **MinigameDenBuilder** | `_Scenes/Multiplayer Scenes/` | `DenBuilder (115)` | `DenBuilderController` |
| **MinigameRiptide** | `_Scenes/Multiplayer Scenes/` | `Riptide (116)` | `RiptideController` |
| **MinigameTapestry** | `_Scenes/Multiplayer Scenes/` | `Tapestry (60)` | `TapestryController` |
| **MinigameShockfront** | `_Scenes/Multiplayer Scenes/` | `Shockfront (119)` | `ShockfrontController` |
| **MinigameFulmen** | `_Scenes/Multiplayer Scenes/` | `Fulmen (120)` | `FulmenController` |
| **MinigameSirocco** | `_Scenes/Multiplayer Scenes/` | `Sirocco (61)` | `SiroccoController` |
| **MinigameTandava** | `_Scenes/Multiplayer Scenes/` | `Tandava (69)` | `TandavaController` |
| **ArcadeGameMultiplayer2v2CoOpVsAI** | `_Scenes/Multiplayer Scenes/` | `Multiplayer2v2CoOpVsAI (30)` | Variant of domain games controller. **Out of the build since 2026-10-13** (Garrett's call, DESIGN_CALLS 12.3): the scene stays on disk, its entry is gone from `EditorBuildSettings.asset` and its card is in `_SO_Assets/Games/_Archive/`. |
| **MinigameMaelstromMultuplayer** | `_Scenes/Multiplayer Scenes/` | Maelstrom variant | Multi-round tournament format |

### Tool & Test Scenes

| Scene | Path | Purpose |
|---|---|---|
| **Recording Studio** | `_Scenes/Tools/` | Asset recording/capture |
| **MattsRecording Studio** | `_Scenes/Tools/` | Variant recording studio |
| **PhotoBooth** | `_Scenes/Tools/` | Screenshot/photo capture |
| **AudioTestSandbox** | `_Scenes/Game_TestDesign/` | Audio system testing |

---

## Scene Flow

```
Bootstrap (build index 0)
  │
  ├─ AppManager [DefaultExecutionOrder(-100)]
  │   ├─ DontDestroyOnLoad, platform config, DI registration
  │   ├─ ApplicationStateMachine → Bootstrapping
  │   ├─ StartAuthentication() (fire-and-forget)
  │   └─ RunBootstrapAsync()
  │       ├─ Minimum splash duration
  │       ├─ ApplicationStateMachine → Authenticating
  │       └─ Load Authentication scene
  │
  ▼
Authentication Scene
  │
  ├─ Check cached session → skip if already signed in
  ├─ No saved session: the sign-in window (username, or Play as guest); offline start when there is no network
  ├─ Wait for PlayerDataService initialization
  ├─ Username setup if needed
  ├─ ApplicationStateMachine → MainMenu
  ├─ Ensure NetworkManager host started
  └─ Load Menu_Main as networked scene
  │
  ▼
Menu_Main Scene (networked)
  │
  ├─ MainMenuController configures game data
  ├─ DomainAssigner.Initialize()
  ├─ MenuServerPlayerVesselInitializer spawns autopilot vessels
  ├─ Menu sub-state: None → Initializing → Ready ↔ Freestyle
  │
  ├─ [Player selects game from Arcade screen]
  │   └─ ArcadeGameConfigureModal → configure intensity/players/vessel
  │       └─ OnStartGameClicked() → gameData.InvokeGameLaunch()
  │
  ▼
SceneLoader.LaunchGame()  [MonoBehaviour, Bootstrap DontDestroyOnLoad]
  │
  ├─ ApplicationStateMachine → LoadingGame
  ├─ SetFadeImmediate(1f) — black screen
  ├─ gameData.ResetRuntimeData()
  └─ Load game scene (network or local)
  │
  ▼
Game Scene (e.g., MinigameSkimRace)
  │
  ├─ MultiplayerMiniGameControllerBase.OnNetworkSpawn()
  │   └─ [Server] SyncGameConfigToClients_ClientRpc — syncs game config to clients
  ├─ Controller.OnNetworkSpawn() / Start()
  ├─ InitializeGame() → spawn players + vessels
  ├─ ApplicationStateMachine → InGame
  ├─ SetupNewRound() → show Ready button
  ├─ Gameplay loop (turns, rounds)
  ├─ EndGame() → ApplicationStateMachine → GameOver
  └─ Replay or ReturnToMainMenu
```

---

## Core Application Scenes — Detailed

### Bootstrap Scene

**File**: `Assets/_Scenes/Bootstrap.unity`
**Controller**: `AppManager` (`Assets/_Scripts/System/AppManager.cs`)
**See also**: `Assets/_Scripts/System/Bootstrap/BOOTSTRAP_AUDIT.md`

The Bootstrap scene is always build index 0. It initializes the application platform, registers all Reflex DI bindings, starts authentication, and transitions to the Authentication scene.

**Key GameObjects**: AppManager, SceneTransitionManager, AudioSystem, GameSetting, ThemeManager, CameraManager, CaptainManager, PrismPools, SceneLoader

**Persistent managers** (marked `DontDestroyOnLoad`): AppManager, SceneTransitionManager, AudioSystem, GameSetting, ThemeManager, CameraManager, CaptainManager, SceneLoader, and party services (HostConnectionService, PartyInviteController, FriendsInitializer).

### Authentication Scene

**File**: `Assets/_Scenes/Authentication.unity`
**Controller**: `AuthenticationSceneController` (`Assets/_Scripts/System/AuthenticationSceneController.cs`)

Handles UGS authentication with auto-skip for cached sessions. Timeouts: cached auth (3s), player data (5s), safety (10s), network host (3s).

**Flow**:
1. Already signed in? → HandlePostAuthFlow → Menu_Main
2. Try cached sign-in → success? → Menu_Main
3. Show auth panel (guest login button)
4. Wait for PlayerDataService initialization
5. Username setup if needed
6. Ensure NetworkManager host is running
7. Navigate to Menu_Main via Netcode scene management

### Menu_Main Scene

**File**: `Assets/_Scenes/Menu_Main.unity`
**Controller**: `MainMenuController` (`Assets/_Scripts/System/MainMenuController.cs`)
**See also**: CLAUDE.md sections on Menu Screen Navigation, Lava-Lamp Mode, Party/Invite Lobby System

The main menu runs as a networked scene. A vessel flies on autopilot in the background. The player navigates between screens (Store, Ark/Arcade, Home, Port/Leaderboards, Hangar) via `ScreenSwitcher`.

**Sub-state machine** (`MainMenuState`):
```
None(0) → Initializing(1) → Ready(2) ⇄ Freestyle(4)
                               │            │
                               ▼            ▼
                          LaunchingGame(3) ←─┘
```

**Key systems in Menu_Main**:
- `MenuServerPlayerVesselInitializer` — spawns autopilot vessel for menu background
- `MenuCrystalClickHandler` — toggles between autopilot and freestyle control
- `VesselChangerToy` — the ONLY vessel swap surface (fly the toy, or open it in the menu Toy Box)
- `ScreenSwitcher` — horizontal sliding panel navigation
- `ArcadeLobbyList` / `FriendsListPanel` — party + social (invite) UI
- `MenuMiniGameHUD` — freestyle HUD with vessel change trigger
- Game UI container with `CanvasGroup` for freestyle fade in/out

---

## Game Mode Controller Hierarchy

```
MiniGameControllerBase (abstract, NetworkBehaviour)
│   Template Method: rounds → turns → countdown → gameplay → end
│   Properties: numberOfRounds, numberOfTurnsPerRound, UseGolfRules, HasEndGame
│
├── SinglePlayerMiniGameControllerBase (abstract)
│   │   Start(): subscribe to SOAP events, InitializeGame(), InvokeClientReady()
│   │
│   └── SinglePlayerWildlifeBlitzController — blitz scoring with wildlife turn monitor
│
└── MultiplayerMiniGameControllerBase (abstract, NetworkBehaviour)
    │   OnNetworkSpawn(): server-authoritative setup + InitDelayMs (1000ms)
    │   Server-driven turn/round/game flow via ClientRpc synchronization
    │   Replay + Rematch systems via ServerRpc/ClientRpc
    │
    │
    └── MultiplayerDomainGamesController
        │   Ready synchronization: all players must click Ready before countdown
        │   Domain (team) stat calculation on game end
        │   Player disconnect handling via session events
        │
        ├── SkimRaceController              — deterministic track, crystal race, golf scoring
        ├── JoustController      — collision tracking, server-authoritative winner, golf scoring
        ├── ScurryController — minimal subclass (1 round, 1 turn)
        ├── AstroLeagueController             — hypersea soccer, server-simulated ball, golden goal
        ├── BroodRushController             — nucleus-control fauna-wave race, brood scoring
        ├── HotseatController               — party game: nearest the one nucleus's centre scores (HOTSEAT.md)
        └── RampageController                 — destruction race (Scurry's destructive analog), prisms-destroyed scoring
```

---

## Game Modes — Complete Reference

### GameModes Enum (`Assets/_Scripts/Data/Enums/GameModes.cs`)

| ID | Mode | Category | Has Scene | Has Controller |
|---|---|---|---|---|
| 0 | `Random` | Meta | — | — |
| 1 | `Elimination` | SP Arcade | Shared | Scene-configured |
| 2 | `Rampage` | MP | MinigameRampage | `RampageController` (repurposed from legacy SP arcade; destruction race — see `RAMPAGE.md`) |
| 3 | `DolphinDarts` | SP Arcade | Shared | Scene-configured |
| 4 | `ShootingGallery` | SP Arcade | Shared | Scene-configured |
| 5 | `BlockBandit` | SP Arcade | Shared | Scene-configured |
| 6 | `RiskyDriftness` | SP Arcade | Shared | Scene-configured |
| 8 | `DuelForTheCell` | SP Competitive | *(scene retired 2026-09)* | *(controller deleted)* |
| 9 | `DashNGrab` | SP Arcade | Shared | Scene-configured |
| 10 | `CellularBrawl` | SP Competitive | Shared | Scene-configured |
| 11 | `Denial` | SP Arcade | Shared | Scene-configured |
| 12 | `CatNMouse` | SP Arcade | Shared | Scene-configured |
| 13 | `SlipNStride` | SP Arcade | Shared | *(controller deleted 2026-10, BH-5.6)* |
| 14 | `PumpNDump` | SP Arcade | Shared | Scene-configured |
| 15 | `MasterExploder` | SP Arcade | Shared | Scene-configured |
| 16 | `Soar` | SP Arcade | Shared | Scene-configured |
| 17 | `ObstacleCourse` | SP Arcade | Shared | Scene-configured |
| 18 | `Distraction` | SP Arcade | Shared | Scene-configured |
| 19 | `RhinoRun` | SP Arcade | Shared | Scene-configured |
| 20 | `KickinMass` | SP Arcade | Shared | Scene-configured |
| 21 | `Sidewinder` | SP Arcade | Shared | Scene-configured |
| 22 | `Multipass` | SP Arcade | Shared | Scene-configured |
| 23 | `BotDuel` | SP Competitive | Shared | Scene-configured |
| 24 | `Curvatious` | SP Arcade | Shared | Scene-configured |
| 25 | `MazeRun` | SP Arcade | Shared | Scene-configured |
| 26 | `WildlifeBlitz` | SP Arcade | *(scene retired 2026-09)* | `SinglePlayerWildlifeBlitzController` (BenchmarkStressTest only) |
| 27 | `ProtectMission` | SP Mission | Shared | Scene-configured |
| 28 | *(retired 2026-10: `MultiplayerFreestyle`, reserved)* | | | |
| 29 | *(retired 2026-10: `OnlineDuelForTheCell`, reserved; Brood Rush replaced it)* | | | |
| 30 | `Multiplayer2v2CoOpVsAI` | MP | ArcadeGameMultiplayer2v2CoOpVsAI | Variant |
| 32 | `CoOpWildlifeBlitz` | MP | *(scene deleted 2026-10, BH-5.7)* | *(controller deleted)* |
| 33 | `SkimRace` | MP Racing | MinigameSkimRace | `SkimRaceController` |
| 34 | `Joust` | MP | MinigameJoust_Gameplay | `JoustController` |
| 35 | `Scurry` | MP | MinigameScurryMultiplayer_Gameplay | `ScurryController` |
| 37 | `AstroLeague` | MP | MinigameAstroLeague | `AstroLeagueController` |
| 38 | `BroodRush` | MP | MinigameBroodRush | `BroodRushController` |
| 130 | `Hotseat` | MP | MinigameHotseat | `HotseatController` (Party; three pilots, no teams. See `HOTSEAT.md`) |
| 39 | `Cleave` | MP | MinigameCleave | `CleaveController` (see `CLEAVE.md`) |
| 40 | `WildlifeLiberation` | MP | MinigameWildlifeLiberation | `WildlifeLiberationController` (see `WILDLIFE_LIBERATION.md`) |
| 41 | `DogFight` | MP | MinigameDogFight | `DogFightController` (Sparrow gun duel — see `DOGFIGHT.md`) |
| 42 | `Bends` | MP | MinigameBends | `BendsController` ("The Bends" — Dolphin debuff duel, see `BENDS.md`) |
| 43 | `ScarabScramble` | MP | MinigameScarabScramble | `ScarabScrambleController` (Scarab hoop-court party game — see `SCARABSCRAMBLE.md`) |
| 44 | `Salvo` | MP | MinigameSalvo | `SalvoController` (Sparrow demolition race — see `SALVO.md`) |
| 45 | `Switchback` | MP | MinigameSwitchback | `SwitchbackController` (Dolphin gate race, Blast Run only since 2026-10-29 — see `SWITCHBACK.md`) |
| 46 | `Hijack` | MP | MinigameHijack | `HijackController` (Urchin rail heist — see `HIJACK.md`) |
| 124 | `Railrush` | MP | MinigameRailrush | `RailrushController` (Urchin joust on rails, Hijack's yard — see `RAILRUSH.md`) |
| 126 | `Marionette` | MP | MinigameMarionette | `MarionetteController` (Jewel Wasp Charge, ride a creature into rival hulls, Kelpwood's cells — see `MARIONETTE.md`) |
| 127 | `Gorge` | MP | MinigameGorge | `GorgeController` (Jewel Wasp Space, ride a creature and suck in Chum's reef — see `GORGE.md`) |
| 48 | `Tollway` | MP | MinigameTollway | `TollwayController` (Scarab ring race — see `TOLLWAY.md`) |
| 54 | `WreckingBall` | MP | MinigameWreckingBall | `WreckingBallController` ("Wrecking Ball" — Scarab demolition race, see `WRECKING_BALL.md`) |
| 55 | `Undertow` | MP | MinigameUndertow | `UndertowController` (Scarab cavitation duel — see `UNDERTOW.md`) |
| 49 | `Headlong` | MP | MinigameHeadlong | `HeadlongController` (Rhino circuit race — see `HEADLONG.md`) |
| 50 | `Breakwater` | MP | MinigameBreakwater | `BreakwaterController` (Sparrow station race — see `BREAKWATER.md`) |
| 51 | `Skein` | MP | MinigameSkein | `SkeinController` (Urchin cable race — see `SKEIN.md`) |
| 52 | `Bloomrush` | MP | MinigameBloomrush | `BloomrushController` (Manta bomb-tag party game, 120 s timed, volume-destroyed scoring — see `BLOOMRUSH.md`) |
| 53 | `Redline` | MP | MinigameRedline | `RedlineController` (Manta circuit race — see `REDLINE.md`) |
| 62 | `GrizzlyCharge` | MP | MinigameGrizzlyCharge | `DogFightController` (Grizzly proving ground — a Dog Fight clone in the Boneyard) |
| 63 | `GrizzlyTime` | MP | MinigameGrizzlyTime | `GrizzlyTimeController` (Grizzly bomb-jump circuit race — see `GRIZZLYTIME.md`) |
| 64 | `Slingshot` | MP | MinigameSlingshot | `SlingshotController` (Stoat wormhole-sling circuit race — see `SLINGSHOT.md`) |
| 65 | `Warpline` | MP | MinigameWarpline | `WarplineController` (the Stoat's time race on the field dipole — see `WARPLINE.md`) |
| 66 | `ThresherTime` | MP | MinigameThresherTime | `ThresherTimeController` (Thresher sling circuit race — see `THRESHERTIME.md`) |
| 68 | `WrasseRun` | MP | MinigameWrasseRun | `WrasseRunController` (the Wrasse's kite collects the rings — see `WRASSERUN.md`) |
| 72 | `ScarabRally` | MP | MinigameScarabRally | `ScarabRallyController` (see `SCARABRALLY.md`) |
| 79 | `Thornline` | MP | MinigameThornline | `ThornlineController` (see `THORNLINE.md`) |
| 80 | `DecoyRun` | MP | MinigameDecoyRun | `DecoyRunController` (see `DECOY_RUN.md`) |
| 81 | `PerchRun` | MP | MinigamePerchRun | `PerchRunController` (see `PERCH_RUN.md`) |
| 82 | `SlipLine` | MP | MinigameSlipLine | `SlipLineController` (see `SLIP_LINE.md`) |
| 83 | `Breach` | MP | MinigameBreach | `BreachController` (see `BREACH.md`) |
| 84 | `Flatline` | MP | MinigameFlatline | `FlatlineController` (Brittle Star duel through a scattered field of panes, tunnels and cages, Charge - a round on a rival is 1, a cord Strike 8, the ring 0; first to 90. See `FLATLINE.md`) |
| 73 | `SerpentTime` | MP | MinigameSerpentTime | `SerpentTimeController` (see `SERPENTTIME.md`) |
| 74 | `BrittleStarTime` | MP | MinigameBrittleStarTime | `BrittleStarTimeController` (see `BRITTLESTARTIME.md`) |
| 75 | `LanternRun` | MP | MinigameLanternRun | `LanternRunController` (the Angler's Time race - two regrowing prism mass clusters a leg, one per group; paint, throw, dash through the ring. See `LANTERNRUN.md`) |
| 56 | `Regatta` | MP | MinigameRegatta | `RegattaController` (the ARENA race — every playable hull on a rail circuit; see `REGATTA.md`) |
| 57 | `Broadside` | MP | MinigameBroadside | `BroadsideController` (the ARENA brawl — seven hulls, each with its own weapon, priced per VERB; see `BROADSIDE.md`) |
| 58 | `Waystation` | MP | MinigameWaystation | `WaystationController` (the Tiger Moth's Time race — clusters you weave, a Drop Tower of short hops through plain/danger plates in every gap but the last, one long drop to finish. See `WAYSTATION.md`; 76 was its prototype, retired and reserved) |
| 59 | `Dustup` | MP | MinigameDustup | `DustupController` (Butterfly dust duel, Charge — a pass OVER a rival is one Strike point; Boneyard. See `DUSTUP.md`) |
| 77 | `SerpentHood` | MP | MinigameSerpentHood | `SerpentHoodController` (Hood, the Serpent sniper duel, Charge - a snipe on a rival pilot is one Debuff point; a 3,600 u cell, a crystal heart in the middle, Serpentine's ring shapes bent into hoods as perches round it, shutters at I3-I4, a hood falls when its core breaks; was Serpent Gulag. See `SERPENTHOOD.md`) |
| 85 | `Jackstraw` | MP | MinigameJackstraw | `JackstrawController` (Thresher brawl, Charge - the ball or chain on a rival pilot is one Strike point; a 0G heap of pick-up sticks in the standard cell, crystals in its clearings; I1-I4 grow the heap 34 -> 230 sticks, add jacks, red tips and ironwood; JACKSTRAW.md) |
| 121 | `Bullrush` | MP | MinigameBullrush | `BullrushController : JackstrawController` (Rhino joust, Charge - a gore, ramming a rival faster than it and above the gore speed, is one point; Jackstraw's heap, referenced; BULLRUSH.md) |
| 122 | `Windrow` | MP | MinigameWindrow | `WindrowController` (Rhino, Mass - timed, most trail standing wins; plough strikes break rival rows, Heft steers, Berm armours; the bare Barren cell; WINDROW.md) |
| 123 | `Landslide` | MP | MinigameLandslide | `LandslideController : CleaveController` (Rhino, Space - every prism scored is a plough strike; Cleave's four arenas, referenced; the Blade's width is the lever; LANDSLIDE.md) |
| 86 | `Kelpwood` | MP | MinigameKelpwood | `KelpwoodController` (Angler hunt, Charge - sweep the eraser onto a rival to lock it, one creature hunts it, each bite is one Strike point; a 0G ball of kelp strands in the standard cell, tadpole herds and omni crystals for the school; I1-I4 grow the kelp 28 -> 88 strands, thin the herds and crystals, add danger tips and collars) |
| 87 | `Corona` | MP | MinigameCorona | `CoronaController` (Manta stings, Charge - skim a shell to arm a bomb, graze a rival to plant it, touch an omni crystal in the heart to set every bomb off; each rival a bloom catches is one Debuff point; nested prism shells round a crystal heart in the standard cell; I1-I4 add shells 1 -> 4, narrow and rim the gates, thin the heart's crystals 4 -> 1) |
| 125 | `Standoff` | MP | MinigameStandoff | `StandoffController` (Grizzly duel, Charge - square prism posts round an open centre; a trigger bomb sticks where it touches a rival's hull and the next pull blows it; each rival a blast catches is one MissileBlast point; Dig In behind a post; `STANDOFF.md`) |
| 88 | `Harvest` | MP | MinigameHarvest | `HarvestController` (Thresher destruction race, Space - mow a sheaf's stalks with the chain to charge the ball, smash it into the core for one blast; hostile prisms destroyed, first domain to 750; a field of sheaves round a clear centre in the standard cell, omni crystals in the centre; I1-I4 8 -> 22 sheaves, shielded cores, team colours, danger stalks) |
| 89 | `Glasshouse` | MP | MinigameGlasshouse | `GlasshouseController` (Angler garden, Mass - an omni crystal is a seed, let go of the lure to plant it in your colour, hold it to grow; timed, trail + garden standing in your colour wins; `GLASSHOUSE.md`) |
| 91 | `Chum` | MP | MinigameChum | `ChumController` (Angler feed, Space - paint a shoal of the reef and throw your school at it; timed, prisms your hull breaks plus prisms your school eats; `CHUM.md`) |
| 92 | `Starweave` | MP | MinigameStarweave | `StarweaveController` (Brittle Star weaving war, Mass - Creation Mode lays five trails at half speed; timed, volume standing in your colour wins; `STARWEAVE.md`) |
| 93 | `Haul` | MP | MinigameHaul | `HaulController` (Thresher steal, Mass - the Mass Mode ball steals neutral bales into your colour and shields your hoard; timed, volume standing in your colour wins; `HAUL.md`) |
| 94 | `Hedgerow` | MP | MinigameHedgerow | `HedgerowController` (Serpent steal, Mass - stop dead short of a hedge of neutral bricks and the seed wall eats along it into your colour, and a rival's trail the same way; timed, volume standing in your colour wins; `HEDGEROW.md`) |
| 95 | `Longshot` | MP | MinigameLongshot | `LongshotController` (Serpent shoot, Space - line up along a lance of neutral prisms and the sniper round breaks the whole run, a rival's straight trail the same way; timed, most hostile prisms broken wins; `LONGSHOT.md`) |
| 90 | `Shatterplane` | MP | MinigameShatterplane | `ShatterplaneController` (Brittle Star plate race, Space - square up to a plate and the ring's flat blast erases it whole, the guns chew the rest; prisms destroyed to a per-intensity target. See `SHATTERPLANE.md`) |
| 99 | `PodHunt` | MP | MinigamePodHunt | `PodHuntController` (Orca missile hunt, Charge - every blast that reaches a rival hull, missile or bomb, is a point; golf, first domain to the target; Boneyard cells; `PODHUNT.md`) |
| 100 | `IceShelf` | MP | MinigameIceShelf | `IceShelfController` (Orca timed hold, Mass - mass standing in your colour at the whistle, measured by a census because the shield and pen retire prisms without a destroyed event; Glasshouse cells; `ICESHELF.md`) |
| 101 | `DepthCharge` | MP | MinigameDepthCharge | `DepthChargeController` (Orca forest raid, Space - hostile prisms destroyed in Rampage's forest; golf, first domain to the target; `DEPTHCHARGE.md`) |
| 102 | `Larder` | MP | MinigameLarder | `LarderController` (Shrike missile duel in the Boneyard, Charge - crystals become missile plants, paint a rival to fire; missile hits to 16. See `LARDER.md`) |
| 103 | `Thornbush` | MP | MinigameThornbush | `ThornbushController` (Shrike timed nest-building in Jackstraw's heap, Mass - volume standing at the whistle, `VolumeRemaining`. See `THORNBUSH.md`) |
| 104 | `Lancefall` | MP | MinigameLancefall | `LancefallController` (Shrike plate race on Shatterplane's plates, Space - an edge-on lance breaks a whole strip; prisms destroyed to 600. See `LANCEFALL.md`) |
| 108 | `Flitstrike` | MP | MinigameFlitstrike | `FlitstrikeController` (Honeyguide Charge - dart through rival hulls, one point a Strike, first domain to the strike target. See `FLITSTRIKE.md`) |
| 109 | `Honeycomb` | MP | MinigameHoneycomb | `HoneycombController` (Honeyguide Mass - timed hive-building war scored on prism volume standing in your colour. See `HONEYCOMB.md`) |
| 110 | `Woodpecker` | MP | MinigameWoodpecker | `WoodpeckerController` (Honeyguide Space - peck hostile prisms in Rampage's cactus forest to a target. See `WOODPECKER.md`) |
| 117 | `Stingherd` | MP | MinigameStingherd | `StingherdController` (Jacks herd duel, Charge - herd your danger creatures into rival hulls; a sting is a Strike point, first domain to 12; Kelpwood's arena) |
| 118 | `Trawl` | MP | MinigameTrawl | `TrawlController` (Jacks net sweep, Space - dragged prisms that break each other score; prisms destroyed to 300; Harvest's field) |
| 105 | `Sentry` | MP | MinigameSentry | `SentryController` (Meerkat guard war, Charge - Sentinel Mode leaves a sentinel at every soliton's way in that zaps rival hulls; each zap is a point; Corona's shells read-only; `SENTRY.md`) |
| 106 | `Warren` | MP | MinigameWarren | `WarrenController` (Meerkat burrow war, Mass - timed, trail + exit portals standing in your colour wins; a soliton beside rival mass swallows and fires it; the bare Barren cell, I3/I4 start at Mass 5 / Space 5; `WARREN.md`) |
| 107 | `CaveIn` | MP | MinigameCaveIn | `CaveInController` (Meerkat tunnelling, Space - a soliton swallows a plate's prisms and fires them out to smash the rest; first domain to the prism target; Shatterplane's plates read-only; `CAVEIN.md`) |
| 111 | `CleanerRam` | MP | MinigameCleanerRam | `CleanerRamController` (Wrasse and Grouper ram duel, Charge - loop Charge motes to power the kite, ram a rival for a point; first domain to 8. See `WRASSEREEF.md`) |
| 112 | `Reefbuild` | MP | MinigameReefbuild | `ReefbuildController` (Wrasse and Grouper reef war, Mass - loop Mass motes to lay clusters; timed, volume standing wins. See `WRASSEREEF.md`) |
| 113 | `Blastline` | MP | MinigameBlastline | `BlastlineController` (Wrasse and Grouper clean-up race, Space - loop Space motes to blast hostile prisms in Rampage's forest; first domain to 600. See `WRASSEREEF.md`) |
| 114 | `Snap` | MP | MinigameSnap | `SnapController` (Goby & Pistol duel, Charge - Kelpwood's kelp ball; a Pistol vortex ring on a rival pilot is one point, first domain to 5. See `SNAP.md`) |
| 115 | `DenBuilder` | MP | MinigameDenBuilder | `DenBuilderController` (Goby & Pistol timed build, Mass - Glasshouse's cell with nothing planted; the dens and island trails standing in your colour at the whistle win. See `DEN_BUILDER.md`) |
| 116 | `Riptide` | MP | MinigameRiptide | `RiptideController` (Goby & Pistol plate race, Space - Shatterplane's plates; the undertow pulls loose tiles into the Pistol's plane and the rings smash them, first domain to 600. See `RIPTIDE.md`) |
| 60 | `Tapestry` | MP | MinigameTapestry | `TapestryController` (Butterfly timed painting war, Mass — volume standing at the whistle, `VolumeRemaining`; Barren cell. See `TAPESTRY.md`) |
| 119 | `Shockfront` | MP | MinigameShockfront | `ShockfrontController` (Stoat Charge duel in the Boneyard: each rival a ripple strips is one Debuff point, first domain to 10. See `SHOCKFRONT.md`) |
| 120 | `Fulmen` | MP | MinigameFulmen | `FulmenController` (Stoat Space race in Rampage's forest: prisms burnt by Fulmen bolts score for the collector, `PrismsDestroyed`, first domain to 1200. See `FULMEN.md`) |
| 61 | `Sirocco` | MP | MinigameSirocco | `SiroccoController` (Butterfly erosion race, Space — prisms destroyed through Rampage's forest. See `SIROCCO.md`) |
| 69 | `Tandava` | MP | MinigameTandava | `TandavaController` (UNLISTED since 2026-10-25: on no roster, card in `Games/_Archive`; co-op ARENA hunt in a closed cell - Rhino / Squirrel / Sparrow on one domain against one creature that forages where it likes, rolls up round its meal behind a ring of guards while it feeds, and evolves Great Serpent -> Many-Headed Serpent -> Lord of the Dance (a halo of rings) -> Antlion; a variant of each form per match; the cell glows gold for the dance alone. See `TANDAVA.md`) |

Note: IDs 7, 31 and 47 are skipped in the enum, and all three are reserved forever because saved selections still carry them. 31 was never assigned; 7 was the retired standalone arcade Freestyle game (freestyle now lives in Menu_Main as the lava lamp — see the naming note at the top of this document); 47 was Drumfire, the Dolphin-only rhythm range removed in 2026-09 because it read as Rampage without offering enough of its own (its lane geometry survives as a platform capability — `ApproachLaneGeometry`, `CrystalManager.CrystalPlacementMode.ApproachLanes`, `ScoringMetric.VolumeDestroyed`). Many single-player arcade modes (1, 3-6, 9-25, 27) share scenes configured by `SO_ArcadeGame` assets rather than having dedicated scene files; they use the same underlying scene infrastructure with different turn monitors, scoring, and environment configurations. `Rampage(2)` left this set — it is now a multiplayer destruction race with its own `MinigameRampage` scene (see `_Scripts/Controller/Arcade/RAMPAGE.md`).

---

## Game Mode Details

### Freestyle (Menu_Main lava lamp)

Freestyle is not a standalone game — it is the playable side of the Menu_Main lava lamp
(see the naming note at the top of this document and the "Lava-Lamp Mode" section of
CLAUDE.md). Tap the crystal in Menu_Main to take control of your vessel; tap the center
to return to autopilot/menu.

The retired standalone game's scored shape-drawing flow (collision → freeze player →
nuke environment → preview → countdown → draw → evaluate → restore) was **deleted
2026-08-25** with `ShapeDrawingManager` (C15 / Prompt 15). It was unreachable after
the scene went; the painting toy is the scoreless successor. Still in the tree:

- `SegmentSpawner.cs` — SkimRace live; also lays trail segments that can carry `ShapeCollisionTrigger`
- `ShapeDefinition` / spawnable shapes / `ShapeSign` — painting toy + SkimRace
- `SinglePlayerFreestyleController.cs` — removed; recover the scored flow from git history if a scored minigame is wanted

### Cellular Duel (Single-Player) — RETIRED 2026-09

> Scene and controller deleted; the online duel replaced it, and was itself retired 2026-10 (Brood Rush replaced it). Kept below as a record.

**Scene**: `MinigameDuelForTheCell.unity`
**Controller**: `SinglePlayerDuelForTheCellController`
**Base**: `SinglePlayerMiniGameControllerBase`

Two-player duel where the player alternates between two vessels (playing both sides against AI). Vessel swap happens on turn end.

**Key features**:
- `ShouldResetPlayersOnTurnEnd => true`
- `gameData.SwapVessels()` on turn end — player plays from both perspectives
- Ready button shown at start of each round

### Wildlife Blitz (Single-Player) — RETIRED 2026-09

> Scene deleted; the co-op scene replaces it. The controller stack survives only because `BenchmarkStressTest.unity` was cloned from this scene. Kept below as a record.

**Scene**: `MinigameWildlifeBlitz.unity`
**Controller**: `SinglePlayerWildlifeBlitzController`
**Base**: `SinglePlayerMiniGameControllerBase`

Blitz-mode wildlife collection with dedicated score tracking and turn monitoring.

**Key features**:
- `SinglePlayerWildlifeBlitzScoreTracker` — dedicated score tracker
- `SingleplayerWildlifeBlitzTurnMonitor` — wildlife-specific end condition
- `TimeBasedTurnMonitor` — time-based alternative (currently commented out)
- Score reset on initialization and replay

### SlipNStride (Single-Player)

**Controller**: *deleted 2026-10 (BH-5.6, `SinglePlayerSlipnStrideController`); the mode has no controller on this branch*
**Base**: `SinglePlayerMiniGameControllerBase`

Procedurally generated trail-based course with intensity-driven difficulty scaling. Ported from the deprecated `CourseMiniGame`.

**Key features**:
- Procedural course via `SegmentSpawner` with configurable seed
- Intensity scaling: `numberOfSegments = base * Intensity`, `straightLineLength = base / Intensity`
- Optional `SpawnableHelix` for spiral geometry: `radius = Intensity / 1.3`
- `resetEnvironmentOnEachTurn` — configurable course regeneration per turn
- Deterministic replay via fixed seed field

### SkimRace (Multiplayer)

**Scene**: `MinigameSkimRace.unity`
**Controller**: `SkimRaceController`
**Base**: `MultiplayerDomainGamesController`
**See also**: `Assets/_Scripts/Controller/Arcade/SKIMRACE.md`

Competitive 1-4 player crystal-collection racing. Single unified scene — no separate singleplayer scene. Solo play uses AI backfill via `ServerPlayerVesselInitializerWithAI`.

**Key features**:
- Server-authoritative winner determination with `_raceEnded` guard
- Deterministic track: server seed → `_netTrackSeed` NetworkVariable → identical tracks on all clients
- Crystal target: 39 default, synced via `_netCrystalsToFinish` NetworkVariable
- Golf scoring: winner = race time (seconds), loser = `10000 + crystalsRemaining`
- `ElementalComebackSystem` — buffs losing players based on crystal deficit
- Replay: `OnResetForReplayCustom()` generates new track seed

**NetworkVariables**: `_netTrackSeed`, `_netCrystalsToFinish`, `_netCrystalCollisions`
**Server-synced properties**: `WinnerName`, `RaceResultsReady` (via ClientRpc)

**Key files**:
| Role | File | Location |
|---|---|---|
| Game controller | `SkimRaceController.cs` | `_Scripts/Controller/Arcade/` |
| Score tracker | `SkimRaceScoreTracker.cs` | `_Scripts/Controller/Arcade/` |
| Turn monitor | `NetworkCrystalCollisionTurnMonitor.cs` | `_Scripts/Controller/Arcade/TurnMonitors/` |
| Track spawner | `SegmentSpawner.cs` | `_Scripts/Controller/Arcade/` |
| End game | `SkimRaceEndGameController.cs` | `_Scripts/Utility/DataContainers/` |
| HUD | `SkimRaceHUD.cs` | `_Scripts/UI/` |
| Scoreboard | `SkimRaceScoreboard.cs` | `_Scripts/UI/` |
| Comeback | `ElementalComebackSystem.cs` | `_Scripts/Controller/Arcade/` |
| Full docs | `SKIMRACE.md` | `_Scripts/Controller/Arcade/` |

### Multiplayer Joust

**Scene**: `MinigameJoust_Gameplay.unity`
**Controller**: `JoustController`
**Base**: `MultiplayerDomainGamesController`

Collision-based competitive duel. Players collide with each other; first to reach the collision threshold wins.

**Key features**:
- `UseGolfRules => true` — lower score = better
- Server-authoritative collision tracking: clients report via ServerRpc, server monotonically updates counts
- Winner score = elapsed time; loser score = 99999
- `NetworkJoustCollisionTurnMonitor` with `CollisionsNeeded` threshold
- Atomic results sync via `FixedString64Bytes[]` / `float[]` / `int[]` arrays in ClientRpc
- `_finalResultsSent` guard prevents duplicate end-game processing

### Multiplayer Crystal Capture

**Scene**: `MinigameScurryMultiplayer_Gameplay.unity`
**Controller**: `ScurryController`
**Base**: `MultiplayerDomainGamesController`

Minimal domain games subclass — 1 round, 1 turn. Crystal collection goal. All game logic is inherited from base classes + scene-placed turn monitors.

**Key features**:
- `UseGolfRules => false` — higher score = better
- 1 round, 1 turn (set in `OnNetworkSpawn`)
- Near-empty subclass — all flow inherited from `MultiplayerDomainGamesController`

### Astro League

**Scene**: `MinigameAstroLeague.unity`
**Controller**: `AstroLeagueController`
**Base**: `MultiplayerDomainGamesController`

Hypersea soccer (Rocket League-inspired) — two domains slam a server-simulated billiard ball through the opposing goal portal. Match clock with mercy rule and golden-goal overtime. See `Assets/_Scripts/Controller/Arcade/ASTROLEAGUE.md` for the full technical reference.

**Key features**:
- `UseGolfRules => false` — domain with the highest goal sum wins; per-player `Score` = personal `GoalsScored`
- Exactly 2 domains, pinned via `SO_ArcadeGame.MinDomainsAllowed/MaxDomainsAllowed = 2`
- Server-authoritative ball (`AstroLeagueBall` NetworkVariables + client dead reckoning), goal attribution by last non-defending striker (own goals credit the opponent)
- `UseSceneReloadForReplay => true`
- AI strikers via `AIPilot.SetExternalTargetProvider` (billiard approach behind the ball)

### Multiplayer Wildlife Blitz Co-op

**Scene**: `MinigameWildlifeBlitzMultuplayerCoOp.unity`
**Controller**: `CoOpWildlifeBlitzMiniGame`
**Base**: `MultiplayerMiniGameControllerBase` (NOT domain games)

Co-op wildlife blitz with its own ready synchronization pattern.

**Key features**:
- Own ready-sync pattern (not via `MultiplayerDomainGamesController`)
- Server-side ready gate for synchronization — a SET of which clients have pressed
  (`MultiplayerMiniGameControllerBase.MarkClientReady` / `EvaluateReadyGate`), re-decided on
  every press AND every disconnect. It was a bare count evaluated only on a press, which
  stranded the whole party when somebody left mid-wait (`Docs/PartySystem/BUGS.md` B20).
- Round setup broadcast via ClientRpc

---

## Game Launch Pipeline

### Data Flow Layers

1. **`SO_ArcadeGame` asset** — static config: mode, scene name, multiplayer flag, captains, min/max players/intensity, scoring rules
2. **`ArcadeGameConfigSO`** — ephemeral runtime state: player's chosen game + intensity + player count + vessel
3. **`GameDataSO`** — shared SOAP runtime state: scene name, game mode, vessel class, player count, AI backfill, intensity, all SOAP events
4. **`SceneLoader`** — MonoBehaviour singleton in Bootstrap (DontDestroyOnLoad). Subscribes to `OnLaunchGame`, `OnClickToMainMenuButton`, `OnActiveSessionEnd`, `OnClickToRestartButton` via SOAP code subscriptions. Game config sync to clients handled by `MultiplayerMiniGameControllerBase.OnNetworkSpawn()`
5. **Game controller** — scene-placed `MiniGameControllerBase` subclass drives the turn/round/game lifecycle

### SO_ArcadeGame Configuration

| Field | Type | Purpose |
|---|---|---|
| `Mode` | `GameModes` | Game mode identifier |
| `SceneName` | `string` | Unity scene to load |
| `IsMultiplayer` | `bool` | Whether to use Netcode pipeline |
| `GolfScoring` | `bool` | Lower score = better |
| `Captains` | `List<SO_Captain>` | Available vessel configs |
| `MinPlayers` / `MaxPlayers` | `int` | Player count range (MaxPlayers range 1-3) |
| `MinIntensity` / `MaxIntensity` | `int` | Intensity/difficulty range (MaxIntensity range 1-4) |
| `DisplayName` / `Description` | `string` | UI display text |

SO_ArcadeGame assets are registered in `SO_GameList` ScriptableObject assets at `_SO_Assets/Games/GameLists/` (e.g., `AllGames.asset`, `ArcadeGames.asset`, `LeaderboardGames.asset`). Individual game assets live at `_SO_Assets/Games/` (e.g., `ArcadeGameSkimRace.asset`).

### Launch Sequence

```
ArcadeExploreView.SelectGame(game)
  └─ ArcadeGameConfigureModal.SetSelectedGame(game)
      ├─ Build available vessels from game.Captains
      ├─ Initialize config defaults (intensity, player count)
      └─ Show configuration screens

Player configures and clicks "Start Game"
  └─ ArcadeGameConfigureModal.OnStartGameClicked()
      ├─ SyncAllGameDataForLaunch():
      │   ├─ gameData.SceneName = selectedGame.SceneName
      │   ├─ gameData.GameMode = selectedGame.Mode
      │   ├─ gameData.IsMultiplayerMode = selectedGame.IsMultiplayer
      │   ├─ gameData.SelectedPlayerCount = humanCount (party members)
      │   ├─ gameData.RequestedAIBackfillCount = max(0, configPlayerCount - humanCount)
      │   │   └─ If multiplayer + solo + aiBackfill < 1 → force aiBackfill = 1
      │   └─ gameData.ActiveSession = HostConnectionService.PartySession
      └─ gameData.InvokeGameLaunch() → OnLaunchGame SOAP event

SceneLoader.LaunchGame() [MonoBehaviour, Bootstrap DontDestroyOnLoad, subscribed to OnLaunchGame]
  ├─ PauseSystem.TogglePauseGame(false)
  ├─ ApplicationStateMachine → LoadingGame
  ├─ SceneTransitionManager.SetFadeImmediate(1f) — black screen
  └─ LoadSceneAsync(sceneName)
      Note: Game config sync to clients now handled by
      MultiplayerMiniGameControllerBase.OnNetworkSpawn() in the game scene
      ├─ gameData.ResetRuntimeData()
      ├─ Wait 0.5s for RPC delivery
      └─ Host-driven Netcode scene load (local fallback only if no NetworkManager)
```

---

## Turn Monitor System

Turn monitors determine when a turn ends. They are scene-placed components managed by `TurnMonitorController` (unified class — handles both singleplayer via `OnEnable` and multiplayer via `OnNetworkSpawn`).

| Monitor | File | Trigger Condition |
|---|---|---|
| `TimeBasedTurnMonitor` | `TurnMonitors/` | Elapsed time ≥ duration |
| `NetworkTimeBasedTurnMonitor` | `TurnMonitors/` | Network-aware time-based |
| `NetworkCrystalCollisionTurnMonitor` | `TurnMonitors/` | Player's domain collects N crystals (network-aware; the local-only base was folded in, 2026-10-25) |
| `NetworkJoustCollisionTurnMonitor` | `TurnMonitors/` | Player's domain completes N jousts (network-aware; the local-only base was folded in, 2026-10-25) |
| `VesselCollisionTurnMonitor` | `TurnMonitors/` | Player vessel collides with object |
| `RampagePrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile-prism destruction reaches the Rampage target |
| `CleavePrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile-prism destruction reaches the Cleave target |
| `WildlifeKillTurnMonitor` | `TurnMonitors/` | A domain's summed creature kills reach the Wildlife Liberation target |
| `DogFightPointTurnMonitor` | `TurnMonitors/` | A domain's summed gunnery points reach the Dog Fight target |
| `SalvoPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile-prism destruction reaches the Salvo target |
| `RaceGateTurnMonitor` | `Arcade/Racing/` | A domain's LEAD RUNNER threads every gate of the course (Switchback, Headlong, Breakwater, Skein, Redline, Grizzly Time, Slingshot, Warpline, Thresher Time, Wrasse Run, Scarab Rally, Thornline, Decoy Run, Perch Run, Slip Line, Breach, Serpent Time, Brittle Star Time, Regatta, Waystation). Renamed from `SwitchbackGateTurnMonitor` |
| `HijackStealTurnMonitor` | `TurnMonitors/` | A domain's summed prisms STOLEN reach the Hijack target |
| `RailrushHitTurnMonitor` | `TurnMonitors/` | A domain's summed spike-hit CombatPoints reach the Railrush target |
| `MarionetteStrikeTurnMonitor` | `TurnMonitors/` | A domain's summed creature-attack CombatPoints reach the Marionette target |
| `GorgeTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`gorgeRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most prisms taken off the board wins |
| `TollwayTollTurnMonitor` | `TurnMonitors/` | A domain's summed TOLLS reach the Tollway target |
| `WreckingBallPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed (ball + plate) reach the Wrecking Ball target |
| `UndertowPointTurnMonitor` | `TurnMonitors/` | A domain's bends (CombatPoints) plus creature kills reach the Undertow target (on `CombatPointTurnMonitorBase`) |
| `BroadsidePointTurnMonitor` | `TurnMonitors/` | A domain's summed CombatPoints reach the Broadside target, every hull paying in through its own verb (on `CombatPointTurnMonitorBase`) |
| `DustupPointTurnMonitor` | `TurnMonitors/` | A domain's summed dustings (Strike-class CombatPoints) reach the Dustup target (on `CombatPointTurnMonitorBase`) |
| `SerpentHoodSnipeTurnMonitor` | `TurnMonitors/` | A domain's summed snipes (Debuff-class CombatPoints) reach the Hood target (on `CombatPointTurnMonitorBase`) |
| `JackstrawStrikeTurnMonitor` | `TurnMonitors/` | A domain's summed strikes (Strike-class CombatPoints) reach the Jackstraw target (on `CombatPointTurnMonitorBase`) |
| `BullrushStrikeTurnMonitor` | `TurnMonitors/` | A domain's summed gores (Strike-class CombatPoints) reach the Bullrush target (on `CombatPointTurnMonitorBase`) |
| `WindrowTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (length from `EndConditionOverridesSO.GetWindrowRoundSeconds`) |
| `LandslidePrismTurnMonitor` | `TurnMonitors/` | A domain's summed HostilePrismsDestroyed reach the Landslide target |
| `FlatlinePointTurnMonitor` | `TurnMonitors/` | A domain's summed CombatPoints (rounds 1, cord Strikes 8) reach Flatline's target (90 at every intensity, per-intensity list) (on `CombatPointTurnMonitorBase`) |
| `KelpwoodBiteTurnMonitor` | `TurnMonitors/` | A domain's summed bites (Strike-class CombatPoints) reach the Kelpwood target (on `CombatPointTurnMonitorBase`) |
| `ShatterplanePrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Shatterplane target, resolved per intensity on the server and replicated (Sirocco's shape) |
| `LarderMissileTurnMonitor` | `TurnMonitors/` | A domain's summed missile hits (MissileBlast-class CombatPoints) reach the Larder target (on `CombatPointTurnMonitorBase`) |
| `ThornbushTimeTurnMonitor` | `TurnMonitors/` | The Thornbush round clock (`thornbushRoundSeconds`), Glasshouse's shape |
| `LancefallPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Lancefall target (Shatterplane's shape, scalar target) |
| `FlitstrikeStrikeTurnMonitor` | `TurnMonitors/` | A domain's Strike hits reach the Flitstrike target (`CombatPointTurnMonitorBase`) |
| `HoneycombTimeTurnMonitor` | `TurnMonitors/` | The Honeycomb round clock (`NetworkTimeBasedTurnMonitor`, End Game Conditions seconds) |
| `WoodpeckerPrismTurnMonitor` | `TurnMonitors/` | A domain's hostile prisms destroyed reach the Woodpecker target (Sirocco's shape) |
| `SnapHitTurnMonitor` | `TurnMonitors/` | A domain's summed ring hits (CombatPoints) reach the Snap target (on `CombatPointTurnMonitorBase`) |
| `DenBuilderTimeTurnMonitor` | `TurnMonitors/` | Den Builder's round clock (`NetworkTimeBasedTurnMonitor`, duration from EndConditionOverrides) |
| `RiptidePrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Riptide target (Shatterplane's monitor, one scalar target) |
| `CoronaBloomTurnMonitor` | `TurnMonitors/` | A domain's summed bloom hits (Debuff-class CombatPoints) reach the Corona target (on `CombatPointTurnMonitorBase`) |
| `StandoffBlastTurnMonitor` | `TurnMonitors/` | A domain's summed blast hits (MissileBlast-class CombatPoints) reach the Standoff target (on `CombatPointTurnMonitorBase`) |
| `HarvestPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Harvest target (Wrecking Ball's shape) |
| `StingherdStingTurnMonitor` | `TurnMonitors/` | A domain's summed Strike points reach the Stingherd target (`CombatPointTurnMonitorBase`) |
| `TrawlPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Trawl target (Harvest's shape) |
| `GlasshouseTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`glasshouseRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most volume standing wins |
| `ChumTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`chumRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most prisms taken off the board wins |
| `StarweaveTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`starweaveRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most volume standing wins |
| `HaulTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`haulRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most volume standing wins |
| `HedgerowTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`hedgerowRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most volume standing wins |
| `LongshotTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`longshotRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most hostile prisms broken wins |
| `PodHuntBlastTurnMonitor` | `TurnMonitors/` | A domain's summed blasts (missile and bomb hits, CombatPoints) reach the Pod Hunt target (`podHuntBlastTarget`) |
| `IceShelfTimeTurnMonitor` | `TurnMonitors/` | The round clock runs out (`iceShelfRoundSeconds`, on `NetworkTimeBasedTurnMonitor`); most mass standing wins |
| `DepthChargePrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile prisms destroyed reach the Depth Charge target (`depthChargePrismTarget`) |
| `TapestryTimeTurnMonitor` | `TurnMonitors/` | Timed: the round ends when `EndConditionOverridesSO.tapestryRoundSeconds` runs out (on `NetworkTimeBasedTurnMonitor`, duration read at `StartMonitor` on every peer) |
| `SiroccoPrismTurnMonitor` | `TurnMonitors/` | A domain's summed hostile-prism destruction reaches the Sirocco target |
| `TandavaTurnMonitor` | `TurnMonitors/` | Server-side: the turn ends the moment the swarm's outcome stops being Running (the cycle completed, or it was shattered, starved, or its dance broken - there is no clock), read off `TandavaScoringRuleSO`; the goal stack draws the mode's own rows (`TandavaController` is its `IGoalSource`: the form and its progress, what it is doing and its body, the halo and the drum) and this monitor's display is what rebuilds it each tick |

All turn monitors live in `Assets/_Scripts/Controller/Arcade/TurnMonitors/`.

---

## Scoring

### Standard vs Golf Scoring

| Aspect | Standard (`UseGolfRules=false`) | Golf (`UseGolfRules=true`) |
|---|---|---|
| Higher score | Wins (better) | Loses (worse) |
| Used by | Scurry, WildlifeBlitz, most SP modes | SkimRace, Joust |

### Game-Specific Scoring

| Game | Winner Score | Loser Score |
|---|---|---|
| SkimRace | Race time (seconds) | `10000 + crystalsRemaining` |
| Joust | Elapsed time (seconds) | `99999` |
| Crystal Capture | Crystals collected (higher = better) | Crystals collected |
| Astro League | Goals scored (higher = better) | Goals scored |
| Cellular Duel | Standard scoring | Standard scoring |

---

## Player Spawning by Scene Type

### Multiplayer Game Scenes

```
ServerPlayerVesselInitializerWithAI.OnNetworkSpawn()
  ├─ Pre-spawn AI players (RequestedAIBackfillCount)
  └─ Subscribe to OnPlayerNetworkSpawnedUlong
      └─ HandlePlayerNetworkSpawned() → SpawnVesselForPlayer()
          └─ ClientPlayerVesselInitializer.InitializePlayerAndVessel()
```

### Menu_Main Scene

```
MenuServerPlayerVesselInitializer.OnNetworkSpawn()
  └─ ProcessPreExistingPlayers() (catches host Player from Auth scene)
      └─ Override: ActivateAutopilot() after base spawn
          ├─ player.StartPlayer()
          ├─ Vessel.ToggleAIPilot(true)
          └─ InputController.SetPause(true)
```

### Single-Player Scenes

```
MiniGamePlayerSpawnerAdapter.InitializeGame() [on OnInitializeGame]
  └─ PlayerSpawner.SpawnPlayerAndShip(data)
      ├─ Instantiate player + DI inject
      ├─ VesselSpawner.SpawnShip(vesselClass)
      └─ player.InitializeForSinglePlayerMode(data, vessel)
```

---

## Scene Name Registry

All scene names are centralized in `SceneNameListSO` (`Assets/_Scripts/Utility/DataContainers/SceneNameListSO.cs`), registered in DI via `AppManager`. Systems access scene names via `[Inject] SceneNameListSO` instead of hardcoded strings.

| Property | Default Value |
|---|---|
| `BootstrapScene` | `"Bootstrap"` |
| `AuthenticationScene` | `"Authentication"` |
| `MainMenuScene` | `"Menu_Main"` |

Game scene names are stored in `SO_ArcadeGame.SceneName` assets, not in `SceneNameListSO`.

---

## Key File Reference

### Scene Management

| Role | File | Location |
|---|---|---|
| DI root / bootstrap orchestrator | `AppManager.cs` | `_Scripts/System/` |
| App state machine | `ApplicationStateMachine.cs` | `_Scripts/System/` |
| Scene loader (NetworkBehaviour) | `SceneLoader.cs` | `_Scripts/System/` |
| Scene transitions (fade) | `SceneTransitionManager.cs` | `_Scripts/System/Bootstrap/` |
| Scene name registry | `SceneNameListSO.cs` | `_Scripts/Utility/DataContainers/` |
| Auth scene controller | `AuthenticationSceneController.cs` | `_Scripts/System/` |
| Menu scene controller | `MainMenuController.cs` | `_Scripts/System/` |
| Menu state enum | `MainMenuState.cs` | `_Scripts/Data/Enums/` |

### Game Controllers

| Role | File | Location |
|---|---|---|
| Base controller | `MiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| SP base | `SinglePlayerMiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| MP base | `MultiplayerMiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| Domain games base | `MultiplayerDomainGamesController.cs` | `_Scripts/Controller/Arcade/` |
| SkimRace | `SkimRaceController.cs` | `_Scripts/Controller/Arcade/` |
| Joust | `JoustController.cs` | `_Scripts/Controller/Arcade/` |
| Crystal Capture | `ScurryController.cs` | `_Scripts/Controller/Arcade/` |
| Astro League | `AstroLeagueController.cs` | `_Scripts/Controller/Arcade/AstroLeague/` |
| Nucleus Rush (Brood Rush) | `BroodRushController.cs` | `_Scripts/Controller/Arcade/` |
| Rampage | `RampageController.cs` | `_Scripts/Controller/Arcade/` |
| Wildlife Blitz (MP) | `CoOpWildlifeBlitzMiniGame.cs` | `_Scripts/Controller/Arcade/` |
| Wildlife Blitz (SP) | `SinglePlayerWildlifeBlitzController.cs` | `_Scripts/Controller/Arcade/` |
| SlipNStride | *(controller deleted 2026-10, BH-5.6)* | — |
| Countdown timer | `CountdownTimer.cs` | `_Scripts/Controller/Arcade/` |

### Game Data & Configuration

| Role | File | Location |
|---|---|---|
| Game data + SOAP events | `GameDataSO.cs` | `_Scripts/Utility/DataContainers/` |
| Arcade game definition | `SO_ArcadeGame.cs` | `_Scripts/ScriptableObjects/` |
| Game base definition | `SO_Game.cs` | `_Scripts/ScriptableObjects/` |
| Game list registry | `SO_GameList.cs` | `_Scripts/ScriptableObjects/` |
| Runtime config state | `ArcadeGameConfigSO.cs` | `_Scripts/UI/Modals/` |
| Game modes enum | `GameModes.cs` | `_Scripts/Data/Enums/` |
| Application state enum | `ApplicationState.cs` | `_Scripts/Data/Enums/` |
